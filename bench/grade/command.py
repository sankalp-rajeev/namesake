"""CLI wiring for bench grade."""

import argparse
import asyncio
import sys
from pathlib import Path

from bench.client import ProviderHalted
from bench.config import ROOT, is_fake, load_budget, load_dotenv, load_models
from bench.grade.runner import GRADER_CONFIG, grade_all, load_grader_key
from bench.ledger import BudgetExceeded, Ledger, LedgerBusy, UnpricedModel


def configure(parser: argparse.ArgumentParser) -> None:
    root = ROOT / ".fake" if is_fake() else ROOT
    parser.add_argument(
        "--labels-only", action="store_true", help="prepare the blind review without any calls"
    )
    parser.add_argument("--paid", action="store_true", help="required for real provider calls")
    parser.add_argument("--grader-config", type=Path, default=GRADER_CONFIG)
    parser.add_argument("--cases", type=Path, default=ROOT / "data/cases/cases_v1.jsonl")
    parser.add_argument("--results-dir", type=Path, default=root / "results")
    parser.add_argument("--grades-dir", type=Path, default=root / "grades")
    parser.add_argument("--labels-dir", type=Path, default=root / "labels")
    parser.add_argument(
        "--human-sheet",
        type=Path,
        default=root / "labels/notes_human_80.csv",
        help="D-17: the graded sample must contain exactly these labelled notes (checked "
        "before any call)",
    )
    parser.add_argument(
        "--concurrency", type=int, default=8, help="grades in flight at once (NFR-2 limit)"
    )
    parser.set_defaults(func=cmd_grade)


def cmd_grade(args: argparse.Namespace) -> int:
    from bench.client import Client

    fake = is_fake()
    if not (fake or args.labels_only or args.paid):
        print(
            "Real grading requires --paid. Use BENCH_FAKE=1 for offline grading.", file=sys.stderr
        )
        return 2
    if fake and any(
        not path.resolve().is_relative_to(ROOT / ".fake")
        for path in (args.grades_dir, args.labels_dir)
    ):
        print("Fake grades and labels must stay under .fake/", file=sys.stderr)
        return 2

    def run(client: Client | None) -> None:
        asyncio.run(
            grade_all(
                client,
                args.cases,
                args.results_dir,
                args.grades_dir,
                args.labels_dir,
                grader_config=args.grader_config,
                concurrency=args.concurrency,
                human_sheet=args.human_sheet if args.human_sheet.exists() else None,
            )
        )

    try:
        if args.labels_only:
            run(None)
            return 0
        budget = load_budget()
        models = load_models()
        grader = load_grader_key(args.grader_config)
        if not fake and models[grader].provider == "vertex":
            # Google suspended the project during grading; no Gemini calls of any kind.
            print(
                f"refusing: {grader} is a Gemini model; no Gemini calls (FM-11, D-17)",
                file=sys.stderr,
            )
            return 2
        if not fake:
            if any(spec.max_output_tokens != 16384 for spec in models.values()):
                raise ValueError("paid grading requires r5 max_output_tokens (16384)")
            load_dotenv()
        ledger_path = ROOT / ".fake/ledger.jsonl" if fake else budget.ledger_path
        with Ledger(ledger_path, budget.caps) as ledger:
            run(Client(models, ledger, fake=fake))
    except ProviderHalted as exc:
        print(f"bench grade: HALTED (FM-11): {exc}", file=sys.stderr)
        return 4
    except BudgetExceeded as exc:
        print(f"bench grade: {exc}", file=sys.stderr)
        return 3
    except (OSError, ValueError, KeyError, LedgerBusy, UnpricedModel) as exc:
        print(f"bench grade: {exc}", file=sys.stderr)
        return 2
    return 0
