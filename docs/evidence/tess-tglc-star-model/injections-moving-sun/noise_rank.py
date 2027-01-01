"""How often the best-member rank passes on pure noise, by the size of the group, for two nulls.

    noise_rank.py [--check]

Each of 40,000 trials a chip draws eight fields of white noise smoothed as the matched filter does (sigma 1.13 pixels)
and keeps the largest of 3 x 3 pixels. A group of members is a block of offsets, and the four transposed orientations
turn the block. Its score at the center of the first field is ranked in two ways:

- passes_one, as best_member_follow_up.py ranks: against the other places of that field, less those where a member lies
  within 3 pixels of the best member;
- passes_eight, as best_member_eight.py ranks: against those and every place of the other seven fields, since a turned
  group meets other noise.

CHIPS holds, for each chip, the rows and columns of places in an upright and in a transposed orientation, so that
their products add up to the median count of places on the images, and the sizes of the groups near the null tracks,
from a small one to the largest. On chip 4 the second and fourth upright orientations have fewer places than the first
(29,054 for 33,642) and the transposed ones more than is drawn here (22,400 for 20,003); the sum agrees. cut_eight is
the largest cut, at most 0.01, that at most 1 percent of the trials pass; the smallest is the cut of the follow-up.
Writes noise-rank.json beside the records, or compares it.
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
TRIALS = 40000
SEED = 60817
NEAR_PX = 3
CHIPS: dict[str, dict[str, Any]] = {
    "73-1-4": {"upright": (139, 241), "transposed": (83, 241), "groups": ((1, 3), (5, 24), (9, 41), (10, 54))},
    "73-1-3": {"upright": (141, 139), "transposed": (131, 139), "groups": ((1, 3), (3, 10), (5, 15))},
}


def rank(item: tuple[int, int]) -> list[list[float]]:
    """For each group of a chip the p of the central place against its own field, and against all eight."""
    chip, index = item
    shape = list(CHIPS.values())[chip]
    rng = np.random.default_rng([SEED, chip, index])
    edge = 30
    fields = []
    for k in range(8):
        size = tuple(n + 2 * edge for n in shape["upright" if k < 4 else "transposed"])
        fields.append(ndimage.maximum_filter(ndimage.gaussian_filter(rng.standard_normal(size), 1.13), 3))
    rows, columns = shape["upright"]
    cy, cx = rows // 2, columns // 2
    y, x = np.ogrid[:rows, :columns]
    row: list[list[float]] = []
    for height, width in shape["groups"]:
        blocks = [(height, width)] * 4 + [(width, height)] * 4
        best = [
            ndimage.maximum_filter(f, block)[edge:-edge, edge:-edge] for f, block in zip(fields, blocks, strict=True)
        ]
        # An even side puts the extra offset of scipy's window before the center.
        y0, x0 = height // 2, width // 2
        own = fields[0][edge + cy - y0 : edge + cy - y0 + height, edge + cx - x0 : edge + cx - x0 + width]
        ky, kx = np.unravel_index(int(np.argmax(own)), own.shape)
        dy, dx = y - cy, x - cx
        meets = (
            (dy >= ky - height + 1 - NEAR_PX)
            & (dy <= ky + NEAR_PX)
            & (dx >= kx - width + 1 - NEAR_PX)
            & (dx <= kx + NEAR_PX)
        )
        score = best[0][cy, cx]
        if score != own.max():
            raise RuntimeError("the window of the filter is not the block of the group")
        above, places = int((best[0][~meets] >= score).sum()), int((~meets).sum())
        more = sum(int((b >= score).sum()) for b in best[1:])
        row.append([(1 + above) / (1 + places), (1 + above + more) / (1 + places + sum(b.size for b in best[1:]))])
    return row


def cut(p: np.ndarray) -> float:
    """The largest cut, in steps of 0.0001 up to 0.01, that at most 1 percent of P pass."""
    return next((c / 10000 for c in range(100, 0, -1) if (p <= c / 10000).sum() <= 0.01 * len(p)), 0.0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    a = parser.parse_args()
    rows: list[dict[str, Any]] = []
    for chip, (key, shape) in enumerate(CHIPS.items()):
        p = np.array(list(ordered_map(rank, [(chip, i) for i in range(TRIALS)])))
        rows += [
            {
                "chip": key,
                "group": list(g),
                "passes_one": int((p[:, i, 0] <= 0.01).sum()),
                "passes_eight": int((p[:, i, 1] <= 0.01).sum()),
                "cut_eight": cut(p[:, i, 1]),
            }
            for i, g in enumerate(shape["groups"])
        ]
    text = json.dumps({"trials": TRIALS, "cut": min(r["cut_eight"] for r in rows), "rows": rows}, indent=1) + "\n"
    print(text, end="")
    if a.check:
        return int(OUT.read_text() != text)
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
