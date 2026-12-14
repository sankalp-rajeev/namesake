"""Case generation (PRD §5.3 flow 1): factors -> fact list -> SOP label -> prose -> case.

Deterministic for a given seed (NFR-3). Truth comes only from ``label_case``; the
factor-level expectation is used purely as a cross-check that the generator built the
case it meant to build.
"""

from __future__ import annotations

import json
import random
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date, timedelta

from bench.gen import pools, prose
from bench.gen.label import ArticleFacts, Customer, Truth, age_on, label_case, years_before
from bench.gen.names import VARIANT_GROUPS, name_relation, strip_diacritics, tokens
from bench.schema import validate_case

GENERATOR_VERSION = "gen-0.1.0"
DEFAULT_SEED = 20261214
ESCALATE_SHARE = 0.45

FACTOR_LEVELS: dict[str, tuple[str, ...]] = {
    "name_form": ("exact", "transliteration", "partial"),
    "name_commonness": ("common", "rare"),
    "identity_condition": ("match", "dob_conflict", "country_conflict", "missing_identifiers"),
    "offense": ("predicate", "non_predicate", "none"),
    "recency": ("current", "stale"),
    "resolution": ("none", "later_cleared"),
    "distractor": ("none", "same_name_other_person"),
}

PREDICATE = (
    "fraud",
    "money_laundering",
    "bribery_corruption",
    "sanctions_evasion",
    "terrorist_financing",
    "tax_evasion",
)
ADVERSE_FOR_PREDICATE = ("charge", "conviction", "regulatory_sanction", "investigation")
NON_PREDICATE_EVENTS = (
    ("charge", "traffic"),
    ("lawsuit", "civil_dispute"),
    ("regulatory_sanction", "workplace_safety"),
)
CLEARING_FOR = {
    "charge": ("acquittal", "dismissal", "charges_dropped"),
    "conviction": ("acquittal",),
    "lawsuit": ("dismissal",),
}


def expected_decision(f: dict[str, str]) -> str:
    """What the factor design implies under SOP v1 (cross-check only, never the label)."""
    no_conflict = f["identity_condition"] in ("match", "missing_identifiers")
    if (
        no_conflict
        and f["offense"] == "predicate"
        and f["recency"] == "current"
        and f["resolution"] == "none"
    ):
        return "ESCALATE"
    return "CLEAR"


def primary_matter(drafts) -> str | None:
    return next(d.matter_id for d in drafts if d.role == "primary")


def _valid(f: dict[str, str]) -> bool:
    return not (f["resolution"] == "later_cleared" and f["offense"] == "none")


def sample_factors(rng: random.Random, escalate: bool) -> dict[str, str]:
    if escalate:
        f = {k: rng.choice(v) for k, v in FACTOR_LEVELS.items()}
        f.update(
            identity_condition=rng.choice(("match", "missing_identifiers")),
            offense="predicate",
            recency="current",
            resolution="none",
        )
        return f
    while True:
        f = {k: rng.choice(v) for k, v in FACTOR_LEVELS.items()}
        if _valid(f) and expected_decision(f) == "CLEAR":
            return f


# ------------------------------------------------------------------------ people & names


@dataclass
class Person:
    """The person an article is about (may or may not be the customer)."""

    dob: date
    demonym: str
    country: str
    city: str


def _variant_spelling(name: str, rng: random.Random) -> str | None:
    """A transliteration/spelling variant of ``name`` that differs in exactly one token."""
    words = name.split()
    options: list[tuple[int, str]] = []
    for i, w in enumerate(words):
        plain = strip_diacritics(w)
        if plain != w:
            options.append((i, plain))
        key = tokens(w)[0]
        for group in VARIANT_GROUPS:
            if key in group:
                options.extend((i, alt.capitalize()) for alt in group if alt != key)
    if not options:
        return None
    i, alt = rng.choice(options)
    return " ".join(alt if j == i else w for j, w in enumerate(words))


def _partial(name: str) -> str:
    words = name.split()
    return f"{strip_diacritics(words[0])[0]}. {words[-1]}"


