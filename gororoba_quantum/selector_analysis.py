"""Propagate simultaneous binomial intervals through selector contrasts."""

from datetime import datetime
from typing import Any

import numpy as np
from scipy.special import betaincinv

import selector_response as d
from gram_decoder import require


def difference(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    return left - right[::-1]


def analyze(hist: dict[str, np.ndarray]) -> dict[str, Any]:
    require(set(hist) == {d.name(c) for c in d.CELLS}, "cell roster")
    rows = np.stack([hist[d.name(c)] for c in d.CELLS])
    n = d.SHOTS
    require(
        rows.shape == (d.SIZE, 8)
        and rows.dtype.kind == "i"
        and bool(np.all((rows >= 0) & (rows <= n)) and np.all(rows.sum(axis=1) == n)),
        "counts",
    )
    masks = np.arange(8) ^ np.array([c[2] for c in d.CELLS])[:, None]
    counts = np.stack([(rows * ((masks & m) == m)).sum(axis=1) for m in (1, 2, 4, 3, 5)], axis=1)
    # Two tails, two jobs, five indicators per circuit.
    tail = 0.05 / (4 * counts.size)
    lower = np.where(counts == 0, 0, betaincinv(np.maximum(counts, 1), n - counts + 1, tail))
    upper = np.where(counts == n, 1, betaincinv(counts + 1, np.maximum(n - counts, 1), 1 - tail))
    bands = np.stack([lower, counts / n, upper], axis=-1)
    require(bool(np.isfinite(bands).all()), "finite intervals")
    cells = dict(zip(d.CELLS, bands, strict=True))
    effects: dict[str, np.ndarray] = {}
    covariance = {}
    for cell, rates in cells.items():
        if cell[3] == "z":
            covariance[d.name(cell)] = (rates[3:] - (rates[0] * rates[1:3])[:, ::-1]).tolist()

    def error(arm: str, k: int, words: range = range(8), basis: str = "z") -> np.ndarray:
        return np.mean([cells[arm, k, w, basis][0] for w in words], axis=0)

    def signed(arm: str, k: int) -> np.ndarray:
        return 2 * error(arm, k, range(2), "y") - 1

    for k in d.LENGTHS:
        for arm in d.DRIVES:
            effects[f"{arm}_idle_{k}"] = difference(error(arm, k), error("idle", k))
            effects[f"quadrature_{arm}_{k}"] = difference(signed(arm, k), signed("idle", 0))
        effects[f"phase_{k}"] = difference(error("same", k), error("reverse", k))
        effects[f"idle_y_{k}"] = difference(signed("idle", k), signed("idle", 0))
        for arm in d.DRIVES:
            effects[f"matched_y_{arm}_{k}"] = difference(signed(arm, k), signed("idle", k))
            for index in (1, 2):

                def spectator(exposure: str, wire: int = index, length: int = k) -> np.ndarray:
                    return np.mean([cells[exposure, length, w, "z"][wire] for w in range(8)], axis=0)

                effects[f"marginal_{index}_{arm}_{k}"] = difference(spectator(arm), spectator("idle"))
        effects[f"frame_{k}"] = difference(signed("frame", k), signed("idle", 0))
        effects[f"signed_phase_{k}"] = difference(signed("same", k), signed("reverse", k))
    for bit in (0, 1):
        words = range(bit, 8, 2)
        effects[f"loss_{bit}"] = difference(error("idle", 500, words), error("idle", 0, words))
    effects["relaxation"] = difference(effects["loss_1"], effects["loss_0"])
    for mask in (2, 4, 6):
        groups = [
            np.mean(
                [rates[0] for (a, k, w, b), rates in cells.items() if b == "z" and (w & mask).bit_count() % 2 == v],
                axis=0,
            )
            for v in (0, 1)
        ]
        effects[f"spectator_{mask}"] = difference(groups[1], groups[0])
    # Independent symmetric flips contract the matched Z visibility geometrically.
    unresolved = []
    for index in range(9):
        subset = range(index, index + 1) if index < 8 else range(8)
        suffix = f"_word_{index}" if index < 8 else ""
        visibility = {}
        for k in d.LENGTHS:
            reference = 1 - 2 * error("idle", k, subset)[::-1]
            driven = 1 - 2 * error("reverse", k, subset)[::-1]
            if min(reference[0], driven[0]) > 0:
                visibility[k] = driven / reference[::-1]
        for k in (4, 16):
            label = f"flip_residual_{k}{suffix}"
            if k in visibility and k // 4 in visibility:
                effects[label] = difference(visibility[k], visibility[k // 4] ** 4)
            else:
                unresolved.append(label)
    for arm, k in sorted({(a, length) for a, length, _, basis in d.CELLS if basis == "z"}):
        margins = np.stack([cells[arm, k, w, "z"][0] for w in range(8)])
        for mask in (2, 4, 6):
            odd = np.array([bool((w & mask).bit_count() % 2) for w in range(8)])
            effects[f"context_{arm}_{k}_{mask}"] = difference(margins[odd].mean(axis=0), margins[~odd].mean(axis=0))
    worst = min(int(hist[d.name(("idle", 0, w, "z"))][w]) for w in range(8))
    return dict(
        health="pass" if 10 * worst >= 9 * n else "void",
        minimum_assignment=worst,
        unresolved=unresolved,
        intervals={key: value.tolist() for key, value in effects.items()},
        covariance=covariance,
        counts={d.name(c): row.tolist() for c, row in zip(d.CELLS, counts, strict=True)},
    )


def compare(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    require(
        (a["family"], b["family"]) == d.FAMILIES and a["job"] != b["job"] and a["health"] == b["health"] == "pass",
        "block health",
    )
    stop = max(datetime.fromisoformat(t[1]) for t in a["timing"]["windows"].values())
    start = min(datetime.fromisoformat(t[0]) for t in b["timing"]["windows"].values())
    require(stop.utcoffset() is not None and start.utcoffset() is not None and stop <= start, "block overlap")
    return dict(
        gap_seconds=(start - stop).total_seconds(),
        same_calibration=a["calibration"] == b["calibration"],
        missing=sorted(a["intervals"].keys() ^ b["intervals"].keys()),
        covariance_change={
            key: (np.array(b["covariance"][key]) - np.array(a["covariance"][key])[:, ::-1]).tolist()
            for key in a["covariance"]
        },
        second_minus_first={
            key: difference(np.array(b["intervals"][key]), np.array(a["intervals"][key])).tolist()
            for key in sorted(a["intervals"].keys() & b["intervals"].keys())
        },
    )


def dependence(series: np.ndarray) -> dict[str, Any]:
    """Compare contiguous halves and disjoint pairs under the within-cell IID model."""
    bits = series & 1
    require(bits.shape == (d.SHOTS,), "shot order")
    half = d.SHOTS // 2
    delta = int(bits[:half].sum() - bits[half:].sum())
    # Disjoint pair products and the two marginal means each have range one.
    pairs = bits.reshape(half, 2)
    covariance = float(np.mean(pairs[:, 0] * pairs[:, 1]) - np.prod(pairs.mean(axis=0)))
    radius = float(np.sqrt(np.log(2 * 5 * d.SIZE * 2 / 0.01) / (2 * half)))
    return dict(
        half_difference=delta,
        disjoint_covariance=covariance,
        even_odd=int(bits[::2].sum() - bits[1::2].sum()),
        flag=bool(
            abs(int(bits[::2].sum() - bits[1::2].sum())) > 2 * half * radius
            or abs(delta) > 2 * half * radius
            or abs(covariance) > 3 * radius
        ),
    )
