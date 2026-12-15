"""Article prose: template text (the fallback when LLM prose fails) and the prose validator.

Every identifier the labeler saw is printed, and nothing else that could identify a person:
no extra ages, numbers, places, nationalities or other forms of the customer's name.
``check_article`` enforces that for template and LLM prose alike, so text and label cannot disagree.
"""

from __future__ import annotations

import random
import re
from datetime import date

from bench.gen import gazetteer, pools
from bench.gen.names import VARIANT_GROUPS, strip_diacritics, tokens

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
    "civil_fraud_claim": "fraudulent misrepresentation",
    "consumer_protection": "misleading advertising",
}

MONTHS = gazetteer.MONTHS


def long_date(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def identity_parts(stated) -> list[str]:
    """The identifier phrases, exactly as they must appear in the text."""
    parts: list[str] = []
    if stated.age is not None:
        parts.append(str(stated.age))
    if stated.dob is not None:
        parts.append(f"born {long_date(stated.dob)}")
    if stated.birth_year is not None:
        parts.append(f"born in {stated.birth_year}")
    if stated.residence_country is not None:
        parts.append(f"of {stated.city}, {stated.residence_country}")
    if stated.nationality is not None:
        article = "an" if stated.nationality[0] in "AEIO" else "a"  # "a Ukrainian"
        parts.append(f"{article} {stated.nationality} national")
    return parts


def identity_clause(name: str, stated) -> str:
    parts = identity_parts(stated)
    return f"{name}, {', '.join(parts)}," if parts else name


def _clause_end(clause: str) -> str:
    """The clause at the end of a sentence (drop the trailing comma)."""
    return clause[:-1] if clause.endswith(",") else clause


# (role, event) -> list of (headline, body) templates. Fields: name, clause, clause_end, surname,
# noun, noun2, company, regulator, other, other_surname, relation.
TEMPLATES: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("accused", "charge"): (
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
    ("accused", "charge2"): (
        (
            "{name} charged with {noun} and {noun2}",
            "{clause} has been charged with {noun} and {noun2} in a case linked to {company}, "
            "prosecutors said. {surname} denies both charges.",
        ),
    ),
    ("accused", "conviction"): (
        (
            "{name} convicted of {noun}",
            "{clause} was convicted of {noun} in a case linked to {company}. "
            "Sentencing is expected later.",
        ),
        (
            "Court finds {name} guilty of {noun}",
            "A court found {clause} guilty of {noun} in a case linked to {company}. "
            "{surname} was given a custodial sentence.",
        ),
    ),
    ("accused", "regulatory_sanction"): (
        (
            "Regulator fines {name} over {noun}",
            "{regulator} has fined {clause} for {noun} connected to {company}. "
            "The decision can be appealed.",
        ),
    ),
    ("accused", "reg_lookalike"): (
        (
            "Consumer regulator fines {name} over adverts",
            "{regulator} has fined {clause} for {noun} by {company}, describing the adverts as "
            "fraudulent. The fine was imposed under advertising rules.",
        ),
    ),
    ("accused", "investigation"): (
        (
            "{name} under investigation for {noun}",
            "{clause} is under investigation for suspected {noun} involving {company}, "
            "investigators confirmed. No charges have been filed.",
        ),
    ),
    ("accused", "lawsuit"): (
        (
            "{name} sued in contract dispute",
            "{clause} is being sued by a former business partner over an unpaid supply contract "
            "with {company}. The civil claim alleges {noun} and seeks damages.",
        ),
    ),
    ("accused", "positive_coverage"): (
        (
            "{name} honoured for community work",
            "{clause} received a local award for a volunteer mentoring programme supported by "
            "{company}. Organisers praised the scheme.",
        ),
    ),
    ("victim", "charge"): (
        (
            "{name} named as victim in {noun} case",
            "{clause} was named as a victim in a {noun} case against {other}, prosecutors said. "
            "{other_surname} has been charged and denies wrongdoing.",
        ),
    ),
    ("victim", "conviction"): (
        (
            "{other} convicted of {noun}; {name} among victims",
            "{other} was convicted of {noun}. The court heard that {clause} was one of the "
            "victims of the scheme.",
        ),
    ),
    ("victim", "investigation"): (
        (
            "{name} among victims in {noun} inquiry",
            "Investigators looking into suspected {noun} by {other} have named {clause} as one of "
            "the victims. No charges have been filed yet.",
        ),
    ),
    ("witness", "charge"): (
        (
            "{name} to testify in {noun} case",
            "{clause} is due to give evidence as a witness in the {noun} case against {other}, "
            "who has been charged. {other_surname} denies the charges.",
        ),
    ),
    ("witness", "conviction"): (
        (
            "{name} testified at {noun} trial",
            "{clause} gave evidence as a witness at the {noun} trial of {other}, who was "
            "convicted.",
        ),
    ),
    ("witness", "investigation"): (
        (
            "{name} interviewed as witness in {noun} inquiry",
            "Investigators looking into suspected {noun} by {other} interviewed {clause} as a "
            "witness. No charges have been filed.",
        ),
    ),
    ("associate_relative", "charge"): (
        (
            "{other} charged with {noun}; {name} is a relative",
            "{other} has been charged with {noun} in a case linked to {company}, prosecutors "
            "said. {other} is the {relation} of {clause_end}.",
        ),
    ),
    ("associate_relative", "conviction"): (
        (
            "{other} convicted of {noun}; {name} is a relative",
            "{other} was convicted of {noun} in a case linked to {company}. {other} is the "
            "{relation} of {clause_end}.",
        ),
    ),
    ("associate_relative", "investigation"): (
        (
            "{other} under investigation; {name} is a relative",
            "{other} is under investigation for suspected {noun} involving {company}. {other} is "
            "the {relation} of {clause_end}.",
        ),
    ),
    ("associate_company", "charge"): (
        (
            "{company} charged with {noun}; firm run by {name}",
            "{company}, a company run by {clause_end}, has been charged with {noun}, prosecutors "
            "said. The company denies the charge.",
        ),
    ),
    ("associate_company", "regulatory_sanction"): (
        (
            "Regulator fines {company}, a firm run by {name}",
            "The financial regulator has fined {company}, a company run by {clause_end}, for "
            "{noun}. The company said it would appeal.",
        ),
    ),
    ("associate_company", "investigation"): (
        (
            "{company} under investigation; firm run by {name}",
            "{company}, a company run by {clause_end}, is under investigation for suspected {noun}, "
            "investigators confirmed.",
        ),
    ),
    ("accused", "acquittal"): (
        (
            "{name} acquitted of {noun}",
            "A court acquitted {clause} of {noun} in the case linked to {company}. "
            "{surname} said the verdict ended a difficult period.",
        ),
    ),
    ("accused", "dismissal"): (
        (
            "Case against {name} dismissed",
            "A judge dismissed the {noun} case against {clause} in the matter linked to {company}.",
        ),
    ),
    ("accused", "charges_dropped"): (
        (
            "Charges against {name} dropped",
            "Prosecutors dropped the {noun} charges against {clause} in the case linked to "
            "{company}, citing insufficient evidence.",
        ),
    ),
    ("accused", "partial_charges_dropped"): (
        (
            "{noun_cap} charge against {name} dropped",
            "Prosecutors dropped the {noun} charge against {clause} in the case linked to "
            "{company}. The {noun2} charge remains and is due to go to trial.",
        ),
    ),
    ("accused", "partial_dismissal"): (
        (
            "Judge dismisses {noun} charge against {name}",
            "A judge dismissed the {noun} charge against {clause} in the case linked to "
            "{company}. The {noun2} charge remains and will proceed to trial.",
        ),
    ),
}


def template_key(draft) -> tuple[str, str]:
    if draft.event in ("acquittal", "dismissal", "charges_dropped") and not draft.resolves_all:
        return ("accused", f"partial_{draft.event}")
    if draft.role == "associate":
        kind = "associate_company" if draft.other_kind == "company" else "associate_relative"
        return (kind, draft.event)
    if draft.offense == "consumer_protection":
        return ("accused", "reg_lookalike")
    if draft.role == "accused" and draft.event == "charge" and len(draft.offenses) == 2:
        return ("accused", "charge2")
    return (draft.role, draft.event)


def template_fields(draft) -> dict[str, str]:
    clause = identity_clause(draft.name, draft.stated)
    offenses = draft.offenses or ((draft.offense,) if draft.offense else ())
    noun = NOUN.get(offenses[0], "") if offenses else ""
    noun2 = NOUN.get(offenses[1], "") if len(offenses) > 1 else ""
    if draft.offense == "workplace_safety":
        regulator = "The labour inspectorate"
    elif draft.offense == "consumer_protection":
        regulator = "The consumer protection regulator"
    else:
        regulator = "The financial regulator"
    return {
        "name": draft.name,
        "clause": clause,
        "clause_end": _clause_end(clause),
        "surname": draft.surname or draft.name.split()[-1].rstrip(","),
        "noun": noun,
        "noun_cap": noun[:1].upper() + noun[1:],
        "noun2": noun2,
        "company": draft.company or "",
        "regulator": regulator,
        "other": draft.other or "",
        "other_surname": (draft.other or "").split()[-1] if draft.other else "",
        "relation": draft.relation or "",
    }


def render_template(draft, rng: random.Random) -> tuple[str, str]:
    headline_t, body_t = rng.choice(TEMPLATES[template_key(draft)])
    f = template_fields(draft)
    return headline_t.format(**f), body_t.format(**f)


# ----------------------------------------------------------------------------- validator
#
# LLM prose may only restate the fact sheet (the template article). The checks:
#   1. the identity clause ("Name, 50, of Gdansk, Poland,") appears verbatim exactly once, so
#      every identifier is attached to the right person and stated once;
#   2. outside that clause: no digit, place, nationality, age wording, time wording, title or
#      gendered pronoun;
#   3. ALLOWLIST: every other word is a word of the fact sheet or of GENERIC_VOCAB (compared
#      by stem). GENERIC_VOCAB has no event, outcome, role, age, time, gender or place words,
#      so those can only come from the fact sheet;
#   4. the event, offences, other party, matter link and role are all present; for a victim,
#      witness or associate, no sentence pairs the person with an action verb unless the other
#      party is named in that sentence; a partial resolution keeps the remaining charge open.

GENERIC_VOCAB: frozenset[str] = frozenset(
    """a an the of in on at to for with by from into about over under after before during while
as than that this these those which who whom whose what when where why how and or but nor so
yet if because although though also too not no only just very more most less such same other
another any each both either all some several many much is are was were be been being has have
had having do does did will would should can could may might must said says say told tell tells
added adds stated states confirmed confirms declined declines responded respond responds
commented comment comments according expected expects described describes made make makes
named names noted notes reported report reports statement statements spokesperson
representative representatives lawyer lawyers attorney attorneys counsel court courts hearing
case cases matter matters company companies firm firms business businesses local official
officials authorities authority office offices news newspaper details detail further
information public publicly document documents filed comment request requests contacted reached
available immediately role part connection link links linked involvement involving involved
people person individual concerning regarding related relating following relation relations
issue issues question questions response there here their they them it its itself one ones
currently still yet already also however meanwhile instead s""".split()
)

_TIME_WORDS = frozenset(
    """year years month months week weeks day days ago yesterday today tomorrow tonight recently
decade decades century monday tuesday wednesday thursday friday saturday sunday morning evening
afternoon night""".split()
) | frozenset(m.lower() for m in gazetteer.MONTHS)
_AGE_DESCRIPTORS = frozenset(
    """teens twenties thirties forties fifties sixties seventies eighties nineties elderly
pensioner pensioners retired retiree middle aged young younger youngest older oldest veteran
octogenarian septuagenarian sexagenarian nonagenarian quinquagenarian youth juvenile""".split()
)
_GENDER_WORDS = frozenset(
    "he she his her hers him himself herself mr mrs ms miss sir madam".split()
)
_ACTION_STEMS = (
    "charg",
    "convic",
    "guilty",
    "fined",
    "accus",
    "suspec",
    "invest",
    "arrest",
    "prosecuted",
    "sentenc",
)
_OPEN_PHRASES = (
    "remains",
    "remain",
    "still faces",
    "still face",
    "pending",
    "outstanding",
    "stands",
    "go to trial",
    "goes to trial",
    "proceed to trial",
    "will be tried",
)

_EVENT_WORDS: dict[str, tuple[str, ...]] = {
    "charge": ("charged", "charge"),
    "conviction": ("convicted", "guilty"),
    "regulatory_sanction": ("fined", "sanction", "penalty", "penalised", "penalized"),
    "investigation": ("investigation", "investigating", "investigators"),
    "lawsuit": ("sued", "lawsuit", "civil claim", "civil suit", "claim"),
    "acquittal": ("acquitted", "acquittal"),
    "dismissal": ("dismissed", "dismissal"),
    "charges_dropped": ("dropped", "withdrew", "withdrawn"),
    "positive_coverage": (),
}
_ROLE_WORDS: dict[str, tuple[str, ...]] = {
    "victim": ("victim",),
    "witness": ("witness", "testif", "gave evidence", "give evidence"),
}


def _norm(text: str) -> str:
    return strip_diacritics(text).casefold()


def _has(text: str, phrase: str) -> bool:
    """Whole-word (or whole-phrase) match, case- and diacritic-insensitive."""
    return re.search(rf"(?<!\w){re.escape(_norm(phrase))}(?!\w)", _norm(text)) is not None


def _has_stem(text: str, stem: str) -> bool:
    """Word-start match, so 'victim' also matches 'victims'."""
    return re.search(rf"(?<!\w){re.escape(_norm(stem))}", _norm(text)) is not None


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z]+", _norm(text))


