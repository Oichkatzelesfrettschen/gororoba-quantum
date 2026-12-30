"""How often the registered map rule of po175_sector.py accepts a map without a source, and what the sector 59 peak is.

The record is PREDICTIONS-po175-map-null.md beside this file.  Every input directory is an argument.  --calib holds
the retained Horizons answers, --wide one strip directory per sector, camera and CCD, --work the filtered strips this
script writes, --out the records.

    filter --wide DIR --work DIR --strip NAME
    null --calib DIR --wide DIR --work DIR --out OUT --strip NAME
    crop --calib DIR --wide DIR --out OUT --sector 59|73 --stride COLUMNS ROWS [--shard I/N]
    rate --out OUT --seed qrng:<draw>#<index>
    peak --calib DIR --wide DIR --work DIR --out OUT
    check --out OUT

filter runs the filter of po175_sector.fields on a whole strip once.  null replays the rule at every lattice center
of one filtered strip and keeps the readings of each map's own peak.  crop does the same with the registered crop
and filter of each center, which is the statistic of the published peak.  rate reads the pass rates and their
intervals from the tables.  peak reads the sector 59 peak and the planted controls.  check recomputes rate.json
and the assignments of peak.json from the retained tables.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
import time
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_sector as ps  # noqa: E402

RECORD = HERE / "blind-s19-ccd3" / "po175-sector"
# The second CCD of each sector's camera that has a strip on disk.  It holds no track of the body.
NEIGHBORS = {59: "59-1-3", 73: "73-1-4"}
KERNEL_HALF = 5  # blind_s19_cross_search.KERNEL_HALF; a test holds the two equal.
# A map samples filtered pixels within MAP_HALF of the track; each of them reads raw pixels within KERNEL_HALF more.
RAW_HALF = int(ps.MAP_HALF) + KERNEL_HALF
# Two maps read no common raw pixel in a bin when their centers differ by this much on x or on y.
DISJOINT_PX = 2 * RAW_HALF + 1
# The lattice pitch: at least DISJOINT_PX and a multiple of the 8 px step of the control offsets, so that the control
# maps of one center are the maps of other lattice sites and each is computed once.
PITCH = 24
ALL_OFFSETS = np.vstack([[0.0, 0.0], ps.OFFSETS]).astype(int)
# Block width of the bootstrap: at least the track length along x plus DISJOINT_PX (about 117 px), in whole pitches.
BLOCK_PX = 5 * PITCH
RESAMPLES = 2000
# The chance that the registered rank rule passes when a map and its 64 controls are exchangeable.
RANK_CHANCE = (ps.MAX_REACHED + 1) / (len(ps.OFFSETS) + 1)
EXTENDED_HALF = 15.0
EXTENDED_AXIS = np.arange(-EXTENDED_HALF, EXTENDED_HALF + ps.MAP_STEP / 2, ps.MAP_STEP)
# A higher value within this Chebyshev distance of the read point makes the point a shoulder: the PSF and the
# pixel rounding spread a source over about 2 px.
SHOULDER_PX = 2.0
# Bins this close to the first or last filtered bin of an orbit segment count as bins beside a gap.
GAP_DAYS = 1.0
# The static flux of a planted star in units of the planted source flux: far above a field star at the track.
PLANT_STAR = 400
# The planted outside source lies this far above the read point: past SHOULDER_PX of the map edge at y = 4 to 5, and
# near enough that the point still reads its wing.
OUTSIDE_PX = 2.5
SEGMENTS = 6
REVERSE_APART_PX = 11.0  # The separation of po175_sector.reversed_track.
REVERSE_MIN_BINS = 20
QUANTILE = 0.975
MIN_NULL_PEAKS = 40
# The three sectors of the map reading, and the level of the chance of one noise maximum in any of them: noise is
# assigned at or above it and rejected when the upper bound lies below it.  About 220 null maps without a maximum
# as high reach that bound.
SECTORS_READ = 3
NOISE_LEVEL = 0.05
# A width flag also needs this length: a planted point source holds half of its peak over 2 to 3.5 px, so its own
# width is not a ridge.
RIDGE_MIN_PX = 6.0
# (reading, tail) of each flag.  A flag fires beyond the QUANTILE of the reading at null peaks.
FLAGS = {
    "star": ("corr_flux", "upper"),
    "gradient": ("corr_gradient", "upper"),
    "light": ("corr_level", "upper"),
    "light_residual": ("corr_level_residual", "upper"),
    "gap": ("gap_share", "upper"),
    "segment": ("segment_min_ratio", "lower"),
    "static": ("reversed_ratio", "upper"),
    "row_ridge": ("row_width_px", "upper"),
    "column_ridge": ("column_width_px", "upper"),
}
CAUSES = {
    "star_residual": ("star", "gradient"),
    "scattered_light": ("light", "light_residual"),
    "gap_bins": ("gap",),
    "one_segment": ("segment",),
    "static_structure": ("static", "row_ridge", "column_ridge"),
}
COMPANIONS = {"light": "light_residual", "static": "row_ridge"}
SECTOR_86 = (
    "not run: wider86-bins.npz holds a cut of bins around the registered track and its controls, not a strip, "
    "so it holds no pixel for a center that reads none of the target's"
)


@dataclass
class Images:
    """A filtered cube as one complex64 array, u in the real and w in the imaginary half, and (bins, ny, nx)."""

    flat: np.ndarray
    shape: tuple[int, int, int]


def as_images(images: np.ndarray) -> Images:
    """The (bins, ny, nx, 2) float32 images of po175_sector.fields, viewed and not copied."""
    if images.dtype != np.float32 or images.ndim != 4 or images.shape[-1] != 2 or not images.flags.c_contiguous:
        raise ValueError("expected contiguous float32 images of shape (bins, ny, nx, 2)")
    plain = np.asarray(images)
    return Images(plain.view(np.complex64).reshape(-1), (plain.shape[0], plain.shape[1], plain.shape[2]))


def coordinates(track: np.ndarray, bins: np.ndarray, center: np.ndarray, axis: np.ndarray) -> tuple[np.ndarray, ...]:
    """Rounded x (len(axis), bins) and y (len(axis), bins) of track + (center + shift), the sum order of
    po175_sector.sample."""
    at = track[bins]
    xs = np.rint(at[:, 0][None] + (center[0] + axis)[:, None]).astype(np.intp)
    ys = np.rint(at[:, 1][None] + (center[1] + axis)[:, None]).astype(np.intp)
    return xs, ys


def inside(images: Images, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """The bins whose pixel keeps po175_sector.EDGE_PX at every shift."""
    _, ny, nx = images.shape
    low = ps.EDGE_PX
    keep_x = ((xs >= low) & (xs <= nx - 1 - low)).all(0)
    keep_y = ((ys >= low) & (ys <= ny - 1 - low)).all(0)
    return np.asarray(keep_x & keep_y)


def gather(images: Images, bins: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """(shifts, bins, 2) float32 at every (y, x) shift pair, y outer as in po175_sector.GRID."""
    _, ny, nx = images.shape
    flat = ((bins * ny + ys)[:, None, :] * nx + xs[None]).reshape(len(ys) * len(xs), len(bins))
    return np.asarray(images.flat.take(flat).view(np.float32).reshape(*flat.shape, 2))


def map_values(
    images: Images,
    track: np.ndarray,
    registered: np.ndarray,
    center: np.ndarray,
    scale: float,
    axis: np.ndarray = ps.MAP_AXIS,
) -> tuple[np.ndarray, np.ndarray]:
    """The raw scores of po175_sector.map_scores, bit for bit, and the bins of the map.  One integer take replaces
    the two three-array gathers, and the rounded pixels are formed once per axis."""
    xs, ys = coordinates(track, registered, center, axis)
    keep = inside(images, xs, ys)
    bins, xs, ys = registered[keep], xs[:, keep], ys[:, keep]
    values = gather(images, bins, xs, ys)
    live = (values[..., 1] > 0).all(0)
    bins = bins[live]
    if len(bins) < 0.5 * len(registered):
        raise ValueError("a map keeps under half of the registered bins")
    if not live.all():
        values = values[:, live]
    return ps.scores(np.ascontiguousarray(values, dtype=np.float64), scale), bins


def fixed_values(
    images: Images, track: np.ndarray, bins: np.ndarray, center: np.ndarray, scale: float, axis: np.ndarray
) -> np.ndarray:
    """Raw scores on a grid over given bins; NaN nowhere, so a footprint outside the image raises."""
    xs, ys = coordinates(track, bins, center, axis)
    if not inside(images, xs, ys).all():
        raise ValueError("a footprint leaves the image")
    return ps.scores(np.ascontiguousarray(gather(images, bins, xs, ys), dtype=np.float64), scale)


def position(images: Images, track: np.ndarray, center: np.ndarray, scale: float) -> dict[str, Any]:
    """The map around one center (raw maximum and its grid point) and the single-track score at its center, over
    every bin as po175_sector.reproduce reads it."""
    every = np.arange(len(track))
    values, _ = map_values(images, track, every, center, scale)
    best = int(np.argmax(values))
    peak = ps.GRID[best]
    single = gather(images, every, *coordinates(track, every, center, np.zeros(1)))
    if (single[..., 1] > 0).sum() < 0.5 * len(track):
        raise ValueError("a track keeps under half of its bins")
    return {
        "top": float(values[best]),
        "gx": float(peak[0]),
        "gy": float(peak[1]),
        "edge": bool((np.abs(peak) > ps.EDGE_LIMIT).any()),
        "single": float(ps.scores(np.ascontiguousarray(single, dtype=np.float64), scale)[0]),
    }


def rule(found: list[dict[str, Any]], registered: np.ndarray) -> dict[str, Any]:
    """Both readings of the rule at one center.  found holds position() of the center and then of its 64 controls.
    Primary: the controls of the center give mean, sd and the rank.  Secondary: the z of the center's map is ranked
    against the 64 published maxima of the sector."""
    own, controls = found[0], found[1:]
    if len(controls) != len(ps.OFFSETS):
        raise ValueError("the rule needs 64 controls")
    singles = np.array([c["single"] for c in controls])
    mean, sd = float(singles.mean()), float(singles.std(ddof=1))
    zmax = (own["top"] - mean) / sd
    count = ps.reached(own["top"], np.array([c["top"] for c in controls]))
    fixed = ps.reached(zmax, registered)
    return {
        "mean": mean,
        "sd": sd,
        "zmax": float(zmax),
        "gx": own["gx"],
        "gy": own["gy"],
        "edge": int(own["edge"]),
        "reached": count,
        "passes": int(ps.passes(own["edge"], count)),
        "reached_registered": fixed,
        "passes_registered": int(ps.passes(own["edge"], fixed)),
    }


def lattice(shape: tuple[int, int], track: np.ndarray, exclude_target: bool) -> list[tuple[int, int]]:
    """Centers on a PITCH lattice whose 65 maps keep the edge margin in every bin.  With exclude_target, a center
    is dropped when the raw pixels any of its 65 maps reads, over all bins, meet those of the target map (boxes
    around the whole track, so static structure under the target is excluded too)."""
    ny, nx = shape
    rounded = np.rint(track).astype(int)
    low, high = rounded.min(0), rounded.max(0)
    span = high - low
    reach = int(np.abs(ALL_OFFSETS).max()) + int(ps.MAP_HALF) + ps.EDGE_PX
    axes = []
    for axis, size in ((0, nx), (1, ny)):
        first = int(np.ceil((reach - low[axis]) / PITCH))
        # One pixel of slack covers the rounding of a half pixel; map_values holds the exact margin.
        last = int(np.floor((size - 2 - reach - high[axis]) / PITCH))
        axes.append([PITCH * k for k in range(first, last + 1)])
    centers = [(cx, cy) for cy, cx in product(axes[1], axes[0])]
    if exclude_target:
        near = span + 2 * RAW_HALF
        centers = [c for c in centers if not (np.abs(np.asarray(c) + ALL_OFFSETS) <= near).all(1).any()]
    return centers


@dataclass
class Strip:
    """One strip and the track shape read on it: the JPL track of the sector on its own CCD (target) or the same
    shape moved to the origin (neighbor CCD)."""

    name: str
    sector: int
    target: bool
    directory: Path
    times: np.ndarray
    index: np.ndarray
    track: np.ndarray
    shape: tuple[int, int]
    crop: tuple[int, int, int, int]

    def cube(self, box: tuple[int, int, int, int] | None = None) -> np.ndarray:
        """The filtered bins of the strip, whole or the box (x0, y0, x1, y1)."""
        data = np.load(self.directory / "cube.npy", mmap_mode="r")
        x0, y0, x1, y1 = box or (0, 0, self.shape[1], self.shape[0])
        return np.array(data[:, y0:y1, x0:x1][self.index], float)


def live_bins(directory: Path) -> np.ndarray:
    data = np.load(directory / "cube.npy", mmap_mode="r")
    return np.array([bool(np.isfinite(plane).any()) for plane in data])


def strip_bins(wide: Path, name: str) -> np.ndarray:
    """The bins read on a strip: those live on it and on the sector's own strip."""
    home = wide / ps.STRIPS[int(name.split("-")[0])]
    return np.asarray(live_bins(wide / name) & live_bins(home))


