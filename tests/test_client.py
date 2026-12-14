"""Client: fake mode, FR-6 retries/backoff/timeout, FR-8 parsing, ledger accounting."""

import asyncio

import pytest

from bench.client import MAX_RETRIES, Client, parse_response
from bench.client.providers import FakeProvider
from bench.config import ModelSpec
from bench.ledger import Ledger
from bench.schema import RESPONSE_SCHEMA

SPEC = ModelSpec("m", "fake", "fake-1", 1.0, 1.0, "google", max_output_tokens=100)
USER = 'Case file (JSON):\n{"evidence": [{"evidence_id": "E1"}, {"evidence_id": "E2"}]}'


def make(tmp_path, script=None, timeout_s=120.0):
    sleeps: list[float] = []

    async def fake_sleep(s):
        sleeps.append(s)

    led = Ledger(tmp_path / "l.jsonl", {"google": 10.0})
    provider = FakeProvider(script, hang_s=5)
    client = Client(
        {"m": SPEC},
        led,
        fake=True,
        providers={"fake": provider},
        sleep=fake_sleep,
        timeout_s=timeout_s,
        jitter_seed=1,
    )
    return client, provider, led, sleeps


def run(coro):
    return asyncio.run(coro)


def test_fake_output_is_deterministic_and_schema_valid(tmp_path):
    client, _, led, _ = make(tmp_path)
    a = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    b = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    led.close()
    assert a.text == b.text and a.parsed == b.parsed
    assert a.parse_error is None and a.error is None
    assert [x["evidence_id"] for x in a.parsed["articles"]] == ["E1", "E2"]
    assert a.model_version == "fake:fake-1"


def test_transient_errors_retry_with_exponential_backoff_then_succeed(tmp_path):
    client, provider, led, sleeps = make(tmp_path, {"m": ["transient", "transient", "ok"]})
    comp = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    led.close()
    assert comp.error is None and comp.parsed is not None
    assert len(provider.calls) == 3
    assert len(sleeps) == 2
    assert 2.0 <= sleeps[0] < 3.0 and 4.0 <= sleeps[1] < 5.0  # base 2s, doubling, + jitter < 1s


def test_gives_up_after_four_retries_and_records_error_row(tmp_path):
    client, provider, led, sleeps = make(tmp_path, {"m": ["transient"] * 10})
    comp = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    led.close()
    assert len(provider.calls) == MAX_RETRIES + 1 == 5
    assert comp.error is not None and comp.parsed is None and comp.text is None
    assert comp.model_version == "fake-1"  # requested ID recorded even without a response
    assert len(sleeps) == 4


def test_permanent_error_is_not_retried(tmp_path):
    client, provider, led, _ = make(tmp_path, {"m": ["permanent"]})
    comp = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    led.close()
    assert len(provider.calls) == 1 and "400" in comp.error


def test_timeout_is_retried_and_charged_at_reservation(tmp_path):
    client, provider, led, _ = make(tmp_path, {"m": ["hang", "ok"]}, timeout_s=0.05)
    comp = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    spent = led.spent("google")
    led.close()
    assert comp.error is None and len(provider.calls) == 2
    assert spent > comp.input_tokens * 1e-6  # the timed-out attempt was charged conservatively


def test_garbage_output_is_a_parse_error_not_an_error(tmp_path):
    client, _, led, _ = make(tmp_path, {"m": ["garbage"]})
    comp = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    led.close()
    assert (
        comp.error is None and comp.parsed is None and comp.parse_error.startswith("invalid JSON")
    )


@pytest.mark.parametrize(
    "text,ok",
    [
        ('{"articles": [], "decision": "CLEAR", "cited_evidence": [], "case_note": "x"}', True),
        (
            '```json\n{"articles": [], "decision": "CLEAR", "cited_evidence": [], "case_note": "x"}\n```',
            False,  # strict JSON: a markdown fence is a parse error (FR-8)
        ),
        ('{"articles": [], "decision": "MAYBE", "cited_evidence": [], "case_note": "x"}', False),
        ('{"articles": [], "decision": "CLEAR", "cited_evidence": []}', False),
        (
            '{"articles": [], "decision": "CLEAR", "cited_evidence": [], "case_note": "x", "extra": 1}',
            False,
        ),
        ("   ", False),
        ('Sure! {"decision": "CLEAR"}', False),
    ],
)
def test_parse_response(text, ok):
    parsed, err = parse_response(text, RESPONSE_SCHEMA)
    assert (parsed is not None) == ok and (err is None) == ok


class _Boom:
    def __init__(self, exc):
        self.exc = exc

    async def generate(self, *a):
        raise self.exc


def _client_with(tmp_path, provider):
    led = Ledger(tmp_path / "l.jsonl", {"google": 10.0})

    async def nosleep(s):
        return None

    return Client({"m": SPEC}, led, fake=True, providers={"fake": provider}, sleep=nosleep), led


def test_unexpected_exception_is_charged_and_becomes_an_error_row(tmp_path):
    client, led = _client_with(tmp_path, _Boom(RuntimeError("weird")))
    comp = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    spent = led.spent("google")
    led.close()
    assert comp.error.startswith("unexpected RuntimeError") and spent > 0


