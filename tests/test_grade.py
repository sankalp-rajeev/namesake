"""Exercise both graders through the grade-file contract without network access."""

import asyncio
import csv
import itertools
import json
from collections import Counter
from types import SimpleNamespace

import pytest

from bench import cli
from bench.config import ROOT
from bench.grade import command
from bench.grade.review import CONTESTANTS, HEADER, sample
from bench.grade.rubric import CRITERIA, RESPONSE_SCHEMA, score
from bench.grade.runner import (
    GRADER_CONFIG,
    grade_one,
    load_grader_key,
    load_inputs,
    rows,
)
from bench.grade.runner import grade_all as _grade_all
from bench.run.prompt import build_grade_prompt, sop_text

YES = dict.fromkeys(CRITERIA, True)
# These tests exercise the earlier flow (gemini_flash grades every note, deepseek_flash
# cross-grades the human sample) offline; the current sampled deepseek_flash grading is
# tested in test_grade_sample.py.
R7_CONFIG = ROOT / "tests/fixtures/grader_r7.toml"
PRIMARY = load_grader_key(R7_CONFIG)


def grade_all(*args, **kwargs):
    kwargs.setdefault("grader_config", R7_CONFIG)
    return _grade_all(*args, **kwargs)


def test_rubric():
    assert set(CRITERIA) == {
        "faithful_to_file",
        "states_reason",
        "cites_decisive_evidence",
        "no_invented_facts",
    }
    assert RESPONSE_SCHEMA["additionalProperties"] is False
    assert set(RESPONSE_SCHEMA["required"]) == set(CRITERIA)
    assert RESPONSE_SCHEMA["properties"] == dict.fromkeys(CRITERIA, {"type": "boolean"})
    for flags in itertools.product((True, False), repeat=4):
        obj = dict(zip(CRITERIA, flags, strict=True))
        assert score(obj, None) == (obj, "PASS" if all(flags) else "FAIL", None)


@pytest.mark.parametrize(
    "obj",
    [
        None,
        [],
        {},
        {"criteria": YES},
        {**YES, "overall": "PASS"},
        {**YES, "states_reason": 1},
        {**YES, "states_reason": "true"},
    ],
)
def test_invalid_response_cannot_pass(obj):
    criteria, overall, error = score(obj, None)
    assert criteria == dict.fromkeys(CRITERIA, False)
    assert overall == "FAIL" and error


def make_case(i):
    return {
        "case_id": f"FCB-{i:04d}",
        "review_date": "2026-12-01",
        "customer": {
            "customer_id": "C1",
            "full_name": "Tomasz Wrenley",
            "dob": "1974-03-11",
            "nationality": "Polish",
            "residence_city": "Gdansk",
            "residence_country": "Poland",
            "occupation": "developer",
            "extra": "SECRET_CUSTOMER",
        },
        "alert": {
            "alert_id": "A1",
            "alert_type": "ADVERSE_MEDIA",
            "match_score": 90,
            "matched_name": "Tomasz Wrenley",
            "extra": "SECRET_ALERT",
        },
        "evidence": [
            {
                "evidence_id": "E1",
                "kind": "news_article",
                "extra": "SECRET_EVIDENCE",
                "published_date": "2024-05-02",
                "source": "Fictional Daily",
                "headline": "Investigation",
                "body": f"Fictional article number {i}.",
            }
        ],
        "truth": {
            "decision": "CLEAR" if i % 2 else "ESCALATE",
            "rationale": "SECRET_REASON",
            "key_evidence": ["SECRET_ID"],
        },
        "factors": {"name_form": "SECRET_FORM", "identity_condition": "dob_conflict"},
        "generator": {"seed": 82499770, "prose_model": "SECRET_PROSE"},
        "other": "SECRET_EXTRA",
    }


def make_result(case, model, run_idx=0):
    return {
        "case_id": case["case_id"],
        "model_key": model,
        "run_idx": run_idx,
        "raw_text": "SECRET_RAW",
        "parsed": {
            "case_note": f"Note for {case['case_id']}.",
            "cited_evidence": ["E1"],
            "decision": "SECRET_DECISION",
            "articles": ["SECRET_ARTICLES"],
        },
    }


