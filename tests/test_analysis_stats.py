"""V-9: known-answer tests for the S-5 statistics (PRD §9.3), plus stats-module invariants."""

import numpy as np
import pytest
from statsmodels.stats.proportion import proportion_confint

from bench.analysis import stats
from bench.analysis.metrics import tally
from tests.analysis_fixtures import make_case, make_result

# ------------------------------------------------------------------ V-9 known answers


def test_v9_cluster_bootstrap_matches_wilson_for_identical_runs():
    """60 cases, 45 correct, identical across 5 runs: bounds within 0.03 of Wilson."""
    n_cases, k, runs = 60, 45, 5
    hits = np.array([runs] * k + [0] * (n_cases - k))
    W = stats.resample_weights(n_cases, stats.SEED)
    e = stats.mean_of_case_rates(W, hits, np.full(n_cases, runs))
    lo, hi = proportion_confint(k, n_cases, alpha=0.05, method="wilson")
    assert e.est == pytest.approx(0.75)
    assert abs(e.lo - lo) <= 0.03, (e.lo, lo)
    assert abs(e.hi - hi) <= 0.03, (e.hi, hi)


def test_v9_paired_bootstrap_recovers_a_true_difference_of_010():
    """Synthetic data with a true accuracy difference of 0.10: the CI contains 0.10."""
    rng = np.random.default_rng(123)
    n, runs = 300, 5
    p_b = rng.uniform(0.3, 0.9, size=n)
    # exact per-case rates so the true difference is known: shift 30 B-hits up per 300 cases
    hits_b = np.round(p_b * runs).astype(int)
    hits_a = hits_b.copy()
    bump = rng.choice(np.flatnonzero(hits_a < runs), size=150, replace=False)
    hits_a[bump] += 1  # +1 of 5 runs on 150 of 300 cases = +0.10 mean accuracy
    true_diff = (hits_a - hits_b).sum() / (runs * n)
    assert true_diff == pytest.approx(0.10)
    W = stats.resample_weights(n, stats.SEED)
    full = np.full(n, runs)
    e = stats.paired_difference(W, hits_a, full, hits_b, full)
    assert e.est == pytest.approx(0.10)
    assert e.lo < 0.10 < e.hi
    assert e.excludes_zero


def test_v9_flip_rate_on_constructed_three_case_example():
    """Three cases, 5 runs: one case flips (3 ESCALATE + 2 CLEAR), two are stable."""
    cases = [make_case(1, "ESCALATE"), make_case(2, "ESCALATE"), make_case(3, "CLEAR")]
    plan = {
        "FCB-0001": ["ESCALATE"] * 5,
        "FCB-0002": ["ESCALATE", "CLEAR", "ESCALATE", "CLEAR", "ESCALATE"],
        "FCB-0003": ["CLEAR"] * 5,
    }
    rows = [make_result(c, "m", r, plan[c["case_id"]][r]) for c in cases for r in range(5)]
    t = tally("m", rows, cases)
    e = stats.ratio(stats.resample_weights(3, stats.SEED), t.flipped, t.flip_eligible)
    assert e.est == pytest.approx(1 / 3)


def test_v9_kappa_on_constructed_table():
    """a=20 both PASS, b=5, c=10, d=25 both FAIL (n=60).
    po = 45/60 = 0.75; pe = (25*30 + 35*30)/60^2 = 0.5; kappa = (0.75-0.5)/(1-0.5) = 0.5."""
    assert stats.kappa_from_table(20, 5, 10, 25) == pytest.approx(0.5)
    # a second table by hand: a=40,b=2,c=3,d=15 (n=60): po=55/60; pe=(42*43+18*17)/3600
    po, pe = 55 / 60, (42 * 43 + 18 * 17) / 3600
    assert stats.kappa_from_table(40, 2, 3, 15) == pytest.approx((po - pe) / (1 - pe))


# ------------------------------------------------------------------ invariants


def test_flip_rate_ignores_runs_without_a_valid_decision():
    cases = [make_case(1, "ESCALATE"), make_case(2, "ESCALATE")]
    rows = [
        make_result(cases[0], "m", 0, "ESCALATE"),
        make_result(cases[0], "m", 1, None, parse_error="bad"),
        make_result(cases[0], "m", 2, "ESCALATE"),
        make_result(cases[1], "m", 0, "CLEAR"),
        make_result(cases[1], "m", 1, None, error="503"),
    ]
    t = tally("m", rows, cases)
    assert t.flip_eligible.tolist() == [1, 0]  # case 2 has only one valid decision
    assert t.flipped.tolist() == [0, 0]


def test_kappa_undefined_when_both_raters_use_one_category():
    assert np.isnan(stats.kappa_from_table(10, 0, 0, 0))
    e = stats.kappa(stats.resample_weights(1, stats.SEED), np.array([[10, 0, 0, 0]]))
    assert e.est is None and e.lo is None


def test_kappa_perfect_agreement_is_one():
    cells = np.array([[1, 0, 0, 0]] * 10 + [[0, 0, 0, 1]] * 10)
    e = stats.kappa(stats.resample_weights(20, stats.SEED), cells)
    assert e.est == 1.0
    assert e.hi == 1.0


def test_resample_weights_rows_sum_to_n_and_are_seeded():
    a = stats.resample_weights(37, [stats.SEED, 0])
    b = stats.resample_weights(37, [stats.SEED, 0])
    c = stats.resample_weights(37, [stats.SEED, 1])
    assert a.shape == (stats.RESAMPLES, 37)
    assert (a.sum(axis=1) == 37).all()
    assert np.array_equal(a, b)
    assert not np.array_equal(a, c)
    assert stats.resample_weights(0, 1) is None


def test_mean_of_case_rates_with_unequal_runs_is_mean_of_rates_not_pooled():
    # case 1: 1/1 correct, case 2: 1/5 correct -> mean of rates 0.6 (pooled would be 2/6)
    W = stats.resample_weights(2, stats.SEED)
    e = stats.mean_of_case_rates(W, np.array([1, 1]), np.array([1, 5]))
    assert e.est == pytest.approx(0.6)


def test_bootstrap_rejects_float_inputs():
    W = stats.resample_weights(3, stats.SEED)
    with pytest.raises(TypeError):
        stats.ratio(W, np.array([0.5, 1.0, 0.0]), np.array([1, 1, 1]))


def test_ratio_with_empty_denominator_is_undefined():
    W = stats.resample_weights(3, stats.SEED)
    e = stats.ratio(W, np.zeros(3, dtype=int), np.zeros(3, dtype=int))
    assert e.est is None and e.n == 0


def test_sparse_subgroup_ci_dropped_when_too_many_resamples_are_empty():
    # one case out of 50 in the subgroup: ~36% of resamples miss it -> CI undefined
    W = stats.resample_weights(50, stats.SEED)
    den = np.zeros(50, dtype=int)
    den[0] = 1
    e = stats.ratio(W, den, den)
    assert e.est == 1.0
    assert e.lo is None and e.hi is None
    assert e.undefined_resamples > 0


def test_quantile_and_sd():
    assert stats.quantile([1, 2, 3, 4], 0.5) == 2.5
    assert stats.quantile([], 0.5) is None
    assert stats.sample_sd([0.5]) is None
    assert stats.sample_sd([0.4, 0.6]) == pytest.approx(0.141421356, abs=1e-8)
