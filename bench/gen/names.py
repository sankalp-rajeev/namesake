"""Name normalisation and the name-relation test used by SOP step 1 (PRD §5.5, r5).

Spelling and transliteration variants, and the same name in a different order (surname
first), count as the same name; "surname plus first initial only" is a partial name. Variant knowledge is an explicit, closed table so the
labeler stays a pure, auditable function.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Literal

NameRelation = Literal["exact", "variant", "reordered", "partial", "different"]

# Each tuple is one equivalence class of spellings (already lower-case, ASCII).
# Diacritics are stripped before lookup, so e.g. "Lúcia" == "Lucia" needs no entry.
VARIANT_GROUPS: tuple[tuple[str, ...], ...] = (
    ("mohammed", "muhammad", "mohamed", "mohammad", "muhammed"),
    ("aleksandr", "alexander", "aleksander", "alexandr"),
    ("viktor", "victor"),
    ("sergei", "sergey", "serguei"),
    ("dmitri", "dmitry", "dmitriy"),
    ("yusuf", "youssef", "yousef", "yusef"),
    ("andrei", "andrey", "andrej"),
    ("yuri", "yury", "iouri"),
    ("tatiana", "tatyana", "tatjana"),
    ("natalia", "natalya", "nataliya"),
    ("hussein", "husain", "hussain", "husayn"),
    ("ahmed", "ahmad"),
    ("aleksei", "alexei", "alexey"),
    ("oleksiy", "olexiy"),
    ("ekaterina", "yekaterina"),
    ("fatima", "fatimah"),
    ("layla", "leila", "laila"),
    ("ayesha", "aisha", "aysha"),
    ("jurgen", "juergen"),
    ("gunter", "guenter"),
    ("jorg", "joerg"),
    ("muller", "mueller"),
    ("schroder", "schroeder"),
    ("chaudhry", "choudhury", "chaudhary"),
    ("kuznetsov", "kouznetsov"),
)

_CANON: dict[str, str] = {}
for _group in VARIANT_GROUPS:
    for _spelling in _group:
        if _spelling in _CANON:
            raise RuntimeError(f"spelling {_spelling!r} appears in two variant groups")
        _CANON[_spelling] = _group[0]

_INITIAL = re.compile(r"^[a-z]\.?$")


# Letters NFKD does not decompose, folded to their usual ASCII spelling before stripping.
_FOLD = str.maketrans(
    {
        "ł": "l",
        "Ł": "L",
        "ø": "o",
        "Ø": "O",
        "đ": "d",
        "Đ": "D",
        "æ": "ae",
        "Æ": "AE",
        "ß": "ss",
        "œ": "oe",
        "Œ": "OE",
        "ı": "i",
    }
)


def strip_diacritics(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.translate(_FOLD))
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def tokens(name: str) -> list[str]:
    """Lower-case ASCII tokens; hyphens split tokens; other punctuation except '.' dropped."""
    text = strip_diacritics(name).casefold().replace("-", " ")
    text = re.sub(r"[^a-z. ]", "", text)
    return [t for t in text.split() if t]


def canonical(token: str) -> str:
    return _CANON.get(token.rstrip("."), token.rstrip("."))


def name_relation(customer_name: str, article_name: str) -> NameRelation:
    """How the name printed in an article relates to the customer's full name."""
    cust = tokens(customer_name)
    art = tokens(article_name)
    if not cust or not art:
        raise ValueError("empty name")
    if art == cust:
        return "exact"

    def same(a: list[str], c: list[str]) -> bool:
        return len(a) == len(c) and all(
            canonical(x) == canonical(y) for x, y in zip(a, c, strict=True)
        )

    if same(art, cust):
        return "variant"
    # r5: "the same name in a different order (surname first)" counts as the same name.
    if len(cust) >= 2 and same(art, [cust[-1], *cust[:-1]]):
        return "reordered"
    # Partial: surname plus first initial only, in either order ("T. Wrenley", "Wrenley, T.").
    if len(art) == 2 and len(cust) >= 2:
        for initial, surname in ((art[0], art[1]), (art[1], art[0])):
            if (
                _INITIAL.match(initial)
                and initial[0] == cust[0][0]
                and canonical(surname) == canonical(cust[-1])
            ):
                return "partial"
    return "different"
