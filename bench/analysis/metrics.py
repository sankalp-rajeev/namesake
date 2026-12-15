"""Compute every report metric and the grader-vs-human agreement from loaded inputs.

The output of :func:`compute` is a plain dict that is written verbatim to
``report/results.json`` and is the only thing the markdown, the figures and the publish step read.

Definitions (also printed in the report's Method section):
- A call is correct when its parsed decision equals the truth decision. Provider errors
  and parse failures count as wrong.
- Per-case accuracy = correct runs / runs present for that case. Accuracy = mean over
  cases of per-case accuracy. Every CI is a 95% percentile bootstrap over cases.
- Escalation recall / clear rate: accuracy restricted to true-ESCALATE / true-CLEAR cases.
- Run-to-run sd: sample sd (ddof=1) of the per-run accuracies.
- Flip rate: share of cases with >= 2 valid decisions whose valid decisions include both
  ESCALATE and CLEAR. Runs without a valid decision are left out of the flip test.
- Per-article identity / risk accuracy: share of (article, run) pairs where the model's
  answer for that evidence_id equals the truth; a missing answer counts as wrong.
- Parse-failure rate: share of result rows with ``parse_error`` or cut off at the output
  limit (``finish_reason``). Error rate: share of rows with ``error``.
- Cost per 1,000 alerts: 1,000 x mean cost_usd per call (one call triages one alert).
- Latency p50/p95: over rows without a provider error.
"""

from __future__ import annotations

import itertools
import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field

import numpy as np

from bench.analysis import stats
from bench.analysis.inputs import DECISIONS, FACTOR_LEVELS, IDENTITIES, Inputs, ReportConfig

SCHEMA_VERSION = 1
FR6_ERROR_TARGET = 0.02
FR6_RETRIES, FR6_TIMEOUT_S = 4, 120  # client retries and timeout, quoted in the report text
KAPPA_THRESHOLD = 0.6  # min grader-vs-human kappa for the grader to be used
NANO = 10**9  # cost_usd is summed as integer nano-dollars so the bootstrap stays exact
CRITERIA = ("faithful_to_file", "states_reason", "cites_decisive_evidence", "no_invented_facts")
CASE_STREAM, KAPPA_STREAM = 0, 1  # independent, fixed RNG streams under stats.SEED
# finish_reason values meaning "stopped at the output-token limit" (Gemini / OpenAI-style)
TRUNCATED = {"max_tokens", "length", "finish_reason_max_tokens"}


def _truncated(r: dict) -> bool:
    fr = r.get("finish_reason")
    return isinstance(fr, str) and fr.strip().lower() in TRUNCATED


def _r(x: float | None, digits: int = 6) -> float | None:
    return None if x is None else round(float(x), digits)


def _pending(reason: str) -> dict:
    return {"status": "pending", "reason": reason}


def near_threshold(x: float, threshold: float, digits: int = 3) -> str:
    """x with enough decimals that it never prints as the threshold it is compared with
    (0.5996 < 0.6 prints '0.5996', not '0.600')."""
    for d in range(digits, 10):
        if round(x, d) != threshold or x == threshold:
            return f"{x:.{d}f}".replace("-", "−")
    return f"{x:.10f}"


def _src_reason(kind: str, src) -> str:
    """'results results/x.jsonl: invalid (record 3: cost_usd is not a number)'."""
    return f"{kind} {src.path}: {src.status}" + (f" ({src.detail})" if src.detail else "")


def _valid_decision(parsed) -> str | None:
    if isinstance(parsed, dict) and parsed.get("decision") in DECISIONS:
        return parsed["decision"]
    return None


def _answers(parsed) -> dict[str, dict]:
    out: dict[str, dict] = {}
    if isinstance(parsed, dict) and isinstance(parsed.get("articles"), list):
        for a in parsed["articles"]:
            if isinstance(a, dict) and isinstance(a.get("evidence_id"), str):
                out.setdefault(a["evidence_id"], a)
    return out


