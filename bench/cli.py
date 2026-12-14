"""`bench` command line: gen | run | grade | report | publish (PRD §5.5 CLI)."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from bench.config import ROOT
from bench.grade.command import configure as configure_grade

STAGES: dict[str, str] = {
    "gen": "Generate cases (template prose; LLM prose comes in S-2)",
    "run": "Run contestants over cases",
    "grade": "Grade case notes (S-4)",
    "report": "Generate the results report",
    "publish": "Publish the HF dataset and write-up (S-6)",
}


DEFAULT_MODELS = "gemini_flash,gemini_pro,deepseek_flash"


def _stub(stage: str) -> int:
    print(f"bench {stage}: not implemented yet ({STAGES[stage]})", file=sys.stderr)
    return 2


def cmd_gen(args: argparse.Namespace) -> int:
    from bench.gen.build import generate, write_jsonl

    cases = [b.case for b in generate(args.n, args.seed)]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_jsonl(cases, out)
    n_esc = sum(c["truth"]["decision"] == "ESCALATE" for c in cases)
    print(
        f"wrote {len(cases)} cases to {out} ({n_esc} ESCALATE, {len(cases) - n_esc} CLEAR); "
        "prose: template (fallback rate 100%)"
    )
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    import json

    from bench.client import Client
    from bench.config import is_fake, load_budget, load_dotenv, load_models
    from bench.ledger import BudgetExceeded, Ledger, LedgerBusy, UnpricedModel
    from bench.run.runner import run_all

    fake = is_fake()
    if not fake and not args.paid:
        print(
            "Refusing to make paid calls without --paid (set BENCH_FAKE=1 for a free fake run).",
            file=sys.stderr,
        )
        return 2
    if not fake:
        load_dotenv()
    try:
        models = load_models(args.models_config)
        budget = load_budget(args.budget_config)
    except (OSError, ValueError) as exc:
        print(f"invalid run configuration: {exc}", file=sys.stderr)
        return 2
    keys = [k.strip() for k in args.models.split(",") if k.strip()]
    unknown = [k for k in keys if k not in models]
    if not keys:
        print("at least one model is required", file=sys.stderr)
        return 2
    if unknown:
        print(f"unknown model keys: {unknown}", file=sys.stderr)
        return 2
    if not fake:
        if any(models[k].max_output_tokens != 16384 for k in keys):
            print("Paid runs require max_output_tokens=16384 (D-13)", file=sys.stderr)
            return 2
        unpriced = [k for k in keys if models[k].price_in is None or models[k].price_out is None]
        if unpriced:
            print(f"refusing: no configured price for {unpriced} (NFR-1)", file=sys.stderr)
            return 2
    ledger_path = ROOT / ".fake" / "ledger.jsonl" if fake else budget.ledger_path
    if fake and args.out_dir and not Path(args.out_dir).resolve().is_relative_to(ROOT / ".fake"):
        print(
            "fake runs write only under .fake/ (so fake rows never mix with real results)",
            file=sys.stderr,
        )
        return 2
    out_dir = Path(args.out_dir) if args.out_dir else (ROOT / ".fake" / "results" if fake else None)
    if out_dir is None:
        print("--out-dir is required for paid runs", file=sys.stderr)
        return 2
    if out_dir.resolve() == (ROOT / "results/s1").resolve():
        print("Refusing to overwrite the S-1 measurements", file=sys.stderr)
        return 2
    cases = [
        json.loads(x)
        for x in Path(args.cases).read_text(encoding="utf-8").splitlines()
        if x.strip()
    ]
    try:
        ledger = Ledger(ledger_path, budget.caps)
    except LedgerBusy as exc:
        print(f"{exc}; is another bench run going?", file=sys.stderr)
        return 2
    with ledger:
        before = ledger.totals()
        print(
            f"{'FAKE' if fake else 'PAID'} run: {len(cases)} cases × {args.runs} run(s) × {keys}; "
            f"ledger {ledger_path} totals before: "
            + ", ".join(f"{b} ${v:.4f}" for b, v in before.items())
        )
        client = Client(models, ledger, fake=fake)
        try:
            summary = asyncio.run(
                run_all(
                    cases,
                    keys,
                    args.runs,
                    client,
                    out_dir,
                    concurrency=args.concurrency,
                    limit=args.limit,
                    log=lambda line: print(line, flush=True),
                )
            )
        except (UnpricedModel, ValueError) as exc:
            print(f"refusing: {exc}", file=sys.stderr)
            return 2
        after = ledger.totals()
    print(
        f"planned {summary.planned}, skipped (already present) {summary.skipped_existing}, "
        f"written {summary.written} {summary.by_model}, errors {summary.errors}, "
        f"parse failures {summary.parse_failures}, cost ${summary.cost_usd:.4f}, "
        f"wall {summary.wall_seconds:.2f}s"
    )
    print(
        "ledger totals after: "
        + ", ".join(f"{b} ${v:.4f} / cap ${budget.caps[b]:.2f}" for b, v in after.items())
    )
    if summary.budget_exceeded:
        print(f"STOPPED: {BudgetExceeded.__name__}: {summary.budget_exceeded}", file=sys.stderr)
        return 3
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    if args.s1_minimal:
        return _cmd_s1_report(args)
    from bench.analysis.inputs import DEFAULT_CONFIG, load_config
    from bench.analysis.report import build, check, write

    cfg = load_config(
        args.config or DEFAULT_CONFIG,
        cases=args.cases,
        results_dir=args.results_dir,
        grades_dir=args.grades_dir,
        labels=args.labels,
        ledger=args.ledger,
        out_dir=args.out_dir,
        contestants=args.models.split(",") if args.models else None,
    )
    files = build(cfg)
    out_dir = cfg.resolve(cfg.out_dir)
    if args.check:
        problems = check(files, out_dir)
        for p in problems:
            print(f"stale: {cfg.out_dir}/{p}", file=sys.stderr)
        if problems:
            print("report is stale: run `bench report` and commit the result", file=sys.stderr)
            return 1
        print(f"{cfg.out_dir}/ is up to date ({len(files)} files)")
        return 0
    written = write(files, out_dir)
    print(f"wrote {len(written)} files to {Path(cfg.out_dir).as_posix()}/: {', '.join(written)}")
    return 0


def _cmd_s1_report(args: argparse.Namespace) -> int:
    """S-1's minimal report (report/s1_results.md), kept so that file stays reproducible."""
    from bench.analysis.s1_report import render
    from bench.config import load_budget, load_models

    if not (args.cases and args.results_dir and args.out):
        print("--s1-minimal needs --cases, --results-dir and --out", file=sys.stderr)
        return 2
    models = load_models(args.models_config)
    keys = [k.strip() for k in (args.models or DEFAULT_MODELS).split(",") if k.strip()]
    text = render(
        Path(args.cases), Path(args.results_dir), models, load_budget(args.budget_config), keys
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bench", description=__doc__)
    sub = parser.add_subparsers(dest="stage", required=True, metavar="STAGE")
    for name, help_text in STAGES.items():
        sub.add_parser(name, help=help_text)

    g = sub.choices["gen"]
    g.add_argument("--n", type=int, default=300)
    g.add_argument("--seed", type=int, default=20261214)
    g.add_argument("--out", default=str(ROOT / "data/cases/cases_v1.jsonl"))
    g.set_defaults(func=cmd_gen)

    default_models = DEFAULT_MODELS
    r = sub.choices["run"]
    r.add_argument("--cases", required=True)
    r.add_argument("--models", default=default_models)
    r.add_argument("--runs", type=int, required=True, help="runs per case (S-1: 1, S-3: 5)")
    r.add_argument("--out-dir")
    r.add_argument("--concurrency", type=int, default=8, help="per provider (NFR-2)")
    r.add_argument("--limit", type=int, help="at most this many new calls (smoke tests)")
    r.add_argument("--paid", action="store_true", help="required for real (paid) provider calls")
    r.add_argument("--models-config", default=str(ROOT / "config/models.yaml"))
    r.add_argument("--budget-config", default=str(ROOT / "config/budget.yaml"))
    r.set_defaults(func=cmd_run)

    configure_grade(sub.choices["grade"])

    rp = sub.choices["report"]
    rp.add_argument("--config", help="report config (default: config/report.toml)")
    rp.add_argument("--cases", help="override the cases JSONL (repo-relative)")
    rp.add_argument("--results-dir", help="override the results directory (repo-relative)")
    rp.add_argument("--grades-dir", help="override the grades directory (repo-relative)")
    rp.add_argument("--labels", help="override the human note labels CSV (repo-relative)")
    rp.add_argument("--ledger", help="override the cost ledger JSONL (repo-relative)")
    rp.add_argument("--out-dir", help="override the output directory (repo-relative)")
    rp.add_argument("--models", help="comma-separated contestant keys")
    rp.add_argument(
        "--check",
        action="store_true",
        help="regenerate in memory and fail if the committed report differs (V-10)",
    )
    rp.add_argument(
        "--s1-minimal",
        action="store_true",
        help="write S-1's minimal report instead (needs --cases, --results-dir, --out)",
    )
    rp.add_argument("--out", help="output file for --s1-minimal")
    rp.add_argument("--models-config", default=str(ROOT / "config/models.yaml"))
    rp.add_argument("--budget-config", default=str(ROOT / "config/budget.yaml"))
    rp.set_defaults(func=cmd_report)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    func = getattr(args, "func", None)
    return func(args) if func else _stub(args.stage)


if __name__ == "__main__":
    raise SystemExit(main())
