"""Evaluate uncorrected Gram counts after the acquisition and calibration checks."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from pathion_gram_moment_tower import aligned, basis_blocks


def decision(rows: list[dict[str, float]], isolated: int, shots: int) -> dict[str, Any]:
    """Recover integer counts from live_run's unrounded per-replica summaries at power-of-two exposure."""
    if shots <= 0 or shots & (shots - 1) or not 0 <= isolated <= shots or not rows:
        raise ValueError("invalid exposure or reference")
    blocks = basis_blocks()
    first = [block.name + "_p1" for block in blocks]
    second = [block.name + "_p2" for block in blocks]
    assignment = [f"assignment_{i}" for i in range(4)]
    counts = []
    for row in rows:
        values = {}
        for key in first + second + assignment:
            value = row[key] * shots
            if not (-shots if key in assignment else 0) <= value <= shots or int(value) != value:
                raise ValueError(f"{key} does not encode an integer count")
            values[key] = int(value)
        counts.append(values)

    def mean(keys: list[str], indices: list[int]) -> Fraction:
        return Fraction(sum(counts[i][key] for key in keys for i in indices), shots * len(keys) * len(indices))

    def summarize(indices: list[int]) -> dict[str, Any]:
        high: list[str] = []
        low: list[str] = []
        margins = {}
        correct = {}
        classes = {}
        for block, key in zip(blocks, second, strict=True):
            positive = aligned(block)
            (high if positive else low).append(key)
            sign = 1 if positive else -1
            classes[key] = "complex" if block.operand[-1].imag else "real"
            margins[key] = float(sign * (mean([key], indices) - Fraction(3, 8)))
            correct[key] = sum(sign * (8 * counts[i][key] - 3 * shots) > 0 for i in indices)
        a, b = mean(high, indices), mean(low, indices)
        overall = mean(first, indices)
        return dict(
            indices=indices,
            classes=classes,
            margins=margins,
            correct=correct,
            pooled=min(margins.values()) > 0,
            individual=4 * min(correct.values()) >= 3 * len(indices),
            aligned=float(a),
            misaligned=float(b),
            visibility=float(4 * (a - b)),
            first_mean=float(overall),
            signal=100 * a >= 45
            and 235 <= 1000 * b <= 265
            and 47 <= 100 * overall <= 53
            and all(45 <= 100 * mean([key], indices) <= 55 for key in first),
        )

    placed = list(range(len(rows)))
    valid = [
        i
        for i in placed
        if all(5 * counts[i][key] >= 4 * shots for key in assignment) and 2 <= 5 * mean(first, [i]) <= 3
    ]
    difference = abs(isolated - counts[0][second[0]])
    report: dict[str, Any] = dict(
        all_placements=summarize(placed),
        excluded=sorted(set(placed) - set(valid)),
        isolated_gap=difference / shots,
        status="void",
    )
    if valid:
        report["filtered"] = summarize(valid)
    if len(valid) >= 8 and 4 * len(valid) >= 3 * len(rows) and 0 in valid and 20 * difference <= shots:
        passed = report["all_placements"]["pooled"] and all(
            report["filtered"][k] for k in ("pooled", "individual", "signal")
        )
        report["status"] = "pass" if passed else "fail"
    return report


def mean_pair_covariance(registers: list[list[str]], shots: int) -> float:
    """Mean sample covariance of selector-zero indicators sharing a shot in one packed PUB."""
    n = len(registers)
    if shots < 2 or n < 2 or any(len(bits) != shots for bits in registers):
        raise ValueError("paired shots require complete registers")
    counts = []
    totals = [0] * shots
    for bits in registers:
        count = 0
        for index, word in enumerate(bits):
            if len(word) != 4 or set(word) - {"0", "1"}:
                raise ValueError("expected a four-bit Gram word")
            if word.startswith("00"):
                count += 1
                totals[index] += 1
        counts.append(count)
    pairs = sum(k * (k - 1) for k in totals)
    independent = sum(counts) ** 2 - sum(k * k for k in counts)
    return (shots * pairs - independent) / (shots * (shots - 1) * n * (n - 1))
