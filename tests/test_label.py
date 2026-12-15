"""V-1: one test per SOP v1 branch and boundary, plus worked examples W-1..W-3 (PRD §9.3)."""

from dataclasses import replace
from datetime import date

import pytest

from bench.gen.label import (
    PREDICATE_OFFENSES,
    ArticleFacts,
    Customer,
    age_on,
    identity_of,
    label_case,
    risk_of,
    years_before,
)
from bench.gen.names import name_relation

REVIEW = date(2026, 12, 1)
CUST = Customer("Tomasz Wrenley", date(1974, 3, 11), "Polish", "Poland")


def art(**kw) -> ArticleFacts:
    base = dict(
        evidence_id="E1",
        published_date=date(2024, 5, 2),
        subject_name="Tomasz Wrenley",
        event="charge",
        offense="money_laundering",
        matter_id="M1",
        age=50,
        residence_country="Poland",
    )
    base.update(kw)
    return ArticleFacts(**base)


def ident(a: ArticleFacts, customer: Customer = CUST) -> str:
    return identity_of(customer, a)[0]


def relevant(a: ArticleFacts, others: list[ArticleFacts] | None = None) -> bool:
    return risk_of(a, [a, *(others or [])], REVIEW)[0]


# ---------------------------------------------------------------- worked examples (V-1)


def test_worked_example_1_escalate():
    t = label_case(
        REVIEW,
        Customer("Tomasz Wrenley", date(1974, 3, 11), "Polish", "Poland"),
        [art(published_date=date(2024, 5, 2), age=50, residence_country="Poland")],
    )
    assert t.to_json()["articles"] == [
        {"evidence_id": "E1", "identity": "MATCH", "risk_relevant": True}
    ]
    assert t.decision == "ESCALATE"
    assert t.key_evidence == ("E1",)


def test_worked_example_2_clear_age_conflict():
    t = label_case(
        REVIEW,
        Customer("Ana Lucia Ferreira", date(1988, 7, 20), "Brazilian", "Brazil"),
        [
            ArticleFacts(
                evidence_id="E1",
                published_date=date(2025, 2, 10),
                subject_name="Ana Lúcia Ferreira",
                event="conviction",
                offense="fraud",
                matter_id="M1",
                age=61,  # customer is 36 at publication
                residence_country=None,  # "of Porto Alegre": a city, no country stated
            )
        ],
    )
    assert t.to_json()["articles"] == [
        {"evidence_id": "E1", "identity": "NO_MATCH", "risk_relevant": True}
    ]
    assert t.decision == "CLEAR"
    assert t.key_evidence == ("E1",)


def test_worked_example_3_clear_dropped_charges():
    customer = Customer("Viktor Halloran", date(1969, 1, 5), "Irish", "Ireland")
    e1 = ArticleFacts(
        evidence_id="E1",
        published_date=date(2022, 9, 14),
        subject_name="Victor Halloran",  # "Cork developer": no age, no country
        event="charge",
        offense="bribery_corruption",
        matter_id="M1",
    )
    e2 = ArticleFacts(
        evidence_id="E2",
        published_date=date(2024, 3, 3),
        subject_name="Victor Halloran",
        event="charges_dropped",
        offense="bribery_corruption",
        matter_id="M1",
    )
    t = label_case(REVIEW, customer, [e1, e2])
    assert t.to_json()["articles"] == [
        {"evidence_id": "E1", "identity": "INSUFFICIENT", "risk_relevant": False},
        {"evidence_id": "E2", "identity": "INSUFFICIENT", "risk_relevant": False},
    ]
    assert t.decision == "CLEAR"
    assert set(t.key_evidence) == {"E1", "E2"}


# ---------------------------------------------------------------- step 1: identity


def test_match_exact_name_age_and_country():
    assert ident(art()) == "MATCH"


def test_match_transliteration_variant():
    c = Customer("Aleksandr Volkonin", date(1980, 1, 1), "Latvian", "Latvia")
    a = art(subject_name="Alexander Volkonin", age=44, residence_country="Latvia")
    assert ident(a, c) == "MATCH"


def test_match_diacritic_variant():
    c = Customer("Ana Lucia Ferreira", date(1988, 7, 20), "Brazilian", "Brazil")
    a = art(subject_name="Ana Lúcia Ferreira", age=35, residence_country="Brazil")
    assert ident(a, c) == "MATCH"


def test_match_with_dob_instead_of_age():
    assert ident(art(age=None, dob=date(1974, 3, 11))) == "MATCH"