def _cost(r: dict) -> float:
    """cost_usd of a validated row (inputs rejects non-finite or negative values)."""
    c = r.get("cost_usd")
    return float(c) if isinstance(c, int | float) and not isinstance(c, bool) else 0.0


def _int_field(r: dict, key: str) -> int | None:
    v = r.get(key)
    if isinstance(v, bool) or not isinstance(v, int | float):
        return None
    try:
        return int(v) if math.isfinite(v) and v >= 0 else None
    except OverflowError:
        return None


@dataclass
class Tally:
    """Per-case integer tallies for one contestant, indexed like ``cases``."""

    n: int
    runs: np.ndarray = field(init=False)
    correct: np.ndarray = field(init=False)
    flip_eligible: np.ndarray = field(init=False)
    flipped: np.ndarray = field(init=False)
    art_pairs: np.ndarray = field(init=False)
    ident_hit: np.ndarray = field(init=False)
    risk_hit: np.ndarray = field(init=False)
    parse_fail: np.ndarray = field(init=False)
    truncated: np.ndarray = field(init=False)
    errors: np.ndarray = field(init=False)
    cost_nano: np.ndarray = field(init=False)
    ident_class_pairs: dict[str, np.ndarray] = field(init=False)
    ident_class_hit: dict[str, np.ndarray] = field(init=False)
    per_run: dict[int, list[int]] = field(default_factory=dict)  # run_idx -> [correct, rows]
    latencies: list[int] = field(default_factory=list)
    in_tokens: list[int] = field(default_factory=list)
    out_tokens: list[int] = field(default_factory=list)
    costs: list[float] = field(default_factory=list)
    run0_notes: dict[str, bool] = field(default_factory=dict)  # case_id -> has a note
    checks: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name in (
            "runs",
            "correct",
            "flip_eligible",
            "flipped",
            "art_pairs",
            "ident_hit",
            "risk_hit",
            "parse_fail",
            "truncated",
            "errors",
            "cost_nano",
        ):
            setattr(self, name, np.zeros(self.n, dtype=np.int64))
        self.ident_class_pairs = {k: np.zeros(self.n, dtype=np.int64) for k in IDENTITIES}
        self.ident_class_hit = {k: np.zeros(self.n, dtype=np.int64) for k in IDENTITIES}


