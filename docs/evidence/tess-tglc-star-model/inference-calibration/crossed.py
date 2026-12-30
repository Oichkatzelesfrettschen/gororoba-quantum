"""Pair local blind searches before subtraction across the registered Sector 19 sites."""

from __future__ import annotations

import importlib
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates, median_filter

import parallel
from tess import blind_search as blind
from tess import moving_plants as mp
from tess import pixel_localization as px


def profile(cube):
    """Extract the brightest interior stellar peak from a separate site."""
    frame = np.median(np.where(np.isfinite(cube), cube, 0.0), axis=0)
    y, x = np.unravel_index(np.argmax(frame[6:-6, 6:-6]), frame[6:-6, 6:-6].shape)
    patch = frame[y : y + 13, x : x + 13]
    signal = np.maximum(patch - np.median(patch), 0.0)
    if not np.isfinite(signal).all() or signal.sum() <= 0:
        raise ValueError("missing stellar template")
    return signal / signal.sum()


def inject(path, star):
    delta = np.arange(-6, 7)
    y, x = np.indices(star.shape)
    center = np.stack([np.sum(star * x), np.sum(star * y)])
    nearest = np.rint(path).astype(int)
    offsets = center + nearest - path
    xx, yy = np.broadcast_arrays(delta + offsets[:, 0, None, None], delta[:, None] + offsets[:, 1, None, None])
    weights = map_coordinates(star, [yy, xx], order=1)
    frames = np.zeros((len(path), 57, 57))
    if np.any((nearest < 6) | (nearest > 50)):
        raise ValueError("clipped stamp")
    frames[
        np.arange(len(path))[:, None, None],
        nearest[:, 1, None, None] + delta[:, None],
        nearest[:, 0, None, None] + delta,
    ] = weights / weights.sum((1, 2), keepdims=True)
    return frames


def score(cube, t, paths):
    residual, var = blind.clean_cube(cube, t, t_max_days=3.0, min_side_samples=4, variance_floor=0.1)
    live = np.flatnonzero(np.isfinite(residual).all((1, 2)))
    if len(live) < 12:
        return None
    a = residual[live]
    a -= np.median(a, axis=1, keepdims=True)
    a -= median_filter(a, size=(1, 7, 7), mode="nearest")
    axis = np.arange(-mp.APERTURE_HALF, mp.APERTURE_HALF + 1)
    kernel = np.exp(-(axis[:, None] ** 2 + axis**2) / (2 * mp.SIGMA**2))
    f, w = blind.matched_filter(a[:, 3:-3, 3:-3], var[live, 3:-3, 3:-3], kernel / kernel.sum())
    tracks = paths[:, live] - 3
    robust = mp.select(blind.score_images(f, w), w, tracks)
    raw = mp.select(f, w, tracks)
    return robust, raw, live


def trial(job):
    cube, t, paths, high, labels, star = job
    baseline = score(cube, t, paths)
    if baseline is None:
        return None
    results = []
    for motion, phase in product(range(6), (0.0, 0.5)):
        truth = paths[motion] + phase
        source = inject(high[motion] + phase, star)
        binned = (
            np.add.reduceat(source, np.r_[0, np.flatnonzero(np.diff(labels)) + 1], axis=0)
            / np.bincount(labels)[:, None, None]
        )
        for factor in (0.65, 0.75, 4.0, 32.0):
            for empirical in (True, False):
                flux = mp.UNIT_FLUX * factor
                planted = cube + flux * binned if empirical else mp.plant(cube, truth, flux)
                measurement = score(planted, t, paths)
                if measurement is None:
                    raise ValueError("plant changed finite support")
                robust, raw, live = measurement

                def error(peak, paths=paths, live=live, truth=truth):
                    return float(np.sqrt(np.mean(np.sum((paths[peak[1], live] + peak[2] - truth[live]) ** 2, axis=1))))

                results.append((motion, factor, empirical, robust[0], error(robust), error(raw), raw[0]))
    return baseline[0][0], results


def run(root):
    sites = tuple(product((85, 853), range(129, 2048, 256)))
    times, cubes, wcs, inputs, epochs, _ = mp.read_pixels(root, sites=sites, retain=(0,))
    labels = np.repeat(np.arange(len(times)), [b["count"] for b in inputs["bins"]])
    sys.path.insert(0, str(mp.EVIDENCE))
    search = importlib.import_module("blind_search_s19")
    mid = (times[0] + times[-1]) / 2
    xyz = search.tess_positions(root / "stage2", 19, np.r_[times, mid])
    craft = search.tess_positions(root / "stage2", 19, np.r_[epochs, mid])
    jobs = []
    for i, center in enumerate(sites):
        low = mp.paths_at_site(center, wcs=wcs, times=times, xyz=xyz)
        high = px.project(center, wcs, np.r_[epochs, mid], craft, [(d, a, 0.0) for d, a in mp.MOTIONS])[:, :-1]
        jobs.append((cubes[i], times, low, high, labels, profile(cubes[i ^ 8])))
    rows = parallel.ordered_map(trial, jobs, min_items=2)
    usable = [row for row in rows if row is not None]
    if len(usable) < 2:
        raise ValueError("insufficient finite sites")
    cut = max(row[0] for row in usable)
    values = np.array([record for _, records in usable for record in records])
    report = {"sites": len(usable), "unplanted_max": cut}
    for factor, kind in product((0.65, 0.75, 4.0, 32.0), (False, True)):
        arm = values[(values[:, 1] == factor) & (values[:, 2] == kind)]
        detected = arm[:, 3] > cut
        hits = (arm[:, 5] <= 1) & detected
        report[f"{factor}_{'star' if kind else 'matched'}"] = {
            "scheduled": 192,
            "scored": len(arm),
            "detected": int(detected.sum()),
            "robust_hits": int(((arm[:, 4] <= 1) & detected).sum()),
            "raw_hits": int(hits.sum()),
            "switched_hits": int((detected & (np.where(arm[:, 6] > 10, arm[:, 5], arm[:, 4]) <= 1)).sum()),
            "raw_hits_by_motion": np.bincount(arm[hits, 0].astype(int), minlength=6).tolist(),
        }
    return report


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False))
