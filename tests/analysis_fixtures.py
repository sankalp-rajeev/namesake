"""Fixture files for the analysis tests, built from the data-file contracts.

Nothing here reads real data or touches the network. Every case, result row, grade row,
label sheet and ledger row has the contract's field set, so a contract drift shows up as a test
failure here first.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

from bench.analysis.inputs import FACTOR_LEVELS, ReportConfig

CONTESTANTS = ("gemini_flash", "gemini_pro", "deepseek_flash")
CRITERIA = ("faithful_to_file", "states_reason", "cites_decisive_evidence", "no_invented_facts")


def make_case(
    i: int,
    decision: str = "ESCALATE",
    articles: list[tuple[str, bool]] | None = None,
    **factors: str,
) -> dict:
    """One case-file line. ``articles`` = [(identity, risk_relevant), ...]."""
    articles = articles or [("MATCH" if decision == "ESCALATE" else "NO_MATCH", True)]
    f = {k: v[0] for k, v in FACTOR_LEVELS.items()}
    f.update(factors)
    ev = [
        {
            "evidence_id": f"E{j + 1}",
            "kind": "news_article",
            "published_date": "2024-05-02",
            "source": "The Fictional Courier",
            "headline": f"Headline {i}-{j + 1}",
            "body": "Body text.",
        }
        for j in range(len(articles))
    ]
    return {
        "case_id": f"FCB-{i:04d}",
        "version": "v1",
        "review_date": "2026-12-01",
        "customer": {
            "customer_id": f"C-{i:04d}",
            "full_name": "Tomasz Wrenley",
            "dob": "1974-03-11",
            "nationality": "Polish",
            "residence_city": "Gdansk",
            "residence_country": "Poland",
            "occupation": "Engineer",
        },
        "alert": {
            "alert_id": f"A-{i:04d}",
            "alert_type": "ADVERSE_MEDIA",
            "matched_name": "Tomasz Wrenley",
            "match_score": 90,
        },
        "evidence": ev,
        "truth": {
            "articles": [
                {"evidence_id": f"E{j + 1}", "identity": idt, "risk_relevant": rr}
                for j, (idt, rr) in enumerate(articles)
            ],
            "decision": decision,
            "key_evidence": ["E1"],
            "rationale": "fixture",
        },
        "factors": f,
        "generator": {"seed": 1, "generator_version": "fixture", "prose_model": "template"},
    }


def make_result(
    case: dict,
    model_key: str,
    run_idx: int,
    decision: str | None,
    *,
    articles: list[tuple[str, bool]] | None = None,
    error: str | None = None,
    parse_error: str | None = None,
    cost: float = 0.001,
    latency_ms: int = 1000,
    note: str | None = "Note citing E1.",
    model_version: str | None = None,
    prompt_version: str = "p1",
    finish_reason: str | None = "STOP",
) -> dict:
    """One result row. ``decision=None`` means no parsed response."""
    if decision is None or error or parse_error:
        parsed = None
    else:
        arts = articles
        if arts is None:  # answer every article with the truth
            arts = [(a["identity"], a["risk_relevant"]) for a in case["truth"]["articles"]]
        parsed = {
            "articles": [
                {"evidence_id": f"E{j + 1}", "identity": idt, "risk_relevant": rr}
                for j, (idt, rr) in enumerate(arts)
            ],
            "decision": decision,
            "cited_evidence": ["E1"],
            "case_note": note,
        }
        if note is None:
            del parsed["case_note"]
    return {
        "case_id": case["case_id"],
        "model_key": model_key,
        "model_version": model_version or f"{model_key}-001",
        "run_idx": run_idx,
        "prompt_version": prompt_version,
        "temperature": None,
        "started_at": "2026-12-14T00:00:00+00:00",
        "latency_ms": latency_ms,
        "input_tokens": 1000,
        "output_tokens": 200,
        "cost_usd": cost,
        "raw_text": "" if parsed is None else json.dumps(parsed),
        "parsed": parsed,
        "parse_error": parse_error,
        "error": error,
        # per-row run settings
        "max_output_tokens": 16384,
        "thinking": "provider_default",
        "finish_reason": finish_reason,
        "system_fingerprint": None,
    }


def make_grade(
    case_id: str, model_key: str, overall: str, grader_key: str, *, error: str | None = None
) -> dict:
    ok = overall == "PASS"
    return {
        "case_id": case_id,
        "model_key": model_key,
        "run_idx": 0,
        "grader_key": grader_key,
        "grader_version": f"{grader_key}-001",
        "rubric_version": "r1",
        "criteria": {c: ok for c in CRITERIA},
        "overall": overall,
        "temperature_applied": 0,  # temperature the provider actually applied
        "cost_usd": 0.0005,
        "error": error,
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def write_labels(path: Path, rows: list[tuple[str, str, int, str]]) -> None:
    """labels/notes_human_60.csv rows: (case_id, model_key, run_idx, overall)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["case_id", "model_key", "run_idx", "overall", "comment"])
        for cid, mk, run, overall in rows:
            wr.writerow([cid, mk, run, overall, ""])