def tally(
    mk: str,
    rows: list[dict],
    cases: list[dict],
    prompt_version: str | None = None,
    runs_expected: int | None = None,
) -> Tally:
    """Tally one contestant's rows.

    Only rows at ``prompt_version`` count (when given): the runner appends rows for a new
    prompt version after the old ones, so version selection must come before de-duplication.
    Run indices outside ``range(runs_expected)`` are counted and left out.
    """
    pos = {c["case_id"]: i for i, c in enumerate(cases)}
    t = Tally(len(cases))
    seen: set[tuple[str, int]] = set()
    unknown_case = duplicates = key_mismatch = other_prompt = bad_run = 0
    versions: Counter = Counter()
    finish: Counter = Counter()
    thinking: Counter = Counter()
    prompt_versions = Counter(str(r.get("prompt_version")) for r in rows)  # over every row
    decided: dict[int, set[str]] = defaultdict(set)
    valid: Counter = Counter()
    for r in rows:
        cid, run_idx = r["case_id"], r["run_idx"]
        if prompt_version is not None and str(r.get("prompt_version")) != prompt_version:
            other_prompt += 1
            continue
        if cid not in pos:
            unknown_case += 1
            continue
        if run_idx < 0 or (runs_expected is not None and run_idx >= runs_expected):
            bad_run += 1
            continue
        if (cid, run_idx) in seen:  # resume should prevent these; keep the first, report the rest
            duplicates += 1
            continue
        seen.add((cid, run_idx))
        key_mismatch += r.get("model_key") != mk
        i = pos[cid]
        truth = cases[i]["truth"]
        parsed = r.get("parsed")
        decision = _valid_decision(parsed)
        ok = decision == truth["decision"]
        t.runs[i] += 1
        t.correct[i] += ok
        acc = t.per_run.setdefault(run_idx, [0, 0])
        acc[0] += ok
        acc[1] += 1
        if decision is not None:
            decided[i].add(decision)
            valid[i] += 1
        answers = _answers(parsed)
        for a in truth["articles"]:
            got = answers.get(a["evidence_id"])
            id_ok = got is not None and got.get("identity") == a["identity"]
            rk = None if got is None else got.get("risk_relevant")
            risk_ok = isinstance(rk, bool) and rk == a["risk_relevant"]
            t.art_pairs[i] += 1
            t.ident_hit[i] += id_ok
            t.risk_hit[i] += risk_ok
            t.ident_class_pairs[a["identity"]][i] += 1
            t.ident_class_hit[a["identity"]][i] += id_ok
        cut = _truncated(r)
        t.truncated[i] += cut
        t.parse_fail[i] += r.get("parse_error") is not None or cut
        finish[str(r.get("finish_reason"))] += 1
        thinking[str(r.get("thinking"))] += 1
        is_error = r.get("error") is not None
        t.errors[i] += is_error
        cost = _cost(r)
        t.costs.append(cost)
        t.cost_nano[i] += round(cost * NANO)
        if not is_error:
            for key, bucket in (
                ("latency_ms", t.latencies),
                ("input_tokens", t.in_tokens),
                ("output_tokens", t.out_tokens),
            ):
                v = _int_field(r, key)
                if v is not None:
                    bucket.append(v)
        if run_idx == 0:
            t.run0_notes[cid] = isinstance(parsed, dict) and isinstance(
                parsed.get("case_note"), str
            )
        if r.get("model_version"):
            versions[str(r["model_version"])] += 1
    for i, ds in decided.items():
        t.flip_eligible[i] = valid[i] >= 2
        t.flipped[i] = valid[i] >= 2 and len(ds) > 1
    runs_seen = sorted(t.per_run)
    used = int(t.runs.sum())
    n_runs = (
        runs_expected if runs_expected is not None else (max(runs_seen) + 1 if runs_seen else 0)
    )
    expected = len(cases) * n_runs
    t.checks = {
        "rows_in_file": len(rows),
        "rows_used": used,
        "rows_other_prompt_version": other_prompt,
        "rows_unknown_case": unknown_case,
        "rows_unexpected_run_idx": bad_run,
        "rows_duplicate_key": duplicates,
        "rows_model_key_mismatch": key_mismatch,
        "run_indices": runs_seen,
        "missing_run_indices": [k for k in range(n_runs) if k not in t.per_run],
        "rows_expected": expected,
        "rows_missing": expected - used,
        "complete": used == expected and bad_run == 0 and duplicates == 0 and n_runs > 0,
        "cases_with_no_rows": int(np.count_nonzero(t.runs == 0)),
        "model_versions": dict(sorted(versions.items())),
        "mixed_model_versions": len(versions) > 1,
        "rows_without_model_version": used - sum(versions.values()),
        "prompt_versions": dict(sorted(prompt_versions.items())),
        "finish_reasons": dict(sorted(finish.items())),
        "thinking_settings": dict(sorted(thinking.items())),
    }
    return t


def _scaled(e: stats.Est, k: float) -> dict:
    d = e.to_json()
    for key in ("est", "lo", "hi"):
        if d[key] is not None:
            d[key] = round(d[key] * k, 6)
    return d


