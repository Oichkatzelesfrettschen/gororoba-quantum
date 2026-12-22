"""Segment consistency of stage 3 peaks: per-bin scores along a peak's trial track, summed in six segments.

Usage (from this directory, with the stage 2 scratch tree): python blind_s19_ccd_vet.py BINNED OUT INDEX, where INDEX
picks a row of PEAKS. Prints the track's robust score, the six segment scores, three per TESS orbit, and the verdict of
PREDICTIONS-blind-s19-ccd-stage3-vetting.md.
"""

import json
import sys
from pathlib import Path

import blind_search_ccd as b
import numpy as np
from astropy.io import fits

# (name, cube, core i, core j, column, row, distance in au, east and north velocity in au per day)
PEAKS = (
    ("candidate", "forward", 0, 7, 117, 1901, 33.0, 3.498489e-03, 1.345573e-04),
    ("VS2", "forward", 2, 2, 730, 712, 36.3, None, None),
    ("WD81", "forward", 1, 6, 431, 1735, 53.147, 3.250587e-03, 3.997041e-21),
    ("Chaos", "forward", 4, 0, 1220, 230, 48.315, -1.970053e-04, 3.940106e-04),
    ("null R3", "reverse", 1, 2, 305, 526, 30.0, -3.302769e-03, -2.813470e-03),
    ("null 0,7", "reverse", 0, 7, 291, 1966, 33.0, -3.633046e-03, -5.382290e-04),
)


def vet(binned, out, index):
    binned, out = Path(binned), Path(out)
    name, mode, i, j, col, row, delta, ve, vn = PEAKS[index]
    if ve is None:
        table = (out / f"search3-{mode}" / f"core-{i}-{j}.tsv").read_text().splitlines()[1:]
        hit = next(
            c for c in (line.split("\t") for line in table) if c[2] == "snr" and (int(c[4]), int(c[5])) == (col, row)
        )
        ve, vn = float(hit[7]), float(hit[8])
    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    cx0, cy0, sx0, sx1, sy0, sy1 = b.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    times = np.load(binned / "time.npy")
    cube = np.array(np.load(out / "mosaic.npy", mmap_mode="r")[:, sy0:sy1, sx0:sx1], dtype=np.float64)
    frame = b.frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    wcs = frame.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    centre = np.array([cx0 - sx0 + (b.CORE - 1) / 2, cy0 - sy0 + (b.CORE - 1) / 2])
    n0 = b._unit(*wcs.all_pix2world(centre[None, :], 0)[0])
    t0 = 0.5 * (times[0] + times[-1])
    core_raw = np.array([cx0 + c0 + (b.CORE - 1) / 2, cy0 + r0 + (b.CORE - 1) / 2])
    tile = min(b._tiles(out), key=lambda t: np.hypot(t["left"] + 69.5 - core_raw[0], t["bottom"] + 69.5 - core_raw[1]))
    grid = np.load(out / "grids.npy")[tile["k"]]
    tess = b.s19.tess_positions(out, b.SECTOR, times)
    tess0 = b.s19.tess_positions(out, b.SECTOR, np.array([t0]))[0]
    if mode == "reverse":
        times, cube = 2.0 * t0 - times[::-1], cube[::-1].copy()
        tess = b.s19.tess_positions(out, b.SECTOR, times)
    residual, variance = b.stage3_background(cube, times, b.BACKGROUND3)
    f, w = b.matched_filter(residual, variance, b.centre_kernel(grid))
    u = b.score_images(f, w)
    east, north = b.s19._tangent(n0)
    pix = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n0, delta, ve * east + vn * north))
    shifts = np.rint(pix - centre).astype(int)
    xs, ys = col - c0 - sx0 + shifts[:, 0], row - r0 - sy0 + shifts[:, 1]
    t = np.flatnonzero((xs >= 0) & (xs < u.shape[2]) & (ys >= 0) & (ys < u.shape[1]))
    uu, ww = np.nan_to_num(u[t, ys[t], xs[t]]), np.nan_to_num(w[t, ys[t], xs[t]])
    ok = ww > 0
    kappa = b.huber_kappa()
    split = int(np.argmax(np.diff(times))) + 1
    segments = []
    for lo, hi in ((0, split), (split, len(times))):
        edges = np.linspace(lo, hi, 4).round().astype(int)
        for a, c in zip(edges[:-1], edges[1:], strict=True):
            m = ok & (t >= a) & (t < c)
            segments.append(uu[m].sum() / np.sqrt(kappa * ww[m].sum()) if ww[m].sum() > 0 else np.nan)
    segments = np.array(segments)
    positive = np.clip(np.nan_to_num(segments), 0, None)
    share = positive.max() / positive.sum() if positive.sum() > 0 else np.nan
    count = int(np.sum(segments > 0))
    verdict = "consistent" if count >= 5 and share <= 0.40 else "not consistent"
    scores = " ".join(f"{s:+.2f}" for s in segments)
    robust = uu[ok].sum() / np.sqrt(kappa * ww[ok].sum())
    print(f"{name}\t{mode}\t{i},{j}\t{robust:.2f}\t{scores}\t{count}/6\t{share:.2f}\t{verdict}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    vet(sys.argv[1], sys.argv[2], int(sys.argv[3]))
