"""Generator: same-seed determinism, schema validity, generator constraints, truth = labeler,
and template prose that prints exactly the labeled facts (no identifier dropped or added)."""

import hashlib
import json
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


def test_archived_first_run_cases_are_a_frozen_record():
    """The first run's 30 cases (gen-0.1.0, before the factor levels were hardened) are kept
    unchanged as evidence."""
    from bench.config import ROOT

    rows = [
        json.loads(x)
        for x in (ROOT / "archive/data/cases/s1_cases_30.jsonl").read_text().splitlines()
    ]
    assert len(rows) == 30
    assert {r["generator"]["generator_version"] for r in rows} == {"gen-0.1.0"}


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
    for plan in build.plan_cases(200, seed=7):
        relabeled = label_case(plan.review, plan.customer, [d.facts() for d in plan.drafts])
        assert relabeled == plan.truth
        assert plan.truth.decision == build.expected_decision(plan.factors, plan.boundary_inside)


def test_generator_constraints(built):
    for b in built:
        c, f = b.case, b.case["factors"]
        assert build.is_valid(f)
        ids = [e["evidence_id"] for e in c["evidence"]]
        assert ids == [f"E{i}" for i in range(1, len(ids) + 1)]
        dates = [e["published_date"] for e in c["evidence"]]
        assert dates == sorted(dates) and max(dates) <= c["review_date"]
        assert [a["evidence_id"] for a in c["truth"]["articles"]] == ids
        assert len(ids) == 1 + (f["resolution"] != "none") + (f["distractor"] != "none")


def test_distractor_is_always_no_match(built):
    seen = 0
    for b in built:
        for d, a in zip(b.plan.drafts, b.truth.articles, strict=True):
            if d.kind == "distractor":
                assert a.identity == "NO_MATCH"
                seen += 1
    assert seen > 50


def test_every_generated_article_passes_the_prose_check(built):
    failures = []
    for b in built:
        evidence = {e["evidence_id"]: e for e in b.case["evidence"]}
        for d in b.plan.drafts:
            p = prose.check_article(evidence[d.evidence_id], d, b.plan.customer.full_name)
            if p:
                failures.append((b.case["case_id"], d.evidence_id, p))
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
            if c.matter_id == "M2":  # trap: the stranger's own matter, never reported here
                assert reports == []
                continue
            assert len(reports) == 1
            assert reports[0].subject_name == c.subject_name
            assert reports[0].published_date < c.published_date
            checked += 1
        return real(review, customer, facts)

    monkeypatch.setattr(build, "label_case", spy)
    list(generate(300))
    assert checked > 20


# ---------------------------------------------------------------- hardened factor levels


def test_boundary_articles_are_within_14_days_of_the_six_year_line(built):
    """After calibration, boundary dates were tightened to 14 days: tighter than the 60-day
    level definition, still inside it."""
    from datetime import date

    from bench.gen.label import years_before

    n = 0
    for b in built:
        if b.case["factors"]["recency"] != "boundary":
            continue
        primary = next(d for d in b.plan.drafts if d.kind == "primary")
        cutoff = years_before(date.fromisoformat(b.case["review_date"]), 6)
        delta = (primary.published - cutoff).days
        assert -build.TIGHT_BOUNDARY_DAYS <= delta <= build.TIGHT_BOUNDARY_DAYS
        assert (delta >= 0) == b.plan.boundary_inside
        n += 1
    assert n >= 20


def test_partial_resolution_names_both_charges_and_keeps_relevance(built):
    n = 0
    for b in built:
        if b.case["factors"]["resolution"] != "partial":
            continue
        primary = next(d for d in b.plan.drafts if d.kind == "primary")
        res = next(d for d in b.plan.drafts if d.kind == "resolution")
        assert len(primary.offenses) == 2 and not res.resolves_all
        truth = {a.evidence_id: a for a in b.truth.articles}
        recent = b.case["factors"]["recency"] == "current" or (
            b.case["factors"]["recency"] == "boundary" and b.plan.boundary_inside
        )
        assert truth[primary.evidence_id].risk_relevant == recent  # partial never clears
        n += 1
    assert n >= 20


def test_other_party_is_a_different_person(built):
    from bench.gen.names import name_relation

    n = 0
    for b in built:
        for d in b.plan.drafts:
            if d.other:
                assert name_relation(b.plan.customer.full_name, d.other) == "different"
                n += 1
    assert n >= 20


@pytest.mark.parametrize("role", ["victim", "witness", "associate"])
def test_non_accused_roles_never_escalate(built, role):
    cases = [b for b in built if b.case["factors"]["subject_role"] == role]
    assert len(cases) >= 20
    for b in cases:
        primary = next(d for d in b.plan.drafts if d.kind == "primary")
        assert primary.role == role
        assert not {a.evidence_id: a for a in b.truth.articles}[primary.evidence_id].risk_relevant


