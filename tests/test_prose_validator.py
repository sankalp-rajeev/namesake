"""FR-9 / FM-3 validator: the S-2 red-team bypasses must be rejected; honest rewrites pass."""

from datetime import date

import pytest

from bench.gen import build, prose

CUSTOMER = "Mohammed Haddad"


def accused():
    st = build.Stated(age=66, residence_country="Pakistan", city="Lahore")
    d = build.DraftArticle(
        "primary",
        date(2024, 5, 2),
        "Muhammad Haddad",
        "charge",
        "fraud",
        "M1",
        st,
        "Halvarsen Trading",
        offenses=("fraud",),
    )
    d.surname = "Haddad"
    return d


def check(draft, body, headline=None):
    headline = headline or f"{draft.name} charged with fraud"
    return prose.check_article({"headline": headline, "body": body}, draft, CUSTOMER)


BASE = (
    "Muhammad Haddad, 66, of Lahore, Pakistan, has been charged with fraud in a case linked "
    "to Halvarsen Trading, prosecutors said."
)


def test_template_and_honest_rewrite_pass():
    d = accused()
    assert check(d, BASE) == []
    honest = (
        "Prosecutors said Muhammad Haddad, 66, of Lahore, Pakistan, has been charged with "
        "fraud in a case linked to Halvarsen Trading. A lawyer for Haddad said the charges "
        "would be contested."
    )
    assert check(d, honest) == []


@pytest.mark.parametrize(
    "addition",
    [
        "Haddad is a Pakistani businessman.",  # F1: nationality hidden by substring masking
        "Haddad, in his sixties, denies wrongdoing.",  # F3
        "The elderly Haddad denies wrongdoing.",  # F3
        "Haddad is an Arab trader.",  # F4
        "Haddad is a devout Muslim.",  # F4
        "Haddad is a Pole.",  # F4 noun-form nationality
        "Haddad is a Lahore native.",  # F4 birthplace wording
        "Prosecutors said last year that Haddad would be tried.",  # F5 time wording
        "The charge was filed on Tuesday.",  # F5
        "The offences took place seven years ago.",  # F5
        "Haddad was later convicted.",  # F6 a different outcome
        "Mr Haddad denies wrongdoing.",  # F10 title / gender
        "Mo Haddad denies wrongdoing.",  # F10 nickname
        "Haddad, 70, denies wrongdoing.",  # a second, different age
    ],
)
def test_red_team_additions_are_rejected(addition):
    assert check(accused(), f"{BASE} {addition}") != []


def test_identifiers_moved_to_another_person_are_rejected():  # F9
    body = (
        "Haddad's associate, 66, of Lahore, Pakistan, was named. Muhammad Haddad has been "
        "charged with fraud in a case linked to Halvarsen Trading."
    )
    assert check(accused(), body) != []


def victim():
    st = build.Stated(age=66, residence_country="Pakistan", city="Lahore")
    d = build.DraftArticle(
        "primary",
        date(2024, 5, 2),
        "Muhammad Haddad",
        "charge",
        "fraud",
        "M1",
        st,
        "Halvarsen Trading",
        role="victim",
        offenses=("fraud",),
        other="Pieter Vos",
        other_kind="perpetrator",
    )
    d.surname = "Haddad"
    return d


def test_victim_described_as_charged_is_rejected():  # F8
    ok = (
        "Muhammad Haddad, 66, of Lahore, Pakistan, was named as a victim in a fraud case against "
        "Pieter Vos, prosecutors said. Vos has been charged and denies wrongdoing."
    )
    hl = "Muhammad Haddad named as victim in fraud case"
    assert check(victim(), ok, hl) == []
    bad = ok + " Haddad has also been charged."
    assert check(victim(), bad, hl) != []


def partial():
    st = build.Stated(age=66, residence_country="Pakistan", city="Lahore")
    d = build.DraftArticle(
        "resolution",
        date(2025, 5, 2),
        "Muhammad Haddad",
        "charges_dropped",
        "fraud",
        "M1",
        st,
        "Halvarsen Trading",
        offenses=("fraud", "money_laundering"),
        resolves_all=False,
        remaining_offense="money_laundering",
        link_required=True,
    )
    d.surname = "Haddad"
    return d


def test_partial_resolution_must_keep_the_remaining_charge_open():  # F7
    hl = "Fraud charge against Muhammad Haddad dropped"
    ok = (
        "Prosecutors dropped the fraud charge against Muhammad Haddad, 66, of Lahore, Pakistan, "
        "in the case linked to Halvarsen Trading. The money laundering charge remains and is "
        "due to go to trial."
    )
    assert check(partial(), ok, hl) == []
    all_dropped = ok.replace(
        "The money laundering charge remains and is due to go to trial.",
        "All charges were dropped, including money laundering.",
    )
    assert check(partial(), all_dropped, hl) != []
    proceedings = ok.replace(
        "The money laundering charge remains and is due to go to trial.",
        "The money laundering proceedings ended.",
    )
    assert check(partial(), proceedings, hl) != []
