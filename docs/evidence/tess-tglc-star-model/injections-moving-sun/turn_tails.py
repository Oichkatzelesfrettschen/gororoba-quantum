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
sys.path.insert(0, str(HERE))
import noise_rank as nr  # noqa: E402

SEED = 41619
HIGH = 3.5
FIRST, IMAGES = 60, 1500  # the first images set the threshold


def shares(chip: str, group: tuple[int, int], share: float) -> np.ndarray:
    """For each simulated image the share of places over one threshold in each of the eight orientations."""
    rng, maps = np.random.default_rng([SEED, *chip.encode()]), []
    shape, edge, threshold = nr.CHIPS[chip], 30, 0.0
    out = []
    for i in range(FIRST + IMAGES):
        row = []
        for k in range(8):
            size = tuple(n + 2 * edge for n in shape["upright" if k < 4 else "transposed"])
            noise = ndimage.maximum_filter(ndimage.gaussian_filter(rng.standard_normal(size), 1.13), 3)
            best = ndimage.maximum_filter(noise, group if k < 4 else group[::-1])
            row.append(best[edge:-edge, edge:-edge])
        if i < FIRST:
            maps += [x.ravel() for x in row[:4]]
            threshold = float(np.quantile(np.concatenate(maps), 1 - share)) if i == FIRST - 1 else 0.0
        else:
            out.append([(x >= threshold).mean() for x in row])
    return np.array(out)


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
        noise = shares(chip, group, up)
        gaps = np.log(np.maximum(noise[:, :4].mean(1), 1e-5) / np.maximum(noise[:, 4:].mean(1), 1e-5))
        chance = float((abs(gaps - np.median(gaps)) >= abs(np.log(up / across))).mean())
        print(chip, "median places", np.median(x[..., 1], axis=0).tolist())
        print(f"  {high.sum()} tracks of {HIGH} or more: upright {100 * up:.2f}, transposed {100 * across:.2f} percent")
        for level, x_noise in ((up, noise), (0.01, shares(chip, group, 0.01))):
            spread = float(x_noise[:, 0].std() / x_noise[:, 0].mean())
            print(f"  share {100 * level:.2f} percent: one orientation varies between images by {spread:.2f} of it")
        print(f"  chance of such a gap in noise {chance:.2f}; passes by upright and transposed alone {passes}")


if __name__ == "__main__":
    main()
