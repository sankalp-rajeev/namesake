"""The client: the only code that calls a provider SDK (PRD §5.5 Client, FR-6, NFR-1).

``await client.complete(model_key, system, user, response_schema, temperature=None,
purpose=...)`` reserves budget, calls the provider with retries (4 retries, exponential
backoff with jitter, 120 s timeout), records the cost, and parses the JSON response.
``BENCH_FAKE=1`` swaps every provider for the deterministic offline fake at $0.
"""

from __future__ import annotations

import asyncio
import json
import random
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime

import jsonschema

from bench.client.providers import (
    TIMEOUT_S,
    DeepSeekProvider,
    FakeProvider,
    PermanentError,
    Provider,
    ProviderSuspended,
    TransientError,
    VertexProvider,
)
from bench.config import ModelSpec, is_fake
from bench.ledger import Ledger, estimate_input_tokens, max_output_tokens

MAX_RETRIES = 4
BACKOFF_BASE_S = 2.0


@dataclass
class Completion:
    text: str | None
    parsed: dict | None
    parse_error: str | None
    error: str | None
    model_version: str | None
    input_tokens: int
    output_tokens: int
    latency_ms: int
    cost_usd: float
    started_at: str
    system_fingerprint: str | None = None
    finish_reason: str | None = None


class ProviderHalted(Exception):
    """Raised for the call that hit a suspension and for every call after it (FM-11, V-16):
    no budget is reserved and nothing is sent once the client has halted."""


def parse_response(text: str, schema: dict) -> tuple[dict | None, str | None]:
    """Strict JSON + schema check (FR-8, §5.5 'strict JSON'). Surrounding whitespace is the
    only thing tolerated; a markdown fence or any prose is a parse error."""
    body = text.strip()
    if not body:
        return None, "empty response"
    try:
        obj = json.loads(body)
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON: {exc.msg} at {exc.pos}"
    errors = sorted(e.message for e in jsonschema.Draft202012Validator(schema).iter_errors(obj))
    if errors:
        return None, "schema: " + "; ".join(errors[:5])
    return obj, None


def backoff_seconds(attempt: int, rng: random.Random) -> float:
    return BACKOFF_BASE_S * (2**attempt) + rng.uniform(0, 1)


