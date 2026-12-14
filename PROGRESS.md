# PROGRESS

Spec: docs/PRD.md r4 (hash `8a0d40f593b0`, verified with the technical-prd `check_prd.py --hash` on 2026-12-14). Handoff: docs/HANDOFF.md.

## Current slice
**S-1: 30-case end-to-end run** (branch `s1-end-to-end`). The code is built and verified in fake mode. **Waiting on the owner** to confirm model IDs and prices before any paid call.

## Slice status
| Slice | Status | V-IDs | Evidence |
|---|---|---|---|
| S-0 | Done (squash-merged as f5a0926) | V-0 | [PR #1](https://github.com/sankalp-rajeev/namesake/pull/1): fresh-clone run + CI `lint-and-test` pass |
| S-1 | Code done; paid run pending owner confirmation | V-1 ✅, V-5 ✅, V-7 ✅ (fake mode); V-11, V-13 pending | `BENCH_FAKE=1 pytest -q`: 143 passed. Paid-run evidence goes in the S-1 PR |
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
- **PRD erratum (no code impact):** §5.4 says `ledger/rog.jsonl`, but §5.2 and the r4 change log (D-11) say `ledger/razer-wsl.jsonl`. The code uses `ledger/razer-wsl.jsonl`, the later r4 intent.
- **Local PYTHONPATH:** the Razer's shell sources ROS Jazzy (`PYTHONPATH=/opt/ros/jazzy/...python3.12`), which breaks pytest in the 3.11 venv. Run local commands with `env -u PYTHONPATH`. CI is unaffected.

## Blockers / owner actions
- **Confirm the contestants and prices** for `config/models.yaml`. Prices stay `null` until then, so every paid call is refused.
- Owner setup from HANDOFF.md before the paid run: `DEEPSEEK_API_KEY` and `GOOGLE_CLOUD_PROJECT` in `.env`; `gcloud auth application-default login`. As of 2026-12-14 no ADC file exists at `~/.config/gcloud/application_default_credentials.json`. The `gcloud` on PATH is the Windows install under `/mnt/c`, so ADC must be created where the WSL Python can read it.

## Log
### 2026-12-14 — S-0
- Moved `docs/namesake-PRD.md` → `docs/PRD.md` (content unchanged; same hash). `docs/HANDOFF.md` already in place.
- Layout per §10: `bench/`, `tests/`, `config/`, `data/`, `results/`, `grades/`, `labels/`, `ledger/`, `report/`, `docs/`.
- uv + pyproject (Python 3.11 pinned in `.python-version`), ruff, pytest; `bench` entry point with stubbed stages (each exits 2 with "not implemented yet").
- CI: `.github/workflows/ci.yml` runs ruff (check + format check), then `pytest -q` with `BENCH_FAKE=1`. The report-staleness job (V-10) comes in S-5.
- AGENTS.md, CLAUDE.md (imports AGENTS.md), .gitignore, .env.example, LICENSE (MIT, OD-2).
- CI: actions pinned to release SHAs (`setup-uv` publishes no `v10` major tag, so the first run failed to resolve it; fixed).
- **Branch protection on `main`** (enabled 2026-12-14 through the API): required status check `lint-and-test`, `enforce_admins` on, force-push and deletion blocked, no reviewer requirement (solo, per §10).
- Secret scanning and push protection: enabled (public repo; A-4 holds).
- V-0: a fresh clone of `s0-bootstrap` passes `uv sync --locked && ruff check && ruff format --check && BENCH_FAKE=1 pytest -q` (3 passed), and CI passes on PR #1.

### 2026-12-14 — S-1 (pre-paid-run)
Built on `s1-end-to-end`, which was rebased onto `origin/main` f5a0926 after S-0's squash merge:
- `bench/gen/label.py`: the pure SOP v1 labeler. `tests/test_label.py` (V-1) covers every branch and the listed boundaries (age ±1/±2, DOB ±1/±2, exactly 6 years vs 6 years + 1 day, a later acquittal, a distractor that is NO_MATCH and has a predicate offence) and W-1..W-3, with exactly the expected per-article results.
- `bench/gen/*`: fictional pools, factor sampling, template prose with a fact checker (FM-3), and a deterministic build. `data/cases/s1_cases_30.jsonl` has 30 cases, seed 20261214, 14 ESCALATE and 16 CLEAR; rebuilds are byte-identical. A 300-case template build gives 45.0% ESCALATE, and every factor level appears at least 35 times.
- `data/sop_v1.md` is the SOP verbatim from PRD §5.5, enforced by a test.
- `bench/run/prompt.py` is the single prompt builder, with allow-lists at every nesting level. V-5: no private key or value, rationale text or generator value appears in any of 300 prompts, and canaries in truth, factors, generator and new nested fields never reach a prompt.
- `bench/client`: Vertex (google-genai, `vertexai=True`, global endpoint), DeepSeek (OpenAI SDK, json_object) and the fake provider. It retries 4 times with exponential backoff and jitter and has a 120 s timeout (FR-6). Parsing is strict JSON plus a schema check (FR-8).
- `bench/ledger`: reserve before and record after each call, refuse unpriced models, single-process `flock`, and charge the worst case on timeouts, cancellation and unreadable 200s. V-7 tests include a fake run with a $0.01 cap that stops with BudgetExceeded and stays at or under the cap.
- `bench/run/runner.py`: resume without duplicates (FR-7), crash-truncated lines repaired, fake rows never mixed with paid results.
- `bench/analysis/s1_report.py`: a minimal, byte-identical report covering accuracy, recall/clear rate, parse failures, tokens/cost/latency per call, a full-run projection against the *usable* budget (cap minus in-flight reservations), and the D-9 rule.

**Verification before paid calls** (workflow; read-only; $0):
- N-version check against FM-1: a second SOP labeler written blind from the PRD text was fuzzed against `label_case` on 600 generated cases and 211,501 random boundary-stressing inputs. Result: **0 disagreements** in identity, risk relevance or decision. Re-run after the fixes below: still 0.
- Four adversarial reviewers, each with a refuting verifier, reported 28 findings: 27 confirmed, 1 refuted. All confirmed bugs were fixed, with regression tests:
  - Gemini SDK auto-continuation could bill past the reservation, so continuation is now off and the reserved `max_output_tokens` is always sent (DeepSeek: `max_tokens`).
  - Unmapped transport/auth errors used to abort the run unrecorded; they are now mapped, or charged and recorded.
  - Ctrl-C used to release in-flight reservations without charging; it now charges them.
  - `alert.matched_name` always quoted the primary article, which revealed the distractor in 102 of 102 cases. It is now the customer's name, with the score taken from the closest name form.
  - Conflicting DOBs shared the customer's day and month; they now get independent days and months.
  - The CLEAR `key_evidence` semantics were wrong.
  - Well-known real-name combinations were possible; they are now replaced and denylisted.
  - Letters NFKD cannot decompose (ł, ø, ß, …) were dropped; they are now folded.
  - Allow-lists now cover nested fields.
  - The report pooled runs and prompt versions, treated missing models as $0, used a NaN-unsafe D-9, ignored the ledger baseline and ignored reservation headroom. All fixed.
  - Repeated model keys or case IDs caused double calls; they are now deduplicated or rejected.
  - Fenced JSON was tolerated; it now counts as a parse failure, per §5.5 "strict JSON".
  - Latency included retries; it now covers the final attempt only.
- Recorded, not changed:
  - **Interpretation:** an article stating nationality only counts as "country stated" for MATCH. The blind labeler read it the same way. The owner should confirm this during the V-4 hand-check.
  - **Calibration note for S-2/D-9:** 3-article cases are always CLEAR, because a resolution article appears only in CLEAR cases. The article count alone predicts 62% vs a 55% base rate on 300 cases.
  - **S-2 scope:** the FR-9 prose validator must be stricter than the template checker. It should catch spelled-out ages, other places, and other forms of the name.

**Interpretations used** (all within the PRD):
- V-5 "truth keys": `articles`, `evidence_id`, `identity`, `risk_relevant` and `decision` are also response-contract keys, so they appear in every prompt. Truth *values* are guarded by the canary test.
- Fake mode costs $0 for real models. V-7's "$0.01 cap on the fake provider" uses an explicitly priced fake model.
- The age tolerance applies to an article's DOB through completed-years age at publication, per the SOP's wording "age or DOB … by more than 1 year".