def _stem(word: str) -> str:
    return word[:6] if len(word) >= 7 else word


def _customer_name_forms(customer_name: str) -> set[str]:
    """Every spelling of every token of the customer's name (diacritics stripped, lower)."""
    out: set[str] = set()
    for t in tokens(customer_name):
        out.add(t)
        for group in VARIANT_GROUPS:
            if t in group:
                out.update(group)
    return out


def _every_place() -> frozenset[str]:
    pool = {r.country for r in pools.REGIONS} | {r.demonym for r in pools.REGIONS}
    pool |= {c for r in pools.REGIONS for c in r.cities}
    return gazetteer.COUNTRIES | gazetteer.DEMONYMS | gazetteer.WORLD_CITIES | frozenset(pool)


_SUBJECT = "SUBJECTCLAUSE"


def check_article(
    evidence: dict, draft, customer_name: str, fact_sheet: str | None = None
) -> list[str]:
    """Prose validator. [] means the text states exactly the labeled facts.

    ``fact_sheet`` is the text whose words the article may use; by default the template text
    for this draft (which itself passes trivially).
    """
    headline, body = evidence["headline"], evidence["body"]
    text = f"{headline}\n{body}"
    problems: list[str] = []
    if fact_sheet is None:
        fact_sheet = " ".join(render_template(draft, random.Random(0)))
        fact_sheet += " " + " ".join(f"{h} {b}" for h, b in TEMPLATES[template_key(draft)])

    # 1. Name in the headline; identity clause verbatim, exactly once, in the body.
    if draft.name not in headline:
        problems.append(f"the headline must contain the name {draft.name!r} exactly")
    clause = _clause_end(identity_clause(draft.name, draft.stated))
    n_clause = body.count(clause)
    if n_clause != 1:
        problems.append(
            f"the phrase {clause!r} must appear exactly once in the body (found {n_clause})"
        )
    rest = headline + "\n" + body.replace(clause, f" {_SUBJECT} ", 1)
    if draft.name not in body:
        problems.append(f"name {draft.name!r} missing from the body")

    # 2. Nothing identifying outside the clause.
    for number in sorted(set(re.findall(r"\d+", rest))):
        problems.append(f"no numbers are allowed outside the identity phrase (found {number})")
    for place in sorted(_every_place()):
        if _has(rest, place):
            problems.append(f"place or nationality not allowed here: {place!r}")
    words = _words(rest)
    for w in sorted(set(words)):
        if w in gazetteer.AGE_WORDS or w in _AGE_DESCRIPTORS:
            problems.append(f"no age wording allowed: {w!r}")
        elif w in _TIME_WORDS:
            problems.append(f"no time or date wording allowed: {w!r}")
        elif w in _GENDER_WORDS:
            problems.append(f"no gendered pronouns or titles allowed: {w!r}")
    if _has(rest, "born") or _has(rest, "native") or _has(rest, "hails"):
        problems.append("no birth or origin wording allowed outside the identity phrase")

    # 3. Allowlist: fact-sheet words + generic vocabulary, compared by stem.
    allowed = {_stem(w) for w in _words(fact_sheet)} | {_stem(w) for w in GENERIC_VOCAB}
    allowed |= {_stem(w) for w in _words(draft.other or "")} | {_stem(_SUBJECT.lower())}
    flagged = set(_AGE_DESCRIPTORS | _TIME_WORDS | _GENDER_WORDS | gazetteer.AGE_WORDS)
    unknown = sorted({w for w in words if _stem(w) not in allowed and w not in flagged})
    if unknown:
        problems.append(f"words not in the fact sheet or the allowed vocabulary: {unknown[:12]}")

    # Other forms of the customer's name (variants, full name when partial, other order).
    used = set(tokens(draft.name))
    other_names = set(tokens(draft.other or "")) if draft.other else set()
    for form in sorted(_customer_name_forms(customer_name) - used - other_names):
        if len(form) > 1 and _has(text, form):
            problems.append(f"another spelling of the person's name: {form!r}")
    if draft.name != customer_name and customer_name in text:
        problems.append("the name appears in a different form from the one given")

    # 4. Event, offences, other party, matter link, role.
    ev_words = _EVENT_WORDS.get(draft.event, ())
    if ev_words and not any(_has_stem(text, w) for w in ev_words):
        problems.append(f"the event must be stated (one of {list(ev_words)})")
    offenses = draft.offenses or ((draft.offense,) if draft.offense else ())
    for o in offenses:
        if o and not _has(text, NOUN[o]):
            problems.append(f"the phrase {NOUN[o]!r} is missing")
    if draft.role in _ROLE_WORDS and not any(_has_stem(text, w) for w in _ROLE_WORDS[draft.role]):
        problems.append(f"the article must say the person is a {draft.role}")
    if draft.role in ("victim", "witness", "associate") and draft.other and draft.other not in text:
        problems.append(f"the other person {draft.other!r} must be named")
    if draft.link_required and draft.company not in text:
        problems.append(f"the phrase {draft.company!r} is missing")
    if draft.role == "associate" and draft.other_kind == "company" and draft.company not in text:
        problems.append(f"the company {draft.company!r} must be named")
    if (
        draft.role == "associate"
        and draft.other_kind == "relative"
        and not _has(text, draft.relation)
    ):
        problems.append(f"the word {draft.relation!r} is missing")
    if draft.role in ("victim", "witness", "associate"):
        others = [
            x for x in (draft.other, draft.company if draft.other_kind == "company" else None) if x
        ]
        refs = [_SUBJECT, draft.name, draft.surname or draft.name.split()[-1]]
        for sentence in re.split(r"(?<=[.!?])\s+|\n", rest):
            mentions = any(r and r in sentence for r in refs)
            action = any(_has_stem(sentence, a) for a in _ACTION_STEMS)
            if mentions and action and not any(o in sentence for o in others):
                problems.append(
                    "a sentence links the person to the action without naming who faces it: "
                    f"{sentence.strip()[:80]!r}"
                )
    if draft.event in ("acquittal", "dismissal", "charges_dropped") and not draft.resolves_all:
        remaining = NOUN.get(draft.remaining_offense or "", "")
        sentences = re.split(r"(?<=[.!?])\s+", text)
        if not any(
            _has(s, remaining) and any(_has_stem(s, p) for p in _OPEN_PHRASES) for s in sentences
        ):
            problems.append(f"a sentence must say the {remaining} charge remains open")
        if re.search(
            r"\b(all|both|every)\s+(of\s+)?(the\s+)?(remaining\s+)?(charges?|counts?)\b",
            _norm(text),
        ):
            problems.append("must not say that all or both charges were resolved")
    if draft.offense == "consumer_protection" and not _has(text, "consumer"):
        problems.append("the article must say it is a consumer protection matter")
    return problems


