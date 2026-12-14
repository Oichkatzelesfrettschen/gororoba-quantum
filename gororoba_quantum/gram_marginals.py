"""Compute per-bit error changes with double flips included."""

from fractions import Fraction
from typing import Any

import numpy as np

import gram_context as context
import gram_retention
import parallel
from gram_contrasts import interval
from gram_decoder import require


def arm_rates(item: tuple[str, dict[str, Any]]) -> dict[str, Any]:
    arm, measured = item
    n = context.SHOTS
    words = np.arange(16)
    flips = ((words[:, None, None] ^ words[None, :, None]) >> np.arange(4)) & 1
    prefix = "joint" if arm == "paired" else arm
    counts = []
    for pulse in ("",) if arm in ("read", "reference") else ("", "xx_"):
        replicas = [measured[prefix + "_" + pulse + gram_retention.preparation(j)] for j in range(16)]
        require(all(len(r) == 1 for r in replicas), "single replica")
        rows = np.array([r[0] for r in replicas])
        require(
            rows.shape == (16, 16 if arm in ("target", "reference") else 256)
            and bool(np.all((0 <= rows) & (rows <= 1))),
            "shape or range",
        )
        exact = np.rint(rows * n).astype(np.int64)
        require(
            bool(
                np.allclose(exact / n, rows, rtol=0, atol=0.000000501)
                and np.all(exact >= 0)
                and np.all(exact.sum(axis=1) == n)
            ),
            "count grid",
        )
        if arm in ("read", "joint", "paired"):
            exact = exact.reshape(16, 16, 16).sum(axis=2 if arm == "paired" else 1)
        counts.append(np.einsum("ij,ijk->ik", exact, flips))
    if len(counts) == 1:
        return dict(baseline=counts[0].sum(axis=0).tolist())
    base, extra = counts
    difference = extra - base
    # Each of 32 signed bit scores has weight 1/32, since error = (1 - sign)/2.
    return dict(
        baseline=base.sum(axis=0).tolist(),
        xx=extra.sum(axis=0).tolist(),
        selector_by_input=difference[:, 2].tolist(),
        effects=[interval(int(value), 16 * n, Fraction(1, 32), n, Fraction(7)) for value in difference.sum(axis=0)],
    )


def rates(measured: dict[str, Any]) -> dict[str, Any]:
    """Count each flipped bit once even when multiple flips preserve a product."""
    arms = ("target", "joint", "paired", "read", "reference")
    results = parallel.ordered_map(arm_rates, [(arm, measured) for arm in arms], min_items=2)
    return dict(zip(arms, results, strict=True))
