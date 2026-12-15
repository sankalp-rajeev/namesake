"""Report: known metric values, pending sections, the kappa rule, and byte-identical reruns."""

import json
import shutil

import pytest

from bench import cli
from bench.analysis import report
from bench.analysis.inputs import load_inputs
from bench.analysis.metrics import compute
from tests.analysis_fixtures import (
    CONTESTANTS,
    build_world,
    config,
    make_case,
    make_grade,
    make_result,
    write_jsonl,
    write_labels,
)


def _results(cfg) -> dict:
    return compute(load_inputs(cfg), cfg)


# ------------------------------------------------------------------ known values


@pytest.fixture
def small(tmp_path):
    """4 cases x 2 runs for one model, every number checkable by hand."""
    cases = [
        make_case(1, "ESCALATE", name_form="exact"),
        make_case(2, "ESCALATE", name_form="partial"),
        make_case(3, "CLEAR", name_form="exact"),
        make_case(4, "CLEAR", [("NO_MATCH", True), ("INSUFFICIENT", False)], name_form="partial"),
    ]
    c1, c2, c3, c4 = cases
    rows = [
        # case 1: right both runs
        make_result(c1, "gemini_flash", 0, "ESCALATE", cost=0.002, latency_ms=100),
        make_result(c1, "gemini_flash", 1, "ESCALATE", cost=0.002, latency_ms=200),
        # case 2: one right, one parse failure (counts wrong)
        make_result(c2, "gemini_flash", 0, "ESCALATE", cost=0.002, latency_ms=300),
        make_result(
            c2, "gemini_flash", 1, None, parse_error="not json", cost=0.002, latency_ms=400
        ),
        # case 3: flips: right then wrong
        make_result(c3, "gemini_flash", 0, "CLEAR", cost=0.002, latency_ms=500),
        make_result(c3, "gemini_flash", 1, "ESCALATE", cost=0.002, latency_ms=600),
        # case 4: wrong identity on E2 in run 0, provider error in run 1
        make_result(
            c4,
            "gemini_flash",
            0,
            "CLEAR",
            articles=[("NO_MATCH", True), ("MATCH", False)],
            cost=0.002,
            latency_ms=700,
        ),
        make_result(c4, "gemini_flash", 1, None, error="HTTP 500", cost=0.0, latency_ms=99999),
    ]
    write_jsonl(tmp_path / "data/cases/cases_v1.jsonl", cases)
    write_jsonl(tmp_path / "results/gemini_flash.jsonl", rows)
    return config(tmp_path, contestants=("gemini_flash",))


def test_known_values(small):
    m = _results(small)["models"]["gemini_flash"]
    # per-case accuracy: 1, 0.5, 0.5, 0.5 -> 0.625
    assert m["accuracy"]["est"] == pytest.approx(0.625)
    assert m["escalation_recall"]["est"] == pytest.approx(0.75)  # cases 1, 2
    assert m["clear_rate"]["est"] == pytest.approx(0.5)  # cases 3, 4
    assert m["per_run_accuracy"] == {
        "0": {"accuracy": 1.0, "rows": 4},
        "1": {"accuracy": 0.25, "rows": 4},
    }
    assert m["run_sd"] == pytest.approx(0.53033, abs=1e-5)  # sd of [1.0, 0.25]
    # flip: eligible cases 1 and 3 (2 valid decisions each); only case 3 flips
    assert m["flip_rate"]["est"] == pytest.approx(0.5)
    assert m["flip_cases"] == 1
    # identity pairs: c1 2/2, c2 1/2, c3 2/2, c4 E1 1/2 + E2 0/2 -> 6/10
    assert m["identity_accuracy"]["est"] == pytest.approx(0.6)
    # risk pairs: same, except c4 E2 run 0 says risk False (= truth) -> 7/10
    assert m["risk_accuracy"]["est"] == pytest.approx(0.7)
    assert m["identity_accuracy_by_truth"]["INSUFFICIENT"]["est"] == 0.0
    assert m["parse_failures"] == 1 and m["errors"] == 1
    assert m["parse_failure_rate"]["est"] == pytest.approx(1 / 8)
    assert m["error_rate"]["est"] == pytest.approx(1 / 8)
    assert m["error_rate_within_fr6_target"] is False
    # cost: 7 x $0.002 over 8 calls -> $1.75 per 1,000 alerts
    assert m["cost_per_1k_alerts_usd"]["est"] == pytest.approx(1.75)
    assert m["cost_total_usd"] == pytest.approx(0.014)
    # latency excludes the error row: [100..700] -> p50 400, p95 670
    assert m["latency_ms"] == {"p50": 400.0, "p95": 670.0, "n": 7}
    assert m["data_checks"]["rows_missing"] == 0


