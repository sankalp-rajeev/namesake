"""Runner: one row per key, resume without duplicates (FR-7), row contract (§5.5)."""

import asyncio
import json

from bench.client import Client
from bench.client.providers import FakeProvider
from bench.config import ModelSpec
from bench.gen.build import generate
from bench.ledger import Ledger
from bench.run.prompt import PROMPT_VERSION
from bench.run.runner import load_rows, result_key, run_all

ROW_KEYS = {
    "case_id",
    "model_key",
    "model_version",
    "run_idx",
    "prompt_version",
    "temperature",
    "max_output_tokens",
    "thinking",
    "system_fingerprint",
    "started_at",
    "latency_ms",
    "input_tokens",
    "output_tokens",
    "cost_usd",
    "raw_text",
    "parsed",
    "parse_error",
    "error",
}
SPECS = {k: ModelSpec(k, "fake", f"{k}-id", 0.0, 0.0, "google") for k in ("a", "b")}


def go(tmp_path, cases, runs, limit=None, script=None):
    with Ledger(tmp_path / "l.jsonl", {"google": 1.0}) as led:
        client = Client(
            SPECS,
            led,
            fake=True,
            providers={"fake": FakeProvider(script)},
            sleep=lambda s: asyncio.sleep(0),
        )
        return asyncio.run(
            run_all(
                cases,
                ["a", "b"],
                runs,
                client,
                tmp_path / "res",
                concurrency=3,
                limit=limit,
                log=lambda m: None,
            )
        )


def all_rows(tmp_path):
    return load_rows(tmp_path / "res" / "a.jsonl") + load_rows(tmp_path / "res" / "b.jsonl")


def test_interrupted_run_resumes_without_duplicates(tmp_path):
    cases = [b.case for b in generate(10)]
    first = go(tmp_path, cases, runs=2, limit=17)  # "killed" part-way
    assert first.written == 17
    second = go(tmp_path, cases, runs=2)
    assert second.skipped_existing == 17 and second.written == 23
    rows = all_rows(tmp_path)
    keys = [result_key(r) for r in rows]
    assert len(keys) == len(set(keys)) == 10 * 2 * 2
    third = go(tmp_path, cases, runs=2)
    assert third.written == 0 and third.skipped_existing == 40


def test_rows_follow_the_contract(tmp_path):
    cases = [b.case for b in generate(3)]
    go(tmp_path, cases, runs=1, script={"a": ["garbage"], "b": ["permanent"]})
    rows = all_rows(tmp_path)
    assert len(rows) == 6
    for r in rows:
        assert set(r) == ROW_KEYS
        assert r["prompt_version"] == PROMPT_VERSION and r["temperature"] is None
        assert r["model_version"]
    assert sum(r["parse_error"] is not None for r in rows) == 1
    assert sum(r["error"] is not None for r in rows) == 1


def test_result_files_are_jsonl_per_model(tmp_path):
    cases = [b.case for b in generate(2)]
    go(tmp_path, cases, runs=1)
    for mk in ("a", "b"):
        lines = (tmp_path / "res" / f"{mk}.jsonl").read_text().splitlines()
        assert len(lines) == 2 and all(json.loads(x)["model_key"] == mk for x in lines)


def test_repeated_model_key_does_not_double_call(tmp_path):
    cases = [b.case for b in generate(3)]
    with Ledger(tmp_path / "l.jsonl", {"google": 1.0}) as led:
        provider = FakeProvider()
        client = Client(SPECS, led, fake=True, providers={"fake": provider})
        summary = asyncio.run(
            run_all(cases, ["a", "a", "b"], 1, client, tmp_path / "res", log=lambda m: None)
        )
    assert summary.written == 6 and len(provider.calls) == 6


def test_duplicate_case_ids_are_rejected(tmp_path):
    import pytest

    cases = [b.case for b in generate(2)]
    cases[1]["case_id"] = cases[0]["case_id"]
    with pytest.raises(ValueError, match="duplicate case_id"):
        go(tmp_path, cases, runs=1)


def test_truncated_last_line_is_repaired_on_resume(tmp_path):
    cases = [b.case for b in generate(3)]
    go(tmp_path, cases, runs=1)
    path = tmp_path / "res" / "a.jsonl"
    data = path.read_bytes()
    path.write_bytes(data[: len(data) - 40])  # crash mid-append of the last row
    assert len(load_rows(path)) == 2
    second = go(tmp_path, cases, runs=1)
    assert second.written == 1
    keys = [result_key(r) for r in all_rows(tmp_path)]
    assert len(keys) == len(set(keys)) == 6


def test_paid_run_refuses_a_directory_with_fake_rows(tmp_path):
    import pytest

    cases = [b.case for b in generate(2)]
    go(tmp_path, cases, runs=1)  # fake rows (model_version "fake:...")
    with Ledger(tmp_path / "l.jsonl", {"google": 1.0}) as led:
        client = Client(SPECS, led, fake=False, providers={"fake": FakeProvider()})
        with pytest.raises(ValueError, match="fake-mode rows"):
            asyncio.run(run_all(cases, ["a", "b"], 2, client, tmp_path / "res", log=lambda m: None))
