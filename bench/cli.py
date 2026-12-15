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
    "publish": "Build the HF dataset (dry run) or push it (--push, owner only)",
}


# FR-2 (r7, D-16): the four contestants. The S-1 / V-14 minimal reports keep the original three,
# so report/s1_results.md and report/s2_calibration*.md stay reproducible.
DEFAULT_MODELS = "gemini_flash,gemini_pro,deepseek_flash,deepseek_flash_nothink"
S1_REPORT_MODELS = "gemini_flash,gemini_pro,deepseek_flash"


def _stub(stage: str) -> int:
    print(f"bench {stage}: not implemented yet ({STAGES[stage]})", file=sys.stderr)
    return 2


def cmd_gen(args: argparse.Namespace) -> int:
    from bench.gen.build import generate, plan_cases, render_case, write_jsonl

    if args.handcheck:
        return cmd_handcheck(args)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.prose == "template":
        cases = [b.case for b in generate(args.n, args.seed)]
        write_jsonl(cases, out)
        n_esc = sum(c["truth"]["decision"] == "ESCALATE" for c in cases)
        print(
            f"wrote {len(cases)} cases to {out} ({n_esc} ESCALATE, {len(cases) - n_esc} CLEAR); "
            "prose: template"
        )
        return 0

    from bench.client import Client
    from bench.config import is_fake, load_budget, load_dotenv, load_models
    from bench.gen import llm_prose
    from bench.ledger import BudgetExceeded, Ledger, LedgerBusy

    fake = is_fake()
    plans = plan_cases(args.n, args.seed)
    cache_path = ROOT / ".fake" / "prose_cache.jsonl" if fake else llm_prose.CACHE_PATH
    cache = llm_prose.ProseCache(cache_path)
    client = ledger = None
    if args.paid or fake:
        if not fake:
            load_dotenv()
        budget = load_budget(args.budget_config)
        ledger_path = ROOT / ".fake" / "ledger.jsonl" if fake else budget.ledger_path
        try:
            ledger = Ledger(ledger_path, budget.caps)
        except LedgerBusy as exc:
            print(f"{exc}; is another bench process running?", file=sys.stderr)
            return 2
        client = Client(load_models(args.models_config), ledger, fake=fake)
    try:
        results = asyncio.run(llm_prose.write_all(plans, client, cache))
    except llm_prose.CacheMiss as exc:
        print(
            f"prose cache miss ({exc}); rerun with --paid to call {llm_prose.PROSE_MODEL_KEY}",
            file=sys.stderr,
        )
        return 2
    except BudgetExceeded as exc:
        print(f"STOPPED: BudgetExceeded: {exc}", file=sys.stderr)
        return 3
    finally:
        if ledger is not None:
            ledger.close()
    cases = [render_case(p, r.texts, r.prose_model) for p, r in zip(plans, results, strict=True)]
    write_jsonl(cases, out)
    fallback = sum(r.fallback for r in results)
    n_esc = sum(c["truth"]["decision"] == "ESCALATE" for c in cases)
    articles = sum(len(p.drafts) for p in plans)
    print(f"wrote {len(cases)} cases to {out} ({n_esc} ESCALATE, {len(cases) - n_esc} CLEAR)")
    print(
        f"prose: {llm_prose.PROSE_MODEL_KEY} for {len(cases) - fallback} cases, template fallback "
        f"for {fallback} ({100 * fallback / len(cases):.1f}% of cases; FR-9 target <= 10%); "
        f"{articles} articles, {sum(r.attempts for r in results)} attempts in total"
    )
    for p, r in zip(plans, results, strict=True):
        if r.fallback:
            print(f"  fallback FCB-{p.index:04d}: {r.problems[:3]}")
    return 0


