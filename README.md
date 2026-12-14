# Namesake

An adverse-media alert triage benchmark for LLMs. Work in progress (v0); see [docs/PRD.md](docs/PRD.md) and [PROGRESS.md](PROGRESS.md).

All people, companies and news outlets in this repository are fictional.

```bash
uv sync                          # install
BENCH_FAKE=1 uv run pytest -q    # test (no network, no cost)
uv run bench --help              # stages: gen | run | grade | report | publish
```

Code: MIT. Data: CC BY 4.0.

## Grading notes

Run from the repository root. The S-4 build uses an offline client until S-1 merges.
To grade fake contestant results, run the following command with one JSONL file per
contestant in `.fake/results/`.

```bash
env -u PYTHONPATH BENCH_FAKE=1 uv run bench grade --cases data/cases/cases_v1.jsonl
```

Fake output stays under `.fake/grades/` and `.fake/labels/`. Use `--results-dir`,
`--grades-dir` and `--labels-dir` for a separate fixture. Rerun with the same files
to resume. Use fresh directories for a different set of submissions.

Once all three run-0 result files are complete, `bench grade --labels-only` can
prepare the review without calling a model. Outside fake mode it reads `results/`
and writes `labels/`. Read `notes_view.md` in order and enter PASS or FAIL in
`notes_human_60.csv` before looking at either grader's output. A PASS requires
all four criteria. Keep the original row order and keys when saving the CSV.

The primary grader comes from `grader_key` in [config/grader.toml](config/grader.toml).
The r4 default is `gemini_pro`. To test `gemini_flash`, use a separate TOML file
with `grader_key = "gemini_flash"` and pass its path to `--grader-config`.
`deepseek_flash` always cross-grades just the human sample.

Both graders request temperature zero. The ledger's `ref` identifies the contestant
submission and rubric and records `requested_temperature=0/temperature=ignored`.
This reflects documented behavior for [Flash](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-3-8-flash),
[Argon](https://docs.cloud.google.com/gemini/platform/models/gemini/4-argon)
and [DeepSeek in default thinking mode](https://api-docs.deepseek.com/guides/thinking_mode/).
Zero does not guarantee deterministic grades. The temporary offline client writes these
references to `fake-ledger.log` in the grades directory. Missing submissions make no call.
