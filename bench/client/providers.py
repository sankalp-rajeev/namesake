"""Provider adapters. Only this module imports provider SDKs."""

from __future__ import annotations

import asyncio
import hashlib
import json
import math
import os
import re
from dataclasses import dataclass
from typing import Protocol

from bench.config import ModelSpec

TIMEOUT_S = 120  # seconds per provider call; a timeout is retried like a 429/5xx


class TransientError(Exception):
    """Retryable: 408/429/5xx, connection problems, provider-side timeouts.

    ``billed=True`` means the provider may have charged for the attempt (e.g. a 200 response
    whose body could not be read), so the client charges the full reservation.
    """

    def __init__(self, message: str, *, billed: bool = False):
        super().__init__(message)
        self.billed = billed


class PermanentError(Exception):
    """Not retryable: 4xx other than 408/429, auth, bad request."""


class ProviderSuspended(PermanentError):
    """A 403, or a response saying the project or account is suspended / permission denied.
    The client stops every remaining call of the process on the first one."""


def is_suspension(code: int | None, message: str) -> bool:
    text = (message or "").lower()
    return (
        code == 403
        or "suspended" in text
        or "permission_denied" in text
        or ("permission denied" in text)
    )


@dataclass
class ProviderResponse:
    text: str
    model_version: str
    input_tokens: int
    output_tokens: int  # visible output + billed thinking tokens
    system_fingerprint: str | None = None
    usage: dict | None = None  # provider-reported token breakdown, kept in the ledger row
    finish_reason: str | None = None  # normalised: "stop", "length" (output limit) or provider's


class Provider(Protocol):
    async def generate(
        self, spec: ModelSpec, system: str, user: str, schema: dict, temperature: float | None
    ) -> ProviderResponse: ...


def _http_transport_errors() -> tuple[type[BaseException], ...]:
    """Transport-level error bases of whichever HTTP stacks google-genai may use."""
    import importlib

    found: list[type[BaseException]] = []
    for module, attr in (
        ("httpx2", "TransportError"),
        ("httpx", "TransportError"),
        ("aiohttp", "ClientError"),
    ):
        try:
            found.append(getattr(importlib.import_module(module), attr))
        except (ImportError, AttributeError):
            continue
    return tuple(found)


def _retryable_status(code: int | None) -> bool:
    return code is not None and (code in (408, 429) or code >= 500)


