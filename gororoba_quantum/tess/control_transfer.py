"""Measure sensitivity to shared background controls on the retained Sector 19 designs."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np

import parallel

from . import trajectory_support as ts
from .field_reader import require

ROOT = ts.px.PROTOCOL.parent / "trajectory-support"
SPREAD = "7bae375e029ef47f6f48ee5d663f941063513e2dfb770b060fb316071793fd52"


@dataclass(frozen=True)
class RankTransfer:
    """Count flags per held batch under one empirical cutoff learned from disjoint controls."""

    cutoff: float
    rank: int
    flags: int
    mass: tuple[Fraction, ...]


def _scores(values):
    scores = tuple(values)
    require(scores and all(type(x) is float and math.isfinite(x) for x in scores), "finite float scores")
    return scores


def _split(training, validation):
    train, test = _scores(training), _scores(validation)
    require(len(set(train + test)) == len(train) + len(test), "continuous reference requires distinct scores")
    return train, test


def _rank(m: int, level: Fraction) -> int:
    require(isinstance(level, Fraction) and 0 < level < 1, "exact fractional level in (0, 1)")
    k = math.floor(level * (m + 1))
    require(k > 0, "insufficient rank resolution")
    return k


def zero_flag_budget(m: int, level: Fraction, limit: Fraction) -> int:
    """Smallest validation batch with P(zero flags) <= limit under the continuous rank reference."""
    require(type(m) is int and m > 0, "positive calibration count")
    require(isinstance(limit, Fraction) and 0 < limit < 1, "exact probability limit in (0, 1)")
    k = _rank(m, level)
    # All first k labels must be calibration labels. The denominator grows strictly with n.
    target = math.comb(m, k) * limit.denominator

    def enough(n):
        return math.comb(m + n, k) * limit.numerator >= target

    lo, hi = 0, 1
    while not enough(hi):
        lo, hi = hi, 2 * hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if enough(mid):
            hi = mid
        else:
            lo = mid
    return hi


def rank_transfer(training, validation, level: Fraction) -> RankTransfer:
    """Measure strict exceedances and their exact reference mass under continuous exchangeability."""
    train, test = _split(training, validation)
    m, n = len(train), len(test)
    k = _rank(m, level)
    cut = sorted(train, reverse=True)[k - 1]
    # The kth training label follows k-1 training labels and j evaluation labels.
    total = math.comb(m + n, n)
    mass = tuple(Fraction(math.comb(k + j - 1, j) * math.comb(m + n - k - j, n - j), total) for j in range(n + 1))
    return RankTransfer(cut, k, sum(x > cut for x in test), mass)


def rank_scan(training, validation) -> tuple[Fraction, Fraction]:
    """Return the two-sided empirical CDF distance and inclusive exact permutation tail."""
    train, test = _split(training, validation)
    m, n = len(train), len(test)
    members = set(train)
    gap = peak = 0
    for score in sorted(train + test):
        gap += n if score in members else -m
        peak = max(peak, abs(gap))

    # At (i,j), count prefixes strictly inside the observed band. Each last label
    # extends a prefix from the previous row or from the current row on the left.
    paths = [1] + [0] * n
    for i in range(m + 1):
        for j in range(n + 1):
            if abs(i * n - j * m) >= peak:
                paths[j] = 0
            elif j:
                paths[j] += paths[j - 1]
    total = math.comb(m + n, n)
    return Fraction(peak, m * n), Fraction(total - paths[n], total)


def disjoint_scores(training, held, controls, *, level: Fraction = Fraction(1, 100)):
    """Use each common-support patch once. Exclude every evaluation site from the calibration set."""
    training, held = tuple(training), tuple(held)
    positions = [p for p, _ in training]
    excluded = set(held)
    require(len(set(positions)) == len(positions) and len(excluded) == len(held), "duplicate position")
    kept = [(p, s) for p, s in training if p not in excluded and s.get("controls") == controls]
    points = list(held) + [p for p, _ in kept]
    require(all(ts.disjoint(p, q) for p, q in combinations(points, 2)), "overlapping support")
    scores = [site["null"]["score"] for _, site in kept]
    _rank(len(scores), level)
    require(np.isfinite(scores).all(), "nonfinite training score")
    return scores


def extra_fits(pair):
    """Refit only new admissions after omitting the specified background."""
    job, site, controls = pair
    i, _, mask, _, _, labels, t, dt = job
    require(site["site"] == i and ts.mp.tail(site["null"]["score"], controls) > 0.05, "blank veto")
    spans = ts.intervals(labels, len(t))
    live = np.flatnonzero(np.isin(labels, site["bins"]))
    null = dict(bins=site["bins"], available=True, huber=site["null"])
    results = []
    for index, row in enumerate(site["rows"]):
        if "audit" in row or ts.mp.tail(row["score"], controls) > 0.05:
            continue
        item = (row["name"], row["motion"], row["width"], row["flux"])
        extra = ts.injection(
            item,
            job=job,
            detector=ts.footprint if site["expanded"] else ts.gv.detect,
            null=null,
            controls=controls,
            kind="spread",
            spans=spans,
            live=live,
            indices=np.r_[live, len(dt) - 1],
            span=dt[live[-1]] - dt[live[0]],
        )
        require(extra["score"] == row["score"] and extra["outcome"] == "detected", "changed detection")
        results.append([i, index, extra])
    return results


def run(root):
    data = (ROOT / "spread.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == SPREAD, "spread inputs")
    (group,) = json.loads(data)
    jobs = []
    for job, meta in ts.load(root, group["positions"], ts.MOTIONS):
        require(meta == group["inputs"], "pixel identity")
        jobs.append((job, group["results"][job[0]]))

    def refit(slot):
        work = []
        for job, site in jobs:
            controls = site["controls"].copy()
            controls.pop(slot)
            work.append((job, site, controls))
        return [row for batch in parallel.ordered_map(extra_fits, work, min_items=2) for row in batch]

    result = refit(18)
    require(result == refit(29), "omission changes fitted paths")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    print(json.dumps(run(parser.parse_args().data), allow_nan=False, separators=(",", ":")))
