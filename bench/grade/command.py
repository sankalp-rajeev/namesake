"""CLI wiring for bench grade."""

import argparse
import asyncio
import os
import sys
from pathlib import Path

from bench.grade._fake import FakeClient
from bench.grade.runner import GRADER_CONFIG, grade_all


def configure(parser: argparse.ArgumentParser) -> None:
    root = Path(".fake") if os.environ.get("BENCH_FAKE") == "1" else Path(".")
    parser.add_argument(
        "--labels-only", action="store_true", help="prepare the blind review without any calls"
    )
    parser.add_argument("--grader-config", type=Path, default=GRADER_CONFIG)
    parser.add_argument("--cases", type=Path, default=Path("data/cases/cases_v1.jsonl"))
    parser.add_argument("--results-dir", type=Path, default=root / "results")
    parser.add_argument("--grades-dir", type=Path, default=root / "grades")
    parser.add_argument("--labels-dir", type=Path, default=root / "labels")
    parser.set_defaults(func=cmd_grade)


def cmd_grade(args: argparse.Namespace) -> int:
    if not args.labels_only and os.environ.get("BENCH_FAKE") != "1":
        print("bench grade requires BENCH_FAKE=1 until the S-1 client lands.", file=sys.stderr)
        return 2
    client = None if args.labels_only else FakeClient(args.grades_dir / "fake-ledger.log")
    try:
        asyncio.run(
            grade_all(
                client,
                args.cases,
                args.results_dir,
                args.grades_dir,
                args.labels_dir,
                grader_config=args.grader_config,
            )
        )
    except (OSError, ValueError, KeyError) as exc:
        print(f"bench grade: {exc}", file=sys.stderr)
        return 2
    return 0
