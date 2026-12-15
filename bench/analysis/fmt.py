"""How numbers are printed in report/results.md.

The write-up number check (`bench publish --check-writeup`) reuses these functions, so a
number in the write-up can be traced to a value in report/results.json through exactly one
formatting rule.
"""

from __future__ import annotations

NA = "n/a"
ZERO_WIDTH = "zero-width CI†"  # every resample gave the same value; see the report's Method


def _zero_width(d: dict) -> bool:
    return d.get("lo") is not None and d.get("lo") == d.get("hi")


def pct(x: float | None, digits: int = 1) -> str:
    return NA if x is None else f"{100 * x:.{digits}f}%"


def pct_ci(d: dict | None, digits: int = 1) -> str:
    """'87.3% (83.0–91.0%)' from an Est dict; CI omitted when undefined."""
    if not d or d.get("est") is None:
        return NA
    s = pct(d["est"], digits)
    if _zero_width(d):
        s += f" ({ZERO_WIDTH})"
    elif d.get("lo") is not None and d.get("hi") is not None:
        s += f" ({100 * d['lo']:.{digits}f}–{100 * d['hi']:.{digits}f}%)"
    return s


def cell(text: object) -> str:
    """Make a data-derived string safe inside a markdown table cell or alt text."""
    return str(text).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def pp(x: float | None, digits: int = 1) -> str:
    """Unsigned percentage points: '6.3 pp' (for an sd)."""
    return NA if x is None else f"{100 * x:.{digits}f} pp"


def _signed_pp(x: float, digits: int) -> str:
    """'+4.3', '−1.0'. A non-zero value that would round to 0 gets more digits (up to 3),
    so a printed bound never looks like 0 when the CI does exclude 0."""
    v = 100 * x
    for d in range(digits, max(digits, 3) + 1):
        r = round(v, d)
        if r != 0 or v == 0:
            return f"{r:+.{d}f}".replace("-", "−") if r != 0 else f"{0.0:+.{digits}f}"
    return "+<0.001" if v > 0 else "−<0.001"


def pp_ci(d: dict | None, digits: int = 1) -> str:
    """Signed percentage-point difference: '+4.3 pp (−1.0 to +9.7)'."""
    if not d or d.get("est") is None:
        return NA

    def sp(x: float) -> str:
        return _signed_pp(x, digits)

    s = f"{sp(d['est'])} pp"
    if _zero_width(d):
        s += f" ({ZERO_WIDTH})"
    elif d.get("lo") is not None and d.get("hi") is not None:
        s += f" ({sp(d['lo'])} to {sp(d['hi'])})"
    return s


def signed(x: float, digits: int = 2) -> str:
    """'0.71', '−0.09' (a true minus sign), never '-0.00'."""
    v = round(x, digits)
    if v == 0:
        v = 0.0
    return f"{v:.{digits}f}".replace("-", "−")


def num_ci(d: dict | None, digits: int = 2) -> str:
    """'0.71 (0.55–0.84)' for kappa; '0.39 (−0.09 to 0.79)' when a bound is negative."""
    if not d or d.get("est") is None:
        return NA
    s = signed(d["est"], digits)
    if d.get("lo") is not None and d.get("hi") is not None:
        lo, hi = signed(d["lo"], digits), signed(d["hi"], digits)
        s += f" ({lo} to {hi})" if "−" in lo + hi else f" ({lo}–{hi})"
    return s


def usd(x: float | None) -> str:
    if x is None:
        return NA
    if x == 0:
        return "$0.00"
    return f"${x:,.4f}" if abs(x) < 1 else f"${x:,.2f}"


def usd_ci(d: dict | None) -> str:
    if not d or d.get("est") is None:
        return NA
    s = usd(d["est"])
    if d.get("lo") is not None and d.get("hi") is not None:
        s += f" ({usd(d['lo'])}–{usd(d['hi'])})"
    return s


def seconds(ms: float | None) -> str:
    return NA if ms is None else f"{ms / 1000:.1f} s"


def count(x: int | None) -> str:
    return NA if x is None else f"{x:,}"


def tokens(x: float | None) -> str:
    return NA if x is None else f"{x:,.0f}"