def test_factor_levels(small):
    f = _results(small)["factors"]["by_factor"]["name_form"]
    assert f["exact"]["cases"] == 2 and f["partial"]["cases"] == 2
    assert f["transliteration"]["cases"] == 0
    assert f["exact"]["models"]["gemini_flash"]["est"] == pytest.approx(0.75)  # 1, 0.5
    assert f["partial"]["models"]["gemini_flash"]["est"] == pytest.approx(0.5)  # 0.5, 0.5
    assert f["transliteration"]["models"]["gemini_flash"]["est"] is None


def test_file_order_and_duplicates_and_unknown_cases(small, tmp_path):
    path = tmp_path / "results/gemini_flash.jsonl"
    lines = path.read_text().splitlines()
    extra = make_result(make_case(99), "gemini_flash", 0, "ESCALATE")
    path.write_text("\n".join(reversed(lines)) + "\n" + json.dumps(extra) + "\n" + lines[0] + "\n")
    m = _results(small)["models"]["gemini_flash"]
    assert m["data_checks"]["rows_unknown_case"] == 1
    assert m["data_checks"]["rows_duplicate_key"] == 1
    # reversed order: the first-kept row for the duplicated key is still the original
    assert m["accuracy"]["est"] == pytest.approx(0.625)


# ------------------------------------------------------------------ pending, never a crash


def test_no_inputs_gives_pending_sections(tmp_path):
    cfg = config(tmp_path)
    files = report.build(cfg)
    md = files["results.md"].decode()
    assert md.count("**Pending:**") >= 8
    assert not any(k.startswith("figures/") for k in files)
    r = json.loads(files["results.json"])
    assert r["dataset"]["status"] == "pending"
    assert r["grader_agreement"]["status"] == "pending"
    assert r["spend"]["status"] == "pending"


@pytest.mark.parametrize(
    "breakage",
    [
        "cases_corrupt",
        "cases_missing_truth",
        "results_corrupt",
        "results_one_missing",
        "results_bad_run_idx",
        "grades_missing",
        "grades_bad_overall",
        "labels_blank",
        "labels_bad_header",
        "labels_bad_value",
        "ledger_corrupt",
        "everything_empty",
    ],
)
def test_bad_inputs_never_crash(tmp_path, breakage):
    build_world(tmp_path, n_cases=24, runs=2)
    cfg = config(tmp_path)
    p = {
        "cases": tmp_path / "data/cases/cases_v1.jsonl",
        "res": tmp_path / "results/gemini_pro.jsonl",
        "grades": tmp_path / "grades/gemini_pro.jsonl",
        "labels": tmp_path / "labels/notes_human_60.csv",
        "ledger": tmp_path / "ledger/ledger.jsonl",
    }
    if breakage == "cases_corrupt":
        p["cases"].write_text('{"case_id": "FCB-0001"\n')
    elif breakage == "cases_missing_truth":
        rows = [json.loads(x) for x in p["cases"].read_text().splitlines()]
        del rows[3]["truth"]
        write_jsonl(p["cases"], rows)
    elif breakage == "results_corrupt":
        p["res"].write_text(p["res"].read_text() + "{oops\n")
    elif breakage == "results_one_missing":
        p["res"].unlink()
    elif breakage == "results_bad_run_idx":
        rows = [json.loads(x) for x in p["res"].read_text().splitlines()]
        rows[0]["run_idx"] = "0"
        write_jsonl(p["res"], rows)
    elif breakage == "grades_missing":
        p["grades"].unlink()
    elif breakage == "grades_bad_overall":
        rows = [json.loads(x) for x in p["grades"].read_text().splitlines()]
        rows[5]["overall"] = "MAYBE"
        write_jsonl(p["grades"], rows)
    elif breakage == "labels_blank":
        write_labels(p["labels"], [("FCB-0001", "gemini_pro", 0, "")])
    elif breakage == "labels_bad_header":
        p["labels"].write_text("a,b\n1,2\n")
    elif breakage == "labels_bad_value":
        write_labels(p["labels"], [("FCB-0001", "gemini_pro", 0, "OK")])
    elif breakage == "ledger_corrupt":
        p["ledger"].write_text("[1, 2]\n")
    elif breakage == "everything_empty":
        for f in p.values():
            f.write_text("")
    files = report.build(cfg)  # must not raise
    md = files["results.md"].decode()
    assert "**Pending:**" in md or "pending" in md
    json.loads(files["results.json"])


