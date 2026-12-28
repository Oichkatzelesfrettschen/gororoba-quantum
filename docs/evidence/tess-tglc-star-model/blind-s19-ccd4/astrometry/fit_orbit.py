"""One orbit with the planets' pull through eight ZTF seasons, then Pan-STARRS1 as a test it has not seen.

    fit_orbit.py ZTF_WORK CUTOUTS_WORK OUT [FRAMES_WORK]

With FRAMES_WORK, the images of 2021 to 2025, each season enters with its r images alone.

After the opening; no prediction precedes it. The three seasons of 2018 to 2021 are measured by the code of the five
new ones. FLOOR is added in squares to each error for what the injected bodies cannot show.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import blind_s19_ccd4_astrometry as a  # noqa: E402
import blind_s19_ccd4_ps1_stack as q  # noqa: E402

HERE = Path(__file__).resolve().parent
FLOOR = 0.10
DRAWS_AT = 12  # value of the draw that the season tests use
p, parallel, stack = q.ps1, a.parallel, a.stack


def table(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f, delimiter="\t" if path.suffix == ".tsv" else ","))


def old_seasons(work):
    """Rows of 2018 to 2021 from the two frame lists of the earlier tests."""
    rows = {"2018": [], "2019": [], "2020": []}
    for r in table(work / "seasons-frames.csv"):
        rows[{"before": "2018", "after": "2020"}[r["season"]]].append(r)
    rows["2019"] = [r for r in table(work / "ccd4-frames.csv") if r["forward"] == "1"]
    return rows


def measured(work, year, rows):
    """Epoch, offset from the track and its error, with the error from bodies planted beside it."""
    top, weight, epoch, _ = a.season_map(work, rows, np.zeros((0, 2)))
    s, x, y, _ = a.peak(top, weight, (0.0, 0.0))
    bodies = a.bodies_for(year)
    top, weight, _, _ = a.season_map(work, rows, bodies)
    found = [a.peak(top, weight, c) for c in a.seasons.shifts() if c.any()]
    miss = np.array([[f[1] - b[0], f[2] - b[1]] for f, b in zip(found, bodies, strict=True)])
    middle = float(np.median([f[0] for f in found]))
    good = np.hypot(*miss.T) < 2.0
    return epoch, s, np.array([x, y]), np.sqrt((miss[good] ** 2).mean(0)) * middle / s


def new_seasons():
    cells, bodies = table(HERE / "cells.tsv"), table(HERE / "inject-cells.tsv")
    epochs = {}
    for line in (HERE / "opened.txt").read_text().splitlines():
        if line[:4].isdigit():
            epochs[line[:4]] = float(line.split("epoch ")[1].split()[0])
    out = {}
    for year, epoch in epochs.items():
        home = next(r for r in cells if r["season"] == year and r["kind"] == "home")
        mine = [r for r in bodies if r["season"] == year]
        miss = np.array([[float(r["x"]) - float(r["body_x"]), float(r["y"]) - float(r["body_y"])] for r in mine])
        s = float(home["S"])
        error = np.sqrt((miss**2).mean(0)) * float(np.median([float(r["S"]) for r in mine])) / s
        out[year] = epoch, s, np.array([float(home["x"]), float(home["y"])]), error
    return out


def red_place(work, frames, year, old, point):
    """A season's place from its r images alone; the error grows as the ratio of S."""
    source = work if year in old else frames
    rows = old.get(year) or a.load_rows(frames, year)
    corner, _ = a.track(np.array([float(r["btjd"]) for r in rows]))
    top, weight, epoch, _ = a.season_map(source, [r for r in rows if r["filtercode"] == "zr"], np.zeros((0, 2)), corner)
    s, x, y, _ = a.peak(top, weight, (0.0, 0.0))
    return epoch, s, np.array([x, y]), point[3] * point[1] / s


