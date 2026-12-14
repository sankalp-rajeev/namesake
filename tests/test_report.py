"""Minimal S-1 report: known-answer metrics, byte-identical reruns, D-9 rule."""

import json
import math

import pytest

from bench.analysis.s1_report import d9_outcome, render, wilson
from bench.config import Budget, ModelSpec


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
def test_d9_rule(accs, outcome):
    assert d9_outcome(accs)[0] == outcome


def _write(tmp_path):
    cases = [
        {
            "case_id": "FCB-0001",
            "truth": {
                "decision": "ESCALATE",
                "articles": [{"evidence_id": "E1", "identity": "MATCH", "risk_relevant": True}],
            },
        },
        {
            "case_id": "FCB-0002",
            "truth": {
                "decision": "CLEAR",
                "articles": [{"evidence_id": "E1", "identity": "NO_MATCH", "risk_relevant": True}],
            },
        },
    ]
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
            "prompt_version": "p1",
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
        "| google | S-3 contestant m (1,500 calls) | $30.00 | $45.00 |" in a
    )  # mean $0.02, max $0.03
