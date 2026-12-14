# S-3 decision note — Vertex AI batch inference

2026-12-14 · For a possible PRD r5 · Documentation review only, $0 spent

**Both models support batch. Do not adopt it under r4.** The proposed token ceiling makes a 300-row Argon job impossible to reserve under $22. Revisit once S-1 measures usage. Keep DeepSeek and both graders online.

## Cost and timing

Google confirms [batch support](https://docs.cloud.google.com/gemini/platform/models/consumption-options/batch-inference). [Global text prices](https://cloud.google.com/model-garden/pricing) below are USD per million uncached input / billed output tokens, including reasoning.

| Model | Online | Batch | Discount |
|---|---:|---:|---:|
| [`gemini-3.8-flash`](https://docs.cloud.google.com/gemini/platform/models/gemini/3-8-flash) | $1.50 / $7.50 | $0.75 / $3.75 | 50% |
| [`gemini-4-argon`](https://docs.cloud.google.com/gemini/platform/models/gemini/4-argon) | $4 / $20 | $2 / $10 | 50% |

For NFR-1, reserve at gross rates without cache hits. Effective Flash batch rates fall to $0.375 / $1.875 through December 31, 2026 via credits on eligible net spend.

- **Expected spend.** Project 1,500 calls per model from S-1 mean tokens. At 1,000 input and 1,000 billed output each (illustrative), Gemini contestants alone would cost $24.75. Include S-1 spend, 900 online Argon grades, retries and storage before testing against $22.
- **Maximum exposure.** At S-1’s proposed 32,768 output tokens, Argon reserves $0.32768 per row or $98.304 for 300. At most 67 fit before input or other spend. Split jobs to fit the remaining balance, then settle before submitting more. Lower limits risk truncated JSON.
- **Schedule.** [Google's limits](https://docs.cloud.google.com/gemini/platform/models/consumption-options/batch-inference) allow up to 72 hours queued. Most jobs finish within 24 hours **after starting**. Unfinished work is cancelled at 24 hours and completed work is billed. Google discourages jobs under 1,000 rows. Repeated waves threaten the four-day release.

## Proposed runner path

1. **Prepare.** Reuse `bench/run/prompt.py::build_prompt` unchanged. Map system and user text to `systemInstruction` and `contents`. Keep contestant temperature unset. Never upload truth, factors or generator metadata.
2. **Identify rows.** Use [Cloud Storage](https://docs.cloud.google.com/gemini/platform/models/consumption-options/batch-inference/new-job-from-cloud-storage) JSONL, one `request` object per line. Fix model, run index and prompt version per job. Match echoed requests by case ID and user-text hash against a local manifest. The five prompts per case are identical. Never rely on output order. [BigQuery](https://docs.cloud.google.com/gemini/platform/models/consumption-options/batch-inference/new-job-from-bigquery) alternatively takes a JSON `request` column and copies scalar keys to the output table. Match the job’s single region.
3. **Reserve and submit.** Before `bench/client` submits, persist the manifest, batch rates and worst-case input, schema and output reservations under the ledger lock. S-1’s in-memory holds vanish on restart. Save the job ID for polling. On ambiguous submission, retain holds and reconcile by [job label](https://docs.cloud.google.com/gemini-enterprise-agent-platform/reference/rest/v1/projects.locations.batchPredictionJobs) and output prefix before retrying.
4. **Ingest and resume.** Read all GCS output JSONL shards. Map terminal failures from `status` to `error`, parse `response` with S-1 and emit unchanged §5.5 rows. Flag mixed `modelVersion` values. Use [usage metadata](https://docs.cloud.google.com/gemini-enterprise-agent-platform/reference/rest/v1/GenerateContentResponse) for prompt tokens and candidate plus thinking tokens. Record cost once per job ID and key, then append once per `(case_id, model_key, run_idx, prompt_version)`. After crashes, reconcile active jobs and replay outputs before retrying missing or transient failures. Keep holds for any unresolved charges.

## Validation and effort

The [GCS example](https://docs.cloud.google.com/gemini/platform/models/consumption-options/batch-inference/new-job-from-cloud-storage) explicitly sets `generationConfig.maxOutputTokens` (SDK `max_output_tokens`). Both models support [structured output](https://docs.cloud.google.com/gemini/platform/models/capabilities/control-generated-output). Batch accepts [GenerateContentRequest](https://docs.cloud.google.com/gemini-enterprise-agent-platform/reference/rest/v1/projects.locations.publishers.models/generateContent), so we expect schema support by contract. The batch guide does not demonstrate this combination. Confirm S-1’s `application/json` and `responseJsonSchema` on both in an owner-approved pilot. The [REST reference](https://docs.cloud.google.com/gemini-enterprise-agent-platform/reference/rest/v1/projects.locations.tuningJobs#GenerationConfig) now favors `responseFormat`.

**Estimate — 2–3 engineer-days** for GCS submission, durable accounting, ingestion and fake crash tests, plus queue time. r5 must address FR-6 retries, NFR-2’s three-hour target and FR-4 latency. Vertex shows `processed_time` without per-row start time. Use job submission for `started_at` and submission-to-processing delay for `latency_ms` only if approved. Report it separately from online latency.