# ------------------------------------------------------------------ full world


def test_full_world_report(tmp_path):
    build_world(tmp_path)
    cfg = config(tmp_path)
    files = report.build(cfg)
    r = json.loads(files["results.json"])
    assert set(r["models"]) == set(CONTESTANTS)
    for m in CONTESTANTS:
        x = r["models"][m]
        assert x["status"] == "ok" and x["runs"] == 5 and x["rows"] == 300
        a = x["accuracy"]
        assert a["lo"] <= a["est"] <= a["hi"]
    assert r["models"]["deepseek_flash"]["errors"] == 1
    assert r["models"]["deepseek_flash"]["parse_failures"] > 0
    assert len(r["pairwise"]["pairs"]) == 3
    assert r["grader_agreement"]["labelled_notes"] == 60
    assert set(r["grader_agreement"]["graders"]) == {"gemini_pro", "deepseek_flash"}
    assert r["spend"]["buckets"]["google"]["cap_usd"] == 22.0
    assert set(files) == {
        "results.md",
        "results.json",
        "writeup_numbers.md",
        "figures/accuracy.png",
        "figures/factors.png",
        "figures/pairwise.png",
        "figures/cost_accuracy.png",
        "figures/kappa.png",
    }
    md = files["results.md"].decode()
    for heading in (
        "Decision accuracy",
        "Run-to-run variance",
        "Paired differences",
        "Accuracy by factor level",
        "Per-article identity",
        "Parse failures",
        "Cost and latency",
        "Grader agreement",
        "Case-note quality",
        "Spend against the caps",
    ):
        assert heading in md
    # every figure is referenced with non-empty alt text
    for name in [k for k in files if k.startswith("figures/")]:
        assert f"]({name})" in md
        line = next(x for x in md.splitlines() if f"]({name})" in x)
        assert line.startswith("![") and len(line.split("](")[0]) > 40


def _kappa_world(tmp_path, grader_agrees: bool):
    cases = [make_case(i, "ESCALATE") for i in range(1, 21)]
    write_jsonl(tmp_path / "data/cases/cases_v1.jsonl", cases)
    labels, grades = [], []
    for i, c in enumerate(cases):
        human = "PASS" if i % 2 else "FAIL"
        g = human if grader_agrees or i % 4 == 0 else ("FAIL" if human == "PASS" else "PASS")
        labels.append((c["case_id"], "gemini_flash", 0, human))
        grades.append(make_grade(c["case_id"], "gemini_flash", g, "gemini_pro"))
    write_labels(tmp_path / "labels/notes_human_60.csv", labels)
    write_jsonl(tmp_path / "grades/gemini_pro.jsonl", grades)
    write_jsonl(
        tmp_path / "results/gemini_flash.jsonl",
        [make_result(c, "gemini_flash", 0, "ESCALATE") for c in cases],
    )
    return config(tmp_path, contestants=("gemini_flash",))


def test_kappa_rule_reliable_grader_drives_note_quality(tmp_path):
    r = _results(_kappa_world(tmp_path, grader_agrees=True))
    ga = r["grader_agreement"]
    assert ga["graders"]["gemini_pro"]["kappa"]["est"] == 1.0
    assert ga["grader_reliable"] is True
    assert r["note_quality"]["source"] == "grader"
    assert r["note_quality"]["models"]["gemini_flash"]["pass_rate"]["est"] == pytest.approx(0.5)
    assert ga["graders"]["deepseek_flash"]["status"] == "pending"


