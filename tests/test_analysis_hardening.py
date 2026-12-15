"""Regression tests for analysis review findings: version pinning, incomplete runs, the
provisional / not-validated kappa states, grader-bias flags, hostile inputs, and managed
files."""

import json
import os

import numpy as np
import pytest

from bench.analysis import report, stats
from bench.analysis.fmt import cell, num_ci, pp_ci
from bench.analysis.inputs import load_inputs
from bench.analysis.metrics import compute
from tests.analysis_fixtures import (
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


def _one_model_world(tmp_path, rows_for, n=10, decision="ESCALATE"):
    cases = [make_case(i, decision) for i in range(1, n + 1)]
    write_jsonl(tmp_path / "data/cases/cases_v1.jsonl", cases)
    write_jsonl(tmp_path / "results/gemini_flash.jsonl", rows_for(cases))
    return cases


# ------------------------------------------------------------------ prompt / rubric versions


def test_rows_at_the_pinned_prompt_version_win_over_earlier_appended_ones(tmp_path):
    def rows(cases):
        old = [make_result(c, "gemini_flash", 0, "CLEAR", prompt_version="p1") for c in cases]
        new = [make_result(c, "gemini_flash", 0, "ESCALATE", prompt_version="p2") for c in cases]
        return old + new  # the first calibration run appended new-version rows after old ones

    _one_model_world(tmp_path, rows)
    cfg = config(tmp_path, contestants=("gemini_flash",), prompt_version="p2")
    m = _results(cfg)["models"]["gemini_flash"]
    assert m["accuracy"]["est"] == 1.0
    assert m["data_checks"]["rows_other_prompt_version"] == 10
    assert m["data_checks"]["rows_duplicate_key"] == 0
    assert m["data_checks"]["prompt_versions"] == {"p1": 10, "p2": 10}
    md = report.build(cfg)["results.md"].decode()
    assert "rows at a prompt version other than `p2` were left out" in md


def test_mixed_prompt_versions_without_a_pin_are_pending_not_mixed(tmp_path):
    def rows(cases):
        return [
            make_result(c, "gemini_flash", 0, "ESCALATE", prompt_version="p1") for c in cases
        ] + [make_result(cases[0], "gemini_flash", 1, "ESCALATE", prompt_version="p2")]

    _one_model_world(tmp_path, rows)
    cfg = config(tmp_path, contestants=("gemini_flash",), prompt_version=None)
    m = _results(cfg)["models"]["gemini_flash"]
    assert m["status"] == "pending"
    assert "several prompt versions" in m["reason"]


def _kappa_world(tmp_path, n=20):
    cases = [make_case(i, "ESCALATE") for i in range(1, n + 1)]
    write_jsonl(tmp_path / "data/cases/cases_v1.jsonl", cases)
    write_jsonl(
        tmp_path / "results/gemini_flash.jsonl",
        [make_result(c, "gemini_flash", 0, "ESCALATE") for c in cases],
    )
    labels = [
        (c["case_id"], "gemini_flash", 0, "PASS" if i % 2 else "FAIL") for i, c in enumerate(cases)
    ]
    write_labels(tmp_path / "labels/notes_human_60.csv", labels)
    return cases, labels


def test_regraded_rows_at_the_pinned_rubric_version_are_used(tmp_path):
    _, labels = _kappa_world(tmp_path)
    stale = [
        make_grade(cid, mk, "PASS", "gemini_pro") | {"rubric_version": "r0"}
        for cid, mk, _, _ in labels
    ]
    fresh = [make_grade(cid, mk, h, "gemini_pro") for cid, mk, _, h in labels]
    write_jsonl(tmp_path / "grades/gemini_pro.jsonl", stale + fresh)
    cfg = config(tmp_path, contestants=("gemini_flash",))
    ga = _results(cfg)["grader_agreement"]
    g = ga["graders"]["gemini_pro"]
    assert g["kappa"]["est"] == 1.0
    assert g["grade_checks"]["rows_other_rubric_version"] == 20
    assert g["grade_checks"]["rubric_versions"] == {"r0": 20, "r1": 20}
    assert ga["grader_verdict"] == "reliable"
    assert "κ = 1.000 ≥ 0.6" in ga["rule"]
    assert "rows at another rubric version left out" in report.build(cfg)["results.md"].decode()


# ------------------------------------------------------------------ kappa states


def test_partly_labelled_sheet_is_provisional_and_applies_no_rule(tmp_path):
    _, labels = _kappa_world(tmp_path)
    partial = [(cid, mk, r, h if i < 15 else "") for i, (cid, mk, r, h) in enumerate(labels)]
    write_labels(tmp_path / "labels/notes_human_60.csv", partial)
    write_jsonl(
        tmp_path / "grades/gemini_pro.jsonl",
        [make_grade(cid, mk, "PASS", "gemini_pro") for cid, mk, _, _ in labels],
    )
    cfg = config(tmp_path, contestants=("gemini_flash",))
    r = _results(cfg)
    ga = r["grader_agreement"]
    assert ga["grader_verdict"] == "provisional"
    assert ga["grader_reliable"] is None
    assert ga["unlabelled_rows"] == 5 and ga["labels_complete"] is False
    assert r["note_quality"]["status"] == "pending"
    md = report.build(cfg)["results.md"].decode()
    assert "**Provisional:**" in md
    assert "**The grader is not reliable**" not in md


def test_missing_grades_with_complete_labels_is_not_validated_not_unreliable(tmp_path):
    _kappa_world(tmp_path)
    cfg = config(tmp_path, contestants=("gemini_flash",))
    r = _results(cfg)
    assert r["grader_agreement"]["grader_verdict"] == "not_validated"
    assert r["note_quality"]["source"] == "human"
    md = report.build(cfg)["results.md"].decode()
    assert "**not validated**" in md
    assert "The grader is not reliable" not in md


def test_flags_a_contestant_where_the_grader_disagrees(tmp_path):
    build_world(tmp_path)
    r = _results(config(tmp_path))
    ga = r["grader_agreement"]
    main = ga["graders"]["gemini_pro"]["kappa_per_contestant"]
    expected = [m for m, e in main.items() if e["est"] is None or e["est"] < 0.6]
    assert ga["contestants_below_threshold"] == expected
    md = report.build(config(tmp_path))["results.md"].decode()
    for m in expected:
        assert f"κ on {m}'s notes" in md


# ------------------------------------------------------------------ incomplete runs


def test_missing_run_is_detected_and_model_marked_incomplete(tmp_path):
    def rows(cases):
        return [make_result(c, "gemini_flash", r, "ESCALATE") for c in cases for r in range(4)]

    _one_model_world(tmp_path, rows)
    cfg = config(tmp_path, contestants=("gemini_flash",), runs=5)
    m = _results(cfg)["models"]["gemini_flash"]
    assert m["complete"] is False
    assert m["data_checks"]["missing_run_indices"] == [4]
    assert m["data_checks"]["rows_expected"] == 50 and m["data_checks"]["rows_missing"] == 10
    md = report.build(cfg)["results.md"].decode()
    assert "gemini_flash (incomplete)" in md
    assert "no rows at all for run(s) 4" in md


def test_run_index_outside_expected_runs_is_left_out_and_flagged(tmp_path):
    def rows(cases):
        out = [make_result(c, "gemini_flash", 0, "ESCALATE") for c in cases]
        return out + [make_result(cases[0], "gemini_flash", 7, "CLEAR")]

    _one_model_world(tmp_path, rows)
    m = _results(config(tmp_path, contestants=("gemini_flash",), runs=1))["models"]["gemini_flash"]
    assert m["accuracy"]["est"] == 1.0
    assert m["data_checks"]["rows_unexpected_run_idx"] == 1
    assert m["complete"] is False


# ------------------------------------------------------------------ hostile inputs


def _world_with(tmp_path, mutate):
    build_world(tmp_path, n_cases=24, runs=2)
    mutate(tmp_path)
    files = report.build(config(tmp_path))  # must not raise
    json.loads(files["results.json"])  # strict JSON (allow_nan=False upstream)
    return json.loads(files["results.json"]), files["results.md"].decode()


def _edit_jsonl(path, fn):
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    fn(rows)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -1.0, "0.002", 10**400])
def test_bad_result_cost_makes_that_model_pending(tmp_path, value):
    def mutate(root):
        _edit_jsonl(root / "results/gemini_pro.jsonl", lambda rows: rows[0].update(cost_usd=value))

    r, md = _world_with(tmp_path, mutate)
    assert r["models"]["gemini_pro"]["status"] == "pending"
    assert "cost_usd" in r["models"]["gemini_pro"]["reason"]
    assert r["models"]["gemini_flash"]["status"] == "ok"


