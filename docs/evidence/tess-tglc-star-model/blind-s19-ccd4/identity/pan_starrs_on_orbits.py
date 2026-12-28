"""Weights of the three-season orbits by the Pan-STARRS1 sum on their own tracks, no free offset; arc 2010 to 2021."""

import sys

sys.path.insert(0, sys.argv[1])
import gzip
import io
import math
from pathlib import Path

import blind_s19_ccd4_ps1_stack as q
import blind_s19_ccd4_seasons as z
import numpy as np
import po175_ps1_stack as p

import parallel


def main():
    w = Path(sys.argv[2])
    rows = [{**r, "placed": "1"} for r in p.load_rows(w, "ccd4")]
    states = np.loadtxt(io.StringIO(gzip.decompress(q.ORBITS.read_bytes()).decode()), skiprows=1)
    q.load_orbits = lambda: states
    maps = parallel.ordered_map(p.exposure_maps, [(w / "cutouts", r, []) for r in rows], min_items=2)
    best = {}
    for i, m in enumerate(maps):
        k = (rows[i]["mjd"], rows[i]["filter"])
        if m is not None and (k not in best or m[1].sum() > maps[best[k]][1].sum()):
            best[k] = i
    held = sorted(best.values())
    rows = [rows[i] for i in held]
    maps = [maps[i] for i in held]
    off, _ = q.trials(rows)
    half = maps[0][0].shape[0] // 2
    a = np.zeros(len(states))
    b = a.copy()
    for i, m in enumerate(maps):
        at = np.round(off[:, i] / p.STEP).astype(int) + half
        ok = ((at >= 0) & (at < m[0].shape[0])).all(1)
        at = np.clip(at, 0, m[0].shape[0] - 1)
        a += m[0][at[:, 1], at[:, 0]] * ok
        b += m[1][at[:, 1], at[:, 0]] * ok
    s = np.where(b > 0, a / np.sqrt(np.where(b > 0, b, 1)), 0)
    L = np.maximum(s, 0) ** 2 / 2 / 1.3**2
    g = np.exp(L - L.max())
    g /= g.sum()
    neff = 1 / (g**2).sum()
    print(
        "orbits",
        len(states),
        "largest S",
        round(s.max(), 2),
        "median S",
        round(float(np.median(s)), 2),
        "effective orbits",
        round(neff, 1),
    )
    r, v = states[:, :3], states[:, 3:]
    R = np.linalg.norm(r, axis=1)
    ax = 1 / (2 / R - (v**2).sum(1) / z.GM)
    h = np.cross(r, v)
    e = np.linalg.norm(np.cross(v, h) / z.GM - r / R[:, None], axis=1)
    for n, x in (("a", ax), ("e", e), ("q", ax * (1 - e))):
        m = (g * x).sum()
        print(
            n,
            "before",
            round(x.mean(), 5),
            "+-",
            round(x.std(), 5),
            "after",
            round(m, 5),
            "+-",
            round(math.sqrt((g * (x - m) ** 2).sum()), 5),
        )


if __name__ == "__main__":
    main()