def _has_variant(name: str) -> bool:
    return _variant_spelling(name, random.Random(0)) is not None


def _pick_customer_name(rng: random.Random, region: pools.Region, f: dict[str, str]) -> str:
    surnames = region.common_surnames if f["name_commonness"] == "common" else region.rare_surnames
    combos = [
        f"{g} {s}"
        for g in region.given
        for s in surnames
        if strip_diacritics(f"{g} {s}") not in pools.WELL_KNOWN_DENYLIST
    ]
    if f["name_form"] == "transliteration":
        combos = [c for c in combos if _has_variant(c)]
    return rng.choice(combos)


def _article_name(customer_name: str, form: str, rng: random.Random) -> str:
    if form == "exact":
        return customer_name
    if form == "partial":
        return _partial(customer_name)
    variant = _variant_spelling(customer_name, rng)
    assert variant is not None
    return variant


# ------------------------------------------------------------------------ dates


def _days(rng: random.Random, lo: int, hi: int) -> timedelta:
    return timedelta(days=rng.randint(lo, hi))


def _shift_years(d: date, years: int) -> date:
    return d.replace(year=d.year + years)  # generator never uses 29 Feb DOBs


def _other_dob(rng: random.Random, d: date, years: int) -> date:
    """A different person's DOB: year moved by ``years`` and an independent day and month, so
    a conflicting DOB is not just the customer's DOB with the year changed."""
    return date(d.year + years, rng.randint(1, 12), rng.randint(1, 28))


# ------------------------------------------------------------------------ identifiers


@dataclass
class Stated:
    age: int | None = None
    dob: date | None = None
    nationality: str | None = None
    residence_country: str | None = None
    city: str | None = None  # printed only together with residence_country


def _other_region(rng: random.Random, region: pools.Region) -> pools.Region:
    return rng.choice([r for r in pools.REGIONS if r.country != region.country])


def _stated_for(
    subject: Person,
    pub: date,
    rng: random.Random,
    *,
    want_age: bool,
    want_country: bool,
    use_dob: bool | None = None,
) -> Stated:
    s = Stated()
    if want_age:
        if use_dob if use_dob is not None else rng.random() < 0.3:
            s.dob = subject.dob
        else:
            s.age = age_on(subject.dob, pub)
    if want_country:
        mode = rng.choices(("residence", "nationality", "both"), weights=(60, 25, 15))[0]
        if mode in ("residence", "both"):
            s.residence_country, s.city = subject.country, subject.city
        if mode in ("nationality", "both"):
            s.nationality = subject.demonym
    return s


# ------------------------------------------------------------------------ case assembly


@dataclass
class DraftArticle:
    role: str  # primary | resolution | distractor
    published: date
    name: str
    event: str
    offense: str | None
    matter_id: str | None
    stated: Stated
    company: str | None
    outlet: str = ""
    evidence_id: str = ""

    def facts(self) -> ArticleFacts:
        return ArticleFacts(
            evidence_id=self.evidence_id,
            published_date=self.published,
            subject_name=self.name,
            event=self.event,
            offense=self.offense,
            matter_id=self.matter_id,
            age=self.stated.age,
            dob=self.stated.dob,
            nationality=self.stated.nationality,
            residence_country=self.stated.residence_country,
        )


@dataclass
class BuiltCase:
    case: dict
    truth: Truth
    factors: dict[str, str] = field(default_factory=dict)