@pytest.mark.parametrize("value", [float("nan"), float("inf"), True])
def test_bad_ledger_cost_makes_spend_pending(tmp_path, value):
    def mutate(root):
        _edit_jsonl(root / "ledger/ledger.jsonl", lambda rows: rows[0].update(cost_usd=value))

    r, _ = _world_with(tmp_path, mutate)
    assert r["spend"]["status"] == "pending"


def test_line_separator_characters_inside_strings_do_not_split_records(tmp_path):
    def mutate(root):
        _edit_jsonl(
            root / "results/gemini_pro.jsonl",
            lambda rows: rows[0].update(raw_text="a b c\u0085d\x1ce"),
        )

    r, _ = _world_with(tmp_path, mutate)
    assert r["models"]["gemini_pro"]["status"] == "ok"
    assert r["inputs"]["results"]["gemini_pro"]["records"] == 48


def test_crlf_line_endings_are_accepted(tmp_path):
    def mutate(root):
        p = root / "results/gemini_pro.jsonl"
        p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))

    r, _ = _world_with(tmp_path, mutate)
    assert r["models"]["gemini_pro"]["status"] == "ok"


@pytest.mark.skipif(os.geteuid() == 0, reason="root can read anything")
def test_unreadable_file_is_invalid_not_a_crash(tmp_path):
    def mutate(root):
        (root / "results/gemini_pro.jsonl").chmod(0)

    try:
        r, _ = _world_with(tmp_path, mutate)
    finally:
        (tmp_path / "results/gemini_pro.jsonl").chmod(0o644)
    assert r["inputs"]["results"]["gemini_pro"]["status"] == "invalid"
    assert "unreadable" in r["inputs"]["results"]["gemini_pro"]["detail"]


