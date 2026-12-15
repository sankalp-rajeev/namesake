"""`bench publish`: build publish/hf/ locally from committed files (the default dry run).

The build reads only committed files:
- report/results.json, and through it the exact case file the report was built from
  (verified by sha256, so the card's numbers and the sample come from the same data)
- data/sop_v1.md, and labels/cases_handcheck_60.csv for the label hand-check statement
  and gate
and produces README.md (the data card), sop_v1.md and data/sample.jsonl.

``Build.problems`` lists why the build may not be pushed yet; pushing and making the
dataset public live in ``bench.publish.hub``.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from bench.analysis.inputs import ROOT
from bench.publish.card import render_card
from bench.publish.sample import stratified_sample

DEFAULT_CONFIG = ROOT / "config" / "publish.toml"
BUILD_FILES = ("README.md", "sop_v1.md", "data/sample.jsonl")


class BuildError(ValueError):
    """An input problem that stops the build; the message says what to do."""


@dataclass
class Build:
    files: dict[str, bytes]  # path under the output dir -> bytes
    problems: list[str] = field(default_factory=list)  # reasons the build may not be pushed
    sample_ids: list[str] = field(default_factory=list)
    full_cases: int = 0


def load_publish_config(path: Path | str = DEFAULT_CONFIG) -> dict:
    try:
        return tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise BuildError(f"cannot read publish config {path}: {exc}") from exc


def _resolve(p: str) -> Path:
    path = Path(p)
    return path if path.is_absolute() else ROOT / path


def handcheck_problem(path: Path, cases: dict[str, dict], size: int) -> tuple[tuple | None, str]:
    """((agreed, total) or None, problem or '') for labels/cases_handcheck_60.csv.

    The hand-check is tied to the published case file: the sheet must list ``size`` distinct
    case_ids that are all in it, each with the case's current truth decision (a sheet from
    before a labeler fix and rebuild is stale), and a yes/no in ``agree``.
    """
    if not path.is_file():
        return None, "V-4: the owner's case hand-check is not filled in"
    try:
        rows = list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))))
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        return None, f"V-4: cannot read {path.name}: {exc}"
    rows = [r for r in rows if (r.get("case_id") or "").strip()]
    yes, no = {"yes", "y", "true", "1", "agree"}, {"no", "n", "false", "0", "disagree"}
    marks = [(r.get("agree") or "").strip().lower() for r in rows]
    if not rows or any(m not in yes | no for m in marks):
        return None, "V-4: the owner's case hand-check is not filled in"
    agreed = (sum(m in yes for m in marks), len(marks))
    ids = [r["case_id"].strip() for r in rows]
    if len(set(ids)) != len(ids):
        return agreed, "V-4: the hand-check lists a case more than once"
    unknown = [i for i in ids if i not in cases]
    if unknown:
        return agreed, (
            f"V-4: the hand-check lists cases not in the published case file ({unknown[0]}, …)"
        )
    stale = [
        i
        for i, r in zip(ids, rows, strict=True)
        if (r.get("decision_truth") or "").strip() != cases[i]["truth"]["decision"]
    ]
    if stale:
        return agreed, (
            f"V-4: the hand-check's decision_truth no longer matches the cases ({stale[0]}, …): "
            "recheck after the rebuild"
        )
    if agreed != (size, size):
        return agreed, f"V-4: the hand-check agrees on {agreed[0]} of {agreed[1]}, not all {size}"
    return agreed, ""


def build(cfg: dict) -> Build:
    try:
        return _build(cfg)
    except (KeyError, TypeError) as exc:
        raise BuildError(
            f"report/results.json or config/publish.toml is not in the expected format "
            f"({exc!r}): run `bench report` and check the config"
        ) from exc


def _build(cfg: dict) -> Build:
    ds, inp = cfg["dataset"], cfg["inputs"]
    problems: list[str] = []
    results_path = _resolve(inp["results"])
    if not results_path.is_file():
        raise BuildError(f"{inp['results']} not found: run `bench report` first")
    try:
        results = json.loads(results_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise BuildError(f"cannot read {inp['results']}: {exc}") from exc
    src = results["inputs"]["cases"]
    if src["status"] != "ok":
        raise BuildError(f"the report's case file {src['path']} is {src['status']}")
    try:
        data = _resolve(src["path"]).read_bytes()
    except OSError as exc:
        raise BuildError(f"cannot read the report's case file {src['path']}: {exc}") from exc
    if hashlib.sha256(data).hexdigest() != src["sha256"]:
        raise BuildError(
            f"{src['path']} changed since report/results.json was built: run `bench report`"
        )
    cases = [json.loads(x) for x in data.decode("utf-8").split("\n") if x.strip()]
    sample = stratified_sample(cases, ds["sample_size"], ds["seed"], ds["stratify_factor"])

    # readiness for a push (the dry run builds regardless, for review)
    if len(sample) != ds["sample_size"]:
        problems.append(
            f"sample has {len(sample)} cases, not {ds['sample_size']} "
            f"(the report's case file {src['path']} has only {len(cases)})"
        )
    for key in ("dataset", "pairwise", "factors"):
        if results[key].get("status") != "ok":
            problems.append(f"results: {key} is pending")
    for m, x in results["models"].items():
        if x.get("status") != "ok":
            problems.append(f"results: {m} is pending")
        elif not x.get("complete"):
            problems.append(f"results: {m} is incomplete")
    if results["note_quality"].get("status") != "ok":
        problems.append("results: note quality is pending (grades and human labels)")

    hc_size = inp.get("handcheck_size", 60)
    if inp.get("handcheck"):
        by_id = {c["case_id"]: c for c in cases}
        hc, hc_problem = handcheck_problem(_resolve(inp["handcheck"]), by_id, hc_size)
    else:
        hc, hc_problem = None, "V-4: no hand-check file configured"
    if hc_problem:
        problems.append(hc_problem)
    card = render_card(
        results,
        sample,
        len(cases),
        dict(ds),
        cfg["links"],
        None if hc_problem else hc,
        hc_size,
        model_notes=cfg.get("model_notes", {}),
    )
    try:
        sop = _resolve(inp["sop"]).read_bytes()
    except OSError as exc:
        raise BuildError(f"cannot read the SOP {inp['sop']}: {exc}") from exc
    jsonl = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in sample)
    files = {
        "README.md": card.encode("utf-8"),
        "sop_v1.md": sop,
        "data/sample.jsonl": jsonl.encode("utf-8"),
    }
    return Build(files, problems, [c["case_id"] for c in sample], len(cases))


def check_out_dir(out_dir: Path) -> Path:
    """Refuse output directories where writing could damage the repo: the repo root or any
    ancestor of it, an existing file, or anywhere inside the repo except publish/."""
    out = Path(os.path.realpath(out_dir))
    root = Path(os.path.realpath(ROOT))
    if out == root or root.is_relative_to(out):
        raise BuildError(f"refusing to write to {out_dir}: it is the repo root or above it")
    if out.is_relative_to(root) and not out.is_relative_to(root / "publish"):
        raise BuildError(f"refusing to write to {out_dir}: inside the repo, use publish/…")
    if out.exists() and not out.is_dir():
        raise BuildError(f"refusing to write to {out_dir}: it exists and is not a directory")
    return out


def write(b: Build, out_dir: Path) -> None:
    """Write this build. Only the build's own files are replaced; nothing else in out_dir
    is touched (and uploads include only the build's files)."""
    out = check_out_dir(out_dir)
    if (out / "data").is_symlink():
        raise BuildError(f"refusing to write to {out_dir}: its data/ is a symlink")
    for rel in BUILD_FILES:
        p = out / rel
        if p.is_symlink() or p.is_file():
            p.unlink()
    for rel, data in sorted(b.files.items()):
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def token_from_env() -> str | None:
    tok = os.environ.get("HF_TOKEN", "").strip()
    return tok or None