def test_kappa_rule_unreliable_grader_falls_back_to_human_labels(tmp_path):
    cfg = _kappa_world(tmp_path, grader_agrees=False)
    r = _results(cfg)
    ga = r["grader_agreement"]
    assert ga["graders"]["gemini_pro"]["kappa"]["est"] < 0.6
    assert ga["grader_reliable"] is False
    assert r["note_quality"]["source"] == "human"
    md = report.build(cfg)["results.md"].decode()
    assert "The grader is not reliable" in md
    assert "human labels only" in md


def test_grader_errors_are_left_out_of_kappa(tmp_path):
    cfg = _kappa_world(tmp_path, grader_agrees=True)
    path = tmp_path / "grades/gemini_pro.jsonl"
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    rows[0] = make_grade(rows[0]["case_id"], "gemini_flash", "FAIL", "gemini_pro", error="503")
    write_jsonl(path, rows)
    g = _results(cfg)["grader_agreement"]["graders"]["gemini_pro"]
    assert g["labels_with_grader_error"] == 1
    assert g["pairs"] == 19
    assert g["kappa"]["est"] == 1.0


def test_missing_note_counts_as_fail_in_grader_note_quality(tmp_path):
    cfg = _kappa_world(tmp_path, grader_agrees=True)
    path = tmp_path / "results/gemini_flash.jsonl"
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    case = make_case(2, "ESCALATE")  # FCB-0002 was graded PASS (i=1 -> PASS)
    rows[1] = make_result(case, "gemini_flash", 0, None, parse_error="bad json")
    write_jsonl(path, rows)
    nq = _results(cfg)["note_quality"]["models"]["gemini_flash"]
    assert nq["notes_missing"] == 1
    assert nq["pass_rate"]["est"] == pytest.approx(9 / 20)


def test_missing_note_outside_the_graded_sample_is_ungraded_not_fail(tmp_path):
    """The grader scores only a sample: an unparsed run-0 note the grader never had in
    scope must not be counted as a FAIL (it would bias the PASS rate down)."""
    cfg = _kappa_world(tmp_path, grader_agrees=True)
    path = tmp_path / "results/gemini_flash.jsonl"
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    case = make_case(2, "ESCALATE")
    rows[1] = make_result(case, "gemini_flash", 0, None, parse_error="bad json")
    write_jsonl(path, rows)
    gpath = tmp_path / "grades/gemini_pro.jsonl"
    grades = [json.loads(x) for x in gpath.read_text().splitlines()]
    write_jsonl(
        gpath,
        [g for g in grades if (g["case_id"], g["model_key"]) != ("FCB-0002", "gemini_flash")],
    )
    nq = _results(cfg)["note_quality"]["models"]["gemini_flash"]
    assert nq["notes_missing"] == 0 and nq["ungraded"] >= 1


# ------------------------------------------------------------------ byte-identical reruns


def test_report_is_byte_identical_on_rerun(tmp_path):
    build_world(tmp_path)
    cfg = config(tmp_path)
    first = report.build(cfg)
    second = report.build(cfg)
    assert first.keys() == second.keys()
    for k in first:
        assert first[k] == second[k], k


def test_report_is_byte_identical_from_a_copied_tree(tmp_path):
    """Same inputs at a different absolute path give the same bytes (no path leakage)."""
    a, b = tmp_path / "a", tmp_path / "b"
    build_world(a)
    shutil.copytree(a, b)
    rel = dict(cases="data/cases/cases_v1.jsonl", results_dir="results", grades_dir="grades")
    rel |= dict(labels="labels/notes_human_60.csv", ledger="ledger/ledger.jsonl")
    fa = report.build(config(a, **{k: str(a / v) for k, v in rel.items()}))
    fb = report.build(config(b, **{k: str(b / v) for k, v in rel.items()}))
    assert fa["figures/accuracy.png"] == fb["figures/accuracy.png"]
    assert fa["results.json"].replace(str(a).encode(), b"X") == fb["results.json"].replace(
        str(b).encode(), b"X"
    )