def main(work, cutouts, out, frames=None):
    red = frames is not None
    old, points = old_seasons(work), {}
    for year, rows in old.items():
        points[year] = measured(work, year, rows)
    points |= new_seasons()
    if red:
        points = {y: red_place(work, frames, y, old, p) for y, p in points.items()}
    middle = np.median(a.sample(), 0)
    corners, unit = {}, a.sample().std(0)
    for year, (epoch, *_) in points.items():
        rows = old.get(year) or [r for r in table(HERE / "astrometry-frames.csv") if r["season"] == year]
        (n0, east, north), _ = a.track(np.array([float(r["btjd"]) for r in rows]))
        corners[year] = n0, east, north, np.array([epoch]), a.seasons.observer([epoch])

    def place(state, year):
        n0, east, north, at, site = corners[year]
        line = a.sky(state, at, site)[0]
        return np.array([line @ east, line @ north]) / (line @ n0) * stack.AS

    base = {year: place(middle, year) for year in points}

    def gaps(step, years):
        state = middle + step * unit
        parts = []
        for year in years:
            _, _, offset, error = points[year]
            parts.append((place(state, year) - base[year] - offset) / np.hypot(error, FLOOR))
        return np.concatenate(parts)

    def solve(years):
        fit = least_squares(gaps, np.zeros(6), args=(years,), method="lm", x_scale=1.0, diff_step=1e-3)
        steps = 0.5 * np.eye(6)
        jac = np.stack([gaps(fit.x + h, years) - gaps(fit.x - h, years) for h in steps], 1)
        cov = np.linalg.inv(jac.T @ jac) * np.outer(unit, unit)
        return middle + fit.x * unit, cov, 2 * fit.cost

    years = list(points)
    state, cov, chi = solve(years)
    dof = 2 * len(years) - 6
    print(f"eight seasons: chi-square {chi:.1f} on {dof} degrees of freedom, p {chi2.sf(chi, dof):.2f}")
    print("season\tepoch_btjd\tS\tra\tdec\terror_east\terror_north\tresidual_east\tresidual_north")
    for year in years:
        epoch, s, offset, error = points[year]
        n0, east, north, _, _ = corners[year]
        spot = (base[year] + offset) / stack.AS
        n = n0 + spot[0] * east + spot[1] * north
        ra, dec = a.seasons.degrees((n / np.linalg.norm(n))[None])
        left = base[year] + offset - place(state, year)
        print(f"{year}\t{epoch:.5f}\t{s:.2f}\t{ra[0]:.7f}\t{dec[0]:.7f}", end="\t")
        print("\t".join(f"{v:.3f}" for v in (*np.hypot(error, FLOOR), *left)))
    rng = np.random.default_rng(a.seasons.seed(DRAWS_AT))
    draws = rng.multivariate_normal(state, cov, 400, method="svd")
    axis = np.array([a.seasons.elements(d) for d in draws])
    for k, name in enumerate(("a au", "e", "i deg", "q au")):
        print(f"{name} {a.seasons.elements(state)[k]:.5f} +- {axis[:, k].std():.5f}")
    np.savetxt(out, draws, delimiter="\t", fmt="%.12e", header="x\ty\tz\tvx\tvy\tvz", comments="")
    for leave in years:
        other, _, _ = solve([y for y in years if y != leave])
        off = base[leave] + points[leave][2] - place(other, leave)
        print(f"without {leave}: a {a.seasons.elements(other)[0]:.4f}, that season misses by {off[0]:.2f} {off[1]:.2f}")
    held_out(cutouts, state, draws)


def sight(task):
    return a.sky(*task)


def held_out(cutouts, state, draws):
    """Pan-STARRS1, 2010 to 2014, on the orbit of the eight seasons: S with no offset, and the offset of the peak."""
    rows = [{**r, "placed": "1"} for r in p.load_rows(cutouts, "ccd4")]
    maps = parallel.ordered_map(p.exposure_maps, [(cutouts / "cutouts", r, []) for r in rows], min_items=2)
    best: dict[tuple[str, str], int] = {}
    for i, m in enumerate(maps):
        key = (rows[i]["mjd"], rows[i]["filter"])
        if m is not None and (key not in best or m[1].sum() > maps[best[key]][1].sum()):
            best[key] = i
    held = sorted(best.values())
    rows, maps = [rows[i] for i in held], [maps[i] for i in held]
    times = np.array([float(r["mjd"]) for r in rows]) + 2400000.5 - 2457000.0
    site = q.haleakala(times)
    centers = stack.unit(np.array([float(r["ra"]) for r in rows]), np.array([float(r["dec"]) for r in rows]))
    half = maps[0][0].shape[0] // 2

    def offsets(lines):
        spots = []
        for k, n in enumerate(centers):
            east, north = stack.basis(n)
            spots.append(
                np.stack([lines[:, k] @ east, lines[:, k] @ north], -1) / (lines[:, k] @ n)[:, None] * stack.AS
            )
        return np.stack(spots, 1)

    lines = parallel.ordered_map(sight, [(s, times, site) for s in (state, *draws[:100])], min_items=2)
    spots = offsets(np.array(lines))
    track = spots[0]
    from scipy.ndimage import map_coordinates

    # One call an image reads every placement at once.
    ticks = np.arange(-6, 6.01, 0.25)
    dy, dx = np.meshgrid(ticks, ticks, indexing="ij")
    top, weight = np.zeros(dx.shape), np.zeros(dx.shape)
    for m, (x, y) in zip(maps, track, strict=True):
        at = [(y + dy) / p.STEP + half, (x + dx) / p.STEP + half]
        top += map_coordinates(m[0], at, order=1)
        weight += map_coordinates(m[1], at, order=1)
    grid = np.where(weight > 0, top / np.sqrt(np.maximum(weight, 1e-30)), 0.0)
    here = len(ticks) // 2
    j, i = np.unravel_index(int(grid.argmax()), grid.shape)
    spread = spots[1:] - track
    sigma = np.sqrt((spread**2).sum(-1).mean(0))
    print(f"Pan-STARRS1 on that orbit: S {grid[here, here]:.2f} with no offset, {grid.max():.2f} at", end=" ")
    print(f"{ticks[i]:.2f} {ticks[j]:.2f} arcsec; the orbit's own error there {sigma.min():.2f} to {sigma.max():.2f}")


if __name__ == "__main__":
    main(*(Path(v) for v in sys.argv[1:5]))
