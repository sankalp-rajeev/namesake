"""Runner: one row per key, resume without duplicates, result-row contract."""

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
    "finish_reason",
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


def test_resume_checks_versions_and_fingerprints(tmp_path):
    cases = [b.case for b in generate(2)]
    go(tmp_path, cases, runs=1)
    path = tmp_path / "res/a.jsonl"
    rows = load_rows(path)
    rows[0].update(model_version="fake:other", system_fingerprint="a")
    rows[1].update(system_fingerprint="b")
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    messages = []
    with Ledger(tmp_path / "l.jsonl", {"google": 1.0}) as ledger:
        client = Client(SPECS, ledger, fake=True)
        summary = asyncio.run(run_all(cases, ["a"], 2, client, path.parent, log=messages.append))
    assert summary.versions == {"a": {"fake:other", "fake:a-id"}}
    assert summary.fingerprints == {"a": {"a", "b"}}
    assert any("mixed model_version" in m for m in messages)
    assert any("mixed system_fingerprint" in m for m in messages)
    assert any("4/4 rows" in m and "wall" in m for m in messages)


def test_resume_preserves_complete_final_row_and_repairs_partial_utf8(tmp_path):
    cases = [b.case for b in generate(2)]
    go(tmp_path, cases, runs=1)
    a, b = (tmp_path / "res" / f"{m}.jsonl" for m in ("a", "b"))
    a.write_bytes(a.read_bytes().rstrip(b"\n"))
    b.write_bytes(b.read_bytes() + b'{"x":"\xc3')
    assert go(tmp_path, cases, runs=1).written == 0
    assert a.read_bytes().endswith(b"\n") and b.read_bytes().endswith(b"\n")
    assert len(all_rows(tmp_path)) == 4


def test_preflight_skips_existing_and_stops_before_any_calls(tmp_path):
    from bench.config import load_models

    models = load_models()
    cases = [b.case for b in generate(3)]
    provider = FakeProvider()
    path = tmp_path / "fake.jsonl"
    with Ledger(path, {"google": 0.9}) as ledger:
        client = Client(models, ledger, fake=True, providers={"fake": provider})
        args = (cases, ["gemini_pro"], 1, client, tmp_path / "res")
        # Three simultaneous Argon worst cases exceed the remaining budget.
        blocked = asyncio.run(run_all(*args))
        assert blocked.budget_exceeded and not provider.calls and not path.read_bytes()
        assert asyncio.run(run_all(*args, limit=2)).written == 2
        # An existing hold reduces the available balance before a resume.
        reserved = ledger.reserve(models["gemini_pro"], 100, 30000)
        assert asyncio.run(run_all(*args)).budget_exceeded
        assert len(provider.calls) == 2
        ledger.release(reserved)
        resumed = asyncio.run(run_all(*args))
        assert resumed.written == 1 and resumed.skipped_existing == 2
        assert len(provider.calls) == 3


def test_provider_limits_even_in_fake_mode(tmp_path):
    from collections import Counter

    from bench.config import load_models

    models = load_models()
    active, peaks = Counter(), Counter()
    prompts = {}

    class Measured(FakeProvider):
        async def generate(self, spec, system, user, schema, temperature):
            name = models[spec.key].provider
            active[name] += 1
            peaks[name] = max(active[name], peaks[name])
            cid = json.loads(user.split("\n", 1)[1])["case_id"]
            prompts.setdefault(cid, set()).add((system, user))
            await asyncio.sleep(0)
            active[name] -= 1
            return await super().generate(spec, system, user, schema, temperature)

    cases = [b.case for b in generate(10)]
    with Ledger(tmp_path / "l.jsonl", {"google": 55, "deepseek": 5}) as ledger:
        client = Client(models, ledger, fake=True, providers={"fake": Measured()})
        summary = asyncio.run(run_all(cases, list(models), 2, client, tmp_path / "res"))
    assert peaks == {"vertex": 8, "deepseek": 8}
    assert summary.written == 80 and summary.errors == 0  # 4 contestants x 10 cases x 2 runs
    assert len(prompts) == 10 and all(len(p) == 1 for p in prompts.values())


def test_preflight_uses_measured_tokens_for_remaining_spend(tmp_path):
    from bench.config import load_models

    models = load_models()
    cases = [b.case for b in generate(30)]
    provider = FakeProvider()
    path = tmp_path / "ledger.jsonl"
    # The outstanding cost alone exceeds $1 at the Argon mean from the first 30-case run.
    path.write_text(json.dumps({"bucket": "google", "cost_usd": 54.0}) + "\n")
    with Ledger(path, {"google": 55}) as ledger:
        client = Client(models, ledger, fake=True, providers={"fake": provider})
        summary = asyncio.run(
            run_all(cases, ["gemini_pro"], 5, client, tmp_path / "out", concurrency=1)
        )
        assert summary.budget_exceeded and "preflight" in summary.budget_exceeded
        assert ledger.spent("google") == 54 and not provider.calls


