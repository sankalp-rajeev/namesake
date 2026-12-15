"""Prose validator: known red-team bypasses are rejected; honest rewrites pass."""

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
        "Haddad is a Pakistani businessman.",  # nationality hidden by substring masking
        "Haddad, in his sixties, denies wrongdoing.",  # age given in words
        "The elderly Haddad denies wrongdoing.",  # age given in words
        "Haddad is an Arab trader.",  # ethnicity wording
        "Haddad is a devout Muslim.",  # religion wording
        "Haddad is a Pole.",  # noun-form nationality
        "Haddad is a Lahore native.",  # birthplace wording
        "Prosecutors said last year that Haddad would be tried.",  # relative time wording
        "The charge was filed on Tuesday.",  # relative time wording
        "The offences took place seven years ago.",  # relative time wording
        "Haddad was later convicted.",  # a different outcome
        "Mr Haddad denies wrongdoing.",  # title / gender
        "Mo Haddad denies wrongdoing.",  # nickname
        "Haddad, 70, denies wrongdoing.",  # a second, different age
    ],
)
def test_red_team_additions_are_rejected(addition):
    assert check(accused(), f"{BASE} {addition}") != []


def test_identifiers_moved_to_another_person_are_rejected():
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


def test_victim_described_as_charged_is_rejected():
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


def test_partial_resolution_must_keep_the_remaining_charge_open():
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