def load(calib: Path, wide: Path, name: str) -> Strip:
    from blind_s19_cross_data import load_wcs
    from scipy.interpolate import CubicSpline

    sector = int(name.split("-")[0])
    home = wide / ps.STRIPS[sector]
    directory = wide / name
    origin = json.loads((directory / "origin.json").read_text())
    if (origin["sector"], origin["camera"]) != (sector, 1):
        raise ValueError("the strip is of another sector or camera")
    table = ps.cached_horizons(calib, *ps.WINDOWS[sector])
    home_times = np.load(home / "time.npy")
    coord = CubicSpline(table[:, 0], table[:, 1:3], extrapolate=False)(home_times)
    pixels = load_wcs(home).all_world2pix(coord, 0)
    times = np.load(directory / "time.npy")
    if len(times) != len(home_times):
        raise ValueError("the two strips of a sector hold different bin counts")
    live = strip_bins(wide, name)
    data = np.load(directory / "cube.npy", mmap_mode="r")
    low = np.floor(pixels.min(0)).astype(int) - ps.CROP_MARGIN
    high = np.ceil(pixels.max(0)).astype(int) + ps.CROP_MARGIN + 1
    target = name == ps.STRIPS[sector]
    track = pixels[live] if target else pixels[live] - np.floor(pixels.min(0))
    return Strip(
        name,
        sector,
        target,
        directory,
        times[live],
        np.flatnonzero(live),
        track,
        (data.shape[1], data.shape[2]),
        (int(low[0]), int(low[1]), int(high[0]), int(high[1])),
    )


