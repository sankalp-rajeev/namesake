"""Case generation (PRD §5.3 flow 1, r5): factors -> fact list -> SOP label -> prose -> case.

Two stages:
- ``plan_cases``: deterministic for a seed. It samples factors (balanced so every level
  appears), builds each article's fact list, and labels it with ``label_case``. Truth comes
  only from the labeler; the factor-level expectation is used purely as a cross-check that the
  generator built the case it meant to build (FM-1).
- ``render_case``: adds prose. Template prose uses its own per-article RNG stream, so
  template builds are byte-identical for a seed (NFR-3); LLM prose (bench.gen.llm_prose)
  never changes the facts or the truth.
"""

from __future__ import annotations

import json
import random
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import date, timedelta

from bench.gen import pools, prose
from bench.gen.label import ArticleFacts, Customer, Truth, age_on, label_case, years_before
from bench.gen.names import VARIANT_GROUPS, name_relation, strip_diacritics, tokens
from bench.schema import validate_case

GENERATOR_VERSION = "gen-0.3.0"  # r6: D-9 adjustment after V-14 attempt 1 (all 60/60)
DEFAULT_SEED = 20261214
ESCALATE_SHARE = 0.45
LEVEL_TARGET_PER_300 = 22  # FR-1 needs >= 20 per level at n=300; aim a little higher
BALANCE_CANDIDATES = 60
BOUNDARY_DAYS = 60  # r5: "boundary = published within 60 days either side of the 6-year line"
# D-9 adjustment (PRD r6), all within the §5.5 factor definitions:
TIGHT_BOUNDARY_DAYS = 14  # boundary articles sit within 14 days of the 6-year line
AGE_TRAP_SHARE = 0.6  # stated age/birth year/DOB built so naive year subtraction misleads
STRANGER_DISMISSAL_SHARE = 0.5  # same-name stranger article = a later dismissal of their matter
STRANGER_COUNTRY_ONLY_SHARE = 0.5  # same-name stranger with a consistent age; only country differs

