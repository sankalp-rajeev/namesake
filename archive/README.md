# Archive

Earlier calibration runs (S-1, V-14) and the cheaper-setup probe; not part of the published results.

| Path | What it is |
|---|---|
| `data/cases/s1_cases_30.jsonl`, `results/s1/`, `report/s1_results.md` | The first 30-case end-to-end run on template prose |
| `data/cases/s2_calibration_60.jsonl`, `results/s2_calibration/`, `report/s2_calibration.md` | Calibration attempt 1 on 60 hardened cases |
| `data/cases/s2_calibration2_60.jsonl`, `results/s2_calibration2/`, `report/s2_calibration2.md` | Calibration attempt 2 on 60 cases, after one generator adjustment |
| `results/probe/`, `config/models_probe.yaml`, `scripts/probe_summary.py` | The cheaper-setup probe (DeepSeek Flash with thinking off, Gemini 3.1 Flash-Lite) on the attempt-2 cases |

The run's cost pre-check still reads the token measurements in `results/s2_calibration2/` and `results/probe/` to price a new run. The archived case files keep the truth-rationale wording they were generated with; decisions and labels are unchanged.