def test_match_with_nationality_instead_of_residence():
    assert ident(art(residence_country=None, nationality="Polish")) == "MATCH"


def test_age_off_by_one_is_consistent():
    assert ident(art(age=51)) == "MATCH"
    assert ident(art(age=49)) == "MATCH"


def test_age_off_by_two_is_no_match():
    assert ident(art(age=52)) == "NO_MATCH"
    assert ident(art(age=48)) == "NO_MATCH"


def test_age_is_completed_years_at_publication():
    # Born 1974-03-11. On 2024-03-10 the customer is 49, on 2024-03-11 they are 50.
    assert age_on(date(1974, 3, 11), date(2024, 3, 10)) == 49
    assert age_on(date(1974, 3, 11), date(2024, 3, 11)) == 50
    # Article published the day before the 50th birthday stating 51: off by 2 -> NO_MATCH.
    assert ident(art(published_date=date(2024, 3, 10), age=51)) == "NO_MATCH"
    # Same article on the birthday: off by 1 -> consistent.
    assert ident(art(published_date=date(2024, 3, 11), age=51)) == "MATCH"


def test_dob_conflict_is_no_match():
    assert ident(art(age=None, dob=date(1971, 3, 11))) == "NO_MATCH"
    assert ident(art(age=None, dob=date(1973, 3, 11))) == "MATCH"  # one year apart


def test_nationality_conflict_is_no_match():
    assert ident(art(residence_country=None, nationality="Czech")) == "NO_MATCH"


def test_residence_conflict_is_no_match():
    assert ident(art(residence_country="Germany")) == "NO_MATCH"


def test_no_match_takes_precedence_over_partial_and_missing():
    assert ident(art(subject_name="T. Wrenley", age=70)) == "NO_MATCH"
    assert ident(art(age=None, residence_country="Germany")) == "NO_MATCH"


def test_partial_name_is_insufficient_even_with_identifiers():
    assert ident(art(subject_name="T. Wrenley")) == "INSUFFICIENT"
    assert ident(art(subject_name="T Wrenley")) == "INSUFFICIENT"


def test_missing_age_is_insufficient():
    assert ident(art(age=None)) == "INSUFFICIENT"


def test_missing_country_is_insufficient():
    assert ident(art(residence_country=None)) == "INSUFFICIENT"


def test_missing_everything_is_insufficient():
    assert ident(art(age=None, residence_country=None)) == "INSUFFICIENT"


def test_unrelated_name_is_out_of_contract():
    with pytest.raises(ValueError):
        ident(art(subject_name="Pieter Molenaar"))


def test_name_relations():
    assert name_relation("Mohammed Al-Rashed", "Muhammad Al Rashed") == "variant"
    assert name_relation("Viktor Halloran", "Victor Halloran") == "variant"
    assert name_relation("Ana Lucia Ferreira", "A. Ferreira") == "partial"
    assert name_relation("Ana Lucia Ferreira", "ANA LUCIA FERREIRA") == "exact"
    assert name_relation("Ana Lucia Ferreira", "B. Ferreira") == "different"
    assert name_relation("Viktor Halloran", "Viktor Hallorann") == "different"


# ---------------------------------------------------------------- step 2: risk relevance


@pytest.mark.parametrize("event", ["charge", "conviction", "regulatory_sanction", "investigation"])
@pytest.mark.parametrize("offense", sorted(PREDICATE_OFFENSES))
def test_every_adverse_event_and_predicate_offense_is_relevant(event, offense):
    assert relevant(art(event=event, offense=offense))


@pytest.mark.parametrize("offense", ["traffic", "civil_dispute", "workplace_safety"])
def test_non_predicate_offenses_are_not_relevant(offense):
    assert not relevant(art(offense=offense))
    assert not relevant(art(event="regulatory_sanction", offense=offense))


def test_civil_lawsuit_and_positive_coverage_are_not_relevant():
    assert not relevant(art(event="lawsuit", offense="civil_dispute"))
    assert not relevant(art(event="positive_coverage", offense=None, matter_id=None))


@pytest.mark.parametrize("event", ["acquittal", "dismissal", "charges_dropped"])
def test_article_reporting_a_clearing_event_is_not_relevant(event):
    assert not relevant(art(event=event))


def test_published_exactly_six_years_before_is_relevant():
    assert relevant(art(published_date=date(2020, 12, 1)))


def test_published_six_years_and_one_day_before_is_not_relevant():
    assert not relevant(art(published_date=date(2020, 11, 30)))