class Client:
    def __init__(
        self,
        models: dict[str, ModelSpec],
        ledger: Ledger,
        *,
        fake: bool | None = None,
        providers: dict[str, Provider] | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        timeout_s: float = TIMEOUT_S,
        jitter_seed: int | None = None,
    ):
        self.fake = is_fake() if fake is None else fake
        self.ledger = ledger
        self.timeout_s = timeout_s
        self._sleep = sleep
        self._rng = random.Random(jitter_seed)
        self.configured_models = models  # retain prices and provider pools in offline runs
        if self.fake:
            # Fake output costs $0 for real models; explicit "fake" models keep their test prices.
            models = {
                k: (
                    s
                    if s.provider == "fake"
                    else replace(s, provider="fake", price_in=0.0, price_out=0.0)
                )
                for k, s in models.items()
            }
        self.models = models
        self._providers: dict[str, Provider] = dict(providers or {})
        # FM-11: set once, by the first suspension / permission-denied response. From then on
        # complete() refuses every call, for every model and provider, before reserving budget.
        self.halted: str | None = None

    def provider_for(self, spec: ModelSpec) -> Provider:
        if spec.provider not in self._providers:
            factory = {"vertex": VertexProvider, "deepseek": DeepSeekProvider, "fake": FakeProvider}
            self._providers[spec.provider] = factory[spec.provider]()
        return self._providers[spec.provider]

    async def complete(
        self,
        model_key: str,
        system: str,
        user: str,
        response_schema: dict,
        temperature: float | None = None,
        purpose: str = "contestant",
        ref: str | None = None,
    ) -> Completion:
        if self.halted is not None:
            raise ProviderHalted(self.halted)
        spec = self.models[model_key]
        provider = self.provider_for(spec)
        est_in = estimate_input_tokens(system, user, json.dumps(response_schema))
        max_out = max_output_tokens(spec)
        started_at = datetime.now(UTC).isoformat(timespec="milliseconds")
        t0 = time.monotonic()
        total_cost = 0.0
        last_error: str | None = None

        for attempt in range(MAX_RETRIES + 1):
            if self.halted is not None:  # another call hit a suspension during our backoff
                raise ProviderHalted(self.halted)
            res = self.ledger.reserve(
                spec, est_in, max_out, purpose=purpose, ref=ref
            )  # BudgetExceeded propagates
            t_attempt = time.monotonic()

            async def send() -> object:
                # Runs inside wait_for's task: check the halt right before sending, and set it
                # the moment a suspension is raised, before any other task can start a call.
                if self.halted is not None:
                    raise ProviderHalted(self.halted)
                try:
                    return await provider.generate(spec, system, user, response_schema, temperature)
                except ProviderSuspended as exc:
                    if self.halted is None:
                        self.halted = f"{model_key}: {exc}"
                    raise

            try:
                resp = await asyncio.wait_for(send(), timeout=self.timeout_s)
            except ProviderHalted:
                self.ledger.release(res)  # nothing was sent for this reservation
                raise
            except TimeoutError:
                last_error = f"timeout after {self.timeout_s:g}s"
                # The provider may still bill; charge the worst case we reserved (FM-5).
                total_cost += self.ledger.record(
                    res, 0, 0, purpose=purpose, ref=ref, error=last_error, charge_reservation=True
                )
            except TransientError as exc:
                last_error = str(exc)
                total_cost += self.ledger.record(
                    res,
                    0,
                    0,
                    purpose=purpose,
                    ref=ref,
                    error=last_error,
                    charge_reservation=exc.billed,
                )
            except ProviderSuspended as exc:
                # Recorded once in the ledger (the call was made); the client is now halted.
                self.ledger.record(res, 0, 0, purpose=purpose, ref=ref, error=str(exc))
                raise ProviderHalted(self.halted or str(exc)) from exc
            except PermanentError as exc:
                last_error = str(exc)
                total_cost += self.ledger.record(
                    res, 0, 0, purpose=purpose, ref=ref, error=last_error
                )
                break
            except Exception as exc:
                # Unmapped failure after the request may have been sent: charge the worst case,
                # record an error row, and do not crash the whole run.
                last_error = f"unexpected {type(exc).__name__}: {exc}"
                total_cost += self.ledger.record(
                    res, 0, 0, purpose=purpose, ref=ref, error=last_error, charge_reservation=True
                )
                break
            except BaseException:
                # Cancelled (Ctrl-C, sibling failure) while a request was in flight: the provider
                # has probably billed it, so charge the reservation before re-raising (FM-5).
                self.ledger.record(
                    res,
                    0,
                    0,
                    purpose=purpose,
                    ref=ref,
                    error="cancelled in flight",
                    charge_reservation=True,
                )
                raise
            else:
                total_cost += self.ledger.record(
                    res,
                    resp.input_tokens,
                    resp.output_tokens,
                    purpose=purpose,
                    ref=ref,
                    usage=resp.usage,
                    # A response without usage must not turn into a free call.
                    charge_reservation=resp.input_tokens == 0 and resp.output_tokens == 0,
                )
                parsed, parse_error = parse_response(resp.text, response_schema)
                if (resp.finish_reason or "").upper() in {"MAX_TOKENS", "LENGTH"}:
                    parsed, parse_error = None, f"output limit reached ({resp.finish_reason})"
                return Completion(
                    text=resp.text,
                    parsed=parsed,
                    parse_error=parse_error,
                    error=None,
                    model_version=resp.model_version,
                    input_tokens=resp.input_tokens,
                    output_tokens=resp.output_tokens,
                    latency_ms=round((time.monotonic() - t_attempt) * 1000),  # final attempt only
                    cost_usd=round(total_cost, 8),
                    started_at=started_at,
                    system_fingerprint=resp.system_fingerprint,
                    finish_reason=resp.finish_reason,
                )
            if attempt < MAX_RETRIES:
                await self._sleep(backoff_seconds(attempt, self._rng))

        return Completion(
            text=None,
            parsed=None,
            parse_error=None,
            error=last_error,
            model_version=spec.model_id,  # requested ID; no response came back
            input_tokens=0,
            output_tokens=0,
            latency_ms=round((time.monotonic() - t0) * 1000),
            cost_usd=round(total_cost, 8),
            started_at=started_at,
        )
