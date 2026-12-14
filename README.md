# Namesake

An adverse-media alert triage benchmark for LLMs. Work in progress (v0); see [docs/PRD.md](docs/PRD.md) and [PROGRESS.md](PROGRESS.md).

All people, companies and news outlets in this repository are fictional.

```bash
uv sync                          # install
BENCH_FAKE=1 uv run pytest -q    # test (no network, no cost)
uv run bench --help              # stages: gen | run | grade | report | publish
```

Code: MIT. Data: CC BY 4.0.