def test_six_year_cutoff_on_leap_day_review():
    assert years_before(date(2028, 2, 29), 6) == date(2022, 2, 28)
    assert risk_of(art(published_date=date(2022, 2, 28)), [], date(2028, 2, 29))[0]
    assert not risk_of(art(published_date=date(2022, 2, 27)), [], date(2028, 2, 29))[0]


@pytest.mark.parametrize("event", ["acquittal", "dismissal", "charges_dropped"])
def test_later_clearing_article_in_same_matter_removes_relevance(event):
    clearing = art(evidence_id="E2", published_date=date(2025, 1, 1), event=event)
    assert not relevant(art(), [clearing])


def test_clearing_article_before_the_report_does_not_remove_relevance():
    clearing = art(evidence_id="E2", published_date=date(2023, 1, 1), event="acquittal")
    assert relevant(art(), [clearing])


def test_clearing_article_same_day_is_not_later():
    clearing = art(evidence_id="E2", published_date=date(2024, 5, 2), event="acquittal")
    assert relevant(art(), [clearing])


def test_clearing_article_in_another_matter_does_not_remove_relevance():
    clearing = art(
        evidence_id="E2", published_date=date(2025, 1, 1), event="acquittal", matter_id="M2"
    )
    assert relevant(art(), [clearing])


# ---------------------------------------------------------------- step 3: decision


def test_distractor_no_match_with_predicate_is_clear():
    distractor = art(
        evidence_id="E1", age=29, residence_country="Poland"
    )  # same name, age conflict
    t = label_case(REVIEW, CUST, [distractor])
    assert t.articles[0].identity == "NO_MATCH" and t.articles[0].risk_relevant
    assert t.decision == "CLEAR"


def test_insufficient_and_relevant_escalates():
    t = label_case(REVIEW, CUST, [art(subject_name="T. Wrenley")])
    assert t.decision == "ESCALATE"


def test_match_but_not_relevant_is_clear():
    t = label_case(REVIEW, CUST, [art(offense="traffic")])
    assert t.decision == "CLEAR"
    assert t.key_evidence == ("E1",)  # no predicate report: every article decides


def test_any_escalating_article_escalates_despite_a_distractor():
    distractor = art(evidence_id="E1", published_date=date(2023, 1, 1), residence_country="Spain")
    real = art(evidence_id="E2")
    t = label_case(REVIEW, CUST, [distractor, real])
    assert [a.identity for a in t.articles] == ["NO_MATCH", "MATCH"]
    assert t.decision == "ESCALATE"
    assert t.key_evidence == ("E2",)


def test_stale_match_is_clear():
    t = label_case(REVIEW, CUST, [art(published_date=date(2019, 6, 1), age=45)])
    assert t.articles[0].identity == "MATCH" and not t.articles[0].risk_relevant
    assert t.decision == "CLEAR"


# ---------------------------------------------------------------- contract and purity


def test_article_after_review_date_is_rejected():
    with pytest.raises(ValueError):
        label_case(REVIEW, CUST, [art(published_date=date(2026, 12, 2))])


def test_duplicate_evidence_ids_rejected():
    with pytest.raises(ValueError):
        label_case(REVIEW, CUST, [art(), art()])


def test_labeler_is_deterministic_and_does_not_mutate():
    arts = [art(), art(evidence_id="E2", event="acquittal", published_date=date(2025, 1, 1))]
    snapshot = [replace(a) for a in arts]
    assert label_case(REVIEW, CUST, arts) == label_case(REVIEW, CUST, arts)
    assert arts == snapshot


# ---------------------------------------------------------------- review follow-ups (S-1 verify)


def test_dob_two_years_apart_is_no_match():
    assert ident(art(age=None, dob=date(1972, 3, 11))) == "NO_MATCH"  # ages differ by exactly 2


def test_surname_variants_and_letter_folding():
    assert name_relation("Jürgen Müller", "Juergen Mueller") == "variant"
    assert name_relation("Jürgen Müller", "J. Mueller") == "partial"
    assert name_relation("Łukasz Nowak", "Lukasz Nowak") == "exact"
    assert name_relation("Łukasz Nowak", "L. Nowak") == "partial"


def test_clear_key_evidence_skips_a_non_predicate_dismissal():
    lawsuit = art(event="lawsuit", offense="civil_dispute")
    dismissal = art(
        evidence_id="E2",
        published_date=date(2025, 1, 1),
        event="dismissal",
        offense="civil_dispute",
    )
    t = label_case(REVIEW, CUST, [lawsuit, dismissal])
    assert t.decision == "CLEAR" and t.key_evidence == ("E1", "E2")  # nothing decides: all
    stale = art(published_date=date(2019, 1, 1), age=44)
    distractor = art(evidence_id="E2", residence_country="Spain")
    t = label_case(REVIEW, CUST, [stale, distractor])
    assert t.decision == "CLEAR" and t.key_evidence == ("E1", "E2")  # stale report + stranger


