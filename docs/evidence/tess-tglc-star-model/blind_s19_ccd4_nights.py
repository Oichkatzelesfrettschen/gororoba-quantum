"""The CCD 4 body on single nights: its place, its motion within a night, and the nights of 2018 to 2021.

    blind_s19_ccd4_nights.py places FRAMES_WORK ZTF_WORK CUTOUTS_WORK OUT
    blind_s19_ccd4_nights.py measure FRAMES_WORK ZTF_WORK CUTOUTS_WORK OUT [--unblind]

FRAMES_WORK holds the ZTF images of 2021 to 2025, ZTF_WORK those of 2018 to 2021, CUTOUTS_WORK the Pan-STARRS1
cutouts. Every image is read on the orbit of eight seasons. places prints the body's motion on the chosen nights and
reads no image. measure writes the null cells and the planted bodies, and the body's own readings with --unblind.
Record: PREDICTIONS-blind-s19-ccd4-nights.md.
"""

import argparse
import csv
import functools
import math
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_s19_ccd4_astrometry as season_code  # noqa: E402
import blind_s19_ccd4_ps1_stack as pan  # noqa: E402

stack, seasons, parallel, ps1 = season_code.stack, season_code.seasons, season_code.parallel, pan.ps1
ORBITS = HERE / "blind-s19-ccd4" / "astrometry" / "orbits-eight.tsv.gz"
BODIES_AT = 13
DISC = 3.0
FINE = 0.25
# The nights an unregistered look found at S of 5 or more: survey, day, and that S.
NIGHTS = (
    ("ztf", 2801.99, 7.23),
    ("ztf", 3061.66, 5.53),
    ("ztf", 2906.84, 5.39),
    ("ztf", 3168.99, 5.88),
    ("ps1", 56624, 6.24),
    ("ps1", 56994, 5.15),
)
LONG = {2906.84, 56624}
BAR = 5.0


@functools.cache
def draws():
    import gzip
    import io

    return np.loadtxt(io.StringIO(gzip.decompress(ORBITS.read_bytes()).decode()), skiprows=1)


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def ztf_rows(frames, old, year):
    """The images of one season with their folder."""
    if year in season_code.YEARS:
        return frames, season_code.load_rows(frames, year)
    if year == "2019":
        return old, [r for r in table(old / "ccd4-frames.csv") if r["forward"] == "1"]
    side = {"2018": "before", "2020": "after"}[year]
    return old, [r for r in table(old / "seasons-frames.csv") if r["season"] == side]


def path_of(state, times, site, corner=None):
    line = season_code.sky(state, times, site)
    if corner is None:
        n0 = line.mean(0) / np.linalg.norm(line.mean(0))
        corner = (n0, *stack.basis(n0))
    n0, east, north = corner
    depth = line @ n0
    return corner, np.stack([line @ east / depth, line @ north / depth], -1) * stack.AS


def null_cells():
    return np.array([c for c in seasons.shifts() if c.any()], float)


def pan_cells(track):
    """Places of a 10 arcsec grid whose disc stays on the map of every exposure of the night."""
    reach = ps1.CELL * ps1.CELLS + ps1.RADIUS + 1 - DISC - 2 * FINE - np.abs(track).max()
    axis = np.arange(-6, 7) * 10.0
    return np.array([(x, y) for y in axis for x in axis if max(abs(x), abs(y)) <= reach and (x, y) != (0, 0)])


