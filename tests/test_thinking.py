"""Optional per-model `thinking` setting (added for the cheaper-setup probe). Without it,
behaviour is unchanged: nothing is sent, rows record "default", committed rows resume, and
every request body is byte-identical to the golden payloads recorded from the code before
the setting existed."""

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
    """archive/results/s2_calibration2 (prompt p3, thinking "default") resumes: 180 skipped,
    0 calls."""
    src = ROOT / "archive/results/s2_calibration2"
    out = tmp_path / "res"
    shutil.copytree(src, out)
    cases = [
        json.loads(x)
        for x in (ROOT / "archive/data/cases/s2_calibration2_60.jsonl").read_text().splitlines()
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


# ------------------------------------------------------------------ with a thinking setting


def _spec(key, **kw):
    from dataclasses import replace

    return replace(load_models()[key], **kw)


def test_deepseek_thinking_disabled_is_sent_as_the_documented_body_field():
    body, url, resp = capture(_spec("deepseek_flash", thinking="disabled"))
    sent = json.loads(body)
    assert sent["thinking"] == {"type": "disabled"}
    # Everything else is the default payload, unchanged.
    golden = json.loads((GOLDEN / "deepseek_flash_tnone.json").read_text())
    assert {k: v for k, v in sent.items() if k != "thinking"} == golden
    assert url == (GOLDEN / "deepseek_flash_tnone.url").read_text().strip()
    assert resp.system_fingerprint == "fp_test" and resp.model_version == "deepseek-flash"


def test_vertex_thinking_level_is_sent_in_generation_config():
    body, _, _ = capture(_spec("gemini_flash", thinking="minimal"))
    sent = json.loads(body)
    # google-genai copies thinking_config across without camel-casing its fields; Google's JSON
    # API accepts proto field names in either form.
    assert sent["generationConfig"]["thinkingConfig"] in (
        {"thinkingLevel": "MINIMAL"},
        {"thinking_level": "MINIMAL"},
    )
    golden = json.loads((GOLDEN / "gemini_flash_tnone.json").read_text())
    sent["generationConfig"].pop("thinkingConfig")
    assert sent == golden


@pytest.mark.parametrize(
    ("provider", "value"),
    [("deepseek", "minimal"), ("vertex", "disabled"), ("deepseek", True), ("fake", "low")],
)
def test_unsupported_thinking_values_are_refused(tmp_path, provider, value):
    from bench.config import load_models as load

    cfg = tmp_path / "m.yaml"
    cfg.write_text(
        json.dumps(
            {
                "models": {
                    "m": {
                        "provider": provider,
                        "model_id": "x",
                        "price_in": 1,
                        "price_out": 1,
                        "bucket": "google",
                        "thinking": value,
                    }
                }
            }
        )
    )
    with pytest.raises(ValueError, match="thinking"):
        load(cfg)


def test_probe_config_loads_with_its_thinking_settings():
    probe = load_models(ROOT / "archive/config/models_probe.yaml")
    assert set(probe) == {"deepseek_flash_nothink", "gemini_flash_lite"}
    assert probe["deepseek_flash_nothink"].thinking == "disabled"
    assert probe["deepseek_flash_nothink"].model_id == "deepseek-flash"
    assert probe["gemini_flash_lite"].thinking is None  # provider default
    for spec, bucket in (
        (probe["deepseek_flash_nothink"], "deepseek"),
        (probe["gemini_flash_lite"], "google"),
    ):
        assert spec.max_output_tokens == 16384 and spec.bucket == bucket
        assert spec.price_in and spec.price_out


def test_rows_record_the_setting_and_resume_refuses_a_different_one(tmp_path):
    from dataclasses import replace

    from bench.gen.build import generate

    cases = [b.case for b in generate(3)]
    base = load_models()
    # A real key, so the preflight finds its committed token measurements.
    models = {"deepseek_flash": replace(base["deepseek_flash"], thinking="disabled")}
    out = tmp_path / "res"
    with Ledger(tmp_path / "l.jsonl", {"google": 1.0, "deepseek": 1.0}) as ledger:
        client = Client(models, ledger, fake=True)
        s = asyncio.run(run_all(cases, ["deepseek_flash"], 1, client, out, concurrency=1))
        assert s.planned == 3
        rows = [json.loads(x) for x in (out / "deepseek_flash.jsonl").read_text().splitlines()]
        assert {r["thinking"] for r in rows} == {"disabled"}
        again = asyncio.run(run_all(cases, ["deepseek_flash"], 1, client, out, concurrency=1))
        assert again.planned == 0 and again.skipped_existing == 3
        changed = Client(
            {"deepseek_flash": replace(models["deepseek_flash"], thinking=None)}, ledger, fake=True
        )
        with pytest.raises(ValueError, match="different generation settings"):
            asyncio.run(run_all(cases, ["deepseek_flash"], 1, changed, out, concurrency=1))


def test_unmeasured_probe_models_are_refused_unless_worst_case_is_opted_into(tmp_path):
    """The full run keeps refusing a model with no measurements; a probe run can opt into
    budgeting each call at its worst case. Fake transport, $0."""
    from dataclasses import replace

    from bench.client.providers import FakeProvider
    from bench.gen.build import generate

    loaded = load_models(ROOT / "archive/config/models_probe.yaml")
    # Keys with no measurement file anywhere (the probe keys themselves are measured now).
    probe = {
        "unmeasured_nothink": replace(loaded["deepseek_flash_nothink"], key="unmeasured_nothink"),
        "unmeasured_lite": replace(loaded["gemini_flash_lite"], key="unmeasured_lite"),
    }
    cases = [b.case for b in generate(2)]
    keys = ["unmeasured_nothink", "unmeasured_lite"]
    provider = FakeProvider()
    with Ledger(tmp_path / "l.jsonl", {"google": 55.0, "deepseek": 5.0}) as ledger:
        client = Client(probe, ledger, fake=True, providers={"fake": provider})
        with pytest.raises(ValueError, match="no usable token measurements"):
            asyncio.run(run_all(cases, keys, 1, client, tmp_path / "a", concurrency=1))
        assert not provider.calls
        logs: list[str] = []
        s = asyncio.run(
            run_all(
                cases,
                keys,
                1,
                client,
                tmp_path / "b",
                concurrency=1,
                log=logs.append,
                preflight_worst_case_unmeasured=True,
            )
        )
    assert s.planned == 4 and len(provider.calls) == 4
    assert sum("budgeting all 2 calls at their worst case" in x for x in logs) == 2
    rows = [
        json.loads(x) for x in (tmp_path / "b/unmeasured_nothink.jsonl").read_text().splitlines()
    ]
    assert {r["thinking"] for r in rows} == {"disabled"}
    rows = [json.loads(x) for x in (tmp_path / "b/unmeasured_lite.jsonl").read_text().splitlines()]
    assert {r["thinking"] for r in rows} == {"default"}


def test_preflight_prices_the_nothink_contestant_from_the_probe_measurements(tmp_path):
    """All four contestants are measured on the 60 calibration cases (three in
    archive/results/s2_calibration2, deepseek_flash_nothink in archive/results/probe), so the
    full run's preflight needs no worst-case flag."""
    from bench.client.providers import FakeProvider
    from bench.gen.build import generate

    keys = ["gemini_flash", "gemini_pro", "deepseek_flash", "deepseek_flash_nothink"]
    provider = FakeProvider()
    logs: list[str] = []
    with Ledger(tmp_path / "l.jsonl", {"google": 55.0, "deepseek": 5.0}) as ledger:
        client = Client(load_models(), ledger, fake=True, providers={"fake": provider})
        s = asyncio.run(
            run_all([b.case for b in generate(2)], keys, 1, client, tmp_path / "o", log=logs.append)
        )
    assert s.planned == 8 and len(provider.calls) == 8
    assert any("estimate deepseek_flash_nothink (probe)" in x for x in logs)
    assert any("estimate deepseek_flash (s2_calibration2)" in x for x in logs)
    assert not any("worst case" in x for x in logs)


def test_bench_run_defaults_to_the_four_contestants():
    from bench import cli

    assert cli.DEFAULT_MODELS.split(",") == [
        "gemini_flash",
        "gemini_pro",
        "deepseek_flash",
        "deepseek_flash_nothink",
    ]
    assert set(cli.DEFAULT_MODELS.split(",")) == set(load_models())
