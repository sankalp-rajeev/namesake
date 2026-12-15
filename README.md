# Namesake

**Can an LLM follow a written compliance procedure?** Namesake is an open benchmark for adverse-media alert triage: deciding whether a news article about financial crime is about a bank's customer, and whether it matters. It has 300 synthetic, fictional cases whose correct answers are computed by code from a written procedure, never by a model.

- **Write-up (plain English):** [docs/writeup.md](docs/writeup.md)
- **Full report:** [report/results.md](report/results.md)
- **Dataset (100-case sample, procedure and data card):** [huggingface.co/datasets/srajeev7638/namesake-v1](https://huggingface.co/datasets/srajeev7638/namesake-v1)

All people, companies and news outlets in this repository are fictional.

## Results

300 cases × 3 runs per setup. Intervals are 95% case-clustered bootstrap intervals.

| Setup | Decision accuracy | Decision flips between runs | Note pass rate | Cost per 1,000 alerts |
|---|---|---|---|---|
| Gemini 3.8 Flash | 99.7% (99.0–100.0) | 0.0% | 98.0% | $11.44 |
| Gemini 4 Argon | 99.2% (98.3–99.9) | 1.0% | 94.0% | $11.77 |
| DeepSeek V4.1 Flash | 96.9% (95.0–98.4) | 3.0% | 96.0% | $1.57 |
| DeepSeek V4.1 Flash, thinking off | 91.4% (89.0–93.7) | 11.3% | 74.0% | $0.57 |

- Turning DeepSeek's thinking off costs 5.4 accuracy points (2.8 to 8.2), concentrated in date arithmetic: 87.0% on cases whose articles state an age.
- Note quality is scored by an LLM grader validated against 80 blind human labels (Cohen's κ 0.82, raw agreement 97.5%).
- Decisions are scored by code against the answer key; no model judges correctness.

## How it works

1. **Generate** (`bench gen`): sample controlled difficulty factors (name variants, age stated as age, date of birth or birth year, the six-year boundary, victims and witnesses, lookalike offences, partial resolutions, same-name strangers), compute the label from the procedure in [data/sop_v1.md](data/sop_v1.md), and write articles whose fact sentences are verbatim and whose background is neutral LLM text.
2. **Run** (`bench run`): each setup answers every case with a structured decision, per-article judgments and a short note. Calls are resumable and every cost is recorded in a ledger with hard caps.
3. **Grade** (`bench grade`): an LLM grader scores notes against a four-criterion rubric; the author's blind labels validate it.
4. **Report** (`bench report`): accuracy, escalation recall, flip rate, per-factor accuracy, paired differences, parse failures, note quality and cost, all generated from committed files. CI fails if the committed report is stale.
5. **Publish** (`bench publish`): builds the Hugging Face sample and data card.

## Reproduce

```bash
uv sync
BENCH_FAKE=1 uv run pytest -q     # full test suite, no network, no cost
uv run bench report --check       # regenerate the report from committed files and diff it
uv run bench --help               # gen | run | grade | report | publish
```

Paid runs need provider credentials (see [.env.example](.env.example)) and an explicit `--paid` flag.

## Repository layout

| Path | Contents |
|---|---|
| `data/` | the 300 cases, the procedure, the prose cache and the name-collision check |
| `results/` | every model answer (3,600 rows) |
| `grades/`, `labels/` | grader scores, the author's labels and the 60-case label audit |
| `ledger/` | every paid call and its cost |
| `report/` | the generated report, figures and machine-readable results |
| `bench/`, `tests/` | the pipeline and its tests |
| `archive/` | earlier calibration runs and a cheaper-setup probe |

## Limitations

Synthetic, fictional data; one alert type; English only. "Correct" means correct under this written procedure, not any bank's policy, and no compliance expert reviewed the cases. The grader of record shares a model family with two setups. See the write-up for details, including a Google project suspension during grading.

## Related work

[Taktile KYBench](https://labs.taktile.com/benchmarks/kybench) (April 2026) evaluates frontier models on real adverse-media investigations with expert annotation. OpenSanctions Pairs (2026) studies name matching.

## License

Code: MIT. Data: CC BY 4.0.