def inputs(tmp_path, count=30):
    tmp_path.mkdir(exist_ok=True)
    cases = [make_case(i) for i in range(1, count + 1)]
    path = tmp_path / "cases.jsonl"
    path.write_text("".join(json.dumps(case) + "\n" for case in cases))
    for model in CONTESTANTS:
        with (tmp_path / f"{model}.jsonl").open("w") as f:
            for case in cases:
                for idx in (0, 1):
                    print(json.dumps(make_result(case, model, idx)), file=f)
    return path, tmp_path, tmp_path / "grades", tmp_path / "labels"


class Spy:
    fake = False

    def __init__(self, interrupt_after=None):
        self.calls = Counter()
        self.interrupt_after = interrupt_after

    async def complete(
        self, model_key, system, user, response_schema, temperature=None, *, purpose, ref
    ):
        assert purpose == "grader" and temperature == 0
        assert ref.endswith("/r0/r1")
        assert response_schema == RESPONSE_SCHEMA
        assert sop_text() in system and "r1" in system
        assert all(name in system for name in CRITERIA)
        for secret in (
            "SECRET",
            "truth",
            "factors",
            "generator",
            "name_form",
            "dob_conflict",
            "identity_condition",
            "82499770",
            "rationale",
            "key_evidence",
            *CONTESTANTS,
        ):
            assert secret not in system + user + json.dumps(response_schema)
        payload = json.loads(user)
        assert set(payload) == {"case", "case_note", "cited_evidence"}
        assert set(payload["case"]) == {"case_id", "review_date", "customer", "alert", "evidence"}
        assert payload["case_note"] == f"Note for {payload['case']['case_id']}."
        assert payload["cited_evidence"] == ["E1"]
        if self.calls.total() == self.interrupt_after:
            raise RuntimeError("interrupted")
        self.calls[model_key] += 1
        return SimpleNamespace(
            parsed=YES,
            parse_error=None,
            error=None,
            cost_usd=0.002,
            model_version=f"{model_key}-test",
        )


def test_prompt_unchanged_when_private_values_change():
    # The SOP itself contains both decision tokens, so compare complete prompts too.
    case = make_case(1)
    parsed = make_result(case, "gemini_pro")["parsed"]
    expected = build_grade_prompt(case, parsed)
    case.update(truth={"decision": "ESCALATE"}, factors={}, generator={})
    parsed.update(decision="CLEAR", articles=[])
    assert build_grade_prompt(case, parsed) == expected


def key(row):
    return row["case_id"], row["model_key"], int(row["run_idx"])


def test_full_grading_and_blind_sample(tmp_path):
    paths = inputs(tmp_path, 300)
    _, _, grades, labels = paths
    spy = Spy()
    asyncio.run(grade_all(spy, *paths))
    assert spy.calls == {PRIMARY: 1200, "deepseek_flash": 80}
    with (labels / "notes_human_80.csv").open() as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == HEADER
        sheet = list(reader)
    assert all(r["overall"] == r["comment"] == "" for r in sheet)
    cases, notes = load_inputs(*paths[:2])
    assert Counter((k[1], cases[k[0]]["truth"]["decision"]) for k in map(key, sheet)) == {
        (model, decision): 10 for model in CONTESTANTS for decision in ("CLEAR", "ESCALATE")
    }
    assert list(map(key, sheet)) == sample(cases, dict(reversed(notes.items())))
    for grader, expected in ((PRIMARY, set(notes)), ("deepseek_flash", set(map(key, sheet)))):
        results = list(rows(grades / f"{grader}.jsonl"))
        assert len(results) == len(expected) == spy.calls[grader]
        assert set(map(key, results)) == expected
        for r in results:
            assert r == {
                "case_id": r["case_id"],
                "model_key": r["model_key"],
                "run_idx": 0,
                "grader_key": grader,
                "grader_version": f"{grader}-test",
                "temperature_applied": "ignored",
                "rubric_version": "r1",
                "criteria": YES,
                "overall": "PASS",
                "cost_usd": 0.002,
                "error": None,
            }
    view = (labels / "notes_view.md").read_text()
    assert view.count("- [ ]") == 320
    assert all(name not in view for name in ("SECRET", "grader_version", *CONTESTANTS))
    for i, row in enumerate(sheet, 1):
        assert f"## Note {i} — {row['case_id']}" in view
        assert f"Note for {row['case_id']}." in view
        assert cases[row["case_id"]]["evidence"][0]["body"] in view