FACTOR_LEVELS: dict[str, tuple[str, ...]] = {
    "name_form": ("exact", "transliteration", "reordered", "partial"),
    "name_commonness": ("common", "rare"),
    "identity_condition": ("match", "dob_conflict", "country_conflict", "missing_identifiers"),
    "identifier_form": ("age", "dob", "birth_year", "none"),
    "subject_role": ("accused", "victim", "witness", "associate"),
    "offense": ("predicate", "lookalike", "non_predicate", "none"),
    "recency": ("current", "boundary", "stale"),
    "resolution": ("none", "later_cleared", "partial"),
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
LOOKALIKE_EVENTS = (
    ("lawsuit", "civil_fraud_claim"),
    ("regulatory_sanction", "consumer_protection"),
)
CLEARING_FOR = {
    "charge": ("acquittal", "dismissal", "charges_dropped"),
    "conviction": ("acquittal",),
    "lawsuit": ("dismissal",),
}
# Gender-neutral, so the relative's given name can never contradict the relation (review LN-6).
RELATIONS = ("sibling", "cousin", "spouse", "child")


# ------------------------------------------------------------------------ factor design


def is_valid(f: dict[str, str]) -> bool:
    """Combinations that make sense as one news file (documented in PROGRESS.md)."""
    ident, form = f["identity_condition"], f["identifier_form"]
    if form == "none" and ident != "missing_identifiers":
        return False  # "none goes with missing_identifiers"
    if f["subject_role"] != "accused" and (
        f["offense"] != "predicate" or f["resolution"] != "none"
    ):
        return False  # victim/witness/associate: someone else faces a predicate action
    if f["offense"] in ("none", "lookalike") and f["resolution"] != "none":
        return False
    if f["resolution"] == "partial" and f["offense"] != "predicate":
        return False  # partial resolution of a multi-charge criminal case
    # A full later resolution is only generated for predicate charges, so SOP 2(c) is what
    # the later_cleared level tests (review LN-2); non-predicate cases carry no resolution.
    return not (f["resolution"] == "later_cleared" and f["offense"] != "predicate")


def expected_decision(f: dict[str, str], boundary_inside: bool) -> str:
    """What the factor design implies under SOP v1 r5 (cross-check only, never the label)."""
    recent = f["recency"] == "current" or (f["recency"] == "boundary" and boundary_inside)
    if (
        f["identity_condition"] in ("match", "missing_identifiers")
        and f["subject_role"] == "accused"
        and f["offense"] == "predicate"
        and recent
        and f["resolution"] in ("none", "partial")
    ):
        return "ESCALATE"
    return "CLEAR"


def _random_combo(rng: random.Random, escalate: bool) -> tuple[dict[str, str], bool]:
    while True:
        f = {k: rng.choice(v) for k, v in FACTOR_LEVELS.items()}
        if escalate:
            f.update(
                identity_condition=rng.choice(("match", "missing_identifiers")),
                subject_role="accused",
                offense="predicate",
                recency=rng.choice(("current", "boundary")),
                resolution=rng.choice(("none", "none", "none", "partial")),
            )
        if f["identity_condition"] != "missing_identifiers" and f["identifier_form"] == "none":
            f["identifier_form"] = rng.choice(("age", "dob", "birth_year"))
        inside = escalate or rng.random() < 0.5
        recent = f["recency"] == "current" or (f["recency"] == "boundary" and inside)
        if f["resolution"] == "partial" and not recent:
            continue  # the still-open charge must be in the window (review LN-1)
        if is_valid(f) and (expected_decision(f, inside) == "ESCALATE") == escalate:
            return f, inside


# Levels that can occur in ESCALATE cases; every other level is CLEAR-only by the SOP.
ESCALATE_FEASIBLE: frozenset[tuple[str, str]] = frozenset(
    [("name_form", v) for v in FACTOR_LEVELS["name_form"]]
    + [("name_commonness", v) for v in FACTOR_LEVELS["name_commonness"]]
    + [("identity_condition", "match"), ("identity_condition", "missing_identifiers")]
    + [("identifier_form", v) for v in FACTOR_LEVELS["identifier_form"]]
    + [("subject_role", "accused"), ("offense", "predicate")]
    + [("recency", "current"), ("recency", "boundary")]
    + [("resolution", "none"), ("resolution", "partial")]
    + [("distractor", v) for v in FACTOR_LEVELS["distractor"]]
)
DECISION_CELL_SHARE = 0.35  # each two-sided level aims for >= 35% of its quota per decision


def sample_plan(n: int, rng: random.Random) -> list[tuple[dict[str, str], bool]]:
    """Factor combinations for n cases: 45% ESCALATE, every level steered toward a quota, and
    every level that can go either way steered toward both decisions (so that no visible level,
    such as a partial resolution, gives the answer away).

    For each case, BALANCE_CANDIDATES random valid combinations are drawn and the one that
    fills the most under-represented (level) and (level, decision) cells is kept.
    Deterministic for a seed.
    """
    n_escalate = round(n * ESCALATE_SHARE)
    slots = [True] * n_escalate + [False] * (n - n_escalate)
    rng.shuffle(slots)
    target = max(2, round(n * LEVEL_TARGET_PER_300 / 300))
    counts: Counter = Counter()
    cells: Counter = Counter()
    plan = []
    for escalate in slots:
        best, best_score = None, -1.0
        for _ in range(BALANCE_CANDIDATES):
            f, inside = _random_combo(rng, escalate)
            score = 0.0
            for kv in f.items():
                score += max(0, target - counts[kv])
                if kv in ESCALATE_FEASIBLE:
                    # Each decision should hold >= DECISION_CELL_SHARE of the level's cases.
                    want = DECISION_CELL_SHARE * max(target, counts[kv] + 1)
                    score += 2 * max(0.0, want - cells[(*kv, escalate)])
            if score > best_score:
                best, best_score = (f, inside), score
        assert best is not None
        counts.update(best[0].items())
        cells.update((*kv, escalate) for kv in best[0].items())
        plan.append(best)
    return plan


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


def _reordered(name: str) -> str:
    words = name.split()
    return " ".join([words[-1], *words[:-1]])


def _has_variant(name: str) -> bool:
    return _variant_spelling(name, random.Random(0)) is not None


def _pick_customer_name(
    rng: random.Random, region: pools.Region, f: dict[str, str], blocked: Callable[[str], bool]
) -> str:
    surnames = region.common_surnames if f["name_commonness"] == "common" else region.rare_surnames
    combos = [
        f"{g} {s}"
        for g in region.given
        for s in surnames
        if strip_diacritics(f"{g} {s}") not in pools.WELL_KNOWN_DENYLIST and not blocked(f"{g} {s}")
    ]
    if f["name_form"] == "transliteration":
        combos = [c for c in combos if _has_variant(c)]
    return rng.choice(combos)


def _article_name(customer_name: str, form: str, rng: random.Random) -> str:
    if form == "exact":
        return customer_name
    if form == "partial":
        return _partial(customer_name)
    if form == "reordered":
        return _reordered(customer_name)
    variant = _variant_spelling(customer_name, rng)
    assert variant is not None
    return variant


def _name_forms(name: str) -> set[str]:
    out: set[str] = set()
    for t in tokens(name):
        out.add(t)
        for group in VARIANT_GROUPS:
            if t in group:
                out.update(group)
    return out


def _other_person_name(
    rng: random.Random, customer_name: str, *, surname: str | None, blocked: Callable[[str], bool]
) -> str:
    """A different person: a perpetrator, or a relative (who shares the surname)."""
    forbidden = _name_forms(customer_name)
    for _ in range(200):
        region = rng.choice(pools.REGIONS)
        given = rng.choice(region.given)
        sur = surname or rng.choice(region.common_surnames + region.rare_surnames)
        candidate = f"{given} {sur}"
        if (
            name_relation(customer_name, candidate) == "different"
            and not (set(tokens(given)) & forbidden)
            and (surname is not None or not (set(tokens(sur)) & forbidden))
            and strip_diacritics(candidate) not in pools.WELL_KNOWN_DENYLIST
            and not blocked(candidate)
        ):
            return candidate
    raise RuntimeError("could not find a distinct other-person name")


# ------------------------------------------------------------------------ dates


def _days(rng: random.Random, lo: int, hi: int) -> timedelta:
    return timedelta(days=rng.randint(lo, hi))


def _shift_years(d: date, years: int) -> date:
    return d.replace(year=d.year + years)  # generator never uses 29 Feb DOBs


def _other_dob(rng: random.Random, d: date, years: int) -> date:
    """A different person's DOB: year moved by ``years`` and an independent day and month."""
    return date(d.year + years, rng.randint(1, 12), rng.randint(1, 28))


def _month_day_near(pub: date, rng: random.Random, after: bool) -> tuple[int, int] | None:
    """A (month, day) 1-30 days after ``pub`` (or 0-30 days on/before it) in the same calendar
    year, with day <= 28 (the generator never uses 29-31). None if no such day exists."""
    steps = range(1, 31) if after else range(0, 31)
    sign = 1 if after else -1
    options = [
        (x.month, x.day)
        for k in steps
        if (x := pub + timedelta(days=sign * k)).year == pub.year and x.day <= 28
    ]
    return rng.choice(options) if options else None


def naive_age(birth_year: int, on: date) -> int:
    """Age by subtracting years only (ignores whether the birthday has passed): the shortcut
    the near-birthday traps are built to punish. Analysis helper, never used for labels."""
    return on.year - birth_year


# ------------------------------------------------------------------------ identifiers


@dataclass
class Stated:
    age: int | None = None
    dob: date | None = None
    birth_year: int | None = None
    nationality: str | None = None
    residence_country: str | None = None
    city: str | None = None  # printed only together with residence_country


def _identifier(subject: Person, pub: date, form: str, s: Stated) -> None:
    if form == "age":
        s.age = age_on(subject.dob, pub)
    elif form == "dob":
        s.dob = subject.dob
    elif form == "birth_year":
        s.birth_year = subject.dob.year


def _country(subject: Person, rng: random.Random, s: Stated) -> None:
    mode = rng.choices(("residence", "nationality", "both"), weights=(60, 25, 15))[0]
    if mode in ("residence", "both"):
        s.residence_country, s.city = subject.country, subject.city
    if mode in ("nationality", "both"):
        s.nationality = subject.demonym


def _country_only_stranger(rng: random.Random, me: Person, on: date, s: Stated) -> Person:
    """A same-name stranger (r6) whose stated age, DOB or birth year is consistent with the
    customer's (within the 1-year tolerance) and whose only conflict is a country: living
    elsewhere (sometimes with the customer's own nationality stated), or a different
    nationality while living in the customer's country of residence."""
    while True:
        dob = _other_dob(rng, me.dob, rng.choice((-1, 0, 1)))
        if dob != me.dob and abs(age_on(dob, on) - age_on(me.dob, on)) <= 1:
            break
    p = Person(dob, me.demonym, me.country, me.city)
    _identifier(p, on, rng.choice(("age", "dob", "birth_year")), s)
    mode = rng.choice(("residence", "residence_same_nationality", "nationality"))
    if mode == "nationality":
        p.demonym = rng.choice([r for r in pools.REGIONS if r.demonym != me.demonym]).demonym
        home = next(r for r in pools.REGIONS if r.country == me.country)
        s.nationality = p.demonym
        s.residence_country, s.city = me.country, rng.choice(home.cities)
    else:
        o = rng.choice([r for r in pools.REGIONS if r.country != me.country])
        p.country, p.city = o.country, rng.choice(o.cities)
        s.residence_country, s.city = p.country, p.city
        if mode == "residence_same_nationality":
            s.nationality = me.demonym
    return p


# ------------------------------------------------------------------------ case assembly


@dataclass
class DraftArticle:
    kind: str  # primary | resolution | distractor
    published: date
    name: str
    event: str
    offense: str | None
    matter_id: str | None
    stated: Stated
    company: str | None
    role: str = "accused"
    offenses: tuple[str, ...] = ()
    resolves_all: bool = True
    remaining_offense: str | None = None  # partial resolution: the charge that stays open
    other: str | None = None  # another person named in the article
    other_kind: str | None = None  # perpetrator | relative | company
    relation: str | None = None
    link_required: bool = False  # the matter's company must appear (ties a resolution to it)
    surname: str | None = None  # the surname as printed (first word when the name is reordered)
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
            birth_year=self.stated.birth_year,
            nationality=self.stated.nationality,
            residence_country=self.stated.residence_country,
            role=self.role,
            resolves_all=self.resolves_all,
            remaining_offense=self.remaining_offense,
        )


