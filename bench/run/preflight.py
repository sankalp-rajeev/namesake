"""Check that the outstanding calls fit the remaining budget caps before a paid run.

Calls are priced from token counts measured on the hardened calibration cases, falling back to
the first end-to-end run on template cases."""

from collections import defaultdict
from collections.abc import Callable
from heapq import nlargest
from pathlib import Path

from bench.config import ROOT, ModelSpec
from bench.ledger import BudgetExceeded, Ledger, cost_usd, max_output_tokens

S1_RESULTS = ROOT / "archive/results/s1"
# Second calibration attempt: gen-0.3.0 cases, prompt p3.
S2_RESULTS = ROOT / "archive/results/s2_calibration2"
# The cheaper-setup probe ran deepseek_flash_nothink (thinking off) on the same 60 cases at the same
# prompt, so its rows are measurements of the same kind; a model is priced from its own file.
PROBE_RESULTS = ROOT / "archive/results/probe"


def mean_cost(spec: ModelSpec, rows: list[dict]) -> float:
    """Reprice actual token counts, including thinking, at the configured rates."""
    costs = []
    for row in rows:
        if row["model_key"] != spec.key or row["model_version"] != spec.model_id:
            raise ValueError(f"unexpected measurement model for {spec.key}")
        if row["error"] or row["run_idx"] != 0:
            continue
        inp, out = row["input_tokens"], row["output_tokens"]
        if type(inp) is not int or type(out) is not int or inp <= 0 or out < 0:
            raise ValueError(f"invalid token counts for {spec.key}")
        costs.append(cost_usd(spec, inp, out))
    if not costs:
        raise ValueError(f"no usable token measurements for {spec.key}")
    return sum(costs) / len(costs)


def preflight(
    models: dict[str, ModelSpec],
    inputs: dict[str, list[int]],
    ledger: Ledger,
    concurrency: int,
    load_rows: Callable[[Path], list[dict]],
    log: Callable[[str], None],
    worst_case_unmeasured: bool = False,
) -> None:
    """Use measured means plus the excess cost of the largest simultaneous holds.

    A model with no measurement rows is refused (a safety check for the full run), unless
    ``worst_case_unmeasured`` is set (probe runs, explicit CLI opt-in): then every one of its
    calls is budgeted at its worst case (estimated input plus max_output_tokens at list
    price)."""
    projected = defaultdict(float)
    extra = defaultdict(list)
    # Select once for the whole run. Never mask partial calibration data by
    # silently substituting cheaper template measurements for a missing model.
    if any(S2_RESULTS.glob("*.jsonl")):
        source, label = S2_RESULTS, "S-2 V-14"
    else:
        source, label = S1_RESULTS, "S-1"
    for key, sizes in inputs.items():
        spec = models[key]
        if spec.provider == "fake":  # explicitly priced unit-test doubles have no measurements
            continue
        if not projected:
            log(f"Preflight token source: {label} ({source})")
        path = source / f"{key}.jsonl"
        if source == S2_RESULTS and not path.exists() and (PROBE_RESULTS / f"{key}.jsonl").exists():
            path = PROBE_RESULTS / f"{key}.jsonl"
        rows = load_rows(path)
        if not rows and worst_case_unmeasured:
            worst_total = sum(cost_usd(spec, size, max_output_tokens(spec)) for size in sizes)
            projected[spec.bucket] += worst_total
            log(
                f"{label} has no measurements for {key}: budgeting all {len(sizes)} calls at "
                f"their worst case, ${worst_total:.4f}"
            )
            continue
        mean = mean_cost(spec, rows)
        projected[spec.bucket] += len(sizes) * mean
        log(
            f"{label} estimate {key} ({path.parent.name}): {len(sizes)} calls x ${mean:.5f} = "
            f"${len(sizes) * mean:.4f}"
        )
        for size in sizes:
            worst = cost_usd(spec, size, max_output_tokens(spec))
            extra[spec.bucket, spec.provider].append(max(0.0, worst - mean))

    over = []
    for bucket, estimate in projected.items():
        headroom = sum(
            sum(nlargest(concurrency, amounts)) for (b, _), amounts in extra.items() if b == bucket
        )
        remaining = ledger.caps.get(bucket, 0) - ledger.spent(bucket) - ledger.reserved(bucket)
        log(
            f"{label} projection {bucket}: ${estimate:.4f} remaining calls + "
            f"${headroom:.4f} in-flight headroom, ${remaining:.4f} available"
        )
        if estimate + headroom > remaining:
            over.append(bucket)
    if over:
        raise BudgetExceeded(f"preflight exceeds remaining budget for {', '.join(over)}")
