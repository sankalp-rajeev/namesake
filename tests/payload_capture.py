"""Capture the exact HTTP request a provider adapter sends, offline (no network, $0).

Both SDKs take an injected httpx client; a MockTransport records the request body bytes and
answers with a minimal valid response. Used by tests/test_thinking.py to prove that a model
entry without a `thinking` setting sends byte-identical payloads to the pre-probe code.
"""

from __future__ import annotations

import asyncio
import json

import httpx2 as httpx

from bench.client.providers import DeepSeekProvider, VertexProvider
from bench.config import ModelSpec

SYSTEM = "You are a test system prompt."
USER = '{"case_id": "FCB-0001", "evidence": [{"evidence_id": "E1"}]}'
SCHEMA = {
    "type": "object",
    "properties": {"decision": {"type": "string", "enum": ["ESCALATE", "CLEAR"]}},
    "required": ["decision"],
}
ANSWER = '{"decision": "CLEAR"}'


def _deepseek_response(model_id: str) -> dict:
    return {
        "id": "x",
        "object": "chat.completion",
        "created": 0,
        "model": model_id,
        "system_fingerprint": "fp_test",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": ANSWER},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
    }


def _vertex_response(model_id: str) -> dict:
    return {
        "candidates": [
            {"content": {"role": "model", "parts": [{"text": ANSWER}]}, "finishReason": "STOP"}
        ],
        "usageMetadata": {
            "promptTokenCount": 10,
            "candidatesTokenCount": 5,
            "totalTokenCount": 15,
        },
        "modelVersion": model_id,
    }


def capture(spec: ModelSpec, temperature: float | None = None) -> tuple[bytes, str, object]:
    """(request body bytes, request URL, ProviderResponse) for one generate() call."""
    seen: list[tuple[bytes, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.content, str(request.url)))
        body = (
            _deepseek_response(spec.model_id)
            if spec.provider == "deepseek"
            else _vertex_response(spec.model_id)
        )
        return httpx.Response(200, json=body)

    async def go():
        http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        if spec.provider == "deepseek":
            from openai import AsyncOpenAI

            p = DeepSeekProvider(api_key="test-key")
            p._client = AsyncOpenAI(
                api_key="test-key",
                base_url=DeepSeekProvider.BASE_URL,
                max_retries=0,
                http_client=http,
            )
        else:
            from google import genai
            from google.genai import types
            from google.oauth2.credentials import Credentials

            p = VertexProvider(project="test-project", location="global")
            p._client = genai.Client(
                vertexai=True,
                project="test-project",
                location="global",
                credentials=Credentials(token="test-token"),  # static: never refreshed, no network
                http_options=types.HttpOptions(
                    httpx_async_client=http, retry_options=types.HttpRetryOptions(attempts=1)
                ),
            )
        return await p.generate(spec, SYSTEM, USER, SCHEMA, temperature)

    resp = asyncio.run(go())
    assert len(seen) == 1, seen
    return seen[0][0], seen[0][1], resp


def canonical(body: bytes) -> str:
    """Stable text form of a JSON request body, for the committed golden files."""
    return json.dumps(json.loads(body), sort_keys=True, indent=1) + "\n"