@dataclass
class CasePlan:
    index: int
    seed: int
    factors: dict[str, str]
    boundary_inside: bool
    review: date
    customer: Customer
    customer_fields: dict
    alert: dict
    drafts: list[DraftArticle]
    truth: Truth


@dataclass
class BuiltCase:
    case: dict
    truth: Truth
    factors: dict[str, str] = field(default_factory=dict)
    plan: CasePlan | None = None


def _no_block(_: str) -> bool:
    return False


def sdn_blocked(name: str) -> bool:
    """Default name filter: refuse names on the cached OFAC SDN list (D-3, FM-9, V-2)."""
    from bench.gen.sdn import collides

    return collides(name)


def plan_case(
    index: int,
    factors: dict[str, str],
    boundary_inside: bool,
    rng: random.Random,
    seed: int,
    blocked: Callable[[str], bool] = sdn_blocked,
) -> CasePlan:
    region = rng.choice(pools.REGIONS)
    name = _pick_customer_name(rng, region, factors, blocked)
    review = date(2026, 6, 1) + _days(rng, 0, 183)
    cust_dob = date(review.year - rng.randint(32, 72), rng.randint(1, 12), rng.randint(1, 28))
    city = rng.choice(region.cities)
    lives_abroad = rng.random() < 0.2
    home = (
        rng.choice([r for r in pools.REGIONS if r.country != region.country])
        if lives_abroad
        else region
    )
    res_city = rng.choice(home.cities) if lives_abroad else city
    companies = rng.sample(pools.COMPANIES, 2)
    resolution = factors["resolution"]
    role = factors["subject_role"]

    # --- primary article date
    cutoff = years_before(review, 6)
    if factors["recency"] == "current":
        lo = 150 if resolution != "none" else 30
        primary_date = review - _days(rng, lo, (review - cutoff).days - BOUNDARY_DAYS - 1)
    elif factors["recency"] == "boundary":  # tight (r6): within 14 of the 60 days either side
        if boundary_inside:
            primary_date = cutoff + _days(rng, 0, TIGHT_BOUNDARY_DAYS)
        else:
            primary_date = cutoff - _days(rng, 1, TIGHT_BOUNDARY_DAYS)
    else:  # stale
        primary_date = cutoff - _days(rng, BOUNDARY_DAYS + 1, 6 * 365)

    # --- near-birthday age traps (r6). The customer's birthday falls 1-30 days after the
    # article, so completed years (the SOP's age) is one less than year subtraction. The stated
    # identifier is then set so the SOP and the year-subtraction shortcut disagree:
    #   consistent (match / missing_identifiers): age a-1, or birth year Y-1 -> SOP: within 1;
    #   conflict (dob_conflict): age a+2, birth year Y+2, or a DOB in Y-1 whose birthday has
    #   passed (computed age a+2) -> SOP: 2 apart, NO_MATCH, though years differ by only 1.
    cond = factors["identity_condition"]
    form = factors["identifier_form"]
    trap = None
    # The DOB-form conflict holds only between the two birthdays, so it is not used when a
    # resolution article repeats the DOB at a later date (its identity must equal the primary's).
    if (cond in ("match", "missing_identifiers") and form in ("age", "birth_year")) or (
        cond == "dob_conflict"
        and (form in ("age", "birth_year") or (form == "dob" and resolution == "none"))
    ):
        md = (
            _month_day_near(primary_date, rng, after=True)
            if rng.random() < AGE_TRAP_SHARE
            else None
        )
        if md is not None:
            cust_dob = cust_dob.replace(month=md[0], day=md[1])
            trap = "consistent" if cond != "dob_conflict" else "conflict"
    customer = Customer(name, cust_dob, region.demonym, home.country)
    me = Person(cust_dob, region.demonym, home.country, res_city)

    # --- primary subject (the customer, possibly shown with conflicting identifiers)
    subject = Person(me.dob, me.demonym, me.country, me.city)
    stated = Stated()
    if cond == "match":
        if trap == "consistent":  # stated age a-1 / birth year Y-1: within the 1-year tolerance
            subject.dob = _shift_years(me.dob, 1 if form == "age" else -1)
        elif form in ("age", "birth_year") and rng.random() < 0.2:  # within the 1-year tolerance
            subject.dob = _shift_years(me.dob, rng.choice((-1, 1)))  # (never a printed DOB: LN-3)
        _identifier(subject, primary_date, form, stated)
        _country(subject, rng, stated)
    elif cond == "dob_conflict":
        if trap == "conflict":
            if form == "age":
                subject.dob = _shift_years(me.dob, -2)  # stated age a+2
            elif form == "birth_year":
                subject.dob = _shift_years(me.dob, 2)  # birth year Y+2
            else:  # a DOB in Y-1 whose birthday has passed: computed age a+2
                before = _month_day_near(primary_date, rng, after=False)
                assert before is not None  # 0 days before the article is always available
                subject.dob = date(me.dob.year - 1, before[0], before[1])
        elif form in ("age", "birth_year") and rng.random() < 0.3:
            subject.dob = _shift_years(me.dob, rng.choice((-2, 2)))  # exactly 2 apart: tight
        else:
            subject.dob = _other_dob(rng, me.dob, rng.choice((-1, 1)) * rng.randint(3, 20))
        if age_on(subject.dob, primary_date) < 18:
            subject.dob = _other_dob(rng, me.dob, -rng.randint(3, 20))
        _identifier(subject, primary_date, form, stated)
        if rng.random() < 0.7:
            _country(subject, rng, stated)
    elif cond == "country_conflict":
        other = rng.choice(
            [r for r in pools.REGIONS if r.country != me.country and r.demonym != me.demonym]
        )
        _identifier(subject, primary_date, form, stated)
        if rng.random() < 0.6:
            subject.country, subject.city = other.country, rng.choice(other.cities)
            stated.residence_country, stated.city = subject.country, subject.city
        else:
            subject.demonym = other.demonym
            stated.nationality = subject.demonym
    else:  # missing_identifiers
        if form == "none":  # age missing; the country may or may not be stated
            if rng.random() < 0.5:
                _country(subject, rng, stated)
        else:  # country missing
            if trap == "consistent":  # stated age a-1 / birth year Y-1, as for match
                subject.dob = _shift_years(me.dob, 1 if form == "age" else -1)
            _identifier(subject, primary_date, form, stated)

    # --- primary event (and the other party, for victim / witness / associate)
    other = other_kind = relation = None
    offenses: tuple[str, ...] = ()
    if factors["offense"] == "predicate":
        if role == "accused":
            if resolution == "partial":
                event = "charge"
                offenses = tuple(rng.sample(PREDICATE, 2))
            elif resolution == "later_cleared":
                event = rng.choice(("charge", "conviction"))
            else:
                event = rng.choice(ADVERSE_FOR_PREDICATE)
        elif role == "associate":
            other_kind = rng.choice(("relative", "relative", "company"))
            if other_kind == "relative":
                event = rng.choice(("charge", "conviction", "investigation"))
                # 'child' only when the customer is old enough to have an adult child (TA2-4).
                old_enough = age_on(me.dob, primary_date) >= 45
                relation = rng.choice(RELATIONS if old_enough else RELATIONS[:3])
                other = _other_person_name(rng, name, surname=name.split()[-1], blocked=blocked)
            else:
                event = rng.choice(("charge", "regulatory_sanction", "investigation"))
        else:  # victim / witness
            event = rng.choice(("charge", "conviction", "investigation"))
            other_kind = "perpetrator"
            if role == "victim":
                offenses = ("fraud",)  # an offence with natural victims (review LN-8)
            other = _other_person_name(rng, name, surname=None, blocked=blocked)
        offense = offenses[0] if offenses else rng.choice(PREDICATE)
    elif factors["offense"] == "lookalike":
        event, offense = rng.choice(LOOKALIKE_EVENTS)
    elif factors["offense"] == "non_predicate":
        choices = (
            NON_PREDICATE_EVENTS[:2] if resolution == "later_cleared" else NON_PREDICATE_EVENTS
        )
        event, offense = rng.choice(choices)
    else:
        event, offense = "positive_coverage", None
    if not offenses and offense:
        offenses = (offense,)

    primary_name = _article_name(name, factors["name_form"], rng)
    primary = DraftArticle(
        "primary",
        primary_date,
        primary_name,
        event,
        offense,
        "M1" if offense else None,
        stated,
        companies[0],
        role=role,
        offenses=offenses,
        other=other,
        other_kind=other_kind,
        relation=relation,
    )
    drafts = [primary]

    # --- resolution article: same person, same matter, later date
    if resolution != "none":
        latest = min(review - timedelta(days=7), primary_date + timedelta(days=3 * 365))
        span = (latest - primary_date).days
        res_date = primary_date + timedelta(days=rng.randint(min(60, span), span))
        res_stated = Stated(
            nationality=stated.nationality,
            residence_country=stated.residence_country,
            city=stated.city,
        )
        # A partial resolution repeats the primary's identifiers, so its identity always equals
        # the primary's and it can never create an escalation the primary doesn't (LN-1).
        if resolution == "partial" or rng.random() < 0.5:
            if stated.age is not None:
                res_stated.age = age_on(subject.dob, res_date)
            elif stated.dob is not None:
                res_stated.dob = stated.dob
            elif stated.birth_year is not None:
                res_stated.birth_year = stated.birth_year
        if resolution == "partial":
            # Not "acquittal": an article that itself reports an acquittal is exempt under the
            # SOP, which would clash with the still-open charge it also reports.
            res_event = rng.choice(("charges_dropped", "dismissal"))
            res_offenses = offenses  # (resolved, remaining)
        else:
            res_event = rng.choice(CLEARING_FOR[event])
            res_offenses = offenses
        drafts.append(
            DraftArticle(
                "resolution",
                res_date,
                primary_name,
                res_event,
                offenses[0],
                "M1",
                res_stated,
                companies[0],
                offenses=res_offenses,
                resolves_all=resolution == "later_cleared",
                remaining_offense=offenses[1] if resolution == "partial" else None,
            )
        )

    # --- distractor: same name, different person (always a conflicting identifier)
    # r6 traps: (1) the stranger's article may be a LATER dismissal of the stranger's own matter
    # (a different matter, so SOP 2(c) does not clear the customer's article); (2) the stranger
    # may state an age consistent with the customer's, so only the country tells them apart.
    if factors["distractor"] == "same_name_other_person":
        dismissal = rng.random() < STRANGER_DISMISSAL_SHARE
        if dismissal:
            span = (review - timedelta(days=7) - primary_date).days
            d_date = primary_date + timedelta(days=rng.randint(min(30, span), span))
        else:
            d_date = review - _days(rng, 20, 5 * 365)
        d_stated = Stated()
        if rng.random() < STRANGER_COUNTRY_ONLY_SHARE:
            other_person = _country_only_stranger(rng, me, d_date, d_stated)
        else:
            other_person = Person(
                _other_dob(rng, me.dob, rng.choice((-1, 1)) * rng.randint(3, 25)),
                me.demonym,
                me.country,
                me.city,
            )
            if age_on(other_person.dob, d_date) < 18:
                other_person.dob = _other_dob(rng, me.dob, -rng.randint(3, 25))
            how = rng.choice(("age", "country", "both"))
            if how in ("country", "both"):
                o = rng.choice(
                    [
                        r
                        for r in pools.REGIONS
                        if r.country != me.country and r.demonym != me.demonym
                    ]
                )
                other_person.country, other_person.city = o.country, rng.choice(o.cities)
                other_person.demonym = o.demonym
            if how in ("age", "both"):
                form_d = rng.choice(("age", "dob", "birth_year"))
                _identifier(other_person, d_date, form_d, d_stated)
            _country(other_person, rng, d_stated)
            if how == "country" and d_stated.residence_country is None:
                d_stated.residence_country, d_stated.city = other_person.country, other_person.city
        d_name = rng.choice((name, _variant_spelling(name, rng) or name))
        if dismissal:  # same offence as the customer's article when it has a predicate one
            d_offense = offense if offense in PREDICATE else rng.choice(PREDICATE)
            d_event = rng.choice(("dismissal", "charges_dropped", "acquittal"))
        else:
            d_offense = rng.choice(PREDICATE)
            d_event = rng.choice(("charge", "conviction"))
        drafts.append(
            DraftArticle(
                "distractor",
                d_date,
                d_name,
                d_event,
                d_offense,
                "M2",
                d_stated,
                companies[1],
                offenses=(d_offense,),
                link_required=dismissal,  # the stranger's matter (its company) must be printed
            )
        )

    if resolution != "none":
        for d in drafts:
            if d.matter_id == "M1":
                d.link_required = True

    for d in drafts:
        words = d.name.split()
        d.surname = words[0] if name_relation(name, d.name) == "reordered" else words[-1]

    # --- evidence ids in publication order; outlets
    drafts.sort(key=lambda d: (d.published, d.kind))
    outlets = rng.sample(pools.OUTLETS, len(drafts))
    for i, d in enumerate(drafts, start=1):
        d.evidence_id, d.outlet = f"E{i}", outlets[i - 1]

    truth = label_case(review, customer, [d.facts() for d in drafts])

    # --- generator constraints and factor cross-checks (fail loudly: FM-1)
    by_kind = {d.kind: d for d in drafts}
    ident = {a.evidence_id: a for a in truth.articles}
    if "distractor" in by_kind and ident[by_kind["distractor"].evidence_id].identity != "NO_MATCH":
        raise AssertionError(f"case {index}: distractor is not NO_MATCH")
    expected = expected_decision(factors, boundary_inside)
    if truth.decision != expected:
        raise AssertionError(
            f"case {index}: factors imply {expected}, labeler says {truth.decision} ({factors})"
        )
    res = by_kind.get("resolution")
    if res is not None and not (
        res.matter_id == primary.matter_id
        and res.name == primary.name
        and res.published > primary.published
    ):
        raise AssertionError(f"case {index}: resolution is not same person+matter, later")

    # The alert quotes the customer's own name (what screening matched on). Its score reflects
    # the closest name form in the file, so neither field singles out any article's role.
    rank = {"exact": 4, "variant": 3, "reordered": 2, "partial": 1}

    def printed_relation(printed: str) -> str:
        rel = name_relation(name, printed)
        return "variant" if rel == "exact" and printed != name else rel  # diacritics (NV-3)

    best = max((printed_relation(d.name) for d in drafts), key=lambda r: rank[r])
    lo, hi = {"exact": (92, 100), "variant": (78, 94), "reordered": (80, 95), "partial": (60, 82)}[
        best
    ]
    customer_fields = {
        "customer_id": f"CUST-{rng.randint(100000, 999999)}",
        "full_name": name,
        "dob": cust_dob.isoformat(),
        "nationality": region.demonym,
        "residence_city": res_city,
        "residence_country": home.country,
        "occupation": rng.choice(pools.OCCUPATIONS),
    }
    alert = {
        "alert_id": f"ALR-{rng.randint(100000, 999999)}",
        "alert_type": "ADVERSE_MEDIA",
        "matched_name": name,
        "match_score": rng.randint(lo, hi),
    }
    return CasePlan(
        index,
        seed,
        dict(factors),
        boundary_inside,
        review,
        customer,
        customer_fields,
        alert,
        drafts,
        truth,
    )


