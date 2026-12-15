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
import time
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

from bench.client import Client, ProviderHalted
from bench.ledger import BudgetExceeded, estimate_input_tokens, max_output_tokens
from bench.run.preflight import preflight
from bench.run.prompt import PROMPT_VERSION, build_prompt
from bench.schema import RESPONSE_SCHEMA, validate_case

THINKING_SETTING = "default"  # no thinking config sent (A-5; §5.5 r5 value `default`)


def thinking_setting(spec) -> str:
    """What a result row records as `thinking`: the setting sent, or "default" (§5.5)."""
    return spec.thinking if spec.thinking is not None else THINKING_SETTING


def result_key(row: dict) -> tuple:
    return (row["case_id"], row["model_key"], row["run_idx"], row["prompt_version"])


def repair_tail(path: Path) -> bool:
    """Repair an unterminated final line after a crash mid-append."""
    if not path.exists() or path.stat().st_size == 0:
        return False
    data = path.read_bytes()
    if data.endswith(b"\n"):
        return False
    cut = data.rfind(b"\n") + 1
    # Never rewrite the valid prefix. Preserve a complete JSON row missing only LF.
    with path.open("r+b") as f:
        try:
            json.loads(data[cut:])
        except (json.JSONDecodeError, UnicodeDecodeError):
            f.truncate(cut)
        else:
            f.seek(0, os.SEEK_END)
            f.write(b"\n")
    return True


def archive_error_rows(path: Path, prompt_version: str) -> int:
    """Move rows whose provider call failed (`error` set, after FR-6's retries) at
    ``prompt_version`` out of ``path`` into ``<model>.errors.jsonl`` (appended, kept as
    evidence), so the next resume re-plans exactly those keys. Parse failures (FR-8) are model
    answers and stay. The ledger rows of the failed attempts are untouched. Returns the count."""
    rows = load_rows(path)
    failed = [r for r in rows if r.get("error") and r["prompt_version"] == prompt_version]
    if not failed:
        return 0
    archive = path.with_name(path.stem + ".errors.jsonl")
    with archive.open("a", encoding="utf-8") as f:
        for r in failed:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    keep = [r for r in rows if not (r.get("error") and r["prompt_version"] == prompt_version)]
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for r in keep:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)
    return len(failed)


def load_rows(path: Path) -> list[dict]:
    """Rows of a results file. A truncated final line (crash mid-append) is ignored."""
    if not path.exists():
        return []
    lines = path.read_bytes().split(b"\n")
    complete, tail = lines[:-1], lines[-1]
    rows = [json.loads(line) for line in complete if line.strip()]
    if tail.strip():
        # A partial last line is skipped; repair_tail() removes it before the next append.
        with contextlib.suppress(json.JSONDecodeError, UnicodeDecodeError):
            rows.append(json.loads(tail))
    return rows


