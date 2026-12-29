"""Joint score and localization of 2018 PO175 in TESS sectors 19, 59, 73 and 86.

The record is PREDICTIONS-po175-sector-joint.md beside this file.  Every input
directory is an argument.  --calib holds the retained Horizons answers and the
sector 86 bins (wider86-bins.npz); --wide holds one strip directory per sector,
camera and CCD.  The images are opened data.

    reproduce --calib DIR --wide DIR --out OUT
    joint --wide DIR --binned DIR --out OUT
    localize --calib DIR --wide DIR --out OUT
    explore --calib DIR --wide DIR --out OUT
    peaks --calib DIR --wide DIR --out OUT
    check --out OUT

reproduce gives the three registered scores.  joint adds sector 19; --binned holds the 3-hour binned camera 1
CCD 3 cube.  localize maps each later sector over position offsets and calibrates the error with planted
sources.  explore reads the fitted peaks bin by bin.  peaks keeps the peak position of each displaced map,
counts how many pass both rules, and keeps the pixel to sky scale of each sector.  po175_sector_orbit.py reads
the distance from the orbit.  check recomputes the joint numbers, every value of localize.json that the retained
tables determine, the displaced-map counts and the orbit distances, and holds each plant row to the registered
placement.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from functools import partial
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
# Sector 19: the Horizons window, the search core of the peak and the backgrounds searched.
WINDOW_19 = ("2019-11-26", "2019-12-26")
CORE = "5,7"
VARIANTS = ("V2k30", "V4", "V4k3", "V4k10")
PRIMARY = "V4"
# Maps: offsets of -MAP_HALF to MAP_HALF px in steps of MAP_STEP.
MAP_HALF = 5.0
MAP_STEP = 0.25
MAP_AXIS = np.arange(-MAP_HALF, MAP_HALF + MAP_STEP / 2, MAP_STEP)
GRID = np.asarray([(x, y) for y in MAP_AXIS for x in MAP_AXIS])
FIT_RADIUS = 2.0
EDGE_LIMIT = MAP_HALF - 1.0
MAX_REACHED = 3
FLUXES = (0.68, 1.36)
SIGMA_PSF = 0.8
PLANTS_PER_SET = 64
# The additive recurrence that places the planted sources; it draws no seed.
RECURRENCE = np.array([0.7548776662466927, 0.5698402909980532])
PLANT_HALF = 3.0
MIN_CALIBRATION = 16
COVERAGE = (0.55, 0.80)
SECTORS = (59, 73, 86)
# The retained tables hold 6 decimals; a value recomputed from them differs from the stored float by up to this.
TABLE_TOLERANCE = 1e-5
# The one value of localize.json that no retained table determines: two raw scores read from the sector 86 cube.
IMAGE_ONLY = ("close_bins",)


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


def sky_matrix(wcs: Any, middle: np.ndarray) -> np.ndarray:
    """Arcsec east (first row) and north (second row) of one pixel step in x and in y (columns) at middle."""
    ra, dec = wcs.all_pix2world(middle + np.array([[0, 0], [1, 0], [0, 1]]), 0).T
    return 3600 * np.stack([(ra[1:] - ra[0]) * np.cos(np.radians(dec[0])), dec[1:] - dec[0]])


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
    sky = sky_matrix(wcs, pixels[live][live.sum() // 2])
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


def load_filtered(calib: Path, wide: Path, number: int) -> tuple[Sector, np.ndarray]:
    sector = load_86(calib) if number == 86 else load_strip(calib, wide, number)
    return sector, fields(sector.cube, sector.times)


def filtered_sectors(calib: Path, wide: Path) -> dict[int, tuple[Sector, np.ndarray]]:
    """The three later sectors with their filtered images, one pool item a sector."""
    import parallel

    numbers = (59, 73, 86)
    found = parallel.ordered_map(partial(load_filtered, calib, wide), numbers, min_items=2)
    return dict(zip(numbers, found, strict=True))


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
    for number, (sector, images) in filtered_sectors(calib, wide).items():
        result = reproduce(sector, images, kappa())
        rows.append(tuple(result[k] for k in keys))
        for index, (offset, value) in enumerate(zip(sector.offsets, result["control_scores"], strict=True)):
            controls.append((number, index, int(offset[0]), int(offset[1]), float(value)))
        print({k: result[k] for k in keys}, flush=True)
        if number == 86:
            print(close_split(sector, images, kappa()), flush=True)
    write_table(out / "reproduce.tsv", keys, rows)
    write_table(out / "displaced-scores.tsv", ("sector", "index", "dx", "dy", "score"), controls)


def read_rows(path: Path) -> list[dict[str, str]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def core_maxima(path: Path) -> dict[str, float]:
    """The rank 1 snr of every core of a retained peak table."""
    found = {r["core"]: float(r["value"]) for r in read_rows(path) if r["rank"] == "1" and r["statistic"] == "snr"}
    if len(found) != 64:
        raise ValueError(f"{path.name} holds {len(found)} cores, not 64")
    return dict(sorted(found.items(), key=lambda item: tuple(map(int, item[0].split(",")))))


def margin(target: float, controls: np.ndarray) -> dict[str, float]:
    """The joint value J of a target, its margin over the controls in their standard deviations and the number
    of controls that reach it."""
    controls = np.asarray(controls, float)
    if len(controls) < 2 or not (np.isfinite(controls).all() and np.isfinite(target)):
        raise ValueError("a margin needs finite values and two controls")
    return {
        "J": float(target),
        "control_mean": float(controls.mean()),
        "control_sd": float(controls.std(ddof=1)),
        "control_max": float(controls.max()),
        "D": float((target - controls.mean()) / controls.std(ddof=1)),
        "at_least": int((controls >= target).sum()),
        "controls": len(controls),
    }


def joint_row(target: Sequence[float], c59: np.ndarray, c73: np.ndarray, c19: np.ndarray) -> dict[str, Any]:
    """Two sectors and three: target is (z19, z59, z73); control i pairs displaced offset i of sectors 59 and
    73 with c19[i].  The full row pairs every offset with every c19."""
    z19, z59, z73 = target
    pair = c59 + c73
    two = margin((z59 + z73) / np.sqrt(2), pair / np.sqrt(2))
    three = margin((z19 + z59 + z73) / np.sqrt(3), (c19 + pair) / np.sqrt(3))
    # A constant column pairs once: repeating the same values shrinks the sample standard deviation.
    first = c19[:1] if np.ptp(c19) == 0 else c19
    full = margin((z19 + z59 + z73) / np.sqrt(3), (first[:, None] + pair[None]).ravel() / np.sqrt(3))
    # A tie is not growth: under a constant control column a target at that constant ties exactly.
    grows = three["D"] - two["D"] > 1e-9 and three["at_least"] == 0
    return {"z19": float(z19), "two": two, "three": three, "all_pairings": full, "grows": bool(grows)}


def standardized(rows: list[dict[str, str]], displaced: list[dict[str, str]], sector: int) -> tuple[float, np.ndarray]:
    """z of a sector's track and of its displaced tracks, from reproduce.tsv and displaced-scores.tsv."""
    (row,) = [r for r in rows if int(r["sector"]) == sector]
    values = np.array([float(r["score"]) for r in displaced if int(r["sector"]) == sector])
    mean, sd = values.mean(), values.std(ddof=1)
    return float((float(row["score"]) - mean) / sd), (values - mean) / sd