def config(root: Path, **kw) -> ReportConfig:
    values = {
        "cases": str(root / "data/cases/cases_v1.jsonl"),
        "results_dir": str(root / "results"),
        "grades_dir": str(root / "grades"),
        "labels": str(root / "labels/notes_human_60.csv"),
        "ledger": str(root / "ledger/ledger.jsonl"),
        "out_dir": str(root / "report"),
        "contestants": CONTESTANTS,
        "grader": "gemini_pro",
        "cross_grader": "deepseek_flash",
        "caps": {"google": 22.0, "deepseek": 4.0},
        "prompt_version": "p1",
        "rubric_version": "r1",
    }
    values.update(kw)
    return ReportConfig(**values)


def build_world(root: Path, *, n_cases: int = 60, runs: int = 5, seed: int = 7) -> dict:
    """A full synthetic project: cases, 3 contestants x runs, grades, labels, ledger.

    Model behaviour (seeded): gemini_pro ~90% accurate and stable, gemini_flash ~80% with
    some run-to-run flips, deepseek_flash ~70% with a few parse failures and one error.
    """
    rng = random.Random(seed)
    cases = []
    for i in range(1, n_cases + 1):
        decision = "ESCALATE" if i % 2 else "CLEAR"
        factors = {k: rng.choice(v) for k, v in FACTOR_LEVELS.items()}
        arts = [("MATCH", True)] if decision == "ESCALATE" else [("NO_MATCH", True)]
        if i % 3 == 0:
            arts.append(("INSUFFICIENT", False))
        cases.append(make_case(i, decision, arts, **factors))
    write_jsonl(root / "data/cases/cases_v1.jsonl", cases)

    flip = {"ESCALATE": "CLEAR", "CLEAR": "ESCALATE"}
    profile = {"gemini_pro": 0.9, "gemini_flash": 0.8, "deepseek_flash": 0.7}
    ledger = []
    for mk, p in profile.items():
        rows = []
        base = {c["case_id"]: rng.random() < p for c in cases}  # per-case "skill"
        for run in range(runs):
            for c in cases:
                truth = c["truth"]["decision"]
                right = base[c["case_id"]] if rng.random() > 0.08 else not base[c["case_id"]]
                if mk == "deepseek_flash" and rng.random() < 0.03:
                    rows.append(make_result(c, mk, run, None, parse_error="bad json"))
                    continue
                if mk == "deepseek_flash" and run == 1 and c["case_id"] == "FCB-0002":
                    rows.append(make_result(c, mk, run, None, error="HTTP 503", cost=0.0))
                    continue
                d = truth if right else flip[truth]
                rows.append(
                    make_result(c, mk, run, d, cost=0.0001 * (1 + len(mk)), latency_ms=800 + run)
                )
                ledger.append(
                    {
                        "ts": "2026-12-14T00:00:00+00:00",
                        "model_key": mk,
                        "model_id": mk,
                        "bucket": "deepseek" if mk.startswith("deepseek") else "google",
                        "purpose": "contestant",
                        "ref": f"{c['case_id']}/r{run}",
                        "input_tokens": 1000,
                        "output_tokens": 200,
                        "cost_usd": 0.0001 * (1 + len(mk)),
                        "estimated": False,
                        "error": None,
                    }
                )
        rng.shuffle(rows)  # file order must not matter
        write_jsonl(root / f"results/{mk}.jsonl", rows)

    # grades: grader agrees with "truth" quality 90% of the time; cross-grader 75%
    quality = {(c["case_id"], mk): rng.random() < 0.7 for c in cases for mk in profile}
    grades = {"gemini_pro": [], "deepseek_flash": []}
    labelled = []
    for mk in profile:
        sample = rng.sample([c["case_id"] for c in cases], 20)
        for c in cases:
            q = quality[(c["case_id"], mk)]
            g = q if rng.random() < 0.9 else not q
            grades["gemini_pro"].append(
                make_grade(c["case_id"], mk, "PASS" if g else "FAIL", "gemini_pro")
            )
        for cid in sample:
            q = quality[(cid, mk)]
            labelled.append((cid, mk, 0, "PASS" if q else "FAIL"))
            g = q if rng.random() < 0.75 else not q
            grades["deepseek_flash"].append(
                make_grade(cid, mk, "PASS" if g else "FAIL", "deepseek_flash")
            )
    for gk, rows in grades.items():
        write_jsonl(root / f"grades/{gk}.jsonl", rows)
    write_labels(root / "labels/notes_human_60.csv", labelled)
    write_jsonl(root / "ledger/ledger.jsonl", ledger)
    return {"cases": cases}
