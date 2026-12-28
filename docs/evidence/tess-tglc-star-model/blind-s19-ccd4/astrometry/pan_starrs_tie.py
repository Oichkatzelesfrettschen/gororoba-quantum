"""Where the orbits that Pan-STARRS1 also allows put the CCD 4 body from 2021 to 2025, against the ZTF track.

    pan_starrs_tie.py CUTOUTS_WORK FRAMES_WORK

The three-season sample has 3.4 effective orbits on the Pan-STARRS1 track, too few to weigh. Its two widest directions
in state space carry a grid here; each orbit's weight is the sample's own density times exp(S^2 / 2 spread^2) of
the Pan-STARRS1 images on its track, the planets' pull included and no free offset allowed.
"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import blind_s19_ccd4_astrometry as a  # noqa: E402
import blind_s19_ccd4_ps1_stack as q  # noqa: E402

p, parallel, SPREAD = q.ps1, a.parallel, 1.28


def track(task):
    return a.sky(*task)


def tracks(states, times, site=None):
    site = a.seasons.observer(times) if site is None else site
    return np.array(parallel.ordered_map(track, [(s, times, site) for s in states], min_items=64))


def main(cutouts, frames):
    sample = a.sample()
    middle, scale = np.median(sample, 0), sample.std(0)
    _, size, axes = np.linalg.svd((sample - middle) / scale, full_matrices=False)
    size = size / math.sqrt(len(sample))
    t1, t2 = (m.ravel() for m in np.meshgrid(np.arange(-4, 4.001, 0.02), np.arange(-3, 3.01, 0.1), indexing="ij"))
    states = middle + (t1[:, None] * size[0] * axes[0] + t2[:, None] * size[1] * axes[1]) * scale
    rows = [{**r, "placed": "1"} for r in p.load_rows(cutouts, "ccd4")]
    maps = parallel.ordered_map(p.exposure_maps, [(cutouts / "cutouts", r, []) for r in rows], min_items=2)
    best: dict[tuple[str, str], int] = {}
    for i, m in enumerate(maps):
        key = (rows[i]["mjd"], rows[i]["filter"])
        if m is not None and (key not in best or m[1].sum() > maps[best[key]][1].sum()):
            best[key] = i
    held = sorted(best.values())
    rows, maps = [rows[i] for i in held], [maps[i] for i in held]
    q.load_orbits = lambda: states

    def directions(mjd):
        times = np.asarray(mjd, float) + 2400000.5 - 2457000.0
        return tracks(states, times, q.haleakala(times))

    q.directions = directions
    offsets, _ = q.trials(rows)
    offsets = offsets[: len(states) * (len(offsets) // len(states))]
    top, weight = np.zeros(len(offsets)), np.zeros(len(offsets))
    half = maps[0][0].shape[0] // 2
    for i, m in enumerate(maps):
        at = np.round(offsets[:, i] / p.STEP).astype(int) + half
        good = ((at >= 0) & (at < m[0].shape[0])).all(1)
        at = np.clip(at, 0, m[0].shape[0] - 1)
        top += m[0][at[:, 1], at[:, 0]] * good
        weight += m[1][at[:, 1], at[:, 0]] * good
    s = np.where(weight > 0, top / np.sqrt(np.maximum(weight, 1e-30)), 0.0)
    print("trials", len(s), "orbits", len(states), "largest S", round(float(s.max()), 2))
    s = s[: len(states)]
    log = np.maximum(s, 0) ** 2 / 2 / SPREAD**2 - (t1**2 + t2**2) / 2
    w = np.exp(log - log.max())
    w /= w.sum()
    mean = [(w * t).sum() for t in (t1, t2)]
    width = [math.sqrt((w * (t - m) ** 2).sum()) for t, m in zip((t1, t2), mean, strict=True)]
    print(f"largest S with no offset {s.max():.2f}, effective orbits {1 / (w**2).sum():.1f}")
    along = ", ".join(f"{m:.2f} +- {d:.2f}" for m, d in zip(mean, width, strict=True))
    print("place along the sample's axes, in its own sigma:", along)
    axis = np.array([a.seasons.elements(x)[0] for x in states])
    print(f"semimajor axis {(w * axis).sum():.4f} +- {math.sqrt((w * (axis - (w * axis).sum()) ** 2).sum()):.4f} au")
    print("season\toffset_east\toffset_north\tsigma_long\tsigma_short")
    keep = np.flatnonzero(w > w.max() * 1e-6)
    for year in a.YEARS:
        times = np.array([float(r["btjd"]) for r in a.load_rows(frames, year)])
        (n0, east, north), _ = a.track(times)
        at = np.array([times.mean()])
        line = tracks(states[keep], at)[:, 0]
        depth = line @ n0
        spot = np.stack([line @ east / depth, line @ north / depth], 1) * a.stack.AS
        center = tracks([np.median(sample, 0)], at)[0, 0]
        base = np.array([center @ east, center @ north]) / (center @ n0) * a.stack.AS
        g = w[keep] / w[keep].sum()
        off = spot - base
        m = (g[:, None] * off).sum(0)
        cov = np.einsum("i,ij,ik->jk", g, off - m, off - m)
        long, short = np.sqrt(np.maximum(np.linalg.eigvalsh(cov)[::-1], 0))
        print(f"{year}\t{m[0]:.2f}\t{m[1]:.2f}\t{long:.2f}\t{short:.2f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
