"""Temporary offline §5.5 client until S-1 lands. No paid path."""

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace


class FakeClient:
    def __init__(self, ledger: Path):
        self.ledger = ledger

    async def complete(
        self, model_key, system, user, response_schema, temperature=None, *, purpose, ref
    ):
        row = {"model_key": model_key, "purpose": purpose, "ref": ref, "cost_usd": 0.0}
        with self.ledger.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        digest = hashlib.sha256(f"{model_key}\n{system}\n{user}".encode()).digest()
        return SimpleNamespace(
            parsed={k: digest[i] < 224 for i, k in enumerate(response_schema["required"])},
            parse_error=None,
            error=None,
            model_version=f"fake:{model_key}",
            cost_usd=0.0,
        )