def noise_reading(
    target: Sequence[float], c59: np.ndarray, c73: np.ndarray, maxima: np.ndarray
) -> dict[str, float | int]:
    """What the growth rule does with noise in sector 19 under the single-core controls: the z19 at which D3
    equals D2, and how many of the reversed core maxima pass the rule when each stands for z19."""
    _, z59, z73 = target
    row = joint_row((0.0, z59, z73), c59, c73, maxima)
    three, two = row["three"], row["two"]
    at_d2 = np.sqrt(3) * (three["control_mean"] + two["D"] * three["control_sd"]) - z59 - z73
    grow = sum(joint_row((value, z59, z73), c59, c73, maxima)["grows"] for value in maxima)
    return {"z19_at_d2": float(at_d2), "core_maxima_that_grow": int(grow), "core_maxima": len(maxima)}


def joint_record(out: Path, evidence: Path) -> dict[str, Any]:
    """Part A from the retained tables alone."""
    rows = read_rows(out / "reproduce.tsv")
    displaced = read_rows(out / "displaced-scores.tsv")
    z59, c59 = standardized(rows, displaced, 59)
    z73, c73 = standardized(rows, displaced, 73)
    z19_jpl, c19_jpl = standardized(read_rows(out / "sector19.tsv"), read_rows(out / "sector19-displaced.tsv"), 19)
    forward = {v: core_maxima(evidence / v / "peaks-forward.tsv.gz")[CORE] for v in VARIANTS}
    reverse = {v: np.array(list(core_maxima(evidence / v / "peaks-reverse.tsv.gz").values())) for v in VARIANTS}
    primary = reverse[PRIMARY]
    over_four = np.max([reverse[v] for v in VARIANTS], axis=0)
    versions = {
        "core": (forward[PRIMARY], primary),
        "backgrounds": (max(forward.values()), over_four),
        "detector": (forward[PRIMARY], np.full(64, primary.max())),
        "unselected_controls": (forward[PRIMARY], c19_jpl),
        "unselected": (z19_jpl, c19_jpl),
    }
    # The largest reversed value that the controls of a version draw on; a track without a search has none.
    noise = {
        "core": float(primary.max()),
        "backgrounds": float(over_four.max()),
        "detector": float(primary.max()),
        "unselected_controls": float(primary.max()),
    }
    # The one version added after the reading: both choices, the core and the background, as one constant.
    both = np.full(64, over_four.max())
    noisy = {name: joint_row((z, z59, z73), c59, c73, versions[name][1]) for name, z in noise.items()}
    noisy["backgrounds_detector"] = joint_row((float(over_four.max()), z59, z73), c59, c73, both)
    return {
        "noise_maximum": noisy,
        "noise_in_core_controls": noise_reading((forward[PRIMARY], z59, z73), c59, c73, primary),
        "backgrounds_detector": joint_row((max(forward.values()), z59, z73), c59, c73, both),
        "z": {"59": z59, "73": z73, "19_jpl": z19_jpl},
        "forward_core_5_7": forward,
        "reversed_maxima": {
            v: {"median": float(np.median(m)), "sd": float(m.std(ddof=1)), "max": float(m.max())}
            for v, m in reverse.items()
        },
        "versions": {name: joint_row((z, z59, z73), c59, c73, c) for name, (z, c) in versions.items()},
    }


