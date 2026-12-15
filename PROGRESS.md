# PROGRESS

Spec: docs/PRD.md r8 (content hash `a1dedea94d23`, approved 2026-12-14; committed on branch `s3-results`; r7 was `4c23d08ffb35`, r6 `038a70cc27fe`). Handoff: docs/HANDOFF.md.

## Current slice
**S-5: analysis and report on the full run** (branch `s3-results`). S-3 is complete (3,600 rows, 0 errors). Google suspended project `namesake-bench-3011` during S-4 grading; PRD r8 (D-17) moved grading to deepseek_flash on a 400-note sample, now done. V-8's owner labels are in and the report shows κ. Next: the remaining S-5 report content (suspension disclosure, the thinking comparison), then S-6. **No Gemini calls of any kind** (FM-11).

## Slice status
| Slice | Status | V-IDs | Evidence |
|---|---|---|---|
| S-0 | Done (squash-merged as f5a0926) | V-0 | [PR #1](https://github.com/sankalp-rajeev/namesake/pull/1): fresh-clone run + CI `lint-and-test` pass |
| S-1 | [PR #3](https://github.com/sankalp-rajeev/namesake/pull/3) merged | V-1 ✅, V-5 ✅, V-7 ✅, V-11 ✅ (D-9: harden), V-13 ✅ (2026-12-14) | [report/s1_results.md](report/s1_results.md); S-1 PR; `BENCH_FAKE=1 pytest -q`: 145 passed |
| S-2 | Done; [PR #8](https://github.com/sankalp-rajeev/namesake/pull/8) ready for review | V-1 ✅ (r6), V-2 ✅, V-3 ✅, V-4 ✅ (2026-12-14, owner hand-check 60/60), V-14 ❌ twice → proceed and report saturation (r6 D-9) | [report/s2_calibration2.md](report/s2_calibration2.md), [report/s2_calibration.md](report/s2_calibration.md) (attempt 1); [PR #8](https://github.com/sankalp-rajeev/namesake/pull/8); `BENCH_FAKE=1 pytest -q`: 417 passed |
| S-3 | Done on `s3-results` (not yet merged) | V-6 ✅ (3,600 unique keys, 0 duplicates, 0 provider errors, wall 15 + 37 min), V-15 ✅ | `results/*.jsonl`, `logs/s3_runs*.log`; PRs [#11](https://github.com/sankalp-rajeev/namesake/pull/11), [#12](https://github.com/sankalp-rajeev/namesake/pull/12) |
| S-4 | Done on `s3-results` (r8 D-17) | V-8 ✅ (owner labels 80; deepseek_flash κ 0.82), V-16 ✅ | `grades/`, `labels/notes_human_80.csv`, report §8; PR [#13](https://github.com/sankalp-rajeev/namesake/pull/13) |
| S-5 | [PR #5](https://github.com/sankalp-rajeev/namesake/pull/5) merged as `64a58d8` | V-9 ✅, V-10 ✅ | [report/results.md](report/results.md); `BENCH_FAKE=1 pytest -q`: 230 passed; see the S-5 log below |
| S-6 | Tooling PR open (`s6-publish`); publishing waits for S-2/S-3/S-4 final results, V-4 and the owner | V-12 ⏳ (manual, after `--make-public`) | see the S-6 log below |

## Ledger totals
| Bucket | Cap | Spent |
|---|---|---|
| Google | $55.00 (r5, D-13) | $31.5404: S-1 $0.5735, V-14 $3.1140, probe $0.0392, S-3 contestants $20.8846, S-4 gemini_flash grading (partial, before the suspension) $6.9291 |
| DeepSeek | $5.00 (r5, D-13) | $3.5251: contestants $2.1885 (incl. S-1, V-14, probe, S-3), prose $0.6521, S-4 deepseek_flash grading (D-17) $0.6845 |

Ledger: `ledger/razer-wsl.jsonl` (historical name kept per r6 D-11), 6,406 rows. The 192 Vertex 403 rows from the suspension were recorded at $0.

## V-14 outcome (S-2 calibration)
**Attempt 1 (2026-12-14, Razer): FAIL.** All three contestants scored 60/60 (100%; Wilson 95% CI 94.0–100%). That is above the 95% ceiling, so the hardened cases were still saturated.

**Attempt 2 (2026-12-14, ROG; gen-0.3.0, seed 20261216, prompt p3 with the r6 SOP): FAIL.** All three contestants scored 60/60 again (100%; 94.0–100%). Per V-14 and r6 D-9 this was the last adjustment: **proceed, state the saturation in the report, and make the cost comparison between contestants the main result.** Per-factor results: every level 100% for every model ([report/s2_calibration2.md](report/s2_calibration2.md)). Every trap was also judged right article by article: birth-year traps 15/15, age traps 9/9 and stranger dismissals 10/10 for each model. The one article-level miss in 540 was gemini_pro on the single DOB trap (FCB-0059 E1: INSUFFICIENT instead of NO_MATCH, computed ages 43 vs 41), and its decision was still right (the person was a witness).

## D-9 outcome
**Harden** (S-1, 2026-12-14). All three models scored 30/30 (100%; Wilson 95% CI 88.6–100%). The best model is above 95%, so the D-9 rule says to add harder factors before S-2. The 30-case template set does not discriminate between the models.
- PRD r5 approves hardening under D-12 with a 60-case V-14 calibration before the full build.
- PRD r6 records V-14 attempt 1 (all 60/60) and approves one adjustment (gen-0.3.0) and a rerun. Attempt 2 also saturated, so the D-9 path ends: proceed and report saturation, with cost as the main comparison.

## Deviations from the PRD (cosmetic or environmental)
- **Repo name:** the GitHub repo is `sankalp-rajeev/namesake`, not `namesake-bench` (PRD §10, D-10). The owner created it that way. Cosmetic only.
- **Repo visibility:** §10 says private until S-6. The repo was created public, and on 2026-12-14 the owner chose to keep it public. As a result, the PRD, code and S-1 data are visible before S-6. Upside: secret scanning and push protection are on (A-4 holds), and branch protection is available.
- **Dependabot ecosystem:** §10 says "Dependabot for pip". `.github/dependabot.yml` uses the `uv` ecosystem, which reads `uv.lock`, plus `github-actions`.
- **Stacked branch (resolved):** `s2-dataset` was stacked on PR #9's r6 commit until #9 merged as ce40915; it is now rebased onto main.
- **Local PYTHONPATH:** the ROG's shell sets `PYTHONPATH=/usr/lib/python3/dist-packages`, so keep the `env -u PYTHONPATH` prefix there too. The Razer's shell sources ROS Jazzy (`PYTHONPATH=/opt/ros/jazzy/...python3.12`), which breaks pytest in the 3.11 venv. Run local commands with `env -u PYTHONPATH`. CI is unaffected.

## Blockers / owner actions
- **V-8 labels ✅ (2026-12-15):** owner labels, made blind to grader output; a second independent rater (orchestrator) agreed on 80/80 (`labels/notes_human_80.csv`).
- **Google suspension (2026-12-14, FM-11):** project `namesake-bench-3011` was suspended during S-4 grading (first 403 at 04:14:49Z). No Gemini calls of any kind; an appeal is filed by the owner. PRD r8 D-17 rescoped grading.
- **V-13 ✅ (2026-12-14):** Cloud Billing Reports show a net cost of $0.00 after credits; $68.38 of the $70 credits remain; the earliest credit expires 2027-02-05.
- **V-4 ✅ (2026-12-14):** owner hand-check, 60/60; cross-checked by two independent agent reviews (`labels/cases_handcheck_60.csv`).
- **Ledger rule (owner, 2026-12-14):** no paid call from `~/projects/namesake` until `probe-cheap`'s 120 ledger rows (1,236–1,355: Google $0.0392, DeepSeek $0.0358) are merged into main. The `probe-cheap` PR brings them, so the rule lifts when it merges.
- **PR #9 (r6 PRD):** merged as ce40915; `s2-dataset` is rebased onto main and AGENTS.md cites r6 and the ROG. docs/HANDOFF.md still cites r5 and the Razer.
- Paid S-3 requires S-2 merged (V-4 ✅, V-13 ✅), `probe-cheap` merged first (r7), and explicit owner approval.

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

### 2026-12-14 — S-1 paid run
- **Owner decisions (2026-12-14):**
  - gemini_flash = `gemini-3.8-flash` at $1.50/$7.50; gemini_pro = `gemini-4-argon` at $4.00/$20.00; deepseek_flash = the `deepseek-flash` alias at $0.30/$1.20.
  - `max_output_tokens` 32,768 for all three, thinking at provider default. Both settings, plus `system_fingerprint`, are recorded on every result row.
  - Caps unchanged at $22/$4.
- **Config:** `config/models.yaml` holds the pricing URLs, check date (2026-12-14) and Batch rates (projection only). `.env` was missing `GOOGLE_CLOUD_PROJECT=namesake-bench-3011` and `GOOGLE_CLOUD_LOCATION=global`; both were added with the owner's values. ADC: `~/.config/gcloud/application_default_credentials.json` (authorized_user, quota project namesake-bench-3011).
- **Result-row fields added at the owner's request:** `max_output_tokens`, `thinking`, `system_fingerprint`. This extends the §5.5 result row; record it in PRD r5.
- **Smoke test:** one call per model on FCB-0001. All three returned valid JSON, all were correct, total $0.0228. It also surfaced Argon's low reported output tokens, so token accounting became conservative: any `total_token_count` surplus is billed as output, and the full usage breakdown is kept in each ledger row. For Argon, the total equals prompt + candidates + thoughts exactly, so nothing is unitemised.
- **Run:** 30 × 3 = 90 calls (3 smoke + 87), from 20:53:07Z to 20:55:57Z (2 min 50 s), concurrency 8 per provider. 0 errors, 0 parse failures, $0.6110 total. Served versions: `gemini-3.8-flash`, `gemini-4-argon`, `deepseek-flash` (fingerprint recorded per row).
- **Results** (report/s1_results.md, byte-identical on rerun):
  - Every model scored 100.0% (30/30), with escalation recall 14/14 and clear rate 16/16.
  - Per-article identity and risk accuracy were 100% for all three.
  - Parse-failure rate 0%.
- **Measured tokens per call** (mean input / mean output incl. thinking / p95 output):

  | Model | Mean input | Mean output (incl. thinking) | p95 output | Thinking | Mean cost/call |
  |---|---|---|---|---|---|
  | gemini_flash | 1,306 | 967 | 1,381 | ~755 | $0.0092 |
  | gemini_pro | 1,442 | 207 | 289 | ~20 | $0.0099 |
  | deepseek_flash | 1,018 | 786 | 1,345 | ~615 reasoning | $0.0012 |
- **Full-run projections** (S-3 at 5 × 300, plus grading 900 + 60, plus S-2 prose; Google usable budget $16.69 after 8 in-flight reservations of $0.66):

  | Option | Google total | Share of $22 cap |
  |---|---|---|
  | (a) as specified | $38.17 | 173% |
  | (b) gemini_flash as primary grader | $37.54 | 171% |
  | (c) Vertex Batch for S-3 | $23.83 | 108% |
  | (b)+(c) combined | $23.20 | 105% |

  None of the options fits the Google cap. DeepSeek: $3.11 of $4.00 (78%), fits.
- **D-9:** harden (see above). **V-11 passes:** per-model accuracy is reported and the D-9 outcome is recorded here.
- **PR #3 review fix:** the branch had committed 25 files in 8 `tmp*/` directories at the repo root. They came from verification-workflow probe scripts that called `tempfile.mkdtemp(dir=".")` while running from the repo root; the `git add -A` in 6fd1e65 picked them up. No repo test creates them: the suite leaves 0 `tmp*` entries. Fix: removed the directories, added `tmp*/` to `.gitignore`, and added a session guard in `tests/conftest.py` that fails the run if the repo root holds any `tmp*` entry after the suite (checked by planting a stray directory, which made the run exit 1).

### 2026-12-14 — S-5 (analysis and generated report)
Branch `s5-report`, rebased onto `origin/main` c4e7f09 (S-1 + PRD r5). FR-4, FR-3 κ, D-6, V-9, V-10.
- **`bench/analysis/`**: `inputs` (tolerant loaders: a missing or malformed input marks only its sections "pending", never a crash), `stats` (case-clustered bootstrap, κ, Wilson reference), `metrics` (every FR-4 metric + FR-3 κ → one results dict), `render` (markdown), `figures` (5 PNGs), `report` (build/write/check), `fmt` (number formats, reused by S-6's write-up check).
- **`bench report`** reads `config/report.toml` and writes `report/results.md`, `report/results.json` (every number, machine-readable, for S-6) and `report/figures/*.png` (alt text in the markdown). `bench report --check` regenerates in memory and fails on any difference. S-1's minimal report is still available as `bench report --s1-minimal …`, so `report/s1_results.md` stays reproducible.
- **Statistics (D-6):** one seeded resample-count matrix (10,000 × cases, seed 20261214). Every statistic is a ratio of integer sums, so the bootstrap is bit-identical on any CPU (integer matmul skips BLAS). Accuracy is the mean over cases of per-case accuracy. Paired differences resample cases jointly. κ CIs resample the cases of the labelled notes. A zero-width CI (e.g. 30/30 correct) is marked † and given a labelled Wilson reference, so the report never implies certainty.
- **κ rule (FR-3, r5):** the primary grader is `gemini_flash` (D-7). κ stays *provisional* (no verdict) until all 20 notes per contestant are labelled. A missing κ is "not validated", not "not reliable". Per-contestant κ < 0.6 is flagged (FM-6) without switching the note-quality source.
- **r5 handling:** r5 factor levels (a factor may be absent from an entire pre-r5 file, as in S-1's); responses cut off at the output limit (`finish_reason`) count as parse failures and are reported as truncated; `temperature_applied`, `finish_reason` and `thinking` are summarised in the data checks; caps $55/$5.
- **Version pinning:** only result rows at `prompt_version = "p1"` and grades at `rubric_version = "r1"` are used (both pinned in `config/report.toml`). S-1's runner and S-4's grader append new-version rows after old ones, so an unpinned mix makes the section pending instead of silently using stale rows.
- **V-9** (`tests/test_analysis_stats.py`): 60 cases with 45 correct gives a cluster-bootstrap CI within 0.03 of statsmodels Wilson; a paired CI contains a true 0.10 difference (plus a noisy-data test showing the paired CI is narrower than an unpaired one); flip rate on a constructed 3-case example = 1/3; κ on constructed tables = hand values (0.5 and a second table).
- **V-10:** `bench report` twice → identical sha256 for all 6 files. Tests cover reruns, a copied tree at another path, and `--check` catching stale, hand-edited, missing and extra files. CI: `bench report --check` + regenerate + `git status` run inside the required `lint-and-test` job (not a separate job), so branch protection enforces V-10 with no settings change.
- **Committed report = S-1's paid slice** (30 cases, 1 run): `config/report.toml` points at `data/cases/s1_cases_30.jsonl` and `results/s1/`. When S-3 lands, switch to `data/cases/cases_v1.jsonl`, `results/`, `runs = 5` (the comment in the file says so). Grades and labels are pending until S-4 merges. Cross-checked against `report/s1_results.md`: totals, cost per call, latency and token means all agree.
- **Verification (workflows, $0):** five independent reviewers (statistics, a blind re-implementation, robustness fuzzing, determinism, spec coverage), each with a refuting verifier, then a fix-verification pass. The blind re-implementation matched every point estimate on three synthetic worlds. Output was byte-identical under different cwd, locale, TZ, hash seed, BLAS thread counts, CPU-feature masks and hostile matplotlibrc files. All confirmed findings were fixed with regression tests (`tests/test_analysis_hardening.py`), including stale-version rows, NaN/Inf/huge costs, U+2028 inside JSON strings, unreadable files, malformed CSV, int64 overflow, markdown injection through `|`, rounding that contradicted the CI verdict, and a κ sentence that could read "0.600 < 0.6".

### 2026-12-14 — S-4 grader build (FR-3, D-7, V-5, V-8)
- Rebased onto r5. The single prompt module uses the shared SOP and nested allow-lists. Both graders call the S-1 client with temperature zero. Each grade records `temperature_applied` as `ignored` under the configured provider defaults.
- `BENCH_FAKE=1` on the 90 real S-1 notes wrote 90 unique Gemini Flash grades and 60 DeepSeek Flash grades. The 60 matched the blind CSV exactly (20 per contestant). No errors. Resume skipped all 150. Cost $0.
- V-8 still needs S-3 run 0, approved real grading, owner labels, and S-5 agreement estimates. The batch spike is retained as the record of the rejected option (D-13).

### 2026-12-14 — S-3 offline verification
- FR-2, FR-6 to FR-8, NFR-1, NFR-2 and D-13. Eight workers per provider, shared by the two Gemini models. The runner builds each prompt once and records finish reasons, progress, version changes and elapsed time. Output is capped at 16,384 tokens with default thinking.
- Preflight logs its token source and prices remaining contestant keys from V-14 in `results/s2_calibration/`. It falls back to `results/s1/` only when calibration result files are absent. A missing or unusable model sample in an existing calibration stops dispatch. It includes the extra cost of the largest simultaneous reservations and checks against the remaining $55 Google and $5 DeepSeek caps. Each attempt reserves before calling. A restart counts unresolved paid reservations at worst case, which can overstate spend.
- V-6 on 300 template cases with `BENCH_FAKE=1`. Sent SIGKILL to `bench run` after 2,250 persisted rows. Rerunning the same command skipped 2,250 and wrote 2,250 in 15.91 s. Both invocations took 31.08 s combined. Verified 1,500 rows per model, 4,500 unique keys, zero duplicates, errors, parse failures or missing versions. A third invocation wrote zero rows. Cost $0.
- Reproduce with `env -u PYTHONPATH BENCH_FAKE=1 uv run pytest -qs tests/test_v6.py`. After rebasing onto `ac3e81a`, all 272 tests passed. Ruff, the lockfile check and `bench report --check` passed. Fake grading wrote 150 unique grades and skipped all 150 on resume.
- No paid calls. The projection excludes future grading. The CLI proof used S-1 because real calibration results were absent. In a fixture with five Argon calls and a $0.50 cap, S-1 projected $0.05 and fit with headroom. V-14 projected $0.30 and exceeded the cap with headroom, so zero calls were made. Production cost, error rate and the three-hour target remain unverified until the gated run.

### 2026-12-14 — S-6 (publish tooling)
Branch `s6-publish`, rebased onto `origin/main` 1d7ccce (S-3 and S-4 merged). FR-5, V-12 support, §7.1 human gate, §11 rollout. Nothing has been published.
- **`bench publish`** (dry run by default) builds `publish/hf/` (git-ignored) from committed files only:
  - `data/sample.jsonl`: a stratified 100-case sample (truth decision × `identity_condition`, largest-remainder allocation, every stratum represented, seed 20261214), drawn from the exact case file `report/results.json` was built on, verified by sha256.
  - `sop_v1.md`, copied from `data/sop_v1.md`.
  - `README.md`, the data card with YAML metadata (cc-by-4.0, `configs` → `data/sample.jsonl` as the test split). It covers task, structure, generation, labeling, difficulty factors (counted from the sample), results from `results.json` (zero-width CIs explained per model; the κ sentence uses the FR-3 verdict), the five FR-5 limits plus two more, intended use, related work citing Taktile's KYBench (April 2026) with no "first" claim, and the license.
- **Push gate:** refuses unless the sample has 100 cases, every model is complete, no core section is pending, note quality is decided, and V-4 passes. The hand-check must list 60 distinct cases from the published file, with the current truth decision, all agreed. Until then, the card states the hand-check is pending.
- **Hugging Face (owner only, `HF_TOKEN` from the environment, target `srajeev7638/namesake-v1`):**
  - `bench publish --push` creates the dataset repo itself with the fine-grained token (it never assumes the repo exists) as **private**, or keeps an existing one private. It uploads exactly the three build files, removes stale remote files and prints the URL. It never tags.
  - It refuses with a clear message if the repo exists but was not created by the token (404 then 409 for a private repo; 403 on the settings call for a visible one). It also refuses, before changing anything, if the revision tag already exists. An invalid, expired or revoked token, a network failure or a Hub 5xx also gives a clear message. A correction push (new tag) that hides an already-public dataset prints a WARNING.
  - `bench publish --make-public` runs after you review on the Hub: it tags the reviewed main commit as `v1`, then flips the repo public. If the repo was already made public in the Hub UI, it still creates the missing tag. A tag is never moved; corrections bump to `v1.1` (§5.9, §11). V-12's public check comes after this flip.
- **Write-up support:** `bench report` now also writes `report/writeup_numbers.md`, every number the write-up may quote, formatted exactly as in results.md (covered by V-10 and the AGENTS.md rule). `bench publish --check-writeup`, run in the required CI job, fails if `docs/writeup.md` has a number that isn't there, isn't in results.md and isn't in the reviewed `[writeup] extra_numbers` allow-list (empty). It checks both ends of ranges, both sides of ratios, signs and units (`%`/percent, pp/points, `$`); flags `k`/`M` as ambiguous; and exempts only URLs, code, calendar dates and the last References/Sources section.
- **Safety:** an `--out-dir` at or above the repo root, or inside the repo outside `publish/`, is refused (the review found `--out-dir .` deleted `data/`). Only build-owned files are replaced. Uploads use an allow-list, so stray files such as `.env` are never sent. Bad inputs give clean messages, not tracebacks.
- **Verification ($0, no network):** four adversarial reviewers (FR-5/card truthfulness, write-up checker, sampling/safety, Hugging Face API) with refuting verifiers, then a fix-verification pass that drove the real `HfApi` (huggingface_hub 2.7.0) against a mocked HTTP layer with sockets blocked and traced every request. All confirmed findings were fixed with regression tests in `tests/test_publish.py`. `BENCH_FAKE=1 pytest -q`: 299 passed.
- **Owner steps to publish later (§11):** after S-2/S-3/S-4 land, V-4 passes and the report is final: `bench report`, then `bench publish` (review `publish/hf/README.md`), then `HF_TOKEN=… bench publish --push`, review on the Hub, then `bench publish --make-public`, then V-12 in a private window.

### 2026-12-14 — S-2
**Owner instructions:** S-2 per r5 on branch `s2-dataset`. Do not edit `config/budget.yaml` or `config/models.yaml`; PR #6 (now merged) sets the r5 caps and the 16,384 output limit. Store the V-14 results under `results/s2_calibration/`. Ask before any paid call beyond the approved ~$2 V-14.

**Built:**
- **Labeler (SOP v1 per r5):**
  - reordered names; age from a DOB; birth-year comparison;
  - role: only the accused can be risk-relevant;
  - lookalike offences: civil fraud claims and consumer-protection fines;
  - partial resolutions; the 6-year boundary window.
  - V-1 has tests for every r5 branch (96 labeler tests).
- **Generator gen-0.2.0:** the D-12 factor levels, plus a balancer that steers each level to a quota and each two-sided level toward both decisions.
  - At n=300 (seed 20261214): 45.0% ESCALATE, every level appears at least 21 times, and two-sided levels sit at 39–66% ESCALATE.
  - The 60-case calibration set uses a separate seed, 20261215.
- **OFAC SDN check (V-2):** `data/sdn/` holds the normalised name keys of 7,583 SDN individuals and their 8,640 aliases (15,584 keys), with a manifest of source URLs, fetch date 2026-12-14 and sha256 hashes. The raw CSVs stay in the git-ignored `data/cache/ofac/`. Two pool names collide ("Andrei Kovalenko", "Mohammed Hassan"), and the generator never produces any SDN name.
- **FR-9 prose (design decision; see below).** Validator, retries with feedback, case-level template fallback, and a committed prompt-keyed cache (`data/prose_cache/`), so the LLM-prose dataset rebuilds offline.
- **Hand-check tooling (V-4):** a stratified 60-case selection covering every level at least 3 times, the CSV with §5.4 columns, and a readable markdown view. Not generated yet, because the full 300 waits on V-14.
- **Calibration report:** `bench report --kind calibration` adds accuracy per factor level and the V-14 gate.
- **Prompt version p2** (the r5 SOP text changes every prompt). The r5 result-row fields came from PR #6; on the rebase onto main (after #5, #2 and #6 merged) S-2's duplicate run-path changes were dropped in favour of #6's.

**Design decision: what the LLM writes (FR-9, FM-3).** Two verification rounds showed that a token-level validator cannot make free LLM paraphrase safe for labels. In round 2, the red team got 662 of 750 label-changing rewrites past an allowlist validator, using negations, roles moved onto someone else, and re-references such as "The victim has also been charged". The same validator rejected 43% of honest rewrites. So DeepSeek now writes 1–3 neutral background sentences from a 117-word vocabulary (`prose.NEUTRAL_VOCAB`: no names, places, numbers, time words, negation, or event, outcome, role, legal or truth words). The code places them around the template headline and fact sentences, which stay verbatim. Label/text agreement holds by construction. The trade-off is less linguistic variety in the fact sentences; the owner can revisit this before the 300-case build.

**Verification (two workflow rounds, read-only, $0):**
- **Blind second labeler:** 0 disagreements on 660 planned cases and on more than 1 million random and exhaustive boundary inputs in round 1. Round 2: 0 disagreements on 660 cases and 220,000 random inputs.
- **Truth audit:** 60/60 calibration and 65/65 sampled cases agree, and an independent text-only labeler agreed on 360/360.
- **Confirmed findings fixed:**
  - label noise: partial-resolution articles; `later_cleared` confounded with non-predicate offences; answer-leaking template sentences; ambiguous associate wording; incoherent relatives; victims of offences with no natural victims;
  - the validator's substring-masking bug, which hid an added nationality;
  - not caching provider errors; prose_model taken from served versions; plus red-team regression tests.

**Interpretations (owner to confirm during the V-4 hand-check):**
- **Partial-resolution article** (one charge dropped or dismissed, another predicate charge "remains"): labelled risk-relevant, reading SOP 2(a) literally. The decision never depends on it, because partial resolutions are only generated while the original charge is in the window, and the partial article repeats its identifiers. A blind second labeler made the same call. In V-14, Gemini Flash labelled 2 such articles not relevant, so per-article risk accuracy on these articles is contestable. Report it separately in S-5.
- **Full dismissal / dropped-charges article:** not relevant, per the PRD's worked example W-3. The SOP text the contestants see exempts only "an article that itself reports an acquittal", which is narrower than W-3 (review TA2-1). Consider "acquittal, dismissal or dropped charges" if the SOP is ever revised.
- **Name edge cases:** a partial initial taken from a variant spelling, and orders other than surname-first, raise ValueError (out of contract; the generator never produces them).
- **More than one identifier on an article** (age plus DOB, etc.): rejected as out of contract.
- **Known limitation (review TA2-5):** files with a victim, witness, associate or acquittal article are always CLEAR, because a case has one primary. These levels test only the CLEAR direction; state this in the card's limits.

**V-14 run (approved ~$2):**
- **Prose:** `bench gen --n 60 --seed 20261215 --prose llm --paid --out data/cases/s2_calibration_60.jsonl` gave 60 cases with 0 template fallbacks (0.0%; FR-9 target ≤ 10%), 108 articles, 110 attempts, $0.0921.
- **Contestants:** `bench run --cases data/cases/s2_calibration_60.jsonl --runs 1 --out-dir results/s2_calibration --paid`, 2026-12-14 22:10:36Z–22:16:39Z: 180 rows, 0 errors, 0 parse failures, $1.7397.
- Both commands used `--models-config` pointing to a scratch copy of config/models.yaml that differs only in `max_output_tokens: 16384` (r5 D-13; PR #6 has since made this the committed value), so tracked config was not edited. Rows record 16,384.
- **V-14 total:** $1.83. Two gemini_flash attempts hit Vertex 504 (deadline expired) and were retried (FR-6); FCB-0041 is also the 16,017-output-token call.
- **Report inputs:** the V-14 ledger rows are an input of `report/results.md` (S-5, V-10), so `bench report` was rerun and committed on this branch; `bench report --check` passes.
- **Results:** 60/60 for all three models. Per-article identity was 100% for all; per-article risk was 98.1% (Flash: the 2 partial articles above), 100% (Argon) and 99.1% (DeepSeek: one real cross-matter error, FCB-0008).
- **Tokens per call** (mean in / out incl. thinking / max out):

  | Model | Mean in | Mean out | Max out | Mean cost/call |
  |---|---|---|---|---|
  | gemini_flash | 1,502 | 1,796 | **16,017** (within 367 tokens of the 16,384 limit) | $0.0157 |
  | gemini_pro | 1,638 | 263 | 801 | $0.0118 |
  | deepseek_flash | 1,211 | 914 | 2,906 | $0.0015 |

- **A-3 at risk again.** On hardened cases, Gemini Flash's output roughly doubled compared with S-1. Projected Google spend for the full design (S-3 at 5 × 300, plus 900 notes graded by gemini_flash, assuming one grading call costs one contestant call) is **$57.68**, against a usable budget of about $49.7 under the r5 $55 cap (8 in-flight reservations of $0.67). The grading assumption is crude, because the grader runs at temperature 0 with a different prompt. S-4 measures the real cost. DeepSeek projects to $3.81 of $5.

### 2026-12-14 — Handoff to another machine (S-2 paused)
- **State:** branch `s2-dataset`, draft [PR #8](https://github.com/sankalp-rajeev/namesake/pull/8) (CI green, mergeable). No paid call has been made since the V-14 run. The ledger in this commit is complete: 382 rows, Google $2.2256, DeepSeek $0.2172.
- **Pending owner decision:** approve the proposed V-14 generator adjustment and a ~$2 rerun on a new 60-case seed:
  - tighter date and age arithmetic (boundary within 14 days of the 6-year line; ages, DOBs and birth years off by exactly 1 or 2 near birthdays);
  - matter traps (a later dismissal of the same-name stranger's own case);
  - country-only same-name strangers.
  Alternatively, override the neutral-context LLM prose design.
- **Then:** the full 300-case build (seed 20261214; its DeepSeek prose is a paid step, so ask first), `bench gen --handcheck data/cases/cases_v1.jsonl` for the 60-case sheet and view, and finish the PR.
- **Not in git, by design:** `.env` (DEEPSEEK_API_KEY, GOOGLE_CLOUD_PROJECT=namesake-bench-3011, GOOGLE_CLOUD_LOCATION=global), gcloud ADC, and the raw OFAC CSVs in `data/cache/ofac/`. The CSVs aren't needed, because the derived keys in `data/sdn/` are committed. The scratch `models_r5_16384.yaml` is no longer needed, because main's `config/models.yaml` now has 16,384.
- **New machine:** run `uv sync`, then `env -u PYTHONPATH BENCH_FAKE=1 uv run pytest -q` (344 passed here). The `env -u PYTHONPATH` prefix is only needed where ROS is sourced.

### 2026-12-14 — S-2 on the ROG: V-14 attempt 2 and the 300-case build
**Owner instructions:** move to the ROG (r6 D-11); rebase `s2-dataset` on main (keep main's S-3/S-5/S-6 files; keep every ledger row); re-download the SDN files; then the approved generator adjustment, the ~$2 V-14 rerun on a new seed with the r6 SOP, and, after it passes or fails a second time, the 300-case build with prose (pre-approved up to $1), the hand-check sheet and a readable view.
- **Rebase:** onto `origin/main` 441ea68 (S-6 merged). Conflicts only in `.gitignore` and PROGRESS.md, both additive (both sides kept). The ledger merged cleanly: main's 90 rows plus S-2's 292, none lost. Then stacked on `origin/docs-prd-r6` (572dcdf) for the r6 SOP. 413 tests passed after the rebase.
- **SDN cache:** `sdn.csv` and `alt.csv` re-downloaded to `data/cache/ofac/`. Both sha256 hashes equal the manifest's, and `derive()` reproduces `data/sdn/` byte for byte.
- **gen-0.3.0 (r6 D-9 adjustment), within the §5.5 factor definitions:**
  - boundary articles within 14 days of the 6-year line (the level's definition is 60);
  - near-birthday age traps (60% of eligible articles): the customer's birthday falls 1–30 days after the article, so completed years and year subtraction differ. Match/missing articles state age a−1 or birth year Y−1 (SOP: consistent; shortcut: 2 off). dob_conflict articles state age a+2, birth year Y+2, or a DOB in Y−1 whose birthday has passed (SOP: 2 off, NO_MATCH; shortcut: 1 off). The DOB conflict trap is skipped when a resolution article repeats the DOB, because it holds only between the two birthdays;
  - same-name strangers: half are a later dismissal, dropped charges or acquittal of the stranger's **own** matter (M2, another company, same offence as the customer's article where predicate). Half state an age consistent with the customer's and differ only by country: residence elsewhere, the customer's nationality living elsewhere, or another nationality living in the customer's country.
  - The labeler needed no change: it already applied the r6 step 2 wording. Prompt version `p3` carries the r6 SOP text. Projections use 3 runs (D-15).
  - Tests: boundary ≤ 14 days; traps split the SOP from year subtraction in both directions (≥ 20 each at n=300); stranger dismissals are later, another matter, NO_MATCH and clear nothing (≥ 15 in ESCALATE files); country-only strangers conflict only on country (≥ 40). `bench gen --handcheck` now accepts a relative path (regression test).
- **V-14 attempt 2 ($1.66, approved ~$2):**
  - prose: `bench gen --n 60 --seed 20261216 --prose llm --paid --out data/cases/s2_calibration2_60.jsonl`: 60 cases (27 ESCALATE), 112 articles, 119 attempts, 0 fallbacks, $0.1028;
  - contestants: `bench run --cases data/cases/s2_calibration2_60.jsonl --runs 1 --out-dir results/s2_calibration2 --paid`: 180 rows, 0 errors, 0 parse failures, all `finish_reason` stop, $1.5615, wall 343 s;
  - `bench report --s1-minimal --kind calibration --cases data/cases/s2_calibration2_60.jsonl --results-dir results/s2_calibration2 --out report/s2_calibration2.md`.
  - **Result: FAIL, all 60/60** (see "V-14 outcome").
  - Tokens per call (mean in / mean out / max out): gemini_flash 1,544 / 1,260 / 3,437 (down from 1,796 mean and 16,017 max in attempt 1); gemini_pro 1,679 / 294 / 1,127; deepseek_flash 1,252 / 1,070 / 8,131.
  - **Projection at 3 runs (D-15):** Google $36.20 against $52.20 usable (66% of the $55 cap, fits); DeepSeek $3.51 against $4.83 usable (fits). A-3 holds.
- **300-case build ($0.4572, pre-approved ≤ $1):** `bench gen --n 300 --seed 20261214 --prose llm --paid` → `data/cases/cases_v1.jsonl`: 135 ESCALATE (45.0%), 511 articles, 543 attempts, 0 template fallbacks (0.0%).
  - **V-2 ✅:** 300 schema-valid lines; every factor level ≥ 21 (lowest: subject_role=victim); 0 of 398 generated names on the cached SDN list; two template builds have the same sha256 (`4200139d…`); an offline rebuild from the committed prose cache reproduces `cases_v1.jsonl` byte for byte (`d90c58c0…`).
  - **V-3 ✅:** 511/511 articles pass the FR-9 validator, with every template headline and fact sentence verbatim (D-14). Every truth equals a fresh relabel of the fact list.
- **Hand-check (V-4 ⏳):** `bench gen --handcheck data/cases/cases_v1.jsonl` → `labels/cases_handcheck_60.csv` (case_id, decision_truth, agree, comment) and `labels/cases_handcheck_60.md`. 60 distinct cases, 27 ESCALATE, every level ≥ 4, 24 with a same-name stranger (8 dismissal traps). The view's SOP reminders now quote the r6 step 2 wording.
- **Report inputs:** the ledger grew, so `bench report` was rerun and committed; `bench report --check` passes. `bench/run/preflight.py` now prices S-3 from `results/s2_calibration2/`.
- **Machine notes:** `.env` on the ROG holds `DEEPSEEK_API_KEY`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION` and `HF_TOKEN` (never printed). gcloud ADC works for project `namesake-bench-3011`. The repo-local git identity was set from the existing S-2 commits.

### 2026-12-14 — S-2: V-4 and V-13 passed; truth rationale text fixed
- **Rebase:** `s2-dataset` rebased onto main e7211ca (PR #10, PRD r7). Only docs changed upstream, so there were no conflicts. AGENTS.md now cites r7 (`4c23d08ffb35`).
- **V-4 ✅ (2026-12-14):** owner hand-check, 60/60; cross-checked by two independent agent reviews.
  - `labels/cases_handcheck_60.csv` is the owner's sheet (sha256 `c4cff89b0cf82e7a…`): 60 distinct cases, all `agree=y`, a comment on every row.
  - Its case IDs and decisions equal the committed selection.
- **V-13 ✅ (2026-12-14):** Cloud Billing Reports show a net cost of $0.00 after credits; $68.38 of the $70 credits remain; the earliest credit expires 2027-02-05.
- **Truth rationale fix (text only; no paid call, prose from the committed cache):**
  - Partial-resolution articles: all 50 named the charge that stays open as the resolved one ("charges_dropped for fraud"). They now say "charges_dropped of the money_laundering charge; the fraud charge stays open".
  - Name wording: 13 MATCH articles in 12 cases said "name exact" for a spelling that differs from the customer's by diacritics (Joao/João). They now say "name variant".
  - Labels are unchanged: identity, relevance, decisions and key evidence are as before.
  - Regression tests in `tests/test_label.py`; both fail on the old wording.
- **Rebuild:** `bench gen --n 300 --seed 20261214 --prose llm` (offline; 0 ledger rows added).
  - Every case was compared with its `truth.rationale` removed: 0 of 300 differ in any other field, key order included.
  - 61 cases changed rationale only.
  - The hand-check sheet's 60 IDs and decisions are unchanged, and the stratified selector picks the same 60 in the same order.
  - An audit against the generator's plan finds 0 wrong partial rationales (50 before) and 0 "name exact" on a differently spelled name (12 cases before).
- **View:** `labels/cases_handcheck_60.md` was regenerated; only 13 rationale lines changed.
- **Tool fix:** `bench gen --handcheck` used to overwrite the CSV with a blank sheet, and on this run it erased the owner's answers. The answers were restored from the owner's copy before any commit.
  - `write_sheet` now never overwrites a sheet holding answers. With the same IDs and decisions it keeps the sheet; otherwise it refuses with `FilledSheetError`. Tested in `tests/test_handcheck.py`.
- **Not changed:** `data/cases/s2_calibration_60.jsonl` and `s2_calibration2_60.jsonl` keep the old rationale wording as historical V-14 inputs. Models never see rationales (FM-2).

### 2026-12-14 — Cheaper-setup probe (branch `probe-cheap`; not part of the benchmark)
**Owner instructions:** probe two cheaper setups on the 60 V-14 attempt-2 cases (1 run, prompt p3) without changing the PRD, SOP, `config/models.yaml`, `config/report.toml` or the report. Use a worktree; ask before the paid call. Approved, with the Flash-Lite Vertex price confirmed by the owner.
- **Code (fake-mode tests in `tests/test_thinking.py`):**
  - A model entry may carry an optional `thinking` setting. DeepSeek accepts `enabled|disabled`, sent as the documented body field `thinking.type` through the SDK's `extra_body`. Vertex accepts `minimal|low|medium|high` as `thinking_config.thinking_level`. Result rows record the setting.
  - Absent means unchanged behaviour: nothing is sent and rows record `default`. Golden request bodies and URLs for the 3 contestants, recorded from the code before the change (commit f69b6a7), are byte-identical after it. The 180 committed `results/s2_calibration2` rows resume with 0 calls.
  - `bench run --preflight-worst-case-unmeasured` budgets a model with no token measurements at its worst case on every call. Without the flag, preflight still refuses it (S-3).
- **Config:** `config/models_probe.yaml`:
  - `deepseek_flash_nothink`: `deepseek-flash` alias, thinking disabled.
  - `gemini_flash_lite`: `gemini-3.1-flash-lite`, global endpoint, provider-default thinking (MINIMAL), $0.25 / $1.50 (Vertex Standard, Global).
  - 2.5 and 2.0 Flash-Lite return 404 in the project (retired); 3.5 Flash-Lite costs $0.30 / $2.50.
- **Run ($0.0751):** `bench run --cases data/cases/s2_calibration2_60.jsonl --runs 1 --models deepseek_flash_nothink,gemini_flash_lite --models-config config/models_probe.yaml --out-dir results/probe --preflight-worst-case-unmeasured --paid`: 120 rows, 0 errors, 0 format failures, all `finish_reason` stop, wall 29 s. DeepSeek reported 0 reasoning tokens on every call.
- **Result** (`results/probe/SUMMARY.md`, from `scripts/probe_summary.py`):

  | Model | Correct / 60 | Cost |
  |---|---|---|
  | deepseek_flash_nothink | 56/60, 93.3% (Wilson 84.1–97.4%) | $0.0358, $0.60 per 1,000 alerts |
  | gemini_flash_lite | 54/60, 90.0% (79.9–95.3%) | $0.0392, $0.65 per 1,000 alerts |
  | deepseek_flash (thinking on) | 60/60 | $1.66 per 1,000 |
  | gemini_flash | 60/60 | $11.76 per 1,000 |
  | gemini_pro | 60/60 | $12.60 per 1,000 |

  Both cheap setups fall inside V-14's 50–95% band on these cases. Every miss is listed in the summary.

### 2026-12-14 — S-3 prep: probe-cheap merged into the benchmark (r7 D-16)
- `probe-cheap` was rebased onto main bab217e (#8 merged): `git rebase --onto origin/main 5139dd6 probe-cheap`. The only conflict was in PROGRESS.md, with both sides kept. The ledger merged as an append: main's 1,235 rows are an exact prefix, plus 120 probe rows.
- `config/models.yaml` gains `deepseek_flash_nothink` (`deepseek-flash`, `thinking: disabled`, $0.30 / $1.20, bucket deepseek, max_output_tokens 16,384). `config/models_probe.yaml` stays as the probe record. `config/report.toml` is unchanged until S-5.
- `bench run` defaults to the four r7 contestants. The S-1 and V-14 minimal reports keep the original three, so those files stay reproducible.
- S-3 preflight prices each contestant from its own V-14-case measurements: three in `results/s2_calibration2/`, `deepseek_flash_nothink` in `results/probe/`. No worst-case flag is needed.
- **V-15 (offline part) ✅:** `tests/test_thinking.py`. The three default contestants' request payloads are byte-identical to the r6 fixtures; deepseek_flash_nothink sends thinking disabled; a resume with a different setting is refused. The S-3 row checks come with the paid run.
- The V-6 fake proof stays at 4,500 keys (3 contestants × 5 runs, as r7 V-6 states) and is pinned to those three models.
- `BENCH_FAKE=1 pytest -q`: 438 passed; ruff clean; `bench report --check` up to date.

### 2026-12-14/15 — S-3 run, Google suspension, D-17 grading, V-8 labels, S-5 report switch
- **S-3 (approved):** `bench run --cases data/cases/cases_v1.jsonl --runs 1`, then `--runs 3`, from main, under `systemd-inhibit` + `nohup`. Totals: 3,600 rows (900 per contestant, unique keys), 0 provider errors, 12 parse failures (all deepseek_flash_nothink), $22.81. V-15: every deepseek_flash_nothink row has `thinking` = disabled and 0 reasoning tokens; every other row has `default`.
- **S-4 grading:** PR #12 (4 contestants, 80-note sample, `--retry-errors`) and PR #13 (concurrency 8). gemini_flash had 775 grades when Google suspended the project. The 195 error rows (192 Vertex 403, 3 unparsed answers) moved to `grades/gemini_flash.errors.jsonl`. The grader kept sending refused calls for about 90 s, which led to FM-11 / V-16.
- **PRD r8:** the owner edited `docs/PRD.md` directly; the final newline was added at the owner's direction, so the file sha256 is `4f22e3c907e847f1…`.
- **FM-11 / V-16:** stop-on-suspension guard in the client, runner and grader (`tests/test_suspension.py`). Paid grading refuses any Gemini grader.
- **D-17 grading:** deepseek_flash on a 400-note sample (50 true-ESCALATE + 50 true-CLEAR per contestant), seeded, containing exactly the owner's 80 notes (checked before any call). 399 calls, $0.6822. FCB-0171 (unparsed answer) is FAIL with no call. FCB-0071's grader schema error was archived to `grades/deepseek_flash.errors.jsonl` and the note regraded once ($0.0023, PASS).
- **V-8:** owner labels, made blind to grader output; a second independent rater (orchestrator) agreed on 80/80. 74 PASS and 6 FAIL. One empty trailing `,,,` row from the editor was removed before commit.
- **κ (report §8):**
  - deepseek_flash on 80 notes: κ = 0.82 (0.47–1.00), raw agreement 97.5%. FR-3 rule met (≥ 0.6), so note quality uses its grades.
  - gemini_flash, partial, on its 55 labelled notes: κ = 1.00.
  - Per-contestant κ is undefined where the owner marked all 20 PASS (gemini_flash, deepseek_flash).
- **S-5 switch:** `config/report.toml` covers the full run (cases_v1, results/, 3 runs, p3, 4 contestants, grader deepseek_flash, gemini_flash marked partial).
  - Fix: an unparsed run-0 note counts as FAIL only if the grader has it in scope; D-17 grades a sample. Before the fix, deepseek_flash_nothink showed 74/104.
  - `bench report --check` passes.
- **Dry-run `bench publish`:** builds; the push gate passes once note quality is available. Still to do in S-5/S-6:
  - disclose the suspension in the report and card (D-17);
  - name the deepseek_flash vs deepseek_flash_nothink pair as the thinking comparison (FR-4);
  - write the write-up.

### 2026-12-15 — S-5/S-6 final steps (write-up, D-17 disclosure, thinking comparison)
- `docs/writeup.md` was copied from the owner's file (sha256 `3dcab490cda5ef6b…`, 906 words). Pre-approved `[writeup] extra_numbers` in `config/publish.toml`, each with a source comment: 60 (V-4), and 662, 750, 43% (S-2 paraphrase review, D-14).
- **Write-up check:** one number still fails, **$0.57** (line 21: "DeepSeek without thinking $0.57"). The report prints $0.5729. It was not added, per the owner. CI's write-up check stays red until the owner decides.
- **D-17 disclosure:** one factual paragraph, generated from `config/report.toml` `[disclosure]` plus the grade-file counts. It appears after the report's Summary and at the top of the card's Results section.
- **Card limit corrected:** "Default settings" now names the deliberate exception, deepseek_flash_nothink (thinking off, D-16).
- **FR-4:** the deepseek_flash − deepseek_flash_nothink row in report §3 is labelled "Thinking comparison (same model, thinking on vs off)".
- **Checks:** `BENCH_FAKE=1 pytest -q` 453 passed; ruff clean; `bench report --check` up to date. Dry-run `bench publish` builds with no push blockers.