class VertexProvider:
    """Gemini on Vertex AI via google-genai with vertexai=True, global endpoint."""

    def __init__(self, project: str | None = None, location: str | None = None):
        from google import genai
        from google.genai import types

        self._types = types
        project = project or os.environ.get("GOOGLE_CLOUD_PROJECT")
        location = location or os.environ.get("GOOGLE_CLOUD_LOCATION", "global")
        if not project:
            raise PermanentError("GOOGLE_CLOUD_PROJECT is not set (.env or environment)")
        self._client = genai.Client(
            vertexai=True,
            project=project,
            location=location,
            # Only Client.complete retries, so every attempt goes through the ledger.
            http_options=types.HttpOptions(
                timeout=TIMEOUT_S * 1000, retry_options=types.HttpRetryOptions(attempts=1)
            ),
        )

    async def generate(self, spec, system, user, schema, temperature):
        import google.auth.exceptions as gauth
        from google.genai import errors

        from bench.ledger import max_output_tokens

        cfg = self._types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            response_json_schema=schema,
            temperature=temperature,
            # Always send the limit the ledger reserved against, and never let the SDK chain
            # continuation requests past it (each hop is billed beyond the reservation).
            max_output_tokens=max_output_tokens(spec),
            automatic_continuation=False,
        )
        if spec.thinking is not None:  # absent = provider default, nothing sent (unchanged)
            cfg.thinking_config = self._types.ThinkingConfig(thinking_level=spec.thinking.upper())
        try:
            resp = await self._client.aio.models.generate_content(
                model=spec.model_id, contents=user, config=cfg
            )
        except errors.UnknownApiResponseError as exc:  # 200 with an unreadable body: billed
            raise TransientError(f"vertex unreadable response: {exc}", billed=True) from exc
        except errors.APIError as exc:
            if is_suspension(getattr(exc, "code", None), str(exc)):
                raise ProviderSuspended(f"vertex {getattr(exc, 'code', '?')}: {exc}") from exc
            if _retryable_status(getattr(exc, "code", None)):
                raise TransientError(f"vertex {exc.code}: {exc.message}") from exc
            raise PermanentError(f"vertex {getattr(exc, 'code', '?')}: {exc}") from exc
        except (gauth.RefreshError, gauth.DefaultCredentialsError) as exc:
            raise PermanentError(f"vertex auth: {exc}") from exc
        except (*_http_transport_errors(), gauth.TransportError, TimeoutError, OSError) as exc:
            raise TransientError(f"vertex transport: {exc!r}", billed=True) from exc
        um = resp.usage_metadata
        usage = {}
        if um:
            for f in (
                "prompt_token_count",
                "candidates_token_count",
                "thoughts_token_count",
                "tool_use_prompt_token_count",
                "cached_content_token_count",
                "total_token_count",
            ):
                usage[f] = getattr(um, f, None)
        in_tok = (usage.get("prompt_token_count") or 0) + (
            usage.get("tool_use_prompt_token_count") or 0
        )
        out_tok = (usage.get("candidates_token_count") or 0) + (
            usage.get("thoughts_token_count") or 0
        )
        # Conservative: any part of the total not itemised above is billed as output.
        unitemised = (usage.get("total_token_count") or 0) - in_tok - out_tok
        if unitemised > 0:
            out_tok += unitemised
            usage["unitemised_billed_as_output"] = unitemised
        try:
            text = resp.text or ""
        except Exception:  # blocked / no candidates
            text = ""
        finish = None
        if getattr(resp, "candidates", None):
            raw = getattr(resp.candidates[0], "finish_reason", None)
            name = getattr(raw, "name", None) or (str(raw) if raw is not None else None)
            finish = {"STOP": "stop", "MAX_TOKENS": "length"}.get(name, name and name.lower())
        return ProviderResponse(
            text, resp.model_version or spec.model_id, in_tok, out_tok, None, usage or None, finish
        )


class DeepSeekProvider:
    """DeepSeek via its OpenAI-compatible API, JSON mode (json_object)."""

    BASE_URL = "https://api.deepseek.com"

    def __init__(self, api_key: str | None = None):
        from openai import AsyncOpenAI

        api_key = api_key or os.environ.get("DEEPSEEK_API_KEY")
        if not api_key:
            raise PermanentError("DEEPSEEK_API_KEY is not set (.env or environment)")
        self._client = AsyncOpenAI(
            api_key=api_key, base_url=self.BASE_URL, max_retries=0, timeout=TIMEOUT_S
        )

    async def generate(self, spec, system, user, schema, temperature):
        import openai

        kwargs: dict = {}
        if temperature is not None:
            kwargs["temperature"] = temperature
        from bench.ledger import max_output_tokens

        kwargs["max_tokens"] = max_output_tokens(spec)  # the limit the ledger reserved against
        if spec.thinking is not None:  # absent = provider default (thinking on), nothing sent
            # "When using Chat Completion with the OpenAI SDK to set the thinking parameter, you
            # need to pass the thinking parameter within extra_body."
            # https://api-docs.deepseek.com/guides/thinking_mode (checked 2026-12-14)
            kwargs["extra_body"] = {"thinking": {"type": spec.thinking}}
        try:
            resp = await self._client.chat.completions.create(
                model=spec.model_id,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                response_format={"type": "json_object"},
                **kwargs,
            )
        except (openai.APITimeoutError, openai.APIConnectionError) as exc:
            raise TransientError(f"deepseek: {exc!r}", billed=True) from exc
        except openai.APIStatusError as exc:
            if is_suspension(exc.status_code, f"{exc.message} {exc.body}"):
                raise ProviderSuspended(f"deepseek {exc.status_code}: {exc.message}") from exc
            if _retryable_status(exc.status_code):
                raise TransientError(f"deepseek {exc.status_code}: {exc.message}") from exc
            raise PermanentError(f"deepseek {exc.status_code}: {exc.message}") from exc
        usage = resp.usage
        in_tok = usage.prompt_tokens if usage else 0
        out_tok = usage.completion_tokens if usage else 0
        details = getattr(usage, "completion_tokens_details", None) if usage else None
        reasoning = getattr(details, "reasoning_tokens", None) or 0
        if reasoning > out_tok:  # be conservative if reasoning is reported outside completion
            out_tok += reasoning
        text = (resp.choices[0].message.content or "") if resp.choices else ""
        ds_usage = None
        if usage:
            ds_usage = {
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "reasoning_tokens": reasoning,
                "prompt_cache_hit_tokens": getattr(usage, "prompt_cache_hit_tokens", None),
                "prompt_cache_miss_tokens": getattr(usage, "prompt_cache_miss_tokens", None),
            }
        return ProviderResponse(
            text,
            resp.model or spec.model_id,
            in_tok,
            out_tok,
            resp.system_fingerprint,
            ds_usage,
            finish_reason=resp.choices[0].finish_reason if resp.choices else None,
        )