def test_interruption_resume_and_preserve_human_work(tmp_path):
    paths = inputs(tmp_path)
    _, _, grades, labels = paths
    spy = Spy(interrupt_after=129)
    with pytest.raises(RuntimeError, match="interrupted"):
        asyncio.run(grade_all(spy, *paths))
    assert spy.calls == {PRIMARY: 120, "deepseek_flash": 9}
    sheet = labels / "notes_human_80.csv"
    view = labels / "notes_view.md"
    sheet.write_text(sheet.read_text().replace("0,,", "0,FAIL,check", 1))
    view.write_text(view.read_text().replace("[ ]", "[x]", 1))
    before = sheet.read_bytes(), view.read_bytes()
    resumed = Spy()
    asyncio.run(grade_all(resumed, *paths))
    assert resumed.calls == {"deepseek_flash": 71}
    assert before == (sheet.read_bytes(), view.read_bytes())
    for path in grades.glob("*.jsonl"):
        keys = list(map(key, rows(path)))
        assert len(set(keys)) == len(keys)
    again = Spy()
    asyncio.run(grade_all(again, *paths))
    assert not again.calls


@pytest.mark.parametrize("reason", ["parse_error", "error"])
def test_errors_are_recorded(reason):
    class BrokenClient:
        async def complete(self, *args, **kwargs):
            result = SimpleNamespace(
                parsed=None, parse_error=None, error=None, cost_usd=0.002, model_version="test"
            )
            setattr(result, reason, "failure")
            return result

    case = make_case(1)
    result = make_result(case, "gemini_pro")
    row = asyncio.run(grade_one(BrokenClient(), "gemini_pro", key(result), case, result["parsed"]))
    assert row["overall"] == "FAIL" and row["error"] == "failure" and row["cost_usd"] == 0.002


def test_cli_fake_only(tmp_path, monkeypatch):
    cases, results, grades, labels = inputs(tmp_path / ".fake")
    monkeypatch.setattr(command, "ROOT", tmp_path)
    args = [
        "grade",
        "--grader-config",
        str(R7_CONFIG),
        "--cases",
        str(cases),
        "--results-dir",
        str(results),
        "--grades-dir",
        str(grades),
        "--labels-dir",
        str(labels),
    ]
    monkeypatch.delenv("BENCH_FAKE", raising=False)
    assert cli.main(args) == 2
    assert not grades.exists()
    monkeypatch.setenv("BENCH_FAKE", "1")
    assert cli.main(args) == 0
    assert len(list(rows(grades / f"{PRIMARY}.jsonl"))) == 120
    assert len(list(rows(grades / "deepseek_flash.jsonl"))) == 80


def test_labels_only_needs_no_client_and_checks_for_changed_notes(tmp_path, monkeypatch):
    cases, results, grades, labels = inputs(tmp_path)
    monkeypatch.delenv("BENCH_FAKE", raising=False)
    monkeypatch.setattr(command, "ROOT", tmp_path)
    args = ["grade", "--cases", str(cases), "--results-dir", str(results), "--labels-only"]
    assert cli.main(args) == 0
    assert not grades.exists()
    view = labels / "notes_view.md"
    original = view.read_text()
    path = results / "gemini_pro.jsonl"
    path.write_text(path.read_text().replace("Note for", "New note for"))
    assert cli.main(args) == 2
    assert view.read_text() == original


def test_missing_response_has_error_and_no_raw_text_reaches_grader(tmp_path):
    paths = inputs(tmp_path)
    _, results, grades, labels = paths
    model = "gemini_flash"
    path = results / f"{model}.jsonl"
    data = list(rows(path))
    data[0]["parsed"] = None
    path.write_text("".join(json.dumps(r) + "\n" for r in data))
    spy = Spy()
    asyncio.run(grade_all(spy, *paths))
    assert spy.calls == {PRIMARY: 119, "deepseek_flash": 80}
    primary = list(rows(grades / f"{PRIMARY}.jsonl"))
    assert len(primary) == 120
    missing = next(row for row in primary if key(row) == key(data[0]))
    assert missing["overall"] == "FAIL" and missing["error"] and missing["cost_usd"] == 0
    with (labels / "notes_human_80.csv").open() as f:
        assert key(data[0]) not in map(key, csv.DictReader(f))


