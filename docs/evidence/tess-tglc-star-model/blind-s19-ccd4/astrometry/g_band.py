"""The g images of each season alone: expected S, S at the r place, and the g place less the r place.

g_band.py EVIDENCE_DIR FRAMES_WORK
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, sys.argv[1])
import blind_s19_ccd4_astrometry as a

if __name__ == "__main__":
    w = Path(sys.argv[2])
    here = Path(__file__).resolve().parent
    K = {}
    with (here / "inject-cells.tsv").open() as f:
        cells = list(csv.DictReader(f, delimiter="\t"))
    for y in a.YEARS:
        mine = [r for r in cells if r["season"] == y]
        miss = np.array([[float(r["x"]) - float(r["body_x"]), float(r["y"]) - float(r["body_y"])] for r in mine])
        K[y] = np.sqrt((miss**2).mean(0)) * np.median([float(r["S"]) for r in mine])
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
    known = {}
    for line in (here / "known-body.txt").read_text().splitlines():
        if line[:2] in ("r:", "g:"):
            words = line.split()
            known[line[0]] = (
                float(words[words.index("S") + 1]),
                float(words[words.index("at") + 1]),
                float(words[words.index("at") + 2]),
            )
    one = np.mean(list(K.values())) * np.hypot(1 / known["g"][0], 1 / known["r"][0])
    D.append((known["g"][1] - known["r"][1], one, known["g"][2] - known["r"][2], one))
    table = np.array(D)
    for i, n in ((0, "east"), (2, "north")):
        ww = 1 / table[:, i + 1] ** 2
        print(
            "g minus r",
            n,
            f"detected seasons and PO175: {(table[:, i] * ww).sum() / ww.sum():.2f} +- {ww.sum() ** -0.5:.2f}",
        )