def model_metrics(t: Tally, W, esc: np.ndarray) -> dict:
    rows = int(t.runs.sum())
    run_accs = [c / n for _, (c, n) in sorted(t.per_run.items()) if n]
    errors = int(t.errors.sum())
    # mean cost per call in nano-dollars, as a ratio of integer sums; x 1000 / 1e9 = $/1K
    per_call = stats.ratio(W, t.cost_nano, t.runs)
    acc = stats.mean_of_case_rates(W, t.correct, t.runs)
    out = {
        "status": "ok",
        "complete": t.checks["complete"],
        "rows": rows,
        "cases": int(np.count_nonzero(t.runs)),
        "runs": len(t.per_run),
        "accuracy": acc.to_json(),
        "escalation_recall": stats.mean_of_case_rates(W, t.correct, t.runs, esc).to_json(),
        "clear_rate": stats.mean_of_case_rates(W, t.correct, t.runs, ~esc).to_json(),
        "per_run_accuracy": {
            str(k): {"accuracy": _r(c / n), "rows": n} for k, (c, n) in sorted(t.per_run.items())
        },
        "run_sd": _r(stats.sample_sd(run_accs)),
        "flip_rate": stats.ratio(W, t.flipped, t.flip_eligible).to_json(),
        "flip_cases": int(t.flipped.sum()),
        "identity_accuracy": stats.ratio(W, t.ident_hit, t.art_pairs).to_json(),
        "risk_accuracy": stats.ratio(W, t.risk_hit, t.art_pairs).to_json(),
        "identity_accuracy_by_truth": {
            k: stats.ratio(W, t.ident_class_hit[k], t.ident_class_pairs[k]).to_json()
            for k in IDENTITIES
        },
        "parse_failures": int(t.parse_fail.sum()),
        "truncated": int(t.truncated.sum()),
        "parse_failure_rate": stats.ratio(W, t.parse_fail, t.runs).to_json(),
        "errors": errors,
        "error_rate": stats.ratio(W, t.errors, t.runs).to_json(),
        "error_rate_within_fr6_target": (errors / rows <= FR6_ERROR_TARGET) if rows else None,
        "cost_total_usd": _r(math.fsum(t.costs), 8),
        "cost_per_1k_alerts_usd": _scaled(per_call, 1000 / NANO),
        "latency_ms": {
            "p50": _r(stats.quantile(t.latencies, 0.50), 1),
            "p95": _r(stats.quantile(t.latencies, 0.95), 1),
            "n": len(t.latencies),
        },
        "tokens": {
            "mean_input": _r(math.fsum(t.in_tokens) / len(t.in_tokens), 1) if t.in_tokens else None,
            "mean_output": _r(math.fsum(t.out_tokens) / len(t.out_tokens), 1)
            if t.out_tokens
            else None,
            "max_output": max(t.out_tokens, default=None),
        },
        "data_checks": t.checks,
    }
    # A case bootstrap of an estimate at exactly 0% or 100% is a single point. Give a Wilson
    # interval over cases (every case all-right or all-wrong, so k is a case count) as a
    # clearly labelled reference so the report never implies there is no uncertainty.
    if acc.est in (0.0, 1.0) and acc.lo == acc.hi:
        k = acc.n if acc.est == 1.0 else 0
        lo, hi = stats.wilson(k, acc.n)
        out["accuracy_wilson_reference"] = {"k": k, "n": acc.n, "lo": _r(lo), "hi": _r(hi)}
    return out


def dataset_summary(cases: list[dict]) -> dict:
    decisions = Counter(c["truth"]["decision"] for c in cases)
    identities = Counter(a["identity"] for c in cases for a in c["truth"]["articles"])
    factors = {}
    for f in _present_factors(cases):
        counts = Counter(c["factors"][f] for c in cases)
        factors[f] = {lv: counts.get(lv, 0) for lv in _levels(f, counts)}
    return {
        "status": "ok",
        "cases": len(cases),
        "escalate": decisions.get("ESCALATE", 0),
        "clear": decisions.get("CLEAR", 0),
        "escalate_share": _r(decisions.get("ESCALATE", 0) / len(cases)),
        "articles": sum(identities.values()),
        "articles_by_truth_identity": {k: identities.get(k, 0) for k in IDENTITIES},
        "risk_relevant_articles": sum(
            a["risk_relevant"] for c in cases for a in c["truth"]["articles"]
        ),
        "factor_counts": factors,
    }


def _present_factors(cases: list[dict]) -> list[str]:
    """Contract factors this case file has (all cases share one factor set)."""
    return [f for f in FACTOR_LEVELS if cases and f in cases[0]["factors"]]


def _levels(factor: str, counts: Counter) -> list[str]:
    known = list(FACTOR_LEVELS[factor])
    extra = sorted(k for k in counts if k not in known)
    return known + extra


