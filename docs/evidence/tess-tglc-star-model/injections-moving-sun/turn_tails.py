"""Do the upright and the transposed orientations of the null tracks meet the same high tail?

    turn_tails.py

For the null tracks with a score of at least 3.5, the mean share of places that reach the score in the four upright and
in the four transposed orientations (best-member/eight/null.json), and how often simulated noise gives two such shares
that lie as far apart. One image holds few independent noise peaks that high, so the tracks are no independent draws.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[3] / "gororoba_quantum")]
import noise_rank as nr  # noqa: E402

import parallel  # noqa: E402

SEED = 41619
HIGH = 3.5
FIRST, IMAGES = 60, 1500  # the first images set the threshold


def fields(item: tuple[str, tuple[int, int], int]) -> list[np.ndarray]:
    """The best of the group at every place of one simulated image, for the eight orientations. Each image has a
    generator of its own."""
    chip, group, i = item
    rng, shape, edge, out = np.random.default_rng([SEED, *chip.encode(), i]), nr.CHIPS[chip], 30, []
    for k in range(8):
        size = tuple(n + 2 * edge for n in shape["upright" if k < 4 else "transposed"])
        noise = ndimage.maximum_filter(ndimage.gaussian_filter(rng.standard_normal(size), 1.13), 3)
        best = ndimage.maximum_filter(noise, group if k < 4 else group[::-1])
        out.append(best[edge:-edge, edge:-edge])
    return out


def over(item: tuple[str, tuple[int, int], int, tuple[float, ...]]) -> list[list[float]]:
    """The share of places over each threshold in each orientation of one image."""
    best = fields(item[:3])
    return [[float((x >= threshold).mean()) for x in best] for threshold in item[3]]


def shares(chip: str, group: tuple[int, int], levels: tuple[float, ...]) -> np.ndarray:
    """(levels, images, orientations): shares over the threshold that the first images put at each level."""
    first = parallel.ordered_map(fields, [(chip, group, i) for i in range(FIRST)], min_items=2)
    upright = np.concatenate([x.ravel() for row in first for x in row[:4]])
    thresholds = tuple(float(np.quantile(upright, 1 - level)) for level in levels)
    items = [(chip, group, i, thresholds) for i in range(FIRST, FIRST + IMAGES)]
    return np.array(parallel.ordered_map(over, items, min_items=2)).transpose(1, 0, 2)


def main() -> None:
    rows = json.loads((HERE / "best-member/eight/null.json").read_text())["rows"]
    cut = float(json.loads((HERE / "best-member/noise-rank.json").read_text())["cut"])
    for chip, group in (("73-1-4", (5, 24)), ("73-1-3", (3, 10))):
        mine = [r for r in rows if r["key"] == chip and r["score"] is not None]
        x = np.array([r["by_turn"] for r in mine], dtype=float)
        halves = [x[:, part].sum(axis=1) for part in (slice(0, 4), slice(4, 8))]
        passes = [int(((1 + h[:, 0]) / (1 + h[:, 1]) <= cut).sum()) for h in halves]
        high = np.array([r["score"] >= HIGH for r in mine])
        up, across = (float(h[high, 0].sum() / h[high, 1].sum()) for h in halves)
        levels = (up, 0.01)
        simulated = shares(chip, group, levels)
        noise = simulated[0]
        gaps = np.log(np.maximum(noise[:, :4].mean(1), 1e-5) / np.maximum(noise[:, 4:].mean(1), 1e-5))
        chance = float((abs(gaps - np.median(gaps)) >= abs(np.log(up / across))).mean())
        print(chip, "median places", np.median(x[..., 1], axis=0).tolist())
        print(f"  {high.sum()} tracks of {HIGH} or more: upright {100 * up:.2f}, transposed {100 * across:.2f} percent")
        for level, x_noise in zip(levels, simulated, strict=True):
            spread = float(x_noise[:, 0].std() / x_noise[:, 0].mean())
            print(f"  share {100 * level:.2f} percent: one orientation varies between images by {spread:.2f} of it")
        print(f"  chance of such a gap in noise {chance:.2f}; passes by upright and transposed alone {passes}")


if __name__ == "__main__":
    main()
