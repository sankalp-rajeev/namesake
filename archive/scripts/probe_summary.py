"""Write archive/results/probe/SUMMARY.md for the cheaper-setup probe (branch probe-cheap).

Not part of the benchmark report. Reads only committed files: the 60 cases of the second
calibration attempt, archive/results/probe/*.jsonl, archive/results/s2_calibration2/*.jsonl
(the benchmark contestants on the same cases, for comparison) and the ledger. Deterministic:
rerun gives byte-identical output.

    uv run python archive/scripts/probe_summary.py
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from bench.analysis.s1_report import wilson
from bench.config import ROOT
from bench.gen.build import FACTOR_LEVELS, naive_age, plan_cases
from bench.gen.label import age_on

CASES = ROOT / "archive/data/cases/s2_calibration2_60.jsonl"
SEED = 20261216
PROBE = ROOT / "archive/results/probe"
BASE = ROOT / "archive/results/s2_calibration2"
LEDGER = ROOT / "ledger/ledger.jsonl"
# The probe's last ledger row; the full run later reused the same case IDs at prompt p3.
LEDGER_UNTIL = "2026-12-15T00:05:42+00:00"
PROBE_KEYS = ("deepseek_flash_nothink", "gemini_flash_lite")
BASE_KEYS = ("gemini_flash", "gemini_pro", "deepseek_flash")
PROMPT_VERSION = "p3"
CLEARING = ("acquittal", "dismissal", "charges_dropped")


def load(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def pct(k: int, n: int) -> str:
    return f"{100 * k / n:.1f}%" if n else "n/a"


def trap_tags(cases: dict[str, dict]) -> dict[tuple[str, str], list[str]]:
    """Article-level trap tags from the generator's own plan (same seed; truth cross-checked)."""
    tags: dict[tuple[str, str], list[str]] = defaultdict(list)
    for plan in plan_cases(len(cases), SEED):
        cid = f"FCB-{plan.index:04d}"
        # The archived cases keep the original rationale wording (fixed later in the generator);
        # decisions, identities and relevance flags must match exactly.
        want = {k: v for k, v in cases[cid]["truth"].items() if k != "rationale"}
        got = {k: v for k, v in plan.truth.to_json().items() if k != "rationale"}
        assert got == want, cid
        cust = plan.customer
        for d in plan.drafts:
            s, pub = d.stated, d.published
            cust_age = age_on(cust.dob, pub)
            if s.age is not None:
                sop = abs(s.age - cust_age) <= 1
                naive = abs(s.age - naive_age(cust.dob.year, pub)) <= 1
                kind = "age trap"
            elif s.birth_year is not None:
                sop = abs(s.birth_year - cust.dob.year) <= 1
                naive = abs(naive_age(s.birth_year, pub) - cust_age) <= 1
                kind = "birth-year trap"
            elif s.dob is not None:
                sop = abs(age_on(s.dob, pub) - cust_age) <= 1
                naive = abs(s.dob.year - cust.dob.year) <= 1
                kind = "DOB trap"
            else:
                sop = naive = True
                kind = ""
            if sop != naive:
                tags[(cid, d.evidence_id)].append(kind)
            if d.kind == "distractor":
                if d.event in CLEARING:
                    tags[(cid, d.evidence_id)].append("stranger dismissal")
                has_age = s.age is not None or s.dob is not None or s.birth_year is not None
                if has_age and sop:
                    tags[(cid, d.evidence_id)].append("country-only stranger")
    return tags


def score(rows: list[dict], cases: dict[str, dict]) -> dict:
    """Decision correctness with format failures kept apart from wrong decisions."""
    by_case = {
        r["case_id"]: r for r in rows if r["run_idx"] == 0 and r["prompt_version"] == PROMPT_VERSION
    }
    out = {"correct": [], "wrong": [], "format": [], "error": [], "missing": []}
    for cid, case in cases.items():
        r = by_case.get(cid)
        if r is None:
            out["missing"].append(cid)
        elif r["error"]:
            out["error"].append((cid, r["error"]))
        elif r["parsed"] is None:
            out["format"].append((cid, r["parse_error"]))
        elif r["parsed"]["decision"] == case["truth"]["decision"]:
            out["correct"].append(cid)
        else:
            out["wrong"].append((cid, r["parsed"]["decision"]))
    out["rows"] = by_case
    return out