def test_directory_in_place_of_a_file(tmp_path):
    def mutate(root):
        (root / "ledger/ledger.jsonl").unlink()
        (root / "ledger/ledger.jsonl").mkdir()

    r, _ = _world_with(tmp_path, mutate)
    assert r["inputs"]["ledger"]["detail"] == "not a regular file"


@pytest.mark.parametrize("line", ["9" * 5000, "[" * 100_000])
def test_pathological_json_lines_are_invalid_not_a_crash(tmp_path, line):
    def mutate(root):
        p = root / "results/gemini_pro.jsonl"
        p.write_text(p.read_text() + line + "\n")

    r, _ = _world_with(tmp_path, mutate)
    assert r["inputs"]["results"]["gemini_pro"]["status"] == "invalid"


def test_huge_latency_is_ignored_not_a_crash(tmp_path):
    def mutate(root):
        _edit_jsonl(
            root / "results/gemini_pro.jsonl", lambda rows: rows[0].update(latency_ms=10**400)
        )

    r, _ = _world_with(tmp_path, mutate)
    assert r["models"]["gemini_pro"]["status"] == "pending"  # not a finite number: rejected


def test_oversized_label_field_is_invalid(tmp_path):
    text = "case_id,model_key,run_idx,overall,comment\nFCB-0001,gemini_pro,0,PASS," + "x" * 200_000
    r, _ = _world_with(tmp_path, lambda root: (root / "labels/notes_human_60.csv").write_text(text))
    assert r["inputs"]["labels"]["status"] == "invalid"
    assert r["grader_agreement"]["status"] == "pending"


def test_stray_quote_that_swallows_rows_leaves_kappa_provisional(tmp_path):
    text = (
        'case_id,model_key,run_idx,overall,comment\nFCB-0001,gemini_pro,0,PASS,"unterminated\n'
        "FCB-0002,gemini_pro,0,FAIL,\n"
    )
    r, md = _world_with(
        tmp_path, lambda root: (root / "labels/notes_human_60.csv").write_text(text)
    )
    assert r["grader_agreement"]["grader_verdict"] == "provisional"
    assert r["grader_agreement"]["labelled_notes"] == 1
    assert "**Provisional:**" in md


