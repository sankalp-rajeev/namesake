"""Load the report's inputs from committed files, tolerating anything missing or malformed.

A problem with one input never raises: it gives that input a non-``ok`` status with a
reason, and the sections that depend on it render as "pending" (FR-4, S-5 brief).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "config" / "report.toml"

DECISIONS = ("ESCALATE", "CLEAR")
IDENTITIES = ("MATCH", "NO_MATCH", "INSUFFICIENT")
# §5.5 factor levels (PRD r5), in contract order (used to order tables and figures).
# identifier_form and subject_role are new in r5; case files built before r5 (S-1's) don't
# have them, so a factor may be absent, but only from every case in the file at once.
FACTOR_LEVELS: dict[str, tuple[str, ...]] = {
    "name_form": ("exact", "transliteration", "reordered", "partial"),
    "name_commonness": ("common", "rare"),
    "identity_condition": ("match", "dob_conflict", "country_conflict", "missing_identifiers"),
    "identifier_form": ("age", "dob", "birth_year", "none"),
    "subject_role": ("accused", "victim", "witness", "associate"),
    "offense": ("predicate", "lookalike", "non_predicate", "none"),
    "recency": ("current", "boundary", "stale"),
    "resolution": ("none", "later_cleared", "partial"),
    "distractor": ("none", "same_name_other_person"),
}


@dataclass(frozen=True)
class ReportConfig:
    cases: str
    results_dir: str
    grades_dir: str
    labels: str
    ledger: str
    out_dir: str
    contestants: tuple[str, ...]
    grader: str
    cross_grader: str
    caps: dict[str, float]
    title: str = "Namesake v0 results"
    runs: int | None = None  # expected runs per case (FR-2: 5); None = whatever is present
    prompt_version: str | None = None  # result rows at this prompt version only
    rubric_version: str | None = None  # grade rows at this rubric version only
    labels_per_contestant: int = 20  # FR-3: 20 notes per contestant
    cross_grader_partial: bool = False  # r8 D-17: the second grader stopped part-way
    thinking_comparison: tuple[str, ...] = ()  # FR-4 (D-16): (thinking on, thinking off)
    suspension: tuple[str, str] | None = None  # r8 D-17: (date, project) of the suspension

    def resolve(self, p: str) -> Path:
        """Paths are relative to the repo root (not the cwd), so output never depends on it."""
        path = Path(p)
        return path if path.is_absolute() else ROOT / path

    def shown(self, p: str) -> str:
        """Display form of a path: repo-relative when inside the repo, so the spelling of an
        override (./results, results/) never changes the output."""
        resolved = Path(os.path.normpath(self.resolve(p)))
        try:
            return resolved.relative_to(ROOT).as_posix()
        except ValueError:
            return resolved.as_posix()


def load_config(path: Path | str = DEFAULT_CONFIG, **overrides) -> ReportConfig:
    raw = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    inp, models, out = raw["inputs"], raw["models"], raw["output"]
    design = raw.get("design", {})
    values = {
        "cases": inp["cases"],
        "results_dir": inp["results_dir"],
        "grades_dir": inp["grades_dir"],
        "labels": inp["labels"],
        "ledger": inp["ledger"],
        "out_dir": out["dir"],
        "title": out.get("title", "Namesake v0 results"),
        "contestants": tuple(models["contestants"]),
        "grader": models["grader"],
        "cross_grader": models["cross_grader"],
        "caps": {str(k): float(v) for k, v in raw["caps"].items()},
        "runs": design.get("runs"),
        "prompt_version": design.get("prompt_version"),
        "rubric_version": design.get("rubric_version"),
        "labels_per_contestant": design.get("labels_per_contestant", 20),
        "cross_grader_partial": bool(models.get("cross_grader_partial", False)),
        "thinking_comparison": tuple(models.get("thinking_comparison", ())),
        "suspension": (
            (
                str(raw["disclosure"]["grading_suspended_on"]),
                str(raw["disclosure"]["grading_suspended_project"]),
            )
            if "disclosure" in raw
            else None
        ),
    }
    for k, v in overrides.items():
        if v is not None:
            values[k] = tuple(v) if k == "contestants" else v
    return ReportConfig(**values)


@dataclass
class Source:
    """One input file and what happened when it was read."""

    path: str  # as configured (relative to the repo root), for display
    status: str = "ok"  # ok | missing | empty | invalid
    detail: str = ""
    sha256: str | None = None
    records: int = 0
    skipped: int = 0  # labels: rows not labelled yet

    @property
    def ok(self) -> bool:
        return self.status == "ok"

    def to_json(self) -> dict:
        return {
            "path": self.path,
            "status": self.status,
            "detail": self.detail,
            "sha256": self.sha256,
            "records": self.records,
            "skipped": self.skipped,
        }


@dataclass
class Inputs:
    cases: list[dict]
    cases_src: Source
    results: dict[str, list[dict]]  # model_key -> rows (empty when not ok)
    results_src: dict[str, Source]
    grades: dict[str, list[dict]]  # grader_key -> rows
    grades_src: dict[str, Source]
    labels: list[dict]
    labels_src: Source
    ledger: list[dict]
    ledger_src: Source
    notes: list[str] = field(default_factory=list)


def _read_bytes(path: Path, shown: str) -> tuple[bytes | None, Source]:
    src = Source(shown)
    if not path.exists():
        src.status, src.detail = "missing", "file not found"
        return None, src
    if not path.is_file():
        src.status, src.detail = "invalid", "not a regular file"
        return None, src
    try:
        data = path.read_bytes()
    except OSError as exc:
        src.status, src.detail = "invalid", f"unreadable: {exc.strerror or exc}"
        return None, src
    src.sha256 = hashlib.sha256(data).hexdigest()
    if not data.strip():
        src.status, src.detail = "empty", "file is empty"
        return None, src
    return data, src


def read_jsonl(path: Path, shown: str) -> tuple[list[dict], Source]:
    data, src = _read_bytes(path, shown)
    if data is None:
        return [], src
    rows: list[dict] = []
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        src.status, src.detail = "invalid", f"not UTF-8: {exc.reason}"
        return [], src
    # split on "\n" only: str.splitlines() also splits on U+2028/U+2029/U+0085, which
    # json.dumps(ensure_ascii=False) leaves raw inside strings (S-1's runner writes that way)
    for lineno, line in enumerate(text.split("\n"), 1):
        line = line.removesuffix("\r")
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except (ValueError, RecursionError) as exc:  # JSONDecodeError is a ValueError
            msg = exc.msg if isinstance(exc, json.JSONDecodeError) else type(exc).__name__
            src.status, src.detail = "invalid", f"line {lineno}: not JSON ({msg})"
            return [], src
        if not isinstance(row, dict):
            src.status, src.detail = "invalid", f"line {lineno}: not a JSON object"
            return [], src
        rows.append(row)
    src.records = len(rows)
    if not rows:
        src.status, src.detail = "empty", "no records"
    return rows, src


def _case_problem(c: dict) -> str | None:
    """The fields the analysis reads from a §5.5 case line; None when usable."""
    if not isinstance(c.get("case_id"), str):
        return "case_id missing"
    t = c.get("truth")
    if not isinstance(t, dict) or t.get("decision") not in DECISIONS:
        return f"{c['case_id']}: truth.decision missing or invalid"
    arts = t.get("articles")
    if not isinstance(arts, list) or not all(
        isinstance(a, dict)
        and isinstance(a.get("evidence_id"), str)
        and a.get("identity") in IDENTITIES
        and isinstance(a.get("risk_relevant"), bool)
        for a in arts
    ):
        return f"{c['case_id']}: truth.articles missing or invalid"
    f = c.get("factors")
    if not isinstance(f, dict):
        return f"{c['case_id']}: factors missing"
    unknown = sorted(set(f) - set(FACTOR_LEVELS))
    if unknown:
        return f"{c['case_id']}: unknown factor(s) {unknown}"
    for k, levels in FACTOR_LEVELS.items():
        if k in f and f[k] not in levels:
            return f"{c['case_id']}: factors.{k} is {f[k]!r}, not one of the §5.5 levels"
    return None


def _number_problem(r: dict, key: str, *, required: bool, ceiling: float = 1e12) -> str | None:
    """A finite number in [0, ceiling) (or null/absent when not required)."""
    v = r.get(key)
    if v is None:
        return f"{key} missing" if required else None
    if isinstance(v, bool) or not isinstance(v, int | float):
        return f"{key} is not a number"
    try:
        ok = math.isfinite(v) and 0 <= v < ceiling
    except OverflowError:
        ok = False
    return None if ok else f"{key} is not a number in [0, {ceiling:g})"


# One call never costs anywhere near $1,000; the ceiling keeps the integer nano-dollar sums
# of the bootstrap (metrics.NANO) far inside int64 for any plausible number of rows.
MAX_COST_PER_CALL_USD = 1000.0


def _result_problem(r: dict) -> str | None:
    if not isinstance(r.get("case_id"), str):
        return "case_id missing"
    if not isinstance(r.get("run_idx"), int) or isinstance(r.get("run_idx"), bool):
        return f"{r.get('case_id')}: run_idx missing or not an integer"
    for key, required, ceiling in (
        ("cost_usd", True, MAX_COST_PER_CALL_USD),
        ("latency_ms", False, 1e12),
    ):
        problem = _number_problem(r, key, required=required, ceiling=ceiling)
        if problem:
            return f"{r['case_id']} run {r['run_idx']}: {problem}"
    return None


def _grade_problem(r: dict) -> str | None:
    if not isinstance(r.get("case_id"), str) or not isinstance(r.get("model_key"), str):
        return "case_id or model_key missing"
    if not isinstance(r.get("run_idx"), int) or isinstance(r.get("run_idx"), bool):
        return f"{r.get('case_id')}: run_idx missing or not an integer"
    if r.get("overall") not in ("PASS", "FAIL"):
        return f"{r.get('case_id')}: overall must be PASS or FAIL"
    return None


def _validate(rows: list[dict], src: Source, check) -> list[dict]:
    if not src.ok:
        return rows
    for i, row in enumerate(rows, 1):
        problem = check(row)
        if problem:
            src.status, src.detail = "invalid", f"record {i}: {problem}"
            return []
    return rows


def read_labels(path: Path, shown: str) -> tuple[list[dict], Source]:
    """labels/notes_human_60.csv: case_id, model_key, run_idx, overall, comment (§5.4).

    Rows with a blank ``overall`` are not labelled yet and are skipped (counted in detail).
    """
    data, src = _read_bytes(path, shown)
    if data is None:
        return [], src
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        src.status, src.detail = "invalid", f"not UTF-8: {exc.reason}"
        return [], src
    # Lenient parsing: the comment column is hand-typed free text. Rows swallowed by a stray
    # quote still show up, because kappa stays provisional until every contestant has its
    # full count of labels.
    reader = csv.DictReader(io.StringIO(text, newline=""))
    need = {"case_id", "model_key", "run_idx", "overall"}
    try:
        records = list(reader)
    except csv.Error as exc:  # unbalanced quote, oversized field, ...
        src.status, src.detail = "invalid", f"line {reader.line_num}: not valid CSV ({exc})"
        return [], src
    if not reader.fieldnames or not need <= set(reader.fieldnames):
        src.status, src.detail = "invalid", f"header must include {sorted(need)}"
        return [], src
    rows, blank = [], 0
    for lineno, rec in enumerate(records, 2):
        if not (rec.get("case_id") or "").strip() and not (rec.get("model_key") or "").strip():
            continue  # an empty spreadsheet row, not an unlabelled note
        overall = (rec.get("overall") or "").strip().upper()
        if not overall:
            blank += 1
            continue
        if overall not in ("PASS", "FAIL"):
            src.status, src.detail = "invalid", f"line {lineno}: overall must be PASS or FAIL"
            return [], src
        try:
            run_idx = int((rec.get("run_idx") or "").strip())
        except ValueError:
            src.status, src.detail = "invalid", f"line {lineno}: run_idx is not an integer"
            return [], src
        rows.append(
            {
                "case_id": (rec.get("case_id") or "").strip(),
                "model_key": (rec.get("model_key") or "").strip(),
                "run_idx": run_idx,
                "overall": overall,
            }
        )
    src.records = len(rows)
    src.skipped = blank
    if blank:
        src.detail = f"{blank} row(s) not labelled yet"
    if not rows:
        src.status = "empty"
        src.detail = src.detail or "no labelled rows"
    return rows, src


def _ledger_problem(r: dict) -> str | None:
    if not isinstance(r.get("bucket"), str):
        return "bucket missing"
    return _number_problem(r, "cost_usd", required=True, ceiling=MAX_COST_PER_CALL_USD)


def load_inputs(cfg: ReportConfig) -> Inputs:
    cases, cases_src = read_jsonl(cfg.resolve(cfg.cases), cfg.shown(cfg.cases))
    cases = _validate(cases, cases_src, _case_problem)
    if cases_src.ok:
        ids = [c["case_id"] for c in cases]
        keysets = {tuple(sorted(c["factors"])) for c in cases}
        if len(set(ids)) != len(ids):
            cases_src.status, cases_src.detail = "invalid", "duplicate case_id"
            cases = []
        elif len(keysets) > 1:
            cases_src.status, cases_src.detail = "invalid", "cases have different factor sets"
            cases = []
    cases = sorted(cases, key=lambda c: c["case_id"])

    results, results_src = {}, {}
    for mk in cfg.contestants:
        path = f"{cfg.results_dir.rstrip('/')}/{mk}.jsonl"
        rows, src = read_jsonl(cfg.resolve(path), cfg.shown(path))
        results[mk] = _validate(rows, src, _result_problem)
        results_src[mk] = src

    grades, grades_src = {}, {}
    for gk in dict.fromkeys((cfg.grader, cfg.cross_grader)):
        path = f"{cfg.grades_dir.rstrip('/')}/{gk}.jsonl"
        rows, src = read_jsonl(cfg.resolve(path), cfg.shown(path))
        grades[gk] = _validate(rows, src, _grade_problem)
        grades_src[gk] = src

    labels, labels_src = read_labels(cfg.resolve(cfg.labels), cfg.shown(cfg.labels))
    ledger, ledger_src = read_jsonl(cfg.resolve(cfg.ledger), cfg.shown(cfg.ledger))
    ledger = _validate(ledger, ledger_src, _ledger_problem)
    return Inputs(
        cases=cases,
        cases_src=cases_src,
        results=results,
        results_src=results_src,
        grades=grades,
        grades_src=grades_src,
        labels=labels,
        labels_src=labels_src,
        ledger=ledger,
        ledger_src=ledger_src,
    )
