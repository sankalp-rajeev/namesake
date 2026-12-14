# Namesake: handoff (docs/HANDOFF.md)

**Approved:** PRD r5, content hash `eaa13b0c3f77`, approved by Sankalp Rajeev on 2026-12-14.
The approval accepts decisions D-1 to D-13 as written. D-4 (Vertex access) stays Provisional until V-13 passes.
The checker's warnings about decisions still marked "Proposed" are covered by this approval. The PRD's §15 handoff lives here, so editing the PRD doesn't change the approved hash.

## Where things stand (2026-12-14)
- S-0 and S-1 are merged. S-1: all 3 contestants scored 30/30 on template-prose cases, spending $0.61 → D-9 outcome: harden (D-12).
- S-4 (grader) is open as PR #2, waiting to rebase on S-1 and r5.
- S-5 (analysis) is in progress.
- V-13 (credits applied to Vertex usage) is open. The owner checks Cloud Billing → Reports for actual costs.

## Read first
PRD §1, §3.6, §4, §5.5 (SOP and contracts, updated in r5), §5.6 (D-7, D-9, D-12, D-13), §6, §9, §10.

## Next
- **S-2** (branch `s2-dataset`):
  - hardened generator and the r5 SOP text
  - LLM prose with the validator, plus the SDN name check
  - the V-14 calibration gate on 60 cases
  - the full 300-case build
  - the hand-check sheet
- **S-3** (full run): only after S-2's hand-check (V-4) **and** V-13 pass.
- **S-4 / S-5:** rebase onto main, adopt r5 (gemini_flash grader at temperature 0, `temperature_applied` per grade row, the new result-row fields), and finish.
- **S-6:** after S-5's final report.

## Constraints that must hold
- `truth`, `factors` and `generator` never reach a model (FM-2, V-5). `bench/run/prompt.py` is the only prompt builder, for contestants and graders alike.
- Every paid call goes through the ledger. Caps: **$55 Google, $5 DeepSeek**, counting the worst case for in-flight calls. **max_output_tokens 16,384**; thinking at the provider default (NFR-1, D-13).
- Primary grader: **gemini_flash at temperature 0**. Cross-grader: deepseek_flash at temperature 0, on the 60 human-labelled notes only (D-7).
- Everything runs on the Razer under WSL2, with the repo under `~/`, never `/mnt/c` (D-11). Prefix local commands with `env -u PYTHONPATH`.
- Labels are computed by code from the SOP, never by a model (D-1). All people and outlets are fictional (D-3).
- Every published number is generated from committed files (FR-4). No "first benchmark" claim; KYBench is cited (FR-5).
- Ask the owner before any paid call beyond what was approved, and before anything is published.

## Done means
- A slice is done when its V-IDs pass, with evidence in its PR (§9.4), and PROGRESS.md is updated.
- The project is done when V-12 passes.

## Out of bounds without a new PRD revision
- any §3.6 "Later" item
- further changes to the SOP or the §5.5 contracts
- a new contestant
- raising a budget cap past D-13
