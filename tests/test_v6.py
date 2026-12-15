"""V-6. Kill a separate offline runner at 50%, then resume from its actual files."""

import asyncio
import itertools
import multiprocessing
import signal
import time

from bench.client import Client
from bench.config import load_budget, load_models
from bench.gen.build import generate
from bench.ledger import Ledger
from bench.run.prompt import PROMPT_VERSION
from bench.run.runner import load_rows, result_key, run_all

# PRD r7 V-6: the fake-mode proof stays at 4,500 keys (3 contestants x 5 runs x 300 cases);
# the real S-3 run is 3,600 (4 contestants x 3 runs).
PROOF_MODELS = ("gemini_flash", "gemini_pro", "deepseek_flash")


def _models():
    return {k: v for k, v in load_models().items() if k in PROOF_MODELS}


def _run(root, cases, halfway=None):
    def progress(line):
        if halfway and line.startswith("2250/4500 "):
            halfway.send(line)
            halfway.recv()  # Keep the process at this exact checkpoint until SIGKILL.

    models = _models()
    with Ledger(root / "ledger.jsonl", load_budget().caps) as ledger:
        client = Client(models, ledger, fake=True)
        return asyncio.run(run_all(cases, list(models), 5, client, root / "results", log=progress))


def test_kill_and_resume_4500(tmp_path, monkeypatch):
    monkeypatch.setenv("BENCH_FAKE", "1")
    cases = [b.case for b in generate(300)]
    models = _models()
    ctx = multiprocessing.get_context("spawn")
    parent, child = ctx.Pipe()
    process = ctx.Process(target=_run, args=(tmp_path, cases, child))
    start = time.monotonic()
    process.start()
    child.close()
    try:
        assert parent.poll(120), "runner did not reach halfway"
        print(parent.recv())
    finally:
        process.kill()
        process.join(timeout=10)
        parent.close()
    assert process.exitcode == -signal.SIGKILL

    summary = _run(tmp_path, cases)
    assert summary.skipped_existing == summary.written == 2250
    assert summary.wall_seconds > 0
    expected = set(
        itertools.product((c["case_id"] for c in cases), models, range(5), [PROMPT_VERSION])
    )
    rows = []
    for model in models:
        model_rows = load_rows(tmp_path / "results" / f"{model}.jsonl")
        assert len(model_rows) == 1500
        rows.extend(model_rows)
    keys = {result_key(row) for row in rows}
    assert keys == expected and len(keys) == len(rows) == 4500
    assert all(row["model_version"].startswith("fake:") for row in rows)
    assert all(row["max_output_tokens"] == 16384 and row["thinking"] == "default" for row in rows)
    assert all(row["cost_usd"] == 0 and not row["error"] and not row["parse_error"] for row in rows)
    print(
        f"{len(keys)} unique, {len(rows) - len(keys)} duplicates, 0 errors, "
        f"0 missing versions, wall {time.monotonic() - start:.2f}s"
    )
    assert _run(tmp_path, cases).written == 0
