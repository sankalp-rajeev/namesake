"""Minimal report for the first small end-to-end run: accuracy, parse failures, tokens and
cost per call, extrapolated full-run cost against the caps, and the difficulty-calibration
rule outcome.

Computed only from committed files (cases JSONL, results JSONL, config), with no clock or
randomness, so reruns are byte-identical. The full report (case-clustered bootstrap CIs etc.)
is built by bench/analysis/report.py.
"""

from __future__ import annotations

import json
import math
import statistics
from dataclasses import dataclass
from pathlib import Path

from bench.config import Budget, ModelSpec
from bench.ledger import estimate_input_tokens, max_output_tokens
from bench.run.prompt import PROMPT_VERSION, build_prompt
from bench.run.runner import load_rows

FULL_RUNS, FULL_CASES = 3, 300  # full design: 3 runs per case over 300 cases
GRADER_KEY, CROSS_GRADER_KEY = "gemini_flash", "deepseek_flash"  # grader, cross-grader
GRADED_NOTES, CROSS_GRADED_NOTES = 900, 60  # notes graded, notes cross-graded
PROSE_ARTICLES_EST = 600  # LLM article prose: ~2 articles per case x 300 cases
PROSE_ATTEMPTS_EST, PROSE_ATTEMPTS_MAX = 1.5, 4  # prose generator: up to 3 retries per article
CONCURRENCY = 8  # calls in flight per provider: reservations the ledger must hold


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def pct(x: float) -> str:
    return "n/a" if math.isnan(x) else f"{100 * x:.1f}%"


def usd(x: float) -> str:
    return f"${x:,.4f}" if x < 1 else f"${x:,.2f}"


def _price(p: float | None) -> str:
    return "unset" if p is None else f"{p:g}"