# ----------------------------------------------------------------------------- LLM context
#
# Design (review round 2): the LLM does NOT paraphrase the fact sentences. A token-level
# validator cannot secure free paraphrase (the round-2 red team got 662/750 label-changing
# rewrites past an allowlist validator, while 43% of honest rewrites were rejected). Instead
# the template headline and fact sentences are kept verbatim and the LLM writes 1-3 neutral
# background sentences around them, using ONLY NEUTRAL_VOCAB. That vocabulary has no names,
# places, numbers, time words, or event / outcome / role / legal / truth words, so the added
# sentences cannot state or change a fact about anyone: label/text agreement holds by
# construction.

NEUTRAL_VOCAB: frozenset[str] = frozenset(
    """a an the of in on to for with about as and or but so also not yet still more further
this that these it its they their there which is are was were be been being has have had will
would can could may might should newspaper news desk story stories report reports reporting
reporter reporters readers reader edition website online print contact contacted contacting
information details detail update updates updated publish published publishing available
become becomes follow follows following followed coverage attention interest interested drawn
draws local community business businesses owners public members people several many some other
others asked ask asks asking request requests requested comment comments commented response
responses statement statements matter matters case cases item items piece continue continues
continued developments development time further any no one none known known clear""".split()
) - frozenset(
    {
        "clear",
        "still",
        "continue",
        "continues",
        "continued",
        "development",
        "developments",
        "known",
        "none",
        # Negation, or pointing at people, could suggest who the story is (not) about:
        # "There is no case.", "They are not the people in this story."
        "no",
        "not",
        "there",
        "other",
        "others",
        "one",
        "people",
        "members",
    }
)  # could hint at a matter's status

