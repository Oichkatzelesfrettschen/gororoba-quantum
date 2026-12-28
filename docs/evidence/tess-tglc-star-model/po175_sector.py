"""Joint score and localization of 2018 PO175 in TESS sectors 19, 59, 73 and 86.

The record is PREDICTIONS-po175-sector-joint.md beside this file.  Every input
directory is an argument.  --calib holds the retained Horizons answers and the
sector 86 bins (wider86-bins.npz); --wide holds one strip directory per sector,
camera and CCD.  The images are opened data.

    reproduce --calib DIR --wide DIR --out OUT
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

# (dx, dy) of the displaced tracks in sectors 59 and 73.
AXIS = (-32, -24, -16, -8, 8, 16, 24, 32)
OFFSETS = np.asarray(list(product(AXIS, repeat=2)), dtype=float)
# The window of the Horizons table of each sector.
WINDOWS = {59: ("2022-11-25", "2022-12-30"), 73: ("2023-12-06", "2024-01-09")}
STRIPS = {59: "59-1-4", 73: "73-1-3"}
CROP_MARGIN = 60
EDGE_PX = 5


@dataclass
class Sector:
    """One epoch: the image cube, the bin times, the JPL track in cube pixels, the bins the registered score
    reads, the displaced (dx, dy) of its controls and, when a WCS is retained, pixels to arcsec east and north."""

    sector: int
    cube: np.ndarray
    times: np.ndarray
    track: np.ndarray
    bins: np.ndarray
    offsets: np.ndarray
    sky: np.ndarray | None


def cached_horizons(calib: Path, start: str, stop: str) -> np.ndarray:
    """The retained Horizons table; a missing file raises instead of querying."""
    from blind_s19_ccd3_ztf_identity import horizons

    path = calib / f"2018-PO175-500-95-{start}.json"
    if not path.is_file():
        raise FileNotFoundError(f"no retained Horizons answer {path.name}")
    if "Center body name: TESS (spacecraft) (-95)" not in path.read_text():
        raise ValueError("the Horizons answer has another observer")
    return horizons(calib, "500@-95", start, stop)


def load_strip(calib: Path, wide: Path, sector: int) -> Sector:
    """Sector 59 or 73: the crop around the JPL track with CROP_MARGIN px of context."""
    import json

    from blind_s19_cross_data import load_wcs
    from scipy.interpolate import CubicSpline

    table = cached_horizons(calib, *WINDOWS[sector])
    directory = wide / STRIPS[sector]
    origin = json.loads((directory / "origin.json").read_text())
    if (origin["sector"], origin["camera"]) != (sector, 1):
        raise ValueError("the strip is of another sector or camera")
    times = np.load(directory / "time.npy")
    wcs = load_wcs(directory)
    coord = CubicSpline(table[:, 0], table[:, 1:3], extrapolate=False)(times)
    pixels = wcs.all_world2pix(coord, 0)
    x, y = np.floor(pixels.min(0)).astype(int) - CROP_MARGIN
    end_x, end_y = np.ceil(pixels.max(0)).astype(int) + CROP_MARGIN + 1
    if min(x, y) < 0:
        raise ValueError("the crop leaves the strip")
    cube = np.load(directory / "cube.npy", mmap_mode="r")[:, y:end_y, x:end_x]
    live = np.isfinite(cube).any((1, 2))
    track = pixels[live] - [x, y]
    # Columns of sky are the arcsec east and north of one pixel step in x and in y at the track's middle.
    middle = pixels[live][live.sum() // 2]
    ra, dec = wcs.all_pix2world(middle + np.array([[0, 0], [1, 0], [0, 1]]), 0).T
    sky = 3600 * np.stack([(ra[1:] - ra[0]) * np.cos(np.radians(dec[0])), dec[1:] - dec[0]])
    return Sector(sector, np.array(cube[live], float), times[live], track, np.arange(live.sum()), OFFSETS, sky)


def load_86(calib: Path) -> Sector:
    """Sector 86 from the retained bins: the registered bins are the common support of the 65 footprints."""
    with np.load(calib / "wider86-bins.npz") as z:
        cube, times, track, grid, geo, live = (z[k] for k in ("cube", "t", "track", "grid", "geo", "live"))
    if (grid[0] != 0).any():
        raise ValueError("the first grid row is not the track itself")
    return Sector(86, cube, times, track, np.flatnonzero(geo)[live], grid[1:].astype(float), None)


def fields(cube: np.ndarray, times: np.ndarray) -> np.ndarray:
    """Per bin and pixel the clipped matched-filter numerator u and weight w, (bins, ny, nx, 2)."""
    import blind_s19_ccd3_cross_score as cs

    return cs.strip_images(cube, times).reshape(*cube.shape, 2)


def kappa() -> float:
    from tess.blind_search import huber_kappa

    return float(huber_kappa())


def sample(images: np.ndarray, track: np.ndarray, bins: np.ndarray, shifts: np.ndarray) -> np.ndarray:
    """(shifts, bins, 2) of the images at the rounded pixels of track + shift."""
    xy = np.rint(track[bins][None] + shifts[:, None]).astype(int)
    size = np.array(images.shape[1:3][::-1])
    if (xy < EDGE_PX).any() or (xy > size - 1 - EDGE_PX).any():
        raise ValueError("a footprint leaves the image")
    return images[bins[None], xy[..., 1], xy[..., 0]].astype(float)


def scores(uw: np.ndarray, scale: float) -> np.ndarray:
    """Sum of u over sqrt(scale * sum of w), per row of (rows, bins, 2)."""
    u, w = np.moveaxis(uw.sum(1), -1, 0)
    if not (w > 0).all():
        raise ValueError("a track has no weight")
    return u / np.sqrt(scale * w)


def reproduce(sector: Sector, images: np.ndarray, scale: float) -> dict[str, Any]:
    """The registered score of one sector, its two halves and its displaced tracks."""
    shifts = np.vstack([[0.0, 0.0], sector.offsets])
    uw = sample(images, sector.track, sector.bins, shifts)
    if sector.sector != 86 and not ((uw[..., 1] > 0).sum(1) >= 0.5 * len(sector.times)).all():
        raise ValueError("a track keeps under half of its bins")
    gap = int(np.diff(sector.times).argmax()) + 1
    value = scores(uw, scale)
    halves = [scores(uw[:, keep], scale)[0] for keep in (sector.bins < gap, sector.bins >= gap)]
    return {
        "sector": sector.sector,
        "score": float(value[0]),
        "half1": float(halves[0]),
        "half2": float(halves[1]),
        "bins": len(sector.bins),
        "controls": len(value) - 1,
        "at_least": int((value[1:] >= value[0]).sum()),
        "control_mean": float(value[1:].mean()),
        "control_sd": float(value[1:].std(ddof=1)),
        "control_scores": value[1:],
    }


def close_split(sector: Sector, images: np.ndarray, scale: float) -> dict[str, float]:
    """Sector 86 bins whose time reflection lies within 11 px of the track, against the other reflected bins."""
    n = len(sector.times)
    both = np.intersect1d(sector.bins, n - 1 - sector.bins)
    apart = np.linalg.norm(sector.track[both] - sector.track[::-1][both], axis=1) >= 11
    far = both[apart]
    close = both[~apart]
    total = sample(images, sector.track, sector.bins, np.zeros((1, 2)))[0].sum(0)
    part = sample(images, sector.track, close, np.zeros((1, 2)))[0].sum(0)
    return {
        "close_bins": len(close),
        "far_bins": len(far),
        "close_numerator_share": float(part[0] / total[0]),
        "far_score": float(scores(sample(images, sector.track, far, np.zeros((1, 2))), scale)[0]),
    }


def write_table(path: Path, header: tuple[str, ...], rows: list[tuple[Any, ...]]) -> None:
    def cell(value: Any) -> str:
        return f"{value:.6f}" if isinstance(value, float) else str(value)

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join("\t".join(map(cell, row)) + "\n" for row in [header, *rows]))


def reproduce_cmd(calib: Path, wide: Path, out: Path) -> None:
    keys = ("sector", "score", "half1", "half2", "bins", "controls", "at_least", "control_mean", "control_sd")
    rows, controls = [], []
    for number in (59, 73, 86):
        sector = load_86(calib) if number == 86 else load_strip(calib, wide, number)
        start = time.perf_counter()
        images = fields(sector.cube, sector.times)
        seconds = time.perf_counter() - start
        print(f"sector {number} cube {sector.cube.shape} filter seconds {seconds:.2f}", flush=True)
        result = reproduce(sector, images, kappa())
        rows.append(tuple(result[k] for k in keys))
        for index, (offset, value) in enumerate(zip(sector.offsets, result["control_scores"], strict=True)):
            controls.append((number, index, int(offset[0]), int(offset[1]), float(value)))
        print({k: result[k] for k in keys}, flush=True)
        if number == 86:
            print(close_split(sector, images, kappa()), flush=True)
    write_table(out / "reproduce.tsv", keys, rows)
    write_table(out / "displaced-scores.tsv", ("sector", "index", "dx", "dy", "score"), controls)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("reproduce")
    for name in ("--calib", "--wide", "--out"):
        one.add_argument(name, type=Path, required=True)
    args = parser.parse_args(argv)
    reproduce_cmd(args.calib, args.wide, args.out)


if __name__ == "__main__":
    main()