def test_hand_typed_quote_in_a_comment_is_accepted(tmp_path):
    _, labels = _kappa_world(tmp_path)
    p = tmp_path / "labels/notes_human_60.csv"
    p.write_text(
        p.read_text().replace(
            "FCB-0001,gemini_flash,0,FAIL,", 'FCB-0001,gemini_flash,0,FAIL,"thin" but ok'
        )
    )
    write_jsonl(
        tmp_path / "grades/gemini_pro.jsonl",
        [make_grade(cid, mk, h, "gemini_pro") for cid, mk, _, h in labels],
    )
    ga = _results(config(tmp_path, contestants=("gemini_flash",)))["grader_agreement"]
    assert ga["labelled_notes"] == 20 and ga["grader_verdict"] == "reliable"


def test_empty_spreadsheet_rows_are_not_unlabelled_notes(tmp_path):
    _, labels = _kappa_world(tmp_path)
    p = tmp_path / "labels/notes_human_60.csv"
    p.write_text(p.read_text() + ",,,,\n,,,,\n")
    write_jsonl(
        tmp_path / "grades/gemini_pro.jsonl",
        [make_grade(cid, mk, h, "gemini_pro") for cid, mk, _, h in labels],
    )
    ga = _results(config(tmp_path, contestants=("gemini_flash",)))["grader_agreement"]
    assert ga["unlabelled_rows"] == 0 and ga["grader_verdict"] == "reliable"


def test_unpinned_rubric_with_mixed_versions_is_pending(tmp_path):
    _, labels = _kappa_world(tmp_path)
    stale = [
        make_grade(cid, mk, "PASS", "gemini_pro") | {"rubric_version": "r0"}
        for cid, mk, _, _ in labels
    ]
    fresh = [make_grade(cid, mk, h, "gemini_pro") for cid, mk, _, h in labels]
    write_jsonl(tmp_path / "grades/gemini_pro.jsonl", stale + fresh)
    cfg = config(tmp_path, contestants=("gemini_flash",), rubric_version=None, prompt_version=None)
    ga = _results(cfg)["grader_agreement"]
    assert ga["graders"]["gemini_pro"]["status"] == "pending"
    assert "several rubric versions" in ga["graders"]["gemini_pro"]["reason"]
    md = report.build(cfg)["results.md"].decode()
    assert "`None`" not in md and "rubric version not pinned" in md


def test_kappa_just_under_the_threshold_never_prints_as_the_threshold():
    from bench.analysis.metrics import near_threshold

    assert near_threshold(0.599555, 0.6) == "0.5996"
    assert near_threshold(0.59596, 0.6) == "0.596"
    assert near_threshold(0.6, 0.6) == "0.600"
    assert near_threshold(0.61, 0.6) == "0.610"


def test_cost_beyond_the_per_call_ceiling_is_invalid(tmp_path):
    def mutate(root):
        _edit_jsonl(root / "results/gemini_pro.jsonl", lambda rows: rows[0].update(cost_usd=5e8))

    r, _ = _world_with(tmp_path, mutate)
    assert r["models"]["gemini_pro"]["status"] == "pending"


def test_all_rows_at_another_prompt_version_says_so(tmp_path):
    def rows(cases):
        return [make_result(c, "gemini_flash", 0, "ESCALATE", prompt_version="p2") for c in cases]

    _one_model_world(tmp_path, rows)
    m = _results(config(tmp_path, contestants=("gemini_flash",)))["models"]["gemini_flash"]
    assert m["status"] == "pending"
    assert "no rows at prompt version p1 (found: p2)" in m["reason"]


def test_unpinned_runs_derive_expected_runs_from_the_highest_index(tmp_path):
    def rows(cases):
        return [make_result(c, "gemini_flash", r, "ESCALATE") for c in cases for r in (0, 2)]

    _one_model_world(tmp_path, rows)
    m = _results(config(tmp_path, contestants=("gemini_flash",), runs=None))["models"][
        "gemini_flash"
    ]
    assert m["data_checks"]["missing_run_indices"] == [1]
    assert m["data_checks"]["rows_expected"] == 30
    assert m["complete"] is False


