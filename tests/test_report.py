"""Report: known-answer metrics, byte-identical reruns, difficulty-calibration rule."""

import json
import math

import pytest

from bench.analysis.s1_report import d9_outcome, render, wilson
from bench.config import Budget, ModelSpec
from bench.run.prompt import PROMPT_VERSION


def test_wilson_known_value():
    lo, hi = wilson(45, 60)
    assert lo == pytest.approx(0.6274, abs=1e-3) and hi == pytest.approx(0.8422, abs=1e-3)
    assert all(math.isnan(x) for x in wilson(0, 0))


@pytest.mark.parametrize(
    "accs,outcome",
    [
        ({"a": 0.96, "b": 0.7}, "harden"),
        ({"a": 0.9, "b": 0.4}, "investigate"),
        ({"a": 0.97, "b": 0.3}, "harden + investigate"),
        ({"a": 0.95, "b": 0.5}, "proceed"),
    ],
)
def test_calibration_rule_outcomes(accs, outcome):
    assert d9_outcome(accs)[0] == outcome


def _write(tmp_path):
    from bench.gen.build import generate

    cases = [b.case for b in generate(2)]  # real cases; truth overridden to a known answer
    cases[0]["truth"] = {
        "decision": "ESCALATE",
        "articles": [{"evidence_id": "E1", "identity": "MATCH", "risk_relevant": True}],
    }
    cases[1]["truth"] = {
        "decision": "CLEAR",
        "articles": [{"evidence_id": "E1", "identity": "NO_MATCH", "risk_relevant": True}],
    }
    (tmp_path / "cases.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cases))
    res = tmp_path / "res"
    res.mkdir()

    def row(cid, decision, ident, cost, err=None, perr=None):
        parsed = (
            None
            if (err or perr)
            else {
                "articles": [{"evidence_id": "E1", "identity": ident, "risk_relevant": True}],
                "decision": decision,
                "cited_evidence": ["E1"],
                "case_note": "n",
            }
        )
        return {
            "case_id": cid,
            "model_key": "m",
            "model_version": "v1",
            "run_idx": 0,
            "prompt_version": PROMPT_VERSION,
            "temperature": None,
            "started_at": "t",
            "latency_ms": 1000,
            "input_tokens": 100,
            "output_tokens": 50,
            "cost_usd": cost,
            "raw_text": "",
            "parsed": parsed,
            "parse_error": perr,
            "error": err,
        }

    rows = [
        row("FCB-0001", "ESCALATE", "MATCH", 0.01),
        row("FCB-0002", "ESCALATE", "NO_MATCH", 0.03),
    ]
    (res / "m.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return tmp_path / "cases.jsonl", res


def test_report_numbers_and_determinism(tmp_path):
    cases, res = _write(tmp_path)
    models = {"m": ModelSpec("m", "fake", "m-id", 1.0, 2.0, "google")}
    budget = Budget({"google": 22.0}, tmp_path / "l.jsonl")
    a = render(cases, res, models, budget, ["m"])
    b = render(cases, res, models, budget, ["m"])
    assert a == b
    assert "| m | `m-id` (v1) | 2 | 50.0%" in a  # 1 of 2 decisions right
    assert "100.0% (1/1)" in a and "0.0% (0/1)" in a  # recall, clear rate
    assert (
        "| google | S-3 contestant m (900 calls) | $18.00 | $27.00 |" in a
    )  # mean $0.02, max $0.03; 3 runs x 300 cases


def test_missing_rows_count_as_wrong_and_flag_incomplete(tmp_path):
    cases, res = _write(tmp_path)
    lines = (res / "m.jsonl").read_text().splitlines()
    (res / "m.jsonl").write_text(lines[0] + "\n")  # only FCB-0001 has a row
    models = {"m": ModelSpec("m", "fake", "m-id", 1.0, 2.0, "google")}
    a = render(cases, res, models, Budget({"google": 22.0}, tmp_path / "l.jsonl"), ["m"])
    assert "INCOMPLETE" in a and "| m | `m-id` (v1) | 2 | 50.0%" in a


def test_other_runs_and_prompt_versions_are_excluded(tmp_path):
    cases, res = _write(tmp_path)
    rows = [json.loads(x) for x in (res / "m.jsonl").read_text().splitlines()]
    extra = [
        dict(rows[1], run_idx=1, parsed=rows[0]["parsed"]),
        dict(rows[1], prompt_version="p0", parsed=rows[0]["parsed"]),
    ]
    (res / "m.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows + extra))
    models = {"m": ModelSpec("m", "fake", "m-id", 1.0, 2.0, "google")}
    a = render(cases, res, models, Budget({"google": 22.0}, tmp_path / "l.jsonl"), ["m"])
    assert "| m | `m-id` (v1) | 2 | 50.0%" in a and "| 0 | 2 |" in a  # 0 missing, 2 excluded


def test_calibration_rule_with_a_missing_model_is_incomplete():
    assert d9_outcome({"x": math.nan, "a": 0.99, "b": 0.2})[0] == "incomplete"


def test_projection_uses_usable_budget_and_ledger_baseline(tmp_path):
    cases, res = _write(tmp_path)
    ledger = tmp_path / "l.jsonl"
    ledger.write_text(json.dumps({"bucket": "google", "cost_usd": 5.0}) + "\n")
    models = {"m": ModelSpec("m", "fake", "m-id", 1.0, 2.0, "google", max_output_tokens=1000)}
    a = render(cases, res, models, Budget({"google": 22.0}, ledger), ["m"])
    assert "Spent to date (ledger) | $5.00" in a
    assert "Usable budget: cap $22.00 − 8 × max reservation" in a


def test_projection_options_known_answer(tmp_path):
    cases, res = _write(tmp_path)
    base = [json.loads(x) for x in (res / "m.jsonl").read_text().splitlines()]
    # 1,000 input and 2,000 output tokens per call for every model.
    for mk in ("gemini_flash", "gemini_pro", "deepseek_flash"):
        rows = [dict(r, model_key=mk, input_tokens=1000, output_tokens=2000) for r in base]
        (res / f"{mk}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    models = {
        "gemini_flash": ModelSpec(
            "gemini_flash", "vertex", "f", 1.5, 7.5, "google", 32768, 0.75, 3.75
        ),
        "gemini_pro": ModelSpec("gemini_pro", "vertex", "p", 4.0, 20.0, "google", 32768, 2.0, 10.0),
        "deepseek_flash": ModelSpec("deepseek_flash", "deepseek", "d", 0.3, 1.2, "deepseek", 32768),
    }
    a = render(
        cases,
        res,
        models,
        Budget({"google": 22.0, "deepseek": 4.0}, tmp_path / "none.jsonl"),
        ["gemini_flash", "gemini_pro", "deepseek_flash"],
    )
    # per call: flash 0.0165, pro 0.044, flash batch 0.00825, pro batch 0.022
    # (a) 900*0.0165 + 900*0.044 + 900*0.044 = 14.85 + 39.6 + 39.6 (3 runs x 300 cases)
    assert "| (a) as specified: S-3 standard; grader gemini_pro | $14.85 | $39.60 | $39.60 |" in a
    assert "| (b) gemini_flash as primary grader | $14.85 | $39.60 | $14.85 |" in a
    assert "| (c) Vertex Batch pricing for S-3; grader gemini_pro | $7.43 | $19.80 | $39.60 |" in a


def test_calibration_gate():
    from bench.analysis.s1_report import v14_gate

    assert "**PASS**" in v14_gate({"a": 0.95, "b": 0.50})
    assert "**FAIL**" in v14_gate({"a": 0.96, "b": 0.70})
    assert "**FAIL**" in v14_gate({"a": 0.90, "b": 0.49})
    assert "INCOMPLETE" in v14_gate({"a": math.nan, "b": 0.6})
