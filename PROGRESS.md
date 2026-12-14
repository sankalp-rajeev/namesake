# PROGRESS

Spec: docs/PRD.md r4 (hash `8a0d40f593b0`, verified with the technical-prd `check_prd.py --hash` on 2026-12-14). Handoff: docs/HANDOFF.md.

## Current slice
**S-0 — repo bootstrap** (branch `s0-bootstrap`).

## Slice status
| Slice | Status | V-IDs | Evidence |
|---|---|---|---|
| S-0 | In progress | V-0 | PR (link added when opened) |
| S-1 | Not started | V-1, V-5, V-7, V-11, V-13 | — |
| S-2 | Not started | V-2, V-3, V-4 | — |
| S-3 | Not started | V-6 | — |
| S-4 | Not started | V-8 | — |
| S-5 | Not started | V-9, V-10 | — |
| S-6 | Not started | V-12 | — |

## Ledger totals
| Bucket | Cap | Spent |
|---|---|---|
| Google | $22.00 | $0.00 |
| DeepSeek | $4.00 | $0.00 |

## D-9 outcome
Pending (decided after S-1's paid run).

## Deviations from the PRD (cosmetic or environmental)
- **Repo name:** the GitHub repo is `sankalp-rajeev/namesake`, not `namesake-bench` (PRD §10, D-10). The owner created it that way. Cosmetic only.
- **Repo visibility:** §10 says private until S-6. The repo was created public, and on 2026-12-14 the owner chose to keep it public. As a result, the PRD, code and S-1 data are visible before S-6. Upside: secret scanning and push protection are on (A-4 holds), and branch protection is available.
- **Dependabot ecosystem:** §10 says "Dependabot for pip". `.github/dependabot.yml` uses the `uv` ecosystem, which reads `uv.lock`, plus `github-actions`.
- **Local PYTHONPATH:** the Razer's shell sources ROS Jazzy (`PYTHONPATH=/opt/ros/jazzy/...python3.12`), which breaks pytest in the 3.11 venv. Run local commands with `env -u PYTHONPATH`. CI is unaffected.

## Blockers / owner actions
- (see the S-0 section below)

## Log
### 2026-12-14 — S-0
- Moved `docs/namesake-PRD.md` → `docs/PRD.md` (content unchanged; same hash). `docs/HANDOFF.md` already in place.
- Layout per §10: `bench/`, `tests/`, `config/`, `data/`, `results/`, `grades/`, `labels/`, `ledger/`, `report/`, `docs/`.
- uv + pyproject (Python 3.11 pinned in `.python-version`), ruff, pytest; `bench` entry point with stubbed stages (each exits 2 with "not implemented yet").
- CI: `.github/workflows/ci.yml` runs ruff (check + format check), then `pytest -q` with `BENCH_FAKE=1`. The report-staleness job (V-10) comes in S-5.
- AGENTS.md, CLAUDE.md (imports AGENTS.md), .gitignore, .env.example, LICENSE (MIT, OD-2).
