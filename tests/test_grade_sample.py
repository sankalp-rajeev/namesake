"""r8 D-17 / FR-3: deepseek_flash grades a seeded stratified 400-note run-0 sample (100 per
contestant, 50 true-ESCALATE + 50 true-CLEAR) that always contains the owner's 80 labelled
notes; unparsed answers count FAIL with no call; the human sheet is checked before any call."""

import asyncio
import csv
import json
from collections import Counter

import pytest

from bench.config import ROOT
from bench.grade.review import CONTESTANTS
from bench.grade.runner import d17_sample, grade_all, human_keys, load_grader_config, rows
from tests.test_grade import Spy, inputs, key

D17 = ROOT / "config/grader.toml"


def test_default_grader_config_grades_a_sample():
    assert load_grader_config(D17) == ("deepseek_flash", 50)


def test_sample_is_400_stratified_contains_the_human_80_and_is_deterministic(tmp_path):
    paths = inputs(tmp_path, 300)
    cases_path, results, grades, labels = paths
    spy = Spy()
    asyncio.run(grade_all(spy, *paths, grader_config=D17))
    human = human_keys(labels / "notes_human_80.csv")
    graded = [key(r) for r in rows(grades / "deepseek_flash.jsonl")]
    assert spy.calls == {"deepseek_flash": 400} and len(set(graded)) == 400
    assert set(human) <= set(graded) and len(human) == 80
    cases = {json.loads(x)["case_id"]: json.loads(x) for x in cases_path.read_text().splitlines()}
    assert Counter((k[1], cases[k[0]]["truth"]["decision"]) for k in graded) == {
        (m, d): 50 for m in CONTESTANTS for d in ("CLEAR", "ESCALATE")
    }
    assert not (grades / "gemini_flash.jsonl").exists()  # no Gemini grader in D-17
    from bench.grade.runner import load_inputs

    c, notes = load_inputs(cases_path, results)
    assert d17_sample(c, notes, human, 50) == d17_sample(c, notes, list(reversed(human)), 50)


def test_unparsed_answers_are_eligible_and_fail_without_a_call(tmp_path):
    paths = inputs(tmp_path, 300)
    _, results, grades, labels = paths
    path = results / "deepseek_flash_nothink.jsonl"
    data = [json.loads(x) for x in path.read_text().splitlines()]
    for r in data:  # every run-0 note of this contestant failed to parse
        if r["run_idx"] == 0 and int(r["case_id"][-4:]) % 3 == 0:
            r["parsed"] = None
    path.write_text("".join(json.dumps(r) + "\n" for r in data))
    spy = Spy()
    asyncio.run(grade_all(spy, *paths, grader_config=D17))
    graded = list(rows(grades / "deepseek_flash.jsonl"))
    unparsed = [r for r in graded if r["error"] == "missing parsed contestant response"]
    assert unparsed and all(r["overall"] == "FAIL" and r["cost_usd"] == 0 for r in unparsed)
    assert len(graded) == 400 and spy.calls["deepseek_flash"] == 400 - len(unparsed)


def test_a_different_human_sheet_stops_before_any_call(tmp_path):
    paths = inputs(tmp_path, 300)
    _, _, grades, labels = paths
    asyncio.run(grade_all(None, *paths, grader_config=D17))  # writes the sheet, no client
    sheet = labels / "notes_human_80.csv"
    owner = tmp_path / "owner.csv"
    rows_ = list(csv.DictReader(sheet.open()))
    rows_[0]["case_id"] = "FCB-9999"
    with owner.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_)
    spy = Spy()
    with pytest.raises(ValueError, match="human sample differs"):
        asyncio.run(grade_all(spy, *paths, grader_config=D17, human_sheet=owner))
    assert not spy.calls and not grades.exists()
    asyncio.run(grade_all(spy, *paths, grader_config=D17, human_sheet=sheet))
    assert spy.calls == {"deepseek_flash": 400}