@dataclass
class RunSummary:
    wall_seconds: float = 0.0
    versions: dict[str, set[str]] = field(default_factory=dict)
    fingerprints: dict[str, set[str]] = field(default_factory=dict)
    planned: int = 0
    skipped_existing: int = 0
    written: int = 0
    errors: int = 0
    parse_failures: int = 0
    cost_usd: float = 0.0
    budget_exceeded: str | None = None
    halted: str | None = None  # FM-11: the first suspension / permission-denied response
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
    preflight_worst_case_unmeasured: bool = False,
    retry_errors: bool = False,
) -> RunSummary:
    start = time.monotonic()
    if runs <= 0 or concurrency <= 0 or (limit is not None and limit < 0):
        raise ValueError("runs and concurrency must be positive, limit must be nonnegative")
    out_dir.mkdir(parents=True, exist_ok=True)
    model_keys = list(dict.fromkeys(model_keys))  # a repeated key must not double-call
    ids = [c["case_id"] for c in cases]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate case_id in the cases file")
    for case in cases:
        validate_case(case)
    summary = RunSummary()

    def observe(row: dict) -> None:
        for name, groups in (
            ("model_version", summary.versions),
            ("system_fingerprint", summary.fingerprints),
        ):
            value = row.get(name)
            if name == "model_version" and not value:
                raise ValueError(f"missing model_version for {result_key(row)}")
            if not value:
                continue
            group = groups.setdefault(row["model_key"], set())
            if value not in group:
                group.add(value)
                if len(group) > 1:
                    log(f"WARNING: mixed {name} for {row['model_key']}: {sorted(group)}")

    done: set[tuple] = set()
    for mk in model_keys:
        path = out_dir / f"{mk}.jsonl"
        if repair_tail(path):
            log(f"repaired a truncated last line in {path}")
        if retry_errors and (moved := archive_error_rows(path, PROMPT_VERSION)):
            log(f"retry-errors: moved {moved} error rows of {mk} to {path.stem}.errors.jsonl")
        for row in load_rows(path):
            if not client.fake and str(row.get("model_version") or "").startswith("fake:"):
                raise ValueError(
                    f"{path} contains fake-mode rows; refusing to resume a paid run into it"
                )
            if (
                client.fake
                and not row.get("error")
                and not str(row["model_version"]).startswith("fake:")
            ):
                raise ValueError(f"{path} contains real rows, refusing to mix with fake results")
            if row["model_key"] != mk or result_key(row) in done:
                raise ValueError(f"unexpected or duplicate result key {result_key(row)}")
            if row["prompt_version"] == PROMPT_VERSION:
                if row.get("max_output_tokens") != max_output_tokens(client.models[mk]) or (
                    row.get("temperature") != temperature
                    or row.get("thinking") != thinking_setting(client.models[mk])
                ):
                    raise ValueError(f"cannot resume with different generation settings in {path}")
                observe(row)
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

    # Build once per case, including for all five repetitions. Fake transport still
    # simulates two independent pools with the Gemini models sharing one limit.
    models = client.configured_models
    prompts = {}
    sizes = {}
    schema = json.dumps(RESPONSE_SCHEMA)
    inputs = defaultdict(list)
    pools = defaultdict(list)
    for run_idx, case, mk in jobs:
        cid = case["case_id"]
        if cid not in prompts:
            prompts[cid] = build_prompt(case)
            sizes[cid] = estimate_input_tokens(*prompts[cid], schema)
        inputs[mk].append(sizes[cid])
        pools[models[mk].provider].append((run_idx, cid, mk))
    try:
        preflight(
            models,
            inputs,
            client.ledger,
            concurrency,
            load_rows,
            log,
            worst_case_unmeasured=preflight_worst_case_unmeasured,
        )
    except BudgetExceeded as exc:
        summary.budget_exceeded = str(exc)
        summary.wall_seconds = time.monotonic() - start
        return summary

    stop = asyncio.Event()
    total = summary.skipped_existing + summary.planned

    def progress() -> None:
        elapsed = time.monotonic() - start
        count = summary.skipped_existing + summary.written
        log(
            f"{count}/{total} rows ({count / max(total, 1):.1%}), "
            f"{summary.errors} errors, {summary.parse_failures} parse failures, "
            f"${summary.cost_usd:.4f}, wall {elapsed:.2f}s"
        )

    async def worker(pool: Iterator[tuple[int, str, str]]) -> None:
        for run_idx, cid, mk in pool:
            if stop.is_set():
                return
            system, user = prompts[cid]
            try:
                comp = await client.complete(
                    mk,
                    system,
                    user,
                    RESPONSE_SCHEMA,
                    temperature=temperature,
                    purpose="contestant",
                    ref=f"{cid}/r{run_idx}/{PROMPT_VERSION}",
                )
            except BudgetExceeded as exc:
                if not stop.is_set():
                    summary.budget_exceeded = str(exc)
                    log(f"BudgetExceeded: {exc}. Stopping; written rows are kept.")
                stop.set()
                return
            except ProviderHalted as exc:
                # FM-11: no row for this key (it stays undone); every other worker stops too.
                if summary.halted is None:
                    summary.halted = str(exc)
                    log(
                        f"HALTED (provider suspension / permission denied): {exc}. No further calls."
                    )
                stop.set()
                return
            row = {
                "case_id": cid,
                "model_key": mk,
                "model_version": comp.model_version,
                "run_idx": run_idx,
                "prompt_version": PROMPT_VERSION,
                "temperature": temperature,
                # Generation settings, recorded per row (A-5, owner decision 2026-12-14).
                "max_output_tokens": max_output_tokens(client.models[mk]),
                "thinking": thinking_setting(client.models[mk]),
                "finish_reason": comp.finish_reason,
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
            observe(row)
            summary.written += 1
            summary.by_model[mk] = summary.by_model.get(mk, 0) + 1
            summary.cost_usd += comp.cost_usd
            summary.errors += comp.error is not None
            summary.parse_failures += comp.parse_error is not None
            if summary.written % 25 == 0 and summary.written != summary.planned:
                progress()

    progress()
    with contextlib.ExitStack() as stack:
        files = {
            mk: stack.enter_context((out_dir / f"{mk}.jsonl").open("a", encoding="utf-8"))
            for mk in model_keys
        }
        async with asyncio.TaskGroup() as group:
            for pending in pools.values():
                # Iterating a single shared iterator assigns each key to one worker.
                pool = iter(pending)
                for _ in range(min(concurrency, len(pending))):
                    group.create_task(worker(pool))
    summary.wall_seconds = time.monotonic() - start
    progress()
    return summary
