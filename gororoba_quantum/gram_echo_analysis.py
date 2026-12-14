"""Estimate selector and phase contrasts in exact counts. Mirrored copies share one assignment."""

from datetime import datetime
from fractions import Fraction
from typing import Any

import numpy as np

import gram_echo as design
import gram_retention as retention
import parallel
from gram_contrasts import interval
from gram_decoder import WALSH, require


def randomization(differences: list[int]) -> dict[str, int]:
    """Condition on the third slot. Swap both copies of each matched pair together."""
    require(len(differences) == 16, "blocks")
    totals = np.zeros(1, dtype=np.int64)
    for d in differences:
        require(type(d) is int and abs(d) <= 2 * design.SHOTS, "paired count")
        totals = np.concatenate((totals + d, totals - d))
    return dict(extreme=int(np.count_nonzero(np.abs(totals) >= abs(sum(differences)))), assignments=int(totals.size))


def timing(executed: dict[str, Any], order: list[str]) -> dict[str, Any]:
    require(set(executed) == set(order) and len(order) == len(executed) > 0, "timing roster")
    windows = []
    for name in order:
        row = executed[name]
        a, b = (datetime.fromisoformat(row[k]) for k in ("start", "stop"))
        require(
            a.utcoffset() is not None
            and b.utcoffset() is not None
            and a < b
            and row["window_unavailable_reason"] is None,
            "execution window",
        )
        windows.append((a, b))
    ordered = all(left[1] <= right[0] for left, right in zip(windows, windows[1:], strict=False))
    return dict(
        distinct_windows=len(set(windows)),
        disjoint_in_submission_order=ordered,
        windows={name: [a.isoformat(), b.isoformat()] for name, (a, b) in zip(order, windows, strict=True)},
    )


def bound(value: int, scale: int, norm: Fraction, shots: int) -> dict[str, int]:
    result = interval(value, scale, norm, shots, Fraction(7))
    result["sufficient_90pct_counts"] = result["radius"] + interval(0, scale, norm, shots, Fraction(5, 2))["radius"] + 1
    return result


def view_result(item: tuple[str, dict[str, np.ndarray]]) -> dict[str, Any]:
    view, hist = item
    n = design.SHOTS
    bits = (np.arange(16)[:, None] >> np.arange(4)) & 1
    prefix = "joint" if view == "paired" else view
    counts = {}
    minimum = n
    assignment = n
    for arm in design.ARMS:
        copies = []
        for r in range(2):
            rows = []
            for j in range(16):
                row = hist[f"{prefix}_{r}_{arm}_{retention.preparation(j)}"]
                rows.append(row.reshape(16, 16).sum(axis=1 if view == "paired" else 0) if row.size == 256 else row)
            ones = np.stack(rows) @ bits
            assignment = min(assignment, int((ones[15] - ones[0]).min()))
            errors = np.where(bits, n - ones, ones)
            minimum = min(minimum, n - int(errors.max()))
            copies.append(errors[:, 2])
        counts[arm] = np.stack(copies)
    contrasts = {}
    for x, y in (("xx", "idle"), ("idle", "base"), ("xx", "base")):
        delta = counts[x] - counts[y]
        diff = delta.sum(axis=0)
        contrasts[x + "_minus_" + y] = dict(
            copy_differences=delta.sum(axis=1).tolist(),
            rate=bound(int(diff.sum()), 32 * n, Fraction(1, 64), n),
            asymmetry=bound(int(diff @ (1 - 2 * bits[:, 2])), 16 * n, Fraction(1, 16), n),
            permutation=randomization(diff.tolist()),
        )
    return dict(
        minimum_correct=minimum,
        assignment=assignment,
        counts={a: v.tolist() for a, v in counts.items()},
        contrasts=contrasts,
    )


def analyze(hist: dict[str, np.ndarray]) -> dict[str, Any]:
    n = design.SHOTS
    members = design.group().members
    require(set(hist) == {m.name for m in members}, "roster")
    for m in members:
        row = hist[m.name]
        require(
            row.shape == m.ideal.shape
            and row.dtype == np.int64
            and bool(np.all((0 <= row) & (row <= n)))
            and int(row.sum()) == n,
            "counts",
        )
    names = ("target", "joint", "paired")
    views = dict(zip(names, parallel.ordered_map(view_result, [(v, hist) for v in names], min_items=2), strict=True))
    healthy = all(5 * v["assignment"] >= 4 * n and 4 * v["minimum_correct"] >= 3 * n for v in views.values())
    blocks = {retention.coordinates(b): b for b in retention.tower.basis_blocks()}
    weights = (np.array(WALSH[5], dtype=np.int64) + np.array(WALSH[9], dtype=np.int64)) // 2
    exposure = n * design.PHASE_REPEATS
    phase = {}
    for label, z in (("minus", -1j), ("plus", 1j)):
        sums = []
        for d in (1, -1):
            task = blocks[z, d, True].name + "_comp"
            sums.append(
                sum(
                    int(hist[f"joint_{r}_phase_{task}"].reshape(16, 16).sum(axis=0) @ weights)
                    for r in range(design.PHASE_REPEATS)
                )
            )
        phase[label] = bound(sums[0] - sums[1], exposure, Fraction(2), exposure)
    phase["interaction"] = bound(phase["minus"]["total"] - phase["plus"]["total"], exposure, Fraction(4), exposure)
    return dict(health="pass" if healthy else "void", views=views, phase=phase)
