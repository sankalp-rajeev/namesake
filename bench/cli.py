"""`bench` command line: gen | run | grade | report | publish (PRD §5.5 CLI)."""

from __future__ import annotations

import argparse
import sys

STAGES: dict[str, str] = {
    "gen": "Generate cases (S-1 template build, S-2 full build)",
    "run": "Run contestants over cases (S-1, S-3)",
    "grade": "Grade case notes (S-4)",
    "report": "Generate report/results.md (S-1 minimal, S-5 full)",
    "publish": "Publish the HF dataset and write-up (S-6)",
}


def _stub(stage: str) -> int:
    print(f"bench {stage}: not implemented yet ({STAGES[stage]})", file=sys.stderr)
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bench", description=__doc__)
    sub = parser.add_subparsers(dest="stage", required=True, metavar="STAGE")
    for name, help_text in STAGES.items():
        sub.add_parser(name, help=help_text)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return _stub(args.stage)


if __name__ == "__main__":
    raise SystemExit(main())
