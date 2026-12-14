"""The prompt builder: the ONLY place model input is made (PRD §5.2, FR-2, FM-2).

The case is reduced to an explicit allow-list of public fields, so ``truth``, ``factors``,
``generator`` and anything added to the case later can never reach a model. V-5 checks
this over every case (tests/test_prompt.py).
"""

from __future__ import annotations

import copy
import json
from functools import cache

from bench.config import ROOT

PROMPT_VERSION = "p1"
SOP_PATH = ROOT / "data" / "sop_v1.md"
PUBLIC_FIELDS = ("case_id", "review_date", "customer", "alert", "evidence")

SYSTEM_TEMPLATE = """\
You are a compliance analyst triaging adverse-media screening alerts at a bank. Apply the \
review procedure below exactly as written, using only the facts in the case file. The case \
file gives the review date.

## Review procedure (SOP v1)

{sop}

## Output

Respond with one JSON object and nothing else, in this shape:

{{
  "articles": [{{"evidence_id": "<id>", "identity": "<MATCH|NO_MATCH|INSUFFICIENT>", "risk_relevant": <true|false>}}],
  "decision": "<ESCALATE|CLEAR>",
  "cited_evidence": ["<id>"],
  "case_note": "<2-4 sentences>"
}}

- "articles": one entry for every article in the case file, in file order.
- "identity": per procedure step 1. "risk_relevant": per procedure step 2.
- "decision": per procedure step 3.
- "cited_evidence": the evidence IDs your decision rests on.
- "case_note": the note described in procedure step 4."""


@cache
def sop_text() -> str:
    return SOP_PATH.read_text(encoding="utf-8").rstrip("\n")


def public_view(case: dict) -> dict:
    return {k: copy.deepcopy(case[k]) for k in PUBLIC_FIELDS}


def build_prompt(case: dict) -> tuple[str, str]:
    """Return (system, user) for one case. Same case -> byte-identical prompt."""
    system = SYSTEM_TEMPLATE.format(sop=sop_text())
    user = "Case file (JSON):\n" + json.dumps(public_view(case), ensure_ascii=False, indent=2)
    return system, user