class Night:
    """The images of one night, each on the body's own place, and what a reading at any cell needs."""

    def __init__(self, survey, day, frames, old, cutouts):
        self.survey, self.state = survey, np.median(draws(), 0)
        if survey == "ztf":
            year = next(y for y in season_code.YEARS if abs(season_code.YEARS[y] - day) < 200)
            self.store, rows = ztf_rows(frames, old, year)
            self.rows = [r for r in rows if abs(float(r["btjd"]) - day) < 0.3]
            self.times = np.array([float(r["btjd"]) for r in self.rows])
            self.site = seasons.observer(self.times)
            self.corner, self.track = path_of(self.state, self.times, self.site)
            self.cells, self.step = null_cells(), 1.0
        else:
            self.store = cutouts
            self.rows = [{**r, "placed": "1"} for r in ps1.load_rows(cutouts, "ccd4") if int(float(r["mjd"])) == day]
            self.times = np.array([float(r["mjd"]) for r in self.rows]) + 2400000.5 - 2457000.0
            self.site = pan.haleakala(self.times)
            self.track = self.pan_track(self.state)
            self.cells, self.step = pan_cells(self.track), FINE

    def pan_track(self, state):
        out = []
        for r, v in zip(self.rows, season_code.sky(state, self.times, self.site), strict=True):
            n = stack.unit(np.array([float(r["ra"])]), np.array([float(r["dec"])]))[0]
            east, north = stack.basis(n)
            out.append(np.array([v @ east, v @ north]) / (v @ n) * stack.AS)
        return np.array(out)

    def orbit_error(self):
        """Standard deviation of the drawn orbits' mean place, on each axis."""
        if self.survey == "ztf":
            spots = [path_of(d, self.times, self.site, self.corner)[1].mean(0) for d in draws()[:100]]
        else:
            spots = [self.pan_track(d).mean(0) for d in draws()[:100]]
        return np.std(spots, 0)

    def motion(self):
        """Arcsec moved on the sky from the first image to the last."""
        line = season_code.sky(self.state, self.times, self.site)
        return float(np.linalg.norm(line[-1] - line[0])) * stack.AS

    def maps(self, bodies=(), magnitude=0.0):
        """Per image, numerator and weight; bodies are offsets that move with the body's own track."""
        if self.survey == "ztf":
            tasks = [
                (
                    self.store / "frames",
                    r,
                    t,
                    season_code.HALF,
                    self.corner,
                    [(tuple(t + b), magnitude) for b in bodies],
                )
                for r, t in zip(self.rows, self.track, strict=True)
            ]
            return parallel.ordered_map(stack.frame_maps, tasks, min_items=2)
        tasks = [
            (self.store / "cutouts", r, [(tuple(t + b), magnitude) for b in bodies])
            for r, t in zip(self.rows, self.track, strict=True)
        ]
        found = parallel.ordered_map(ps1.exposure_maps, tasks, min_items=2)
        best = {}
        for i, m in enumerate(found):
            if m is not None and m[1].sum() > (found[best[self.times[i]]][1].sum() if self.times[i] in best else 0):
                best[self.times[i]] = i
        return [m if i in best.values() else None for i, m in enumerate(found)]

    def stamp(self, maps, cell, use=None, still=None, reach=DISC):
        """Numerator and weight about a cell; still names an image whose sky place every image is read at."""
        ticks = np.arange(-reach - self.step, reach + 1.5 * self.step, self.step)
        dy, dx = np.meshgrid(ticks, ticks, indexing="ij")
        top, weight = np.zeros(dx.shape), np.zeros(dx.shape)
        for i, m in enumerate(maps):
            if m is None or (use is not None and i not in use):
                continue
            half = m[0].shape[0] // 2
            start = self.track[i] if self.survey == "ps1" else np.zeros(2)
            if still is not None:
                start = start + self.sky_shift(still) - self.sky_shift(i)
            at = [(start[1] + cell[1] + dy) / self.step + half, (start[0] + cell[0] + dx) / self.step + half]
            top += map_coordinates(m[0], at, order=1)
            weight += map_coordinates(m[1], at, order=1)
        return ticks, top, weight

    def sky_shift(self, i):
        """The body's place in image i less that in the first, on one plane."""
        if not hasattr(self, "_shift"):
            _, path = path_of(self.state, self.times, self.site)
            self._shift = path - path[0]
        return self._shift[i]


