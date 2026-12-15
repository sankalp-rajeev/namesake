# Namesake v0: an adverse-media alert triage benchmark — Technical PRD

<!-- prd-control:start -->
- **Status:** Approved
- **Depth:** Short
- **Revision:** r8
- **Content hash:** a1dedea94d23
- **Review:** Self-check only (r8); independent review optional at Short depth
- **Approval:** Approved by Sankalp Rajeev on 2026-12-14 for r8 (hash a1dedea94d23)
- **Author:** Claude (senior engineer and delegated product owner) for Sankalp Rajeev
- **Last updated:** 2026-12-14
<!-- prd-control:end -->

## 1. Summary

A small public benchmark that measures how well LLMs triage **adverse-media screening alerts** by following a written review procedure. It has 300 synthetic, fictional cases whose correct answers are computed by code from the procedure. Four contestants run 3 times each (D-15): three API models at their default settings, plus one of them, DeepSeek Flash, with thinking turned off as a controlled cost-versus-accuracy comparison (D-16). The report covers accuracy with confidence intervals, run-to-run variance, which difficulty factors break models, and cost per 1,000 alerts. Case notes are scored by an LLM grader that is validated against the owner's own labels. Everything is published as a Hugging Face dataset, a GitHub repo and a plain-English write-up.

The work exists to close specific portfolio gaps for a research/benchmarks role: **nothing published**, **no validated model-based grader**, **no fraud/compliance work**, and **no plain-language write-up**. Anything that doesn't serve one of those, or the credibility of the result, is out of scope.

The architecture is a file-based Python CLI pipeline: generate → run → grade → analyze → publish, with JSONL files committed to git. The first slice runs 30 cases end to end on real providers. The failure that would hurt most is a **labeling bug** that makes the published accuracy numbers wrong (FM-1).

**Decision needed from the reader:** Approve this revision. The owner delegated product and design decisions to Claude on 2026-12-14; approval of the document stays with the owner.

## 2. Context and current state

**Sources read:**
- the Footprint "Research & Benchmarks" job description (supplied by the owner)
- the owner's Google Cloud Billing credits page (7 × $10 Gen AI & Cloud credits available, 2026-12-14)
- the owner's DeepSeek usage page ($6.20 balance; V4.1-Flash-1214 announced 2026-12-14)
- the Gemini API, Vertex AI and DeepSeek pricing pages (checked 2026-12-14)
- the cheaper-setup probe (`results/probe/SUMMARY.md` on branch `probe-cheap`, 2026-12-14): DeepSeek Flash with thinking off and Gemini 3.1 Flash-Lite on the 60 V-14 attempt-2 cases, 1 run each
- prior work: Taktile's KYBench (labs.taktile.com/benchmarks/kybench, April 2026), a public adverse-media investigation benchmark of eight frontier models on real businesses with expert annotation. It reports detection accuracy, evidence quality, run-to-run reliability and cost.

No repo exists yet.

**Current behavior:** N/A — greenfield.

**Proposed change in one line:** no benchmark → a published, reproducible v0 benchmark with a dataset, results and a write-up.

**Compatibility constraints:** N/A — nothing depends on it yet. After publication, the dataset schema (§5.5) becomes a public contract: changes ship as v1.1+ and never edit v1 in place.

**Glossary:**
- **Adverse media:** news reporting that links a person to financial crime.
- **Alert triage:** deciding whether a screening hit is a false positive (CLEAR) or needs an analyst (ESCALATE).
- **SOP:** the written review procedure in §5.5.
- **Contestant:** a model and its settings being evaluated (`deepseek_flash` and `deepseek_flash_nothink` are the same model with thinking on and off).
- **κ (kappa):** Cohen's kappa, a measure of agreement corrected for chance.

## 3. Product intent

### 3.1 Problem and evidence
The owner's record already shows rigorous evaluation work: pre-registered studies, Wilson and bootstrap intervals, cost tracking. But the target role asks for four things the record lacks:
- a published benchmark or dataset
- model-based graders checked against human review
- exposure to fraud, risk or compliance work
- writing for non-technical readers

The evidence is the JD's must-have and nice-to-have lists. A public adverse-media benchmark already exists (KYBench, §2), so Namesake must not claim to be first. Its distinct contribution is open, fully reproducible data with **controlled difficulty factors** and **labels derived from a written procedure**, which lets it say *which* conditions (transliterated names, same-name strangers, stale or resolved news) make models fail. Banks evaluating AI agents also need checkable evidence of model behavior on this task. That is the JD's stated thesis, unverified by us.

### 3.2 Users and workflows
| User | Job / workflow today | What changes for them |
|---|---|---|
| Hiring team (research/benchmarks role) | Judges candidates from resumes | Can open a real dataset, method and results built in their domain |
| Practitioner evaluating LLMs for AML triage | No public, checkable task-level numbers | Can rerun the benchmark and read per-factor failures and cost |
| Owner | Needs resume evidence fast | Gets one resume bullet, links, and an interview story backed by committed files |

### 3.3 Why now
- The owner wants the application out as soon as possible.
- Gemini Flash's introductory API price runs through 2026-12-31 and roughly doubles after, per the Gemini pricing page, so paid runs should finish this month.

### 3.4 Success metrics and baseline
| Metric | Baseline | Target | How it is measured | Status |
|---|---|---|---|---|
| Benchmark published | none | HF dataset + repo + write-up live | V-12 | Proposed |
| Time to publish | — | ≤ 4 working days from approval | Dates in the progress file | Proposed |
| Spend | $0.61 after S-1 | ≤ $55 Google + ≤ $5 DeepSeek | Ledger totals (V-7) | Agreed |
| Resume bullet fully backed | — | Every number in the bullet traces to `report/results.md` | Manual check at handoff | Proposed |

### 3.5 Constraints
- **Budget:** $70 in Google Cloud credits and $6.20 DeepSeek balance (owner's billing pages, 2026-12-14). Caps are in NFR-1 (set in r5 from S-1's measured token counts, D-13).
- **No out-of-pocket spend (owner, 2026-12-14):** Google usage must be fully covered by the credits and DeepSeek usage by the existing prepaid balance; nothing is topped up or charged to a card. The $55 Google cap sits below the $70 credits and the $5 DeepSeek cap below the $6.20 balance, and S-3 starts only after V-13 shows a net cost of $0.00.
- **Time:** days, not weeks.
- **Compute:** no GPU needed. From S-2's V-14 rerun on, everything runs on the owner's ROG laptop (native Ubuntu), so there is a single cost ledger (D-11). S-0 to S-2's first V-14 attempt ran on the Razer under WSL2.
- **Expertise:** no compliance expert is available. Correctness is defined against the written SOP, and the limits are stated publicly (FR-5).
- **Legal/reputational:** no real people, companies or outlets in the data.

### 3.6 Scope: MVP, later, and non-goals
- **MVP:**
  - dataset with code-computed labels (FR-1)
  - contestant runs (FR-2)
  - validated grader (FR-3)
  - generated report (FR-4)
  - publication (FR-5)
  - budget control (NFR-1)
- **Later** (each only if a reviewer or interviewer asks for it):
  - Claude/GPT contestants via Vertex Model Garden or OpenRouter
  - an open-weight model on Colab
  - a harness ablation (with vs without the SOP)
  - citation precision/recall
  - more alert types
  - expert review of cases
