"""Signed trajectory support and paired five-pixel blind searches on sector 19."""

import argparse
import csv
from pathlib import Path

import blind_search_ccd as b
import numpy as np
from astropy.io import fits
from velocity_geometry import possible
from velocity_recovery import cut, detection, nearest
from velocity_search import field_settings, schedule

import parallel
from tess.blind_search import ARCSEC_PER_RAD, escape_speed_au_day


def annulus(direction, distance, span):
    """Two pixels per baseline outside the original speed disk, in au/day."""
    if not (np.isfinite(span) and 0 < span < 40 and np.isfinite(distance) and 0 < distance <= 200):
        raise ValueError("outside sector 19 projection range")
    east, north = b.s19._tangent(direction)
    step = 42 / span
    reach = int(22 / step)
    axis = np.arange(-reach, reach + 1) * step
    u, v = np.meshgrid(axis, axis, indexing="ij")
    speed = np.hypot(u, v)
    keep = (speed <= 22) & (speed * distance / ARCSEC_PER_RAD > escape_speed_au_day(distance + 1))
    return (u[keep, None] * east + v[keep, None] * north) * (distance / ARCSEC_PER_RAD)


def sites():
    rates = schedule()
    selected = []
    for k, (x, y, _, d) in enumerate(b.grid7_injections(45, 1)):
        if d == 80 and abs(rates[x, y]) == 18:
            selected.append((k // 4, x, y))
    if len(selected) != 32 or len({c for c, *_ in selected}) != 32:
        raise ValueError("changed grid")
    return selected


class Core:
    def __init__(self, root, site):
        self.c, self.x, self.y = site
        self.i, self.j = self.c % 8, self.c // 8
        x0, y0, lft, right, bottom, top = b.core_geometry(self.i, self.j, 2048, 2048)
        self.center = np.array([x0 - lft + 127.5, y0 - bottom + 127.5])
        self.pixel = np.array([self.x - 45 - lft, self.y - 1 - bottom])
        self.bounds = np.array([right - lft, top - bottom])
        binned = root / "binned"
        b.check_field(binned)
        frame = b.frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
        self.w = frame.slice((slice(bottom, top), slice(lft + 44, right + 44)))
        self.n, self.obj = [b._unit(*sky) for sky in self.w.all_pix2world([self.center, self.pixel], 0)]
        self.t = np.load(binned / "time.npy")
        if self.t.shape != ({"14": 190, "32": 194}[str(b.CAMERA) + str(b.CCD)],) or not np.all(np.diff(self.t) > 0):
            raise ValueError("invalid epoch grid")
        t0 = (self.t[0] + self.t[-1]) / 2
        p = b.s19.tess_positions(root / "stage2", 19, self.t)
        p0 = b.s19.tess_positions(root / "stage2", 19, np.array([t0]))[0]
        self.args = self.t, p, t0, p0
        lag = self.t[None, :] - self.t[:, None]
        side = (lag >= 1.5) & (lag <= 3)
        self.live = (side.sum(1) >= b.MIN_SIDE_SAMPLES) & (side.sum(0) >= b.MIN_SIDE_SAMPLES)

    def plant(self, u, v, d):
        east, north = b.s19._tangent(self.obj)
        velocity = (u * east + v * north) * (d / ARCSEC_PER_RAD)
        xy = b.s19.track_pixels(self.w, b.apparent_radec(*self.args, self.obj, d, velocity))
        keep = self.live & (np.rint(xy) >= 5).all(1) & (np.rint(xy) < self.bounds - 5).all(1)
        if not keep.any() or not np.isfinite(xy).all():
            raise ValueError("unsupported plant")
        return keep, xy - self.pixel

    def tracks(self, d, grid):
        speeds = grid(self.n, d, np.ptp(self.t))
        return b.projected_tracks(self.w, *self.args, self.n, d, speeds, self.center, True)


def compare(job):
    root, field, site = job
    with field_settings(field):
        a = Core(root, site)
        cases = [(-18, 0, 80), (18, 0, 80), (0, -18, 80), (0, 18, 80), (13, -11, 83)]
        aims = [a.plant(*case) for case in cases]
        first = np.zeros((len(cases), 4))
        original = b.distance_grid()
        for d in b.distance_grid(high_au=200):
            far = d > original[-1]
            outer = b.shell_of_distance(d) == 3
            for index, grid in [(2 if far else 0, b.velocity_grid), (3, annulus)]:
                if index == 3 and (far or not outer):
                    continue
                needed = (first[:, index] == 0) | ((index == 0) & outer & (first[:, 1] == 0))
                if not needed.any():
                    continue
                paths = np.stack([s for _, s in a.tracks(d, grid)])
                for k, aim in enumerate(aims):
                    if needed[k] and possible(paths, *aim)[1]:
                        if not first[k, index]:
                            first[k, index] = d
                        if index == 0 and outer and not first[k, 1]:
                            first[k, 1] = d
        return [[field, *site, *case, int(aims[k][0].sum()), *first[k]] for k, case in enumerate(cases)]


def search(root, field, out):
    out.mkdir()
    with field_settings(field):
        for group in range(4):
            site = next(s for s in sites() if s[0] // 16 == group)
            a = Core(root, site)
            extra = [(d, v, s) for d in b.distance_grid() for v, s in a.tracks(d, annulus)]
            for rate in (0, -18, 18):
                mode = "grid7" if rate else "forward"
                rates = schedule()
                rates[a.x, a.y] = rate
                prep = b.prepare_core(
                    root / "binned",
                    root / "stage2",
                    mode,
                    a.i,
                    a.j,
                    "stage3",
                    "V4b5",
                    True,
                    grid7_rates=rates if rate else None,
                )
                seen = {s.tobytes() for _, _, s in prep.trials}
                before = len(prep.trials)
                for d, v, s in extra:
                    key = s.tobytes()
                    if key not in seen:
                        seen.add(key)
                        prep.trials.append((d, v, s))
                        prep.shells.append(b.shell_of_distance(d))
                        prep.pad = max(prep.pad, int(np.abs(s).max()) + 1)
                folder = out / str(rate)
                folder.mkdir(exist_ok=True)
                b.score_unit(prep, folder, [mode], a.i, a.j, "stage3", "V4b5")
                path = folder / f"search3-V4b5-{mode}" / f"core-{a.i}-{a.j}.tsv"
                with path.open() as f:
                    rows = [r for r in csv.DictReader(f, delimiter="\t") if r["statistic"] == "snr"]
                if [int(r["rank"]) for r in rows] != list(range(1, 201)):
                    raise ValueError("incomplete ranks")
                row = nearest(rows, a.x, a.y)
                score, distance, worst = np.nan, np.nan, np.nan
                n = within = 0
                if row:
                    score = float(row["value"])
                    ((distance, _, shift),) = [
                        trial
                        for trial in prep.trials
                        if f"{trial[0]:.3f}" == row["delta_au"]
                        and f"{trial[1] @ prep.east:.6e}" == row["v_east_au_day"]
                        and f"{trial[1] @ prep.north:.6e}" == row["v_north_au_day"]
                    ]
                    keep, aim = a.plant(rate, 0, 80)
                    error = shift - aim + [int(row["column"]) - a.x, int(row["row"]) - a.y]
                    sep = np.linalg.norm(error[keep], axis=1)
                    worst, n, within = max(sep), len(sep), int((sep <= 2).sum())
                print(
                    field,
                    *site,
                    rate,
                    before,
                    len(prep.trials),
                    score,
                    distance,
                    n,
                    worst,
                    *detection(score, cut(field), n, within),
                    sep="\t",
                    flush=True,
                )
                del prep


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--search", choices=("14", "32"))
    args = parser.parse_args()
    if args.search:
        search(args.root / f"c{args.search}", args.search, args.output)
    else:
        jobs: list[tuple[Path, str, tuple[int, int, int]]] = []
        for field in ("14", "32"):
            with field_settings(field):
                jobs.extend((args.root / f"c{field}", field, site) for site in sites())
        with args.output.open("x") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow("field core x y east north au bins original original_shell farther annulus_shell".split())
            for block in parallel.ordered_map(compare, jobs, min_items=2):
                writer.writerows(block)
