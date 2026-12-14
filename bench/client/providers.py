"""Provider adapters. Only this module imports provider SDKs (PRD §5.5 Client)."""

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

TIMEOUT_S = 120  # FR-6


class TransientError(Exception):
    """Retryable: 408/429/5xx, connection problems, provider-side timeouts."""


class PermanentError(Exception):
    """Not retryable: 4xx other than 408/429, auth, bad request."""


@dataclass
class ProviderResponse:
    text: str
    model_version: str
    input_tokens: int
    output_tokens: int  # visible output + billed thinking tokens


class Provider(Protocol):
    async def generate(
        self, spec: ModelSpec, system: str, user: str, schema: dict, temperature: float | None
    ) -> ProviderResponse: ...


def _retryable_status(code: int | None) -> bool:
    return code is not None and (code in (408, 429) or code >= 500)


class VertexProvider:
    """Gemini on Vertex AI via google-genai with vertexai=True (D-4), global endpoint."""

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
            http_options=types.HttpOptions(timeout=TIMEOUT_S * 1000),
        )

    async def generate(self, spec, system, user, schema, temperature):
        from google.genai import errors

        cfg = self._types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            response_json_schema=schema,
            temperature=temperature,
            max_output_tokens=spec.max_output_tokens,
        )
        try:
            resp = await self._client.aio.models.generate_content(
                model=spec.model_id, contents=user, config=cfg
            )
        except errors.APIError as exc:
            if _retryable_status(getattr(exc, "code", None)):
                raise TransientError(f"vertex {exc.code}: {exc.message}") from exc
            raise PermanentError(f"vertex {getattr(exc, 'code', '?')}: {exc}") from exc
        except (TimeoutError, OSError) as exc:
            raise TransientError(f"vertex transport: {exc!r}") from exc
        except Exception as exc:  # httpx errors and friends
            if "Timeout" in type(exc).__name__ or "Connect" in type(exc).__name__:
                raise TransientError(f"vertex transport: {exc!r}") from exc
            raise
        um = resp.usage_metadata
        in_tok = (um.prompt_token_count or 0) if um else 0
        out_tok = ((um.candidates_token_count or 0) + (um.thoughts_token_count or 0)) if um else 0
        try:
            text = resp.text or ""
        except Exception:  # blocked / no candidates
            text = ""
        return ProviderResponse(text, resp.model_version or spec.model_id, in_tok, out_tok)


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
        if spec.max_output_tokens is not None:
            kwargs["max_tokens"] = spec.max_output_tokens
        try:
            resp = await self._client.chat.completions.create(
                model=spec.model_id,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                response_format={"type": "json_object"},
                **kwargs,
            )
        except (openai.APITimeoutError, openai.APIConnectionError, openai.RateLimitError) as exc:
            raise TransientError(f"deepseek: {exc!r}") from exc
        except openai.APIStatusError as exc:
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
        version = resp.model + (f"@{resp.system_fingerprint}" if resp.system_fingerprint else "")
        return ProviderResponse(text, version, in_tok, out_tok)


class FakeProvider:
    """Deterministic, offline, $0 (BENCH_FAKE=1). Sees only the prompt, like a real model.

    ``script`` (tests only) maps a model key to a list of behaviours consumed one per call:
    "ok", "transient", "permanent", "hang" (sleeps past the timeout), "garbage".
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
        if behaviour == "hang":
            await asyncio.sleep(self.hang_s)
        digest = hashlib.sha256(f"{spec.key}\n{user}".encode()).digest()
        ids = re.findall(r'"evidence_id": "(E\d+)"', user)
        if behaviour == "garbage":
            text = "I think this should be escalated."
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
        )
