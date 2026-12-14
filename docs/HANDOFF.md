# Namesake — handoff (goes in the repo as docs/HANDOFF.md)

**Approved:** PRD r4, content hash `8a0d40f593b0`, approved by Sankalp Rajeev on 2026-12-14.
The approval accepts decisions D-1 to D-11 as written. D-4 (Vertex access) stays Provisional until V-13 passes.

The PRD's §15 is kept here instead of inside the PRD, because editing the PRD would change the approved hash.

## Read first
PRD §1, §3.6, §4, §5.5 (SOP and contracts), §6, §9, §10.

## Start with
1. S-0 (repo bootstrap), on branch `s0-bootstrap`
2. S-1 (30-case end-to-end run on real providers), on branch `s1-end-to-end`

## Constraints that must hold
- `truth`, `factors` and `generator` never reach a model (FM-2, V-5).
- Every paid call goes through the ledger. Caps: $22 Google, $4 DeepSeek (NFR-1).
- Everything runs on the Razer under WSL2 (Ubuntu), with the repo under `~/`, never `/mnt/c` (D-11).
- Labels are computed by code from the SOP, never by a model (D-1).
- All people and outlets are fictional (D-3).
- Every published number is generated from committed files (FR-4).
- No "first benchmark" claim; KYBench is cited (FR-5).

## Done means
- A slice is done when its V-IDs pass, with evidence in its PR (§9.4), and PROGRESS.md is updated.
- The project is done when V-12 passes.

## Out of bounds without a new PRD revision
- any §3.6 "Later" item
- changes to the SOP or the §5.5 contracts
- a new contestant
- raising a budget cap past NFR-1

---

## Owner setup before S-1's paid calls (Razer, inside WSL2 Ubuntu, ~15 min)
0. Open a WSL terminal and work in `~/` (for example `~/code`). In Cursor, connect with "WSL: Connect" and open the folder from inside WSL.
1. Create a Google Cloud project, link it to **My Billing Account 1**, and enable the Vertex AI API.
2. Run `gcloud auth application-default login` and `gcloud config set project <id>`.
3. In Cloud Billing, add a budget alert at $25. On DeepSeek, turn on the balance alert.
4. Put `DEEPSEEK_API_KEY=...` in the repo's `.env`, which is git-ignored.
5. Before S-3 (the ~3 h full run), set Windows power to never sleep while plugged in. If the laptop or WSL stops anyway, rerun the same command: it resumes without duplicates.

---

## Kickoff prompt for Claude Code (paste as-is, from ~/projects/namesake inside WSL2 on the Razer)

```text
You are building Namesake v0. The approved spec is docs/PRD.md (r4, hash 8a0d40f593b0) and the handoff is docs/HANDOFF.md. Both files are in this folder; read both fully before doing anything. The PRD is the source of truth. If anything in it looks wrong or blocks you, stop and tell me; don't work around it. Don't change the PRD.

Task 1: S-0 (PRD §9.2, §10).
- You are in WSL2 (Ubuntu) on Windows; keep everything under ~/, never /mnt/c.
- The GitHub repo already exists: https://github.com/sankalp-rajeev/namesake (the owner named it `namesake` rather than the PRD's `namesake-bench`; record this in PROGRESS.md as a cosmetic deviation). Connect this folder (~/projects/namesake) to it as origin, without creating a new repo. If it isn't private, tell me (PRD §10 wants it private until S-6). Move namesake-PRD.md to docs/PRD.md and HANDOFF.md to docs/HANDOFF.md.
- Set up the layout from §10: uv/pyproject on Python 3.11, ruff and pytest, plus the `bench` CLI entry point with stubbed stages.
- Add one GitHub Actions workflow: ruff, then pytest with BENCH_FAKE=1. The report-staleness job is added in S-5.
- Add AGENTS.md and CLAUDE.md, each pointing to docs/PRD.md and PROGRESS.md.
- Add PROGRESS.md and .gitignore (.env, credentials, caches).
- Turn on branch protection for main (CI required, no force-push) if the plan allows it; otherwise note it in PROGRESS.md.
- Finish S-0 on branch s0-bootstrap with a PR that shows V-0 passing.

Task 2: S-1 (PRD §9.1). Branch s1-end-to-end. Build:
- the SOP labeler (pure function) with the V-1 tests, including worked examples W-1 to W-3
- a 30-case template-prose build
- the single prompt builder with the V-5 leakage test
- the client with fake mode
- the ledger with caps, with the V-7 tests
- a minimal report

Then stop and ask me before making ANY paid call. Show me the exact model IDs and prices you propose for config/models.yaml, citing the provider pricing pages you checked. After I confirm, run 1 run × 30 cases × 3 models. Report:
- per-model accuracy
- parse-failure rate
- tokens and cost per call
- the extrapolated full-run cost against the caps
- the D-9 outcome

Then tell me to check V-13 in Cloud Billing. Record everything in PROGRESS.md and open the PR with the evidence.
```
