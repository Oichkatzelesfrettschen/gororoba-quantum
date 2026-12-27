"""The g images of each season alone: expected S, S at the r place, and the g place less the r place.

g_band.py EVIDENCE_DIR FRAMES_WORK
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, sys.argv[1])
import blind_s19_ccd4_astrometry as a

if __name__ == "__main__":
    w = Path(sys.argv[2])
    K = {"2021": (1.24, 1.33), "2022": (1.39, 1.53), "2023": (1.52, 1.28), "2024": (1.21, 1.44), "2025": (1.42, 1.42)}
    D = []
    for y in a.YEARS:
        rows = a.load_rows(w, y)
        corner, _ = a.track(np.array([float(r["btjd"]) for r in rows]))
        g = [r for r in rows if r["filtercode"] == "zg"]
        R = [r for r in rows if r["filtercode"] == "zr"]
        t, q, _, n = a.season_map(w, g, np.zeros((0, 2)), corner)
        tr, qr, _, nr = a.season_map(w, R, np.zeros((0, 2)), corner)
        s = np.where(q > 0, t / np.sqrt(np.maximum(q, 1e-30)), -9)
        H = a.HALF
        sr, x, yy, _ = a.peak(tr, qr, (0.0, 0.0))
        at = s[H + round(yy), H + round(x)]
        null = [a.peak(t, q, c)[0] for c in a.seasons.shifts() if c.any()]
        sg, gx, gy, _ = a.peak(t, q, (0.0, 0.0))
        k = K[y]
        d = (gx - x, gy - yy)
        e = [np.hypot(k[i] / sg, k[i] / sr) for i in (0, 1)]
        print(
            y,
            "g images",
            n,
            "expected S in g",
            np.round(a.expected(g), 2),
            f"g at the r place {at:.2f}",
            f"g peak {sg:.2f}",
            f"g null max {max(null):.2f} median {np.median(null):.2f}",
            f"g-r east north in errors {d[0] / e[0]:.1f} {d[1] / e[1]:.1f}",
        )
        if sg > max(null):
            D.append((d[0], e[0], d[1], e[1]))
    D.append((-0.48, 1.4 / 5.57, -0.12, 1.4 / 5.57))
    D = np.array(D)
    for i, n in ((0, "east"), (2, "north")):
        ww = 1 / D[:, i + 1] ** 2
        print(
            "g minus r",
            n,
            f"detected seasons and PO175: {(D[:, i] * ww).sum() / ww.sum():.2f} +- {ww.sum() ** -0.5:.2f}",
        )
