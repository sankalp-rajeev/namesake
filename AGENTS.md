# AGENTS.md — instructions for coding agents

**Source of truth:** [docs/PRD.md](docs/PRD.md) (approved r7, hash `4c23d08ffb35`).
**Current state:** [PROGRESS.md](PROGRESS.md). Handoff notes: [docs/HANDOFF.md](docs/HANDOFF.md).

## Start of every session
Read in this order (PRD §9.5):
1. docs/PRD.md
2. PROGRESS.md
3. `git log --oneline -20`
4. `uv sync && BENCH_FAKE=1 uv run pytest -q`

## Rules
- Do not edit docs/PRD.md. A change to scope, the SOP or the §5.5 contracts needs a PRD revision approved by the owner.
- One slice per branch (`s0-bootstrap`, `s1-end-to-end`, `s2-dataset`, …). PRs list their FR/V IDs and paste evidence. Squash merge, conventional commits.
- A slice is done only when its V-IDs pass and PROGRESS.md is updated.
- `truth`, `factors` and `generator` never reach a model. `bench/run/prompt.py` is the only place model input is built (FM-2, V-5).
- Labels come from the pure SOP labeler, never from a model (D-1).
- Every paid call goes through `bench/client` and the ledger. Caps: $55 Google, $5 DeepSeek including in-flight reservations, max_output_tokens 16,384 (NFR-1, D-13). Never raise a cap without the owner.
- Ask the owner before any paid call. Tests and CI run with `BENCH_FAKE=1` and make no network calls.
- If your PR changes any report input (data/cases, results/, grades/, labels/, ledger/), run `uv run bench report` and commit the regenerated report/ files; CI fails otherwise.
- All people, companies and outlets in the data are fictional (D-3).
- Secrets live only in `.env` (git-ignored) and gcloud ADC. Never print or commit them.
- Run everything, including every paid call, on the owner's ROG laptop (native Ubuntu), the machine named in D-11. The ledger keeps its historical name `ledger/razer-wsl.jsonl`.

## Commands
- Install: `uv sync`
- Lint: `uv run ruff check . && uv run ruff format --check .`
- Test: `BENCH_FAKE=1 uv run pytest -q`
- Run a stage: `uv run bench <gen|run|grade|report|publish>`

On the owner's ROG the shell sets `PYTHONPATH=/usr/lib/python3/dist-packages`, which can shadow packages in the 3.11 venv. Prefix local commands with `env -u PYTHONPATH`, e.g. `env -u PYTHONPATH BENCH_FAKE=1 uv run pytest -q`.