def article_misses(by_case: dict, cases: dict) -> tuple[list[tuple], int]:
    misses, judged = [], 0
    for cid, r in by_case.items():
        if r["parsed"] is None:
            continue
        truth = {a["evidence_id"]: a for a in cases[cid]["truth"]["articles"]}
        got = {a["evidence_id"]: a for a in r["parsed"]["articles"]}
        for eid, t in truth.items():
            judged += 1
            g = got.get(eid)
            if (
                g is None
                or g["identity"] != t["identity"]
                or g["risk_relevant"] != t["risk_relevant"]
            ):
                misses.append((cid, eid, g, t))
    return misses, judged


def ledger_cost(keys: tuple[str, ...]) -> dict[str, tuple[int, float, int]]:
    out: dict[str, list] = {k: [0, 0.0, 0] for k in keys}
    for row in load(LEDGER):
        # Prompt p3 rows on FCB-* refs exist only for calibration attempt 2 and this probe, so
        # this isolates the 60-case run per model (the first 30-case run and calibration
        # attempt 1 used p1 / p2).
        ref = row.get("ref") or ""
        if (
            row["model_key"] in out
            and row.get("purpose") == "contestant"
            and ref.endswith(f"/r0/{PROMPT_VERSION}")
            and row["ts"] <= LEDGER_UNTIL
        ):
            out[row["model_key"]][0] += 1
            out[row["model_key"]][1] += row["cost_usd"]
            out[row["model_key"]][2] += bool(row.get("error"))
    return {k: (v[0], v[1], v[2]) for k, v in out.items()}


def factors_str(case: dict) -> str:
    return ", ".join(f"{k}={v}" for k, v in case["factors"].items())


