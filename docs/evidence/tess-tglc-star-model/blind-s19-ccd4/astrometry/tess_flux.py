"""TESS flux of the core 0,7 body on the search's tracks and on its real orbit.

tess_flux.py EVIDENCE_DIR BINNED STAGE2 ORBITS
"""

import gzip
import io
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, sys.argv[1])
import blind_s19_ccd4_astrometry as a
import blind_search_ccd as b
from astropy.io import fits

B, OUT, OR = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
if __name__ == "__main__":
    if hasattr(b, "set_ccd"):
        b.set_ccd(4)
    p = b.prepare_core(B, OUT, "forward", 0, 7, "stage3", "V4")
    X, Y = 117, 1901
    rec = json.loads((B / "bins.json").read_text())
    c0, r0 = rec["columns"][0], rec["rows"][0]
    x, y = X - p.column0 + p.window[2], Y - p.row0 + p.window[0]
    H, W = p.f.shape[1:]
    T = np.arange(len(p.times))

    def read(px, py):
        ok = (
            (px >= 0)
            & (px < W)
            & (py >= 0)
            & (py < H)
            & np.isfinite(p.f[T, np.clip(py, 0, H - 1), np.clip(px, 0, W - 1)])
        )
        f = np.nan_to_num(p.f[T, np.clip(py, 0, H - 1), np.clip(px, 0, W - 1)]) * ok
        w = np.nan_to_num(p.w[T, np.clip(py, 0, H - 1), np.clip(px, 0, W - 1)]) * ok
        u = np.nan_to_num(p.u[T, np.clip(py, 0, H - 1), np.clip(px, 0, W - 1)]) * ok
        return f.sum() / w.sum(), w.sum(), f.sum() / np.sqrt(w.sum()), u.sum()

    by: dict[float, tuple[float, float, float, float]] = {}
    for d, _, s in p.trials:
        r = read(x + s[:, 0], y + s[:, 1])
        k = round(d, 3)
        if k not in by or r[2] > by[k][2]:
            by[k] = r
    print("best trial at the recorded place, by distance: delta flux weight S")
    for k, r in by.items():
        print(k, "{:.3e} {:.3e} {:.2f}".format(*r[:3]))
    frame = b.frame_wcs(fits.Header.fromstring((B / "wcs.txt").read_text()))
    from astropy.coordinates import get_body_barycentric
    from astropy.time import Time

    tess = (
        b.s19.tess_positions(OUT, b.SECTOR, p.times)
        + get_body_barycentric("sun", Time(p.times + 2457000.0, format="jd", scale="tdb")).xyz.to_value("au").T
    )
    states = np.loadtxt(io.StringIO(gzip.decompress(OR.read_bytes()).decode()), skiprows=1)
    n = a.sky(np.median(states, 0), p.times, tess)
    ra = np.degrees(np.arctan2(n[:, 1], n[:, 0])) % 360
    de = np.degrees(np.arcsin(n[:, 2] / np.linalg.norm(n, axis=1)))
    q = frame.all_world2pix(np.stack([ra, de], 1), 0)
    # frame pixel -> raw column,row as in prepare_core: slice start + c0 - 1
    px = q[:, 0] + 1 - p.column0 + p.window[2]
    py = q[:, 1] + 1 - p.row0 + p.window[0]
    m = len(T) // 2
    print("real orbit at mid sector, raw", px[m] - p.window[2] + p.column0, py[m] - p.window[0] + p.row0)
    print("real orbit, whole-pixel offsets: dx dy flux S")
    best = []
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            r = read(np.rint(px).astype(int) + dx, np.rint(py).astype(int) + dy)
            best.append((r[2], dx, dy, r[0]))
    for s, dx, dy, f in sorted(best, reverse=True)[:5]:
        print(dx, dy, f"{f:.3e} {s:.2f}")
    r = read(np.rint(px).astype(int), np.rint(py).astype(int))
    print("no offset flux {:.3e} weight {:.3e} S {:.2f}".format(*r[:3]))
