"""Load config/models.yaml and config/budget.yaml (PRD §5.5 Config)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PROVIDERS = ("vertex", "deepseek", "fake")


@dataclass(frozen=True)
class ModelSpec:
    key: str
    provider: str
    model_id: str
    price_in: float | None  # USD per 1M input tokens; None = not configured (refused)
    price_out: float | None  # USD per 1M output tokens, thinking included
    bucket: str
    max_output_tokens: int | None = None  # None = provider default
    batch_price_in: float | None = None  # projection only (S-1 option c)
    batch_price_out: float | None = None
    # Optional thinking setting sent to the provider (probe-cheap). None = provider default:
    # nothing is sent and result rows record "default", exactly as before.
    thinking: str | None = None


# Accepted `thinking` values per provider (lower case in config):
# deepseek: the request's thinking.type (https://api-docs.deepseek.com/api/create-chat-completion)
# vertex: Gemini 3+ thinking_level (https://docs.cloud.google.com/gemini/platform/models/capabilities/thinking)
THINKING_VALUES = {
    "deepseek": frozenset({"enabled", "disabled"}),
    "vertex": frozenset({"minimal", "low", "medium", "high"}),
}


@dataclass(frozen=True)
class Budget:
    caps: dict[str, float]
    ledger_path: Path


def load_models(path: Path | str = ROOT / "config/models.yaml") -> dict[str, ModelSpec]:
    raw = yaml.safe_load(Path(path).read_text()) or {}
    specs: dict[str, ModelSpec] = {}
    for key, m in (raw.get("models") or {}).items():
        if m.get("provider") not in PROVIDERS:
            raise ValueError(f"{key}: unknown provider {m.get('provider')!r}")
        specs[key] = ModelSpec(
            key=key,
            provider=m["provider"],
            model_id=str(m["model_id"]),
            price_in=None if m.get("price_in") is None else float(m["price_in"]),
            price_out=None if m.get("price_out") is None else float(m["price_out"]),
            bucket=str(m["bucket"]),
            max_output_tokens=m.get("max_output_tokens"),
            batch_price_in=m.get("batch_price_in"),
            batch_price_out=m.get("batch_price_out"),
            thinking=_thinking(key, m),
        )
    return specs


def _thinking(key: str, m: dict) -> str | None:
    value = m.get("thinking")
    if value is None:
        return None
    allowed = THINKING_VALUES.get(m["provider"], frozenset())
    if not isinstance(value, str) or value not in allowed:
        raise ValueError(
            f"{key}: thinking {value!r} not supported for {m['provider']} "
            f"(allowed: {sorted(allowed) or 'none'})"
        )
    return value


def load_budget(path: Path | str = ROOT / "config/budget.yaml") -> Budget:
    raw = yaml.safe_load(Path(path).read_text())
    caps = {str(k): float(v) for k, v in raw["caps"].items()}
    for bucket, maximum in (("google", 55), ("deepseek", 5)):
        if bucket in caps and not 0 <= caps[bucket] <= maximum:
            raise ValueError(f"{bucket} cap must be between $0 and ${maximum} (D-13)")
    return Budget(caps=caps, ledger_path=ROOT / raw["ledger_path"])


def is_fake() -> bool:
    return os.environ.get("BENCH_FAKE") == "1"


def load_dotenv(path: Path | str = ROOT / ".env") -> None:
    """Minimal .env reader: KEY=VALUE lines; never overrides the real environment."""
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