def test_billed_transient_error_is_charged_at_reservation(tmp_path):
    from bench.client.providers import TransientError

    client, led = _client_with(tmp_path, _Boom(TransientError("unreadable 200", billed=True)))
    comp = run(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
    rows = (tmp_path / "l.jsonl").read_text().splitlines()
    led.close()
    assert comp.error and len(rows) == MAX_RETRIES + 1
    assert all('"estimated": true' in r for r in rows)


def test_cancellation_in_flight_charges_the_reservation(tmp_path):
    client, led = _client_with(tmp_path, FakeProvider({"m": ["hang"]}, hang_s=10))

    async def go():
        task = asyncio.create_task(client.complete("m", "sys", USER, RESPONSE_SCHEMA))
        await asyncio.sleep(0.05)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    run(go())
    spent, reserved = led.spent("google"), led.reserved("google")
    rows = (tmp_path / "l.jsonl").read_text().splitlines()
    led.close()
    assert spent > 0 and reserved == 0 and "cancelled in flight" in rows[0]


def test_vertex_sends_reserved_limit_and_disables_continuation():
    from google.genai import types

    from bench.client.providers import VertexProvider

    captured = {}

    class Models:
        async def generate_content(self, model, contents, config):
            captured["config"] = config
            raise RuntimeError("stop")

    vp = object.__new__(VertexProvider)
    vp._types = types
    vp._client = type("C", (), {"aio": type("A", (), {"models": Models()})()})()
    spec = ModelSpec("g", "vertex", "gemini-x", 1.0, 1.0, "google")  # no max_output_tokens set
    with pytest.raises(RuntimeError):
        run(vp.generate(spec, "s", "u", RESPONSE_SCHEMA, None))
    cfg = captured["config"]
    assert cfg.automatic_continuation is False
    assert cfg.max_output_tokens == 65_536  # the ledger's provider default, never unbounded


@pytest.mark.parametrize("exc_name", ["ReadError", "RemoteProtocolError", "WriteError"])
def test_vertex_maps_transport_errors_to_transient(exc_name):
    httpx2 = pytest.importorskip("httpx2")
    from google.genai import types

    from bench.client.providers import TransientError, VertexProvider

    class Models:
        async def generate_content(self, model, contents, config):
            raise getattr(httpx2, exc_name)("boom")

    vp = object.__new__(VertexProvider)
    vp._types = types
    vp._client = type("C", (), {"aio": type("A", (), {"models": Models()})()})()
    spec = ModelSpec("g", "vertex", "gemini-x", 1.0, 1.0, "google", max_output_tokens=10)
    with pytest.raises(TransientError):
        run(vp.generate(spec, "s", "u", RESPONSE_SCHEMA, None))


def test_vertex_bills_unitemised_tokens_as_output():
    from types import SimpleNamespace

    from google.genai import types

    from bench.client.providers import VertexProvider

    um = SimpleNamespace(
        prompt_token_count=1000,
        candidates_token_count=200,
        thoughts_token_count=None,
        tool_use_prompt_token_count=None,
        cached_content_token_count=None,
        total_token_count=3000,
    )
    resp = SimpleNamespace(
        usage_metadata=um,
        text='{"x": 1}',
        model_version="gemini-x",
        candidates=[SimpleNamespace(finish_reason=types.FinishReason.MAX_TOKENS)],
    )

    class Models:
        async def generate_content(self, model, contents, config):
            return resp

    vp = object.__new__(VertexProvider)
    vp._types = types
    vp._client = type("C", (), {"aio": type("A", (), {"models": Models()})()})()
    spec = ModelSpec("g", "vertex", "gemini-x", 1.0, 1.0, "google", max_output_tokens=10)
    out = run(vp.generate(spec, "s", "u", RESPONSE_SCHEMA, None))
    assert out.input_tokens == 1000 and out.output_tokens == 2000
    assert out.usage["unitemised_billed_as_output"] == 1800
    assert out.finish_reason == "length"


@pytest.mark.parametrize("reason", ["length", "MAX_TOKENS"])
def test_output_limit_is_a_parse_failure_even_for_valid_prefix(tmp_path, reason):
    from bench.client.providers import ProviderResponse

    class CutOff:
        async def generate(self, *args):
            return ProviderResponse('{"ok":true}', "model", 5, 100, finish_reason=reason)

    client, ledger = _client_with(tmp_path, CutOff())
    with ledger:
        completion = run(client.complete("m", "s", "u", {"type": "object"}))
    assert completion.text == '{"ok":true}' and completion.parsed is None
    assert completion.finish_reason == reason and reason in completion.parse_error
    assert completion.error is None and completion.output_tokens == 100


@pytest.mark.parametrize("code,retry", [(408, True), (429, True), (503, True), (403, False)])
def test_status_retry_policy(code, retry):
    from bench.client.providers import _retryable_status

    assert _retryable_status(code) is retry


def test_missing_provider_usage_charges_the_reservation(tmp_path):
    from bench.client.providers import ProviderResponse
    from bench.ledger import cost_usd, estimate_input_tokens

    class NoUsage:
        async def generate(self, *args):
            return ProviderResponse("{}", "model", 0, 0)

    client, ledger = _client_with(tmp_path, NoUsage())
    with ledger:
        result = run(client.complete("m", "s", "u", {}))
        expected = cost_usd(SPEC, estimate_input_tokens("s", "u", "{}"), 100)
        assert ledger.spent("google") == result.cost_usd == pytest.approx(expected)
