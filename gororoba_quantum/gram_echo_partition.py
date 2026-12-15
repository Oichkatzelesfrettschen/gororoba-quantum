"""Retrospective selector error decomposition on verified control histograms."""

from typing import Any

import numpy as np

import gram_echo as design
import parallel
from gram_decoder import require


def partition(hist: dict[str, np.ndarray]) -> dict[str, Any]:
    """Keep target data errors separate from comparator errors and center within each circuit."""
    jobs = [
        (
            view,
            arm,
            [hist[f"{view}_{copy}_{arm}_{design.retention.preparation(j)}"] for j in range(16) for copy in range(2)],
        )
        for view in ("target", "joint")
        for arm in design.ARMS
    ]
    result: dict[str, Any] = {}
    for (view, arm, _), values in zip(jobs, parallel.ordered_map(arm_partition, jobs, min_items=2), strict=True):
        result.setdefault(view, {})[arm] = values
    return result


def arm_partition(item: tuple[str, str, list[np.ndarray]]) -> dict[str, Any]:
    """One worker owns both copies of each word for a single arm."""
    view, _, controls = item
    joint = view == "joint"
    n = design.SHOTS
    table = np.zeros((2, 2, 2), dtype=np.int64)
    expected = 0
    pairs: dict[str, list[list[list[int]]]] = {str(m): [[], []] for m in (5, 9)}
    for j in range(16):
        error = np.arange(256 if joint else 16) ^ (17 * j if joint else j)
        selector = (error & 4) != 0
        data = (error & 11) != 0
        comparator = (error & 64) != 0
        for copy in range(2):
            row = controls[2 * j + copy]
            require(
                row.shape == error.shape
                and row.dtype == np.int64
                and bool(np.all((0 <= row) & (row <= n)))
                and int(row.sum()) == n,
                "control histogram",
            )
            np.add.at(table, (selector.astype(int), data.astype(int), comparator.astype(int)), row)
            for m in (5, 9):
                first = (error & 1) != 0
                other = (error & (m - 1)) != 0
                pairs[str(m)][copy].append(
                    [int(row[first].sum()), int(row[other].sum()), int(row[first & other].sum())]
                )
            expected += int(row[selector].sum()) * int(row[comparator].sum())
    observed = int(table[1, :, 1].sum())
    return dict(
        counts=table.tolist(),
        parity={key: predict(rows, n) for key, rows in pairs.items()},
        selector=int(table[1].sum()),
        data=int(table[:, 1].sum()),
        **(
            dict(
                comparator=int(table[:, :, 1].sum()),
                both_selectors=observed,
                centered_numerator=n * observed - expected,
                denominator=n,
            )
            if joint
            else {}
        ),
    )


def predict(rows: list[list[list[int]]], n: int) -> dict[str, Any]:
    """Compare XOR counts across copies in units of 1/n of one error count."""
    observed = []
    product = []
    for copy in rows:
        observed.append([n * (a + b - 2 * both) for a, b, both in copy])
        product.append([n * (a + b) - 2 * a * b for a, b, _ in copy])

    def loss(training: int, model: list[list[int]]) -> int:
        return sum((x - y) ** 2 for x, y in zip(model[training], observed[1 - training], strict=True))

    return dict(
        margins_and_both=rows,
        denominator=n,
        observed_errors=sum(map(sum, observed)) // n,
        product_excess_numerator=sum(map(sum, product)) - sum(map(sum, observed)),
        pair_sse=loss(0, observed),
        product_sse=[loss(k, product) for k in (0, 1)],
    )
