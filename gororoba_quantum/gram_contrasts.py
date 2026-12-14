"""Direct contrast bounds and the parity error budget on a retained Gram acquisition."""

from fractions import Fraction
from math import isqrt
from typing import Any

import numpy as np

import gram_retention as retention
from gram_decoder import require


def interval(total: int, scale: int, norm2: Fraction, shots: int, log_tail: Fraction) -> dict[str, int]:
    """Round the Hoeffding radius upward in numerator units for a weighted sum of signed means."""
    require(scale > 0 and shots > 0 and norm2 > 0 and log_tail > 0, "exposure")
    square = 2 * norm2 * log_tail * scale**2 / shots
    radius = isqrt(int(square))
    radius += int(radius**2 < square)
    return dict(total=total, denominator=scale, radius=radius, lower=total - radius, upper=total + radius)


def error_cells(response: np.ndarray, shots: int) -> np.ndarray:
    """Count clean, data-only, selector-only and double errors on the observed mask."""
    require(response.shape == (16, 16) and response.dtype.kind == "i" and 0 < shots < 2**48, "matrix")
    require(bool(np.all((response >= 0) & (response <= shots)) and np.all(response.sum(axis=1) == shots)), "row")
    words = np.arange(16)
    error = (words[:, None] ^ words) & 5
    counts = np.stack([(response * (error == mask)).sum(axis=1) for mask in (0, 1, 4, 5)], axis=1)
    return np.stack([counts[words & 4 == bit].sum(axis=0) for bit in (0, 4)])


def split(response: np.ndarray, shots: int) -> dict[str, Any]:
    cells = error_cells(response, shots)
    _, data, selector, both = map(int, cells[0] - cells[1])
    # Selector-one minus selector-zero for the product. The exclusive error terms use zero minus one.
    effects = dict(product=2 * (selector + data), selector_only=2 * selector, data_only=2 * data, double=2 * both)
    return dict(
        cells=cells.tolist(),
        effects={key: interval(value, 8 * shots, Fraction(1, 4), shots, Fraction(9)) for key, value in effects.items()},
    )


def analyze(samples: dict[str, np.ndarray]) -> dict[str, Any]:
    report = retention.evaluate(samples)
    require(report["status"] != "void", "endpoint health")
    n = retention.SHOTS
    scale = n * retention.WIDTH
    p, m = report["delta_totals"]
    direct = {
        key: interval(x, scale, Fraction(k), n, Fraction(11, 2))
        for key, x, k in (("negative_i", m, 2), ("positive_i", p, 2), ("interaction", m - p, 4))
    }
    direct["anchor"] = interval(report["packed_minus_isolated"], n, Fraction(2), n, Fraction(11, 2))
    return dict(
        selector_lag=[
            [adjacency(samples[retention.preparation(j)][i], j) for j in range(16)] for i in range(retention.WIDTH)
        ],
        registered=report["status"],
        direct=direct,
        sites=[split(np.asarray(site["response"], dtype=np.int64), n) for site in report["sites"]],
    )


def adjacency(words: np.ndarray, prepared: int) -> dict[str, int]:
    """Retain enough counts for the lag-one Pearson coefficient without rounding."""
    error = ((words ^ prepared) >> 2) & 1
    pairs = np.bincount(2 * error[:-1] + error[1:], minlength=4)
    a, b, c, d = map(int, pairs)
    return dict(
        errors=int(error.sum()),
        adjacent=d,
        numerator=a * d - b * c,
        denominator_squared=(a + b) * (a + c) * (b + d) * (c + d),
    )