def factor_metrics(cases: list[dict], tallies: dict[str, Tally], W) -> dict:
    out = {}
    for f in _present_factors(cases):
        values = np.array([c["factors"][f] for c in cases])
        levels = {}
        for lv in _levels(f, Counter(values.tolist())):
            mask = values == lv
            n = int(mask.sum())
            levels[lv] = {
                "cases": n,
                "models": {
                    mk: stats.mean_of_case_rates(W, t.correct, t.runs, mask).to_json()
                    for mk, t in tallies.items()
                },
            }
        out[f] = levels
    return out


def pairwise(tallies: dict[str, Tally], W) -> list[dict]:
    out = []
    for a, b in itertools.combinations(tallies, 2):
        ta, tb = tallies[a], tallies[b]
        e = stats.paired_difference(W, ta.correct, ta.runs, tb.correct, tb.runs)
        out.append({"a": a, "b": b, "difference": e.to_json(), "ci_excludes_zero": e.excludes_zero})
    return out


# ---------------------------------------------------------------- grader agreement


def _grade_index(rows: list[dict], rubric_version: str | None) -> tuple[dict[tuple, dict], dict]:
    """Grades at ``rubric_version`` keyed by note. Re-grades under a new rubric are appended
    after the old rows, so the version is selected before de-duplication."""
    idx: dict[tuple, dict] = {}
    dup = errors = other = 0
    rubric = Counter(str(r.get("rubric_version")) for r in rows)  # over every row
    versions: Counter = Counter()
    temps: Counter = Counter()
    for r in rows:
        if rubric_version is not None and str(r.get("rubric_version")) != rubric_version:
            other += 1
            continue
        key = (r["case_id"], r["model_key"], r["run_idx"])
        if key in idx:
            dup += 1
            continue
        idx[key] = r
        errors += r.get("error") is not None
        if r.get("grader_version"):
            versions[str(r["grader_version"])] += 1
        temps[str(r.get("temperature_applied"))] += 1
    return idx, {
        "rows": len(rows),
        "rows_other_rubric_version": other,
        "duplicate_keys": dup,
        "error_rows": errors,
        "rubric_versions": dict(sorted(rubric.items())),
        "grader_versions": dict(sorted(versions.items())),
        "temperature_applied": dict(sorted(temps.items())),
    }