def test_off_contract_factor_level_invalidates_the_case_file(tmp_path):
    def mutate(root):
        _edit_jsonl(
            root / "data/cases/cases_v1.jsonl",
            lambda rows: rows[0]["factors"].update(name_form="weird|level"),
        )

    r, md = _world_with(tmp_path, mutate)
    assert r["inputs"]["cases"]["status"] == "invalid"
    assert "not one of the defined levels" in r["inputs"]["cases"]["detail"]
    assert "weird\\|level" in md  # escaped in the inputs table, so the table stays intact


def test_pipes_in_data_strings_are_escaped_in_tables(tmp_path):
    def mutate(root):
        _edit_jsonl(
            root / "results/gemini_pro.jsonl",
            lambda rows: [r.update(model_version="v|1\nx") for r in rows],
        )

    _, md = _world_with(tmp_path, mutate)
    row = next(x for x in md.splitlines() if x.startswith("| gemini_pro | ") and "v\\|1" in x)
    assert row.count(" | ") == 6  # 7 columns, none split by the data


# ------------------------------------------------------------------ formatting & files


def test_pp_ci_never_prints_a_nonzero_bound_as_zero():
    assert pp_ci({"est": 0.03, "lo": 0.0001625, "hi": 0.061}) == "+3.0 pp (+0.02 to +6.1)"
    assert pp_ci({"est": 0.03, "lo": -0.00033, "hi": 0.065}) == "+3.0 pp (−0.03 to +6.5)"
    assert pp_ci({"est": 0.0, "lo": 0.0, "hi": 0.0}) == "+0.0 pp (zero-width CI†)"
    assert pp_ci({"est": 0.03, "lo": 1e-9, "hi": 0.06}).endswith("(+<0.001 to +6.0)")


def test_num_ci_uses_a_minus_sign_and_to_for_negative_bounds():
    assert num_ci({"est": 0.39, "lo": -0.09, "hi": 0.79}) == "0.39 (−0.09 to 0.79)"
    assert num_ci({"est": 0.71, "lo": 0.55, "hi": 0.84}) == "0.71 (0.55–0.84)"


def test_cell_escaping():
    assert cell("a|b\nc") == "a\\|b c"


def test_every_file_under_figures_is_managed(tmp_path):
    build_world(tmp_path, n_cases=24, runs=2)
    cfg = config(tmp_path)
    out = tmp_path / "report"
    report.write(report.build(cfg), out)
    (out / "figures/old.svg").write_text("x")
    (out / "figures/sub").mkdir()
    (out / "figures/sub/x.png").write_bytes(b"x")
    (out / "s1_results.md").write_text("another slice's report")  # not ours: left alone
    problems = report.check(report.build(cfg), out)
    assert "figures/old.svg: committed but no longer produced" in problems
    assert "figures/sub/x.png: committed but no longer produced" in problems
    assert not any("s1_results.md" in p for p in problems)
    report.write(report.build(cfg), out)
    assert not (out / "figures/old.svg").exists() and not (out / "figures/sub").exists()
    assert (out / "s1_results.md").exists()
    assert report.check(report.build(cfg), out) == []


def test_display_paths_are_repo_relative_whatever_the_spelling():
    cfg = config(__import__("pathlib").Path("/x"))
    assert cfg.shown("./results/a.jsonl") == "results/a.jsonl"
    assert cfg.shown("results//a.jsonl") == "results/a.jsonl"


def test_exact_bootstrap_refuses_to_overflow():
    runs = np.arange(1, 40)
    with pytest.raises(OverflowError):
        stats.mean_of_case_rates(stats.resample_weights(39, 1), np.ones(39, dtype=int), runs)


