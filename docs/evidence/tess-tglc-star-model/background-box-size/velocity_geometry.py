"""Enumerate geometric path support independently of the image scores."""

import argparse
import csv
import os
from functools import partial
from pathlib import Path

import blind_search_ccd as b
import numpy as np
from astropy.io import fits
from velocity_search import field_settings, schedule

import parallel

OFFSETS = np.array([(x, y) for x in range(-2, 3) for y in range(-2, 3) if x * x + y * y <= 4])


def possible(shifts, keep, aim):
    """One midpoint must satisfy both endpoints and every interior epoch."""
    live = np.flatnonzero(keep)
    if not len(live):
        return False, False
    ends = live[[0, -1]]
    delta = shifts[:, ends] - aim[ends]
    options = delta[:, None] + OFFSETS[None, :, None, :]
    ok = np.all(np.sum(options**2, axis=3) <= 4, axis=2)
    trial, offset = np.nonzero(ok)
    if not len(trial):
        return False, False
    for start in range(0, len(trial), 128):
        block = slice(start, start + 128)
        error = shifts[trial[block]][:, live] + OFFSETS[offset[block], None] - aim[live]
        if np.any(np.all(np.sum(error**2, axis=2) <= 4, axis=1)):
            return True, True
    return True, False


def geometry(field, root, flip=False):
    with field_settings(field):
        b.check_field(root / "binned")
        sites = b.grid7_injections(45, 1)
        rates = schedule()
        if flip:
            rates = {site: -rate for site, rate in rates.items()}
    src = root / "stage2"
    t = np.load(root / "binned/time.npy")
    t0 = (t[0] + t[-1]) / 2
    p = b.s19.tess_positions(src, 19, t)
    p0 = b.s19.tess_positions(src, 19, np.array([t0]))[0]
    header = (root / "binned/wcs.txt").read_text()
    lag = t[None, :] - t[:, None]
    side = (lag >= 1.5) & (lag <= 3)
    live = (side.sum(1) >= b.MIN_SIDE_SAMPLES) & (side.sum(0) >= b.MIN_SIDE_SAMPLES)

    worker = partial(project_core, field, header, t, p, t0, p0, sites, rates, live)
    for rows in parallel.ordered_map(worker, range(64), min_items=2):
        yield from rows


def project_core(field, header, t, p, t0, p0, sites, rates, live, index):
    with field_settings(field):
        i, j = index % 8, index // 8
        x0, y0, x1, x2, y1, y2 = b.core_geometry(i, j, 2048, 2048)
        w = b.frame_wcs(fits.Header.fromstring(header)).slice((slice(y1, y2), slice(x1 + 44, x2 + 44)))
        center = np.array([x0 - x1 + 127.5, y0 - y1 + 127.5])
        direction = b._unit(*w.all_pix2world(center[None], 0)[0])
        trials = []
        for x, y, _, d in sites[4 * index : 4 * index + 4]:
            pixel = np.array([x - 45 - x1, y - 1 - y1])
            obj = b._unit(*w.all_pix2world(pixel[None], 0)[0])
            sky = b.apparent_radec(t, p, t0, p0, obj, d, b.east_velocity(obj, d, rates[x, y]))
            xy = b.s19.track_pixels(w, sky)
            keep = live & (np.rint(xy) >= 5).all(1) & (np.rint(xy) < np.array([x2 - x1, y2 - y1]) - 5).all(1)
            trials.append((x, y, d, keep, xy - pixel))
        flags = np.zeros((4, 4, 2), dtype=bool)
        for dist in b.distance_grid():
            shell = b.shell_of_distance(dist)
            if flags[:, shell, 1].all():
                continue
            speeds = b.velocity_grid(direction, dist, t[-1] - t[0])
            shifts = np.stack(
                [s for _, s in b.projected_tracks(w, t, p, t0, p0, direction, dist, speeds, center, True)]
            )
            for k, (_, _, _, keep, aim) in enumerate(trials):
                if not flags[k, shell, 1]:
                    flags[k, shell] |= possible(shifts, keep, aim)
        return [
            [
                field,
                x,
                y,
                rates[x, y],
                int(keep.sum()),
                int(flags[k, b.shell_of_distance(d), 0]),
                int(flags[k, b.shell_of_distance(d), 1]),
                int(flags[k, :, 1].any()),
            ]
            for k, (x, y, d, keep, _) in enumerate(trials)
        ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("table", type=Path)
    parser.add_argument("--workers", type=int, choices=(1, 2, 3, 4), default=2)
    parser.add_argument("--flip", action="store_true", help="reverse the sign at each site")
    args = parser.parse_args()
    os.environ["GOROROBA_WORKERS"] = str(min(args.workers, parallel.workers()))
    with args.table.open("x") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow("ccd x y rate n shell_ends shell_path any_path".split())
        for field in ("14", "32"):
            for row in geometry(field, args.root / f"c{field}", args.flip):
                writer.writerow(row)
                handle.flush()
            print("complete", field, flush=True)