def grader_agreement(inp: Inputs, cfg: ReportConfig) -> dict:
    if not inp.labels_src.ok:
        return _pending(_src_reason("human labels", inp.labels_src))
    labels = {}
    for r in inp.labels:  # first label wins for a repeated key
        labels.setdefault((r["case_id"], r["model_key"], r["run_idx"]), r["overall"])
    label_cases = sorted({k[0] for k in labels})
    cpos = {c: i for i, c in enumerate(label_cases)}
    W = stats.resample_weights(len(label_cases), [stats.SEED, KAPPA_STREAM])
    per_contestant = {mk: sum(k[1] == mk for k in labels) for mk in cfg.contestants}
    # Kappa is defined on the full sample (20 notes per contestant). While human labelling
    # is still in progress, show the numbers but do not apply the rule.
    complete = inp.labels_src.skipped == 0 and all(
        n >= cfg.labels_per_contestant for n in per_contestant.values()
    )
    out: dict = {
        "status": "ok",
        "labelled_notes": len(labels),
        "unlabelled_rows": inp.labels_src.skipped,
        "labelled_per_contestant": per_contestant,
        "labels_expected_per_contestant": cfg.labels_per_contestant,
        "labels_complete": complete,
        "labels_detail": inp.labels_src.detail,
        "rubric_version": cfg.rubric_version,
        "threshold": KAPPA_THRESHOLD,
        "graders": {},
    }
    for gk in dict.fromkeys((cfg.grader, cfg.cross_grader)):
        src = inp.grades_src[gk]
        if not src.ok:
            out["graders"][gk] = _pending(_src_reason("grades", src))
            continue
        rubrics = {str(r.get("rubric_version")) for r in inp.grades[gk]}
        if cfg.rubric_version is None and len(rubrics) > 1:
            out["graders"][gk] = _pending(
                f"grades {src.path}: rows from several rubric versions "
                f"({', '.join(sorted(rubrics))}); set rubric_version in config/report.toml"
            )
            continue
        idx, checks = _grade_index(inp.grades[gk], cfg.rubric_version)
        cells = np.zeros((len(label_cases), 4), dtype=np.int64)
        model_cells = {mk: np.zeros_like(cells) for mk in cfg.contestants}
        unmatched = grade_errors = 0
        for key, human in sorted(labels.items()):
            g = idx.get(key)
            if g is None:
                unmatched += 1
                continue
            if g.get("error") is not None:  # the grader did not judge this note
                grade_errors += 1
                continue
            cell = {("PASS", "PASS"): 0, ("PASS", "FAIL"): 1, ("FAIL", "PASS"): 2}.get(
                (g["overall"], human), 3
            )
            cells[cpos[key[0]], cell] += 1
            if key[1] in model_cells:
                model_cells[key[1]][cpos[key[0]], cell] += 1
        tot = cells.sum(axis=0)
        n = int(tot.sum())
        gres = {
            "status": "ok" if n else "pending",
            "pairs": n,
            "labels_without_grade": unmatched,
            "labels_with_grader_error": grade_errors,
            "table": {
                "both_pass": int(tot[0]),
                "grader_pass_human_fail": int(tot[1]),
                "grader_fail_human_pass": int(tot[2]),
                "both_fail": int(tot[3]),
            },
            "raw_agreement": _r((tot[0] + tot[3]) / n) if n else None,
            "kappa": stats.kappa(W, cells).to_json(),
            "kappa_per_contestant": {
                mk: stats.kappa(W, mc).to_json() for mk, mc in model_cells.items()
            },
            "grade_checks": checks,
        }
        if not n:
            gres["reason"] = "no labelled note has a usable grade from this grader"
        out["graders"][gk] = gres
    main = out["graders"].get(cfg.grader, {})
    k = main.get("kappa", {}).get("est") if main.get("status") == "ok" else None
    if not complete:
        verdict = "provisional"
    elif k is None:
        verdict = "not_validated"
    else:
        verdict = "reliable" if k >= KAPPA_THRESHOLD else "not_reliable"
    out["grader_verdict"] = verdict
    out["grader_reliable"] = {"reliable": True, "not_reliable": False}.get(verdict)
    out["rule"] = (
        f"{cfg.grader} κ = {near_threshold(k, KAPPA_THRESHOLD)} "
        f"{'≥' if k >= KAPPA_THRESHOLD else '<'} {KAPPA_THRESHOLD}"
        if k is not None
        else f"{cfg.grader} κ is not available"
    )
    # Per-contestant kappa below the threshold (possible self-preference) is flagged, not
    # used to switch the note-quality source (the rule applies to overall kappa).
    out["contestants_below_threshold"] = (
        [
            mk
            for mk, e in main["kappa_per_contestant"].items()
            if per_contestant.get(mk) and (e["est"] is None or e["est"] < KAPPA_THRESHOLD)
        ]
        if main.get("status") == "ok"
        else []
    )
    return out


