"""The owner's hand-check of 60 cases (FR-1, V-4, FM-1): selection, sheet and readable view.

Selection is stratified and deterministic: first cover every factor level at least
``MIN_PER_LEVEL`` times (greedy, most-needed level first), then fill to n keeping the
ESCALATE/CLEAR split close to the dataset's. The sheet has the §5.4 columns
(case_id, decision_truth, agree, comment); the view shows what a contestant sees plus the
truth, so the owner can judge each label against the SOP.
"""

from __future__ import annotations

import csv
import random
from collections import Counter
from pathlib import Path

from bench.gen.build import FACTOR_LEVELS

MIN_PER_LEVEL = 3


def select(cases: list[dict], n: int = 60, seed: int = 20261214) -> list[dict]:
    rng = random.Random(seed)
    pool = sorted(cases, key=lambda c: c["case_id"])
    rng.shuffle(pool)
    chosen: list[dict] = []
    have: Counter = Counter()

    def need(c: dict) -> int:
        return sum(max(0, MIN_PER_LEVEL - have[kv]) for kv in c["factors"].items())

    while len(chosen) < n:
        remaining = [c for c in pool if c not in chosen]
        best = max(remaining, key=need)
        if need(best) == 0:
            break
        chosen.append(best)
        have.update(best["factors"].items())

    share = sum(c["truth"]["decision"] == "ESCALATE" for c in cases) / len(cases)
    for c in pool:
        if len(chosen) >= n:
            break
        if c in chosen:
            continue
        esc_now = sum(x["truth"]["decision"] == "ESCALATE" for x in chosen)
        want_esc = esc_now < share * (len(chosen) + 1)
        if (c["truth"]["decision"] == "ESCALATE") == want_esc:
            chosen.append(c)
    for c in pool:  # top up if the decision filter left gaps
        if len(chosen) >= n:
            break
        if c not in chosen:
            chosen.append(c)
    return sorted(chosen, key=lambda c: c["case_id"])


def coverage(chosen: list[dict]) -> dict[tuple[str, str], int]:
    have = Counter(kv for c in chosen for kv in c["factors"].items())
    return {(k, v): have[(k, v)] for k, vs in FACTOR_LEVELS.items() for v in vs}


class FilledSheetError(ValueError):
    """The sheet already holds the owner's answers and the selection no longer matches it."""


def write_sheet(chosen: list[dict], path: Path) -> bool:
    """Write a blank sheet. A sheet that already holds answers (any agree or comment) is never
    overwritten: if its case IDs and decisions equal the selection it is kept as is (returns
    False); otherwise FilledSheetError, so a changed truth is rechecked deliberately (V-4)."""
    if path.exists():
        with open(path, encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        if any((r.get("agree") or "").strip() or (r.get("comment") or "").strip() for r in rows):
            have = [(r["case_id"], r["decision_truth"]) for r in rows]
            want = [(c["case_id"], c["truth"]["decision"]) for c in chosen]
            if have == want:
                return False
            raise FilledSheetError(
                f"{path} holds the owner's answers but its case IDs or decisions differ from "
                "the current selection; move it aside deliberately before regenerating"
            )
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["case_id", "decision_truth", "agree", "comment"])
        for c in chosen:
            w.writerow([c["case_id"], c["truth"]["decision"], "", ""])
    return True


def render_view(chosen: list[dict], source: str) -> str:
    """Markdown the owner can read top to bottom; truth sits below each case's evidence."""
    out = [
        "# Hand-check: 60 cases (V-4)\n",
        f"Source: `{source}`. For each case, read the evidence as an analyst applying "
        "`data/sop_v1.md`, decide yourself, then compare with **Truth**. Record `agree` (y/n) "
        "and a comment in `labels/cases_handcheck_60.csv`. Any disagreement means a labeler fix, "
        "a rebuild, and a recheck (V-4).\n",
        "SOP reminders (r6): identity per article (NO_MATCH first: age in completed years at "
        "publication > 1 year off, or birth years > 1 apart, or another nationality/residence "
        "country; MATCH needs a matching, variant or reordered name plus an age/DOB/birth year and "
        "a country; otherwise INSUFFICIENT). Risk relevance needs (a) the named person themselves "
        "charged/convicted/sanctioned/investigated for a predicate offence, (b) published <= 6 "
        "years before review, (c) no later article ending that same matter (a partial resolution "
        "keeps it relevant). An article reporting an acquittal, dismissal or dropped charges is "
        "not risk-relevant itself unless it also reports charges that remain open. ESCALATE if "
        "any MATCH or INSUFFICIENT article is risk-relevant.\n",
    ]
    for i, c in enumerate(chosen, start=1):
        cu, al = c["customer"], c["alert"]
        out.append(f"---\n\n## {i}. {c['case_id']} (review date {c['review_date']})\n")
        out.append(
            f"**Customer:** {cu['full_name']}, born {cu['dob']}, {cu['nationality']}, lives in "
            f"{cu['residence_city']}, {cu['residence_country']} ({cu['occupation']}). "
            f"**Alert:** matched name {al['matched_name']}, score {al['match_score']}.\n"
        )
        for e in c["evidence"]:
            out.append(
                f"**{e['evidence_id']}** ({e['published_date']}, {e['source']}): "
                f"*{e['headline']}*  \n{e['body']}\n"
            )
        t = c["truth"]
        arts = "; ".join(
            f"{a['evidence_id']} {a['identity']}, "
            f"{'risk-relevant' if a['risk_relevant'] else 'not relevant'}"
            for a in t["articles"]
        )
        out.append(f"<details><summary><b>Truth: {t['decision']}</b> ({arts})</summary>\n")
        out.append(f"Rationale: {t['rationale']}\n")
        f = ", ".join(f"{k}={v}" for k, v in c["factors"].items())
        out.append(f"Factors: {f}. Prose: {c['generator']['prose_model']}.\n\n</details>\n")
    return "\n".join(out).rstrip("\n") + "\n"
