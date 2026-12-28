"""Widths of the null cells' stacked stamps against a point source.

width_of_noise.py EVIDENCE_DIR ZTF_WORK BINNED
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, sys.argv[1])
import blind_s19_ccd3_ztf_stack as z

if __name__ == "__main__":
    w = Path(sys.argv[2])
    for f, point in (("ccd4", None), ("far", 1.49), ("far7", 1.48)):
        geo = z.Geometry(f, w, Path(sys.argv[3]))
        d = np.load(w / f"{f}-maps.npz")
        s = {k: d[k] for k in d.files}
        c = z.read_cells(w / f"{f}-cells.tsv")
        home = c.pop((0.0, 0.0))
        W = []
        H = []
        for _, t in c.values():
            parts, st = z.along(geo, t, s)
            W.append(z.gaussian_width(st))
            H.append(min(parts))
        widths = np.array(W)
        hw = z.gaussian_width(z.along(geo, home[1], s)[1])
        p = point or hw / 1.08
        r = widths / p
        print(
            f,
            "home ratio",
            round(hw / p, 2),
            "null ratio quartiles",
            np.quantile(r, [0.1, 0.25, 0.5, 0.75, 0.9]).round(2),
            "share within 25 percent",
            round(float((abs(r - 1) <= 0.25).mean()), 2),
            "both halves at 2.5",
            round(float((np.array(H) >= 2.5).mean()), 2),
        )