def cmd_handcheck(args: argparse.Namespace) -> int:
    import json

    from bench.gen import handcheck

    src = Path(args.handcheck).resolve()  # relative paths are relative to the cwd
    cases = [json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()]
    chosen = handcheck.select(cases, 60)
    labels = ROOT / "labels"
    try:
        wrote = handcheck.write_sheet(chosen, labels / "cases_handcheck_60.csv")
    except handcheck.FilledSheetError as exc:
        print(exc, file=sys.stderr)
        return 2
    view = handcheck.render_view(chosen, src.relative_to(ROOT).as_posix())
    (labels / "cases_handcheck_60.md").write_text(view, encoding="utf-8", newline="\n")
    cov = handcheck.coverage(chosen)
    n_esc = sum(c["truth"]["decision"] == "ESCALATE" for c in chosen)
    print(
        f"hand-check: {len(chosen)} cases ({n_esc} ESCALATE); smallest level coverage "
        f"{min(cov.values())}; "
        + (
            "wrote labels/cases_handcheck_60.csv and .md"
            if wrote
            else "kept the filled labels/cases_handcheck_60.csv (same cases and decisions); "
            "wrote .md"
        )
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
    if out_dir.resolve() == (ROOT / "archive/results/s1").resolve():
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
                    preflight_worst_case_unmeasured=args.preflight_worst_case_unmeasured,
                    retry_errors=args.retry_errors,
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
    if summary.halted:
        print(f"HALTED (FM-11): {summary.halted}", file=sys.stderr)
        return 4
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
    keys = [k.strip() for k in (args.models or S1_REPORT_MODELS).split(",") if k.strip()]
    from bench.run.prompt import PROMPT_VERSION

    text = render(
        Path(args.cases),
        Path(args.results_dir),
        models,
        load_budget(args.budget_config),
        keys,
        prompt_version=args.prompt_version or PROMPT_VERSION,
        kind=args.kind,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {out}")
    return 0


def cmd_publish(args: argparse.Namespace) -> int:
    from bench.publish import build as pub
    from bench.publish import hub

    try:
        cfg = pub.load_publish_config(args.config or pub.DEFAULT_CONFIG)
        if args.check_writeup:
            return _check_writeup(cfg)
        ds = cfg["dataset"]
        ds["repo_id"], ds["revision_tag"], cfg["output"]["dir"]  # noqa: B018 (fail early)
        if args.make_public:
            token = pub.token_from_env()
            if not token:
                print("refusing: HF_TOKEN is not set in the environment", file=sys.stderr)
                return 2
            res = hub.make_public(ds["repo_id"], ds["revision_tag"], token)
            if res["was_public"]:
                print(
                    f"{ds['repo_id']} was already public but untagged: tagged {res['tag']} at "
                    f"{res['commit']}: {res['url']}"
                )
            else:
                print(
                    f"{ds['repo_id']} is now public, tagged {res['tag']} at {res['commit']}: "
                    f"{res['url']}"
                )
            return 0
        b = pub.build(cfg)
        shown = args.out_dir or cfg["output"]["dir"]
        out_dir = pub.check_out_dir(Path(shown) if Path(shown).is_absolute() else ROOT / shown)
        pub.write(b, out_dir)
    except (pub.BuildError, hub.PublishError) as exc:
        print(f"bench publish: {exc}", file=sys.stderr)
        return 2
    except KeyError as exc:
        print(f"bench publish: config/publish.toml is missing {exc}", file=sys.stderr)
        return 2
    print(
        f"built {shown}/: {', '.join(sorted(b.files))}; "
        f"sample {len(b.sample_ids)} of {b.full_cases} cases"
    )
    for p in b.problems:
        print(f"not ready to push: {p}", file=sys.stderr)
    if not args.push:
        print(
            f"dry run: nothing sent to Hugging Face. Review {shown}/README.md; the owner pushes "
            "with `bench publish --push` (HF_TOKEN in the environment)."
        )
        return 0
    if b.problems:
        print("refusing to push: the build is not ready (see above)", file=sys.stderr)
        return 3
    token = pub.token_from_env()
    if not token:
        print("refusing to push: HF_TOKEN is not set in the environment", file=sys.stderr)
        return 2
    try:
        res = hub.push(out_dir, sorted(b.files), ds["repo_id"], ds["revision_tag"], token)
    except hub.PublishError as exc:
        print(f"bench publish: {exc}", file=sys.stderr)
        return 2
    print(
        f"pushed to {ds['repo_id']} ({'created' if res['repo'] == 'created' else 'updated'}, "
        f"PRIVATE): {res['url']}"
    )
    if res["was_public"]:
        print(
            f"WARNING: {ds['repo_id']} was public"
            + (f" (published as {', '.join(res['earlier_tags'])})" if res["earlier_tags"] else "")
            + " and is now PRIVATE until you run `bench publish --make-public`.",
            file=sys.stderr,
        )
    print(
        "Review it on Hugging Face, then make it public with `bench publish --make-public` "
        f"(tags the reviewed commit as {ds['revision_tag']})."
    )
    return 0


def _check_writeup(cfg: dict) -> int:
    from bench.publish.writeup import check_writeup

    inp = cfg["inputs"]

    def path(k: str) -> Path:
        p = Path(inp[k])
        return p if p.is_absolute() else ROOT / p

    if not path("writeup").is_file():
        print(f"{inp['writeup']} does not exist yet: nothing to check")
        return 0
    missing = [inp[k] for k in ("writeup_numbers", "results_md") if not path(k).is_file()]
    if missing:
        print(
            f"cannot check the write-up: {', '.join(missing)} missing (run `bench report`)",
            file=sys.stderr,
        )
        return 2
    try:
        texts = [
            path(k).read_text(encoding="utf-8")
            for k in ("writeup", "writeup_numbers", "results_md")
        ]
    except (OSError, UnicodeDecodeError) as exc:
        print(f"cannot read the write-up or its sources: {exc}", file=sys.stderr)
        return 2
    bad = check_writeup(*texts, extra=tuple(cfg.get("writeup", {}).get("extra_numbers", ())))
    for b in bad:
        print(
            f"{inp['writeup']} {b}: not in {inp['writeup_numbers']} or {inp['results_md']}",
            file=sys.stderr,
        )
    if bad:
        return 1
    print(f"{inp['writeup']}: every number is traceable to report/results.json")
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
    g.add_argument("--prose", choices=("template", "llm"), default="template")
    g.add_argument(
        "--handcheck",
        metavar="CASES_JSONL",
        help="write the stratified 60-case hand-check sheet and view for these cases",
    )
    g.add_argument("--paid", action="store_true", help="allow paid prose calls for cache misses")
    g.add_argument("--models-config", default=str(ROOT / "config/models.yaml"))
    g.add_argument("--budget-config", default=str(ROOT / "config/budget.yaml"))
    g.set_defaults(func=cmd_gen)

    default_models = DEFAULT_MODELS
    r = sub.choices["run"]
    r.add_argument("--cases", required=True)
    r.add_argument("--models", default=default_models)
    r.add_argument(
        "--runs", type=int, required=True, help="runs per case (S-1: 1, S-3: 3 per D-15)"
    )
    r.add_argument("--out-dir")
    r.add_argument("--concurrency", type=int, default=8, help="per provider (NFR-2)")
    r.add_argument("--limit", type=int, help="at most this many new calls (smoke tests)")
    r.add_argument(
        "--preflight-worst-case-unmeasured",
        action="store_true",
        help="budget models with no token measurements at their worst case instead of "
        "refusing them (probe runs only; S-3 keeps the refusal)",
    )
    r.add_argument(
        "--retry-errors",
        action="store_true",
        help="move rows whose provider call failed (error set) to <model>.errors.jsonl and "
        "call those keys again; parse failures are kept (FR-8)",
    )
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
    rp.add_argument(
        "--prompt-version",
        default=None,
        help="--s1-minimal: rows at this prompt version (default: current)",
    )
    rp.add_argument(
        "--kind",
        choices=("s1", "calibration"),
        default="s1",
        help="--s1-minimal: 's1' (S-1 report) or 'calibration' (V-14 per-factor report)",
    )
    rp.add_argument("--models-config", default=str(ROOT / "config/models.yaml"))
    rp.add_argument("--budget-config", default=str(ROOT / "config/budget.yaml"))
    rp.set_defaults(func=cmd_report)

    pb = sub.choices["publish"]
    pb.add_argument("--config", help="publish config (default: config/publish.toml)")
    pb.add_argument("--out-dir", help="override the output directory (repo-relative)")
    pb.add_argument(
        "--push",
        action="store_true",
        help="upload to Hugging Face as PRIVATE (owner only; needs HF_TOKEN). Default: dry run",
    )
    pb.add_argument(
        "--make-public",
        action="store_true",
        help="after reviewing the private dataset on the Hub: tag it and make it public",
    )
    pb.add_argument(
        "--check-writeup",
        action="store_true",
        help="fail if docs/writeup.md has a number not traceable to report/results.json",
    )
    pb.set_defaults(func=cmd_publish)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    func = getattr(args, "func", None)
    return func(args) if func else _stub(args.stage)


if __name__ == "__main__":
    raise SystemExit(main())
