"""Hand-check selection for the manual label check: 60 cases, every level covered, deterministic."""

from bench.gen import handcheck
from bench.gen.build import generate


def test_selection_covers_every_level_and_is_deterministic():
    cases = [b.case for b in generate(300)]
    a = handcheck.select(cases, 60)
    b = handcheck.select(cases, 60)
    assert [c["case_id"] for c in a] == [c["case_id"] for c in b]
    assert len(a) == 60 and len({c["case_id"] for c in a}) == 60
    assert min(handcheck.coverage(a).values()) >= handcheck.MIN_PER_LEVEL
    esc = sum(c["truth"]["decision"] == "ESCALATE" for c in a) / 60
    assert 0.35 <= esc <= 0.55


def test_sheet_and_view(tmp_path):
    cases = [b.case for b in generate(80, seed=2)]
    chosen = handcheck.select(cases, 60)
    handcheck.write_sheet(chosen, tmp_path / "s.csv")
    lines = (tmp_path / "s.csv").read_text().splitlines()
    assert lines[0] == "case_id,decision_truth,agree,comment" and len(lines) == 61
    view = handcheck.render_view(chosen, "x.jsonl")
    assert view.count("<details>") == 60 and chosen[0]["evidence"][0]["body"] in view


def test_handcheck_cli_accepts_a_relative_path(tmp_path, monkeypatch):
    """`bench gen --handcheck data/cases/x.jsonl` run from the repo root."""
    import json

    from bench import cli
    from bench.gen.build import generate

    (tmp_path / "labels").mkdir()
    (tmp_path / "data").mkdir()
    (tmp_path / "data/c.jsonl").write_text(
        "".join(json.dumps(b.case, ensure_ascii=False) + "\n" for b in generate(120))
    )
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    monkeypatch.chdir(tmp_path)
    assert cli.main(["gen", "--handcheck", "data/c.jsonl"]) == 0
    view = (tmp_path / "labels/cases_handcheck_60.md").read_text()
    assert "data/c.jsonl" in view


def test_a_filled_sheet_is_never_overwritten(tmp_path):
    import csv

    import pytest

    from bench.gen.build import generate

    cases = [b.case for b in generate(120)]
    chosen = handcheck.select(cases, 60)
    sheet = tmp_path / "s.csv"
    assert handcheck.write_sheet(chosen, sheet) is True  # blank sheet
    rows = list(csv.DictReader(sheet.open()))
    rows[0]["agree"], rows[0]["comment"] = "y", "owner note"
    with sheet.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    filled = sheet.read_bytes()
    assert handcheck.write_sheet(chosen, sheet) is False  # same cases + decisions: kept
    assert sheet.read_bytes() == filled
    flipped = [dict(c, truth=dict(c["truth"], decision="CLEAR")) for c in chosen]
    if [c["truth"]["decision"] for c in flipped] != [c["truth"]["decision"] for c in chosen]:
        with pytest.raises(handcheck.FilledSheetError):
            handcheck.write_sheet(flipped, sheet)
    assert sheet.read_bytes() == filled
