"""Temporary offline §5.5 client until S-1 lands. No paid path."""

import hashlib
from types import SimpleNamespace


class FakeClient:
    async def complete(
        self, model_key, system, user, response_schema, temperature=None, *, purpose
    ):
        digest = hashlib.sha256(f"{model_key}\n{system}\n{user}".encode()).digest()
        return SimpleNamespace(
            parsed={k: digest[i] < 224 for i, k in enumerate(response_schema["required"])},
            parse_error=None,
            error=None,
            model_version=f"fake:{model_key}",
            cost_usd=0.0,
        )