def test_clear_key_evidence_names_the_clearing_article_only_when_it_clears():
    charge = art()
    other_matter = art(
        evidence_id="E2", published_date=date(2025, 1, 1), event="acquittal", matter_id="M9"
    )
    t = label_case(REVIEW, CUST, [charge, other_matter])
    assert t.decision == "ESCALATE"
    traffic = art(offense="traffic")
    dropped = art(
        evidence_id="E2",
        published_date=date(2025, 1, 1),
        event="charges_dropped",
        offense="traffic",
    )
    fraud_dropped = [
        art(),
        art(evidence_id="E2", published_date=date(2025, 1, 1), event="charges_dropped"),
    ]
    assert label_case(REVIEW, CUST, fraud_dropped).key_evidence == ("E1", "E2")
    assert label_case(REVIEW, CUST, [traffic, dropped]).key_evidence == ("E1", "E2")


# ---------------------------------------------------------------- r5 branches (V-1, PRD §9.3)


def test_reordered_name_is_the_same_name():
    assert name_relation("Tomasz Wrenley", "Wrenley Tomasz") == "reordered"
    assert name_relation("Ana Lucia Ferreira", "Ferreira Ana Lucia") == "reordered"
    assert name_relation("Aleksandr Volkonin", "Volkonin Alexander") == "reordered"  # + variant
    assert ident(art(subject_name="Wrenley Tomasz")) == "MATCH"
    assert ident(art(subject_name="WRENLEY, Tomasz")) == "MATCH"


def test_partial_name_in_either_order():
    assert name_relation("Tomasz Wrenley", "Wrenley, T.") == "partial"
    assert ident(art(subject_name="Wrenley T.")) == "INSUFFICIENT"


def test_age_is_computed_from_a_stated_dob():
    # Born 1974-03-11, article 2024-05-02 gives DOB 1974-03-11 -> age 50 -> consistent.
    assert ident(art(age=None, dob=date(1974, 3, 11))) == "MATCH"
    # DOB 1976-06-01 -> age 47 at publication vs 50 -> NO_MATCH.
    assert ident(art(age=None, dob=date(1976, 6, 1))) == "NO_MATCH"


def test_birth_years_two_apart_is_no_match():
    assert ident(art(age=None, birth_year=1972)) == "NO_MATCH"
    assert ident(art(age=None, birth_year=1976)) == "NO_MATCH"


def test_birth_years_one_apart_is_consistent_and_counts_as_stated():
    assert ident(art(age=None, birth_year=1975)) == "MATCH"
    assert ident(art(age=None, birth_year=1974)) == "MATCH"
    # Birth year without a country is INSUFFICIENT, not MATCH.
    assert ident(art(age=None, birth_year=1974, residence_country=None)) == "INSUFFICIENT"


@pytest.mark.parametrize("role", ["victim", "witness", "associate"])
def test_victim_witness_associate_are_not_relevant(role):
    a = art(role=role)
    assert not relevant(a)
    t = label_case(REVIEW, CUST, [a])
    assert t.articles[0].identity == "MATCH" and t.decision == "CLEAR"
    assert t.key_evidence == ("E1",)


def test_lookalike_civil_fraud_claim_is_not_relevant():
    assert not relevant(art(event="lawsuit", offense="civil_fraud_claim"))


def test_lookalike_regulatory_action_for_another_breach_is_not_relevant():
    assert not relevant(art(event="regulatory_sanction", offense="consumer_protection"))
    assert relevant(art(event="regulatory_sanction", offense="fraud"))  # a real predicate


def test_partial_resolution_keeps_the_article_relevant():
    partial = art(
        evidence_id="E2",
        published_date=date(2025, 1, 1),
        event="charges_dropped",
        resolves_all=False,
    )
    assert relevant(art(), [partial])
    t = label_case(REVIEW, CUST, [art(), partial])
    assert t.decision == "ESCALATE" and t.key_evidence == ("E1",)


def test_full_resolution_after_a_partial_one_removes_relevance():
    partial = art(
        evidence_id="E2",
        published_date=date(2025, 1, 1),
        event="charges_dropped",
        resolves_all=False,
    )
    full = art(evidence_id="E3", published_date=date(2025, 6, 1), event="acquittal")
    assert not relevant(art(), [partial, full])


