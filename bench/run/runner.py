"""The runner (PRD §5.3 flow 2, FR-2, FR-7): one result row per (case, model, run).

Rows are appended to ``<out_dir>/<model_key>.jsonl``. Keys already present
(case_id + model_key + run_idx + prompt_version) are skipped, so rerunning the same
command resumes without duplicates. ``BudgetExceeded`` stops new calls cleanly; rows
already written stay.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from bench.client import Client
from bench.ledger import BudgetExceeded, max_output_tokens
from bench.run.prompt import PROMPT_VERSION, build_prompt
from bench.schema import RESPONSE_SCHEMA, validate_case

THINKING_SETTING = "provider_default"  # thinking config is never sent (A-5)


def result_key(row: dict) -> tuple:
    return (row["case_id"], row["model_key"], row["run_idx"], row["prompt_version"])


def repair_tail(path: Path) -> bool:
    """Drop a final line cut off by a crash mid-append (no trailing newline). True if repaired."""
    if not path.exists() or path.stat().st_size == 0:
        return False
    data = path.read_bytes()
    if data.endswith(b"\n"):
        return False
    cut = data.rfind(b"\n") + 1
    path.write_bytes(data[:cut])
    return True


def load_rows(path: Path) -> list[dict]:
    """Rows of a results file. A truncated final line (crash mid-append) is ignored."""
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    complete, tail = lines[:-1], lines[-1]
    rows = [json.loads(line) for line in complete if line.strip()]
    if tail.strip():
        # A partial last line is skipped; repair_tail() removes it before the next append.
        with contextlib.suppress(json.JSONDecodeError):
            rows.append(json.loads(tail))
    return rows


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
    model_keys = list(dict.fromkeys(model_keys))  # a repeated key must not double-call
    ids = [c["case_id"] for c in cases]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate case_id in the cases file")
    for case in cases:
        validate_case(case)
    summary = RunSummary()
    done: set[tuple] = set()
    for mk in model_keys:
        path = out_dir / f"{mk}.jsonl"
        if repair_tail(path):
            log(f"repaired a truncated last line in {path}")
        for row in load_rows(path):
            if not client.fake and str(row.get("model_version") or "").startswith("fake:"):
                raise ValueError(
                    f"{path} contains fake-mode rows; refusing to resume a paid run into it"
                )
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
                # Generation settings, recorded per row (A-5, owner decision 2026-12-14).
                "max_output_tokens": max_output_tokens(client.models[mk]),
                "thinking": THINKING_SETTING,
                "system_fingerprint": comp.system_fingerprint,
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
            os.fsync(files[mk].fileno())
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