def test_preflight_prefers_hardened_measurements_and_logs_source(tmp_path, monkeypatch):
    from bench.config import load_models
    from bench.run import preflight

    models = load_models()
    cases = [b.case for b in generate(5)]
    provider = FakeProvider()
    s1 = tmp_path / "results/s1"
    s2 = tmp_path / "results/s2_calibration"
    monkeypatch.setattr(preflight, "S1_RESULTS", s1)
    monkeypatch.setattr(preflight, "S2_RESULTS", s2)
    s1.mkdir(parents=True)
    row = {
        "model_key": "gemini_pro",
        "model_version": models["gemini_pro"].model_id,
        "run_idx": 0,
        "error": None,
        "input_tokens": 1000,
        "output_tokens": 300,
    }
    (s1 / "gemini_pro.jsonl").write_text(json.dumps(row) + "\n")

    with Ledger(tmp_path / "ledger.jsonl", {"google": 0.50}) as ledger:
        client = Client(models, ledger, fake=True, providers={"fake": provider})
        logs = []

        def run(out):
            return asyncio.run(
                run_all(
                    cases, ["gemini_pro"], 1, client, tmp_path / out, concurrency=1, log=logs.append
                )
            )

        # The 30-case run's measurements fit with one worst-case hold; the same keys exceed the
        # cap with the hardened calibration-run measurements.
        assert run("fallback").written == 5
        assert any("S-1" in line and str(s1) in line for line in logs)
        assert any("projection google: $0.0500" in line for line in logs)
        logs.clear()
        s2.mkdir()
        row.update(input_tokens=2500, output_tokens=2500)
        (s2 / "gemini_pro.jsonl").write_text(json.dumps(row) + "\n")
        assert run("hardened").budget_exceeded
        assert any("V-14" in line and str(s2) in line for line in logs)
        assert any("projection google: $0.3000" in line for line in logs)
        assert len(provider.calls) == 5


def test_preflight_does_not_mix_partial_calibration_with_first_run_measurements(
    tmp_path, monkeypatch
):
    import pytest

    from bench.config import load_models
    from bench.run import preflight

    monkeypatch.setattr(preflight, "S2_RESULTS", tmp_path)
    (tmp_path / "gemini_flash.jsonl").touch()
    provider = FakeProvider()
    with Ledger(tmp_path / "ledger.log", {"google": 55}) as ledger:
        client = Client(load_models(), ledger, fake=True, providers={"fake": provider})
        with pytest.raises(ValueError, match="no usable token measurements for gemini_pro"):
            asyncio.run(
                run_all([next(generate(1)).case], ["gemini_pro"], 1, client, tmp_path / "out")
            )
    assert not provider.calls


def test_resume_refuses_duplicate_rows_or_changed_settings(tmp_path):
    import pytest

    cases = [b.case for b in generate(1)]
    go(tmp_path, cases, runs=1)
    path = tmp_path / "res/a.jsonl"
    data = path.read_text()
    path.write_text(data + data)
    with pytest.raises(ValueError, match="duplicate result"):
        go(tmp_path, cases, runs=2)
    row = json.loads(data)
    row["max_output_tokens"] *= 2
    path.write_text(json.dumps(row) + "\n")
    with pytest.raises(ValueError, match="generation settings"):
        go(tmp_path, cases, runs=2)


def test_retry_errors_reruns_only_failed_keys_and_archives_them(tmp_path):
    """Error retry: resume skips error rows; --retry-errors calls exactly those keys again."""
    from bench.config import load_models
    from bench.run.runner import load_rows

    models = {k: v for k, v in load_models().items() if k == "deepseek_flash"}
    cases = [b.case for b in generate(4)]
    out = tmp_path / "res"
    with Ledger(tmp_path / "l.jsonl", {"google": 1, "deepseek": 1}) as ledger:
        failing = FakeProvider(script={"deepseek_flash": ["permanent", "ok", "ok", "garbage"]})
        client = Client(models, ledger, fake=True, providers={"fake": failing})
        first = asyncio.run(run_all(cases, ["deepseek_flash"], 1, client, out, concurrency=1))
        rows = load_rows(out / "deepseek_flash.jsonl")
        assert first.errors == 1 and sum(bool(r["error"]) for r in rows) == 1
        assert sum(bool(r["parse_error"]) for r in rows) == 1
        # A plain resume does not retry the error row.
        again = asyncio.run(run_all(cases, ["deepseek_flash"], 1, client, out, concurrency=1))
        assert again.planned == 0
        ok = FakeProvider()
        client = Client(models, ledger, fake=True, providers={"fake": ok})
        retried = asyncio.run(
            run_all(cases, ["deepseek_flash"], 1, client, out, concurrency=1, retry_errors=True)
        )
    assert retried.planned == 1 and len(ok.calls) == 1
    rows = load_rows(out / "deepseek_flash.jsonl")
    keys = [(r["case_id"], r["run_idx"]) for r in rows]
    assert len(rows) == 4 and len(set(keys)) == 4
    assert not any(r["error"] for r in rows)
    assert sum(bool(r["parse_error"]) for r in rows) == 1  # the parse failure is kept
    archived = load_rows(out / "deepseek_flash.errors.jsonl")
    assert len(archived) == 1 and archived[0]["error"]