def peak(ticks, top, weight, spread, reach=DISC):
    """Largest S within reach of the middle, and its place by a parabola."""
    s = np.where(weight > 0, top / np.sqrt(np.maximum(weight, 1e-30)), -np.inf) / spread
    inside = np.hypot(ticks[None], ticks[:, None]) <= reach
    if not np.isfinite(s[inside]).any():
        raise ValueError("no image covers the cell")
    y, x = np.unravel_index(int(np.argmax(np.where(inside, s, -np.inf))), s.shape)
    shift = []
    for before, middle, after in ((s[y, x - 1], s[y, x], s[y, x + 1]), (s[y - 1, x], s[y, x], s[y + 1, x])):
        bend = before - 2 * middle + after
        usable = np.isfinite(bend) and bend < 0
        shift.append(float(np.clip(0.5 * (before - after) / bend, -0.5, 0.5)) if usable else 0.0)
    step = ticks[1] - ticks[0]
    return float(s[y, x]), float(ticks[x] + shift[0] * step), float(ticks[y] + shift[1] * step)


def night_spread(night, maps):
    """Spread of S at the null cells' own places, at least 1."""
    s = []
    for c in night.cells:
        _, top, weight = night.stamp(maps, c, reach=0.0)
        k = top.shape[0] // 2
        if weight[k, k] > 0:
            s.append(top[k, k] / math.sqrt(weight[k, k]))
    return max(float(np.std(s)), 1.0), len(s)


def planted(night, k):
    rng = np.random.default_rng([seasons.seed(BODIES_AT), k])
    radius, angle = 1.5 * np.sqrt(rng.random(len(night.cells))), 2 * math.pi * rng.random(len(night.cells))
    return night.cells + np.stack([radius * np.cos(angle), radius * np.sin(angle)], 1)


def fixed_counts(rows, store, state, unblind):
    """S of every night of a season at each null cell's middle, and at the body's place when asked."""
    times = np.array([float(r["btjd"]) for r in rows])
    corner, path = path_of(state, times, seasons.observer(times))
    tasks = [(store / "frames", r, path[i], season_code.HALF, corner, []) for i, r in enumerate(rows)]
    maps = parallel.ordered_map(stack.frame_maps, tasks, min_items=2)
    cells = np.concatenate([np.zeros((1, 2)), null_cells()]).astype(int) + season_code.HALF
    out = []
    for group in stack.nights_of(rows):
        have = [i for i in group if maps[i] is not None and maps[i][2] > 0]
        if not have:
            continue
        top, weight = (sum(maps[i][k][cells[:, 1], cells[:, 0]].astype(float) for i in have) for k in (0, 1))
        s = np.where(weight > 0, top / np.sqrt(np.maximum(weight, 1e-30)), np.nan)
        s = s / max(float(np.nanstd(s[1:])), 1.0)
        if not unblind:
            s[0] = np.nan
        out.append((float(np.mean(times[have])), s))
    return out


def places_stage(args):
    for survey, day, _ in NIGHTS:
        n = Night(survey, day, args.frames, args.old, args.cutouts)
        error = n.orbit_error()
        hours = 24 * float(np.ptp(n.times))
        print(f"{survey} {day}: images {len(n.rows)} over {hours:.2f} h, moves {n.motion():.2f} arcsec,", end=" ")
        print(f"null cells {len(n.cells)}, orbit error {error[0]:.2f} by {error[1]:.2f}")


