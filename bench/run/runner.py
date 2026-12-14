"""The runner (PRD §5.3 flow 2, FR-2, FR-7): one result row per (case, model, run).

Rows are appended to ``<out_dir>/<model_key>.jsonl``. Keys already present
(case_id + model_key + run_idx + prompt_version) are skipped, so rerunning the same
command resumes without duplicates. ``BudgetExceeded`` stops new calls cleanly; rows
already written stay.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from bench.client import Client
from bench.ledger import BudgetExceeded
from bench.run.prompt import PROMPT_VERSION, build_prompt
from bench.schema import RESPONSE_SCHEMA


def result_key(row: dict) -> tuple:
    return (row["case_id"], row["model_key"], row["run_idx"], row["prompt_version"])


def load_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


@dataclass
class RunSummary:
    planned: int = 0
    skipped_existing: int = 0
    written: int = 0
    errors: int = 0
    parse_failures: int = 0
    cost_usd: float = 0.0
    budget_exceeded: str | None = None
    by_model: dict[str, int] = field(default_factory=dict)


async def run_all(
    cases: list[dict],
    model_keys: list[str],
    runs: int,
    client: Client,
    out_dir: Path,
    *,
    concurrency: int = 8,
    limit: int | None = None,
    temperature: float | None = None,
    log: Callable[[str], None] = print,
) -> RunSummary:
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = RunSummary()
    done: set[tuple] = set()
    for mk in model_keys:
        for row in load_rows(out_dir / f"{mk}.jsonl"):
            done.add(result_key(row))

    jobs: list[tuple[int, dict, str]] = []
    for run_idx in range(runs):
        for case in cases:
            for mk in model_keys:
                key = (case["case_id"], mk, run_idx, PROMPT_VERSION)
                if key in done:
                    summary.skipped_existing += 1
                else:
                    jobs.append((run_idx, case, mk))
    if limit is not None:
        jobs = jobs[:limit]
    summary.planned = len(jobs)

    sems = {
        p: asyncio.Semaphore(concurrency) for p in {client.models[m].provider for m in model_keys}
    }
    files = {mk: open(out_dir / f"{mk}.jsonl", "a", encoding="utf-8") for mk in model_keys}  # noqa: SIM115
    stop = asyncio.Event()

    async def one(run_idx: int, case: dict, mk: str) -> None:
        async with sems[client.models[mk].provider]:
            if stop.is_set():
                return
            key = (case["case_id"], mk, run_idx, PROMPT_VERSION)
            if key in done:
                return
            system, user = build_prompt(case)
            try:
                comp = await client.complete(
                    mk,
                    system,
                    user,
                    RESPONSE_SCHEMA,
                    temperature=temperature,
                    purpose="contestant",
                    ref=f"{case['case_id']}/r{run_idx}",
                )
            except BudgetExceeded as exc:
                if not stop.is_set():
                    summary.budget_exceeded = str(exc)
                    log(f"BudgetExceeded: {exc}. Stopping; written rows are kept.")
                stop.set()
                return
            row = {
                "case_id": case["case_id"],
                "model_key": mk,
                "model_version": comp.model_version,
                "run_idx": run_idx,
                "prompt_version": PROMPT_VERSION,
                "temperature": temperature,
                "started_at": comp.started_at,
                "latency_ms": comp.latency_ms,
                "input_tokens": comp.input_tokens,
                "output_tokens": comp.output_tokens,
                "cost_usd": comp.cost_usd,
                "raw_text": comp.text,
                "parsed": comp.parsed,
                "parse_error": comp.parse_error,
                "error": comp.error,
            }
            files[mk].write(json.dumps(row, ensure_ascii=False) + "\n")
            files[mk].flush()
            done.add(key)
            summary.written += 1
            summary.by_model[mk] = summary.by_model.get(mk, 0) + 1
            summary.cost_usd += comp.cost_usd
            summary.errors += comp.error is not None
            summary.parse_failures += comp.parse_error is not None
            if summary.written % 25 == 0:
                log(f"  {summary.written}/{summary.planned} rows, ${summary.cost_usd:.4f}")

    try:
        await asyncio.gather(*(one(*j) for j in jobs))
    finally:
        for fh in files.values():
            fh.close()
    return summary