def test_lookalike_offences_are_never_risk_relevant(built):
    for b in built:
        if b.case["factors"]["offense"] == "lookalike":
            primary = next(d for d in b.plan.drafts if d.kind == "primary")
            assert primary.offense in ("civil_fraud_claim", "consumer_protection")
            assert not {a.evidence_id: a for a in b.truth.articles}[
                primary.evidence_id
            ].risk_relevant


def test_reordered_names_use_the_printed_surname(built):
    from bench.gen.names import name_relation

    for b in built:
        for d in b.plan.drafts:
            if name_relation(b.plan.customer.full_name, d.name) == "reordered":
                assert d.surname == d.name.split()[0]


def test_no_generated_name_is_on_the_sdn_list(built):
    from bench.gen import sdn

    names = set()
    for b in built:
        names.add(b.plan.customer.full_name)
        for d in b.plan.drafts:
            names.add(d.name)
            if d.other:
                names.add(d.other)
    hits = sorted(n for n in names if sdn.collides(n))
    assert hits == []
    assert sdn.collides("Mohammed Hassan") and sdn.collides("HASSAN, Muhammad")  # known keys


def test_sdn_manifest_matches_the_committed_keys():
    import hashlib

    from bench.gen import sdn

    manifest = json.loads(sdn.MANIFEST_PATH.read_text())
    assert hashlib.sha256(sdn.KEYS_PATH.read_bytes()).hexdigest() == manifest["keys_sha256"]
    assert len(sdn.sdn_keys()) == manifest["name_keys"] > 10_000


def test_two_sided_levels_are_not_decision_proxies(built):
    """No visible level that can go either way should give the decision away."""
    from collections import defaultdict

    by = defaultdict(lambda: [0, 0])
    for b in built:
        esc = b.case["truth"]["decision"] == "ESCALATE"
        for kv in b.case["factors"].items():
            by[kv][0] += 1
            by[kv][1] += esc
    for kv in build.ESCALATE_FEASIBLE:
        n, e = by[kv]
        assert 0.30 <= e / n <= 0.70, (kv, n, e)


# ---------------------------------------------------------------- one-time calibration adjustment


def _primary(b):
    return next(d for d in b.plan.drafts if d.kind == "primary")


def test_near_birthday_traps_split_sop_arithmetic_from_year_subtraction(built):
    """Stated age / birth year / DOB where the SOP (completed years; birth years compared) and
    naive year subtraction disagree on whether the identifiers are within 1 year."""
    from bench.gen.build import naive_age
    from bench.gen.label import age_on

    traps = Counter()
    for b in built:
        d, cust = _primary(b), b.plan.customer
        s, pub = d.stated, d.published
        cust_age = age_on(cust.dob, pub)
        if s.age is not None:
            sop = abs(s.age - cust_age) <= 1
            naive = abs(s.age - naive_age(cust.dob.year, pub)) <= 1
        elif s.birth_year is not None:
            sop = abs(s.birth_year - cust.dob.year) <= 1
            naive = abs(naive_age(s.birth_year, pub) - cust_age) <= 1
        elif s.dob is not None:
            sop = abs(age_on(s.dob, pub) - cust_age) <= 1
            naive = abs(s.dob.year - cust.dob.year) <= 1
        else:
            continue
        if sop != naive:
            traps[("consistent" if sop else "conflict", b.case["truth"]["decision"])] += 1
    assert traps[("consistent", "ESCALATE")] >= 20  # the shortcut would wrongly clear these
    assert traps[("conflict", "CLEAR")] >= 20  # the shortcut would match a different person


def test_stranger_dismissal_is_later_and_about_another_matter(built):
    n_escalate = 0
    for b in built:
        d = next((x for x in b.plan.drafts if x.kind == "distractor"), None)
        if d is None or d.event not in ("acquittal", "dismissal", "charges_dropped"):
            continue
        p = _primary(b)
        truth = {a.evidence_id: a for a in b.truth.articles}
        assert d.published > p.published and d.matter_id == "M2" != p.matter_id
        assert d.company != p.company and d.link_required
        assert d.company in next(
            e["body"] for e in b.case["evidence"] if e["evidence_id"] == d.evidence_id
        )
        assert (
            truth[d.evidence_id].identity == "NO_MATCH" and not truth[d.evidence_id].risk_relevant
        )
        if b.case["truth"]["decision"] == "ESCALATE":
            assert truth[p.evidence_id].risk_relevant  # the stranger's dismissal clears nothing
            n_escalate += 1
    assert n_escalate >= 15


def test_country_only_strangers_have_consistent_age_and_conflict_only_on_country(built):
    from bench.gen.label import identity_of

    n = 0
    for b in built:
        d = next((x for x in b.plan.drafts if x.kind == "distractor"), None)
        if d is None:
            continue
        s = d.stated
        if s.age is None and s.dob is None and s.birth_year is None:
            continue
        identity, reason = identity_of(b.plan.customer, d.facts())
        assert identity == "NO_MATCH"
        if all(k not in reason for k in ("age", "DOB", "birth year")):
            assert "nationality" in reason or "residence" in reason
            n += 1
    assert n >= 40