def test_paired_ci_is_narrower_than_an_unpaired_one_on_noisy_data():
    """The pairing matters: with correlated per-case difficulty, resampling both models'
    results together gives a narrower CI than resampling them independently."""
    rng = np.random.default_rng(5)
    n, runs = 300, 5
    p_b = rng.uniform(0.2, 0.9, size=n)
    p_a = np.clip(p_b + 0.10, 0, 1)
    hits_a, hits_b = rng.binomial(runs, p_a), rng.binomial(runs, p_b)
    full = np.full(n, runs)
    W = stats.resample_weights(n, stats.SEED)
    paired = stats.paired_difference(W, hits_a, full, hits_b, full)
    W2 = stats.resample_weights(n, [stats.SEED, 99])
    a = stats.mean_of_case_rates(W, hits_a, full)
    b = stats.mean_of_case_rates(W2, hits_b, full)
    bn_a = W @ (hits_a * 12) / (W @ np.full(n, 60))
    bn_b = W2 @ (hits_b * 12) / (W2 @ np.full(n, 60))
    lo, hi = np.percentile(bn_a - bn_b, [2.5, 97.5])
    assert paired.lo < 0.10 < paired.hi
    assert (paired.hi - paired.lo) < (hi - lo)
    assert a.est is not None and b.est is not None


# ------------------------------------------------------------------ added fields and factor sets


def test_truncated_responses_count_as_parse_failures(tmp_path):
    def rows(cases):
        out = [make_result(c, "gemini_flash", 0, "ESCALATE") for c in cases[1:]]
        cut = make_result(cases[0], "gemini_flash", 0, None, parse_error="unterminated JSON")
        cut["finish_reason"] = "MAX_TOKENS"
        return [cut, *out]

    _one_model_world(tmp_path, rows)
    cfg = config(tmp_path, contestants=("gemini_flash",))
    m = _results(cfg)["models"]["gemini_flash"]
    assert m["truncated"] == 1 and m["parse_failures"] == 1
    assert m["data_checks"]["finish_reasons"] == {"MAX_TOKENS": 1, "STOP": 9}
    assert "of which truncated" in report.build(cfg)["results.md"].decode()


def test_older_case_files_without_the_newer_factors_are_accepted(tmp_path):
    def rows(cases):
        return [make_result(c, "gemini_flash", 0, "ESCALATE") for c in cases]

    cases = _one_model_world(tmp_path, rows)
    for c in cases:
        del c["factors"]["identifier_form"], c["factors"]["subject_role"]
    write_jsonl(tmp_path / "data/cases/cases_v1.jsonl", cases)
    r = _results(config(tmp_path, contestants=("gemini_flash",)))
    assert r["inputs"]["cases"]["status"] == "ok"
    assert "subject_role" not in r["factors"]["by_factor"]
    assert "name_form" in r["factors"]["by_factor"]


def test_cases_with_different_factor_sets_are_invalid(tmp_path):
    cases = _one_model_world(tmp_path, lambda cases: [])
    del cases[0]["factors"]["subject_role"]
    write_jsonl(tmp_path / "data/cases/cases_v1.jsonl", cases)
    src = _results(config(tmp_path, contestants=("gemini_flash",)))["inputs"]["cases"]
    assert src["status"] == "invalid" and "different factor sets" in src["detail"]


def test_temperature_applied_is_reported_in_grade_checks(tmp_path):
    build_world(tmp_path, n_cases=24, runs=2)
    g = _results(config(tmp_path))["grader_agreement"]["graders"]["gemini_pro"]
    assert g["grade_checks"]["temperature_applied"] == {"0": 72}


def test_fixture_rows_match_the_response_schema():
    from bench.schema import response_errors

    case = make_case(1, "ESCALATE", [("MATCH", True), ("INSUFFICIENT", False)])
    row = make_result(case, "gemini_flash", 0, "ESCALATE")
    assert response_errors(row["parsed"]) == []


def test_all_correct_accuracy_gets_a_zero_width_mark_and_a_wilson_reference(tmp_path):
    def rows(cases):
        return [make_result(c, "gemini_flash", 0, "ESCALATE") for c in cases]

    _one_model_world(tmp_path, rows, n=30)
    cfg = config(tmp_path, contestants=("gemini_flash",), runs=1)
    m = _results(cfg)["models"]["gemini_flash"]
    ref = m["accuracy_wilson_reference"]
    assert (ref["k"], ref["n"]) == (30, 30)
    assert ref["lo"] == pytest.approx(0.8865, abs=1e-3) and ref["hi"] == 1.0  # 30/30: 88.6%–100%
    md = report.build(cfg)["results.md"].decode()
    assert "100.0% (zero-width CI†)" in md
    assert "gemini_flash 30/30 cases: 88.6%–100.0%" in md