def load_19(wide: Path, binned: Path) -> Sector:
    """Sector 19: the crop of the binned CCD around the JPL track, clipped at the image border."""
    from astropy.io import fits
    from blind_s19_ccd3_ztf_identity import horizons
    from scipy.interpolate import CubicSpline

    from tess.ffi_field import frame_wcs

    cache = wide / "ztf"
    path = cache / f"2018-PO175-500-95-{WINDOW_19[0]}.json"
    if not path.is_file():
        raise FileNotFoundError(f"no retained Horizons answer {path.name}")
    table = horizons(cache, "500@-95", *WINDOW_19)
    record = json.loads((binned / "bins.json").read_text())
    (c0, _), (r0, _) = record["columns"], record["rows"]
    times = np.load(binned / "time.npy")
    wcs = frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    coord = CubicSpline(table[:, 0], table[:, 1:3], extrapolate=False)(times)
    pixels = wcs.all_world2pix(coord, 0) - [c0 - 1, r0 - 1]
    flux = np.load(binned / "flux.npy", mmap_mode="r")
    size = np.array(flux.shape[1:][::-1])
    x, y = np.maximum(np.floor(pixels.min(0)).astype(int) - CROP_MARGIN, 0)
    end_x, end_y = np.minimum(np.ceil(pixels.max(0)).astype(int) + CROP_MARGIN + 1, size)
    cube = np.array(flux[:, y:end_y, x:end_x], float)
    live = np.isfinite(cube).any((1, 2))
    track = pixels[live] - [x, y]
    print("sector 19 track, binned pixel at mid sector", np.round(pixels[len(pixels) // 2], 2), flush=True)
    return Sector(19, cube[live], times[live], track, np.arange(live.sum()), OFFSETS, None)


def joint_cmd(wide: Path, binned: Path, out: Path) -> None:
    sector = load_19(wide, binned)
    images = fields(sector.cube, sector.times)
    result = reproduce(sector, images, kappa())
    keys = ("sector", "score", "half1", "half2", "bins", "controls", "at_least", "control_mean", "control_sd")
    write_table(out / "sector19.tsv", keys, [tuple(result[k] for k in keys)])
    write_table(
        out / "sector19-displaced.tsv",
        ("sector", "index", "dx", "dy", "score"),
        [
            (19, i, int(d[0]), int(d[1]), float(v))
            for i, (d, v) in enumerate(zip(sector.offsets, result["control_scores"], strict=True))
        ],
    )
    record = joint_record(out, HERE / "blind-s19-ccd3")
    record["sha256"] = {name: digest(binned / name) for name in ("flux.npy", "time.npy", "wcs.txt")}
    write_json(out / "joint.json", record)
    print(json.dumps(record, indent=1), flush=True)


def digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_json(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n")


def footprint_bins(sector: Sector, images: np.ndarray, at: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The registered bins whose footprint stays inside the image at every shift, with their (shifts, bins, 2)
    pixels."""
    xy = np.rint(sector.track[sector.bins][None] + at[:, None]).astype(int)
    size = np.array(images.shape[1:3][::-1])
    inside = ((xy >= EDGE_PX) & (xy <= size - 1 - EDGE_PX)).all(axis=(0, 2))
    return sector.bins[inside], xy[:, inside]


def map_support(sector: Sector, images: np.ndarray, center: np.ndarray, shifts: np.ndarray) -> np.ndarray:
    """The footprint bins of one map that also have weight at every shift."""
    bins, at = footprint_bins(sector, images, center + shifts)
    live = (images[bins[None], at[..., 1], at[..., 0], 1] > 0).all(0)
    bins = bins[live]
    if len(bins) < 0.5 * len(sector.bins):
        raise ValueError("a map keeps under half of the registered bins")
    return bins


def map_scores(
    sector: Sector, images: np.ndarray, center: np.ndarray, scale: float, at: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray, int]:
    """Raw scores of the grid around center (and at one further shift), over one common support."""
    shifts = GRID if at is None else np.vstack([GRID, at])
    bins = map_support(sector, images, center, shifts)
    values = scores(sample(images, sector.track, bins, center + shifts), scale)
    further = values[len(GRID) :]
    return values[: len(GRID)], further, len(bins)


def fit_peak(z: np.ndarray, grid: np.ndarray = GRID) -> dict[str, Any]:
    """The largest value of a map, the weighted centroid of the points within FIT_RADIUS of it and their rms
    distance from the centroid, and whether the peak lies beyond EDGE_LIMIT."""
    best = int(np.argmax(z))
    top = float(z[best])
    near = (np.linalg.norm(grid - grid[best], axis=1) <= FIT_RADIUS + 1e-9) & (z > 0)
    if near.any():
        weight = np.exp((z[near] ** 2 - top**2) / 2)
        position = (weight[:, None] * grid[near]).sum(0) / weight.sum()
        spread = np.sqrt((weight * ((grid[near] - position) ** 2).sum(1)).sum() / weight.sum())
    else:
        position, spread = grid[best], MAP_HALF
    return {
        "zmax": top,
        "peak": [float(v) for v in grid[best]],
        "position": [float(v) for v in position],
        "sigma": float(max(spread, MAP_STEP)),
        "edge": bool((np.abs(grid[best]) > EDGE_LIMIT).any()),
    }


def reached(zmax: float, displaced: np.ndarray) -> int:
    return int((np.asarray(displaced) >= zmax).sum())


def passes(edge: bool, count: int) -> bool:
    return not edge and count <= MAX_REACHED


def plant_set(index: int) -> str:
    """Set A takes plants 1 to PLANTS_PER_SET and calibrates K; set B reads the coverage."""
    return "A" if index <= PLANTS_PER_SET else "B"


def placement(index: int) -> tuple[int, np.ndarray]:
    """Displaced center and sub-pixel shift of plant k = 1, 2, ..."""
    shift = 2 * PLANT_HALF * np.modf(index * RECURRENCE)[0] - PLANT_HALF
    return (index - 1) % 64, shift


class Filter:
    """The filter of fields() for a cube that differs from a stored one in a few pixels: the per-pixel background
    is redone on the box of those pixels and every later step on the whole cube."""

    def __init__(self, cube: np.ndarray, times: np.ndarray) -> None:
        self.cube, self.times = cube, times
        self.residual = self.clean(cube)

    def clean(self, cube: np.ndarray) -> np.ndarray:
        import blind_search_ccd as ccd

        from tess.blind_search import clean_cube

        floor, side = ccd.VARIANCE_FLOOR, ccd.MIN_SIDE_SAMPLES
        return np.asarray(clean_cube(cube, self.times, min_side_samples=side, variance_floor=floor)[0])

    def __call__(self, cube: np.ndarray) -> np.ndarray:
        import blind_s19_ccd3_cross_score as cs
        import blind_s19_cross_search as xs

        from tess.blind_search import matched_filter, score_images

        changed = ((cube != self.cube) & np.isfinite(cube)).any(0)
        residual = self.residual.copy()
        if changed.any():
            rows, columns = np.nonzero(changed)
            box = (slice(None), slice(rows.min(), rows.max() + 1), slice(columns.min(), columns.max() + 1))
            residual[box] = self.clean(cube[box])
        flat = np.nan_to_num(residual).reshape(len(self.times), -1)
        # The left singular vectors of flat are the eigenvectors of its bin-by-bin Gram matrix.
        vectors = np.linalg.eigh(flat @ flat.T)[1][:, ::-1][:, : cs.MODES]
        flat = flat - vectors @ (vectors.T @ flat)
        residual = np.where(np.isfinite(residual), flat.reshape(residual.shape), np.nan)
        variance = pixel_variance(residual)
        f, w = matched_filter(residual, variance, xs.gaussian_kernel(cs.KERNEL_SIGMA_PX))
        return np.stack([score_images(f, w), w], axis=-1).astype(np.float32)


def pixel_variance(residual: np.ndarray) -> np.ndarray:
    """blind_search_ccd.pixel_variance with np.median for the pixels finite in every bin, which np.nanmedian
    reads one at a time."""
    import blind_search_ccd as ccd

    from tess.blind_search import MAD_TO_SIGMA

    flat = residual.reshape(len(residual), -1)
    scale = np.full(flat.shape[1], np.nan)
    full = np.isfinite(flat).all(0)
    for keep, median in ((full, np.median), (np.isfinite(flat).any(0) & ~full, np.nanmedian)):
        if keep.any():
            part = flat[:, keep]
            scale[keep] = MAD_TO_SIGMA * median(np.abs(part - median(part, 0)), 0)
    variance = (scale * scale).reshape(residual.shape[1:])
    positive = variance[np.isfinite(variance) & (variance > 0)]
    if positive.size == 0:
        raise ValueError("no pixel has a positive variance")
    variance = np.maximum(np.nan_to_num(variance, nan=np.inf), ccd.VARIANCE_FLOOR * float(np.median(positive)))
    return np.where(np.isfinite(residual), variance[None], np.nan)


@dataclass
class DisplacedMap:
    """The peak of the z map around one displaced center and its bins; a callable for parallel.py."""

    sector: Sector
    images: np.ndarray
    mean: float
    sd: float
    scale: float

    def __call__(self, center: np.ndarray) -> tuple[dict[str, Any], int]:
        values, _, used = map_scores(self.sector, self.images, center, self.scale)
        return fit_peak((values - self.mean) / self.sd), used


@dataclass
class Plant:
    """One planted source, its map and the reading of that map; a module-level callable for parallel.py."""

    sector: Sector
    filtered: Filter
    centers: np.ndarray
    mean: float
    sd: float
    displaced: np.ndarray
    scale: float

    def __call__(self, item: tuple[float, int]) -> dict[str, Any]:
        import blind_s19_cross_search as xs

        flux, index = item
        number, shift = placement(index)
        center = self.centers[number]
        track = self.sector.track + center + shift
        images = self.filtered(xs.gaussian_inject(self.sector.cube, track[None], flux, SIGMA_PSF))
        raw, at, bins = map_scores(self.sector, images, center, self.scale, shift[None])
        fit = fit_peak((raw - self.mean) / self.sd)
        count = reached(fit["zmax"], self.displaced)
        return {
            "sector": self.sector.sector,
            "set": plant_set(index),
            "k": index,
            "flux": flux,
            "center": number,
            "dx": float(shift[0]),
            "dy": float(shift[1]),
            "bins": bins,
            "zmax": fit["zmax"],
            "x": fit["position"][0],
            "y": fit["position"][1],
            "sigma": fit["sigma"],
            "edge": int(fit["edge"]),
            "reached": count,
            "passes": int(passes(fit["edge"], count)),
            "z_true": float((at[0] - self.mean) / self.sd),
        }


def calibrate(plants: list[dict[str, Any]]) -> dict[str, Any]:
    """K from the localized set A plants and the coverage of the localized set B plants."""
    ratios: dict[str, list[float]] = {"A": [], "B": []}
    for row in plants:
        if int(row["passes"]):
            miss = np.hypot(float(row["x"]) - float(row["dx"]), float(row["y"]) - float(row["dy"]))
            ratios[row["set"]].append(miss / float(row["sigma"]))
    count = {name: len(values) for name, values in ratios.items()}
    if min(count.values()) < MIN_CALIBRATION:
        return {"calibrated": False, "set_a": count["A"], "set_b": count["B"], "K": None, "coverage": None}
    k = float(np.percentile(ratios["A"], 68))
    share = float(np.mean(np.array(ratios["B"]) <= k))
    good = bool(COVERAGE[0] <= share <= COVERAGE[1])
    return {"calibrated": good, "set_a": count["A"], "set_b": count["B"], "K": k, "coverage": share}


def verdict(
    target: dict[str, Any], displaced: np.ndarray, plants: list[dict[str, Any]], z: np.ndarray
) -> dict[str, Any]:
    """The registered reading of one sector from its target map, displaced maxima and plants."""
    count = reached(target["zmax"], displaced)
    fit = calibrate(plants)
    found = passes(target["edge"], count) and fit["calibrated"]
    record: dict[str, Any] = {**target, "reached": count, "passes_rules": passes(target["edge"], count), **fit}
    record["localized"] = bool(found)
    record["radius_px"] = fit["K"] * target["sigma"] if fit["K"] is not None else None
    record["offset_px"] = float(np.hypot(*target["position"]))
    record["plants"] = {}
    for flux in FLUXES:
        chosen = [r for r in plants if float(r["flux"]) == flux]
        floor = float(np.percentile([float(r["z_true"]) for r in chosen], 5))
        kept = z >= floor
        record["plants"][f"{flux}"] = {
            "count": len(chosen),
            "localized_share": float(np.mean([int(r["passes"]) for r in chosen])),
            "median_z_true": float(np.median([float(r["z_true"]) for r in chosen])),
            "q05": floor,
            "excluded_share": float(1 - kept.mean()),
            "excluded_on_track": bool(not kept[np.argmin(np.linalg.norm(GRID, axis=1))]),
        }
    return record


def localize_cmd(calib: Path, wide: Path, out: Path) -> None:
    import parallel

    record: dict[str, Any] = {"sectors": {}}
    plant_rows: list[dict[str, Any]] = []
    displaced_rows: list[tuple[Any, ...]] = []
    map_rows: list[tuple[Any, ...]] = []
    scale = kappa()
    for number, (sector, images) in filtered_sectors(calib, wide).items():
        start = time.perf_counter()
        registered = reproduce(sector, images, scale)
        mean, sd = registered["control_mean"], registered["control_sd"]
        raw, _, bins = map_scores(sector, images, np.zeros(2), scale)
        z = (raw - mean) / sd
        target = fit_peak(z)
        around = parallel.ordered_map(DisplacedMap(sector, images, mean, sd, scale), list(sector.offsets))
        maxima = [fit["zmax"] for fit, _ in around]
        for index, (center, (fit, used)) in enumerate(zip(sector.offsets, around, strict=True)):
            displaced_rows.append((number, index, int(center[0]), int(center[1]), fit["zmax"], used))
        filtered = Filter(sector.cube, sector.times)
        np.testing.assert_allclose(filtered(sector.cube), images, rtol=1e-4, atol=1e-4)
        _, shift = placement(1)
        import blind_s19_cross_search as xs

        trial = xs.gaussian_inject(sector.cube, (sector.track + sector.offsets[0] + shift)[None], FLUXES[0], SIGMA_PSF)
        np.testing.assert_allclose(filtered(trial), fields(trial, sector.times), rtol=1e-4, atol=1e-4)
        work = Plant(sector, filtered, sector.offsets, mean, sd, np.array(maxima), scale)
        items = [(flux, k) for flux in FLUXES for k in range(1, 2 * PLANTS_PER_SET + 1)]
        plants = parallel.ordered_map(work, items)
        plant_rows += plants
        reading = verdict(target, np.array(maxima), plants, z)
        reading["bins"] = bins
        reading["displaced_maximum"] = {"median": float(np.median(maxima)), "max": float(max(maxima))}
        reading["z_on_track"] = float((registered["score"] - mean) / sd)
        if sector.sky is not None:
            east, north = sector.sky @ np.array(target["position"])
            reading["offset_arcsec_east_north"] = [float(east), float(north)]
        if number == 86:
            reading["close_bins"] = split_at(sector, images, np.array(target["position"]), scale)
        record["sectors"][str(number)] = reading
        map_rows += [(number, float(g[0]), float(g[1]), float(v)) for g, v in zip(GRID, z, strict=True)]
        print(number, json.dumps(reading), "seconds", round(time.perf_counter() - start), flush=True)
    keys = tuple(plant_rows[0])
    write_table(out / "plants.tsv", keys, [tuple(r[k] for k in keys) for r in plant_rows])
    write_table(out / "displaced-maps.tsv", ("sector", "index", "dx", "dy", "zmax", "bins"), displaced_rows)
    write_gzip(out / "target-maps.tsv.gz", ("sector", "x", "y", "z"), map_rows)
    write_json(out / "localize.json", record)


def split_at(sector: Sector, images: np.ndarray, position: np.ndarray, scale: float) -> dict[str, float]:
    """Sector 86 at its fitted position: the raw score of the close bins and of all the others."""
    n = len(sector.times)
    both = np.intersect1d(sector.bins, n - 1 - sector.bins)
    close = both[np.linalg.norm(sector.track[both] - sector.track[::-1][both], axis=1) < 11]
    rest = np.setdiff1d(sector.bins, close)
    parts = {"close": close, "rest": rest}
    return {
        name: float(scores(sample(images, sector.track, bins, position[None]), scale)[0])
        for name, bins in parts.items()
    }


def profile_at(sector: Sector, images: np.ndarray, position: np.ndarray, scale: float) -> dict[str, float]:
    """One position of a map bin by bin: raw score, the halves about the longest gap, the share of the numerator
    in the five largest bins and the share of bins with a positive numerator."""
    bins = map_support(sector, images, np.zeros(2), position[None])
    uw = sample(images, sector.track, bins, position[None])
    gap = int(np.diff(sector.times).argmax()) + 1
    u = uw[0, :, 0]
    return {
        "score": float(scores(uw, scale)[0]),
        "half1": float(scores(uw[:, bins < gap], scale)[0]),
        "half2": float(scores(uw[:, bins >= gap], scale)[0]),
        "bins": len(bins),
        "top5_numerator_share": float(np.sort(u)[-5:].sum() / u.sum()),
        "positive_bin_share": float((u[uw[0, :, 1] > 0] > 0).mean()),
    }


def reversed_track(sector: Sector, images: np.ndarray, position: np.ndarray, scale: float) -> dict[str, float]:
    """Raw scores at one offset of the track and of the track run backwards in time, on the registered bins
    where the two lie 11 px apart or more.  A source that moves with the track loses its score backwards."""
    back = sector.track[::-1]
    apart = np.linalg.norm(sector.track - back, axis=1) >= 11
    bins = sector.bins[apart[sector.bins] & apart[::-1][sector.bins]]
    uw = [sample(images, track, bins, position[None]) for track in (sector.track, back)]
    keep = (uw[0][0, :, 1] > 0) & (uw[1][0, :, 1] > 0)
    forward, backward = (float(scores(part[:, keep], scale)[0]) for part in uw)
    return {"bins": int(keep.sum()), "forward": forward, "backward": backward}


def row_cut(sector: Sector, images: np.ndarray, y: float, mean: float, sd: float, scale: float) -> dict[str, Any]:
    """z along x from -30 to 30 px at a fixed y, on the registered bins: structure along the track's rows stays
    high over many x, a source that moves with the track only within its width."""
    shifts = np.array([(x, y) for x in range(-30, 31)], float)
    bins = map_support(sector, images, np.zeros(2), shifts)
    z = (scores(sample(images, sector.track, bins, shifts), scale) - mean) / sd
    best = int(z.argmax())
    return {
        "best_x": float(shifts[best, 0]),
        "best_z": float(z[best]),
        "columns_at_or_above_half_best": int((z >= z[best] / 2).sum()),
        "z": [round(float(v), 3) for v in z],
    }


def coverage_by_flux(plants: list[dict[str, str]], k: float | None) -> dict[str, dict[str, float | None]]:
    """Share of the localized set B plants of each flux within k sigma, None without a calibration or a plant."""
    found: dict[str, dict[str, float | None]] = {}
    for flux in FLUXES:
        rows = [r for r in plants if float(r["flux"]) == flux and r["set"] == "B" and int(r["passes"])]
        coverage = None
        if k is not None and rows:
            inside = [
                np.hypot(float(r["x"]) - float(r["dx"]), float(r["y"]) - float(r["dy"])) <= k * float(r["sigma"])
                for r in rows
            ]
            coverage = float(np.mean(inside))
        found[f"{flux}"] = {"count": len(rows), "coverage": coverage}
    return found


@dataclass
class WeightEffect:
    """The footprint bins and the kept bins of the map around one center and the largest change of a raw score
    between the two; a callable for parallel.py."""

    sector: Sector
    images: np.ndarray
    scale: float

    def __call__(self, center: np.ndarray) -> tuple[int, int, float]:
        every, _ = footprint_bins(self.sector, self.images, center + GRID)
        kept = map_support(self.sector, self.images, center, GRID)
        both = [scores(sample(self.images, self.sector.track, b, center + GRID), self.scale) for b in (every, kept)]
        return len(every), len(kept), float(np.abs(both[0] - both[1]).max())


def weight_requirement(sector: Sector, images: np.ndarray, scale: float) -> dict[str, float]:
    """What the weight requirement of map_support does: the bins of the target map without and with it, and the
    largest change of a raw score over the grids of the target map and the displaced maps."""
    import parallel

    centers = list(np.vstack([[0.0, 0.0], sector.offsets]))
    found = parallel.ordered_map(WeightEffect(sector, images, scale), centers)
    return {
        "footprint_bins": found[0][0],
        "map_bins": found[0][1],
        "max_score_change": max(change for _, _, change in found),
    }


def explore_cmd(calib: Path, wide: Path, out: Path) -> None:
    """Exploratory, after the verdicts: the profile of each fitted peak, and the sky offset of the sector 59
    peak read in sector 73, whose track the same orbit fit gives."""
    reading = json.loads((out / "localize.json").read_text())["sectors"]
    scale = kappa()
    loaded = filtered_sectors(calib, wide)
    sectors = {number: sector for number, (sector, _) in loaded.items()}
    images = {number: filtered for number, (_, filtered) in loaded.items()}
    record: dict[str, Any] = {}
    plants = read_rows(out / "plants.tsv")
    table = read_rows(out / "reproduce.tsv")
    for number, sector in sectors.items():
        position = np.array(reading[str(number)]["position"])
        (row,) = [r for r in table if r["sector"] == str(number)]
        record[str(number)] = {
            "at_peak": profile_at(sector, images[number], position, scale),
            "on_track": profile_at(sector, images[number], np.zeros(2), scale),
            "backwards_at_peak": reversed_track(sector, images[number], position, scale),
            "backwards_on_track": reversed_track(sector, images[number], np.zeros(2), scale),
            "row_of_peak": row_cut(
                sector,
                images[number],
                reading[str(number)]["peak"][1],
                float(row["control_mean"]),
                float(row["control_sd"]),
                scale,
            ),
            "weight_requirement": weight_requirement(sector, images[number], scale),
            "coverage_by_flux": coverage_by_flux(
                [r for r in plants if r["sector"] == str(number)], reading[str(number)]["K"]
            ),
        }
    sky59, sky73 = sectors[59].sky, sectors[73].sky
    if sky59 is None or sky73 is None:
        raise ValueError("a sector lacks its pixel to sky matrix")
    pixels = np.linalg.solve(sky73, sky59 @ np.array(reading["59"]["position"]))
    (registered,) = [r for r in read_rows(out / "reproduce.tsv") if r["sector"] == "73"]
    mean, sd = float(registered["control_mean"]), float(registered["control_sd"])
    near = pixels + GRID[np.linalg.norm(GRID, axis=1) <= 1.0]
    bins = map_support(sectors[73], images[73], np.zeros(2), near)
    values = (scores(sample(images[73], sectors[73].track, bins, np.vstack([pixels, near])), scale) - mean) / sd
    record["sector59_offset_in_73"] = {
        "pixels": [float(v) for v in pixels],
        "z": float(values[0]),
        "max_z_within_1px": float(values[1:].max()),
    }
    write_json(out / "explore.json", record)
    print(json.dumps(record, indent=1))


def check_placement(rows: list[dict[str, str]]) -> None:
    """The plants of one sector are k = 1 to 2 * PLANTS_PER_SET at each flux, each with its set, center and shift."""
    wanted = set(product(FLUXES, range(1, 2 * PLANTS_PER_SET + 1)))
    if {(float(r["flux"]), int(r["k"])) for r in rows} != wanted:
        raise ValueError("the plants differ from the registered fluxes and indices")
    for row in rows:
        number, shift = placement(int(row["k"]))
        miss = np.abs(shift - [float(row["dx"]), float(row["dy"])]).max()
        if (row["set"], int(row["center"])) != (plant_set(int(row["k"])), number) or miss > 1e-6:
            raise ValueError(f"plant {row['k']} differs from the registered placement")


def false_localization(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Of the displaced maps of one sector, those that pass both rules when each is ranked against the others, and
    how far the maps overlap.  A map spans 2 * MAP_HALF px, so two maps whose centers differ by less than that on
    both axes share pixels."""
    zmax = np.array([float(r["zmax"]) for r in rows])
    centers = np.array([(float(r["dx"]), float(r["dy"])) for r in rows])
    edge = [bool(int(r["edge"])) for r in rows]
    passed = [passes(edge[i], reached(zmax[i], np.delete(zmax, i))) for i in range(len(rows))]
    near = (np.abs(centers[:, None] - centers[None]) < 2 * MAP_HALF).all(2)
    neighbors = near.sum(1) - 1
    return {
        "maps": len(rows),
        "edge": int(sum(edge)),
        "pass_both": int(sum(passed)),
        "overlap_target": int((np.abs(centers) < 2 * MAP_HALF).all(1).sum()),
        "neighbors_min": int(neighbors.min()),
        "neighbors_median": float(np.median(neighbors)),
        "neighbors_max": int(neighbors.max()),
    }


def displaced_reading(rows: list[dict[str, str]]) -> dict[str, Any]:
    """false_localization of each sector's rows of displaced-peaks.tsv."""
    return {str(n): false_localization([r for r in rows if int(r["sector"]) == n]) for n in SECTORS}


def peaks_cmd(calib: Path, wide: Path, out: Path) -> None:
    """Exploratory, after the verdicts: the displaced maps again, with their peak positions, and the pixel to sky
    scale of each sector.  The recomputed maxima must equal the retained ones."""
    import parallel

    scale = kappa()
    table = read_rows(out / "reproduce.tsv")
    retained = read_rows(out / "displaced-maps.tsv")
    rows: list[tuple[Any, ...]] = []
    geometry: dict[str, Any] = {}
    for number, (sector, images) in filtered_sectors(calib, wide).items():
        (row,) = [r for r in table if int(r["sector"]) == number]
        work = DisplacedMap(sector, images, float(row["control_mean"]), float(row["control_sd"]), scale)
        around = parallel.ordered_map(work, list(sector.offsets))
        stored = np.array([float(r["zmax"]) for r in retained if int(r["sector"]) == number])
        miss = float(np.abs(np.array([fit["zmax"] for fit, _ in around]) - stored).max())
        if miss > TABLE_TOLERANCE:
            raise ValueError(f"sector {number} displaced maxima differ from the retained ones by {miss}")
        print(f"sector {number} largest difference from the retained maxima {miss:.2g}", flush=True)
        for index, (center, (fit, _)) in enumerate(zip(sector.offsets, around, strict=True)):
            x, y = fit["peak"]
            rows.append((number, index, int(center[0]), int(center[1]), fit["zmax"], x, y, int(fit["edge"])))
        middle = float(sector.times[len(sector.times) // 2])
        geometry[str(number)] = {"middle_btjd": middle}
        if sector.sky is None:
            geometry["86"]["arcsec_per_px"] = track_scale(calib, sector)
        else:
            geometry[str(number)]["sky"] = sector.sky.tolist()
            geometry[str(number)]["arcsec_per_px"] = float(np.sqrt(abs(np.linalg.det(sector.sky))))
    keys = ("sector", "index", "dx", "dy", "zmax", "peak_x", "peak_y", "edge")
    write_table(out / "displaced-peaks.tsv", keys, rows)
    write_json(out / "geometry.json", {"sectors": geometry})
    reading = displaced_reading(read_rows(out / "displaced-peaks.tsv"))
    write_json(out / "displaced-reading.json", {"sectors": reading})
    print(json.dumps({"geometry": geometry, "displaced": reading}, indent=1), flush=True)


def track_scale(calib: Path, sector: Sector) -> float:
    """Arcsec per pixel of sector 86, which retains no WCS: the sky length of the Horizons track over the pixel
    length of the same track in the cube, between the first and last bin."""
    from blind_s19_ccd3_ztf_identity import horizons
    from scipy.interpolate import CubicSpline

    start = "2024-11-18"
    if not (calib / f"2018-PO175-500-95-{start}.json").is_file():
        raise FileNotFoundError("no retained Horizons answer for sector 86")
    table = horizons(calib, "500@-95", start, "2024-12-23")
    ends = CubicSpline(table[:, 0], table[:, 1:3], extrapolate=False)(sector.times[[0, -1]])
    east = (ends[1, 0] - ends[0, 0]) * np.cos(np.radians(ends[:, 1].mean()))
    arcsec = 3600 * np.hypot(east, ends[1, 1] - ends[0, 1])
    return float(arcsec / np.linalg.norm(sector.track[-1] - sector.track[0]))


def orbit_distances(localize: dict[str, Any], geometry: dict[str, Any], epochs: dict[str, Any]) -> dict[str, Any]:
    """How far the map position of a sector lies from each fitted orbit, in the orbit's errors.  jpl_less_orbit
    and covariance are arcsec east and north.  With a sky matrix the distance is the Mahalanobis length; without
    one it is the lower bound of the offset length less the orbit's shift, over the major axis."""
    found: dict[str, Any] = {}
    for name, epoch in epochs.items():
        reading, scale = localize[name], geometry[name]["arcsec_per_px"]
        radius = reading["radius_px"] * scale
        fits = {}
        for label, fit in epoch["fits"].items():
            cov = np.array(fit["covariance"])
            shift = np.array(fit["jpl_less_orbit"])
            minor, major = np.sqrt(np.linalg.eigvalsh(cov))
            one: dict[str, Any] = {"major_arcsec": float(major), "minor_arcsec": float(minor)}
            if "sky" in geometry[name]:
                gap = np.array(geometry[name]["sky"]) @ reading["position"] + shift
                one["offset_east_north"] = [float(v) for v in gap]
                one["sigma"] = float(np.sqrt(gap @ np.linalg.solve(cov, gap)))
                length = float(np.hypot(*gap))
            else:
                length = float(reading["offset_px"] * scale - np.linalg.norm(shift))
                one["sigma_at_least"] = float(length / major)
            one["offset_arcsec"] = length
            one["offset_in_position_radii"] = length / radius
            fits[label] = one
        found[name] = {"position_radius_arcsec": float(radius), "fits": fits}
    return found


def check_localize(out: Path) -> None:
    """Every value of localize.json except IMAGE_ONLY, from the retained tables, and each sector's plants."""
    localize = json.loads((out / "localize.json").read_text())["sectors"]
    if set(localize) != {str(n) for n in SECTORS}:
        raise ValueError("localize.json differs from the registered sectors")
    geometry = json.loads((out / "geometry.json").read_text())["sectors"]
    explored = json.loads((out / "explore.json").read_text())
    plants = read_rows(out / "plants.tsv")
    maps = read_rows(out / "target-maps.tsv.gz")
    displaced = read_rows(out / "displaced-maps.tsv")
    registered = read_rows(out / "reproduce.tsv")
    for name, stored in localize.items():
        rows = [r for r in maps if r["sector"] == name]
        if len(rows) != len(GRID) or np.abs(np.array([(float(r["x"]), float(r["y"])) for r in rows]) - GRID).max() > 0:
            raise ValueError("a target map is incomplete")
        z = np.array([float(r["z"]) for r in rows])
        maxima = np.array([float(r["zmax"]) for r in displaced if r["sector"] == name])
        chosen = [r for r in plants if r["sector"] == name]
        if len(maxima) != 64 or len(chosen) != 4 * PLANTS_PER_SET:
            raise ValueError("a sector lacks displaced maps or plants")
        check_placement(chosen)
        again = verdict(fit_peak(z), maxima, chosen, z)
        (row,) = [r for r in registered if r["sector"] == name]
        again["z_on_track"] = (float(row["score"]) - float(row["control_mean"])) / float(row["control_sd"])
        again["displaced_maximum"] = {"median": float(np.median(maxima)), "max": float(maxima.max())}
        again["bins"] = explored[name]["weight_requirement"]["map_bins"]
        if "sky" in geometry[name]:
            again["offset_arcsec_east_north"] = [float(v) for v in np.array(geometry[name]["sky"]) @ again["position"]]
        again |= {key: stored[key] for key in IMAGE_ONLY if key in stored}
        compare(again, stored, name, TABLE_TOLERANCE)
        compare(coverage_by_flux(chosen, stored["K"]), explored[name]["coverage_by_flux"], name, TABLE_TOLERANCE)


def check_cmd(out: Path, evidence: Path = HERE / "blind-s19-ccd3") -> None:
    """Recompute the joint numbers, the localization record, the displaced-map counts and the orbit distances
    from the retained tables."""
    stored = json.loads((out / "joint.json").read_text())
    stored.pop("sha256", None)
    compare(joint_record(out, evidence), stored, "joint")
    check_localize(out)
    peaks = read_rows(out / "displaced-peaks.tsv")
    maxima = [float(r["zmax"]) for r in read_rows(out / "displaced-maps.tsv")]
    if np.abs(np.array([float(r["zmax"]) for r in peaks]) - maxima).max() > TABLE_TOLERANCE:
        raise ValueError("displaced-peaks.tsv differs from displaced-maps.tsv")
    reading = json.loads((out / "displaced-reading.json").read_text())["sectors"]
    compare(displaced_reading(peaks), reading, "displaced")
    orbit = json.loads((out / "orbit-distance.json").read_text())
    localize = json.loads((out / "localize.json").read_text())["sectors"]
    geometry = json.loads((out / "geometry.json").read_text())["sectors"]
    compare(orbit_distances(localize, geometry, orbit["epochs"]), orbit["distance"], "orbit")
    print("check passed")


def compare(again: Any, stored: Any, path: str, tolerance: float = 1e-9) -> None:
    """again and stored hold the same keys and lengths, and every value of again equals its stored value.  A float
    of again comes from the same retained tables as the stored one, within the tolerance."""
    if isinstance(again, dict):
        if set(again) != set(stored):
            raise ValueError(f"{path}: the keys {sorted(again)} differ from {sorted(stored)}")
        for key, value in again.items():
            compare(value, stored[key], f"{path}.{key}", tolerance)
    elif isinstance(again, list):
        if len(again) != len(stored):
            raise ValueError(f"{path}: the length differs")
        for index, (value, kept) in enumerate(zip(again, stored, strict=True)):
            compare(value, kept, f"{path}.{index}", tolerance)
    elif isinstance(again, float):
        if not isinstance(stored, int | float) or not abs(again - stored) <= tolerance:
            raise ValueError(f"{path}: {again} differs from {stored}")
    elif again != stored:
        raise ValueError(f"{path}: {again} differs from {stored}")


def write_gzip(path: Path, header: tuple[str, ...], rows: list[tuple[Any, ...]]) -> None:
    text = io.StringIO()
    for row in [header, *rows]:
        text.write("\t".join(f"{v:.6f}" if isinstance(v, float) else str(v) for v in row) + "\n")
    path.write_bytes(gzip.compress(text.getvalue().encode(), mtime=0))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command, names in (
        ("reproduce", ("calib", "wide", "out")),
        ("joint", ("wide", "binned", "out")),
        ("localize", ("calib", "wide", "out")),
        ("explore", ("calib", "wide", "out")),
        ("peaks", ("calib", "wide", "out")),
        ("check", ("out",)),
    ):
        one = commands.add_parser(command)
        for name in names:
            one.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "reproduce":
        reproduce_cmd(args.calib, args.wide, args.out)
    elif args.command == "joint":
        joint_cmd(args.wide, args.binned, args.out)
    elif args.command == "localize":
        localize_cmd(args.calib, args.wide, args.out)
    elif args.command == "explore":
        explore_cmd(args.calib, args.wide, args.out)
    elif args.command == "peaks":
        peaks_cmd(args.calib, args.wide, args.out)
    else:
        check_cmd(args.out)


if __name__ == "__main__":
    main()
