"""V-5: no truth, factor or generator information reaches a model (FM-2)."""

import copy
import json
import re

import pytest

from bench.config import ROOT
from bench.gen.build import generate
from bench.run.prompt import (
    ALERT_FIELDS,
    CUSTOMER_FIELDS,
    EVIDENCE_FIELDS,
    PUBLIC_FIELDS,
    build_prompt,
    sop_text,
)

# Keys that exist only in truth/factors/generator. The truth keys `articles`, `evidence_id`,
# `identity`, `risk_relevant` and `decision` are also part of the public response contract
# (§5.5 Model response) and the evidence objects, so they necessarily appear in every prompt;
# their *values* are checked through the canary test below instead.
PRIVATE_KEYS = [
    "truth",
    "factors",
    "generator",
    "key_evidence",
    "rationale",
    "name_form",
    "name_commonness",
    "identity_condition",
    "identifier_form",
    "subject_role",
    "offense",
    "recency",
    "resolution",
    "distractor",
    "seed",
    "generator_version",
    "prose_model",
]


@pytest.fixture(scope="module")
def cases_300():
    return [b.case for b in generate(300)]


def _sentences(rationale: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=\.)\s+", rationale) if len(s.strip()) > 20]


def test_no_private_keys_or_values_in_any_prompt(cases_300):
    hits = []
    for case in cases_300:
        system, user = build_prompt(case)
        text = f"{system}\n{user}"
        for key in PRIVATE_KEYS:
            if re.search(rf"\b{re.escape(key)}\b", text, flags=re.IGNORECASE):
                hits.append((case["case_id"], key))
        gen = case["generator"]
        for value in (str(gen["seed"]), gen["generator_version"], gen["prose_model"]):
            if value in text:
                hits.append((case["case_id"], f"generator value {value!r}"))
        if case["truth"]["rationale"] in text:
            hits.append((case["case_id"], "rationale"))
        for sentence in _sentences(case["truth"]["rationale"]):
            if sentence in text:
                hits.append((case["case_id"], f"rationale sentence {sentence[:40]!r}"))
    assert hits == [], f"{len(hits)} leaks, first: {hits[:5]}"


def test_canary_in_private_fields_never_reaches_prompt(cases_300):
    canary = "CANARY-7f3a9c"
    for case in cases_300[:50]:
        poisoned = copy.deepcopy(case)
        poisoned["truth"]["rationale"] = canary
        poisoned["truth"]["key_evidence"] = [canary]
        for a in poisoned["truth"]["articles"]:
            a["identity"] = canary
        poisoned["factors"] = {k: canary for k in poisoned["factors"]}
        poisoned["generator"]["prose_model"] = canary
        poisoned["some_future_field"] = canary  # allow-list, not deny-list
        poisoned["customer"]["future_field"] = canary  # ...at every nesting level
        poisoned["alert"]["expected_outcome"] = canary
        for e in poisoned["evidence"]:
            e["subject_check"] = canary
        system, user = build_prompt(poisoned)
        assert canary not in system + user


def test_prompt_case_keys_are_exactly_the_allow_lists(cases_300):
    for case in cases_300[:20]:
        _, user = build_prompt(case)
        payload = json.loads(user.split("\n", 1)[1])
        assert list(payload) == list(PUBLIC_FIELDS)
        assert list(payload["customer"]) == list(CUSTOMER_FIELDS)
        assert list(payload["alert"]) == list(ALERT_FIELDS)
        assert all(list(e) == list(EVIDENCE_FIELDS) for e in payload["evidence"])
        assert payload["evidence"] == case["evidence"]  # nothing dropped from the evidence


def test_prompt_is_identical_across_calls_and_contestants(cases_300):
    case = cases_300[0]
    assert build_prompt(case) == build_prompt(copy.deepcopy(case))


def test_system_prompt_contains_sop_verbatim(cases_300):
    system, _ = build_prompt(cases_300[0])
    assert sop_text() in system


def test_sop_file_is_verbatim_from_prd():
    prd = (ROOT / "docs" / "PRD.md").read_text(encoding="utf-8").splitlines()
    start = next(
        i for i, line in enumerate(prd) if line.startswith("1. **Identity, per article.**")
    )
    end = next(i for i, line in enumerate(prd) if line.startswith("4. **Note.**"))
    expected = "\n".join(prd[start : end + 1])
    assert (ROOT / "data" / "sop_v1.md").read_text(encoding="utf-8").rstrip("\n") == expected
