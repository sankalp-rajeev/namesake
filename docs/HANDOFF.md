# Namesake: handoff (docs/HANDOFF.md)

**Approved:** PRD r7, content hash `4c23d08ffb35`, approved by Sankalp Rajeev on 2026-12-14.
The approval accepts decisions D-1 to D-16 as written. The PRD's §15 handoff lives here, so editing this file doesn't change the approved hash. The checker's notes about decisions still marked "Proposed" are covered by this approval.

## Where things stand (2026-12-14, evening)
- Merged: S-0, S-1, S-4 code, S-5 code, S-3 code, S-6 tooling, PRD r6.
- **S-2** is PR #8 (branch `s2-dataset`, rebased onto main). The calibration gate V-14 is recorded as saturated: all three original contestants scored 60/60 on attempt 2. The PR waits on **V-4**, the owner's hand-check of 60 cases (`labels/cases_handcheck_60.csv`). An independent review by the orchestrator agreed with all 60 truth decisions.
- **Known label-text bug to fix in PR #8 after V-4:** in every partial-resolution article (50 across the 300 cases), `truth.rationale` names the charge that stays open as the one that was resolved. Thirteen rationales also say "name exact" for a diacritic variant (Joao/João). Decisions, identity and relevance flags are correct; only the rationale text is wrong. It is published on Hugging Face, so it must be fixed before S-6.
- **Cheaper-setup probe** is on branch `probe-cheap` (no PR yet): deepseek_flash with thinking off scored 56/60 and Gemini 3.1 Flash-Lite 54/60, against 60/60 for the contestants. This led to r7's D-16. The branch holds the per-model `thinking` setting, its tests and 120 ledger rows.
- **V-13 passed (2026-12-14):** Cloud Billing Reports show a net cost of $0.00 for December after credits. $68.38 of $70 in credits remain, every credit covers all of Google Cloud, and the earliest expires 2027-02-05.
- Ledger totals: Google $3.73 of $55, DeepSeek $0.91 of $5 (including the probe rows on `probe-cheap`).

## Read first
PRD §1, §3.5 (no out-of-pocket spend), §4, §5.5 (SOP and contracts), §5.6 (D-7, D-9, D-14, D-15, D-16), §5.8, §6, §9, §10.

## Next, in order
1. **V-4:** the owner finishes the hand-check (must be 60/60).
2. **PR #8:** fix the rationale text (generator only; every field except `truth.rationale` must stay byte-identical, and no paid calls), update `AGENTS.md` to cite r7, take it out of draft, and the owner merges.
3. **`probe-cheap`:** rebase with `git rebase --onto origin/main origin/s2-dataset`, open the PR, and the owner merges. Its ledger rows must reach main **before any paid call from the main tree**. Move `deepseek_flash_nothink` (thinking disabled) into `config/models.yaml` and add it to `config/report.toml` contestants (D-16, V-15).
4. **S-3:** 4 contestants × 3 runs × 300 cases = 3,600 calls (`--runs 3`), only after steps 1–3, with the preflight showing all four contestants measured and within the usable budget. Disable sleep on the ROG.
5. **S-4:** grade the 1,200 run-0 notes. The owner labels 80 notes (20 per contestant) in `labels/notes_human_80.csv`, blind to the grader.
6. **S-5:** switch `config/report.toml` to `cases_v1.jsonl`, the full results, 3 runs and prompt `p3`; generate the final report, including the thinking-on vs thinking-off comparison.
7. **S-6:** `bench publish` → owner reviews → `--push` (private) → owner reviews on HF → `--make-public` → V-12. The orchestrator writes `docs/writeup.md`.

## Constraints that must hold
- **No out-of-pocket spend (§3.5).** Google usage only from the credits, DeepSeek only from the existing prepaid balance. On any net charge in Cloud Billing, stop all paid calls (FM-8).
- `truth`, `factors` and `generator` never reach a model (FM-2, V-5). `bench/run/prompt.py` is the only prompt builder, for contestants and graders alike.
- Every paid call goes through the ledger. Caps: **$55 Google, $5 DeepSeek**, counting the worst case for in-flight calls; **max_output_tokens 16,384** (NFR-1, D-13). DeepSeek headroom is about $0.70 after S-3 and grading. If it gets tight, run DeepSeek in off-peak hours at half price; never raise the cap past the prepaid balance.
- Thinking stays at the provider default for gemini_flash, gemini_pro and deepseek_flash, whose requests must stay byte-identical to r6. Only deepseek_flash_nothink sends a thinking setting (disabled) (A-5, D-16, V-15).
- Primary grader: **gemini_flash at temperature 0**. Cross-grader: deepseek_flash at temperature 0, on the 80 human-labelled notes only (D-7).
- Everything runs on the ROG laptop (native Ubuntu), repo at `~/projects/namesake`, one Claude Code session (D-11). Prefix uv commands with `env -u PYTHONPATH`. The ledger keeps its historical name `ledger/razer-wsl.jsonl`.
- Labels are computed by code from the SOP, never by a model (D-1). Fact sentences are verbatim; the LLM writes only neutral background (D-14). All people and outlets are fictional (D-3).
- Every published number is generated from committed files (FR-4). No "first benchmark" claim; KYBench is cited (FR-5).
- Ask the owner before any paid call beyond what was approved, and before anything is published. Never paste `.env` contents anywhere.

## Done means
- A slice is done when its V-IDs pass, with evidence in its PR (§9.4), and PROGRESS.md is updated.
- The project is done when V-12 passes.

## Out of bounds without a new PRD revision
- any §3.6 "Later" item, including Gemini Flash-Lite as a contestant
- further changes to the SOP or the §5.5 contracts
- another contestant or another thinking setting
- raising a budget cap past D-13
