"""Statistics for the results report: case-clustered bootstrap, Cohen's kappa, quantiles.

Every bootstrap here resamples *clusters* (cases), never individual calls, because the
runs of one case are not independent.

Reproducibility (the report must be byte-identical on every rerun): a resample is stored
as a count matrix ``W`` (resamples x clusters, int64) built from a fixed seed. Every
statistic is a ratio of integer sums, ``(W @ num) / (W @ den)``, with integer numerators
and denominators. Integer matrix products in numpy don't go through BLAS and are exact,
so the bootstrap distribution is bit-identical on any CPU. The only floating-point steps
are one division per resample and the percentile, both deterministic.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

RESAMPLES = 10_000  # bootstrap resamples of cases for every CI
SEED = 20261214  # fixed; the dataset generator seed reused so there is one project seed
CI_LEVEL = 0.95
MIN_VALID_SHARE = 0.95  # a CI needs >= 95% of resamples to have a defined value


@dataclass(frozen=True)
class Est:
    """A point estimate with a 95% percentile-bootstrap CI.

    ``n`` is the number of clusters (cases) that contribute. ``lo``/``hi`` are None when
    the CI is undefined (too few resamples with a defined value). ``est`` is None when the
    statistic itself is undefined (empty denominator).
    """

    est: float | None
    lo: float | None
    hi: float | None
    n: int
    undefined_resamples: int = 0

    def to_json(self, digits: int = 6) -> dict:
        r = _round(digits)
        d = {"est": r(self.est), "lo": r(self.lo), "hi": r(self.hi), "n": self.n}
        if self.undefined_resamples:
            d["undefined_resamples"] = self.undefined_resamples
        return d

    @property
    def excludes_zero(self) -> bool | None:
        if self.lo is None or self.hi is None:
            return None
        return self.lo > 0 or self.hi < 0


EMPTY = Est(None, None, None, 0)


def _round(digits: int):
    def r(x: float | None) -> float | None:
        if x is None or (isinstance(x, float) and math.isnan(x)):
            return None
        return round(float(x), digits)

    return r


def resample_weights(n_clusters: int, seed: Sequence[int] | int, resamples: int = RESAMPLES):
    """Count matrix W[b, c] = times cluster c is drawn in resample b (rows sum to n)."""
    if n_clusters <= 0:
        return None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n_clusters, size=(resamples, n_clusters))
    flat = (idx + np.arange(resamples, dtype=np.int64)[:, None] * n_clusters).ravel()
    counts = np.bincount(flat, minlength=resamples * n_clusters)
    return counts.reshape(resamples, n_clusters).astype(np.int64)


def percentile_ci(samples: np.ndarray, resamples: int) -> tuple[float | None, float | None, int]:
    """95% percentile interval over defined (non-NaN) resamples."""
    valid = samples[~np.isnan(samples)]
    undefined = int(samples.size - valid.size)
    if valid.size == 0 or valid.size < MIN_VALID_SHARE * resamples:
        return None, None, undefined
    tail = (1 - CI_LEVEL) / 2 * 100
    lo, hi = np.percentile(valid, [tail, 100 - tail])
    return float(lo), float(hi), undefined


def _as_int(a) -> np.ndarray:
    arr = np.asarray(a)
    if arr.dtype.kind not in "iub":
        raise TypeError(f"bootstrap inputs must be integers, got {arr.dtype}")
    return arr.astype(np.int64)


def ratio(W: np.ndarray | None, num, den) -> Est:
    """sum(num) / sum(den) with a case-clustered bootstrap CI.

    ``num`` and ``den`` are integer vectors indexed by cluster (same order as W's columns).
    A cluster with den == 0 does not contribute.
    """
    num, den = _as_int(num), _as_int(den)
    n = int(np.count_nonzero(den))
    total = int(den.sum())
    if total == 0 or W is None:
        return Est(None, None, None, n)
    est = int(num.sum()) / total
    bn = W @ num
    bd = W @ den
    with np.errstate(divide="ignore", invalid="ignore"):
        samples = np.where(bd > 0, bn / np.where(bd > 0, bd, 1), np.nan)
    lo, hi, undefined = percentile_ci(samples, W.shape[0])
    return Est(est, lo, hi, n, undefined)


def mean_of_case_rates(W: np.ndarray | None, hits, runs, mask=None) -> Est:
    """Mean over cases of (hits_c / runs_c), the report's accuracy definition.

    Scales every case to a common denominator L = lcm(runs_c) so the per-case rate
    becomes an exact integer (hits_c * L / runs_c) and the mean is a ratio of integer sums.
    Cases with runs_c == 0, or excluded by ``mask``, don't contribute.
    """
    hits, runs = _as_int(hits), _as_int(runs)
    keep = runs > 0 if mask is None else (runs > 0) & np.asarray(mask, dtype=bool)
    if not keep.any():
        return Est(None, None, None, 0)
    L = math.lcm(*sorted({int(r) for r in runs[keep]}))
    _check_scale(L, hits.size)
    safe_runs = np.where(keep, runs, 1)
    num = np.where(keep, hits * (L // safe_runs), 0)
    den = np.where(keep, L, 0)
    return ratio(W, num, den)


def _check_scale(L: int, n: int) -> None:
    """The integer trick needs L * runs * n to fit in int64 (true for any run count <= ~20
    at 300 cases). Fail loudly rather than overflow silently."""
    if L * max(n, 1) * 64 >= 2**62:
        raise OverflowError(f"common run denominator {L} too large for exact bootstrap")


def paired_difference(W: np.ndarray | None, hits_a, runs_a, hits_b, runs_b) -> Est:
    """Mean over shared cases of (rate_a - rate_b), resampling cases (paired bootstrap)."""
    hits_a, runs_a, hits_b, runs_b = map(_as_int, (hits_a, runs_a, hits_b, runs_b))
    keep = (runs_a > 0) & (runs_b > 0)
    if not keep.any():
        return Est(None, None, None, 0)
    L = math.lcm(*sorted({int(r) for r in np.concatenate([runs_a[keep], runs_b[keep]])}))
    _check_scale(L, hits_a.size)
    ra, rb = np.where(keep, runs_a, 1), np.where(keep, runs_b, 1)
    num = np.where(keep, hits_a * (L // ra) - hits_b * (L // rb), 0)
    den = np.where(keep, L, 0)
    return ratio(W, num, den)


def kappa_from_table(a, b, c, d):
    """Cohen's kappa for a 2x2 agreement table (works on ints or int arrays).

    a = both PASS, b = rater1 PASS / rater2 FAIL, c = rater1 FAIL / rater2 PASS,
    d = both FAIL. Computed as one division of exact integers:
    kappa = (n*(a+d) - E) / (n^2 - E), E = (a+b)(a+c) + (c+d)(b+d).
    Undefined (NaN) when both raters use a single identical category (n^2 == E).
    """
    a, b, c, d = (np.asarray(x, dtype=np.int64) for x in (a, b, c, d))
    n = a + b + c + d
    e = (a + b) * (a + c) + (c + d) * (b + d)
    top = n * (a + d) - e
    bottom = n * n - e
    with np.errstate(divide="ignore", invalid="ignore"):
        k = np.where(bottom != 0, top / np.where(bottom != 0, bottom, 1), np.nan)
    return float(k) if k.ndim == 0 else k


def kappa(W: np.ndarray | None, cells: np.ndarray) -> Est:
    """Kappa with a cluster bootstrap CI. ``cells`` is (clusters x 4) int counts a,b,c,d."""
    cells = _as_int(cells).reshape(-1, 4)
    totals = cells.sum(axis=0)
    n = int(np.count_nonzero(cells.sum(axis=1)))
    if int(totals.sum()) == 0 or W is None:
        return Est(None, None, None, n)
    est = kappa_from_table(*totals)
    est = None if math.isnan(est) else est
    bt = W @ cells  # resamples x 4
    samples = kappa_from_table(bt[:, 0], bt[:, 1], bt[:, 2], bt[:, 3])
    # an empty resample (no labelled notes drawn) has n == 0: NaN, counted as undefined
    lo, hi, undefined = percentile_ci(samples, W.shape[0])
    return Est(est, lo, hi, n, undefined)


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float] | None:
    """Wilson score interval. Used only as a labelled reference when a percentile bootstrap
    is degenerate (every case right or every case wrong), never as the report's CI."""
    if n <= 0:
        return None
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def quantile(values: Sequence[int | float], q: float) -> float | None:
    """Linear-interpolated quantile (numpy's default method); None when empty."""
    if len(values) == 0:
        return None
    return float(np.percentile(np.asarray(values, dtype=np.float64), q * 100))


def sample_sd(values: Sequence[float]) -> float | None:
    """Sample standard deviation (ddof=1); None for fewer than 2 values."""
    if len(values) < 2:
        return None
    mean = math.fsum(values) / len(values)
    return math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))
