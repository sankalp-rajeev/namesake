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
