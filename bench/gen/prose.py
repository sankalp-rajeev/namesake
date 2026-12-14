"""Template prose for articles (S-1; S-2 adds LLM prose with this as the FR-9 fallback).

Every identifier the labeler saw is printed, and nothing else that could identify a
person: no extra ages, places or nationalities. ``check_article`` verifies that.
"""

from __future__ import annotations

import random
import re
from datetime import date

from bench.gen import pools

NOUN = {
    "fraud": "fraud",
    "money_laundering": "money laundering",
    "bribery_corruption": "bribery",
    "sanctions_evasion": "sanctions evasion",
    "terrorist_financing": "terrorist financing",
    "tax_evasion": "tax evasion",
    "traffic": "dangerous driving",
    "civil_dispute": "breach of contract",
    "workplace_safety": "workplace safety breaches",
}

MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


def long_date(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def identity_clause(name: str, stated) -> str:
    parts: list[str] = []
    if stated.age is not None:
        parts.append(str(stated.age))
    if stated.dob is not None:
        parts.append(f"born {long_date(stated.dob)}")
    if stated.residence_country is not None:
        parts.append(f"of {stated.city}, {stated.residence_country}")
    if stated.nationality is not None:
        parts.append(f"a {stated.nationality} national")
    return f"{name}, {', '.join(parts)}," if parts else name


TEMPLATES: dict[str, tuple[tuple[str, str], ...]] = {
    "charge": (
        (
            "{name} charged with {noun}",
            "{clause} has been charged with {noun} in a case linked to {company}, prosecutors said. "
            "{surname} denies wrongdoing and is due to appear in court.",
        ),
        (
            "Prosecutors charge {name} over {noun}",
            "Prosecutors have charged {clause} with {noun} in a case linked to {company}. "
            "A lawyer for {surname} said the charges would be contested.",
        ),
    ),
    "conviction": (
        (
            "{name} convicted of {noun}",
            "{clause} was convicted of {noun} in a case linked to {company}. "
            "Sentencing is expected later this year.",
        ),
        (
            "Court finds {name} guilty of {noun}",
            "A court found {clause} guilty of {noun} in a case linked to {company}. "
            "{surname} was given a custodial sentence.",
        ),
    ),
    "regulatory_sanction": (
        (
            "Regulator fines {name} over {noun}",
            "{regulator} has fined {clause} for {noun} connected to {company}. "
            "The decision can be appealed.",
        ),
    ),
    "investigation": (
        (
            "{name} under investigation for {noun}",
            "{clause} is under investigation for suspected {noun} involving {company}, "
            "investigators confirmed. No charges have been filed.",
        ),
    ),
    "lawsuit": (
        (
            "{name} sued in contract dispute",
            "{clause} is being sued by a former business partner for {noun} over an unpaid supply "
            "contract with {company}. The claim seeks damages.",
        ),
    ),
    "positive_coverage": (
        (
            "{name} honoured for community work",
            "{clause} received a local award for a volunteer mentoring programme supported by "
            "{company}. Organisers praised the scheme.",
        ),
    ),
    "acquittal": (
        (
            "{name} acquitted of {noun}",
            "A court acquitted {clause} of {noun} in the case linked to {company}. "
            "{surname} said the verdict ended a difficult period.",
        ),
    ),
    "dismissal": (
        (
            "Case against {name} dismissed",
            "A judge dismissed the {noun} case against {clause} in the matter linked to {company}.",
        ),
    ),
    "charges_dropped": (
        (
            "Charges against {name} dropped",
            "Prosecutors dropped the {noun} charges against {clause} in the case linked to "
            "{company}, citing insufficient evidence.",
        ),
    ),
}


def render(draft, rng: random.Random) -> dict:
    headline_t, body_t = rng.choice(TEMPLATES[draft.event])
    regulator = (
        "Labour inspectors" if draft.offense == "workplace_safety" else "The financial regulator"
    )
    fields = {
        "name": draft.name,
        "clause": identity_clause(draft.name, draft.stated),
        "surname": draft.name.split()[-1],
        "noun": NOUN.get(draft.offense or "", ""),
        "company": draft.company,
        "regulator": regulator,
    }
    return {
        "evidence_id": draft.evidence_id,
        "kind": "news_article",
        "published_date": draft.published.isoformat(),
        "source": draft.outlet,
        "headline": headline_t.format(**fields),
        "body": body_t.format(**fields),
    }


_ALL_PLACES = (
    {r.country for r in pools.REGIONS}
    | {r.demonym for r in pools.REGIONS}
    | {c for r in pools.REGIONS for c in r.cities}
)


def check_article(evidence: dict, stated, subject_name: str) -> list[str]:
    """FM-3 guard: required facts present, no identifier beyond the fact list. [] = ok."""
    text = f"{evidence['headline']} {evidence['body']}"
    problems: list[str] = []
    if subject_name not in text:
        problems.append(f"name {subject_name!r} missing")
    allowed_numbers: set[str] = set()
    allowed_places: set[str] = set()
    if stated.age is not None:
        allowed_numbers.add(str(stated.age))
        if f", {stated.age}," not in text:
            problems.append(f"age {stated.age} missing")
    if stated.dob is not None:
        dob_text = long_date(stated.dob)
        allowed_numbers |= {str(stated.dob.day), str(stated.dob.year)}
        if dob_text not in text:
            problems.append(f"DOB {dob_text} missing")
    if stated.residence_country is not None:
        allowed_places |= {stated.residence_country, stated.city}
        if f"of {stated.city}, {stated.residence_country}" not in text:
            problems.append("residence missing")
    if stated.nationality is not None:
        allowed_places.add(stated.nationality)
        if f"a {stated.nationality} national" not in text:
            problems.append("nationality missing")
    for number in re.findall(r"\b\d+\b", text):
        if number not in allowed_numbers:
            problems.append(f"unexpected number {number}")
    for place in _ALL_PLACES - allowed_places:
        if re.search(rf"\b{re.escape(place)}\b", text):
            problems.append(f"unexpected place/nationality {place}")
    return problems
