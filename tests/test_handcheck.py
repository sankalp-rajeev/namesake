"""Hand-check selection (V-4 support): 60 cases, every level covered, deterministic."""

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
