"""Positions of the CCD 4 body by season, 2018 to 2025, measured in stacks along its predicted track.

    blind_s19_ccd4_astrometry.py frames  WORK               # lists the images of 2021 to 2025; fetches no pixel
    blind_s19_ccd4_astrometry.py places  WORK               # the predicted places and their errors
    blind_s19_ccd4_astrometry.py fetch   WORK
    blind_s19_ccd4_astrometry.py measure WORK [--inject] [--unblind]

The track is the median orbit of the three-season sample with the pull of the four giant planets added. Each season is
one stack on that track; the place of its peak against the track is the position. Null cells and injected bodies share
the images. Predictions: PREDICTIONS-blind-s19-ccd4-astrometry.md.
"""

from __future__ import annotations

import argparse
import csv
import functools
import io
import math
import sys
import urllib.parse
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import get_body_barycentric
from astropy.time import Time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_s19_ccd4_seasons as seasons  # noqa: E402

stack, parallel, T0 = seasons.stack, seasons.parallel, seasons.T0
SAMPLE = HERE / "blind-s19-ccd4" / "seasons" / "orbits-three-seasons.tsv.gz"
BODIES_AT = 11
YEARS = {str(2019 + k): T0 + 365.25 * k for k in range(2, 7)}
SPAN = 148.0
MASSES = {"jupiter": 1 / 1047.35, "saturn": 1 / 3497.9, "uranus": 1 / 22902.0, "neptune": 1 / 19412.0}
STEP_DAYS, REACH = 10.0, (-5400.0, 2700.0)
DISC, MARGIN = 10, 6
HALF = int(seasons.CELLS * seasons.STEP) + DISC + MARGIN
MAGNITUDE = 22.2
EXPECTED = 22.2  # r of the body, the mean of its three seasons


@functools.cache
def planets():
    """Barycentric places of the Sun and the giant planets on the integration's grid."""
    grid = np.arange(REACH[0], REACH[1] + STEP_DAYS / 2, STEP_DAYS)
    t = Time(T0 + grid + 2457000.0, format="jd", scale="utc")
    return grid, {b: get_body_barycentric(b, t).xyz.to_value(u.au).T for b in ("sun", *MASSES)}


def pull(place, k):
    grid, at = planets()
    total = np.zeros(3)
    for body, mass in (("sun", 1 + 6.0e-6), *MASSES.items()):
        d = at[body][k] - place
        total += stack.GM * mass * d / np.linalg.norm(d) ** 3
    return total


def integrate(state):
    """Places on the grid of planets(), by leapfrog from T0 both ways."""
    grid, _ = planets()
    start = int(np.argmin(np.abs(grid)))
    out = np.empty((len(grid), 3))
    out[start] = state[:3]
    for sign in (-1, 1):
        place, velocity, k = state[:3].copy(), state[3:].copy(), start
        force = pull(place, k)
        while 0 <= k + sign < len(grid):
            velocity = velocity + sign * STEP_DAYS / 2 * force
            place = place + sign * STEP_DAYS * velocity
            k += sign
            force = pull(place, k)
            velocity = velocity + sign * STEP_DAYS / 2 * force
            out[k] = place
    return out


@functools.cache
def correction():
    """Place with planets less the two-body place of the median orbit, after a refit to 2018 to 2021."""
    grid, _ = planets()
    middle = np.median(sample(), 0)
    path = seasons.kepler(middle[:3], middle[3:], grid)
    on = (np.abs(grid) < 60) | ((np.abs(grid) > 220) & (np.abs(grid) < 525))
    steps = np.array([1e-4] * 3 + [1e-7] * 3)
    slope = np.stack(
        [
            (seasons.kepler(*np.split(middle + e, 2), grid[on]) - path[on]).ravel() / h
            for e, h in zip(np.diag(steps), steps, strict=True)
        ],
        1,
    )
    state = middle.copy()
    for _ in range(4):
        state -= np.linalg.lstsq(slope, (integrate(state) - path)[on].ravel(), rcond=None)[0]
    return integrate(state) - path


def sample():
    import gzip

    return np.loadtxt(io.StringIO(gzip.decompress(SAMPLE.read_bytes()).decode()), skiprows=1)


def sky(state, times, site):
    """Unit vectors from the site to the body, with the planets' pull and the light's travel time."""
    grid, _ = planets()
    dt, shift = np.asarray(times) - T0, correction()

    def place(t):
        moved = np.stack([np.interp(t, grid, shift[:, k]) for k in range(3)], 1)
        return seasons.kepler(state[:3], state[3:], t) + moved

    line = place(dt) - site
    line = place(dt - np.linalg.norm(line, axis=1) / seasons.LIGHT) - site
    return line / np.linalg.norm(line, axis=1)[:, None]


def track(times, corner=None):
    """The season's plane (its normal, east, north), or a given one, and the median orbit's path in it, arcsec."""
    line = sky(np.median(sample(), 0), times, seasons.observer(times))
    if corner is None:
        n0 = line.mean(0) / np.linalg.norm(line.mean(0))
        corner = (n0, *stack.basis(n0))
    n0, east, north = corner
    depth = line @ n0
    return (n0, east, north), np.stack([line @ east / depth, line @ north / depth], -1) * stack.AS


