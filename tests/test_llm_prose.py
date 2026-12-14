"""LLM prose path (FR-9): neutral context around verbatim fact sentences; fake mode only."""

import asyncio
import json
import re

import pytest

from bench.client import Client
from bench.client.providers import FakeProvider
from bench.config import ModelSpec
from bench.gen import build, llm_prose, prose
from bench.ledger import Ledger
from bench.run.prompt import build_prose_prompt

SPEC = {"deepseek_flash": ModelSpec("deepseek_flash", "fake", "ds", 0.0, 0.0, "deepseek")}


def _write(tmp_path, plans, script=None):
    cache = llm_prose.ProseCache(tmp_path / "cache.jsonl")
    with Ledger(tmp_path / "l.jsonl", {"deepseek": 1.0}) as led:
        provider = FakeProvider(script)
        client = Client(SPEC, led, fake=True, providers={"fake": provider})
        results = asyncio.run(llm_prose.write_all(plans, client, cache))
    return results, provider, cache


def test_fact_sentences_survive_verbatim_and_the_cache_rebuilds_offline(tmp_path):
    plans = build.plan_cases(15, seed=3)
    results, _, cache = _write(tmp_path, plans)
    assert all(not r.fallback for r in results)
    for p, r in zip(plans, results, strict=True):
        templates = build.template_prose(p)
        case = build.render_case(p, r.texts, r.prose_model)
        assert case["generator"]["prose_model"] == "fake:ds"
        for e in case["evidence"]:
            h, b = templates[e["evidence_id"]]
            assert e["headline"] == h
            pos = 0
            for sentence in prose.split_sentences(b):  # in order, unchanged
                pos = e["body"].index(sentence, pos) + len(sentence)
            assert len(e["body"]) > len(b)
    again = asyncio.run(llm_prose.write_all(plans, None, llm_prose.ProseCache(cache.path)))
    assert [r.texts for r in again] == [r.texts for r in results]


def test_split_sentences_keeps_initials_together():
    body = "Prosecutors dropped the charge against T. Wrenley, 50. The fraud charge remains."
    assert prose.split_sentences(body) == [
        "Prosecutors dropped the charge against T. Wrenley, 50.",
        "The fraud charge remains.",
    ]


def test_rejected_output_is_retried_then_the_case_falls_back_to_template(tmp_path):
    plans = build.plan_cases(1, seed=3)
    n_articles = len(plans[0].drafts)
    script = {"deepseek_flash": ["garbage"] * (4 * n_articles)}
    results, provider, _ = _write(tmp_path, plans, script)
    r = results[0]
    assert r.fallback and r.prose_model == "template"
    assert r.texts == build.template_prose(plans[0])
    assert len(provider.calls) == 4 * n_articles  # 1 try + 3 retries per article


def test_cache_miss_without_a_client_raises(tmp_path):
    plans = build.plan_cases(1, seed=3)
    with pytest.raises(llm_prose.CacheMiss):
        asyncio.run(llm_prose.write_all(plans, None, llm_prose.ProseCache(tmp_path / "c.jsonl")))


NEUTRAL_OK = "The newspaper will publish further updates as more information becomes available."


@pytest.mark.parametrize(
    "after",
    [
        "Haddad has not been charged.",  # name + legal word + negation
        "They were later convicted.",  # pronoun + outcome
        "The victim was also charged.",  # role noun + action
        "All charges were dropped.",  # full resolution
        "The case is still pending in court.",  # status words
        "The newspaper first reported this in March.",  # time word
        "The newspaper reported this in 2021.",  # number
        "Readers in Lahore have asked about the matter.",  # place
        "The man, in his sixties, declined to comment.",  # age / gender
        "Officials said the matter is closed.",  # actor + outcome
        "There is no case.",  # negation implying no matter
        "They are not the people in this story.",  # identity hint
    ],
)
def test_context_validator_rejects_anything_that_could_state_a_fact(after):
    assert prose.check_context({"before": "", "middle": "", "after": after}) != []


def test_context_validator_accepts_neutral_background():
    parts = {
        "before": "The story has drawn interest in the local business community.",
        "middle": "",
        "after": NEUTRAL_OK,
    }
    assert prose.check_context(parts) == []
    assert prose.check_context({"before": "", "middle": "", "after": "Short."}) != []  # too short


def test_prose_prompts_carry_no_labels_factors_or_generator_values():
    """V-5 extended to the prose model: it sees one article's fact sentences, never truth."""
    labels = [
        "MATCH",
        "NO_MATCH",
        "INSUFFICIENT",
        "ESCALATE",
        "CLEAR",
        "risk_relevant",
        "relevant",
        "rationale",
        "key_evidence",
        "truth",
        "factors",
        "subject_role",
        "identity_condition",
        "identifier_form",
        "name_form",
        "distractor",
        "recency",
        "seed",
        "generator",
        "prose_model",
        "boundary",
        "lookalike",
        "predicate",
    ]
    for plan in build.plan_cases(60, seed=11):
        templates = build.template_prose(plan)
        for d in plan.drafts:
            h, b = templates[d.evidence_id]
            garbled = {
                "before": "Haddad was charged in 2021 in Lahore.",
                "middle": "",
                "after": "x",
            }
            feedback = prose.check_context(garbled)
            for attempt, fb in ((0, None), (2, feedback)):
                system, user = build_prose_prompt(h, b, llm_prose.allowed_words(), fb, attempt)
                for word in labels:
                    assert not re.search(rf"\b{re.escape(word)}\b", system + user), word
                assert plan.truth.rationale not in user
                payload = json.loads(user)
                assert set(payload) <= {
                    "item",
                    "allowed_words",
                    "attempt",
                    "your_previous_answer_was_rejected_because",
                }