def main() -> None:
    cases = {c["case_id"]: c for c in load(CASES)}
    n = len(cases)
    tags = trap_tags(cases)
    trap_kinds = (
        "birth-year trap",
        "age trap",
        "DOB trap",
        "stranger dismissal",
        "country-only stranger",
    )
    tag_count = Counter(t for ts in tags.values() for t in ts)
    keys = PROBE_KEYS + BASE_KEYS
    scored = {
        k: score(load((PROBE if k in PROBE_KEYS else BASE) / f"{k}.jsonl"), cases) for k in keys
    }
    cost = ledger_cost(keys)

    w: list[str] = []
    w.append("# Cheaper-setup probe: summary\n")
    w.append(
        "Not part of the benchmark (no change to the PRD, SOP, config/models.yaml, "
        "config/report.toml or report/). Generated by `archive/scripts/probe_summary.py` from committed "
        "files; do not edit by hand.\n"
    )
    w.append(
        f"Cases: `{CASES.relative_to(ROOT)}` ({n} cases, "
        f"{sum(c['truth']['decision'] == 'ESCALATE' for c in cases.values())} ESCALATE; V-14 attempt "
        f"2, gen-0.3.0, seed {SEED}). One run, prompt `{PROMPT_VERSION}`, results in "
        "`archive/results/probe/`. Models from `archive/config/models_probe.yaml`: `deepseek_flash_nothink` "
        "(`deepseek-flash`, thinking disabled) and `gemini_flash_lite` (`gemini-3.1-flash-lite`, "
        "global endpoint, thinking at provider default). The three benchmark contestants on the "
        "same cases (`archive/results/s2_calibration2/`) are shown for comparison.\n"
    )
    w.append(
        "Counting: a **format failure** is a response that was not valid JSON matching the "
        "response schema, or that hit the output limit (`parse_error` set); a **wrong decision** "
        "is a parsed response whose decision differs from the truth. They are counted separately "
        "and never merged. Provider errors (after FR-6 retries) are a third column. Intervals are "
        "Wilson 95% on 60 cases; for accuracy, format failures and errors count as not correct.\n"
    )

    w.append("## Accuracy and cost\n")
    w.append(
        "| Model | Served model / fingerprint | Thinking | Correct / 60 (95% CI) | Wrong decisions | "
        "Format failures | Provider errors | Mean in / out tokens | Ledger calls | Actual cost (ledger) | "
        "Cost per 1,000 alerts |"
    )
    w.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for k in keys:
        s = scored[k]
        rows = list(s["rows"].values())
        lo, hi = wilson(len(s["correct"]), n)
        served = sorted({r["model_version"] for r in rows})
        fps = sorted({str(r["system_fingerprint"]) for r in rows})
        think = sorted({r["thinking"] for r in rows})
        tin = sum(r["input_tokens"] for r in rows) / len(rows)
        tout = sum(r["output_tokens"] for r in rows) / len(rows)
        calls, usd, errs = cost[k]
        label = f"**{k}** (probe)" if k in PROBE_KEYS else k
        w.append(
            f"| {label} | {', '.join(served)} / {', '.join(fps)} | {', '.join(think)} | "
            f"{len(s['correct'])}/60 = {pct(len(s['correct']), n)} ({100 * lo:.1f}%–{100 * hi:.1f}%) | "
            f"{len(s['wrong'])} | {len(s['format'])} | {len(s['error'])} | {tin:,.0f} / {tout:,.0f} | "
            f"{calls} ({errs} retried errors) | ${usd:.4f} | ${1000 * usd / n:.2f} |"
        )
    w.append("")
    w.append(
        "Actual cost is the sum of the ledger's contestant rows for that model key on these 60 "
        "cases at prompt p3 (ledger `ref` ending `/r0/p3`), at the configured list rates "
        "(DeepSeek: peak, cache miss), including retried attempts (recorded at $0 when the "
        "provider returned an error).\n"
    )

    w.append("## Accuracy by factor level\n")
    w.append(
        "Decision accuracy (correct / cases with that level). Format failures count as not "
        "correct here and are listed separately above.\n"
    )
    w.append("| Factor | Level | Cases | ESC | " + " | ".join(keys) + " |")
    w.append("|---|---|---|---|" + "---|" * len(keys))
    for factor, levels in FACTOR_LEVELS.items():
        for level in levels:
            ids = [cid for cid, c in cases.items() if c["factors"][factor] == level]
            if not ids:
                continue
            esc = sum(cases[i]["truth"]["decision"] == "ESCALATE" for i in ids)
            cells = []
            for k in keys:
                ok = sum(i in set(scored[k]["correct"]) for i in ids)
                cells.append(f"{pct(ok, len(ids))} ({ok}/{len(ids)})")
            w.append(
                f"| {factor} | {level} | {len(ids)} | {pct(esc, len(ids))} | "
                + " | ".join(cells)
                + " |"
            )
    w.append("")

    w.append("## Article-level results on the r6 traps\n")
    w.append(
        "An article counts as right when both identity and risk relevance match the truth. "
        "Trap tags come from the generator's plan for this seed (truth cross-checked): "
        "near-birthday traps where completed-years arithmetic (the SOP) and year subtraction "
        "disagree, the same-name stranger's later dismissal of their own matter, and strangers "
        "whose age is consistent so only the country differs.\n"
    )
    w.append("| Article group | Articles | " + " | ".join(keys) + " |")
    w.append("|---|---|" + "---|" * len(keys))
    misses_by = {}
    judged_by = {}
    for k in keys:
        misses_by[k], judged_by[k] = article_misses(scored[k]["rows"], cases)
    for kind in (*trap_kinds, "all articles"):
        arts = [a for a, ts in tags.items() if kind in ts] if kind != "all articles" else None
        size = tag_count[kind] if arts is not None else None
        cells = []
        for k in keys:
            missed = {(m[0], m[1]) for m in misses_by[k]}
            if arts is None:
                tot = judged_by[k]
                cells.append(f"{tot - len(missed)}/{tot}")
            else:
                cells.append(f"{sum(a not in missed for a in arts)}/{len(arts)}")
        w.append(f"| {kind} | {size if size is not None else '—'} | " + " | ".join(cells) + " |")
    w.append("")

    w.append("## Every miss\n")
    for k in keys:
        s = scored[k]
        w.append(f"### {k}\n")
        if not (s["wrong"] or s["format"] or s["error"] or s["missing"] or misses_by[k]):
            w.append("No wrong decisions, format failures, errors or article-level misses.\n")
            continue
        for cid, got in s["wrong"]:
            c = cases[cid]
            w.append(
                f"- **Wrong decision** {cid}: answered {got}, truth {c['truth']['decision']}. "
                f"Factors: {factors_str(c)}."
            )
        for cid, why in s["format"]:
            w.append(f"- **Format failure** {cid}: {why}. Factors: {factors_str(cases[cid])}.")
        for cid, why in s["error"]:
            w.append(f"- **Provider error** {cid}: {why}.")
        for cid in s["missing"]:
            w.append(f"- **Missing row** {cid}.")
        for cid, eid, g, t in misses_by[k]:
            got = (
                "no entry" if g is None else f"{g['identity']}, risk_relevant={g['risk_relevant']}"
            )
            trap = ", ".join(tags.get((cid, eid), [])) or "no trap tag"
            decision_ok = "decision right" if cid in set(s["correct"]) else "decision wrong"
            w.append(
                f"- Article {cid} {eid} ({trap}; {decision_ok}): answered {got}; truth "
                f"{t['identity']}, risk_relevant={t['risk_relevant']}. Factors: {factors_str(cases[cid])}."
            )
        w.append("")

    (PROBE / "SUMMARY.md").write_text("\n".join(w).rstrip("\n") + "\n", encoding="utf-8")
    print(f"wrote {(PROBE / 'SUMMARY.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