def frames_stage(work):
    state, rows, seen = np.median(sample(), 0), [], set()
    for year, middle in YEARS.items():
        for center in np.arange(middle - SPAN + 5, middle + SPAN, 10.0):
            ra, dec = seasons.degrees(sky(state, np.array([center]), seasons.observer([center])))
            query = {"POS": f"{ra[0]:.6f},{dec[0]:.6f}", "SIZE": "0.4", "ct": "csv"}
            query["WHERE"] = f"obsjd>={2457000 + center - 5} AND obsjd<{2457000 + center + 5}"
            query["COLUMNS"] = f"{stack.COLUMNS},{stack.CORNERS}"
            body = stack.get(f"{stack.IRSA}search/ztf/products/sci?{urllib.parse.urlencode(query)}").decode()
            for r in csv.DictReader(io.StringIO(body)):
                key = (r["filefracday"], r["ccdid"], r["qid"])
                if key in seen or int(r["infobits"]) >= stack.USABLE or r["filtercode"] not in ("zg", "zr"):
                    continue
                seen.add(key)
                t = float(r["obsjd"]) - 2457000.0 + 0.5 * float(r["exptime"]) / 86400.0
                ra, dec = seasons.degrees(sky(state, np.array([t]), seasons.observer([t])))
                if stack.inside(float(ra[0]), float(dec[0]), r):
                    rows.append({**r, "btjd": f"{t:.6f}", "season": year})
    rows.sort(key=lambda r: (float(r["btjd"]), r["field"], r["ccdid"], r["qid"]))
    with (work / "astrometry-frames.csv").open("w", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def load_rows(work, year=None):
    with (work / "astrometry-frames.csv").open() as f:
        return [r for r in csv.DictReader(f) if year in (None, r["season"])]


def expected(rows):
    """S of a body of r = EXPECTED from the images' depths, each the magnitude of a 5 sigma source."""
    size = [EXPECTED + (stack.G_MINUS_R if r["filtercode"] == "zg" else 0.0) for r in rows]
    return math.sqrt(sum((5 * 10 ** (-0.4 * (m - float(r["maglimit"])))) ** 2 for m, r in zip(size, rows, strict=True)))


def spread_of_places(time):
    """The predicted place (degrees) and the covariance of the sample there, arcsec squared on east and north."""
    site = seasons.observer([time])
    lines = np.array([sky(s, np.array([time]), site)[0] for s in sample()[::4]])
    middle = sky(np.median(sample(), 0), np.array([time]), site)
    east, north = stack.basis(middle[0])
    return seasons.degrees(middle), np.cov(np.stack([lines @ east, lines @ north]) * stack.AS)


def places_stage(work):
    print("season\timages\tnights\tred\tepoch_btjd\tra\tdec\tsigma_long\tsigma_short\texpected_S")
    for year in YEARS:
        rows = load_rows(work, year)
        if not rows:
            print(f"{year}\t0")
            continue
        times = np.array([float(r["btjd"]) for r in rows])
        middle = float(np.mean(times))
        (ra, dec), cov = spread_of_places(middle)
        long, short = np.sqrt(np.linalg.eigvalsh(cov)[::-1])
        red = sum(r["filtercode"] == "zr" for r in rows)
        print(
            f"{year}\t{len(rows)}\t{len({int(t) for t in times})}\t{red}\t{middle:.2f}\t{ra[0]:.5f}\t{dec[0]:.5f}"
            f"\t{long:.2f}\t{short:.2f}\t{expected(rows):.1f}"
        )


def fetch_stage(work):
    from concurrent.futures import ThreadPoolExecutor

    store = work / "frames"
    store.mkdir(exist_ok=True)
    tasks = [(folder + n, store / n) for folder, both in map(stack.names, load_rows(work)) for n in both]
    with ThreadPoolExecutor(2) as pool:
        done = list(pool.map(stack.fetch_one, tasks))
    lines = ["url\tbytes\tsha256"] + ["\t".join(str(v) for v in d) for d in done]
    (work / "astrometry-manifest.tsv").write_text("\n".join(lines) + "\n")
    print("files", len(done), "absent", sum(d[1] is None for d in done), "bytes", sum(d[1] or 0 for d in done))


def bodies_for(year):
    """One body for every cell but the home cell: its place against the track, in the disc less a border."""
    rng = np.random.default_rng([seasons.seed(BODIES_AT), int(year)])
    cells = [s for s in seasons.shifts() if s.any()]
    radius, angle = (DISC - 2) * np.sqrt(rng.random(len(cells))), 2 * math.pi * rng.random(len(cells))
    return np.array(cells) + np.stack([radius * np.cos(angle), radius * np.sin(angle)], 1)


def part_peak(work, rows, part):
    """The peak of a part of a season's images, in the plane of the whole season."""
    corner, _ = track(np.array([float(r["btjd"]) for r in rows]))
    top, weight, _, _ = season_map(work, part, np.zeros((0, 2)), corner)
    return peak(top, weight, (0.0, 0.0))


def season_map(work, rows, bodies, corner=None):
    """Numerator, weight and mean time of a season's stack about the track, each night divided by its spread squared."""
    times = np.array([float(r["btjd"]) for r in rows])
    corner, path = track(times, corner)
    tasks = [
        (work / "frames", r, path[i], HALF, corner, [(tuple(path[i] + b), MAGNITUDE) for b in bodies])
        for i, r in enumerate(rows)
    ]
    maps = parallel.ordered_map(stack.frame_maps, tasks, min_items=2)
    top, weight, moment, used = np.zeros((2 * HALF + 1,) * 2), np.zeros((2 * HALF + 1,) * 2), 0.0, 0
    for group in stack.nights_of(rows):
        have = [i for i in group if maps[i] is not None and maps[i][2] > 0]
        if not have:
            continue
        a, q = (sum(maps[i][k].astype(float) for i in have) for k in (0, 1))
        excess = max(stack.spread_of(a, q), 1.0) ** 2
        top, weight, used = top + a / excess, weight + q / excess, used + len(have)
        moment += float(np.mean([times[i] for i in have])) * q[HALF, HALF] / excess
    return top, weight, moment / max(weight[HALF, HALF], 1e-30), used


def peak(top, weight, cell):
    """The largest S within DISC of a cell's middle, its place to a fraction of an arcsec, and the flux there."""
    s = np.where(weight > 0, top / np.sqrt(np.maximum(weight, 1e-30)), -np.inf)
    axis = np.arange(-HALF, HALF + 1)
    inside = np.hypot(axis[None] - cell[0], axis[:, None] - cell[1]) <= DISC
    if not np.isfinite(s[inside]).any():
        raise ValueError(f"no image covers the cell at {tuple(cell)}")
    y, x = np.unravel_index(int(np.argmax(np.where(inside, s, -np.inf))), s.shape)
    shift = []
    for before, middle, after in ((s[y, x - 1], s[y, x], s[y, x + 1]), (s[y - 1, x], s[y, x], s[y + 1, x])):
        bend = before - 2 * middle + after
        shift.append(
            float(np.clip(0.5 * (before - after) / bend, -0.5, 0.5)) if np.isfinite(bend) and bend < 0 else 0.0
        )
    return float(s[y, x]), axis[x] + shift[0], axis[y] + shift[1], float(top[y, x] / max(weight[y, x], 1e-30))


def measure_stage(work, inject, unblind):
    lines = ["season\tcell_x\tcell_y\tkind\tS\tx\ty\tflux\tbody_x\tbody_y"]
    for year in YEARS:
        rows = load_rows(work, year)
        bodies = bodies_for(year) if inject else np.zeros((0, 2))
        top, weight, epoch, used = season_map(work, rows, bodies)
        cells = [s for s in seasons.shifts() if s.any()]
        found = [peak(top, weight, c) for c in cells]
        for k, (c, f) in enumerate(zip(cells, found, strict=True)):
            body = "\t".join(f"{v:.3f}" for v in bodies[k]) if inject else "-\t-"
            kind = "injected" if inject else "null"
            lines.append(f"{year}\t{c[0]:.0f}\t{c[1]:.0f}\t{kind}\t" + "\t".join(f"{v:.3f}" for v in f) + f"\t{body}")
        values = np.array([f[0] for f in found])
        print(
            f"{year}: images {used} epoch {epoch:.2f} {'injected' if inject else 'null'} cells {len(values)}", end=" "
        )
        print(f"median {np.median(values):.2f} largest {values.max():.2f}")
        if unblind and not inject:
            s, x, y, flux = peak(top, weight, (0.0, 0.0))
            lines.append(f"{year}\t0\t0\thome\t{s:.3f}\t{x:.3f}\t{y:.3f}\t{flux:.3f}\t-\t-")
            print(f"  home S {s:.2f} at {x:.2f}, {y:.2f} arcsec from the track, flux {flux:.3f}")
            middle = np.median([float(r["btjd"]) for r in rows])
            for name, part in (
                ("r", [r for r in rows if r["filtercode"] == "zr"]),
                ("g", [r for r in rows if r["filtercode"] == "zg"]),
                ("first half", [r for r in rows if float(r["btjd"]) < middle]),
                ("second half", [r for r in rows if float(r["btjd"]) >= middle]),
            ):
                s, x, y, flux = part_peak(work, rows, part)
                print(f"    {name}: S {s:.2f} at {x:.2f}, {y:.2f}, flux {flux:.3f}")
        elif not inject:
            lines.append(f"{year}\t0\t0\twithheld" + "\t-" * 6)
    name = f"astrometry{'-inject' if inject else ''}-cells.tsv"
    (work / name).write_text("\n".join(lines) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("frames", "places", "fetch", "measure"))
    parser.add_argument("work", type=Path)
    parser.add_argument("--inject", action="store_true")
    parser.add_argument("--unblind", action="store_true")
    args = parser.parse_args(argv)
    if args.stage == "measure":
        measure_stage(args.work, args.inject, args.unblind)
    else:
        {"frames": frames_stage, "places": places_stage, "fetch": fetch_stage}[args.stage](args.work)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