class FakeProvider:
    """Deterministic, offline, $0 (BENCH_FAKE=1). Sees only the prompt, like a real model.

    ``script`` (tests only) maps a model key to a list of behaviours consumed one per call:
    "ok", "transient", "permanent", "suspended" (403), "hang" (sleeps past the timeout),
    "garbage".
    """

    def __init__(self, script: dict[str, list[str]] | None = None, hang_s: float = 3600):
        self.script = {k: list(v) for k, v in (script or {}).items()}
        self.hang_s = hang_s
        self.calls: list[str] = []

    async def generate(self, spec, system, user, schema, temperature):
        self.calls.append(spec.key)
        behaviour = self.script.get(spec.key, []).pop(0) if self.script.get(spec.key) else "ok"
        if behaviour == "transient":
            raise TransientError("fake 503")
        if behaviour == "permanent":
            raise PermanentError("fake 400")
        if behaviour == "suspended":
            raise ProviderSuspended("fake 403: Consumer 'projects/0' has been suspended.")
        if behaviour == "hang":
            await asyncio.sleep(self.hang_s)
        if "after" in (schema or {}).get("properties", {}):  # prose request: neutral context
            text = json.dumps(
                {
                    "before": "",
                    "middle": "",
                    "after": "The newspaper will publish further updates as more information "
                    "becomes available.",
                }
            )
            if behaviour == "garbage":
                text = "Here is your article about the case."
            return ProviderResponse(
                text=text,
                model_version=f"fake:{spec.model_id}",
                input_tokens=math.ceil(len(system + user) / 4),
                output_tokens=math.ceil(len(text) / 4),
                finish_reason="stop",
            )
        digest = hashlib.sha256(f"{spec.key}\n{user}".encode()).digest()
        ids = re.findall(r'"evidence_id": "(E\d+)"', user)
        if behaviour == "garbage":
            text = "I think this should be escalated."
        elif "faithful_to_file" in schema.get("properties", {}):
            text = json.dumps({name: digest[i] < 224 for i, name in enumerate(schema["required"])})
        else:
            obj = {
                "articles": [
                    {
                        "evidence_id": e,
                        "identity": ("MATCH", "NO_MATCH", "INSUFFICIENT")[digest[i] % 3],
                        "risk_relevant": bool(digest[i + 8] % 2),
                    }
                    for i, e in enumerate(ids)
                ],
                "decision": "ESCALATE" if digest[20] % 2 else "CLEAR",
                "cited_evidence": ids[:1],
                "case_note": f"Fake note covering {len(ids)} article(s).",
            }
            text = json.dumps(obj)
        return ProviderResponse(
            text=text,
            model_version=f"fake:{spec.model_id}",
            input_tokens=math.ceil(len(system + user) / 4),
            output_tokens=math.ceil(len(text) / 4),
            finish_reason="stop",
        )