CONTEXT_MAX_WORDS = 60
CONTEXT_MIN_WORDS = 8


def split_sentences(body: str) -> list[str]:
    """Template sentences; an initial such as 'T. Wrenley' is not a sentence end."""
    return re.split(r"(?<=[a-z0-9)][.])\s+(?=[A-Z])", body.strip())


def assemble(template_body: str, parts: dict) -> str:
    """Body = before + first fact sentence + middle + remaining fact sentences + after."""
    sentences = split_sentences(template_body)
    pieces = [
        parts.get("before", ""),
        sentences[0],
        parts.get("middle", ""),
        *sentences[1:],
        parts.get("after", ""),
    ]
    return " ".join(p.strip() for p in pieces if p and p.strip())


def check_context(parts: dict) -> list[str]:
    """Validate the LLM's added sentences: neutral vocabulary only, sensible length."""
    problems: list[str] = []
    texts = [str(parts.get(k, "") or "") for k in ("before", "middle", "after")]
    joined = " ".join(t for t in texts if t.strip())
    if re.search(r"\d", joined):
        problems.append("no numbers are allowed")
    words = re.findall(r"[^\W\d_]+", joined.lower())
    if len(words) < CONTEXT_MIN_WORDS:
        problems.append(f"write at least {CONTEXT_MIN_WORDS} words in total")
    if len(words) > CONTEXT_MAX_WORDS:
        problems.append(f"write at most {CONTEXT_MAX_WORDS} words in total")
    unknown = sorted({w for w in words if w not in NEUTRAL_VOCAB})
    if unknown:
        problems.append(f"these words are not in the allowed list: {unknown[:15]}")
    for t in texts:
        if t.strip() and not re.search(r"[.!?]$", t.strip()):
            problems.append("each part must be complete sentences ending with a full stop")
            break
    return problems
