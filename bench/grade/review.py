"""Reproducible decision-stratified sample and blind review files (D-7, V-8)."""

import csv
import html
import random
import re
from pathlib import Path

from bench.grade.rubric import CRITERIA
from bench.run.prompt import public_view, sop_text

# FR-3 (r7, D-16): four contestants, 20 human-labelled run-0 notes each (80 in all).
CONTESTANTS = ("gemini_flash", "gemini_pro", "deepseek_flash", "deepseek_flash_nothink")
SHEET = "notes_human_80.csv"
SEED = 20261214
PER_MODEL = 20
HEADER = ["case_id", "model_key", "run_idx", "overall", "comment"]
NoteKey = tuple[str, str, int]


def sample(cases: dict, notes: dict[NoteKey, dict | None]) -> list[NoteKey]:
    """Aim for 10 per decision. Fill a short stratum from the other when necessary."""
    rng = random.Random(SEED)
    selected = []
    for model in CONTESTANTS:
        groups = {"CLEAR": [], "ESCALATE": []}
        for key in sorted(notes):
            if key[1] == model and notes[key] is not None:
                groups[cases[key[0]]["truth"]["decision"]].append(key)
        clear, escalate = groups.values()
        if len(clear) + len(escalate) < PER_MODEL:
            raise ValueError(f"{model} has fewer than {PER_MODEL} reviewable run-0 notes")
        n_clear = max(PER_MODEL - len(escalate), min(len(clear), PER_MODEL // 2))
        selected.extend(rng.sample(clear, n_clear))
        selected.extend(rng.sample(escalate, PER_MODEL - n_clear))
    rng.shuffle(selected)
    return selected


def _sheet(path: Path, selected: list[NoteKey]) -> list[NoteKey]:
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != HEADER:
                raise ValueError(f"unexpected header in {path}")
            keys = [(r["case_id"], r["model_key"], int(r["run_idx"])) for r in reader]
        if keys != selected:
            raise ValueError(f"sample differs from {path}, preserving existing labels")
        return keys
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows((*key, "", "") for key in selected)
    return selected


def _text(value: str) -> str:
    """Display submission text inline without turning it into Markdown controls."""
    plain = html.escape(" ".join(value.splitlines()), quote=False)
    return re.sub(r"([\\`*_\[\]])", r"\\\1", plain)


def _details(fields: dict) -> str:
    return " · ".join(
        f"{key.replace('_', ' ')} {_text(str(value))}" for key, value in fields.items()
    )


def write_review(directory: Path, cases: dict, notes: dict) -> list[NoteKey]:
    selected = sample(cases, notes)
    directory.mkdir(parents=True, exist_ok=True)
    keys = _sheet(directory / SHEET, selected)
    lines = [
        "# Blind note review",
        "",
        f"Use the same row order in `{SHEET}` (excluding the header). "
        "Tick each satisfied criterion. Enter PASS in `overall` only for four ticks, "
        "otherwise enter FAIL. Comments are optional.",
        "",
        "## SOP v1",
        "",
        sop_text(),
    ]
    for index, key in enumerate(keys, 1):
        case = public_view(cases[key[0]])
        note = notes[key]
        lines.extend(
            [
                "",
                f"## Note {index} — {key[0]}",
                "",
                f"**Review date** {case['review_date']}",
                "",
                f"**Customer** {_details(case['customer'])}",
                "",
                f"**Alert** {_details(case['alert'])}",
                "",
            ]
        )
        for article in case["evidence"]:
            lines.extend(
                [
                    f"**{article['evidence_id']} · {article['published_date']} · "
                    f"{_text(article['source'])}** — {_text(article['headline'])}",
                    "",
                    _text(article["body"]),
                    "",
                ]
            )
        citations = ", ".join(map(_text, note["cited_evidence"])) or "(none)"
        lines.extend(
            [
                "**Submitted note**",
                "",
                f"> {_text(note['case_note'])}",
                "",
                f"**Cited evidence** {citations}",
                "",
            ]
        )
        lines.extend(f"- [ ] **{name}** — {rule}" for name, rule in CRITERIA.items())
    view = directory / "notes_view.md"
    content = "\n".join(lines) + "\n"
    if view.exists():
        # Refuse to pair changed submissions with an earlier review, preserving any ticks.
        existing = re.sub(r"(?m)^- \[[xX]\]", "- [ ]", view.read_text(encoding="utf-8"))
        if existing != content:
            raise ValueError(f"review differs from {view}, preserving existing work")
    else:
        view.write_text(content, encoding="utf-8")
    return keys