def measure_stage(args):
    lines = ["night\tkind\tcell_x\tcell_y\tS\tx\ty\tbody_x\tbody_y"]
    for k, (survey, day, seen) in enumerate(NIGHTS):
        night = Night(survey, day, args.frames, args.old, args.cutouts)
        maps = night.maps()
        spread, _ = night_spread(night, maps)
        covered = []
        for c in night.cells:
            _, _, weight = night.stamp(maps, c, reach=0.0)
            covered.append(weight[weight.shape[0] // 2, weight.shape[0] // 2] > 0)
        null = {}
        for c, good in zip(night.cells, covered, strict=True):
            if good:
                null[tuple(c)] = peak(*night.stamp(maps, c), spread)
                values = "\t".join(f"{v:.3f}" for v in null[tuple(c)])
                lines.append(f"{day}\tnull\t{c[0]:.0f}\t{c[1]:.0f}\t{values}\t-\t-")
        _, _, weight = night.stamp(maps, np.zeros(2), reach=0.0)
        magnitude = 22.5 - 2.5 * math.log10(seen / math.sqrt(weight[weight.shape[0] // 2, weight.shape[0] // 2]))
        bodies = planted(night, k)
        full = night.maps(bodies, magnitude)
        miss = []
        for c, b, good in zip(night.cells, bodies, covered, strict=True):
            if good:
                f = peak(*night.stamp(full, c), spread)
                miss.append((f[0], f[1] - (b - c)[0], f[2] - (b - c)[1]))
                values = "\t".join(f"{v:.3f}" for v in (*f, *(b - c)))
                lines.append(f"{day}\tplanted\t{c[0]:.0f}\t{c[1]:.0f}\t{values}")
        bar, miss = max(v[0] for v in null.values()), np.array(miss)
        good = miss[:, 0] > bar
        error = np.sqrt((miss[good, 1:] ** 2).mean(0)) if good.any() else np.full(2, np.nan)
        print(
            f"{survey} {day}: spread {spread:.2f}, null cells {len(null)} largest {bar:.2f}, planted r {magnitude:.2f}",
            end=" ",
        )
        print(
            f"above it {good.sum()} of {len(miss)}, median S {np.median(miss[:, 0]):.2f},",
            f"error {error[0]:.2f} by {error[1]:.2f}",
        )
        if not args.unblind:
            lines.append(f"{day}\twithheld\t0\t0" + "\t-" * 5)
            continue
        s, x, y = peak(*night.stamp(maps, np.zeros(2)), spread)
        lines.append(f"{day}\thome\t0\t0\t{s:.3f}\t{x:.3f}\t{y:.3f}\t-\t-")
        total = error**2 + night.orbit_error() ** 2
        print(f"  body: S {s:.2f} at {x:.2f}, {y:.2f}, chi-square {x * x / total[0] + y * y / total[1]:.2f}")
        if day in LONG:
            reach = night.motion() + DISC
            still = peak(*night.stamp(maps, np.zeros(2), still=0, reach=reach), spread, reach)
            print(f"  held still on the sky: largest S {still[0]:.2f} within {reach:.1f} arcsec")
            middle = np.median(night.times)
            for name, use in (("first", night.times < middle), ("second", night.times >= middle)):
                part = peak(*night.stamp(maps, np.zeros(2), use=set(np.flatnonzero(use))), spread)
                print(f"  {name} half: S {part[0]:.2f} at {part[1]:.2f}, {part[2]:.2f}")
    (args.out / "nights-cells.tsv").write_text("\n".join(lines) + "\n")
    state, rows = np.median(draws(), 0), ["season\tbtjd\tbody\tnull_at_bar\tnull_cells"]
    for years in (("2018", "2019", "2020"), tuple(season_code.YEARS)):
        nights = [
            n for y in years for n in fixed_counts(*ztf_rows(args.frames, args.old, y)[::-1], state, args.unblind)
        ]
        s = np.array([v for _, v in nights])
        each = np.nansum(s[:, 1:] >= BAR, 0)
        print(
            f"{years[0]} to {years[-1]}: nights {len(s)},",
            f"nights at S {BAR:.0f} a null cell: mean {each.mean():.3f}, most {each.max()}",
        )
        if args.unblind:
            home = s[:, 0][np.isfinite(s[:, 0])]
            print(
                f"  body: {(home >= BAR).sum()} nights at S {BAR:.0f},",
                f"median S {np.median(home):.2f} on {len(home)} nights",
            )
        for t, v in nights:
            body = f"{v[0]:.3f}" if args.unblind else "-"
            rows.append(f"{years[0]}\t{t:.3f}\t{body}\t{int(np.nansum(v[1:] >= BAR))}\t{int(np.isfinite(v[1:]).sum())}")
    (args.out / "nights-fixed.tsv").write_text("\n".join(rows) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("places", "measure"))
    for name in ("frames", "old", "cutouts", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--unblind", action="store_true")
    args = parser.parse_args(argv)
    {"places": places_stage, "measure": measure_stage}[args.stage](args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