def test_report_check_detects_stale_missing_and_extra_files(tmp_path):
    build_world(tmp_path, n_cases=24, runs=2)
    cfg = config(tmp_path)
    out = tmp_path / "report"
    files = report.build(cfg)
    report.write(files, out)
    assert report.check(report.build(cfg), out) == []
    # stale: an input changes after the report was committed
    p = tmp_path / "results/gemini_pro.jsonl"
    p.write_text("\n".join(p.read_text().splitlines()[:-1]) + "\n")
    problems = report.check(report.build(cfg), out)
    assert any("results.json: differs" in x for x in problems)
    # hand edit
    report.write(report.build(cfg), out)
    (out / "results.md").write_text("edited\n")
    assert report.check(report.build(cfg), out) == ["results.md: differs from a fresh regeneration"]
    # extra committed figure that is no longer produced, and a missing one
    report.write(report.build(cfg), out)
    (out / "figures/old.png").write_bytes(b"x")
    (out / "figures/accuracy.png").unlink()
    problems = report.check(report.build(cfg), out)
    assert "figures/old.png: committed but no longer produced" in problems
    assert "figures/accuracy.png: missing (not generated or not committed)" in problems
    # write() removes the stale figure
    report.write(report.build(cfg), out)
    assert not (out / "figures/old.png").exists()
    assert report.check(report.build(cfg), out) == []


def test_cli_report_and_check(tmp_path, capsys):
    build_world(tmp_path, n_cases=24, runs=2)
    cfg_path = tmp_path / "report.toml"
    cfg_path.write_text(
        f"""
[inputs]
cases = "{tmp_path}/data/cases/cases_v1.jsonl"
results_dir = "{tmp_path}/results"
grades_dir = "{tmp_path}/grades"
labels = "{tmp_path}/labels/notes_human_60.csv"
ledger = "{tmp_path}/ledger/ledger.jsonl"
[models]
contestants = ["gemini_flash", "gemini_pro", "deepseek_flash"]
grader = "gemini_pro"
cross_grader = "deepseek_flash"
[caps]
google = 22.0
deepseek = 4.0
[output]
dir = "{tmp_path}/out"
"""
    )
    assert cli.main(["report", "--config", str(cfg_path), "--check"]) == 1
    assert cli.main(["report", "--config", str(cfg_path)]) == 0
    assert (tmp_path / "out/results.md").exists()
    assert cli.main(["report", "--config", str(cfg_path), "--check"]) == 0
    (tmp_path / "out/results.json").write_text("{}\n")
    assert cli.main(["report", "--config", str(cfg_path), "--check"]) == 1
    assert "stale" in capsys.readouterr().err


# ------------------------------------------------ suspension disclosure, thinking-comparison label


def test_suspension_disclosure_and_thinking_comparison_label(tmp_path):
    from dataclasses import replace

    from bench.analysis.render import suspension_disclosure
    from bench.publish.card import render_card

    build_world(tmp_path)
    base = config(tmp_path)
    r_plain = _results(base)
    assert suspension_disclosure(r_plain) is None
    md_plain = report.build(base)["results.md"].decode()
    assert "Grading disclosure" not in md_plain and "Thinking comparison" not in md_plain

    a, b = base.contestants[0], base.contestants[1]
    cfg = replace(
        base,
        cross_grader_partial=True,
        thinking_comparison=(a, b),
        suspension=("2026-12-14", "namesake-bench-3011"),
    )
    r = _results(cfg)
    text = suspension_disclosure(r)
    assert "On 2026-12-14 Google suspended" in text and "namesake-bench-3011" in text
    assert "appeal has been filed" in text and f"{cfg.grader} became the grader of record" in text
    md = report.build(cfg)["results.md"].decode()
    assert text in md
    assert f"**Thinking comparison** (same model, thinking on vs off): {a} − {b}" in md
    card = render_card(
        r,
        [],
        300,
        {
            "sample_size": 100,
            "seed": 1,
            "stratify_factor": "x",
            "license": "cc-by-4.0",
            "repo_id": "u/d",
        },
        {"repo": "https://example.org", "kybench": "https://example.org/k"},
        None,
        60,
    )
    assert text in card
    assert "thinking turned off" in card
