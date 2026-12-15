"""The write-up number check: guards against numbers in the write-up that the report does
not support.

Every number in docs/writeup.md must appear in report/writeup_numbers.md or
report/results.md, both generated from report/results.json, or in the short reviewed
allow-list ``[writeup] extra_numbers`` in config/publish.toml (e.g. KYBench's citation year).

What is checked, and how:
- Numbers are compared by value and, when the write-up marks a unit, by unit: "88.6%" needs
  an allowed percentage, "$9.21" an allowed dollar amount; a bare "88.6" may match either.
- A number written with an explicit sign ("+2.0", "−2.0") must match that signed value; an
  unsigned one may match the magnitude ("2.0 points lower" for "−2.0 pp").
- Both ends of a range ("65.3-82.7%", "65.3–82.7%") and both sides of a ratio ("30/30") are
  checked. Unit suffixes are read through ("450ms", "7.9x", "4th"); "k", "M" and "B" are
  reported as ambiguous ("$13k" — write the number out).
- Not numbers: identifiers glued to letters (GPT-4, ISO-8601, v2, p50, gemini-3.8-flash).

Not checked: URLs, fenced code, inline code that is more than a bare number (so `--n 300`
is code but `71.4%` in backticks is checked), calendar dates ("14 December 2026",
"April 2026", "2026-12-14"), and the last "References" or "Sources" section (named exactly
that, optionally numbered or bold) up to the next heading of the same or higher level, so
citations can live there but results cannot hide there.

Units: "%", "percent" and "per cent" mark a percentage; "pp", "points" and "percentage
points" a percentage-point difference; "$" a dollar amount. The first end of a range takes
the unit of the second ("46.7–100.0%"). An allowed value only matches a write-up number of
the same unit, or a write-up number written without a unit.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

_NUM = re.compile(
    r"(?P<sign>[-−+])?(?P<cur>\$)?(?P<int>\d{1,3}(?:,\d{3})++(?!\d)|\d++)(?P<frac>\.\d++)?+"
    r"(?P<pct>%)?"
)
_SUFFIX = re.compile(r"[A-Za-z]+")
_AMBIGUOUS = {"k", "K", "M", "B", "bn"}
_URL = re.compile(r"https?://\S+|\]\([^)]*\)")
_CODE = re.compile(r"`([^`]*)`")
_BARE_NUMBER = re.compile(r"\s*[-−+]?\$?[\d.,]+%?\s*")
_FENCE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
_HEADING = re.compile(r"^(#{1,6})\s+.*$", re.MULTILINE)
_REFS = re.compile(
    r"^#{1,6}\s*(?:\*\*)?\s*(?:\d+\.?\s+)?(?:references|sources)\s*(?:\*\*)?\s*:?\s*$",
    re.IGNORECASE,
)
_MONTHS = (
    "January|February|March|April|May|June|July|August|September|October|November|December|"
    "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"
)
_DATE = re.compile(
    rf"\b(?:\d{{1,2}}\s+(?:{_MONTHS})\.?,?\s+\d{{4}}"  # 14 December 2026
    rf"|(?:{_MONTHS})\.?\s+\d{{1,2}},\s+\d{{4}}"  # December 14, 2026
    rf"|(?:{_MONTHS})\.?\s+\d{{4}}"  # April 2026
    r"|\d{4}-\d{2}-\d{2})\b"  # 2026-12-14
)
_UNIT_AFTER = re.compile(
    r"\s?(?P<u>%|percent\b|per\s+cent\b|pp\b|percentage\s+points?\b|points?\b)",
    re.IGNORECASE,
)
_RANGE_SEP = re.compile(r"\s*(?:-|–|—|to)\s*")


def _blank_keep_lines(m: re.Match) -> str:
    return "\n" * m.group(0).count("\n")


def _strip(text: str) -> str:
    text = _FENCE.sub(_blank_keep_lines, text)
    headings = list(_HEADING.finditer(text))
    refs = [i for i, h in enumerate(headings) if _REFS.match(h.group(0))]
    if refs:  # the last References/Sources section, subsections included
        i = refs[-1]
        level = len(headings[i].group(1))
        end = next((h.start() for h in headings[i + 1 :] if len(h.group(1)) <= level), len(text))
        start = headings[i].start()
        text = text[:start] + "\n" * text[start:end].count("\n") + text[end:]
    text = _DATE.sub(lambda m: " " * len(m.group(0)), text)
    text = _URL.sub(" ", text)
    return _CODE.sub(lambda m: m.group(0) if _BARE_NUMBER.fullmatch(m.group(1)) else " ", text)


def _unit(m: re.Match, text: str) -> str:
    if m.group("pct"):
        return "%"
    if m.group("cur"):
        return "$"
    after = _UNIT_AFTER.match(text, m.end())
    if after:
        u = after.group("u").lower()
        return "%" if u.startswith("per") or u == "%" else "pp"
    return ""


def numbers_in(text: str, *, strip: bool = True) -> list[tuple[str, Decimal, str, bool]]:
    """(as written, value, unit '%'|'$'|'', explicitly signed) for each number token.

    A token whose value is ambiguous ("13k") is returned with value None.
    """
    if strip:
        text = _strip(text)
    out = []
    for m in _NUM.finditer(text):
        start = m.start()
        sign = m.group("sign")
        before = text[start - 1] if start > 0 else ""
        if sign == "-" and before.isdigit():
            # "88.6-97.3": the hyphen after a digit is a range separator, not a minus sign
            start += 1
            sign = None
            before = "-"
        if before and (before.isalnum() or before == "."):
            continue  # part of an identifier: p50, v1, 3.8 inside a version string
        if before == "_" and start >= 2 and text[start - 2].isalnum():
            continue  # gemini_4 (but _71.4%_ is emphasis, and is checked)
        if before in "-/":
            prev = text[start - 2] if start >= 2 else ""
            if prev and (prev.isalpha() or prev == "_"):
                continue  # GPT-4, ISO-8601, gemini-3.8, config/run
        raw = text[start : m.end()]
        try:
            v = Decimal(m.group("int").replace(",", "") + (m.group("frac") or ""))
        except InvalidOperation:
            continue
        if sign in ("-", "−"):
            v = -v
        suffix = _SUFFIX.match(text, m.end())
        if suffix and suffix.group(0) in _AMBIGUOUS:
            out.append((raw + suffix.group(0), None, _unit(m, text), bool(sign), m.end()))
            continue
        out.append((raw, v, _unit(m, text), bool(sign), m.end()))
    # the first end of a range takes the unit of the second: "46.7–100.0%"
    for i in range(len(out) - 1):
        raw, v, unit, signed, end = out[i]
        nxt = out[i + 1]
        gap_start = text.find(nxt[0], end)
        if not unit and nxt[2] and gap_start >= 0 and _RANGE_SEP.fullmatch(text[end:gap_start]):
            out[i] = (raw, v, nxt[2], signed, end)
    return [t[:4] for t in out]


def _allowed_text(results_md: str) -> str:
    """results.md minus text whose numbers are not results: headings, table header rows
    and the Inputs section (paths, sha prefixes)."""
    lines = results_md.splitlines()
    keep = []
    skip_section = False
    for i, line in enumerate(lines):
        if line.startswith("#"):
            skip_section = line.strip().lower() in ("## inputs",)
            continue
        if skip_section:
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if line.startswith("|") and re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", nxt.strip()):
            continue  # a table header row
        keep.append(line)
    return "\n".join(keep)


class Allowed:
    def __init__(self, *sources: str, extra: tuple[str, ...] = ()):
        self.signed: set[tuple[Decimal, str]] = set()
        self.magnitude: set[tuple[Decimal, str]] = set()
        self.raw = {e.strip() for e in extra}  # reviewed allow-list, matched as written too
        for text in (*sources, " ".join(extra)):
            for _, v, unit, _ in numbers_in(text, strip=False):
                if v is None:
                    continue
                for u in {unit, ""}:  # an allowed "74.3%" also allows a bare "74.3"
                    self.signed.add((v.normalize(), u))
                    self.magnitude.add((abs(v).normalize(), u))

    def ok(self, v: Decimal | None, unit: str, signed: bool, raw: str = "") -> bool:
        if raw.strip() in self.raw:
            return True
        if v is None:
            return False
        key = (v.normalize(), unit)
        if signed:
            return key in self.signed
        return key in self.signed or (abs(v).normalize(), unit) in self.magnitude


def check_writeup(
    writeup: str, writeup_numbers: str, results_md: str = "", extra: tuple[str, ...] = ()
) -> list[str]:
    """Numbers in the write-up that are not allowed (empty = pass)."""
    allowed = Allowed(writeup_numbers, _allowed_text(results_md), extra=extra)
    bad = []
    for lineno, line in enumerate(_strip(writeup).splitlines(), 1):
        for raw, v, unit, signed in numbers_in(line, strip=False):
            if allowed.ok(v, unit, signed, raw):
                continue
            if v is None:
                bad.append(f"line {lineno}: {raw.strip()} (ambiguous: write the number out)")
            else:
                bad.append(f"line {lineno}: {raw.strip()}")
    return bad