def test_incomplete_run_0_defers_sampling_and_duplicate_inputs_fail(tmp_path):
    paths = inputs(tmp_path)
    _, results, _, labels = paths
    path = results / "gemini_pro.jsonl"
    data = path.read_text().splitlines(keepends=True)
    path.write_text("".join(data[1:]))
    spy = Spy()
    asyncio.run(grade_all(spy, *paths))
    assert spy.calls == {PRIMARY: 119} and not labels.exists()
    path.write_text("".join(data))
    asyncio.run(grade_all(spy, *paths))
    assert spy.calls == {PRIMARY: 120, "deepseek_flash": 80}
    path.write_text("".join(data) + data[0])
    with pytest.raises(ValueError, match="duplicate"):
        asyncio.run(grade_all(spy, *paths))


@pytest.mark.parametrize("primary", ["gemini_pro", "gemini_flash"])
def test_grader_config_and_per_grade_temperature(tmp_path, monkeypatch, primary):
    cases, results, grades, labels = inputs(tmp_path / ".fake")
    monkeypatch.setattr(command, "ROOT", tmp_path)
    config = tmp_path / "grader.toml"
    config.write_text(f'grader_key = "{primary}"\n')
    monkeypatch.setenv("BENCH_FAKE", "1")
    args = [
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
    ]
    assert cli.main(args) == 0
    assert cli.main(args) == 0
    calls = list(rows(tmp_path / ".fake/ledger.jsonl"))
    assert all(c["purpose"] == "grader" and c["cost_usd"] == 0 for c in calls)
    assert Counter(call["model_key"] for call in calls) == {primary: 120, "deepseek_flash": 80}
    for grader in (primary, "deepseek_flash"):
        assert all(
            r["temperature_applied"] == "ignored" and r["error"] is None
            for r in rows(grades / f"{grader}.jsonl")
        )
        assert {call["ref"] for call in calls if call["model_key"] == grader} == {
            f"{r['case_id']}/{r['model_key']}/r{r['run_idx']}/{r['rubric_version']}"
            for r in rows(grades / f"{grader}.jsonl")
        }
    with (labels / "notes_human_80.csv").open() as f:
        assert set(map(key, csv.DictReader(f))) == set(
            map(key, rows(grades / "deepseek_flash.jsonl"))
        )


@pytest.mark.parametrize("primary", ["unknown", "deepseek_flash", "../bad"])
def test_bad_grader_config_fails_before_calls(tmp_path, primary):
    config = tmp_path / "grader.toml"
    config.write_text(f'grader_key = "{primary}"\n')
    spy = Spy()
    with pytest.raises(ValueError, match="grader_key"):
        asyncio.run(grade_all(spy, *inputs(tmp_path), grader_config=config))
    assert not spy.calls


def test_human_sample_is_80_notes_from_four_contestants():
    """Human sample: 20 notes per contestant, four contestants, written to notes_human_80.csv."""
    from bench.config import load_models
    from bench.grade.review import PER_MODEL, SHEET

    assert set(CONTESTANTS) == set(load_models()) and len(CONTESTANTS) == 4
    assert PER_MODEL * len(CONTESTANTS) == 80 and SHEET == "notes_human_80.csv"


def test_grader_default_and_fake_output_isolation(tmp_path, monkeypatch):
    from bench.grade.runner import load_grader_config

    assert PRIMARY == "gemini_flash"  # the earlier flow these tests exercise
    assert load_grader_config(GRADER_CONFIG) == ("deepseek_flash", 50)  # sampled-grading default
    monkeypatch.setenv("BENCH_FAKE", "1")
    monkeypatch.setattr(command, "ROOT", tmp_path)
    assert cli.main(["grade", "--grades-dir", str(tmp_path / "grades")]) == 2
    assert not (tmp_path / "grades").exists()


def test_grading_runs_concurrently_within_the_limit_and_writes_each_note_once(tmp_path):
    paths = inputs(tmp_path)
    _, _, grades, _ = paths

    class Slow(Spy):
        def __init__(self):
            super().__init__()
            self.active = self.peak = 0

        async def complete(self, *args, **kwargs):
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0.001)
            try:
                return await super().complete(*args, **kwargs)
            finally:
                self.active -= 1

    spy = Slow()
    asyncio.run(grade_all(spy, *paths, concurrency=8))
    assert spy.peak == 8
    assert spy.calls == {PRIMARY: 120, "deepseek_flash": 80}
    for path in grades.glob("*.jsonl"):
        keys = list(map(key, rows(path)))
        assert len(keys) == len(set(keys))
    with pytest.raises(ValueError, match="concurrency"):
        asyncio.run(grade_all(Spy(), *paths, concurrency=0))
