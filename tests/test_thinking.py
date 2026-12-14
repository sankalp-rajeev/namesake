"""Optional per-model `thinking` setting (probe-cheap). Without it, behaviour is unchanged:
nothing is sent, rows record "default", committed rows resume, and every request body is
byte-identical to the golden payloads recorded from the code before the setting existed."""

import asyncio
import hashlib
import json
import shutil
from pathlib import Path

import pytest

from bench.client import Client
from bench.config import ROOT, load_models
from bench.ledger import Ledger
from bench.run.runner import run_all
from tests.payload_capture import capture

GOLDEN = Path(__file__).parent / "fixtures" / "payloads"
CONTESTANTS = ("gemini_flash", "gemini_pro", "deepseek_flash")


@pytest.mark.parametrize("key", CONTESTANTS)
@pytest.mark.parametrize("temperature", [None, 0.0])
def test_default_payloads_are_byte_identical_to_pre_probe_goldens(key, temperature):
    spec = load_models()[key]
    body, url, resp = capture(spec, temperature)
    name = f"{key}_t{'none' if temperature is None else temperature}"
    assert hashlib.sha256(body).hexdigest() == (GOLDEN / f"{name}.sha256").read_text().strip()
    assert url == (GOLDEN / f"{name}.url").read_text().strip()
    assert b"thinking" not in body.lower()
    assert resp.finish_reason == "stop"


def test_committed_contestant_rows_still_resume_with_no_new_calls(tmp_path):
    """results/s2_calibration2 (prompt p3, thinking "default") resumes: 180 skipped, 0 calls."""
    src = ROOT / "results/s2_calibration2"
    out = tmp_path / "res"
    shutil.copytree(src, out)
    cases = [
        json.loads(x)
        for x in (ROOT / "data/cases/s2_calibration2_60.jsonl").read_text().splitlines()
    ]

    class NoCalls:
        async def generate(self, *a, **k):  # pragma: no cover - must never run
            raise AssertionError("a committed row was not recognised as done")

    providers = {"vertex": NoCalls(), "deepseek": NoCalls()}
    with Ledger(tmp_path / "ledger.jsonl", {"google": 55.0, "deepseek": 5.0}) as ledger:
        client = Client(load_models(), ledger, fake=False, providers=providers)
        summary = asyncio.run(run_all(cases, list(CONTESTANTS), 1, client, out, concurrency=2))
    assert summary.planned == 0 and summary.skipped_existing == 180
    for key in CONTESTANTS:
        assert (out / f"{key}.jsonl").read_bytes() == (src / f"{key}.jsonl").read_bytes()
        rows = [json.loads(x) for x in (src / f"{key}.jsonl").read_text().splitlines()]
        assert {r["thinking"] for r in rows} == {"default"}
