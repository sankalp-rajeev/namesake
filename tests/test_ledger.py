"""V-7: ledger caps, refusal of unpriced models, persistence, and a fake run with a $0.01 cap."""

import asyncio
import json

import pytest

from bench.client import Client
from bench.config import ModelSpec
from bench.gen.build import generate
from bench.ledger import BudgetExceeded, Ledger, LedgerBusy, UnpricedModel, cost_usd
from bench.run.runner import run_all

PRICED = ModelSpec("fake_priced", "fake", "fake-1", 1.0, 2.0, "google", max_output_tokens=1000)


def test_cost_formula():
    assert cost_usd(PRICED, 1_000_000, 0) == pytest.approx(1.0)
    assert cost_usd(PRICED, 0, 500_000) == pytest.approx(1.0)


def test_unpriced_model_is_refused(tmp_path):
    with Ledger(tmp_path / "l.jsonl", {"google": 22.0}) as led:
        with pytest.raises(UnpricedModel):
            led.reserve(ModelSpec("x", "vertex", "m", None, 1.0, "google"), 10, 10)
        with pytest.raises(UnpricedModel):
            led.reserve(ModelSpec("x", "vertex", "m", 1.0, None, "google"), 10, 10)


def test_bucket_without_cap_is_refused(tmp_path):
    with Ledger(tmp_path / "l.jsonl", {"google": 22.0}) as led, pytest.raises(BudgetExceeded):
        led.reserve(ModelSpec("x", "deepseek", "m", 1.0, 1.0, "deepseek"), 10, 10)


def test_reservation_that_would_pass_the_cap_is_refused(tmp_path):
    # Worst case per call = 1000 in * $1/M + 1000 out * $2/M = $0.003
    with Ledger(tmp_path / "l.jsonl", {"google": 0.01}) as led:
        r1 = led.reserve(PRICED, 1000, 1000)
        r2 = led.reserve(PRICED, 1000, 1000)
        r3 = led.reserve(PRICED, 1000, 1000)
        with pytest.raises(BudgetExceeded):  # 4 x 0.003 = 0.012 > 0.01
            led.reserve(PRICED, 1000, 1000)
        for r in (r1, r2, r3):
            led.record(r, 1000, 1000, purpose="test")
        assert led.spent("google") == pytest.approx(0.009)
        assert led.reserved("google") == pytest.approx(0.0)
        with pytest.raises(BudgetExceeded):
            led.reserve(PRICED, 1000, 1000)
        assert led.spent("google") <= 0.01


def test_release_frees_reserved_budget(tmp_path):
    with Ledger(tmp_path / "l.jsonl", {"google": 0.004}) as led:
        r = led.reserve(PRICED, 1000, 1000)
        with pytest.raises(BudgetExceeded):
            led.reserve(PRICED, 1000, 1000)
        led.release(r)
        led.reserve(PRICED, 1000, 1000)


def test_totals_persist_across_instances(tmp_path):
    path = tmp_path / "l.jsonl"
    with Ledger(path, {"google": 1.0}) as led:
        led.record(led.reserve(PRICED, 10, 10), 500_000, 0, purpose="test")
    with Ledger(path, {"google": 1.0}) as led:
        assert led.spent("google") == pytest.approx(0.5)
        rows = [json.loads(x) for x in path.read_text().splitlines()]
        assert rows[0]["cost_usd"] == pytest.approx(0.5) and rows[0]["model_key"] == "fake_priced"


def test_second_process_is_refused(tmp_path):
    path = tmp_path / "l.jsonl"
    with Ledger(path, {"google": 1.0}), pytest.raises(LedgerBusy):
        Ledger(path, {"google": 1.0})


def test_fake_run_with_one_cent_cap_stops_with_budget_exceeded(tmp_path):
    """V-7: 'With a $0.01 cap on the fake provider, the run stops with BudgetExceeded'."""
    cases = [b.case for b in generate(30)]
    spec = ModelSpec("fake_priced", "fake", "fake-1", 1.0, 1.0, "google", max_output_tokens=200)
    path = tmp_path / "ledger.jsonl"
    with Ledger(path, {"google": 0.01}) as led:
        client = Client({"fake_priced": spec}, led, fake=True)
        summary = asyncio.run(
            run_all(
                cases,
                ["fake_priced"],
                1,
                client,
                tmp_path / "results",
                concurrency=4,
                log=lambda m: None,
            )
        )
        assert summary.budget_exceeded is not None
        assert 0 < summary.written < 30
        assert led.spent("google") <= 0.01
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    assert sum(r["cost_usd"] for r in rows) <= 0.01
    assert len(rows) == summary.written


def test_fake_mode_costs_zero_for_real_models(tmp_path):
    real = ModelSpec(
        "gemini_flash", "vertex", "gemini-x", 1.5, 7.5, "google", max_output_tokens=1000
    )
    with Ledger(tmp_path / "l.jsonl", {"google": 22.0}) as led:
        client = Client({"gemini_flash": real}, led, fake=True)
        from bench.schema import RESPONSE_SCHEMA

        comp = asyncio.run(
            client.complete(
                "gemini_flash", "sys", 'Case file:\n{"evidence_id": "E1"}', RESPONSE_SCHEMA
            )
        )
        assert comp.cost_usd == 0.0 and led.spent("google") == 0.0


def test_interrupted_holds_count_once_on_restart(tmp_path):
    path = tmp_path / "ledger.jsonl"
    with Ledger(path, {"google": 0.005}) as ledger:
        ledger.reserve(PRICED, 1000, 1000, purpose="grader", ref="FCB-0001")
        # Provider may have been billed. No record or release before losing the process.
    for _ in range(2):
        with Ledger(path, {"google": 0.005}) as ledger:
            assert ledger.spent("google") == pytest.approx(0.003)
            with pytest.raises(BudgetExceeded):
                ledger.reserve(PRICED, 1000, 1000)
    row = json.loads(path.read_text())
    assert row["estimated"] and row["ref"] == "FCB-0001" and row["purpose"] == "grader"


def test_crash_between_charge_and_hold_removal_does_not_double_bill(tmp_path):
    path = tmp_path / "ledger.jsonl"
    journal = path.with_suffix(".jsonl.pending")
    with Ledger(path, {"google": 1.0}) as ledger:
        hold = ledger.reserve(PRICED, 1000, 1000)
        outstanding = journal.read_bytes()
        ledger.record(hold, 100, 100, purpose="test")
    journal.write_bytes(outstanding)
    with Ledger(path, {"google": 1.0}) as ledger:
        assert ledger.spent("google") == pytest.approx(0.0003)
    assert len(path.read_text().splitlines()) == 1


def test_configured_caps_and_output_limit():
    from bench.config import load_budget, load_models

    assert load_budget().caps == {"google": 55, "deepseek": 5}
    assert all(m.max_output_tokens == 16384 for m in load_models().values())