def note_quality(inp: Inputs, cfg: ReportConfig, agreement: dict, tallies: dict, W) -> dict:
    """Note PASS rate per contestant. Grader-based only if the grader passed the kappa rule."""
    if agreement.get("status") == "ok" and agreement["grader_verdict"] == "provisional":
        return _pending(
            f"waiting for the owner's note labels ({agreement['labelled_notes']} labelled, "
            f"{agreement['unlabelled_rows']} not yet; the κ rule decides the source)"
        )
    if agreement.get("status") == "ok" and agreement.get("grader_reliable"):
        src = inp.grades_src[cfg.grader]
        if not src.ok or not tallies:
            return _pending("grader grades or contestant results unavailable")
        idx, _ = _grade_index(inp.grades[cfg.grader], cfg.rubric_version)
        cases = inp.cases
        per_model = {}
        for mk, t in tallies.items():
            n = len(cases)
            num = np.zeros(n, dtype=np.int64)
            den = np.zeros(n, dtype=np.int64)
            crit = {c: np.zeros(n, dtype=np.int64) for c in CRITERIA}
            no_note = ungraded = 0
            for i, c in enumerate(cases):
                has_note = t.run0_notes.get(c["case_id"])
                if has_note is None:
                    continue  # no run-0 result for this case
                g = idx.get((c["case_id"], mk, 0))
                if not has_note:  # nothing to grade: the note fails every criterion...
                    if g is None:  # ...if it is in the grader's scope (it grades only a sample)
                        ungraded += 1
                        continue
                    den[i], no_note = 1, no_note + 1
                    continue
                if g is None or g.get("error") is not None:
                    ungraded += 1
                    continue
                den[i] = 1
                num[i] = g["overall"] == "PASS"
                gc = g.get("criteria") if isinstance(g.get("criteria"), dict) else {}
                for name in CRITERIA:
                    crit[name][i] = gc.get(name) is True
            per_model[mk] = {
                "pass_rate": stats.ratio(W, num, den).to_json(),
                "criteria": {name: stats.ratio(W, crit[name], den).to_json() for name in CRITERIA},
                "notes_missing": no_note,
                "ungraded": ungraded,
            }
        return {"status": "ok", "source": "grader", "grader": cfg.grader, "models": per_model}
    if agreement.get("status") != "ok":
        return _pending("human labels unavailable, and the grader is not validated without them")
    labels = {}
    for r in inp.labels:
        labels.setdefault((r["case_id"], r["model_key"], r["run_idx"]), r["overall"])
    label_cases = sorted({k[0] for k in labels})
    cpos = {c: i for i, c in enumerate(label_cases)}
    Wk = stats.resample_weights(len(label_cases), [stats.SEED, KAPPA_STREAM])
    per_model = {}
    for mk in cfg.contestants:
        num = np.zeros(len(label_cases), dtype=np.int64)
        den = np.zeros(len(label_cases), dtype=np.int64)
        for (cid, m, _), v in labels.items():
            if m == mk:
                den[cpos[cid]] += 1
                num[cpos[cid]] += v == "PASS"
        per_model[mk] = {"pass_rate": stats.ratio(Wk, num, den).to_json()}
    return {"status": "ok", "source": "human", "models": per_model}


# ---------------------------------------------------------------- spend


def spend(inp: Inputs, cfg: ReportConfig) -> dict:
    if not inp.ledger_src.ok:
        return _pending(_src_reason("ledger", inp.ledger_src))
    buckets = {}
    for b in sorted(set(cfg.caps) | {r["bucket"] for r in inp.ledger}):
        rows = [r for r in inp.ledger if r["bucket"] == b]
        spent = math.fsum(float(r["cost_usd"]) for r in rows)
        purposes = sorted({str(r.get("purpose")) for r in rows})
        models = sorted({str(r.get("model_key")) for r in rows})
        cap = cfg.caps.get(b)
        buckets[b] = {
            "cap_usd": cap,
            "spent_usd": _r(spent, 6),
            "share_of_cap": _r(spent / cap) if cap else None,
            "within_cap": spent <= cap if cap is not None else None,
            "calls": len(rows),
            "estimated_rows": sum(r.get("estimated") is True for r in rows),
            "by_purpose": {
                p: _r(
                    math.fsum(float(r["cost_usd"]) for r in rows if str(r.get("purpose")) == p), 6
                )
                for p in purposes
            },
            "by_model": {
                m: _r(
                    math.fsum(float(r["cost_usd"]) for r in rows if str(r.get("model_key")) == m), 6
                )
                for m in models
            },
        }
    return {"status": "ok", "buckets": buckets}


# ---------------------------------------------------------------- top level