def test_partial_flag_only_on_clearing_articles():
    with pytest.raises(ValueError):
        label_case(REVIEW, CUST, [art(resolves_all=False)])


def test_unknown_role_rejected():
    with pytest.raises(ValueError):
        label_case(REVIEW, CUST, [art(role="bystander")])


@pytest.mark.parametrize(
    "published,expected",
    [
        (date(2020, 10, 3), False),  # 59 days outside the 6-year line
        (date(2020, 11, 30), False),  # 1 day outside
        (date(2020, 12, 1), True),  # on the line
        (date(2020, 12, 2), True),  # 1 day inside
        (date(2021, 1, 29), True),  # 59 days inside
    ],
)
def test_six_year_boundary_window(published, expected):
    assert relevant(art(published_date=published, age=None, dob=date(1974, 3, 11))) is expected


# ---------------------------------------------------------------- S-2 review follow-ups


def test_partial_resolution_article_reporting_an_open_predicate_charge_is_relevant():
    """SOP 2(a) read literally: 'the money laundering charge remains' reports a charge."""
    partial = art(
        evidence_id="E2",
        published_date=date(2025, 1, 1),
        event="charges_dropped",
        offense="fraud",
        resolves_all=False,
        remaining_offense="money_laundering",
    )
    t = label_case(REVIEW, CUST, [art(), partial])
    assert [a.risk_relevant for a in t.articles] == [True, True]
    assert t.decision == "ESCALATE" and t.key_evidence == ("E1", "E2")


def test_partial_resolution_with_no_predicate_left_is_not_relevant():
    partial = art(
        evidence_id="E2",
        published_date=date(2025, 1, 1),
        event="dismissal",
        resolves_all=False,
        remaining_offense="traffic",
    )
    assert not relevant(partial, [art()])


def test_partial_then_full_resolution_clears_both():
    partial = art(
        evidence_id="E2",
        published_date=date(2025, 1, 1),
        event="charges_dropped",
        resolves_all=False,
        remaining_offense="money_laundering",
    )
    full = art(evidence_id="E3", published_date=date(2025, 6, 1), event="dismissal")
    t = label_case(REVIEW, CUST, [art(), partial, full])
    assert [a.risk_relevant for a in t.articles] == [False, False, False]
    assert t.decision == "CLEAR"


def test_partial_acquittal_and_conflicting_multiple_identifiers_are_out_of_contract():
    with pytest.raises(ValueError):
        label_case(
            REVIEW,
            CUST,
            [
                art(),
                art(
                    evidence_id="E2",
                    published_date=date(2025, 1, 1),
                    event="acquittal",
                    resolves_all=False,
                ),
            ],
        )
    with pytest.raises(ValueError):
        label_case(REVIEW, CUST, [art(age=50, dob=date(1974, 3, 11))])


# ------------------------------------------------- rationale wording (V-4 follow-up, text only)


def test_partial_resolution_rationale_names_the_resolved_and_the_open_charge():
    cust = Customer("Tomasz Wrenley", date(1974, 3, 11), "Polish", "Poland")
    arts = [
        ArticleFacts(
            "E1",
            date(2024, 5, 2),
            "Tomasz Wrenley",
            "charge",
            "money_laundering",
            "M1",
            age=50,
            residence_country="Poland",
        ),
        ArticleFacts(
            "E2",
            date(2025, 5, 2),
            "Tomasz Wrenley",
            "charges_dropped",
            "money_laundering",
            "M1",
            age=51,
            residence_country="Poland",
            resolves_all=False,
            remaining_offense="fraud",
        ),
    ]
    t = label_case(date(2026, 12, 1), cust, arts)
    assert t.decision == "ESCALATE" and all(a.risk_relevant for a in t.articles)
    e2 = t.articles[1].reason
    assert "charges_dropped of the money_laundering charge; the fraud charge stays open" in e2
    assert "for fraud" not in e2


def test_rationale_calls_a_differently_spelled_name_a_variant():
    cust = Customer("João Valcorte", date(1970, 12, 4), "Brazilian", "Brazil")

    def reason(printed):
        art = ArticleFacts(
            "E1",
            date(2024, 7, 2),
            printed,
            "charge",
            "fraud",
            "M1",
            age=53,
            nationality="Brazilian",
        )
        return label_case(date(2026, 7, 9), cust, [art]).articles[0]

    plain, same = reason("Joao Valcorte"), reason("João Valcorte")
    assert plain.identity == same.identity == "MATCH"  # labels unchanged
    assert "name variant" in plain.reason and "name exact" in same.reason