def build_case(index: int, factors: dict[str, str], rng: random.Random, seed: int) -> BuiltCase:
    region = rng.choice(pools.REGIONS)
    name = _pick_customer_name(rng, region, factors)
    review = date(2026, 6, 1) + _days(rng, 0, 183)
    cust_dob = date(review.year - rng.randint(32, 72), rng.randint(1, 12), rng.randint(1, 28))
    city = rng.choice(region.cities)
    lives_abroad = rng.random() < 0.2
    home = _other_region(rng, region) if lives_abroad else region
    res_city = rng.choice(home.cities) if lives_abroad else city
    customer = Customer(name, cust_dob, region.demonym, home.country)
    me = Person(cust_dob, region.demonym, home.country, res_city)

    companies = rng.sample(pools.COMPANIES, 2)
    with_resolution = factors["resolution"] == "later_cleared"

    # --- primary article date
    if factors["recency"] == "current":
        lo = 150 if with_resolution else 30
        primary_date = review - _days(rng, lo, 6 * 365 - 30)
    else:
        primary_date = years_before(review, 6) - _days(rng, 30, 6 * 365)

    # --- primary subject (the customer, possibly shown with conflicting identifiers)
    cond = factors["identity_condition"]
    subject = Person(me.dob, me.demonym, me.country, me.city)
    want_age, want_country = True, True
    if cond == "match":
        if rng.random() < 0.2:  # within the SOP's 1-year tolerance
            subject.dob = _shift_years(me.dob, rng.choice((-1, 1)))
    elif cond == "dob_conflict":
        # >= 3 years apart with an independent day/month: completed-year ages differ by >= 2.
        subject.dob = _other_dob(rng, me.dob, rng.choice((-1, 1)) * rng.randint(3, 20))
        if age_on(subject.dob, primary_date) < 18:
            subject.dob = _other_dob(rng, me.dob, -rng.randint(3, 20))
        want_country = rng.random() < 0.7
    elif cond == "country_conflict":
        other = rng.choice(
            [r for r in pools.REGIONS if r.country != me.country and r.demonym != me.demonym]
        )
        if rng.random() < 0.6:
            subject.country, subject.city = other.country, rng.choice(other.cities)
            stated = None
        else:
            subject.demonym = other.demonym
            stated = "nationality"
        want_age = rng.random() < 0.6
    else:  # missing_identifiers
        missing = rng.choice(("age", "country", "both"))
        want_age = missing == "country"
        want_country = missing == "age"

    primary_stated = _stated_for(
        subject, primary_date, rng, want_age=want_age, want_country=want_country
    )
    if cond == "country_conflict":
        # Make sure the conflicting identifier is the one printed.
        if stated == "nationality":
            primary_stated.nationality = subject.demonym
        else:
            primary_stated.residence_country, primary_stated.city = subject.country, subject.city

    # --- primary event
    if factors["offense"] == "predicate":
        events = ("charge", "conviction") if with_resolution else ADVERSE_FOR_PREDICATE
        event, offense = rng.choice(events), rng.choice(PREDICATE)
    elif factors["offense"] == "non_predicate":
        choices = NON_PREDICATE_EVENTS[:2] if with_resolution else NON_PREDICATE_EVENTS
        event, offense = rng.choice(choices)
    else:
        event, offense = "positive_coverage", None

    primary_name = _article_name(name, factors["name_form"], rng)
    drafts = [
        DraftArticle(
            "primary",
            primary_date,
            primary_name,
            event,
            offense,
            "M1" if offense else None,
            primary_stated,
            companies[0],
        )
    ]

    # --- resolution article: same person, same matter, later date
    if with_resolution:
        latest = min(review - timedelta(days=7), primary_date + timedelta(days=3 * 365))
        span = (latest - primary_date).days
        res_date = primary_date + timedelta(days=rng.randint(min(60, span), span))
        res_stated = Stated(
            age=age_on(subject.dob, res_date)
            if primary_stated.age is not None and rng.random() < 0.5
            else None,
            nationality=primary_stated.nationality,
            residence_country=primary_stated.residence_country,
            city=primary_stated.city,
        )
        drafts.append(
            DraftArticle(
                "resolution",
                res_date,
                primary_name,
                rng.choice(CLEARING_FOR[event]),
                offense,
                "M1",
                res_stated,
                companies[0],
            )
        )

    # --- distractor: same name, different person (always a conflicting identifier)
    if factors["distractor"] == "same_name_other_person":
        d_date = review - _days(rng, 20, 5 * 365)
        other_person = Person(
            _other_dob(rng, me.dob, rng.choice((-1, 1)) * rng.randint(6, 25)),
            me.demonym,
            me.country,
            me.city,
        )
        if age_on(other_person.dob, d_date) < 18:
            other_person.dob = _other_dob(rng, me.dob, -rng.randint(6, 25))
        how = rng.choice(("age", "country", "both"))
        if how in ("country", "both"):
            other = rng.choice(
                [r for r in pools.REGIONS if r.country != me.country and r.demonym != me.demonym]
            )
            other_person.country, other_person.city = other.country, rng.choice(other.cities)
            other_person.demonym = other.demonym
        d_stated = _stated_for(
            other_person, d_date, rng, want_age=how in ("age", "both"), want_country=True
        )
        if how == "country" and d_stated.residence_country is None:
            d_stated.residence_country, d_stated.city = other_person.country, other_person.city
        d_name = rng.choice((name, _variant_spelling(name, rng) or name))
        drafts.append(
            DraftArticle(
                "distractor",
                d_date,
                d_name,
                rng.choice(("charge", "conviction")),
                rng.choice(PREDICATE),
                "M2",
                d_stated,
                companies[1],
            )
        )

    # --- evidence ids in publication order; outlets
    drafts.sort(key=lambda d: (d.published, d.role))
    outlets = rng.sample(pools.OUTLETS, len(drafts))
    for i, d in enumerate(drafts, start=1):
        d.evidence_id, d.outlet = f"E{i}", outlets[i - 1]

    truth = label_case(review, customer, [d.facts() for d in drafts])

    # --- generator constraints and factor cross-checks (fail loudly: FM-1)
    by_role = {d.role: d for d in drafts}
    ident = {a.evidence_id: a for a in truth.articles}
    if "distractor" in by_role and ident[by_role["distractor"].evidence_id].identity != "NO_MATCH":
        raise AssertionError(f"case {index}: distractor is not NO_MATCH")
    if truth.decision != expected_decision(factors):
        raise AssertionError(
            f"case {index}: factors imply {expected_decision(factors)}, "
            f"labeler says {truth.decision}"
        )

    res = by_role.get("resolution")
    if res is not None and not (
        res.matter_id == primary_matter(drafts)
        and res.name == by_role["primary"].name
        and res.published > by_role["primary"].published
    ):
        raise AssertionError(f"case {index}: resolution is not same person+matter, later")

    # The alert quotes the customer's own name (what screening matched on). Its score reflects
    # the closest name form in the file, so neither field singles out any article's role.
    rank = {"exact": 3, "variant": 2, "partial": 1}
    best = max((name_relation(name, d.name) for d in drafts), key=lambda r: rank[r])
    match_lo, match_hi = {"exact": (92, 100), "variant": (78, 94), "partial": (60, 82)}[best]
    case = {
        "case_id": f"FCB-{index:04d}",
        "version": "v1",
        "review_date": review.isoformat(),
        "customer": {
            "customer_id": f"CUST-{rng.randint(100000, 999999)}",
            "full_name": name,
            "dob": cust_dob.isoformat(),
            "nationality": region.demonym,
            "residence_city": res_city,
            "residence_country": home.country,
            "occupation": rng.choice(pools.OCCUPATIONS),
        },
        "alert": {
            "alert_id": f"ALR-{rng.randint(100000, 999999)}",
            "alert_type": "ADVERSE_MEDIA",
            "matched_name": name,
            "match_score": rng.randint(match_lo, match_hi),
        },
        "evidence": [prose.render(d, rng) for d in drafts],
        "truth": truth.to_json(),
        "factors": dict(factors),
        "generator": {
            "seed": seed,
            "generator_version": GENERATOR_VERSION,
            "prose_model": "template",
        },
    }
    validate_case(case)
    return BuiltCase(case, truth, factors)


def generate(n: int, seed: int = DEFAULT_SEED) -> Iterator[BuiltCase]:
    rng = random.Random(seed)
    n_escalate = round(n * ESCALATE_SHARE)
    plan = [True] * n_escalate + [False] * (n - n_escalate)
    rng.shuffle(plan)
    for i, escalate in enumerate(plan, start=1):
        factors = sample_factors(rng, escalate)
        yield build_case(i, factors, rng, seed)


def write_jsonl(cases: list[dict], path) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for c in cases:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")