def compute(inp: Inputs, cfg: ReportConfig) -> dict:
    sources = {
        "cases": inp.cases_src.to_json(),
        "results": {mk: s.to_json() for mk, s in inp.results_src.items()},
        "grades": {gk: s.to_json() for gk, s in inp.grades_src.items()},
        "labels": inp.labels_src.to_json(),
        "ledger": inp.ledger_src.to_json(),
    }
    out: dict = {
        "schema_version": SCHEMA_VERSION,
        "title": cfg.title,
        "design": {
            "contestants": list(cfg.contestants),
            "grader": cfg.grader,
            "cross_grader": cfg.cross_grader,
            **({"cross_grader_partial": True} if cfg.cross_grader_partial else {}),
            **(
                {"thinking_comparison": list(cfg.thinking_comparison)}
                if cfg.thinking_comparison
                else {}
            ),
            **(
                {
                    "grading_suspension": {
                        "date": cfg.suspension[0],
                        "project": cfg.suspension[1],
                    }
                }
                if cfg.suspension
                else {}
            ),
            "bootstrap": {
                "resamples": stats.RESAMPLES,
                "seed": stats.SEED,
                "ci_level": stats.CI_LEVEL,
                "method": "percentile bootstrap, resampling cases (case-clustered)",
            },
            "runs": cfg.runs,
            "prompt_version": cfg.prompt_version,
            "rubric_version": cfg.rubric_version,
            "labels_per_contestant": cfg.labels_per_contestant,
            "kappa_threshold": KAPPA_THRESHOLD,
            "fr6_error_target": FR6_ERROR_TARGET,
            "fr6_retries": FR6_RETRIES,
            "fr6_timeout_s": FR6_TIMEOUT_S,
            "caps_usd": dict(sorted(cfg.caps.items())),
        },
        "inputs": sources,
    }
    cases = inp.cases
    if not inp.cases_src.ok:
        reason = _src_reason("cases", inp.cases_src)
        out["dataset"] = _pending(reason)
        out["models"] = {mk: _pending(reason) for mk in cfg.contestants}
        out["pairwise"] = _pending(reason)
        out["factors"] = _pending(reason)
        tallies: dict[str, Tally] = {}
        W = None
    else:
        out["dataset"] = dataset_summary(cases)
        W = stats.resample_weights(len(cases), [stats.SEED, CASE_STREAM])
        esc = np.array([c["truth"]["decision"] == "ESCALATE" for c in cases])
        tallies = {}
        models = {}
        for mk in cfg.contestants:
            src = inp.results_src[mk]
            if not src.ok:
                models[mk] = _pending(_src_reason("results", src))
                continue
            pv = {str(r.get("prompt_version")) for r in inp.results[mk]}
            if cfg.prompt_version is None and len(pv) > 1:
                models[mk] = _pending(
                    f"results {src.path}: rows from several prompt versions "
                    f"({', '.join(sorted(pv))}); set prompt_version in config/report.toml"
                )
                continue
            t = tally(mk, inp.results[mk], cases, cfg.prompt_version, cfg.runs)
            if not t.runs.any():
                c = t.checks
                if c["rows_other_prompt_version"] == c["rows_in_file"]:
                    found = ", ".join(c["prompt_versions"])
                    why = f"no rows at prompt version {cfg.prompt_version} (found: {found})"
                else:
                    why = "no usable rows match the case file"
                models[mk] = _pending(f"results {src.path}: {why}")
                models[mk]["data_checks"] = t.checks
                continue
            tallies[mk] = t
            models[mk] = model_metrics(t, W, esc)
        out["models"] = models
        if len(tallies) >= 2:
            out["pairwise"] = {"status": "ok", "pairs": pairwise(tallies, W)}
        else:
            out["pairwise"] = _pending("needs results for at least two contestants")
        out["factors"] = (
            {"status": "ok", "by_factor": factor_metrics(cases, tallies, W)}
            if tallies
            else _pending("no contestant results")
        )
    agreement = grader_agreement(inp, cfg)
    out["grader_agreement"] = agreement
    out["note_quality"] = note_quality(inp, cfg, agreement, tallies, W)
    out["spend"] = spend(inp, cfg)
    return out
