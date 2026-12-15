"""Provider suspension. A fake provider answers 403 "suspended" on the 3rd call at concurrency
8: the process stops once the in-flight calls return, makes no further call, records the failure
once and exits non-zero. Same for the runner and the grader. Offline, $0."""

import asyncio
import json

import pytest

from bench import cli
from bench.client import Client, ProviderHalted
from bench.client import providers as prov
from bench.config import ROOT, load_models
from bench.gen.build import generate
from bench.grade import command
from bench.ledger import Ledger
from bench.run.runner import load_rows, run_all


class SuspendsOnThirdCall(prov.FakeProvider):
    """Every call waits briefly, so 8 are in flight together; the 3rd one is refused."""

    def __init__(self):
        super().__init__()
        self.started = 0
        self.refused = False
        self.started_after_refusal = 0

    async def generate(self, spec, system, user, schema, temperature):
        self.started += 1
        self.started_after_refusal += self.refused
        n = self.started
        await asyncio.sleep(0.01)
        if n == 3:
            self.calls.append(spec.key)
            self.refused = True  # the client halts synchronously when this propagates
            raise prov.ProviderSuspended(
                "vertex 403: 403 PERMISSION_DENIED. Consumer 'projects/0' has been suspended."
            )
        return await super().generate(spec, system, user, schema, temperature)


def test_suspension_detection():
    assert prov.is_suspension(403, "anything")
    assert prov.is_suspension(400, "Consumer 'projects/1' has been suspended.")
    assert prov.is_suspension(None, "403 PERMISSION_DENIED")
    assert not prov.is_suspension(400, "bad request")
    assert not prov.is_suspension(429, "Resource exhausted")


def test_runner_stops_every_call_after_a_suspension(tmp_path):
    models = {k: v for k, v in load_models().items() if k == "deepseek_flash"}
    cases = [b.case for b in generate(30)]
    provider = SuspendsOnThirdCall()
    logs: list[str] = []
    with Ledger(tmp_path / "l.jsonl", {"google": 1.0, "deepseek": 1.0}) as ledger:
        client = Client(models, ledger, fake=True, providers={"fake": provider})
        s = asyncio.run(
            run_all(
                cases,
                ["deepseek_flash"],
                1,
                client,
                tmp_path / "res",
                concurrency=8,
                log=logs.append,
            )
        )
        # Any later call, for any model, is refused before budget is reserved or anything sent.
        with pytest.raises(ProviderHalted):
            asyncio.run(client.complete("deepseek_flash", "s", "u", {}, purpose="contestant"))
    # Only calls already in flight when the 403 arrived; none started after it.
    assert provider.started_after_refusal == 0 and 8 <= provider.started <= 16
    assert s.halted and "suspended" in s.halted
    assert sum("HALTED" in line for line in logs) == 1  # recorded once
    rows = load_rows(tmp_path / "res/deepseek_flash.jsonl")
    # Every in-flight call that returned is written; the halted key stays undone.
    assert len(rows) == provider.started - 1 and not any(r["error"] for r in rows)
    ledger_rows = [json.loads(x) for x in (tmp_path / "l.jsonl").read_text().splitlines()]
    assert len(ledger_rows) == provider.started
    assert sum("suspended" in (r["error"] or "") for r in ledger_rows) == 1


def test_bench_run_exits_non_zero_on_a_suspension(tmp_path, monkeypatch):
    monkeypatch.setenv("BENCH_FAKE", "1")
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    monkeypatch.setattr("bench.client.FakeProvider", SuspendsOnThirdCall)
    cases = tmp_path / "cases.jsonl"
    cases.write_text("".join(json.dumps(b.case) + "\n" for b in generate(20)))
    code = cli.main(
        [
            "run",
            "--cases",
            str(cases),
            "--runs",
            "1",
            "--models",
            "deepseek_flash",
            "--out-dir",
            str(tmp_path / ".fake/res"),
            "--models-config",
            str(ROOT / "config/models.yaml"),
            "--budget-config",
            str(ROOT / "config/budget.yaml"),
        ]
    )
    assert code == 4


def _grading_inputs(tmp_path):
    from tests.test_grade import inputs

    paths = inputs(tmp_path / ".fake")
    config = tmp_path / "grader.toml"
    config.write_text('grader_key = "deepseek_flash"\nsample_per_decision = 12\n')
    return paths, config


def test_grader_stops_every_call_after_a_suspension(tmp_path):
    from bench.grade.runner import grade_all, rows

    (cases, results, grades, labels), config = _grading_inputs(tmp_path)
    provider = SuspendsOnThirdCall()
    with Ledger(tmp_path / "l.jsonl", {"google": 1.0, "deepseek": 1.0}) as ledger:
        client = Client(load_models(), ledger, fake=True, providers={"fake": provider})
        with pytest.raises(ProviderHalted, match="suspended"):
            asyncio.run(
                grade_all(
                    client, cases, results, grades, labels, grader_config=config, concurrency=8
                )
            )
    assert provider.started_after_refusal == 0 and 8 <= provider.started <= 16
    written = list(rows(grades / "deepseek_flash.jsonl"))
    assert len(written) == provider.started - 1 and not any(r["error"] for r in written)
    ledger_rows = [json.loads(x) for x in (tmp_path / "l.jsonl").read_text().splitlines()]
    assert sum("suspended" in (r["error"] or "") for r in ledger_rows) == 1


def test_bench_grade_exits_non_zero_on_a_suspension(tmp_path, monkeypatch):
    (cases, results, grades, labels), config = _grading_inputs(tmp_path)
    monkeypatch.setenv("BENCH_FAKE", "1")
    monkeypatch.setattr(command, "ROOT", tmp_path)
    monkeypatch.setattr("bench.client.FakeProvider", SuspendsOnThirdCall)
    code = cli.main(
        [
            "grade",
            "--grader-config",
            str(config),
            "--cases",
            str(cases),
            "--results-dir",
            str(results),
            "--grades-dir",
            str(grades),
            "--labels-dir",
            str(labels),
            "--human-sheet",
            str(tmp_path / "none.csv"),
        ]
    )
    assert code == 4


def test_paid_grading_refuses_any_gemini_grader(tmp_path, monkeypatch, capsys):
    """Google suspended the project during grading, so paid grading makes no Gemini calls of
    any kind; this is checked before the ledger is opened."""
    monkeypatch.delenv("BENCH_FAKE", raising=False)
    code = cli.main(
        ["grade", "--paid", "--grader-config", str(ROOT / "tests/fixtures/grader_r7.toml")]
    )
    assert code == 2 and "no Gemini calls" in capsys.readouterr().err
