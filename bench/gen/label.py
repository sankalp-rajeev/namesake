"""The SOP v1 labeler (PRD §5.5 as revised in r5, FR-1, D-1): a pure function from facts to truth.

No model, no I/O, no randomness. Every branch of SOP v1 has a unit test in
tests/test_label.py (V-1). Changing behaviour here changes published truth (FM-1).

r5 adds: reordered names; age from a DOB or comparison by birth year; the person's role
(only the accused can be risk-relevant); lookalike offences (civil fraud claims and regulatory
actions for other breaches, which are not predicate offences); partial resolutions, which do
not remove relevance.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

from bench.gen.names import name_relation

Identity = Literal["MATCH", "NO_MATCH", "INSUFFICIENT"]
Decision = Literal["ESCALATE", "CLEAR"]

# Event kinds an article can report.
ADVERSE_EVENTS = frozenset({"charge", "conviction", "regulatory_sanction", "investigation"})
CLEARING_EVENTS = frozenset({"acquittal", "dismissal", "charges_dropped"})
OTHER_EVENTS = frozenset({"lawsuit", "positive_coverage"})
EVENTS = ADVERSE_EVENTS | CLEARING_EVENTS | OTHER_EVENTS

# SOP step 2(a): the predicate offences.
PREDICATE_OFFENSES = frozenset(
    {
        "fraud",
        "money_laundering",
        "bribery_corruption",
        "sanctions_evasion",
        "terrorist_financing",
        "tax_evasion",
    }
)
NON_PREDICATE_OFFENSES = frozenset(
    {
        "traffic",
        "civil_dispute",
        "workplace_safety",
        # "Lookalike" categories (r5): predicate-sounding wording, but a civil claim or a
        # regulatory action for another breach, so not a predicate offence under SOP 2(a).
        "civil_fraud_claim",
        "consumer_protection",
    }
)
OFFENSES = PREDICATE_OFFENSES | NON_PREDICATE_OFFENSES

# SOP 2(a): only the person named as the one charged/convicted/sanctioned/investigated counts.
ROLES = frozenset({"accused", "victim", "witness", "associate"})

RECENCY_YEARS = 6
AGE_TOLERANCE_YEARS = 1


@dataclass(frozen=True)
class Customer:
    full_name: str
    dob: date
    nationality: str
    residence_country: str


@dataclass(frozen=True)
class ArticleFacts:
    """What one article states. ``None`` means the article does not state it."""

    evidence_id: str
    published_date: date
    subject_name: str
    event: str
    offense: str | None = None
    matter_id: str | None = None
    age: int | None = None
    dob: date | None = None
    birth_year: int | None = None
    nationality: str | None = None
    residence_country: str | None = None
    role: str = "accused"  # the named person's role in the reported action (r5)
    resolves_all: bool = True  # clearing articles only: False = resolves some charges (r5)
    remaining_offense: str | None = None  # partial resolution: the charge that stays open


@dataclass(frozen=True)
class ArticleTruth:
    evidence_id: str
    identity: Identity
    risk_relevant: bool
    reason: str  # human-readable trace; only used to build the rationale


@dataclass(frozen=True)
class Truth:
    articles: tuple[ArticleTruth, ...]
    decision: Decision
    key_evidence: tuple[str, ...]
    rationale: str

    def to_json(self) -> dict:
        """The §5.5 `truth` object."""
        return {
            "articles": [
                {
                    "evidence_id": a.evidence_id,
                    "identity": a.identity,
                    "risk_relevant": a.risk_relevant,
                }
                for a in self.articles
            ],
            "decision": self.decision,
            "key_evidence": list(self.key_evidence),
            "rationale": self.rationale,
        }


def age_on(dob: date, on: date) -> int:
    """Completed years at a date (SOP step 1: 'age means completed years')."""
    return on.year - dob.year - ((on.month, on.day) < (dob.month, dob.day))


def years_before(d: date, years: int) -> date:
    """The same calendar day ``years`` earlier; 29 Feb maps to 28 Feb."""
    try:
        return d.replace(year=d.year - years)
    except ValueError:  # 29 Feb in a non-leap target year
        return d.replace(year=d.year - years, day=28)


def _validate(review_date: date, customer: Customer, articles: list[ArticleFacts]) -> None:
    if not articles:
        raise ValueError("a case needs at least one article")
    ids = [a.evidence_id for a in articles]
    if len(set(ids)) != len(ids):
        raise ValueError(f"duplicate evidence ids: {ids}")
    if customer.dob > review_date:
        raise ValueError("customer born after the review date")
    for a in articles:
        if a.published_date > review_date:
            raise ValueError(f"{a.evidence_id} published after the review date")
        if a.event not in EVENTS:
            raise ValueError(f"{a.evidence_id}: unknown event {a.event!r}")
        if a.offense is not None and a.offense not in OFFENSES:
            raise ValueError(f"{a.evidence_id}: unknown offense {a.offense!r}")
        if a.event in ADVERSE_EVENTS | CLEARING_EVENTS and a.offense is None:
            raise ValueError(f"{a.evidence_id}: {a.event} needs an offense")
        if a.event in CLEARING_EVENTS and a.matter_id is None:
            raise ValueError(f"{a.evidence_id}: a clearing article must name its matter")
        if a.age is not None and a.age < 0:
            raise ValueError(f"{a.evidence_id}: negative age")
        if a.role not in ROLES:
            raise ValueError(f"{a.evidence_id}: unknown role {a.role!r}")
        if not a.resolves_all and a.event not in CLEARING_EVENTS:
            raise ValueError(
                f"{a.evidence_id}: only a clearing article can be a partial resolution"
            )
        if not a.resolves_all and a.event == "acquittal":
            raise ValueError(f"{a.evidence_id}: a partial acquittal is out of contract")
        if a.remaining_offense is not None and a.resolves_all:
            raise ValueError(f"{a.evidence_id}: remaining_offense needs a partial resolution")
        if sum(x is not None for x in (a.age, a.dob, a.birth_year)) > 1:
            # SOP v1 does not say what to do when an article's own identifiers disagree.
            raise ValueError(f"{a.evidence_id}: states more than one of age/DOB/birth year")


def identity_of(customer: Customer, art: ArticleFacts) -> tuple[Identity, str]:
    """SOP step 1, tests applied in order NO_MATCH, MATCH, INSUFFICIENT."""
    relation = name_relation(customer.full_name, art.subject_name)
    if relation == "different":
        raise ValueError(
            f"{art.evidence_id}: article name {art.subject_name!r} is not the customer's name "
            "or a variant/partial form of it; SOP v1 does not define this case"
        )
    cust_age = age_on(customer.dob, art.published_date)

    conflicts: list[str] = []
    if art.age is not None and abs(art.age - cust_age) > AGE_TOLERANCE_YEARS:
        conflicts.append(f"stated age {art.age} vs customer's {cust_age} at publication")
    if (
        art.dob is not None
    ):  # "if the article gives a date of birth instead of an age, compute the age"
        art_age = age_on(art.dob, art.published_date)
        if abs(art_age - cust_age) > AGE_TOLERANCE_YEARS:
            conflicts.append(f"stated DOB {art.dob.isoformat()} gives age {art_age} vs {cust_age}")
    # "If it gives only a birth year, compare birth years instead."
    if art.birth_year is not None and abs(art.birth_year - customer.dob.year) > AGE_TOLERANCE_YEARS:
        conflicts.append(f"birth year {art.birth_year} vs customer's {customer.dob.year}")
    if art.nationality is not None and art.nationality != customer.nationality:
        conflicts.append(f"nationality {art.nationality} vs {customer.nationality}")
    if art.residence_country is not None and art.residence_country != customer.residence_country:
        conflicts.append(f"residence {art.residence_country} vs {customer.residence_country}")
    if conflicts:
        return "NO_MATCH", "; ".join(conflicts)

    has_age = art.age is not None or art.dob is not None or art.birth_year is not None
    has_country = art.nationality is not None or art.residence_country is not None
    if relation in ("exact", "variant", "reordered") and has_age and has_country:
        # Rationale text only: a spelling that differs from the customer's (e.g. Joao for João)
        # is a variant, though name_relation treats diacritics as the same name.
        shown = (
            "variant"
            if relation == "exact" and art.subject_name != customer.full_name
            else relation
        )
        return "MATCH", f"name {shown}, age and country stated and consistent"

    missing = []
    if relation == "partial":
        missing.append("partial name")
    if not has_age:
        missing.append("no age/DOB/birth year")
    if not has_country:
        missing.append("no country")
    return "INSUFFICIENT", ", ".join(missing)


def risk_of(
    art: ArticleFacts, all_articles: list[ArticleFacts], review_date: date
) -> tuple[bool, str]:
    """SOP step 2: relevant only if (a), (b) and (c) all hold."""
    # (a) A partial resolution also reports that a predicate charge against the person remains
    # open, so read literally it reports that they were charged (r5 interpretation, PROGRESS.md).
    reported = f"{art.event} for {art.offense}"
    if art.event in CLEARING_EVENTS and not art.resolves_all:
        if art.remaining_offense not in PREDICATE_OFFENSES:
            return False, f"partial {art.event}; no predicate charge remains"
        # Rationale text: the article resolves `offense` and leaves `remaining_offense` open.
        reported = (
            f"{art.event} of the {art.offense} charge; the {art.remaining_offense} charge "
            "stays open"
        )
    elif art.event not in ADVERSE_EVENTS or art.offense not in PREDICATE_OFFENSES:
        return (
            False,
            f"{art.event} ({art.offense or 'no offence'}) is not a predicate-offence report",
        )
    if art.role != "accused":
        return False, f"the person is named as {art.role}, not as the one facing the action"
    if art.published_date < years_before(review_date, RECENCY_YEARS):
        return False, f"published {art.published_date.isoformat()}, more than 6 years before review"
    for other in all_articles:
        if (
            other is not art
            and other.event in CLEARING_EVENTS
            and other.resolves_all
            and other.matter_id is not None
            and other.matter_id == art.matter_id
            and other.published_date > art.published_date
        ):
            return False, f"later article {other.evidence_id} reports {other.event} in the matter"
    partial = [
        o.evidence_id
        for o in all_articles
        if o is not art
        and o.event in CLEARING_EVENTS
        and not o.resolves_all
        and o.matter_id == art.matter_id
        and o.published_date > art.published_date
    ]
    note = f"; later {', '.join(partial)} resolves only some charges" if partial else ""
    return True, f"{reported}, published {art.published_date.isoformat()}{note}"


def label_case(review_date: date, customer: Customer, articles: list[ArticleFacts]) -> Truth:
    """Apply SOP v1 to a fact list. Pure and deterministic."""
    _validate(review_date, customer, articles)
    results: list[ArticleTruth] = []
    for art in articles:
        identity, id_reason = identity_of(customer, art)
        relevant, risk_reason = risk_of(art, articles, review_date)
        results.append(
            ArticleTruth(art.evidence_id, identity, relevant, f"{id_reason}; {risk_reason}")
        )

    escalating = [r for r in results if r.risk_relevant and r.identity in ("MATCH", "INSUFFICIENT")]
    if escalating:
        decision: Decision = "ESCALATE"
        key = [r.evidence_id for r in escalating]
    else:
        decision = "CLEAR"
        relevance = {r.evidence_id: r.risk_relevant for r in results}
        # Deciding articles for CLEAR: risk-relevant articles about someone else (NO_MATCH),
        # predicate-offence reports that failed (a) role, (b) recency or (c) resolution, and the
        # clearing articles that removed relevance under (c). If none, every article decides.
        failed = [
            a
            for a in articles
            if a.event in ADVERSE_EVENTS
            and a.offense in PREDICATE_OFFENSES
            and not relevance[a.evidence_id]
        ]
        used_clearing = {
            c.evidence_id
            for c in articles
            if c.event in CLEARING_EVENTS
            and c.resolves_all
            and any(
                c.matter_id == f.matter_id and c.published_date > f.published_date for f in failed
            )
        }
        deciding = (
            {eid for eid, rel in relevance.items() if rel}
            | {f.evidence_id for f in failed}
            | used_clearing
        )
        key = [r.evidence_id for r in results if r.evidence_id in deciding] or [
            r.evidence_id for r in results
        ]

    lines = [
        f"{r.evidence_id}: {r.identity} ({r.reason}); risk-relevant={r.risk_relevant}."
        for r in results
    ]
    lines.append(f"Decision {decision} on {', '.join(key)}.")
    return Truth(tuple(results), decision, tuple(key), " ".join(lines))
