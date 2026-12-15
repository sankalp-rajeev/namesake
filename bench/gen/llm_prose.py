"""LLM prose for case articles via deepseek_flash, with the FR-9 validator and fallback.

For each article, DeepSeek writes 1-3 neutral background sentences (NEUTRAL_VOCAB only) that
are placed around the template's fact sentences, which stay verbatim (design and rationale in
bench/gen/prose.py). Each attempt is validated (``check_context`` then ``check_article`` on the
assembled article); a rejected attempt is retried (up to 3 retries) with the problems fed back.
If any article of a case still fails, the whole case falls back to template text and
``prose_model`` is "template" (FR-9).

Every accepted or rejected output is stored in a committed cache keyed by the prompt hash, so
a rebuild is offline and byte-identical once the cache is filled.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from bench.client import Client
from bench.config import ROOT
from bench.gen import prose
from bench.gen.build import CasePlan, DraftArticle, template_prose
from bench.run.prompt import PROSE_PROMPT_VERSION, PROSE_SCHEMA, build_prose_prompt

PROSE_MODEL_KEY = "deepseek_flash"
MAX_RETRIES = 3  # FR-9: retry up to 3 times, then fall back to template text
CACHE_PATH = ROOT / "data" / "prose_cache" / "deepseek_flash.jsonl"


class CacheMiss(RuntimeError):
    pass


@dataclass
class ProseResult:
    texts: dict[str, tuple[str, str]]
    prose_model: str
    attempts: int
    fallback: bool
    problems: list[str]


def allowed_words() -> list[str]:
    return sorted(prose.NEUTRAL_VOCAB)


def _key(system: str, user: str) -> str:
    return hashlib.sha256(f"{PROSE_PROMPT_VERSION}\n{system}\n{user}".encode()).hexdigest()


class ProseCache:
    def __init__(self, path: Path = CACHE_PATH):
        self.path = path
        self.rows: dict[str, dict] = {}
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    self.rows[row["key"]] = row

    def get(self, key: str) -> dict | None:
        return self.rows.get(key)

    def put(self, row: dict) -> None:
        self.rows[row["key"]] = row
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


async def _article(
    plan: CasePlan,
    draft: DraftArticle,
    template: tuple[str, str],
    client: Client | None,
    cache: ProseCache,
    sem: asyncio.Semaphore,
) -> tuple[tuple[str, str, str] | None, int, list[str]]:
    """Ask for neutral context sentences; keep the fact sentences verbatim (see prose.py)."""
    headline, body = template
    feedback: list[str] | None = None
    customer = plan.customer.full_name
    vocab = allowed_words()
    for attempt in range(MAX_RETRIES + 1):
        system, user = build_prose_prompt(headline, body, vocab, feedback, attempt)
        key = _key(system, user)
        row = cache.get(key)
        if row is None:
            if client is None:
                raise CacheMiss(f"FCB-{plan.index:04d}/{draft.evidence_id} attempt {attempt}")
            async with sem:
                comp = await client.complete(
                    PROSE_MODEL_KEY,
                    system,
                    user,
                    PROSE_SCHEMA,
                    purpose="prose",
                    ref=f"seed{plan.seed}/FCB-{plan.index:04d}/{draft.evidence_id}/a{attempt}",
                )
            if comp.error is not None:
                # Provider failure after the client's own retries: not cached, so a later run
                # tries again (review F13). It still counts as a failed attempt here.
                feedback = ["the previous request failed; please answer again"]
                continue
            row = {
                "key": key,
                "prompt_version": PROSE_PROMPT_VERSION,
                "seed": plan.seed,
                "case": f"FCB-{plan.index:04d}",
                "evidence_id": draft.evidence_id,
                "attempt": attempt,
                "parts": comp.parsed,
                "model_version": comp.model_version,
                "error": comp.parse_error,
            }
            cache.put(row)
        if row["parts"] is None:
            problems = [f"the answer was not the requested JSON ({row['error']})"]
        else:
            problems = prose.check_context(row["parts"])
            if not problems:
                final = {"headline": headline, "body": prose.assemble(body, row["parts"])}
                sheet = f"{headline} {body} " + " ".join(vocab)
                problems = prose.check_article(final, draft, customer, fact_sheet=sheet)
        if not problems:
            return (
                (headline, prose.assemble(body, row["parts"]), row["model_version"]),
                attempt + 1,
                [],
            )
        feedback = problems
    return None, MAX_RETRIES + 1, feedback or []


async def write_case_prose(
    plan: CasePlan, client: Client | None, cache: ProseCache, sem: asyncio.Semaphore
) -> ProseResult:
    templates = template_prose(plan)
    results = await asyncio.gather(
        *(_article(plan, d, templates[d.evidence_id], client, cache, sem) for d in plan.drafts)
    )
    attempts = sum(r[1] for r in results)
    if any(text is None for text, _, _ in results):
        problems = [p for _, _, ps in results for p in ps]
        return ProseResult(templates, "template", attempts, True, problems)
    texts = {d.evidence_id: r[0][:2] for d, r in zip(plan.drafts, results, strict=True)}
    # prose_model = the served version of the accepted outputs, the same live or offline (F14).
    model = ",".join(sorted({r[0][2] for r in results}))
    return ProseResult(texts, model, attempts, False, [])


async def write_all(
    plans: list[CasePlan], client: Client | None, cache: ProseCache, concurrency: int = 8
) -> list[ProseResult]:
    sem = asyncio.Semaphore(concurrency)
    return list(await asyncio.gather(*(write_case_prose(p, client, cache, sem) for p in plans)))