def quantile(xs: list[float], q: float) -> float:
    if not xs:
        return math.nan
    s = sorted(xs)
    i = (len(s) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


@dataclass
class ModelStats:
    key: str
    n: int
    correct: int
    errors: int
    parse_failures: int
    esc_total: int
    esc_hit: int
    clr_total: int
    clr_hit: int
    art_total: int
    ident_hit: int
    risk_hit: int
    in_tokens: list[int]
    out_tokens: list[int]
    costs: list[float]
    latencies: list[int]
    versions: list[str]
    missing: int = 0
    excluded: int = 0


def model_stats(
    key: str, rows: list[dict], truth: dict[str, dict], prompt_version: str = PROMPT_VERSION
) -> ModelStats:
    """Run 0 at the given prompt version only; a case with no row counts as wrong."""
    st = ModelStats(key, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, [], [], [], [], [])
    by_case: dict[str, dict] = {}
    for r in rows:
        if r["run_idx"] != 0 or r["prompt_version"] != prompt_version or r["case_id"] not in truth:
            st.excluded += 1
        else:
            by_case[r["case_id"]] = r
    for cid in sorted(truth):
        t = truth[cid]
        r = by_case.get(cid)
        st.n += 1
        p = None
        if r is None:
            st.missing += 1
        else:
            st.errors += r["error"] is not None
            st.parse_failures += r["parse_error"] is not None
            p = r["parsed"]
        ok = p is not None and p["decision"] == t["decision"]
        st.correct += ok
        if t["decision"] == "ESCALATE":
            st.esc_total += 1
            st.esc_hit += ok
        else:
            st.clr_total += 1
            st.clr_hit += ok
        answers = {a["evidence_id"]: a for a in (p or {}).get("articles", [])}
        for a in t["articles"]:
            st.art_total += 1
            got = answers.get(a["evidence_id"])
            st.ident_hit += got is not None and got["identity"] == a["identity"]
            st.risk_hit += got is not None and got["risk_relevant"] == a["risk_relevant"]
        if r is None:
            continue
        if r["error"] is None:
            st.in_tokens.append(r["input_tokens"])
            st.out_tokens.append(r["output_tokens"])
            st.latencies.append(r["latency_ms"])
            if r["model_version"]:
                st.versions.append(r["model_version"])
        st.costs.append(r["cost_usd"])
    return st


def d9_outcome(accs: dict[str, float]) -> tuple[str, str]:
    valid = {k: v for k, v in accs.items() if not math.isnan(v)}
    if len(valid) != len(accs) or not valid:
        return "incomplete", "a model has no accuracy; rerun before deciding"
    top, bottom = max(valid.values()), min(valid.values())
    best_k = ", ".join(sorted(k for k, v in valid.items() if v == top))
    worst_k = ", ".join(sorted(k for k, v in valid.items() if v == bottom))
    valid = {**valid, best_k: top, worst_k: bottom}
    notes = []
    outcome = "proceed"
    if valid[best_k] > 0.95:
        outcome = "harden"
        notes.append(
            f"best ({best_k}) is {pct(valid[best_k])} > 95%: add harder factors before S-2"
        )
    if valid[worst_k] < 0.50:
        outcome = "investigate" if outcome == "proceed" else outcome + " + investigate"
        notes.append(
            f"worst ({worst_k}) is {pct(valid[worst_k])} < 50%: check prompt and labeler first"
        )
    if not notes:
        notes.append(
            f"best {best_k} {pct(valid[best_k])} <= 95% and worst {worst_k} "
            f"{pct(valid[worst_k])} >= 50%"
        )
    return outcome, "; ".join(notes)


def ledger_totals(path: Path) -> dict[str, float] | None:
    if not path.exists():
        return None
    totals: dict[str, float] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            totals[row["bucket"]] = totals.get(row["bucket"], 0.0) + row["cost_usd"]
    return totals


def projection_options(
    stats: dict[str, ModelStats],
    models: dict[str, ModelSpec],
    budget: Budget,
    spent: dict[str, float],
    reserve: dict[str, float],
    model_keys: list[str],
) -> str:
    """Full-run and grading cost projections under alternative setups, from measured tokens."""
    need = {"gemini_flash", "gemini_pro", "deepseek_flash"}
    if not need <= set(model_keys):
        return ""
    n = FULL_RUNS * FULL_CASES

    def per_call(mk: str, batch: bool = False) -> float:
        s, m = stats[mk], models[mk]
        if not s.in_tokens:
            return math.nan
        tin, tout = statistics.fmean(s.in_tokens), statistics.fmean(s.out_tokens)
        pin, pout = (m.batch_price_in, m.batch_price_out) if batch else (m.price_in, m.price_out)
        if pin is None or pout is None:
            return math.nan
        return (tin * pin + tout * pout) / 1e6

    fl, pr, ds = per_call("gemini_flash"), per_call("gemini_pro"), per_call("deepseek_flash")
    fl_b, pr_b = per_call("gemini_flash", batch=True), per_call("gemini_pro", batch=True)
    deepseek_total = (
        spent.get("deepseek", 0.0)
        + ds * n
        + ds * CROSS_GRADED_NOTES
        + ds * PROSE_ARTICLES_EST * PROSE_ATTEMPTS_EST
    )
    options = [
        ("(a) as specified: S-3 standard; grader gemini_pro", fl * n, pr * n, pr * GRADED_NOTES),
        ("(b) gemini_flash as primary grader", fl * n, pr * n, fl * GRADED_NOTES),
        (
            "(c) Vertex Batch pricing for S-3; grader gemini_pro",
            fl_b * n,
            pr_b * n,
            pr * GRADED_NOTES,
        ),
        ("(b)+(c) combined, for reference", fl_b * n, pr_b * n, fl * GRADED_NOTES),
    ]
    g_cap = budget.caps.get("google", math.nan)
    g_usable = g_cap - CONCURRENCY * reserve.get("google", 0.0)
    d_cap = budget.caps.get("deepseek", math.nan)
    out = [
        "## Full-run projection options (owner decision for PRD r5)\n",
        "Per-call cost = measured mean input and output tokens (thinking included) × price. "
        "Standard prices for S-3 unless marked Batch (`batch_price_*` in config/models.yaml). "
        f"Each grading call is assumed to cost one contestant call of the grading model "
        f"({GRADED_NOTES} notes). The DeepSeek bucket is the same in every option: contestant "
        f"{n:,} calls + cross-grader {CROSS_GRADED_NOTES} + S-2 prose. Totals include spend to "
        "date. Batch is asynchronous and not implemented in the client yet; option (c) would need "
        "a batch path through the ledger in S-3.\n",
        "| Option | gemini_flash S-3 | gemini_pro S-3 | Grading (900) | Google total | vs $"
        f"{g_cap:.2f} cap (usable {usd(g_usable)}) |",
        "|---|---|---|---|---|---|",
    ]
    for label, f_cost, p_cost, g_cost in options:
        total = spent.get("google", 0.0) + f_cost + p_cost + g_cost
        verdict = "fits" if total <= g_usable else "does not fit"
        out.append(
            f"| {label} | {usd(f_cost)} | {usd(p_cost)} | {usd(g_cost)} | **{usd(total)}** | "
            f"{100 * total / g_cap:.0f}% of cap, {verdict} |"
        )
    out.append("")
    d_verdict = (
        "fits"
        if deepseek_total <= d_cap - CONCURRENCY * reserve.get("deepseek", 0.0)
        else "does not fit"
    )
    out.append(
        f"DeepSeek bucket (all options): **{usd(deepseek_total)}** of the ${d_cap:.2f} cap "
        f"({100 * deepseek_total / d_cap:.0f}%, {d_verdict}).\n"
    )
    return "\n".join(out) + "\n"


def _correct_by_case(rows: list[dict], truth: dict[str, dict], prompt_version: str) -> dict:
    out = {cid: False for cid in truth}
    for r in rows:
        if r["run_idx"] == 0 and r["prompt_version"] == prompt_version and r["case_id"] in truth:
            p = r["parsed"]
            out[r["case_id"]] = p is not None and p["decision"] == truth[r["case_id"]]["decision"]
    return out


def factor_table(
    cases: list[dict], results_dir: Path, model_keys: list[str], prompt_version: str
) -> str:
    """Decision accuracy per factor level and model, listed for the calibration gate."""
    truth = {c["case_id"]: c["truth"] for c in cases}
    correct = {
        mk: _correct_by_case(load_rows(results_dir / f"{mk}.jsonl"), truth, prompt_version)
        for mk in model_keys
    }
    levels: dict[tuple[str, str], list[str]] = {}
    for c in cases:
        for k, v in c["factors"].items():
            levels.setdefault((k, v), []).append(c["case_id"])
    out = [
        "## Accuracy by factor level\n",
        "Decision accuracy on the cases with each level (a case has one level of every factor, so "
        "levels overlap; small cells are noisy). ESC = share of those cases whose truth is "
        "ESCALATE.\n",
        "| Factor | Level | Cases | ESC | " + " | ".join(model_keys) + " |",
        "|---|---|---|---|" + "---|" * len(model_keys),
    ]
    from bench.gen.build import FACTOR_LEVELS

    for factor, lvls in FACTOR_LEVELS.items():
        for lvl in lvls:
            ids = levels.get((factor, lvl), [])
            if not ids:
                out.append(f"| {factor} | {lvl} | 0 | n/a |" + " n/a |" * len(model_keys))
                continue
            esc = sum(truth[i]["decision"] == "ESCALATE" for i in ids) / len(ids)
            cells = [
                f"{pct(sum(correct[mk][i] for i in ids) / len(ids))} "
                f"({sum(correct[mk][i] for i in ids)}/{len(ids)})"
                for mk in model_keys
            ]
            out.append(
                f"| {factor} | {lvl} | {len(ids)} | {pct(esc)} | " + " | ".join(cells) + " |"
            )
    out.append("")
    return "\n".join(out) + "\n"


def v14_gate(accs: dict[str, float]) -> str:
    valid = {k: v for k, v in accs.items() if not math.isnan(v)}
    if len(valid) != len(accs) or not valid:
        verdict, why = "INCOMPLETE", "a model has no accuracy"
    else:
        best_k = max(sorted(valid), key=lambda k: valid[k])
        worst_k = min(sorted(valid), key=lambda k: valid[k])
        ok = valid[best_k] <= 0.95 and valid[worst_k] >= 0.50
        verdict = "PASS" if ok else "FAIL"
        why = (
            f"best {best_k} {pct(valid[best_k])} (must be <= 95%), "
            f"worst {worst_k} {pct(valid[worst_k])} (must be >= 50%)"
        )
    return (
        "## V-14 gate\n\n"
        f"Gate (PRD V-14): best contestant accuracy <= 95% and worst >= 50%. **{verdict}**: {why}.\n"
    )


def render(
    cases_path: Path,
    results_dir: Path,
    models: dict[str, ModelSpec],
    budget: Budget,
    model_keys: list[str],
    prompt_version: str = PROMPT_VERSION,
    kind: str = "s1",
) -> str:
    calibration = kind == "calibration"
    cases = [
        json.loads(x) for x in cases_path.read_text(encoding="utf-8").splitlines() if x.strip()
    ]
    truth = {c["case_id"]: c["truth"] for c in cases}
    stats = {
        mk: model_stats(mk, load_rows(results_dir / f"{mk}.jsonl"), truth, prompt_version)
        for mk in model_keys
    }
    n_esc = sum(t["decision"] == "ESCALATE" for t in truth.values())
    incomplete = {mk: s.missing for mk, s in stats.items() if s.missing}

    out: list[str] = []
    w = out.append
    if calibration:
        w(f"# Namesake V-14 calibration ({len(cases)} hardened cases, PRD r6)\n")
    else:
        w(f"# Namesake S-1 results ({len(cases)}-case end-to-end slice)\n")
    w(
        f"Generated by `bench report` from `{cases_path.as_posix()}` and "
        f"`{results_dir.as_posix()}/*.jsonl`. Do not edit by hand.\n"
    )
    if incomplete:
        w(f"**INCOMPLETE:** cases with no result row (counted as wrong): {incomplete}.\n")
    w(
        f"Cases: {len(cases)} ({n_esc} ESCALATE, {len(cases) - n_esc} CLEAR). Rows used: run 0 at "
        f"prompt version `{prompt_version}`; other rows are excluded and counted below. Errors, parse "
        "failures and missing rows count as wrong (FR-8).\n"
    )
    w(
        f"Intervals are Wilson 95% on {len(cases)} independent cases (one run each). The "
        "case-clustered bootstrap of FR-4 comes in S-5.\n"
    )

    w("## Accuracy\n")
    w(
        "| Model | Pinned ID (served version) | Cases | Decision accuracy (95% CI) | Escalation recall | "
        "Clear rate | Identity acc. (per article) | Risk acc. (per article) |"
    )
    w("|---|---|---|---|---|---|---|---|")
    accs = {}
    for mk, s in stats.items():
        acc = s.correct / s.n if s.n else math.nan
        accs[mk] = acc
        lo, hi = wilson(s.correct, s.n)
        served = ", ".join(sorted(set(s.versions))) or "n/a"
        w(
            f"| {mk} | `{models[mk].model_id}` ({served}) | {s.n} | {pct(acc)} ({pct(lo)}–{pct(hi)}) | "
            f"{pct(s.esc_hit / s.esc_total if s.esc_total else math.nan)} ({s.esc_hit}/{s.esc_total}) | "
            f"{pct(s.clr_hit / s.clr_total if s.clr_total else math.nan)} ({s.clr_hit}/{s.clr_total}) | "
            f"{pct(s.ident_hit / s.art_total if s.art_total else math.nan)} | "
            f"{pct(s.risk_hit / s.art_total if s.art_total else math.nan)} |"
        )
    w("")

    w("## Reliability\n")
    w(
        "| Model | Provider errors | Parse failures | Parse-failure rate | Missing rows | Excluded rows |"
    )
    w("|---|---|---|---|---|---|")
    for mk, s in stats.items():
        w(
            f"| {mk} | {s.errors} | {s.parse_failures} | "
            f"{pct(s.parse_failures / s.n if s.n else math.nan)} | {s.missing} | {s.excluded} |"
        )
    w("")

    w("## Tokens, cost and latency per call\n")
    w(
        "Latency is the final attempt only (retries and backoff excluded). Cost per call includes "
        "every attempt.\n"
    )
    w(
        "| Model | Price in/out ($/1M) | Mean input tok | Mean output tok (incl. thinking) | "
        "p95 / max output tok | Mean cost/call | Max cost/call | Run total | p50 / p95 latency |"
    )
    w("|---|---|---|---|---|---|---|---|---|")
    for mk, s in stats.items():
        m = models[mk]
        mean_in = statistics.fmean(s.in_tokens) if s.in_tokens else math.nan
        mean_out = statistics.fmean(s.out_tokens) if s.out_tokens else math.nan
        w(
            f"| {mk} | {_price(m.price_in)} / {_price(m.price_out)} | {mean_in:,.0f} | {mean_out:,.0f} | "
            f"{quantile(s.out_tokens, 0.95):,.0f} / {max(s.out_tokens, default=0):,} | "
            f"{usd(statistics.fmean(s.costs)) if s.costs else 'n/a'} | "
            f"{usd(max(s.costs, default=0.0))} | {usd(sum(s.costs))} | "
            f"{quantile(s.latencies, 0.5) / 1000:.1f}s / {quantile(s.latencies, 0.95) / 1000:.1f}s |"
        )
    w("")

    # ---- extrapolation
    w("## Extrapolated full-run cost vs caps\n")
    w(
        f"Contestants: mean cost per call × {FULL_RUNS * FULL_CASES:,} calls "
        f"({FULL_RUNS} runs × {FULL_CASES} cases). Grading (FR-3, D-7): {GRADED_NOTES} notes by "
        f"`{GRADER_KEY}` and {CROSS_GRADED_NOTES} by `{CROSS_GRADER_KEY}`, each assumed to cost one "
        f"contestant call of that model. S-2 prose: ~{PROSE_ARTICLES_EST} articles × "
        f"{PROSE_ATTEMPTS_EST:g} attempts (high: × {PROSE_ATTEMPTS_MAX}, the FR-9 maximum), each "
        "assumed to cost one DeepSeek contestant call. The high estimate uses the max cost per "
        "call seen here. Not modelled: S-3 prompts are built from longer LLM prose (S-2), so input "
        "tokens per call will rise somewhat.\n"
    )
    w(
        f"Usable budget: the ledger refuses a call when spent + in-flight worst cases would pass "
        f"the cap, so a run at concurrency {CONCURRENCY} stops about {CONCURRENCY} × (largest "
        "per-call reservation) short of the cap. A projection must fit under that usable figure.\n"
    )
    mean_cost = {mk: statistics.fmean(s.costs) if s.costs else 0.0 for mk, s in stats.items()}
    max_cost = {mk: max(s.costs, default=0.0) for mk, s in stats.items()}
    lines: dict[str, list[tuple[str, float, float]]] = {b: [] for b in budget.caps}
    for mk in model_keys:
        n = FULL_RUNS * FULL_CASES
        lines[models[mk].bucket].append(
            (f"S-3 contestant {mk} ({n:,} calls)", mean_cost[mk] * n, max_cost[mk] * n)
        )
    if GRADER_KEY in mean_cost:
        lines[models[GRADER_KEY].bucket].append(
            (
                f"S-4 grader {GRADER_KEY} ({GRADED_NOTES} calls)",
                mean_cost[GRADER_KEY] * GRADED_NOTES,
                max_cost[GRADER_KEY] * GRADED_NOTES,
            )
        )
    if CROSS_GRADER_KEY in mean_cost:
        b = models[CROSS_GRADER_KEY].bucket
        lines[b].append(
            (
                f"S-4 cross-grader {CROSS_GRADER_KEY} ({CROSS_GRADED_NOTES} calls)",
                mean_cost[CROSS_GRADER_KEY] * CROSS_GRADED_NOTES,
                max_cost[CROSS_GRADER_KEY] * CROSS_GRADED_NOTES,
            )
        )
        lines[b].append(
            (
                f"S-2 prose via {CROSS_GRADER_KEY} (~{PROSE_ARTICLES_EST} articles)",
                mean_cost[CROSS_GRADER_KEY] * PROSE_ARTICLES_EST * PROSE_ATTEMPTS_EST,
                max_cost[CROSS_GRADER_KEY] * PROSE_ARTICLES_EST * PROSE_ATTEMPTS_MAX,
            )
        )
    from_ledger = ledger_totals(budget.ledger_path)
    results_spend = {
        b: sum(sum(s.costs) for mk, s in stats.items() if models[mk].bucket == b)
        for b in budget.caps
    }
    spent = {
        b: (from_ledger or {}).get(b, 0.0) if from_ledger else results_spend[b] for b in budget.caps
    }
    spent_label = (
        "Spent to date (ledger)" if from_ledger is not None else "S-1 spend (results rows)"
    )
    est_in_max = max((estimate_input_tokens(*build_prompt(c)) for c in cases), default=0)
    reserve = {b: 0.0 for b in budget.caps}
    for mk in model_keys:
        m = models[mk]
        if m.price_in is not None and m.price_out is not None:
            r = (est_in_max * m.price_in + max_output_tokens(m) * m.price_out) / 1e6
            reserve[m.bucket] = max(reserve[m.bucket], r)
    w("| Bucket | Item | Estimate | High estimate |")
    w("|---|---|---|---|")
    for b, cap in budget.caps.items():
        for label, est, hi in lines[b]:
            w(f"| {b} | {label} | {usd(est)} | {usd(hi)} |")
        tot = spent[b] + sum(e for _, e, _ in lines[b])
        tot_hi = spent[b] + sum(h for _, _, h in lines[b])
        usable = cap - CONCURRENCY * reserve[b]
        verdict = "fits" if tot <= usable else "does not fit"
        w(f"| {b} | {spent_label} | {usd(spent[b])} | {usd(spent[b])} |")
        w(
            f"| {b} | Usable budget: cap ${cap:.2f} − {CONCURRENCY} × max reservation "
            f"{usd(reserve[b])} | {usd(usable)} | {usd(usable)} |"
        )
        w(
            f"| **{b}** | **Projected total vs usable budget** | **{usd(tot)} ({100 * tot / cap:.0f}% "
            f"of cap, {verdict})** | **{usd(tot_hi)} ({100 * tot_hi / cap:.0f}% of cap)** |"
        )
    w("")

    if calibration:
        w(factor_table(cases, results_dir, model_keys, prompt_version))
        w(v14_gate(accs))
        return "\n".join(out).rstrip("\n") + "\n"
    w(projection_options(stats, models, budget, spent, reserve, model_keys))

    w("## D-9 calibration rule\n")
    outcome, why = d9_outcome(accs)
    w(f"Rule outcome: **{outcome}**: {why}.\n")
    w(
        "Rule (PRD D-9): if the best model is > 95% accurate, add harder factors before S-2; if the "
        "worst is < 50%, check the prompt and labeler first; otherwise proceed.\n"
    )
    return "\n".join(out).rstrip("\n") + "\n"
