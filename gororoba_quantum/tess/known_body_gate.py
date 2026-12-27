"""Verdict of the known-body gate: does a change to the blind search help real bodies?

Every body is scored on its catalog track in units of the noise measured at other places of the same images, before
and after the change. The verdict is better, worse or undecided; an undecided result states the smallest change that
the bodies at hand could have shown.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from scipy.stats import norm

from tess.forced_track import paired_change

BRIGHT_V = 22.0
ALPHA = 0.05
CONTROL_LIMIT = 3.0
# 2^24 signed sums take 128 MiB and the doubling peaks near 320 MiB; the usable bodies of two CCDs exceed 16.
EXACT_BODIES = 24
# An exact one-sided sign-flip test on n bodies has the smallest p 2^-n, so ALPHA is out of reach below five.
SMALLEST_GROUP = 5


@dataclass(frozen=True)
class Forced:
    """The score of one body on its track and the scores of the same track at places without a body."""

    score: float
    null: np.ndarray

    def __post_init__(self) -> None:
        if len(self.null) < 100 or not np.isfinite(self.null).all() or not math.isfinite(self.score):
            raise ValueError("a forced score needs a finite value and at least 100 finite null scores")

    @property
    def z(self) -> float:
        """Score above the null mean in null standard deviations."""
        width = float(np.std(self.null, ddof=1))
        if not width > 0:
            raise ValueError("the null has no spread")
        return (self.score - float(np.mean(self.null))) / width

    @property
    def p(self) -> float:
        return (1.0 + float(np.count_nonzero(self.null >= self.score))) / (1.0 + len(self.null))


def combined_z(p_values: Sequence[float]) -> float:
    """Stouffer sum of one-sided p-values. Without a body on any track it is close to standard normal and errs toward
    zero: Forced.p is a discrete p-value with one added to both counts, and a p of 1 enters as 1 - 1e-6."""
    p = np.asarray(p_values, float)
    if not len(p) or ((p <= 0) | (p > 1)).any():
        raise ValueError("p-values lie in (0, 1]")
    return float(norm.isf(np.minimum(p, 1.0 - 1e-6)).sum() / math.sqrt(len(p)))


def sign_flip_p(differences: Sequence[float] | np.ndarray) -> float:
    """One-sided exact sign-flip p of a positive mean: the share of sign patterns with a sum at least as large.

    A sum within the tolerance 1e-12 * max(1, sum of |differences|) below the observed sum counts as a tie."""
    d = np.asarray(differences, float)
    if not len(d) or not np.isfinite(d).all():
        raise ValueError("the sign-flip test needs finite differences")
    if len(d) > EXACT_BODIES:
        raise ValueError(f"exact enumeration covers at most {EXACT_BODIES} bodies")
    sums = np.zeros(1)
    for x in d:
        sums = np.concatenate([sums + x, sums - x])
    return float(np.mean(sums >= d.sum() - 1e-12 * max(1.0, np.abs(d).sum())))


@dataclass(frozen=True)
class Verdict:
    verdict: str
    reasons: tuple[str, ...]
    smallest_visible: dict[str, float]
    untested_groups: tuple[str, ...]


def controls_hold(lost: Sequence[Forced], wrong_track: Sequence[Forced]) -> tuple[str, ...]:
    """Reasons to distrust the scores: a group without bodies on its tracks stands away from zero, or one of its
    tracks does at ALPHA over the size of the group. A null too small to reach that level is a reason as well. A single
    control at a weaker level, such as p 0.03 among eight, passes."""
    reasons = []
    for name, group in (("bodies without a usable position", lost), ("time-reversed tracks", wrong_track)):
        if not group:
            reasons.append(f"control missing: {name}")
            continue
        z = combined_z([f.p for f in group])
        if abs(z) > CONTROL_LIMIT:
            reasons.append(f"control fails: {name} combine to z {z:+.2f}")
        level = ALPHA / len(group)
        if min(len(f.null) for f in group) + 1 < 1.0 / level:
            reasons.append(f"control cannot be tested: {name} need nulls of at least {math.ceil(1.0 / level)} scores")
        strong = sum(f.p <= level for f in group)
        if strong:
            reasons.append(f"control fails: {strong} of the {name} reach p {level:.4f}")
    return tuple(reasons)


def judge(
    before: Mapping[str, Forced],
    after: Mapping[str, Forced],
    magnitude: Mapping[str, float],
    found_before: set[str],
    found_after: set[str],
) -> Verdict:
    """Compare two runs on the same bodies. found_* are the bodies the blind search ranked above its threshold.

    The groups are all bodies, the bright and the faint ones. Worse: a blind find is lost, or the scores of a group
    fall. Better: neither happens, and a blind find is new or the scores of a group rise. Each group of at least
    SMALLEST_GROUP bodies takes an exact sign-flip test at ALPHA; a smaller one is named as untested.
    """
    if set(before) != set(after) or not before:
        raise ValueError("both runs must score the same bodies")
    unknown = (found_before | found_after) - set(before)
    if unknown:
        raise ValueError(f"blind finds outside the scored bodies: {sorted(unknown)}")
    worse: list[str] = []
    better: list[str] = []
    untested: list[str] = []
    visible: dict[str, float] = {}
    for name in sorted(found_before - found_after):
        worse.append(f"lost blind find: {name}")
    for name in sorted(found_after - found_before):
        better.append(f"new blind find: {name}")
    rises = bool(found_after - found_before)
    groups = {
        "all": list(before),
        "bright": [n for n in before if magnitude[n] < BRIGHT_V],
        "faint": [n for n in before if magnitude[n] >= BRIGHT_V],
    }
    for group, names in groups.items():
        if len(names) < SMALLEST_GROUP:
            untested.append(f"{group} ({len(names)})")
            continue
        d = np.array([after[n].z - before[n].z for n in names])
        visible[group] = float(norm.isf(ALPHA) * np.std(d, ddof=1) / math.sqrt(len(d)))
        if sign_flip_p(-d) <= ALPHA and d.mean() < 0:
            worse.append(f"{group} bodies fall by {-d.mean():.2f}")
        elif sign_flip_p(d) <= ALPHA and d.mean() > 0:
            rises = True
            better.append(f"{group} bodies rise by {d.mean():.2f}")
    if worse:
        return Verdict("worse", tuple(worse), visible, tuple(untested))
    if rises:
        return Verdict("better", tuple(better), visible, tuple(untested))
    return Verdict("undecided", tuple(better), visible, tuple(untested))


@dataclass(frozen=True)
class SetVerdict:
    """The verdict on a large set of bodies. smallest_visible_ratio is the score ratio, after over before, that lies
    ALPHA's one-sided point of the standard error above one."""

    verdict: str
    mean_log_ratio: float
    standard_error: float
    smallest_visible_ratio: float
    bodies: int
    groups: int


def judge_set(z_before: np.ndarray, z_after: np.ndarray, groups: np.ndarray) -> SetVerdict:
    """Compare two positive scores of the same bodies: better or worse when the mean log ratio of paired_change lies
    further from zero than the one-sided ALPHA point of its standard error, else undecided. The inputs that
    paired_change refuses are refused."""
    change = paired_change(z_before, z_after, groups)
    bound = float(norm.isf(ALPHA)) * change.standard_error
    mean = change.mean_log_ratio
    verdict = "better" if mean > bound else "worse" if mean < -bound else "undecided"
    return SetVerdict(verdict, mean, change.standard_error, math.exp(bound), change.bodies, change.groups)
