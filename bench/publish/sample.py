"""The stratified Hugging Face sample (FR-5): a fixed-seed, proportional, stratified draw.

Strata are (truth decision, one difficulty factor). Each stratum gets its share of the
sample by the largest-remainder method, with ties broken by stratum key so the result never
depends on dict order; every non-empty stratum gets at least one case whenever the sample is
at least as large as the number of strata. Cases inside a stratum are drawn with
``random.Random`` seeded by (seed, stratum key), from the stratum's cases sorted by case_id.
"""

from __future__ import annotations

import math
import random
from collections import defaultdict
from fractions import Fraction


def stratum_key(case: dict, factor: str) -> tuple[str, str]:
    return case["truth"]["decision"], str(case["factors"].get(factor, "n/a"))


def allocate(sizes: dict[tuple, int], n: int) -> dict[tuple, int]:
    """Proportional allocation of n over strata: largest remainder (Hamilton), then, if
    n >= the number of non-empty strata, every empty-handed stratum takes one seat from the
    stratum with the largest surplus over its quota. Deterministic (ties by stratum key)."""
    total = sum(sizes.values())
    if n >= total:
        return dict(sizes)
    keys = sorted(k for k, s in sizes.items() if s > 0)
    quota = {k: Fraction(sizes[k] * n, total) for k in keys}
    alloc = {k: math.floor(quota[k]) for k in keys}
    left = n - sum(alloc.values())
    for k in sorted(keys, key=lambda k: (-(quota[k] - alloc[k]), k))[:left]:
        alloc[k] += 1
    if n >= len(keys):
        for k in (k for k in keys if alloc[k] == 0):
            donor = max((d for d in keys if alloc[d] > 1), key=lambda d: (alloc[d] - quota[d], d))
            alloc[donor] -= 1
            alloc[k] = 1
    return alloc


def stratified_sample(cases: list[dict], n: int, seed: int, factor: str) -> list[dict]:
    """``n`` cases (all of them if there are fewer), sorted by case_id."""
    strata: dict[tuple, list[dict]] = defaultdict(list)
    for c in sorted(cases, key=lambda c: c["case_id"]):
        strata[stratum_key(c, factor)].append(c)
    alloc = allocate({k: len(v) for k, v in strata.items()}, n)
    chosen: list[dict] = []
    for k in sorted(strata):
        rng = random.Random(f"{seed}:{k[0]}:{k[1]}")
        chosen.extend(rng.sample(strata[k], alloc.get(k, 0)))
    return sorted(chosen, key=lambda c: c["case_id"])