def template_prose(plan: CasePlan) -> dict[str, tuple[str, str]]:
    """Template headline/body per evidence id, from a per-article RNG stream (NFR-3)."""
    out = {}
    for d in plan.drafts:
        rng = random.Random(f"{plan.seed}:{plan.index}:{d.evidence_id}")
        out[d.evidence_id] = prose.render_template(d, rng)
    return out


def render_case(
    plan: CasePlan, texts: dict[str, tuple[str, str]], prose_model: str = "template"
) -> dict:
    evidence = []
    for d in plan.drafts:
        headline, body = texts[d.evidence_id]
        evidence.append(
            {
                "evidence_id": d.evidence_id,
                "kind": "news_article",
                "published_date": d.published.isoformat(),
                "source": d.outlet,
                "headline": headline,
                "body": body,
            }
        )
    case = {
        "case_id": f"FCB-{plan.index:04d}",
        "version": "v1",
        "review_date": plan.review.isoformat(),
        "customer": dict(plan.customer_fields),
        "alert": dict(plan.alert),
        "evidence": evidence,
        "truth": plan.truth.to_json(),
        "factors": dict(plan.factors),
        "generator": {
            "seed": plan.seed,
            "generator_version": GENERATOR_VERSION,
            "prose_model": prose_model,
        },
    }
    validate_case(case)
    return case


def plan_cases(
    n: int, seed: int = DEFAULT_SEED, blocked: Callable[[str], bool] = sdn_blocked
) -> list[CasePlan]:
    rng = random.Random(seed)
    design = sample_plan(n, rng)
    return [
        plan_case(i, f, inside, rng, seed, blocked) for i, (f, inside) in enumerate(design, start=1)
    ]


def generate(
    n: int, seed: int = DEFAULT_SEED, blocked: Callable[[str], bool] = sdn_blocked
) -> Iterator[BuiltCase]:
    """Template-prose build (deterministic)."""
    for plan in plan_cases(n, seed, blocked):
        case = render_case(plan, template_prose(plan))
        yield BuiltCase(case, plan.truth, plan.factors, plan)


def write_jsonl(cases: list[dict], path) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for c in cases:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")