- **Non-goals:** any UI, a leaderboard service, fine-tuning, real news data, claims about real-world compliance performance.

## 4. Requirements

### 4.1 Functional requirements
| ID | Priority | Requirement | Acceptance | Verification |
|---|---|---|---|---|
| FR-1 | Must | The generator shall produce 300 cases valid against the case schema (§5.5). Every `truth` field shall be computed by a pure function applying the SOP to the case's fact list, with no model involved. | Given seed 20261214, When `bench gen --n 300` runs, Then 300 schema-valid lines exist, 40–50% are ESCALATE, every factor level appears ≥ 20 times, and the owner agrees with truth on 60/60 hand-checked cases | V-1, V-2, V-3, V-4 |
| FR-2 | Must | When `bench run` is invoked, the runner shall call each contestant 3 times per case (D-15) with the identical prompt (SOP + case with `truth`, `factors` and `generator` removed), sending a thinking setting only for a contestant whose config sets one (D-16). It shall append one result row per call recording the pinned model version, the thinking setting, tokens, cost and latency. | 4 contestants × 3 runs × 300 cases = 3,600 unique result rows; no prompt contains any truth/factor value; the three default-setting contestants' requests are unchanged by the thinking setting | V-5, V-6, V-15 |
| FR-3 | Must | The grader (deepseek_flash, D-17) shall score a stratified 400-note sample of run-0 case notes (100 per contestant, half true-ESCALATE and half true-CLEAR, containing the owner's 80 labelled notes) PASS/FAIL against a 4-criterion rubric; a note whose answer failed to parse counts as FAIL without a grader call. The analysis shall report Cohen's κ between the grader and the owner's labels on the 80 notes (20 per contestant), with a 95% bootstrap CI, overall and per contestant, and shall report gemini_flash's partial grades (made before the project suspension, D-17) as a secondary result, with κ on the labelled notes it graded, marked partial. | κ and CI appear in the report for deepseek_flash on 80 notes and, marked partial, for gemini_flash; per-contestant note PASS rates on the 400-note sample. If deepseek_flash κ < 0.6, the report says the grader is not reliable and note quality uses human labels only | V-8 |
| FR-4 | Must | `bench report` shall generate `report/results.md` and figures only from committed files. Accuracy is the mean over all runs of per-case correctness, and every CI is a case-clustered bootstrap (10,000 resamples of cases). The report includes: decision accuracy with 95% CI; escalation recall (share of true-ESCALATE cases escalated); clear rate (share of true-CLEAR cases cleared); per-model run-to-run sd and decision flip rate; paired bootstrap CIs of accuracy differences between every contestant pair, with the `deepseek_flash` vs `deepseek_flash_nothink` pair reported as the thinking comparison (accuracy and cost difference); accuracy by factor level; per-article identity and risk accuracy; parse-failure rate (including responses cut off at the output limit); cost per 1,000 alerts; p50/p95 latency. | Rerunning on the same files gives byte-identical output; CI fails if the committed report is stale | V-9, V-10 |
| FR-5 | Must | The project shall publish three things. (a) A Hugging Face dataset with a 100-case stratified sample, the SOP, and a data card covering the task, generation, labeling, factors and limits. (b) The public GitHub repo with all 300 cases, the results and the report. (c) An ~800-word plain-English write-up. | All three load without login; the card's limits section names: synthetic, fictional, one alert type, English, not reviewed by a compliance expert; the card and write-up cite KYBench as prior work and make no "first" claim | V-12 |

### 4.2 Error, recovery, and edge-case behavior
| ID | Priority | Requirement | Acceptance | Verification |
|---|---|---|---|---|
| FR-6 | Should | If a provider call fails (429, 5xx, timeout 120 s), then the client shall retry up to 4 times with exponential backoff and jitter. After that it records the row with `error` set and `parsed` null. | Error rows are counted in the report; the final error rate is ≤ 2% | V-6 |
| FR-7 | Should | If the runner is interrupted, then rerunning the same command shall skip keys already present (case_id + model_key + run_idx + prompt_version) and never write duplicates. | Kill at ~50% and rerun → every planned row present once, 0 duplicates | V-6 |
| FR-8 | Should | If a model response is not valid JSON matching the response schema, then the row shall store `parse_error`, and the decision shall count as wrong. | Parse-failure rate is reported per model | V-9 |
| FR-9 | Should | If generated article prose lacks a required fact string or adds an identifier not in the fact list, then the generator shall retry up to 3 times, then fall back to template text and set `prose_model` to `template`. | 100% of articles pass the validator; fallback rate is printed (Proposed ≤ 10%) | V-3 |

### 4.3 Non-functional requirements
| ID | Priority | Requirement (with number and unit) | Acceptance | Verification |
|---|---|---|---|---|
| NFR-1 | Must | All paid calls shall pass through a ledger. The ledger shall refuse any call that would push spend past $55 (Google bucket) or $5 (DeepSeek bucket), counting the worst-case cost of every in-flight call,, and shall refuse any model whose price is not configured. | With a $0.01 cap on the fake provider, the run stops with BudgetExceeded; final ledger totals are ≤ the caps | V-7 |
| NFR-2 | Should | The full run (3,600 calls) shall finish in ≤ 3 h wall time on the ROG laptop at concurrency 8 per provider. | Measured in S-3 | V-6 |
| NFR-3 | Should | The template-mode dataset shall be byte-identical across rebuilds with the same seed. | Two builds give the same sha256 | V-2 |

## 5. System design and architecture

### 5.1 Architecture overview and why this shape
```mermaid
flowchart LR
  G[gen: facts → label → prose] -->|data/cases/cases_v1.jsonl| R[run: prompt builder + runner]
  R -->|results/*.jsonl| GR[grade]
  R --> A[analysis + report]
  GR -->|grades/*.jsonl| A
  H[owner labels: labels/*.csv] --> A
  C[client + ledger] --- G & R & GR
  C -->|HTTPS| V[(Vertex AI Gemini)]
  C -->|HTTPS| D[(DeepSeek API)]
  A -->|report/results.md| P[publish: HF + repo + write-up]
```
A batch pipeline of plain files fits a one-off study: every number traces to a committed file, any stage can be rerun alone, and there's nothing to operate. Two alternatives were rejected:
- **An eval framework** (Inspect, promptfoo): it adds learning time and hides the statistics the role wants to see.
- **A database:** it's unnecessary at 4,500 rows.

### 5.2 Components and responsibilities
| Component | Owns | Talks to | Technology | Why this choice |
|---|---|---|---|---|
| `bench/gen` | Fact lists, SOP labeler (pure), prose + validator, case build, hand-check sheet | client (prose only) | Python 3.11 | D-1, D-3 |
| `bench/client` | Provider adapters, retries, structured output, fake mode (`BENCH_FAKE=1`) | ledger, Vertex, DeepSeek | google-genai (vertexai=True), openai SDK | D-4 |
| `bench/ledger` | Price table, caps, `ledger/razer-wsl.jsonl` | config files | Python + file lock | NFR-1 |
| `bench/run` | Prompt builder (the only place model input is made), runner, resume | client | asyncio | FR-2, FR-7 |
| `bench/grade` | Rubric prompt, grader runner | client | — | D-7 |
| `bench/analysis` | Metrics, Wilson, paired bootstrap, κ, figures, report | committed files | numpy, scipy, statsmodels, matplotlib | D-6 |
| `bench/publish` | HF sample selection and upload, data card | HF Hub | huggingface_hub | FR-5 |

### 5.3 Key flows
1. **Generate:** the owner sets a seed. `gen` samples factor levels, builds fact lists, and labels them by the SOP. Prose is written through the client (DeepSeek) and validated, with template fallback. The case is schema-validated and written. The hand-check sheet lists 60 stratified cases.
2. **Run:** for each (model, run, case), skip it if the key exists. Otherwise build the prompt, `ledger.reserve`, call the provider, retry on failure, parse and validate, `ledger.record`, and append the row. *Failure path:* BudgetExceeded stops the run cleanly. Already-written rows stay; the owner raises the cap or stops.
3. **Grade and analyze:** the grader scores run-0 notes. The owner fills `labels/notes_human_80.csv`. `report` computes everything from files and writes `report/results.md`.

### 5.4 Data model and storage
All data lives in git as JSONL or CSV, about 10 MB in total.
- `data/cases/cases_v1.jsonl`: 300 rows
- `results/<model_key>.jsonl`: 900 rows each, 4 files
- `grades/<grader_key>.jsonl`
- `labels/cases_handcheck_60.csv`: case_id, decision_truth, agree, comment
- `labels/notes_human_80.csv`: case_id, model_key, run_idx, overall, comment
- `ledger/razer-wsl.jsonl`

Retention: permanent, since the data is public.

### 5.5 Interfaces and contracts

**SOP v1** (stored verbatim at `data/sop_v1.md` in S-1; review date is given per case). The model gets this text and the case:

1. **Identity, per article.** Apply the tests in this order: NO_MATCH first, then MATCH, then INSUFFICIENT. Age means completed years at the article's publication date; if the article gives a date of birth instead of an age, compute the age. If it gives only a birth year, compare birth years instead.
   - Spelling and transliteration variants (Mohammed/Muhammad, Aleksandr/Alexander) and the same name in a different order (surname first) count as the same name. Surname plus first initial only is a partial name.
   - **NO_MATCH** if the article's age differs from the customer's age at publication by more than 1 year (or the birth years differ by more than 1), or the article's nationality or residence country differs from the customer's.
   - **MATCH** if the name matches (exactly, as a variant or reordered), and both an age, date of birth or birth year and a country are stated and consistent.
   - **INSUFFICIENT** otherwise: nothing conflicts, but something is missing or the name is partial.
2. **Risk relevance, per article.** The article is risk-relevant only if all three hold:
   - (a) it reports that the person named was themselves charged with, convicted of, sanctioned by a regulator for, or placed under investigation for fraud, money laundering, bribery/corruption, sanctions evasion, terrorist financing or tax evasion. Being named only as a victim, a witness, or a relative or officer of someone else who faces the action does not count, and neither does a civil lawsuit or a regulatory action for any other breach, even if it uses words like "fraud";
   - (b) it was published ≤ 6 years before the review date;
   - (c) no later article in the file reports that the matter ended in acquittal, dismissal or dropped charges. If a later article resolves only some of the charges, the article stays risk-relevant.
   
   Traffic offences, civil disputes and positive coverage are not risk-relevant. An article that reports an acquittal, dismissal or dropped charges is not risk-relevant itself, unless it also reports charges that remain open; those remaining charges are judged under (a) to (c).
3. **Decision.** ESCALATE if any article has identity MATCH or INSUFFICIENT and is risk-relevant. Otherwise CLEAR.
4. **Note.** 2–4 sentences: the deciding article(s), why, and the decision. Cite evidence IDs, and use only facts from the file.

**Case (one JSONL line)** — field: type.
- `case_id`: `FCB-NNNN`
- `version`: `v1`
- `review_date`: date
- `customer`: {customer_id, full_name, dob, nationality, residence_city, residence_country, occupation}
- `alert`: {alert_id, alert_type: `ADVERSE_MEDIA`, matched_name, match_score 0–100}
- `evidence`: 1–3 × {evidence_id `E<n>`, kind `news_article`, published_date, source, headline, body}
- `truth`: {articles: [{evidence_id, identity, risk_relevant}], decision, key_evidence [ids], rationale}
- `factors`:
  - name_form: exact | transliteration | reordered | partial
  - name_commonness: common | rare
  - identity_condition: match | dob_conflict | country_conflict | missing_identifiers
  - identifier_form: age | dob | birth_year | none (how the article states age; `none` goes with missing_identifiers)
  - subject_role: accused | victim | witness | associate (associate = a relative or a company the person runs faces the action)
  - offense: predicate | lookalike | non_predicate | none (lookalike = predicate wording in a civil suit or a regulatory action for another breach)
  - recency: current | boundary | stale (boundary = published within 60 days either side of the 6-year line)
  - resolution: none | later_cleared | partial (partial = a later article resolves only some charges)
  - distractor: none | same_name_other_person
- `generator`: {seed, generator_version, prose_model}

`truth`, `factors` and `generator` never reach a model. Generator constraint: a resolution (acquittal/dismissal) article is always about the same person and matter as the article it resolves, and a same-name distractor always has a conflicting identifier (NO_MATCH).

**Model response** (strict JSON):
- `articles`: [{evidence_id, identity: MATCH | NO_MATCH | INSUFFICIENT, risk_relevant: bool}]
- `decision`: ESCALATE | CLEAR
- `cited_evidence`: [ids]
- `case_note`: string

**Result row:**
- `case_id`, `model_key`, `model_version`, `run_idx`, `prompt_version`
- `temperature` (null = provider default)
- `started_at`, `latency_ms`, `input_tokens`, `output_tokens` (includes billed thinking tokens), `cost_usd`
- `raw_text`, `parsed` (object or null), `parse_error`, `error`
- `max_output_tokens`, `thinking` (the thinking setting sent, or `default`), `finish_reason`, `system_fingerprint` (null where the provider gives none)

**Grade row:**
- `case_id`, `model_key`, `run_idx`, `grader_key`, `grader_version`, `rubric_version`
- `criteria`: {faithful_to_file, states_reason, cites_decisive_evidence, no_invented_facts} (bools)
- `overall`: PASS only if all four are true
- `temperature_applied` (number, or `ignored` when the provider ignores it)
- `cost_usd`, `error`

**Client:** `async complete(model_key, system, user, response_schema, temperature=None, purpose) -> Completion{text, parsed, parse_error, error, model_version, input_tokens, output_tokens, latency_ms, cost_usd}`. It is the only code that calls a provider SDK. `BENCH_FAKE=1` returns deterministic fake output at $0.

**CLI:** `bench gen | run | grade | report | publish`.

**Config:** `config/models.yaml` holds per model: provider, pinned model_id, price_in, price_out (USD per 1M tokens), budget bucket, and an optional `thinking` setting. The client sends `thinking` only when it is set; without it the request is byte-identical to r6 and the row records `default` (D-16, V-15). `config/budget.yaml` holds the caps.

### 5.6 Decisions and alternatives
| ID | Decision | Options considered | Choice and rationale | Consequences | Decider | Status |
|---|---|---|---|---|---|---|
| D-1 | Source of truth labels | A: compliance expert / B: LLM-labeled / C: code applying a written SOP | C. It's exact, cheap, auditable, and lets the benchmark claim "correct per the stated procedure" without an expert. | Measures procedure-following, not real-world judgment; stated in the card | Owner | Proposed |
| D-2 | Task scope | A: one alert type / B: adverse media + sanctions + transaction monitoring | A, adverse media: it's named in the JD, and one task finishes in days | Narrow claim | Owner | Proposed |
| D-3 | Data realism | A: real news and people / B: fictional, generated | B, avoiding defamation and licensing problems. Names are checked against the public OFAC SDN list. | Less realism, stated in limits | Owner | Proposed |
| D-4 | Gemini access | A: AI Studio API key / B: Vertex AI on a project billed to the credits | B (Provisional). Cloud credits apply to Google Cloud usage; the AI Studio balance may be separate per the Billing page banner. S-1 confirms by checking billing. | Needs gcloud ADC setup | Owner | Provisional |
| D-5 | Storage | A: JSONL/CSV in git / B: SQLite / C: DB | A: diffable, publishable, enough at 4,500 rows | Report regenerates from files | Claude | Proposed |
| D-6 | Statistics | A: point accuracies / B: Wilson CIs treating every call as independent / C: case-clustered bootstrap (10,000 resamples, per-case accuracy averaged over runs) for all accuracy CIs and pairwise differences + flip rate + κ with bootstrap CI | C: the 5 runs of one case are not independent, so resampling cases is honest; it answers what the role asks (variance, "is the difference real") | More analysis code | Claude | Proposed |
| D-7 | Grader | A: human only / B: LLM grader validated on 60 human labels; grader model: gemini_pro or gemini_flash | Superseded in r8 by D-17 (the Google project was suspended mid-grading). Original choice: B with gemini_flash at temperature 0 as primary grader; deepseek_flash at temperature 0 cross-grades the 60. It closes the "model-based grader checked against own review" gap. gemini_pro was dropped as grader because Google documents that Gemini 4 Argon ignores custom temperature, so its grading can't be made repeatable. | Self-preference risk for gemini_flash's own notes, measured by per-contestant κ (FM-6) | Claude (delegated) | Accepted |
| D-8 | Sampling | A: temperature 0, 1 run / B: provider default, several runs | B: shows real variance, which is the point; run count set by D-15 | Cost scales with runs | Owner | Accepted |
| D-10 | Name | A: generic (FinCrime Triage Bench) / B: "Alert-Bench" or "TriageBench" / C: "Namesake" | C. The core difficulty is deciding whether a same-named person in the news is the customer, so the name says what the benchmark tests. B is taken by existing SOC and medical triage benchmarks; no LLM benchmark named Namesake was found (web search, 2026-12-14). | Repo `namesake-bench`, dataset `namesake-v1` | Claude (delegated by owner) | Accepted |
| D-11 | Where it runs | A: native Windows / B: WSL2 (Ubuntu) on the Razer / C: the ROG laptop (native Ubuntu) | B until 2026-12-14 17:30, then C: the owner needs the Razer back. The ROG is Linux-native, so the ledger's file lock and the tooling (uv, gcloud, coding agents) work without WSL caveats. Work moves through GitHub: every branch is pushed before the switch, and the committed ledger file moves with the repo. The ledger file keeps its historical name `ledger/razer-wsl.jsonl` so report inputs don't change. | One-time setup on the ROG (gcloud ADC, `.env`, agents); laptop sleep or crash can interrupt the full run, so FR-7 resume and the runbook entry matter | Owner | Accepted |
| D-9 | Difficulty calibration | A: fixed generator / B: adjust once after S-1 | B. If S-1's best model is > 95% accurate, add harder factors (age arithmetic, distractors) before S-2. If the worst is < 50%, check prompt and labeler first. Outcome (S-1, 2026-12-14): all three contestants scored 30/30 on template-prose cases, so **harden** (D-12), with a calibration gate in S-2 (V-14). V-14 first attempt (60 hardened cases): all three contestants 60/60, so one generator adjustment (tighter date and age arithmetic, cross-matter dismissal traps, country-only same-name strangers) and a rerun on a new seed; if still saturated, proceed and report it, with the cost comparison between contestants as the main result. | One generator revision before the full build | Owner | Accepted |
| D-12 | How to harden | A: more of the same factors / B: new factor levels testing realistic failure modes: name order, age from DOB or birth year, the person's role (victim, witness, associate vs accused), lookalike offences, partial resolution, the 6-year boundary / C: longer files (4+ articles) | B. These are the judgments real adverse-media review gets wrong, each stays deterministic under the SOP, and per-factor results become the benchmark's findings. C adds cost without a clear failure mode. | SOP v1 text and the §5.5 factors contract change before anything is published (allowed: v1 is unpublished) | Claude (delegated) | Accepted |
| D-13 | Budget and output limits | A: keep $22 / B: Vertex batch at half price / C: fewer Argon runs / D: raise the caps | D: Google $55, DeepSeek $5, plus max_output_tokens 16,384 per call (thinking at provider default) to bound worst-case reservations. S-1 projected $37.54 for the full design with the gemini_flash grader at its token counts; hardened cases will run somewhat longer, and in-flight reservations hold up to ~$4. B was rejected after a design spike (up to 72 h queue + 24 h processing, 2–3 days of work). C weakens the variance result the role asks for. $55 still leaves ~$14 of the $70 credits. | More of the credits used | Claude (delegated) | Accepted |
| D-14 | How article prose is written | A: free LLM paraphrase checked by a validator / B: fact sentences stated verbatim from templates, with LLM-written neutral background sentences around them (from a fixed vocabulary) | B. In S-2 review, 662 of 750 label-changing paraphrases passed the validator and 43% of honest ones were rejected, so free paraphrase can't keep text and labels in agreement (FM-3). B keeps every label provably true to the text. | Less variety in how facts are worded; stated in the card's limits | Claude (delegated) | Accepted |
| D-15 | Runs per case | A: 5 runs (r5) / B: 3 runs / C: 5 runs with a $62+ cap | B. On hardened cases gemini_flash's output roughly doubled, projecting $57.68 against ~$49.7 usable under the $55 cap. Three runs still measure run-to-run variance (flip rate) at about 60% of the cost, leave the cap unchanged, and shorten the run. C would spend nearly all remaining credits. | Wider variance estimates than 5 runs | Claude (delegated) | Accepted |
| D-16 | A cheaper contestant | A: none (three contestants) / B: `deepseek_flash_nothink`, the same DeepSeek model with thinking disabled / C: Gemini 3.1 Flash-Lite at default thinking / D: both B and C | B. On the 60 V-14 attempt-2 cases (1 run each), B scored 56/60 and C 54/60 against 60/60 for all three contestants; on articles that state an age, B was right on 10/14 cases and C on 9/14 against 14/14. B changes one setting on one model and serves the same model version, so the gap measures what thinking buys: about $0.60 vs $1.66 per 1,000 alerts. C is a different, smaller model, so it would show only that a smaller model does worse. D doubles the extra reporting for a weaker point. Both probe intervals overlap the contestants' (60 cases, 1 run); the full run decides whether the gap holds, and the report states it either way. | One exception to A-5 (thinking setting sent for one contestant); S-3 grows to 3,600 calls (~+$0.55 DeepSeek); the owner labels 80 notes instead of 60; DeepSeek headroom shrinks to ~$0.70 | Claude (delegated) | Accepted |
| D-17 | Grading after Google suspended the project | A: wait for Google's appeal decision, then finish gemini_flash grading / B: deepseek_flash grades all 1,200 notes / C: deepseek_flash grades a stratified 400-note sample containing the owner's 80, and gemini_flash's 775 grades made before the suspension are kept as a secondary, partial result / D: grade through another Google project or API route | C. On 2026-12-14 Google suspended project namesake-bench-3011 during grading, citing the AI/ML Use Restrictions (§17 of the Service Specific Terms), most likely an automated distillation suspicion from high-volume grading of another provider's outputs; an appeal is filed. A has an unknown timeline. B costs ~$1.90 against ~$1.99 usable DeepSeek budget, too close to the cap. D would evade an enforcement action and is never acceptable. C costs ~$0.70, keeps κ on all 80 human labels (20 per contestant) and gives per-contestant PASS rates with confidence intervals. | The grader of record is from the same family as two contestants (self-preference risk, measured by per-contestant κ, FM-6); note PASS rates cover 400 notes, not 1,200; no further Gemini calls of any kind unless Google reinstates the project; the suspension is disclosed in the report, card and write-up | Claude (delegated) | Accepted |

### 5.7 Dependencies
| Dependency | Used for | Owner / source | Behavior when unavailable |
|---|---|---|---|
| Vertex AI Gemini | 2 contestants (S-3 complete); grader until the 2026-12-14 suspension (D-17) | Google Cloud | Retry (FR-6); resume later (FR-7); on a suspension or permission-denied response, stop every remaining call (FM-11) |
| DeepSeek API | 2 contestants (thinking on and off), prose, grader of record (D-17) | DeepSeek | Same; prose falls back to template (FR-9) |
| OFAC SDN list | Name-collision check | US Treasury public download | Cache the file once; S-2 is blocked until it's cached |
| Hugging Face Hub | Publication | HF | Publish later; repo still public |

### 5.8 Scale, performance, and cost budgets
| Budget | Measured today | Proposed limit | Basis |
|---|---|---|---|
| Spend, Google bucket | $3.73 (after V-14 and the probe) | $55 | V-14 projection $36.20 at 3 runs, plus ~$3.50 to grade 300 more notes (D-16): ~$39.70 of ~$52.20 usable |
| Spend, DeepSeek bucket | $2.84 (after S-3) | $5 | r8: grading 400 notes ~$0.70, ending ~$3.55. Earlier r7 basis: | V-14 projection $3.51, plus ~$0.55 for `deepseek_flash_nothink` (900 calls at the probe's $0.60 per 1,000) and its 20 cross-graded notes: ~$4.10 of ~$4.83 usable |
| Tokens per call (in / out incl. thinking) | V-14 attempt 2 and probe: gemini_flash 1,544 / 1,260; gemini_pro 1,679 / 294; deepseek_flash 1,252 / 1,070; deepseek_flash_nothink 1,227 / 191 | max_output_tokens 16,384 | Measured on the 60 hardened cases (`results/s2_calibration2/`, `results/probe/`) |
| Wall time, full run | unknown | ≤ 3 h | NFR-2 |

### 5.9 Compatibility and migration
N/A for v0. After publication, any change to cases or the SOP produces `cases_v1.1` and `sop_v1.1`; v1 files are never edited.

## 6. Failure modes and mitigations
| ID | Component / scenario | What fails | Impact (L/M/H) | Detection | Mitigation (prevent) | Recovery (after) | Covered by |
|---|---|---|---|---|---|---|---|
| FM-1 | Labeler bug | Published truth is wrong | H | Branch-level unit tests; owner hand-check of 60 | Pure function, a test per SOP branch and boundary | Fix, rebuild, rerun affected cases | FR-1, V-1, V-4 |
| FM-2 | Prompt builder | Truth/factors leak into the prompt, inflating scores | H | Leakage test over all 300 prompts | Single prompt builder; test asserts no truth keys or values | Rerun after fix | FR-2, V-5 |
| FM-3 | Prose generation | Article drops or adds an identifier, so text and label disagree | H | Validator | Required-fact and forbidden-identifier checks; template fallback | Regenerate | FR-9, V-3 |
| FM-4 | Benchmark saturated or broken | All models near 100% (no signal) or near chance | H | S-1 results; S-2 calibration run | D-9 calibration rule; D-12 hardening | Adjust generator once more; if still saturated, publish and say so | V-11, V-14 |
| FM-5 | Cost runaway (thinking tokens, retries) | Credits exhausted mid-run | M | Ledger | Hard caps; S-1 cost extrapolation | Resume after raising the cap deliberately | NFR-1, V-7 |
| FM-6 | Grader bias | Grader favors its own family or misjudges notes (from r8 the deepseek_flash grader judges notes from itself and from `deepseek_flash_nothink`, the same model) | M | Per-contestant κ; cross-grader | Report κ per model; human labels win if κ < 0.6 | Report human-only quality | FR-3, V-8 |
| FM-7 | Provider errors or silent model update | Missing rows or mixed versions | M | Error count; `model_version` per row | Retries, resume, pinned IDs | Rerun missing keys; flag mixed versions in report | FR-6, FR-7, V-6 |
| FM-8 | Credits don't apply to Gemini usage | Real money is charged | M | Cloud Billing after S-1's calls | Vertex on the credited billing account (D-4) | Switch access path before S-3 | V-13 |
| FM-9 | Fictional name matches a real person | Reputational or legal risk | M | SDN check | Composite fictional names; drop collisions | Replace name, new version | FR-1, V-2 |
| FM-10 | Overclaiming in the write-up | Readers trust it beyond what it shows | M | Self-review against the report | Numbers only from the report; limits section required | Correct post, new revision | FR-4, FR-5, V-12 |
| FM-11 | Provider account enforcement | A provider suspends the project mid-run; the client keeps sending calls that all fail | H | 403 "suspended" or permission-denied responses | The client stops every remaining call of the run or grading process on the first such response, records it, and exits non-zero (V-16); never retry through another project, key or route | Appeal with the provider; rescope the affected slice through a PRD revision (D-17) | V-16 |

## 7. Security, privacy, and other engineering checks
- **Threat model and security requirements:** Assets are the API keys/ADC and the integrity of the published results. Threats are leaked keys (see Secrets) and tampered or hand-edited numbers (FR-4 generates numbers from committed files; CI staleness check, V-10). There's no network service, so no attack surface.
- **Privacy and data handling:** No personal data. All people and outlets are fictional (D-3, FM-9). Nothing sensitive is logged.
- **Permissions and identity:** N/A — single owner. Publication is a manual owner action.
- **Secrets:** The DeepSeek key lives in `.env` (git-ignored). Vertex uses gcloud application-default credentials. No key appears in code, logs, results or CI. GitHub secret scanning and push protection are on (§10).
- **Accessibility:** The write-up uses alt text on figures and tables rather than image-only numbers. There's no other UI.
- **Abuse and misuse:** N/A — a static dataset. The card states it's not for screening real people.
- **Operational reliability:** Retries, resume and caps (FR-6, FR-7, NFR-1). No uptime target.

### 7.1 AI / agent product requirements
- **Tools:** none. Models only return JSON; nothing acts on their output.
- **Human gates:** two. The owner approves publication after reading the report (S-6), and raising a budget cap is a manual config edit.
- **Untrusted input:** inputs are our own generated cases, so there's no external content.
- **Degraded modes:** FR-6 to FR-9.
- **Versioning:** model_version, prompt_version and rubric_version are recorded on every row.
- **Evals:** this project is the eval. The 60 hand-checked cases are the label audit, and the 80 human-labelled notes are the grader's validation set (deepseek_flash from r8, D-17).
- **Budgets:** NFR-1.
- **Unsupervised operation:** N/A.

## 8. Perspective review
| Perspective | Top concerns | Answered by | Still open |
|---|---|---|---|
| End user (practitioner / hiring reader) | Can I trust and rerun this? What does it not show? | FR-4, FR-5, D-1, V-10, V-12 | — |
| Product owner | Shipped fast; every part earns a resume line; budget | §3.6, NFR-1, S-1 decision rule D-9 | OD-1 |
| Developer / maintainer | Clear contracts; stages rerunnable alone; fake mode for tests | §5.5, FR-7, `BENCH_FAKE` | — |
| QA / test | Labels correct; no leakage; stats code correct | V-1, V-4, V-5, V-9 | — |
| Security (attacker view) | Key leakage; tampered numbers | §7 Secrets, V-10 | — |
| SRE / operations | Interrupted runs; provider outages; cost | FR-6, FR-7, NFR-1, FM-5 | — |
| AI safety / evaluation validity | Saturation; grader bias; overclaiming; a probe gap from 60 cases that may not hold at 300 × 3 | FM-4, FM-6, FM-10, D-16 | — |

Designer, support, data, privacy: N/A. There's no UI beyond a static write-up, no users to support, and no personal data. Cost is covered under the product owner and NFR-1.

## 9. Delivery and verification

### 9.1 First vertical slice
**S-1: 30 cases end to end on real providers.** It covers:
- the SOP labeler with full unit tests
- 30 cases built with template prose
- the prompt builder with a leakage test
- the client + ledger for all 3 contestants
- 1 run per model
- a minimal report: accuracy, parse-failure rate, tokens and cost per call, extrapolated full-run cost
- Tests assumptions: A-1 (credits apply via Vertex), A-2 (models return valid JSON), A-3 (cost fits caps), and D-9 (the task discriminates).
- Needs: §5.5 contracts and SOP, pinned model IDs and prices in config (OD-1), the DeepSeek key, a Vertex project on the credited billing account.
- Done when: V-1, V-5, V-7, V-11, V-13 pass.

### 9.2 Slices and sequencing
| ID | Slice (end-to-end behavior) | Depends on | Can run in parallel with | Requirements | Verification |
|---|---|---|---|---|---|
| S-0 | Repo bootstrap: layout, pyproject, CI (lint + tests in fake mode), AGENTS.md → this PRD, PROGRESS.md | — | — | — | V-0 |
| S-1 | 30-case end-to-end run on real providers | S-0 | — | FR-1 (labeler), FR-2, NFR-1 | V-1, V-5, V-7, V-11, V-13 |
| S-2 | Hardened generator (D-12, SOP and factors per §5.5), LLM prose + validator, SDN check; a 60-case calibration run (1 run × 3 contestants) that must pass V-14 before the full 300-case build; stratification; hand-check sheet; owner hand-checks 60 | S-1 | S-4, S-5 (build only) | FR-1, FR-9, NFR-3 | V-1, V-2, V-3, V-4, V-14 |
| S-3 | Merge the per-model thinking setting from branch `probe-cheap` (D-16) with its ledger rows; then full runs: 4 × 3 × 300 with resume | S-2 (hand-check passed), V-13 passed, `probe-cheap` merged | S-4 build | FR-2, FR-6, FR-7, FR-8, NFR-2 | V-6, V-15 |
| S-4 | Grader + owner note labels + κ | S-1 (to build on S-1 notes); S-3 run 0 for final grading | S-2, S-5 | FR-3 | V-8 |
| S-5 | Full analysis and generated report | S-1 (to build on S-1 results); S-3 + S-4 for final numbers | S-2, S-4 | FR-4 | V-9, V-10 |
| S-6 | Publish: HF sample + card, repo public, write-up | S-5 final | — | FR-5 | V-12 |

### 9.3 Verification plan
| ID | Check | Type | Expected result | Slice |
|---|---|---|---|---|
| V-0 | `uv sync && pytest -q` locally and in CI on a fresh clone | integration | Exit 0 in CI on `main`; ruff reports 0 errors | S-0 |
| V-1 | `tests/test_label.py`: one test per SOP branch (MATCH/NO_MATCH/INSUFFICIENT; age off by 1 → consistent, by 2 → NO_MATCH; published exactly 6 years before → relevant, 6 years + 1 day → not; later acquittal → not relevant; distractor with NO_MATCH + predicate → CLEAR; r5 branches: reordered name → same name; DOB-given age computed; birth years 2 apart → NO_MATCH; victim, witness or associate → not relevant; lookalike → not relevant; partial resolution → still relevant) plus worked examples W-1..W-3 below | unit | All tests pass; W-1 → ESCALATE (E1 MATCH, relevant); W-2 → CLEAR (E1 NO_MATCH, relevant); W-3 → CLEAR (E1 and E2 INSUFFICIENT, not relevant) | S-1 |
| V-2 | Build 300 cases twice with seed 20261214 in template mode; then the LLM-prose build | integration | 300 schema-valid lines; ESCALATE share 40–50%; every factor level ≥ 20; 0 names on the cached SDN list; template builds have equal sha256 | S-2 |
| V-3 | Prose validator over all 300 cases | integration | 100% of articles contain the required facts and no extra identifiers; fallback rate printed | S-2 |
| V-4 | Owner fills `labels/cases_handcheck_60.csv` | manual | 60/60 agree. Any disagreement → labeler fix, rebuild, and those cases rechecked until 60/60 | S-2 |
| V-5 | Leakage test: build prompts for every case and search for truth keys, factor names, rationale text and `generator` values | unit | 0 matches across all prompts | S-1 |
| V-6 | Full run, killed once at ~50% and resumed | integration | 3,600 unique keys in the real run (4,500 in the fake-mode proof); 0 duplicates; error rows ≤ 2%; every row has a non-empty model_version; wall time recorded | S-3 |
| V-7 | Ledger tests + fake run with a $0.01 cap + final ledger totals | unit | BudgetExceeded raised before the cap is passed; unpriced model refused; final totals ≤ $55 Google and ≤ $5 DeepSeek (r5 caps) | S-1 |
| V-8 | Owner labels 80 run-0 notes (20 per contestant, blind to grader output); deepseek_flash grades the 400-note sample containing them (D-17) | eval | Report shows deepseek_flash κ with 95% bootstrap CI on 80 notes, overall and per contestant; gemini_flash κ on the labelled notes it graded before the suspension, marked partial with its n; per-contestant PASS rates on 400 notes. If deepseek_flash κ < 0.6, the note-quality section uses human labels and says so | S-4 |
| V-16 | Unit test with a fake provider returning 403 "suspended" on the 3rd call at concurrency 8 | unit | The process stops after the in-flight calls return, makes no further calls, records the failure once, and exits non-zero; the same holds for the grader | S-4 |
| V-9 | Stats known-answer tests: case-clustered bootstrap on 60 cases with 45 correct (identical across runs) gives bounds within 0.03 of the Wilson interval from statsmodels' `proportion_confint(method="wilson")`; paired bootstrap on synthetic data with a true difference of 0.10 gives a CI containing 0.10; flip rate on a constructed 3-case example equals 1/3; κ on a constructed table equals the hand-computed value | unit | All pass | S-5 |
| V-10 | `bench report` run twice; CI job regenerates and diffs | integration | Byte-identical output; CI fails when the committed report differs from a regeneration | S-5 |
| V-14 | S-2 calibration: 60 hardened cases with LLM prose, 1 run × 3 contestants, before the full build | eval | Best contestant accuracy ≤ 95% and worst ≥ 50%, with per-factor accuracy listed. If not, one more generator adjustment and rerun; if still not, proceed and state the saturation in the report. Outcome recorded in PROGRESS.md | S-2 |
| V-11 | S-1 report review against D-9 | manual | Report lists per-model accuracy on 30 cases and the D-9 outcome (proceed / harden / investigate) is recorded in PROGRESS.md | S-1 |
| V-12 | Open the HF dataset, repo and write-up in a private browser window | manual | All load without login; HF has 100 cases + SOP + card with task, generation, labeling, factors and a limits section naming the five limits in FR-5; every number in the write-up appears in `report/results.md` | S-6 |
| V-15 | `tests/test_thinking.py` in fake mode, then the S-3 result rows | unit + integration | Request payloads of gemini_flash, gemini_pro and deepseek_flash are byte-identical to the r6 fixtures; deepseek_flash_nothink sends thinking disabled; a resume with a different thinking setting is refused; in S-3 every deepseek_flash_nothink row has `thinking` = disabled and 0 reasoning tokens, and every other row has `default` | S-3 |
| V-13 | After S-1, Cloud Billing → Reports for My Billing Account 1 (actual costs, credits included) | manual | Vertex usage to date shows a net cost of $0.00 after credits (allow up to 24 h for billing lag), and the remaining credit balance and expiry dates cover the S-3 projection (§5.8); if not, no paid call runs and D-4 is revisited before S-3 | S-1 |

**Worked examples** (fixtures for V-1; review date 2026-12-01):
- **W-1.** Customer Tomasz Wrenley, born 1974-03-11, Polish, lives in Gdansk, Poland. E1 (2024-05-02) says "Tomasz Wrenley, 50, of Gdansk, Poland" was charged with money laundering. → E1 MATCH, risk-relevant → **ESCALATE**.
- **W-2.** Customer Ana Lucia Ferreira, born 1988-07-20, Brazilian, lives in Porto Alegre. E1 (2025-02-10) says "Ana Lúcia Ferreira, 61, of Porto Alegre" was convicted of fraud. → E1 NO_MATCH (age 61 vs 36), risk-relevant → **CLEAR**.
- **W-3.** Customer Viktor Halloran, born 1969-01-05, Irish, lives in Cork. E1 (2022-09-14) says "Cork developer Victor Halloran" was charged with bribery, with no age given. E2 (2024-03-03) says the charges were dropped. → E1 and E2 INSUFFICIENT, neither risk-relevant → **CLEAR**.

### 9.4 Quality gates and regression
A slice is done when:
- `ruff` is clean
- `pytest -q` passes in fake mode (in CI and locally)
- its V-IDs pass, with evidence pasted in the PR (command output, or report excerpts for manual checks)

Paid checks (S-1, S-3, S-4) run only on the machine named in D-11 and are reported separately from CI. The regression suite is V-1, V-5, V-7, V-9 and V-10.

### 9.5 Resume protocol for multi-session work
`PROGRESS.md` in the repo records the current slice, V-IDs passed (with evidence links), ledger totals, the D-9 outcome and blockers. A new session reads, in order: this PRD → PROGRESS.md → `git log` → `pytest -q`. A slice is done only when its V-IDs pass.

## 10. Engineering workflow (GitHub)
- **Repository and layout:** repo `sankalp-rajeev/namesake` (created by the owner; public from S-0 by the owner's choice, which also enables branch protection and secret scanning); Hugging Face dataset `srajeev7638/namesake-v1`. Default branch `main`. Folders: `bench/`, `tests/`, `config/`, `data/`, `results/`, `grades/`, `labels/`, `ledger/`, `report/`, `docs/PRD.md` (this file), `PROGRESS.md`. One command each to install (`uv sync`), test (`pytest -q`) and run (`bench <stage>`).
- **Branches and pull requests:** one short-lived branch per slice (`s1-end-to-end`, `s2-dataset`, …). PRs into `main` list their FR/V IDs and evidence. Squash merge, conventional commits.
- **Branch protection / rulesets:** `main` requires the CI check to pass; no force-push. No reviewer requirement (solo).
- **CI (GitHub Actions):** one workflow on push/PR running `ruff`, `pytest -q` with `BENCH_FAKE=1`, and the report-staleness diff (V-10). Target under 5 minutes. No secrets in CI.
- **CD and environments:** N/A — there's no deployment. Publication is the manual S-6.
- **Secrets and configuration:** the DeepSeek key in local `.env`, Vertex via gcloud ADC, both only on the machine named in D-11, never committed or pasted into chat. Prices and model IDs live in `config/models.yaml` (not secret).
- **Issues and tracking:** optional — PROGRESS.md is the tracker.
- **Releases and versioning:** tag `v0.1.0` at S-6. The HF dataset revision is tagged `v1`. Code is MIT-licensed; data is CC BY 4.0 (OD-2).
- **Supply chain and repo hygiene:** Dependabot for pip; GitHub secret scanning and push protection on (verify availability on the plan, A-4).
- **How coding agents work here:** `AGENTS.md` and `CLAUDE.md` point to `docs/PRD.md` and `PROGRESS.md`. One slice per branch; evidence goes in the PR; §5.5 contracts change only through a PRD revision.

## 11. Release, operations, and ownership
- **Rollout:** repo private → S-5 report reviewed by the owner → HF dataset public → repo public → write-up live → application sent.
- **Migration rehearsal:** N/A.
- **Rollback or recovery:** if an error is found after publishing, set the HF dataset to private or push a corrected revision. Add a dated correction note to the card and the write-up. Never silently edit v1.
- **Rollback triggers:** any label error found after publication, or any write-up number not present in the report.
- **Monitoring and alerting:** a Cloud Billing budget alert at $25 on the credited account; a second budget with credits included in its cost that emails the owner at $1 of net cost, so any out-of-pocket charge (§3.5) is seen the day it appears; the DeepSeek balance alert turned on.
- **Runbook:**
  - FM-5 (budget): stop, read the ledger, and decide whether to raise the cap.
  - FM-7 (provider errors): rerun the same command to resume.
  - FM-8 (credits not applied, or any net charge appears in Cloud Billing): stop all paid calls at once and revisit D-4; nothing is charged out of pocket (§3.5).
  - Laptop sleep, crash or WSL shutdown mid-run: disable sleep on the ROG while plugged in during S-3, then rerun the same command; FR-7 resumes without duplicates.
- **Feedback loop:** reader issues on GitHub/HF are triaged by the owner into a v1.1 PRD revision.

| Consequential decision | Owner / decider |
|---|---|
| Scope, models, budget caps, D-9 outcome | Claude (decisions delegated by Sankalp Rajeev on 2026-12-14) |
| Go/no-go to publish (S-6) | Sankalp Rajeev |

## 12. Risks, assumptions, and open decisions

### 12.1 Risks
| Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|
| Owner's labeling time (60 cases + 80 notes, ~3 h) slips the schedule | M | M | Readable hand-check view generated in S-2; notes labeled while S-3 runs | Sankalp |
| Results are unremarkable (all models similar) | M | L | A null result with tight CIs is still publishable; per-factor failures carry the story | Sankalp |
| Scope creep from "Later" items | M | M | §3.6 Later list; add only via PRD revision | Sankalp |

### 12.2 Assumptions
| ID | Assumption | Why we believe it | If wrong | Validate by (and what blocks checking now) |
|---|---|---|---|---|
| A-1 | Google credits cover Gemini calls made through Vertex AI on My Billing Account 1 | The credit is described as usable for AI Studio, Agent Platform and any Google Cloud product | Real charges; switch access path | V-13 in S-1 (needs a first billed call) |
| A-2 | All four contestants can return schema-valid JSON reliably | All support structured output or JSON mode; 0 format failures in V-14 attempt 2 and the probe, including thinking off | High parse failures dominate results | S-3 parse-failure rate (FR-8) |
| A-3 | The full run fits the r5 caps | V-14 and probe tokens: ~$39.70 Google, ~$4.10 DeepSeek projected (§5.8) | The ledger stops the run; owner decides on a further raise, or the DeepSeek runs move to off-peak hours at half price | S-3 preflight with all 4 contestants measured |
| A-4 | Secret scanning and push protection are available on the owner's GitHub plan for this repo | Available for public repos | Rely on `.gitignore` and a pre-commit check until the repo is public | S-0 |
| A-5 | Thinking left at provider defaults is acceptable as "default behavior" for gemini_flash, gemini_pro and deepseek_flash; deepseek_flash_nothink deliberately turns it off (D-16) | D-8. In S-1, gemini_pro used ~20 thinking tokens per call vs ~755 for gemini_flash | Results reflect default effort, not maximum capability; stated in the card | Record settings per row (V-15) |

### 12.3 Open decisions
| ID | Question | Recommendation | Decider | Needed by | Blocks readiness | Status |
|---|---|---|---|---|---|---|
| OD-1 | Which exact contestants (pinned IDs)? | Decided: gemini_flash (current GA Flash), gemini_pro (current top-tier Gemini), deepseek_flash (V4.1-Flash-1214), and from r7 deepseek_flash_nothink (same model, thinking disabled, D-16); grader gemini_flash (D-7); cross-grader deepseek_flash. Exact IDs and prices are in config. | Claude (delegated) | Before S-1 paid calls | no | Resolved |
| OD-2 | Licenses | Decided: code MIT; data CC BY 4.0 | Claude (delegated) | S-6 | no | Resolved |

## 13. Review log
| ID | Reviewer | Severity | Section | Evidence | Proposed change | Disposition |
|---|---|---|---|---|---|---|
| F-1 | self-check | Major | §5.5 SOP step 1 | Precedence between NO_MATCH, MATCH and INSUFFICIENT and the meaning of "age" were implicit | State the order and completed-years age | Fixed (r2) |
| F-2 | self-check | Major | §4.1 FR-4, D-6, V-9 | Wilson CIs assume independent trials, but 5 runs of one case are correlated | Case-clustered bootstrap for all accuracy CIs; V-9 compares it to Wilson in the identical-runs case | Fixed (r2) |
| F-3 | self-check | Major | §4.1 FR-4 | "Escalation recall" and "clear rate" were undefined | Define both | Fixed (r2) |
| F-4 | self-check | Major | §4.1 FR-3 | Unclear whether the grader scores only the 60 validation notes or all notes | Grade all 900 run-0 notes; validate on 60 | Fixed (r2) |
| F-5 | self-check | Minor | §5.5 | SOP step 2(c) is ambiguous if a resolution article were about a different person | Generator constraint added under the case contract | Fixed (r2) |
| F-7 | self-check | Minor | §12.3 OD-1 | OD-1 still named gemini_pro as grader after D-7 moved the grader to gemini_flash in r5 | Name gemini_flash | Fixed (r7) |
| F-6 | self-check | Minor | whole doc | 435 lines exceeds the ~250-line Short guideline | Kept: the embedded contracts, SOP and worked examples are what make it self-contained | Declined |

## 14. Change log
| Revision | Date | Change | Review impact |
|---|---|---|---|
| r1 | 2026-12-14 | First draft | Review pending |
| r2 | 2026-12-14 | Self-check fixes F-1 to F-5 (SOP precedence, bootstrap CIs, metric definitions, grader scope, generator constraint) | Self-check only |
| r3 | 2026-12-14 | Named the project Namesake (D-10); resolved OD-1 and OD-2 under delegated authority; added KYBench as prior work with a no-"first"-claim requirement in FR-5; A-4 narrowed to secret scanning | Self-check only; no requirement removed |
| r4 | 2026-12-14 | Execution environment moved to WSL2 on the Razer (D-11): §3.5, NFR-2, §5.2 ledger path, §9.4, §10 secrets, runbook entry for sleep/crash | Self-check only; no requirement or contract changed |
| r5 | 2026-12-14 | After S-1 (all contestants 30/30; projection over the $22 cap): D-9 outcome harden; D-12 new factor levels and SOP clarifications (name order, DOB/birth-year age, subject role, lookalike offences, partial resolution, 6-year boundary); V-14 calibration gate in S-2; D-7 grader → gemini_flash at temperature 0; D-13 caps $55 Google / $5 DeepSeek and max_output_tokens 16,384; result and grade rows gain run-setting fields; S-3 gated on V-13; §10 repo name, visibility and HF namespace; §5.4 ledger path fixed | Self-check only; SOP, factors contract and budget changed (unpublished, so v1 is edited in place) |
| r6 | 2026-12-14 | After V-14's first attempt (all 60/60): SOP step 2 clarified (articles reporting acquittal, dismissal or dropped charges are not themselves risk-relevant unless charges remain open, matching W-3); D-14 prose method (verbatim fact sentences plus neutral LLM background); D-15 three runs per case to fit the $55 cap; D-11 work moves to the ROG laptop; D-9 outcome recorded; counts updated (2,700 calls, 900 rows per model) | Self-check only; SOP text and run count changed before any full run |
| r7 | 2026-12-14 | After the cheaper-setup probe (deepseek_flash with thinking off 56/60, Gemini 3.1 Flash-Lite 54/60, contestants 60/60): D-16 adds `deepseek_flash_nothink` as a 4th contestant; optional per-model `thinking` config (§5.5) and V-15; FR-2/V-6 3,600 calls; FR-3/V-8 1,200 graded notes and 80 owner labels (`labels/notes_human_80.csv`); FR-4 names the thinking comparison; §5.8 budgets and A-3 re-projected; no-out-of-pocket constraint (§3.5) made explicit in V-13, the FM-8 runbook and a $1 net-cost budget alert (§11); A-2 covers four contestants; A-5 exception; S-3 merges `probe-cheap` first; OD-1 grader name fixed (F-7) | Self-check only; contestants, run count and label count changed before any full run; SOP unchanged |
| r8 | 2026-12-14 | Google suspended project namesake-bench-3011 during S-4 grading (S-3 had completed: 3,600 rows, 0 errors). D-17 replaces D-7's grader: deepseek_flash grades a stratified 400-note sample containing the owner's 80 labels; gemini_flash's 775 pre-suspension grades kept as a partial secondary result; no further Gemini calls; FR-3, V-8, §5.7, §5.8 updated; FM-11 and V-16 stop every call on a suspension | Self-check only; grader and graded-note count changed; SOP, cases and S-3 results unchanged |

## 15. Handoff
Not filled — the PRD is not yet Approved.
