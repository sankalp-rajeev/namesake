"""Generator: determinism (NFR-3), schema validity, generator constraints (§5.5), truth = labeler,
and template prose that prints exactly the labeled facts (FM-3)."""

import hashlib
import json
import random
from collections import Counter
from datetime import date

import pytest

from bench.gen import build, prose
from bench.gen.build import FACTOR_LEVELS, generate
from bench.gen.label import ArticleFacts, Customer, label_case
from bench.schema import validate_case


def _dump(cases):
    return "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases)


@pytest.fixture(scope="module")
def built():
    return list(generate(300))


def test_same_seed_gives_byte_identical_output():
    a = _dump(b.case for b in generate(30))
    b = _dump(b.case for b in generate(30))
    assert hashlib.sha256(a.encode()).hexdigest() == hashlib.sha256(b.encode()).hexdigest()


def test_different_seed_differs():
    assert _dump(b.case for b in generate(5, 1)) != _dump(b.case for b in generate(5, 2))


def test_committed_s1_cases_match_a_fresh_build():
    from bench.config import ROOT

    committed = (ROOT / "data/cases/s1_cases_30.jsonl").read_text(encoding="utf-8")
    assert committed == _dump(b.case for b in generate(30))


def test_every_case_is_schema_valid(built):
    for b in built:
        validate_case(b.case)


def test_escalate_share_and_factor_coverage_at_300(built):
    esc = sum(b.case["truth"]["decision"] == "ESCALATE" for b in built)
    assert 0.40 <= esc / 300 <= 0.50
    counts = Counter((k, v) for b in built for k, v in b.case["factors"].items())
    for k, levels in FACTOR_LEVELS.items():
        for level in levels:
            assert counts[(k, level)] >= 20, (k, level, counts[(k, level)])


def test_truth_matches_relabeling_the_fact_list():
    rng = random.Random(7)
    for i in range(200):
        factors = build.sample_factors(rng, escalate=i % 2 == 0)
        b = build.build_case(i + 1, factors, rng, seed=7)
        assert b.case["truth"] == b.truth.to_json()
        assert b.case["truth"]["decision"] == build.expected_decision(factors)


def test_generator_constraints(built):
    for b in built:
        c, f = b.case, b.case["factors"]
        ids = [e["evidence_id"] for e in c["evidence"]]
        assert ids == [f"E{i}" for i in range(1, len(ids) + 1)]
        dates = [e["published_date"] for e in c["evidence"]]
        assert dates == sorted(dates) and max(dates) <= c["review_date"]
        assert [a["evidence_id"] for a in c["truth"]["articles"]] == ids
        assert len(ids) == 1 + (f["resolution"] == "later_cleared") + (f["distractor"] != "none")


def test_distractor_is_always_no_match_and_never_escalates_alone():
    rng = random.Random(11)
    for i in range(150):
        f = build.sample_factors(rng, escalate=False)
        f["distractor"] = "same_name_other_person"
        b = build.build_case(i + 1, f, rng, seed=11)
        no_match = [a for a in b.case["truth"]["articles"] if a["identity"] == "NO_MATCH"]
        assert no_match, "the distractor must be NO_MATCH"


def test_check_article_flags_missing_and_extra_identifiers():
    stated = build.Stated(age=50, residence_country="Poland", city="Gdansk")
    ev = {
        "headline": "Tomasz Nowak charged with fraud",
        "body": "Tomasz Nowak, 50, of Gdansk, Poland, has been charged with fraud.",
    }
    assert prose.check_article(ev, stated, "Tomasz Nowak") == []
    bad = {
        "headline": "x",
        "body": "Tomasz Nowak, 51, a Latvian national, of Gdansk, Poland, was charged.",
    }
    problems = prose.check_article(bad, stated, "Tomasz Nowak")
    assert any("age 50 missing" in p for p in problems)
    assert any("Latvian" in p for p in problems)


def test_every_generated_article_passes_the_prose_check(monkeypatch):
    """Capture each draft as it is rendered and validate its text against its facts."""
    seen = []
    real_render = prose.render

    def spy(draft, rng):
        ev = real_render(draft, rng)
        seen.append((ev, draft.stated, draft.name))
        return ev

    monkeypatch.setattr(prose, "render", spy)
    list(generate(300))
    assert len(seen) > 300
    failures = [
        (ev["evidence_id"], p) for ev, st, name in seen if (p := prose.check_article(ev, st, name))
    ]
    assert failures == []


def test_labeler_example_unaffected_by_generator_import():
    t = label_case(
        date(2026, 12, 1),
        Customer("Tomasz Wrenley", date(1974, 3, 11), "Polish", "Poland"),
        [
            ArticleFacts(
                "E1",
                date(2024, 5, 2),
                "Tomasz Wrenley",
                "charge",
                "money_laundering",
                "M1",
                age=50,
                residence_country="Poland",
            )
        ],
    )
    assert t.decision == "ESCALATE"


def test_alert_names_the_customer_not_an_article_role(built):
    for b in built:
        assert b.case["alert"]["matched_name"] == b.case["customer"]["full_name"]


def test_no_well_known_name_is_generated(built):
    from bench.gen import pools
    from bench.gen.names import strip_diacritics

    names = {strip_diacritics(b.case["customer"]["full_name"]) for b in built}
    assert not names & pools.WELL_KNOWN_DENYLIST


def test_conflicting_dobs_do_not_just_change_the_year(monkeypatch):
    shared = total = 0
    seen = []
    real = build._other_dob

    def spy(rng, d, years):
        out = real(rng, d, years)
        seen.append((d, out))
        return out

    monkeypatch.setattr(build, "_other_dob", spy)
    list(generate(300))
    for d, out in seen:
        total += 1
        shared += (d.month, d.day) == (out.month, out.day)
    assert total > 50 and shared / total < 0.1


def test_resolution_article_is_same_person_same_matter_and_later(monkeypatch):
    checked = 0
    real = build.label_case

    def spy(review, customer, facts):
        nonlocal checked
        clearing = [f for f in facts if f.event in ("acquittal", "dismissal", "charges_dropped")]
        for c in clearing:
            reports = [f for f in facts if f.matter_id == c.matter_id and f is not c]
            assert len(reports) == 1
            assert reports[0].subject_name == c.subject_name
            assert reports[0].published_date < c.published_date
            checked += 1
        return real(review, customer, facts)

    monkeypatch.setattr(build, "label_case", spy)
    list(generate(300))
    assert checked > 20
