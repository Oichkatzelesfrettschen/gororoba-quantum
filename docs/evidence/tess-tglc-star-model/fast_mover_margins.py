"""Cut-out margins a fast-mover search needs on one sector 19 camera 1 CCD: the largest column and row distance any
trial track of the velocity grid reaches from its core centre over the sector, per geocentric distance.

  fast_mover_margins.py BINNED OUT TSV [--full] DELTA_AU...

BINNED and OUT are the stage 2 binned field and output directories of blind_search_ccd.py (bins.json, time.npy, wcs.txt;
the TESS vectors under OUT/19). Each core of the 8 by 8 grid builds its tracks as search_core does: velocity_grid at the
core centre's direction, apparent_radec from TESS, track_pixels through the core's WCS slice, shifts from the core
centre. The pixel shift is close to linear in the velocity, so its extremes lie on the rim of the velocity disk; the
probe evaluates the velocities of at least RIM times the largest speed and the zero velocity, and --full evaluates every
velocity. A track from a core-edge pixel stays inside the cut-out when the margin is at least the largest shift, so
the margin is that shift rounded up to a multiple of 8 px. TSV receives one row per distance."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
import blind_search_ccd as b  # noqa: E402

import parallel  # noqa: E402

RIM = 0.97
STEP = 8


def _core_reach(item):
    """(largest |column shift|, largest |row shift|, tracks) of one core at one distance."""
    from astropy.io import fits

    binned, out, i, j, delta, full = item
    binned, out = Path(binned), Path(out)
    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    times = np.load(binned / "time.npy")
    frame = b.frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    t0 = 0.5 * (times[0] + times[-1])
    tess = b.s19.tess_positions(out, b.SECTOR, times)
    tess0 = b.s19.tess_positions(out, b.SECTOR, np.array([t0]))[0]
    cx0, cy0, sx0, sx1, sy0, sy1 = b.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    wcs = frame.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    centre = np.array([cx0 - sx0 + (b.CORE - 1) / 2, cy0 - sy0 + (b.CORE - 1) / 2])
    n0 = b._unit(*wcs.all_pix2world(centre[None, :], 0)[0])
    grid = np.asarray(list(b.velocity_grid(n0, delta, float(times[-1] - times[0]))))
    speed = np.linalg.norm(grid, axis=1)
    chosen = grid if full else grid[speed >= RIM * speed.max()]
    reach = np.zeros(2)
    for v in [*chosen, np.zeros(3)]:
        pix = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n0, delta, v))
        reach = np.maximum(reach, np.abs(pix - centre).max(axis=0))
    return float(reach[0]), float(reach[1]), len(chosen) + 1


def main(argv):
    args = list(argv)
    full = "--full" in args
    args = [a for a in args if a != "--full"]
    if len(args) < 4:
        raise SystemExit(__doc__)
    binned, out, tsv, deltas = args[0], args[1], Path(args[2]), [float(x) for x in args[3:]]
    cores = [(i, j) for j in range(8) for i in range(8)]
    items = [(binned, out, i, j, d, full) for d in deltas for i, j in cores]
    results = parallel.ordered_map(_core_reach, items)
    lines = [
        "delta_au\tvelocities\tmax_abs_dcol\tcore_of_dcol\tmax_abs_drow\tcore_of_drow\tmargin_columns\tmargin_rows"
    ]
    for k, delta in enumerate(deltas):
        block = results[k * len(cores) : (k + 1) * len(cores)]
        col = max(range(len(cores)), key=lambda n: block[n][0])
        row = max(range(len(cores)), key=lambda n: block[n][1])
        dcol, drow = block[col][0], block[row][1]
        lines.append(
            f"{delta:g}\t{'all' if full else 'rim'}\t{dcol:.1f}\t{cores[col][0]},{cores[col][1]}\t{drow:.1f}"
            f"\t{cores[row][0]},{cores[row][1]}\t{STEP * math.ceil(dcol / STEP)}\t{STEP * math.ceil(drow / STEP)}"
        )
    tsv.parent.mkdir(parents=True, exist_ok=True)
    tsv.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
