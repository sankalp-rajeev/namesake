"""`bench report`: build report/results.md, results.json and figures from committed files.

:func:`build` returns every output file as bytes, so writing them and checking them
against the committed copy (``--check``, which CI uses to catch a stale report) use exactly
the same code path.
"""

from __future__ import annotations

import json
from pathlib import Path

from bench.analysis import figures, metrics, numbers, render
from bench.analysis.inputs import ReportConfig, load_inputs

# Files this command owns under the output dir: anything else in figures/ (old formats,
# subfolders) counts as stale. Other files in report/ (e.g. the first run's s1_results.md) are
# left alone.
MANAGED_GLOBS = ("results.md", "results.json", "writeup_numbers.md", "figures/**/*")


def build(cfg: ReportConfig) -> dict[str, bytes]:
    """All report outputs, keyed by path relative to the output directory."""
    results = metrics.compute(load_inputs(cfg), cfg)
    pngs = figures.render_all(results)
    md = render.render(results, set(pngs))
    out = {
        "results.json": (
            json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        ).encode("utf-8"),
        "results.md": md.encode("utf-8"),
        "writeup_numbers.md": numbers.writeup_numbers(results).encode("utf-8"),
    }
    out.update({f"{render.FIG_DIR}/{name}": data for name, data in pngs.items()})
    return out


def _existing(out_dir: Path) -> set[str]:
    found: set[str] = set()
    for pattern in MANAGED_GLOBS:
        found |= {
            p.relative_to(out_dir).as_posix()
            for p in out_dir.glob(pattern)
            if p.is_file() and p.name != ".gitkeep"
        }
    return found


def write(files: dict[str, bytes], out_dir: Path) -> list[str]:
    """Write the outputs and delete managed files that are no longer produced."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in sorted(_existing(out_dir) - set(files)):
        (out_dir / stale).unlink()
    figs = out_dir / "figures"
    if figs.is_dir():  # drop now-empty subfolders, deepest first
        for d in sorted((p for p in figs.rglob("*") if p.is_dir()), reverse=True):
            if not any(d.iterdir()):
                d.rmdir()
    for rel, data in sorted(files.items()):
        path = out_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)
    return sorted(files)


def check(files: dict[str, bytes], out_dir: Path) -> list[str]:
    """Differences between a fresh build and the files in out_dir (empty = up to date)."""
    problems = []
    for rel in sorted(set(files) | _existing(out_dir)):
        path = out_dir / rel
        if rel not in files:
            problems.append(f"{rel}: committed but no longer produced")
        elif not path.exists():
            problems.append(f"{rel}: missing (not generated or not committed)")
        elif path.read_bytes() != files[rel]:
            problems.append(f"{rel}: differs from a fresh regeneration")
    return problems
