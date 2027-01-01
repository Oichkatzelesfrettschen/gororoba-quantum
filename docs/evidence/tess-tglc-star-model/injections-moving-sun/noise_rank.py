"""How often the best-member rank passes on pure noise, by the size of the group, for two nulls.

    noise_rank.py [--check]

Each of 20,000 trials draws eight fields of white noise smoothed as the matched filter does (sigma 1.13 pixels) and
keeps the largest of 3 x 3 pixels. A group of members is a block of offsets. Its score at the center of the first field
is ranked in two ways:

- passes_one, as best_member_follow_up.py ranks: against the other places of that field, less those where a member lies
  within 3 pixels of the best member;
- passes_eight, as best_member_eight.py ranks: against those and every place of the other seven fields, since a turned
  group meets other noise.

cut_eight is the largest cut, at most 0.01, that at most 1 percent of the trials pass; the smallest over the groups is
the cut of the follow-up. Writes noise-rank.json beside the records, or compares it.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

OUT = HERE / "best-member/noise-rank.json"
TRIALS = 20000
ORIENTATIONS = 8
SEED = 60817
SIDE = (203, 203)
NEAR_PX = 3
GROUPS = ((1, 1), (11, 5), (41, 5), (41, 11))


def rank(index: int) -> list[list[float]]:
    """For each group the p of the central place against its own field, and against all eight."""
    rng = np.random.default_rng([SEED, index])
    wide = tuple(n + 60 for n in SIDE)
    fields = [
        ndimage.maximum_filter(ndimage.gaussian_filter(rng.standard_normal(wide), 1.13), 3) for _ in range(ORIENTATIONS)
    ]
    cy, cx = SIDE[0] // 2, SIDE[1] // 2
    y, x = np.ogrid[: SIDE[0], : SIDE[1]]
    row: list[list[float]] = []
    for height, width in GROUPS:
        best = [ndimage.maximum_filter(f, (height, width))[30:-30, 30:-30] for f in fields]
        h, w = height // 2, width // 2
        own = fields[0][30 + cy - h : 30 + cy + h + 1, 30 + cx - w : 30 + cx + w + 1]
        ky, kx = np.unravel_index(int(np.argmax(own)), own.shape)
        kept = (abs(y - cy - (ky - h)) > h + NEAR_PX) | (abs(x - cx - (kx - w)) > w + NEAR_PX)
        score = best[0][cy, cx]
        above, places = int((best[0][kept] >= score).sum()), int(kept.sum())
        more = sum(int((b >= score).sum()) for b in best[1:])
        row.append([(1 + above) / (1 + places), (1 + above + more) / (1 + places + 7 * SIDE[0] * SIDE[1])])
    return row


def cut(p: np.ndarray) -> float:
    """The largest cut, in steps of 0.0001 up to 0.01, that at most 1 percent of P pass."""
    return next((c / 10000 for c in range(100, 0, -1) if (p <= c / 10000).sum() <= 0.01 * len(p)), 0.0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    a = parser.parse_args()
    p = np.array(list(ordered_map(rank, range(TRIALS))))
    rows: list[dict[str, Any]] = [
        {
            "group": list(g),
            "passes_one": int((p[:, i, 0] <= 0.01).sum()),
            "passes_eight": int((p[:, i, 1] <= 0.01).sum()),
            "cut_eight": cut(p[:, i, 1]),
        }
        for i, g in enumerate(GROUPS)
    ]
    text = json.dumps({"trials": TRIALS, "cut": min(r["cut_eight"] for r in rows), "rows": rows}, indent=1) + "\n"
    print(text, end="")
    if a.check:
        return int(OUT.read_text() != text)
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
