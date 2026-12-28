"""Paired response to artificial TESS tracks. Inputs are the retained strips and narrow family ephemerides."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))

import blind_s19_ccd3_cross_score as cross  # noqa: E402
import blind_s19_cross_search as sources  # noqa: E402
import blind_search_ccd as engine  # noqa: E402

import parallel  # noqa: E402
from tess.selection import WIDTHS  # noqa: E402

CENTERS = {"59-1-4": (184, 1650), "73-1-3": (842, 1667)}
DISTANCES = (40, 80)
MARGIN = sources.KERNEL_HALF + max(WIDTHS) // 2


def patches(cube, path, half):
    """Return the pixel patches centered at the rounded positions. Reject any clipped footprint."""
    if path.shape != (len(cube), 2) or not np.isfinite(path).all():
        raise ValueError("invalid track")
    centers = np.rint(path).astype(int)
    if np.any(centers < half) or np.any(centers + half >= cube.shape[1:][::-1]):
        raise ValueError("insufficient margin")
    d = np.arange(-half, half + 1)
    return cube[
        np.arange(len(cube))[:, None, None], centers[:, 1, None, None] + d[:, None], centers[:, 0, None, None] + d
    ]


def spatial(patch, width):
    """Apply a full square median only where the injection kernel measures the response."""
    if width not in WIDTHS or not np.isfinite(patch).all():
        raise ValueError("invalid box or pixel support")
    offset = (max(WIDTHS) - width) // 2
    view = patch[:, offset:-offset, offset:-offset] if offset else patch
    boxes = np.lib.stride_tricks.sliding_window_view(view, (width, width), axis=(1, 2))
    border = MARGIN - sources.KERNEL_HALF
    return patch[:, border:-border, border:-border] - np.median(boxes, axis=(-2, -1))


def project(kernel, difference):
    if kernel.shape != difference.shape or not (np.isfinite(kernel).all() and np.isfinite(difference).all()):
        raise ValueError("mismatched response support")
    weight = float(np.sum(kernel * kernel))
    if not weight > 0:
        raise ValueError("empty kernel")
    return float(np.sum(kernel * difference) / weight)


def response_at_radius(original, planted, direct, path, radius):
    """Keep direct light. Retain the change in the fitted temporal background only within radius."""
    delta_background = direct - (planted - original)
    yy, xx = np.mgrid[-MARGIN : MARGIN + 1, -MARGIN : MARGIN + 1]
    x, y = (path - np.rint(path)).T
    distance = np.hypot(xx - x[:, None, None], yy - y[:, None, None])
    intervened = original + direct - np.where(distance <= radius, delta_background, 0.0)
    return spatial(intervened, 7) - spatial(original, 7)


def measure(cube, times, path, *, diagnose=False):
    """Refit both backgrounds after planting. Each comparison uses the intersection of valid bins."""
    images = (cube, sources.gaussian_inject(cube, path[None], 1.0, cross.KERNEL_SIGMA_PX))
    added = patches(images[1] - cube, path, sources.KERNEL_HALF)
    modes = []
    boxes = []
    for image in images:
        residual, _ = cross.strip_background(image, times, modes=30)
        modes.append(patches(residual, path, sources.KERNEL_HALF))
        base, _ = engine.clean_cube(
            image, times, t_max_days=3.0, min_side_samples=engine.MIN_SIDE_SAMPLES, variance_floor=engine.VARIANCE_FLOOR
        )
        boxes.append(patches(base, path, MARGIN))
    live = np.logical_and.reduce([np.isfinite(p).all((1, 2)) for p in modes + boxes])
    if live.sum() < len(times) * 0.5:
        raise ValueError("insufficient common support")
    kernel = added[live]
    if not np.allclose(kernel.sum((1, 2)), 1.0, atol=1e-4, rtol=0):
        raise ValueError("incomplete planted light")
    result = {"identity": project(kernel, kernel), "V2k30": project(kernel, modes[1][live] - modes[0][live])}
    for width in WIDTHS:
        result[str(width)] = project(kernel, spatial(boxes[1][live], width) - spatial(boxes[0][live], width))
    if diagnose:
        direct = patches(images[1] - cube, path, MARGIN)[live]
        for radius in (10, 5, 3, 2):
            difference = response_at_radius(boxes[0][live], boxes[1][live], direct, path[live], radius)
            result[f"7-radius-{radius}"] = project(kernel, difference)
    return live, result


def paired_inputs(task):
    """A common rectangle surrounds both tracks, with 12 pixels of spatial context."""
    root, family, key, dy = task
    directory = root / key
    origin = json.loads((directory / "origin.json").read_text())
    sector = int(key.split("-")[0])
    if (origin["sector"], origin["camera"], origin["ccd"]) != (sector, 1, int(key[-1])):
        raise ValueError("strip identity")
    xy = np.array(CENTERS[key]) + [0, dy] - [origin["column0"], origin["row0"]]
    wcs = cross.cd.load_wcs(directory)
    n = engine._unit(*wcs.all_pix2world(xy[None], 0)[0])
    t = np.load(directory / "time.npy")
    t0 = float((t[0] + t[-1]) / 2)
    table = cross.load_tables(family, {sector: t}, fetch=False)[0][sector]
    if table[0][0] > t.min() or table[0][-1] < t.max():
        raise ValueError("ephemeris coverage")
    pos = cross.cd.tess_at(table, np.r_[t, t0])
    paths = np.stack(
        [wcs.all_world2pix(engine.apparent_radec(t, pos[:-1], t0, pos[-1], n, d, np.zeros(3)), 0) for d in DISTANCES]
    )
    if not np.isfinite(paths).all():
        raise ValueError("nonfinite projection")
    lo = np.floor(paths.min((0, 1))).astype(int) - MARGIN
    hi = np.ceil(paths.max((0, 1))).astype(int) + MARGIN + 1
    full = np.load(directory / "cube.npy", mmap_mode="r")
    if len(full) != len(t) or (lo < 0).any() or (hi > full.shape[1:][::-1]).any():
        raise ValueError("insufficient strip")
    cut = full[:, lo[1] : hi[1], lo[0] : hi[0]]
    use = np.isfinite(cut).any((1, 2))
    cube = np.asarray(cut[use], float)
    if not np.isfinite(cube).all():
        raise ValueError("partial bin")
    return cube, t[use], paths[:, use] - lo


def pair(task):
    root, family, key, dy, diagnose = task
    cube, times, paths = paired_inputs((root, family, key, dy))
    (a, before), (b, after) = [measure(cube, times, path, diagnose=diagnose) for path in paths]
    if not np.array_equal(a, b) or any(not np.isfinite(v) or v <= 0 for v in before.values()):
        raise ValueError("invalid paired denominator")
    if not all(np.isfinite(v) for v in after.values()):
        raise ValueError("invalid paired numerator")
    return [(key, dy, int(a.sum()), k, before[k], after[k], after[k] / before[k]) for k in before]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("family", type=Path)
    parser.add_argument(
        "--diagnose", action="store_true", help="also isolate the temporal background around the injected track"
    )
    args = parser.parse_args()
    tasks = [(args.root, args.family, key, dy, args.diagnose) for key in CENTERS for dy in (-32, -16, 16, 32)]
    rows = parallel.ordered_map(pair, tasks, min_items=2)
    print("strip", "offset", "bins", "filter", "response40", "response80", "ratio", sep="\t")
    for group in rows:
        for row in group:
            print(*row, sep="\t")


if __name__ == "__main__":
    main()
