"""How wrong the search is about the motion of a faint body: bodies planted in the real images, by score.

Usage: faint_motion.py plant SECTOR BINNED STAGE2 WORK [CORES]
       faint_motion.py collect WORK
       faint_motion.py report [--check]

plant    16 bodies in each core of 256 px, searched as the forward pass of V4 was, one core after another; WORK keeps
         the peak tables. CORES is a list like 0,0;3,5; without it the 32 cores i, j with an even sum
collect  the peak nearest each body within CLOSE pixels and the error of its mean motion; faint-motion/SECTOR.tsv
report   the errors by score, and the links of the four known bodies and the leads under them

Bodies lie 64 px apart, at rest but for the view from TESS, at the distances and rows of factors of a Latin square; no
random number is drawn. The record is PREDICTIONS-faint-motion.md.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import blind_search_ccd as ccd  # noqa: E402
import sector_link_control as control  # noqa: E402

OUT = HERE / "faint-motion"
FACTORS = (0.55, 0.65, 0.75, 0.9)  # of 0.91 e/s
DISTANCES = (28.0, 45.0, 60.0, 80.0)  # the first inside the 30 au where the trials begin, as 2003 UP292 is
FIRST, STEP = 32, 64  # pixels of the first body in a core and between two
CLOSE = 2.0
NAMES = {"19": "ccd4", "45": "45"}

Site = tuple[int, int, float, float]


def sites_of(i: int, j: int, c0: int, r0: int) -> list[Site]:
    """Raw column and row at the middle time, factor and distance of the bodies of one core."""
    out = []
    for b in range(4):
        for a in range(4):
            factor, distance = FACTORS[(a + b + i) % 4], DISTANCES[(a + 2 * b + j) % 4]
            out.append((i * ccd.CORE + FIRST + STEP * a + c0, j * ccd.CORE + FIRST + STEP * b + r0, factor, distance))
    return out


def around(i: int, j: int, c0: int, r0: int) -> list[Site]:
    """The bodies of a core and of the cores beside it, whose light its margins hold."""
    near = [(p, q) for q in range(j - 1, j + 2) for p in range(i - 1, i + 2) if 0 <= p < 8 and 0 <= q < 8]
    return [s for p, q in near for s in sites_of(p, q, c0, r0)]


def plant(sector: str, binned: Path, stage2: Path, work: Path, cores: list[tuple[int, int]]) -> None:
    ccd.set_sector(sector)
    ccd.set_camera("1")
    ccd.set_ccd("4" if sector == "19" else "3")
    work.mkdir(parents=True, exist_ok=True)
    for name in ("mosaic.npy", "grids.npy", "tiles.json", "tiles", sector):
        if not (work / name).exists():
            (work / name).symlink_to((stage2 / name).resolve())
    for i, j in cores:
        if (ccd.search_folder(work, "grid7", "stage3", "V4") / f"core-{i}-{j}.tsv").exists():
            continue
        began = time.time()
        with mock.patch.object(ccd, "grid7_injections", lambda c0, r0, i=i, j=j: around(i, j, c0, r0)):
            ccd.search_cores(binned, work, ["grid7"], [(i, j)], "stage3", "V4", batch_wcs=True)
        print(f"{sector} core {i},{j}: {time.time() - began:.0f} s", flush=True)


def main(argv: list[str]) -> int:
    if argv[:1] == ["plant"] and len(argv) in (5, 6):
        every = [(i, j) for j in range(8) for i in range(8) if (i + j) % 2 == 0]
        cores = [(int(c.split(",")[0]), int(c.split(",")[1])) for c in argv[5].split(";")] if len(argv) == 6 else every
        plant(argv[1], *map(Path, argv[2:5]), cores)
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