def static_images(cube: np.ndarray) -> np.ndarray:
    """(2, ny, nx): the time-median flux smoothed by the filter's kernel, and the length of its gradient."""
    import blind_s19_cross_search as xs
    from scipy.ndimage import correlate

    median = np.empty(cube.shape[1:])
    for start in range(0, cube.shape[1], 64):
        median[start : start + 64] = np.nanmedian(cube[:, start : start + 64], axis=0)
    smooth = correlate(np.nan_to_num(median), xs.gaussian_kernel(ps.SIGMA_PSF), mode="nearest")
    return np.stack([smooth, np.hypot(*np.gradient(smooth))]).astype(np.float32)


def frame_level(cube: np.ndarray, times: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The median of each frame of a box, and what the background step of the filter leaves of that series."""
    import blind_search_ccd as ccd

    from tess.blind_search import clean_cube

    level = np.nanmedian(cube.reshape(len(cube), -1), axis=1)
    left = clean_cube(
        level[:, None, None], times, min_side_samples=ccd.MIN_SIDE_SAMPLES, variance_floor=ccd.VARIANCE_FLOOR
    )[0]
    return level, np.asarray(left[:, 0, 0])


def correlation(a: np.ndarray, b: np.ndarray) -> float:
    keep = np.isfinite(a) & np.isfinite(b)
    if keep.sum() < 3 or np.ptp(a[keep]) == 0 or np.ptp(b[keep]) == 0:
        return float("nan")
    return float(np.corrcoef(a[keep], b[keep])[0, 1])


def width(values: np.ndarray, at: int, floor: float) -> float:
    """The length in px of the run of grid points through at that stay at or above floor."""
    above = values >= floor
    low = high = at
    while low > 0 and above[low - 1]:
        low -= 1
    while high < len(values) - 1 and above[high + 1]:
        high += 1
    return float((high - low + 1) * ps.MAP_STEP)


def beyond_map(field: np.ndarray, column: int, row: int) -> bool:
    """Whether the point (row, column) of an extended map is a shoulder: within SHOULDER_PX of it a point outside the
    registered map stands above it and above every point of the registered map there."""
    reach = round(SHOULDER_PX / ps.MAP_STEP)
    rows, columns = slice(max(row - reach, 0), row + reach + 1), slice(max(column - reach, 0), column + reach + 1)
    within = np.abs(EXTENDED_AXIS) <= ps.MAP_HALF
    local, inner = field[rows, columns], np.outer(within[rows], within[columns])
    if inner.all():
        return False
    return bool(local[~inner].max() > max(field[row, column], local[inner].max() if inner.any() else -np.inf))


def segment_edges(times: np.ndarray, bins: np.ndarray) -> np.ndarray:
    """Which of the map's bins lie within GAP_DAYS of the first or last map bin of their orbit segment."""
    gap = int(np.diff(times).argmax()) + 1
    near = np.zeros(len(bins), bool)
    for part in (bins < gap, bins >= gap):
        if part.any():
            t = times[bins[part]]
            near[part] = (t - t.min() < GAP_DAYS) | (t.max() - t < GAP_DAYS)
    return near


@dataclass
class Scene:
    """What a reading of one peak needs, in the pixel coordinates of its filtered images."""

    images: Images
    track: np.ndarray
    times: np.ndarray
    static: np.ndarray
    level: np.ndarray
    level_residual: np.ndarray
    scale: float

    def pixels(self, bins: np.ndarray, at: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """u, w at the rounded pixel of each bin, and that pixel (bins, 2)."""
        xs, ys = coordinates(self.track, bins, at, np.zeros(1))
        values = gather(self.images, bins, xs, ys)[0].astype(float)
        return values[:, 0], values[:, 1], np.stack([xs[0], ys[0]], 1)

    def score(self, u: np.ndarray, w: np.ndarray) -> float:
        return float(u.sum() / np.sqrt(self.scale * w.sum())) if w.sum() > 0 else float("nan")

    def reading(self, center: np.ndarray, peak: np.ndarray) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
        """The readings of the point center + peak on the bins of the map around center, and its per-bin table."""
        every = np.arange(len(self.track))
        _, bins = map_values(self.images, self.track, every, center, self.scale)
        u, w, xy = self.pixels(bins, center + peak)
        total = self.score(u, w)
        unit = u / np.sqrt(w)
        flux = self.static[0][xy[:, 1], xy[:, 0]].astype(float)
        gradient = self.static[1][xy[:, 1], xy[:, 0]].astype(float)
        edge = segment_edges(self.times, bins)
        blocks = np.array_split(np.arange(len(bins)), SEGMENTS)
        without = [self.score(np.delete(u, block), np.delete(w, block)) for block in blocks]
        back = self.track[::-1]
        apart = np.linalg.norm(self.track - back, axis=1) >= REVERSE_APART_PX
        chosen = every[apart & apart[::-1]]
        forward_u, forward_w, _ = self.pixels(chosen, center + peak)
        xs, ys = coordinates(back, chosen, center + peak, np.zeros(1))
        backward = gather(self.images, chosen, xs, ys)[0].astype(float)
        both = (forward_w > 0) & (backward[:, 1] > 0)
        ratio = float("nan")
        if both.sum() >= REVERSE_MIN_BINS:
            forward = self.score(forward_u[both], forward_w[both])
            if forward > 0:
                ratio = self.score(backward[both, 0], backward[both, 1]) / forward
        # The extended map keeps the bins of the inner map, so a higher value outside is not a change of bins.
        extended = fixed_values(self.images, self.track, bins, center, self.scale, EXTENDED_AXIS)
        n = len(EXTENDED_AXIS)
        field = extended.reshape(n, n)
        column = int(np.argmin(np.abs(EXTENDED_AXIS - peak[0])))
        row = int(np.argmin(np.abs(EXTENDED_AXIS - peak[1])))
        reach = round(SHOULDER_PX / ps.MAP_STEP)
        local = field[max(row - reach, 0) : row + reach + 1, max(column - reach, 0) : column + reach + 1]
        top_y, top_x = np.unravel_index(int(np.argmax(field)), field.shape)
        record = {
            "bins": len(bins),
            "score": total,
            "corr_flux": correlation(unit, flux),
            "corr_gradient": correlation(unit, gradient),
            "corr_level": abs(correlation(unit, self.level[bins])),
            "corr_level_residual": abs(correlation(unit, self.level_residual[bins])),
            "gap_share": float(u[edge].sum() / u.sum()) if u.sum() > 0 else float("nan"),
            "segment_min_ratio": min(without) / total if total > 0 else float("nan"),
            "reversed_ratio": ratio,
            "reversed_bins": int(both.sum()),
            "row_width_px": width(field[row], column, total / 2),
            "column_width_px": width(field[:, column], row, total / 2),
            "shoulder": int(beyond_map(field, column, row)),
            "local_max_ratio": float(local.max() / total) if total > 0 else float("nan"),
            "extended_max_ratio": float(field.max() / total) if total > 0 else float("nan"),
            "extended_x": float(EXTENDED_AXIS[top_x]),
            "extended_y": float(EXTENDED_AXIS[top_y]),
        }
        table = {
            "segment": np.concatenate([np.full(len(block), k) for k, block in enumerate(blocks)]),
            "bin": bins,
            "time": self.times[bins],
            "u": u,
            "w": w,
            "static_flux": flux,
            "static_gradient": gradient,
            "level": self.level[bins],
            "level_residual": self.level_residual[bins],
            "beside_gap": edge.astype(int),
            "row_z": field[row],
            "column_z": field[:, column],
        }
        return record, table


def scene(images: Images, cube: np.ndarray, track: np.ndarray, times: np.ndarray, scale: float) -> Scene:
    level, left = frame_level(cube, times)
    return Scene(images, track, times, static_images(cube), level, left, scale)


def published(sector: int) -> tuple[np.ndarray, dict[str, Any]]:
    """The 64 published displaced maxima (z) of a sector and its published reading."""
    maxima = np.array(
        [float(r["zmax"]) for r in ps.read_rows(RECORD / "displaced-maps.tsv") if int(r["sector"]) == sector]
    )
    if len(maxima) != len(ps.OFFSETS):
        raise ValueError("the published maxima are incomplete")
    return maxima, json.loads((RECORD / "localize.json").read_text())["sectors"][str(sector)]


def published_peak(sector: int) -> tuple[np.ndarray, float]:
    """The grid point and z of the largest value of the published target map."""
    rows = [r for r in ps.read_rows(RECORD / "target-maps.tsv.gz") if int(r["sector"]) == sector]
    best = max(rows, key=lambda r: float(r["z"]))
    return np.array([float(best["x"]), float(best["y"])]), float(best["z"])


@lru_cache(maxsize=2)
def stored(work: str, name: str) -> tuple[Images, np.ndarray]:
    """The filtered strip of filter_cmd, mapped from disk once per process."""
    return (
        as_images(np.load(Path(work) / f"{name}-uw.npy", mmap_mode="r")),
        np.load(Path(work) / f"{name}-static.npy", mmap_mode="r"),
    )


@dataclass
class Position:
    """position() of one center of a stored strip; a module-level callable for parallel.py."""

    work: str
    name: str
    track: np.ndarray
    scale: float

    def __call__(self, center: tuple[int, int]) -> dict[str, Any]:
        images, _ = stored(self.work, self.name)
        return position(images, self.track, np.asarray(center, float), self.scale)


@dataclass
class NullReading:
    """The readings at the peak of one null center of a stored strip; a callable for parallel.py."""

    work: str
    name: str
    strip: Strip
    scale: float

    def __call__(self, item: tuple[tuple[int, int], np.ndarray]) -> dict[str, Any]:
        center, peak = item
        images, static = stored(self.work, self.name)
        low = np.floor(self.strip.track.min(0)).astype(int) + center - ps.CROP_MARGIN
        high = np.ceil(self.strip.track.max(0)).astype(int) + center + ps.CROP_MARGIN + 1
        x0, y0 = np.maximum(low, 0)
        x1, y1 = np.minimum(high, self.strip.shape[::-1])
        level, left = frame_level(self.strip.cube((x0, y0, x1, y1)), self.strip.times)
        here = Scene(images, self.strip.track, self.strip.times, static, level, left, self.scale)
        return here.reading(np.asarray(center, float), peak)[0]


def write_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError("no row to write")
    keys = tuple(rows[0])

    def cell(value: Any) -> Any:
        return float(value) if isinstance(value, np.floating) else value

    path.parent.mkdir(parents=True, exist_ok=True)
    ps.write_gzip(path, keys, [tuple(cell(r[k]) for k in keys) for r in rows])


def read_table(path: Path) -> list[dict[str, Any]]:
    with gzip.open(path, "rt", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    return [{k: v if k == "strip" else float(v) for k, v in r.items()} for r in rows]


def filter_cmd(wide: Path, work: Path, name: str) -> None:
    directory = wide / name
    live = strip_bins(wide, name)
    times = np.load(directory / "time.npy")[live]
    cube = np.array(np.load(directory / "cube.npy", mmap_mode="r")[live], float)
    work.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    images = ps.fields(cube, times)
    print(f"{name} filter {cube.shape} {time.perf_counter() - start:.0f} s", flush=True)
    np.save(work / f"{name}-uw.npy", np.ascontiguousarray(images, dtype=np.float32))
    np.save(work / f"{name}-static.npy", static_images(cube))


def null_cmd(calib: Path, wide: Path, work: Path, out: Path, name: str) -> None:
    import parallel

    start = time.perf_counter()
    strip = load(calib, wide, name)
    images, _ = stored(str(work), name)
    if images.shape != (len(strip.times), *strip.shape):
        raise ValueError("the filtered strip is of another cube")
    maxima, _ = published(strip.sector)
    centers = lattice(strip.shape, strip.track, strip.target)
    sites = sorted({(cx + int(dx), cy + int(dy)) for cx, cy in centers for dx, dy in ALL_OFFSETS})
    scale = ps.kappa()
    found = parallel.ordered_map(Position(str(work), name, strip.track, scale), sites)
    at = dict(zip(sites, found, strict=True))
    ruled = [rule([at[(cx + int(dx), cy + int(dy))] for dx, dy in ALL_OFFSETS], maxima) for cx, cy in centers]
    items = [(c, np.array([r["gx"], r["gy"]])) for c, r in zip(centers, ruled, strict=True)]
    readings = parallel.ordered_map(NullReading(str(work), name, strip, scale), items)
    rows = [
        {"strip": name, "cx": c[0], "cy": c[1], **r, **reading}
        for c, r, reading in zip(centers, ruled, readings, strict=True)
    ]
    write_rows(out / f"null-{name}.tsv.gz", rows)
    print(f"{name}: {len(centers)} centers, {len(sites)} maps, {time.perf_counter() - start:.0f} s", flush=True)


@dataclass
class CropCenter:
    """The rule and the readings at one center with its own registered crop and filter; a callable for
    parallel.py.  The crop of center c is the crop of po175_sector.load_strip moved by c."""

    strip: Strip
    maxima: np.ndarray
    scale: float

    def box(self, center: tuple[int, int]) -> tuple[int, int, int, int]:
        x0, y0, x1, y1 = self.strip.crop
        return x0 + center[0], y0 + center[1], x1 + center[0], y1 + center[1]

    def fits(self, center: tuple[int, int]) -> bool:
        x0, y0, x1, y1 = self.box(center)
        return x0 >= 0 and y0 >= 0 and x1 <= self.strip.shape[1] and y1 <= self.strip.shape[0]

    def __call__(self, center: tuple[int, int]) -> dict[str, Any]:
        cube = self.strip.cube(self.box(center))
        track = self.strip.track - self.strip.crop[:2]
        images = as_images(np.ascontiguousarray(ps.fields(cube, self.strip.times), dtype=np.float32))
        found = [position(images, track, offset.astype(float), self.scale) for offset in ALL_OFFSETS]
        ruled = rule(found, self.maxima)
        here = scene(images, cube, track, self.strip.times, self.scale)
        reading, _ = here.reading(np.zeros(2), np.array([ruled["gx"], ruled["gy"]]))
        return {"strip": self.strip.name, "cx": center[0], "cy": center[1], **ruled, **reading}


def crop_cmd(calib: Path, wide: Path, out: Path, sector: int, stride: tuple[int, int], shard: tuple[int, int]) -> None:
    import parallel

    strip = load(calib, wide, ps.STRIPS[sector])
    work = CropCenter(strip, published(sector)[0], ps.kappa())
    centers = [
        c
        for c in lattice(strip.shape, strip.track, True)
        if (c[0] // PITCH) % stride[0] == 0 and (c[1] // PITCH) % stride[1] == 0 and work.fits(c)
    ]
    chosen = centers[shard[0] :: shard[1]]
    start = time.perf_counter()
    rows = parallel.ordered_map(work, chosen, min_items=2)
    write_rows(out / f"crop-{strip.name}-{shard[0]}of{shard[1]}.tsv.gz", rows)
    print(f"{strip.name}: {len(chosen)} of {len(centers)} centers, {time.perf_counter() - start:.0f} s", flush=True)


def wilson(share: float, n: float, z: float = 1.959963984540054) -> list[float]:
    """The 95 percent Wilson interval of a share over n trials; n may be an effective count."""
    if not (n > 0 and 0 <= share <= 1):
        raise ValueError("an interval needs a share and a positive count")
    center = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(share * (1 - share) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [float(max(center - half, 0.0)), float(min(center + half, 1.0))]


def interval(rows: list[dict[str, Any]], key: str, seed: int) -> dict[str, Any]:
    """A share of rows, its block bootstrap over BLOCK_PX slabs of x and the effective count that the bootstrap
    variance implies.  Neighboring maps share static sky and controls; a slab holds those together."""
    hit = np.array([float(r[key]) for r in rows])
    slabs: dict[tuple[str, int], list[float]] = {}
    for row, value in zip(rows, hit, strict=True):
        slabs.setdefault((row["strip"], int(row["cx"]) // BLOCK_PX), []).append(value)
    totals = np.array([(sum(v), len(v)) for _, v in sorted(slabs.items())], float)
    rng = np.random.default_rng(seed)
    draws = totals[rng.integers(0, len(totals), (RESAMPLES, len(totals)))].sum(1)
    shares = draws[:, 0] / draws[:, 1]
    share, variance = float(hit.mean()), float(shares.var(ddof=1))
    effective = min(share * (1 - share) / variance, len(hit)) if variance > 0 else float(len(totals))
    return {
        "maps": len(hit),
        "passes": int(hit.sum()),
        "share": share,
        "blocks": len(totals),
        "bootstrap_95": [float(v) for v in np.percentile(shares, (2.5, 97.5))],
        "effective_maps": float(effective),
        "wilson_effective_95": wilson(share, effective),
        "wilson_all_maps_95": wilson(share, len(hit)),
    }


def rates(rows: list[dict[str, Any]], seed: int, target_z: float) -> dict[str, Any]:
    marked = [{**r, "ge_published": float(not r["edge"] and r["zmax"] >= target_z)} for r in rows]
    disjoint = [r for r in marked if int(r["cx"]) % (8 * PITCH) == 0 and int(r["cy"]) % (4 * PITCH) == 0]
    off_edge = 1 - float(np.mean([r["edge"] for r in rows]))
    return {
        "primary": interval(marked, "passes", seed),
        "secondary": interval(marked, "passes_registered", seed),
        "nonedge_peak_at_published_z": interval(marked, "ge_published", seed),
        "off_edge_share": off_edge,
        "shoulder_at_null_peaks": shoulder_share(rows),
        "expected_if_exchangeable": RANK_CHANCE * off_edge,
        "disjoint_control_sets": {"maps": len(disjoint), "passes": int(sum(r["passes"] for r in disjoint))},
    }


def tables(out: Path, stem: str) -> dict[str, list[dict[str, Any]]]:
    """The rows of every <stem>-<strip>*.tsv.gz, by strip."""
    found: dict[str, list[dict[str, Any]]] = {}
    for path in sorted(out.glob(f"{stem}-*.tsv.gz")):
        rows = read_table(path)
        found.setdefault(rows[0]["strip"], []).extend(rows)
    return found


def rate_record(out: Path, seed: int, source: str) -> dict[str, Any]:
    target_z = published(59)[1]["zmax"]
    import qrng_seeds

    # The shape ci/seed_provenance.py reads; it wants a ledger row for the reference in the retaining change.
    drawn = qrng_seeds.seed_record(
        "docs/evidence/tess-tglc-star-model/po175_map_null.py", "--seed", "po175-map-null", source
    )
    record: dict[str, Any] = {"published_z": target_z, "seed_source": drawn, "seed": seed, "sector86": SECTOR_86}
    for stem in ("null", "crop"):
        by_strip = tables(out, stem)
        record[stem] = {name: rates(rows, seed, target_z) for name, rows in by_strip.items()}
        for sector, neighbor in NEIGHBORS.items():
            both = [name for name in (ps.STRIPS[sector], neighbor) if name in by_strip]
            if len(both) == 2:
                pooled = [row for name in both for row in by_strip[name]]
                record[stem][f"sector{sector}"] = rates(pooled, seed, target_z)
    paired: dict[str, Any] = {}
    strips = tables(out, "null")
    for name, rows in tables(out, "crop").items():
        at = {(r["cx"], r["cy"]): r for r in strips.get(name, [])}
        pairs = [(r, at[(r["cx"], r["cy"])]) for r in rows if (r["cx"], r["cy"]) in at]
        if pairs:
            paired[name] = {
                "maps": len(pairs),
                "crop_passes": int(sum(a["passes"] for a, _ in pairs)),
                "strip_passes": int(sum(b["passes"] for _, b in pairs)),
                "both_pass": int(sum(a["passes"] and b["passes"] for a, b in pairs)),
                "median_abs_zmax_difference": float(np.median([abs(a["zmax"] - b["zmax"]) for a, b in pairs])),
            }
    record["crop_against_strip"] = paired
    return record


def thresholds(rows: list[dict[str, Any]]) -> dict[str, float | None]:
    """The limit of each flag from the readings at the non-edge peaks of null maps."""
    peaks = [r for r in rows if not r["edge"]]
    limits: dict[str, float | None] = {}
    for flag, (key, tail) in FLAGS.items():
        values = np.array([r[key] for r in peaks], float)
        values = values[np.isfinite(values)]
        level = QUANTILE if tail == "upper" else 1 - QUANTILE
        limit = float(np.quantile(values, level)) if len(values) >= MIN_NULL_PEAKS else None
        if limit is not None and key.endswith("_width_px"):
            limit = max(limit, RIDGE_MIN_PX)
        limits[flag] = limit
    return limits


def finite(value: Any) -> Any:
    """A record value with None for a reading that does not exist, so that the JSON stays strict."""
    if isinstance(value, dict):
        return {k: finite(v) for k, v in value.items()}
    return None if isinstance(value, float) and not np.isfinite(value) else value


def number(value: float | None) -> float:
    return float("nan") if value is None else float(value)


def flags(reading: dict[str, Any], limits: dict[str, float | None]) -> dict[str, bool | None]:
    """Each flag of one reading; None where the reading or its limit does not exist."""
    found: dict[str, bool | None] = {}
    for flag, (key, tail) in FLAGS.items():
        value, limit = number(reading[key]), limits[flag]
        if limit is None or not np.isfinite(value):
            found[flag] = None
        else:
            found[flag] = bool(value > limit if tail == "upper" else value < limit)
    found["shoulder"] = bool(reading["shoulder"])
    return found


def shoulder_share(rows: list[dict[str, Any]]) -> dict[str, float | int]:
    """How often a null map's own non-edge peak is a shoulder: over all of them and over those on the edge limit,
    where a point outside the registered map is near.  The rule is absolute, so this is its false-flag rate."""
    peaks = [r for r in rows if not r["edge"]]
    limit = [r for r in peaks if max(abs(r["gx"]), abs(r["gy"])) >= ps.EDGE_LIMIT]
    return {
        "peaks": len(peaks),
        "share": float(np.mean([r["shoulder"] for r in peaks])) if peaks else 0.0,
        "limit_peaks": len(limit),
        "limit_share": float(np.mean([r["shoulder"] for r in limit])) if limit else 0.0,
    }


def assign(
    reading: dict[str, Any],
    rows: list[dict[str, Any]],
    target_z: float,
    blind: frozenset[str] = frozenset(),
    independent: float = 1.0,
) -> dict[str, Any]:
    """Which causes one reading assigns and rejects, against the null maps of the same filter.  blind names the
    flags whose planted control did not fire; a cause with no other flag cannot be rejected.  independent is the
    share of the maps that count as independent, for the interval of the chance of so high a maximum."""
    limits = thresholds(rows)
    fired = flags(reading, limits)
    causes: dict[str, str] = {}
    for cause, names in {**CAUSES, "outside_structure": ("shoulder",)}.items():
        values = [fired[n] for n in names]
        unread = None in values or all(n in blind for n in names)
        causes[cause] = "assigned" if any(values) else "undecided" if unread else "rejected"
    # A shoulder rule that noise maxima meet more often than a percentile flag does cannot assign.
    shoulders = shoulder_share(rows)
    on_limit = max(abs(reading["gx"]), abs(reading["gy"])) >= ps.EDGE_LIMIT
    use_limit = on_limit and shoulders["limit_peaks"] >= MIN_NULL_PEAKS
    noise_shoulders = shoulders["limit_share" if use_limit else "share"]
    if causes["outside_structure"] == "assigned" and noise_shoulders > 1 - QUANTILE:
        causes["outside_structure"] = "undecided"
    reached = sum(1 for r in rows if not r["edge"] and r["zmax"] >= target_z)
    share = reached / len(rows)
    any_three = {
        "share": 1 - (1 - share) ** SECTORS_READ,
        "upper": 1 - (1 - wilson(share, independent * len(rows))[1]) ** SECTORS_READ,
        "upper_all_maps": 1 - (1 - wilson(share, len(rows))[1]) ** SECTORS_READ,
    }
    clear = all(v == "rejected" for v in causes.values())
    if clear and any_three["share"] >= NOISE_LEVEL:
        causes["noise_extreme"] = "assigned"
    elif any_three["upper"] < NOISE_LEVEL:
        causes["noise_extreme"] = "rejected"
    else:
        causes["noise_extreme"] = "undecided"
    peaks = [r for r in rows if not r["edge"]]
    typical = bool(
        number(reading["segment_min_ratio"]) >= np.nanmedian([r["segment_min_ratio"] for r in peaks])
        and number(reading["reversed_ratio"]) <= np.nanmedian([r["reversed_ratio"] for r in peaks])
    )
    if any(causes[c] == "assigned" for c in ("one_segment", "static_structure", "outside_structure")):
        causes["moving_object"] = "rejected"
    elif clear and typical and causes["noise_extreme"] == "rejected":
        causes["moving_object"] = "assigned"
    else:
        causes["moving_object"] = "undecided"
    return {
        "limits": limits,
        "flags": fired,
        "causes": causes,
        "null_maps": len(rows),
        "null_maps_reaching_z": reached,
        "independent_share_of_maps": independent,
        "shoulder_at_null_peaks": shoulders,
        "chance_in_three_sectors": any_three,
    }


def plant(cube: np.ndarray, track: np.ndarray, flux: np.ndarray) -> np.ndarray:
    """A copy of cube with flux[t] of the filter's Gaussian source at track[t] in each bin."""
    import blind_s19_cross_search as xs

    out = cube.copy()
    for t in np.flatnonzero(flux):
        out[t : t + 1] = xs.gaussian_inject(out[t : t + 1], track[None, t : t + 1], float(flux[t]), ps.SIGMA_PSF)
    return out


def planted_cubes(
    cube: np.ndarray, times: np.ndarray, track: np.ndarray, bins: np.ndarray, peak: np.ndarray, flux: float
) -> dict[str, tuple[np.ndarray, str | None]]:
    """One cube per cause, planted around track + peak, and the flag that must fire on it.  bins are the bins of
    the unplanted map."""
    path = track + peak
    n = len(times)
    every = np.full(n, flux)
    near = np.zeros(n, bool)
    near[bins[segment_edges(times, bins)]] = True
    block = np.zeros(n)
    block[np.array_split(bins, SEGMENTS)[SEGMENTS // 2]] = 8 * flux

    def flaring(offset: tuple[float, float]) -> np.ndarray:
        """Three static stars beside (offset) the track, each brighter while the track passes, and that excess
        put on the track."""
        out = cube
        for t in bins[[len(bins) // 4, len(bins) // 2, 3 * len(bins) // 4]]:
            place = np.repeat(path[t : t + 1], n, axis=0) + offset
            out = plant(out, place, np.full(n, PLANT_STAR * flux))
            excess = np.zeros(n)
            excess[max(t - 3, 0) : t + 4] = 12 * flux
            out = plant(out, np.repeat(path[t : t + 1], n, axis=0), excess)
        return out

    bumps = np.where(np.arange(n) % 5 == 0, 1.0, 0.0)
    light = plant(cube + 20 * flux * bumps[:, None, None], path, 4 * flux * bumps)

    # Static pixels along the track that flicker, each at its own phase of the fixed recurrence.
    line = cube.copy()
    for k, (x, y) in enumerate(np.unique(np.rint(path).astype(int), axis=0)):
        on = np.modf(np.arange(n) * ps.RECURRENCE[0] + k * ps.RECURRENCE[1])[0] < 0.25
        line[on, y, x] += 3 * flux

    tall = cube
    for k in range(-5, 6):
        tall = plant(tall, path + [0.0, float(k)], every)
    return {
        "moving": (plant(cube, path, every), None),
        "outside": (plant(cube, path + [0.0, OUTSIDE_PX], 3 * every), "shoulder"),
        "star": (flaring((0.0, 0.0)), "star"),
        "jitter": (flaring((1.5, 0.0)), "gradient"),
        "light": (light, "light"),
        "gap": (plant(cube, path, np.where(near, 4 * flux, 0.0)), "gap"),
        "segment": (plant(cube, path, block), "segment"),
        "static": (line, "static"),
        "tall": (tall, "column_ridge"),
    }


@dataclass
class Control:
    """The reading of one planted cube at the planted point, as the published peak is read; a callable for
    parallel.py."""

    times: np.ndarray
    track: np.ndarray
    peak: np.ndarray
    scale: float

    def __call__(self, cube: np.ndarray) -> dict[str, Any]:
        images = as_images(np.ascontiguousarray(ps.fields(cube, self.times), dtype=np.float32))
        here = scene(images, cube, self.track, self.times, self.scale)
        return here.reading(np.zeros(2), self.peak)[0]


def caught(fired: dict[str, bool | None], unplanted: dict[str, bool | None], expected: str | None) -> bool:
    """A plant is caught when its flag fires on the planted cube and not on the unplanted cube at the same point; a
    reading that does not exist on the unplanted cube has not fired there.
    The source plant passes when it raises no flag that the unplanted cube does not."""
    if expected is None:
        return not any(value and not unplanted[name] for name, value in fired.items())
    return bool(fired[expected]) and not unplanted[expected]


def blind_flags(controls: dict[str, Any]) -> frozenset[str]:
    """The flags whose planted control did not fire.  light_residual and row_ridge have no plant of their own and
    follow the flag planted beside them."""
    missed = {
        entry["expected"]
        for name, entry in controls.items()
        if name not in ("center", "unplanted") and entry["expected"] != "no flag" and not entry["caught"]
    }
    missed |= {other for flag, other in COMPANIONS.items() if flag in missed}
    return frozenset(missed)


def control_center(rows: list[dict[str, Any]]) -> tuple[int, int]:
    """The null center whose non-edge peak z is the median of all non-edge peaks, the lower of two."""
    peaks = sorted((r["zmax"], int(r["cx"]), int(r["cy"])) for r in rows if not r["edge"])
    _, cx, cy = peaks[(len(peaks) - 1) // 2]
    return cx, cy


def agreement(crop_maxima: np.ndarray, strip_maxima: np.ndarray, crop_z: float, strip_z: float) -> dict[str, Any]:
    """How far the strip filter stands from the registered crop filter at the published tracks."""
    return {
        "peak_z_difference": float(strip_z - crop_z),
        "median_abs_maxima_difference": float(np.median(np.abs(strip_maxima - crop_maxima))),
    }


def sector_rows(out: Path, stem: str, sector: int) -> list[dict[str, Any]]:
    """The <stem> rows of a sector's own strip and then of its neighbor CCD."""
    found = tables(out, stem)
    return [row for name in (ps.STRIPS[sector], NEIGHBORS[sector]) for row in found.get(name, [])]


def read_assignments(
    out: Path, readings: dict[str, dict[str, Any]], blind: frozenset[str]
) -> dict[str, dict[str, Any]]:
    """The peak read against the crop-filter null maps, the statistic it is, and against the strip-filter maps of
    both CCDs beside it.  The share of independent maps is the effective over the counted maps of the primary pass
    rate of rate.json, a count with enough hits to measure the clustering."""
    rate = json.loads((out / "rate.json").read_text())
    found = {}
    for name, stem, key in (("crop", "crop", ps.STRIPS[59]), ("strip", "null", "sector59")):
        primary = rate[stem].get(key, rate[stem][ps.STRIPS[59]])["primary"]
        independent = primary["effective_maps"] / primary["maps"]
        rows = sector_rows(out, stem, 59)
        found[name] = assign(readings[name], rows, readings[name]["z"], blind, independent)
    return found


def peak_cmd(calib: Path, wide: Path, work: Path, out: Path) -> None:
    import parallel

    scale = ps.kappa()
    maxima, reading86 = published(59)
    peak, peak_z = published_peak(59)
    sector = ps.load_strip(calib, wide, 59)
    filtered = np.ascontiguousarray(ps.fields(sector.cube, sector.times), dtype=np.float32)
    crop = scene(as_images(filtered), sector.cube, sector.track, sector.times, scale)
    registered = ps.reproduce(sector, filtered, scale)
    mean, sd = registered["control_mean"], registered["control_sd"]
    crop_record, crop_table = crop.reading(np.zeros(2), peak)
    crop_z = (crop_record["score"] - mean) / sd
    if abs(crop_z - peak_z) > 1e-4 or abs(peak_z - reading86["zmax"]) > 1e-4:
        raise ValueError(f"the crop map reads {crop_z} at the published peak, the record {peak_z}")

    strip = load(calib, wide, ps.STRIPS[59])
    images, static = stored(str(work), strip.name)
    found = [position(images, strip.track, offset.astype(float), scale) for offset in ALL_OFFSETS]
    ruled = rule(found, maxima)
    x0, y0, x1, y1 = strip.crop
    level, left = frame_level(strip.cube((x0, y0, x1, y1)), strip.times)
    whole = Scene(images, strip.track, strip.times, static, level, left, scale)
    strip_record, _ = whole.reading(np.zeros(2), peak)
    strip_z = (strip_record["score"] - ruled["mean"]) / ruled["sd"]
    strip_maxima = (np.array([f["top"] for f in found[1:]]) - ruled["mean"]) / ruled["sd"]
    between = agreement(maxima, strip_maxima, peak_z, strip_z)

    nulls = tables(out, "crop")[strip.name]
    point = {"gx": float(peak[0]), "gy": float(peak[1])}
    readings = {"strip": {**strip_record, **point, "z": strip_z}, "crop": {**crop_record, **point, "z": crop_z}}
    center = control_center(nulls)
    crops = CropCenter(strip, maxima, scale)
    cube = strip.cube(crops.box(center))
    track = strip.track - strip.crop[:2]
    plain = as_images(np.ascontiguousarray(ps.fields(cube, strip.times), dtype=np.float32))
    _, bins = map_values(plain, track, np.arange(len(track)), np.zeros(2), scale)
    plants = planted_cubes(cube, strip.times, track, bins, peak, ps.FLUXES[1])
    control = Control(strip.times, track, peak, scale)
    results = parallel.ordered_map(control, [cube, *(c for c, _ in plants.values())], min_items=2)
    limits = thresholds(nulls)
    controls: dict[str, Any] = {"center": list(center), "unplanted": flags(results[0], limits)}
    for (name, (_, expected)), result in zip(plants.items(), results[1:], strict=True):
        fired = flags(result, limits)
        controls[name] = {
            "expected": expected or "no flag",
            "caught": caught(fired, controls["unplanted"], expected),
            "flags": fired,
            "reading": result,
        }
    blind = blind_flags(controls)
    u, w = crop_table["u"], crop_table["w"]
    record: dict[str, Any] = {
        "published_peak": [float(v) for v in peak],
        "published_z": peak_z,
        "crop_against_strip": between,
        "readings": readings,
        "controls": controls,
        "blind_flags": sorted(blind),
        "assignment": read_assignments(out, readings, blind),
        "score_without_segment": {
            str(k): float(crop.score(np.delete(u, block), np.delete(w, block)))
            for k, block in enumerate(np.array_split(np.arange(len(u)), SEGMENTS))
        },
        "strip_rule_at_target": ruled,
    }
    ps.write_json(out / "peak.json", finite(record))
    columns = [k for k in crop_table if k not in ("row_z", "column_z")]
    write_rows(
        out / "peak-bins.tsv.gz", [{k: crop_table[k][i] for k in columns} for i in range(len(crop_table["bin"]))]
    )
    cuts = zip(EXTENDED_AXIS, (crop_table["row_z"] - mean) / sd, (crop_table["column_z"] - mean) / sd, strict=True)
    write_rows(out / "peak-cuts.tsv.gz", [{"offset": a, "row_z": b, "column_z": c} for a, b, c in cuts])
    print(json.dumps(record["crop_against_strip"], indent=1))
    print(json.dumps({name: entry["causes"] for name, entry in record["assignment"].items()}, indent=1))


def check_cmd(out: Path) -> None:
    """rate.json and the assignments of peak.json from the retained tables."""
    rate = json.loads((out / "rate.json").read_text())
    ps.compare(rate_record(out, rate["seed"], rate["seed_source"]["sources"][0]), rate, "rate", ps.TABLE_TOLERANCE)
    peak = json.loads((out / "peak.json").read_text())
    again = read_assignments(out, peak["readings"], blind_flags(peak["controls"]))
    for name, entry in again.items():
        stored_entry = peak["assignment"][name]
        for key in ("causes", "flags", "null_maps", "null_maps_reaching_z"):
            if entry[key] != stored_entry[key]:
                raise ValueError(f"the {name} {key} differ from the tables")
    print("check passed")


def shard_of(text: str) -> tuple[int, int]:
    index, count = (int(v) for v in text.split("/"))
    if not 0 <= index < count:
        raise argparse.ArgumentTypeError("a shard is I/N with 0 <= I < N")
    return index, count


def main(argv: list[str] | None = None) -> None:
    import qrng_seeds

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for command, names in (
        ("filter", ("wide", "work")),
        ("null", ("calib", "wide", "work", "out")),
        ("crop", ("calib", "wide", "out")),
        ("rate", ("out",)),
        ("peak", ("calib", "wide", "work", "out")),
        ("check", ("out",)),
    ):
        one = commands.add_parser(command)
        for name in names:
            one.add_argument(f"--{name}", type=Path, required=True)
        if command in ("filter", "null"):
            one.add_argument("--strip", choices=[*ps.STRIPS.values(), *NEIGHBORS.values()], required=True)
        if command == "crop":
            one.add_argument("--sector", type=int, choices=sorted(NEIGHBORS), required=True)
            one.add_argument("--stride", type=int, nargs=2, default=(1, 1))
            one.add_argument("--shard", type=shard_of, default=(0, 1))
        if command == "rate":
            qrng_seeds.add_seed_argument(one, "--seed", required=True, help="qrng:<draw>#<index> of the bootstrap")
    args = parser.parse_args(argv)
    if args.command == "filter":
        filter_cmd(args.wide, args.work, args.strip)
    elif args.command == "null":
        null_cmd(args.calib, args.wide, args.work, args.out, args.strip)
    elif args.command == "crop":
        crop_cmd(args.calib, args.wide, args.out, args.sector, tuple(args.stride), args.shard)
    elif args.command == "rate":
        ps.write_json(args.out / "rate.json", rate_record(args.out, args.seed, args.seed_source))
    elif args.command == "peak":
        peak_cmd(args.calib, args.wide, args.work, args.out)
    else:
        check_cmd(args.out)


if __name__ == "__main__":
    main()
