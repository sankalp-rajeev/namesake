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

To grade S-1's real contestant notes offline, run

```bash
env -u PYTHONPATH BENCH_FAKE=1 uv run bench grade --cases data/cases/s1_cases_30.jsonl \
  --results-dir results/s1 --grades-dir .fake/r5-s1/grades --labels-dir .fake/r5-s1/labels
```

Fake outputs stay under `.fake/`. Rerun with the same files to resume. Use fresh
directories for a different set of submissions. Real grading requires owner approval
and `--paid`. The shared client records the cost of each call.

[The grader config](config/grader.toml) selects Gemini Flash for run 0. DeepSeek Flash
cross-grades the 60 notes in the review sheet. Both request temperature zero and record
`temperature_applied` as `"ignored"` per the [Gemini Flash guide](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-3-8-flash)
and [DeepSeek's default thinking mode](https://api-docs.deepseek.com/guides/thinking_mode/).

After run 0 is complete, `bench grade --labels-only` prepares the review without
calling a model. Outside fake mode it reads `results/` and writes `labels/`. Read
`notes_view.md` in order and enter PASS or FAIL in `notes_human_60.csv` before looking
at either grader's output. A PASS requires all four criteria. Keep the original row
order and keys when saving the CSV.
