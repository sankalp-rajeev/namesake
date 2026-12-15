"""Grade run 0 with the configured grader and cross-grade only the human sample (FR-3, D-7)."""

import asyncio
import fcntl
import json
import tomllib
from collections.abc import Iterator
from pathlib import Path

from bench.grade.review import CONTESTANTS, PER_MODEL, NoteKey, write_review
from bench.grade.rubric import RESPONSE_SCHEMA, RUBRIC_VERSION, score
from bench.run.prompt import build_grade_prompt

GRADER_CONFIG = Path(__file__).resolve().parents[2] / "config/grader.toml"
CROSS_GRADER = "deepseek_flash"
REQUESTED_TEMPERATURE = 0

# Verified for the configured Gemini models and DeepSeek's default thinking mode.
# Recheck the provider docs before changing model IDs or thinking settings.
EFFECTIVE_TEMPERATURE = {
    "gemini_pro": "ignored",
    "gemini_flash": "ignored",
    CROSS_GRADER: "ignored",
}


def load_grader_key(path: Path) -> str:
    with path.open("rb") as f:
        key = tomllib.load(f).get("grader_key")
    if not isinstance(key, str) or key not in EFFECTIVE_TEMPERATURE or key == CROSS_GRADER:
        raise ValueError(f"invalid primary grader_key in {path}: {key!r}")
    return key


def rows(path: Path) -> Iterator[dict]:
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def load_inputs(cases_path: Path, results_dir: Path) -> tuple[dict, dict[NoteKey, dict | None]]:
    cases = {}
    for case in rows(cases_path):
        if case["case_id"] in cases:
            raise ValueError(f"duplicate case {case['case_id']}")
        cases[case["case_id"]] = case
    if not cases:
        raise ValueError("empty case file")

    notes = {}
    for model in CONTESTANTS:
        for row in rows(results_dir / f"{model}.jsonl"):
            if row["run_idx"] != 0:
                continue
            key = (row["case_id"], row["model_key"], 0)
            if key in notes or key[0] not in cases or key[1] != model:
                raise ValueError(f"duplicate or unexpected run-0 result {key}")
            parsed = row["parsed"]
            if parsed is not None and (
                not isinstance(parsed, dict)
                or not isinstance(parsed.get("case_note"), str)
                or not isinstance(parsed.get("cited_evidence"), list)
                or not all(isinstance(item, str) for item in parsed["cited_evidence"])
            ):
                raise ValueError(f"invalid parsed note for {key}")
            notes[key] = parsed
    return cases, notes


def completed(path: Path, grader: str, *, fake: bool) -> set[NoteKey]:
    done = set()
    if path.exists():
        for row in rows(path):
            if row["grader_key"] != grader:
                raise ValueError(f"unexpected grader in {path}")
            if row["rubric_version"] == RUBRIC_VERSION:
                if row.get("temperature_applied") != EFFECTIVE_TEMPERATURE[grader]:
                    raise ValueError(f"incompatible grade settings in {path}")
                version = row["grader_version"]
                if version and version.startswith("fake:") != fake:
                    raise ValueError(f"cannot mix real and fake grades in {path}")
                key = (row["case_id"], row["model_key"], row["run_idx"])
                if key in done:
                    raise ValueError(f"duplicate grade {key} in {path}")
                done.add(key)
    return done


async def grade_one(client, grader: str, key: NoteKey, case: dict, note: dict | None) -> dict:
    if note is None:
        # No contestant submission to evaluate. Never send raw or unparsed output.
        criteria, overall, error = score(None, "missing parsed contestant response")
        version, cost = None, 0.0
    else:
        system, user = build_grade_prompt(case, note)
        response = await client.complete(
            grader,
            system,
            user,
            RESPONSE_SCHEMA,
            temperature=REQUESTED_TEMPERATURE,
            purpose="grader",
            ref=f"{key[0]}/{key[1]}/r{key[2]}/{RUBRIC_VERSION}",
        )
        criteria, overall, error = score(response.parsed, response.error or response.parse_error)
        version, cost = response.model_version, response.cost_usd
    return {
        "case_id": key[0],
        "model_key": key[1],
        "run_idx": key[2],
        "grader_key": grader,
        "grader_version": version,
        "temperature_applied": EFFECTIVE_TEMPERATURE[grader],
        "rubric_version": RUBRIC_VERSION,
        "criteria": criteria,
        "overall": overall,
        "cost_usd": cost,
        "error": error,
    }


async def grade_all(
    client,
    cases_path: Path,
    results_dir: Path,
    grades_dir: Path,
    labels_dir: Path,
    *,
    grader_config: Path = GRADER_CONFIG,
    concurrency: int = 8,
) -> None:
    """Grades up to ``concurrency`` notes at once (the runner's per-provider limit, NFR-2).
    Each row is appended as soon as its grade returns, so an interruption keeps every finished
    grade; the next call resumes with the rest. Row order in the file follows completion."""
    if concurrency <= 0:
        raise ValueError("concurrency must be positive")
    grader_key = load_grader_key(grader_config) if client is not None else None
    cases, notes = load_inputs(cases_path, results_dir)
    # Don't freeze the sample while S-3 is still producing run 0.
    if len(cases) >= PER_MODEL and len(notes) == len(cases) * len(CONTESTANTS):
        sample = write_review(labels_dir, cases, notes)
    else:
        sample = []
        if client is None:
            raise ValueError("need complete run 0 with at least 20 notes per contestant")
        print("Insufficient run-0 data. Deferring the human sheet and cross-grading.")
    if client is None:  # --labels-only does not reserve the ledger during S-3.
        return
    grades_dir.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(concurrency)  # the two passes run one after the other
    for grader, keys in ((grader_key, sorted(notes)), (CROSS_GRADER, sample)):
        if not keys:
            continue
        path = grades_dir / f"{grader}.jsonl"
        written = errors = 0
        cost = 0.0
        with path.open("a", encoding="utf-8") as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            done = completed(path, grader, fake=client.fake)
            if not done.issubset(keys):
                raise ValueError(f"unexpected grade keys in {path}, check the input files")

            async def one(key: NoteKey, grader: str = grader) -> dict | BaseException:
                async with sem:
                    try:
                        return await grade_one(client, grader, key, cases[key[0]], notes[key])
                    except Exception as exc:  # surfaced after every other grade is written
                        return exc

            todo = [key for key in keys if key not in done]
            failure: BaseException | None = None
            for next_row in asyncio.as_completed([one(key) for key in todo]):
                row = await next_row
                if isinstance(row, BaseException):
                    failure = failure or row
                    continue
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                written += 1
                errors += row["error"] is not None
                cost += row["cost_usd"]
            if failure is not None:
                print(f"{grader} wrote {written} before stopping on: {failure!r}")
                raise failure
        print(
            f"{grader} wrote {written}, skipped {len(keys) - written}, "
            f"errors {errors}, cost ${cost:.4f}"
        )
