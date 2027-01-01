"""How often the best-member rank passes on pure noise, by the size of the group of members.

    noise_rank.py [--check]

Each of 4,000 fields is white noise smoothed as the matched filter does (sigma 1.13 pixels), with the largest of 3 x 3
pixels kept. A group of members is a block of offsets. Its score at the center is ranked against its score at every
other place, once with all places and once without those where a member lies within 3 pixels of the best member, as
best_member_follow_up.py leaves them out. Writes noise-rank.json beside the records, or compares it.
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
FIELDS = 4000
SEED = 757
SIDE = (203, 203)
NEAR_PX = 3
GROUPS = ((1, 1), (11, 5), (41, 5), (41, 11))


def rank(seed: int) -> list[list[float]]:
    """For each group the p of the central place against all places, and against those that are not left out."""
    rng = np.random.default_rng([SEED, seed])
    wide = tuple(n + 60 for n in SIDE)
    field = ndimage.maximum_filter(ndimage.gaussian_filter(rng.standard_normal(wide), 1.13), 3)
    row: list[list[float]] = []
    for height, width in GROUPS:
        best = ndimage.maximum_filter(field, (height, width))[30:-30, 30:-30]
        cy, cx = SIDE[0] // 2, SIDE[1] // 2
        h, w = height // 2, width // 2
        own = field[30 + cy - h : 30 + cy + h + 1, 30 + cx - w : 30 + cx + w + 1]
        ky, kx = np.unravel_index(int(np.argmax(own)), own.shape)
        y, x = np.ogrid[: SIDE[0], : SIDE[1]]
        out = (abs(y - cy - (ky - h)) <= h + NEAR_PX) & (abs(x - cx - (kx - w)) <= w + NEAR_PX)
        every = np.ones(SIDE, bool)
        every[cy, cx] = False
        ps = [(1 + int((best[keep] >= best[cy, cx]).sum())) / (1 + int(keep.sum())) for keep in (every, ~out & every)]
        row.append(ps)
    return row


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    a = parser.parse_args()
    p = np.array(list(ordered_map(rank, range(FIELDS))))
    rows: list[dict[str, Any]] = [
        {
            "group": list(g),
            "passes_all_places": int((p[:, i, 0] <= 0.01).sum()),
            "passes": int((p[:, i, 1] <= 0.01).sum()),
        }
        for i, g in enumerate(GROUPS)
    ]
    text = json.dumps({"fields": FIELDS, "rows": rows}, indent=1) + "\n"
    print(text, end="")
    if a.check:
        return int(OUT.read_text() != text)
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
