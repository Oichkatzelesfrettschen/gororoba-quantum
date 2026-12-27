"""Forced reads of the stage 3 reader at the sector 19 candidates of Rice and Laughlin 2020.

Usage, with OUT the tables directory beside this file and DATA a directory outside the checkout:
  python rice_laughlin_forced.py medians                the flux-injection medians that PREDICTION.md records
  python rice_laughlin_forced.py plan DATA OUT          tile centers from the published places (Horizons only)
  python rice_laughlin_forced.py fetch DATA OUT N...    one 84 x 84 px TESScut tile per candidate
  python rice_laughlin_forced.py cone DATA OUT N...     the Gaia DR3 cone of each tile
  python rice_laughlin_forced.py run DATA OUT N         one candidate on the card -> OUT/scores/NN.json
  python rice_laughlin_forced.py table OUT [--check]    the tables from OUT/published.tsv and OUT/scores/
  python rice_laughlin_forced.py second run DATA OUT N  the second read of one candidate -> OUT/second/scores/NN.json
  python rice_laughlin_forced.py second table OUT       the tables of the second read -> OUT/second/

known_body_control.py writes the positive control, OUT/control/.

The reader is stage 3 of blind_search_ccd.py: the V4 background, the matched filter of the fitted ePSF, the Huber
score images, the robust stacked sum and its empirical null. PREDICTION.md fixes the families of tracks of both
reads, the controls, the reach and the verdicts.
"""

from __future__ import annotations

import csv
import json
import math
import os
import statistics
import sys
import time
import urllib.parse
import zipfile
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from scipy.ndimage import binary_dilation, uniform_filter

HERE = Path(__file__).resolve().parent
STAR = HERE.parent
sys.path.insert(0, str(STAR))
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))

from tess.blind_search import (  # noqa: E402
    apparent_radec,
    centre_kernel,
    huber_kappa,
    matched_filter,
    score_images,
    velocity_grid,
)

SECTOR = 19
TILE = 84
EDGE = 12
STEP = 8
MAX_STEPS = 10
PLACE_RADIUS = 2.0
# JD 2458838.92, the last unmasked time of the published places, in BTJD.
EPOCH = 1838.92
FIRST_TIME = 1815.6
VECTOR_SPAN = (1815.0, 1842.0)
REFERENCE_V = 21.27
REFERENCE_FLUX = 0.91
DISTANCE_LOW = 30.0
DISTANCE_RATIO = 1.1
# Trial distances of the null's track pool: 30 au times 1.1 to the k for k = 0 to 20.
POOL_TOP = 20
# Geometry.shifts pools from this many distances up: the three bracket distances of a place take 0.05 s serially.
POOLED_DISTANCES = 8
# blind_search_s19.MIN_COVERAGE and blind_search_ccd.NULL_MIN_SAMPLES, restated so that the scoring path imports
# without the engine; run checks the null against the engine's own.
MIN_COVERAGE = 0.5
NULL_MIN_SAMPLES = 64
NULL_COUNT = 24
# The largest difference of a NumPy null map from its card recomputation that table --check accepts.
NULL_BOUND = 1e-6
NULL_RADIUS = 50
MIN_TRANSLATES = 3
SCIENCE_COLUMNS = (45, 2092)
SCIENCE_ROWS = (1, 2048)
TILE_LIMIT = 200_000_000
TOTAL_LIMIT = 2_200_000_000

Offset = tuple[int, int]


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def tsv(header: tuple[str, ...], body: list[tuple[Any, ...]]) -> str:
    return "".join("\t".join(str(c) for c in row) + "\n" for row in [header, *body])


def published(out: Path) -> dict[tuple[int, str], dict[str, str]]:
    return {(int(r["number"]), r["baseline"]): r for r in rows(out / "published.tsv")}


def flux_e_s(v_mag: float) -> float:
    """Flux of a source of magnitude V on the scale that puts V 21.27 at 0.91 e/s."""
    return REFERENCE_FLUX * 10.0 ** (-0.4 * (v_mag - REFERENCE_V))


def trial_distance(k: int) -> float:
    return DISTANCE_LOW * DISTANCE_RATIO**k


def bracket_distances(distance: float) -> tuple[float, float]:
    """The two trial distances 30 au x 1.1^k and x 1.1^(k + 1) that bracket a distance of 30 au or more."""
    k = math.floor(math.log(distance / DISTANCE_LOW) / math.log(DISTANCE_RATIO))
    return trial_distance(k), trial_distance(k + 1)


def unit(ra_deg: float, dec_deg: float) -> np.ndarray:
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    return np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])


def level(score: float, controls: list[float]) -> tuple[int, Fraction]:
    """b, the controls at or above the score, and (b + 1) / (K + 1)."""
    if not controls or not all(math.isfinite(v) for v in (score, *controls)):
        raise ValueError("the level needs a finite score and finite controls")
    b = sum(c >= score for c in controls)
    return b, Fraction(b + 1, len(controls) + 1)


def verdict(score: float, controls: list[float], reach: float | None) -> str:
    if not controls or reach is None or reach < 0.5:
        return "cannot reach"
    if level(score, controls)[0] == 0:
        return "confirms"
    if reach >= 0.8 and score < statistics.median(controls):
        return "contradicts"
    return "undecided"


def midrank(score: float, controls: list[float]) -> Fraction:
    """The mid-rank of the score among itself and its controls, scaled to (0, 1)."""
    below = sum(c < score for c in controls)
    ties = sum(c == score for c in controls)
    return Fraction(2 * below + ties + 1, 2 * (len(controls) + 1))


def permutation_p(ranks: list[Fraction], sizes: list[int]) -> tuple[Fraction, Fraction]:
    """The mean mid-rank and its exact two-sided p: each rank uniform over 1..K + 1 and independent."""
    if not ranks or len(ranks) != len(sizes):
        raise ValueError("one control count for every rank")
    law: dict[Fraction, Fraction] = {Fraction(0): Fraction(1)}
    for k in sizes:
        step = [Fraction(2 * j + 1, 2 * (k + 1)) for j in range(k + 1)]
        new: dict[Fraction, Fraction] = {}
        for total, p in law.items():
            for u in step:
                new[total + u] = new.get(total + u, Fraction(0)) + p / (k + 1)
        law = new
    n = len(ranks)
    mean = sum(ranks, Fraction(0)) / n
    half = Fraction(1, 2)
    p = sum((q for total, q in law.items() if abs(total / n - half) >= abs(mean - half)), Fraction(0))
    return mean, p


def place_pixels(place: np.ndarray) -> np.ndarray:
    """The integer pixels within PLACE_RADIUS of the place (column, row)."""
    low = np.floor(place - PLACE_RADIUS).astype(int)
    high = np.ceil(place + PLACE_RADIUS).astype(int)
    found = [
        (x, y)
        for x in range(low[0], high[0] + 1)
        for y in range(low[1], high[1] + 1)
        if math.hypot(x - place[0], y - place[1]) <= PLACE_RADIUS
    ]
    return np.array(found)


def translate_offsets(
    pixels: np.ndarray, shifts: np.ndarray, displacement: np.ndarray, size: int = TILE, edge: int = EDGE
) -> list[Offset]:
    """Integer offsets of 8 k px across the track, k nonzero, that keep every stacked pixel edge px inside the tile.

    pixels is (m, 2) output pixels, shifts (tracks, bins, 2); a stacked pixel is pixel + offset + shift.
    """
    across = np.array([-displacement[1], displacement[0]], float)
    across /= np.linalg.norm(across)
    low = pixels.min(0) + shifts.reshape(-1, 2).min(0)
    high = pixels.max(0) + shifts.reshape(-1, 2).max(0)
    out = []
    for k in [s * m for m in range(1, MAX_STEPS + 1) for s in (1, -1)]:
        offset = np.rint(STEP * k * across).astype(int)
        if (low + offset >= edge).all() and (high + offset <= size - 1 - edge).all():
            out.append((int(offset[0]), int(offset[1])))
    return out


def shift_stack(cube: np.ndarray, dx: np.ndarray, dy: np.ndarray) -> np.ndarray:
    """shift_sum of every image of cube (images, bins, height, width) by one track, one slice addition per bin."""
    count, bins, height, width = cube.shape
    out = np.zeros((count, height, width))
    for t in range(bins):
        sx, sy = int(dx[t]), int(dy[t])
        x0, x1 = max(0, -sx), min(width, width - sx)
        y0, y1 = max(0, -sy), min(height, height - sy)
        if x0 < x1 and y0 < y1:
            out[:, y0:y1, x0:x1] += cube[:, t, y0 + sy : y1 + sy, x0 + sx : x1 + sx]
    return out


def stack_at(images: tuple[np.ndarray, ...], shifts: np.ndarray, pixels: np.ndarray) -> list[np.ndarray]:
    """For each image (bins, height, width), the sum over bins of its value at pixel + shift, per track and pixel.

    shifts is (tracks, bins, 2) column-row, pixels (m, 2); a term outside the image is zero.
    """
    bins, height, width = images[0].shape
    out = [np.empty((len(shifts), len(pixels))) for _ in images]
    t = np.arange(bins)[None, :, None]
    for start in range(0, len(shifts), 128):
        part = shifts[start : start + 128]
        x = part[:, :, 0, None] + pixels[None, None, :, 0]
        y = part[:, :, 1, None] + pixels[None, None, :, 1]
        inside = (x >= 0) & (x < width) & (y >= 0) & (y < height)
        x, y = np.where(inside, x, 0), np.where(inside, y, 0)
        for image, total in zip(images, out, strict=True):
            total[start : start + len(part)] = np.where(inside, image[t, y, x], 0.0).sum(1)
    return out


def null_maps(
    u: np.ndarray, w: np.ndarray, pool: np.ndarray, seed: int, kappa: float, mode: str = "nearest"
) -> tuple[np.ndarray, np.ndarray]:
    """blind_search_ccd.empirical_null in NumPy: per pixel, the mean and standard deviation of the robust score of
    NULL_COUNT tracks of the pool, over the pixels within NULL_RADIUS along each axis. Mode "nearest" replicates the
    edge pixels into that box, as the engine does; mode "constant" pools the pixels of the image alone."""
    cube = np.stack([u, w, (w > 0).astype(np.float64)])
    picks = np.random.default_rng(seed).choice(len(pool), size=min(NULL_COUNT, len(pool)), replace=False)
    total = np.zeros(w.shape[1:])
    square = np.zeros_like(total)
    weight = np.zeros_like(total)
    for k in sorted(picks):
        su, sw, cover = shift_stack(cube, pool[k][:, 0], pool[k][:, 1])
        ok = (cover >= MIN_COVERAGE * len(w)) & (sw > 0)
        robust = np.where(ok, su / (math.sqrt(kappa) * np.sqrt(np.maximum(sw, 1e-30))), 0.0)
        total += robust
        square += robust * robust
        weight += ok
    size = 2 * NULL_RADIUS + 1
    area = float(size * size)

    def pooled(image: np.ndarray) -> np.ndarray:
        return uniform_filter(image, size, mode=mode, cval=0.0) * area

    count = pooled(weight)
    live = count >= NULL_MIN_SAMPLES
    mean = np.where(live, pooled(total) / np.maximum(count, 1.0), np.nan)
    second = np.where(live, pooled(square) / np.maximum(count, 1.0), np.nan)
    variance = second - mean * mean
    return mean, np.where(live & (variance > 0), np.sqrt(np.abs(variance)), np.nan)


def family_snr(
    u: np.ndarray,
    w: np.ndarray,
    null: tuple[np.ndarray, np.ndarray],
    shifts: np.ndarray,
    pixels: np.ndarray,
    kappa: float,
) -> np.ndarray:
    """The stage 3 snr of every track at every pixel, (tracks, m); NaN without coverage, weight or null."""
    height, width = w.shape[1:]
    su, sw, cover = stack_at((u, w, (w > 0).astype(np.float64)), shifts, pixels)
    mean = np.full(len(pixels), np.nan)
    scale = np.full(len(pixels), np.nan)
    inside = (pixels >= 0).all(1) & (pixels[:, 0] < width) & (pixels[:, 1] < height)
    mean[inside] = null[0][pixels[inside, 1], pixels[inside, 0]]
    scale[inside] = null[1][pixels[inside, 1], pixels[inside, 0]]
    ok = (cover >= MIN_COVERAGE * len(w)) & (sw > 0)
    robust = su / (math.sqrt(kappa) * np.sqrt(np.where(ok, sw, 1.0)))
    return np.where(ok, (robust - mean[None]) / scale[None], np.nan)


class Geometry:
    """The tracks of one published row on one time axis."""

    def __init__(self, wcs: Any, times: np.ndarray, table: tuple[np.ndarray, np.ndarray], row: dict[str, str]) -> None:
        from blind_s19_cross_data import tess_at

        self.wcs, self.times, self.table = wcs, times, table
        self.tess = tess_at(table, times)
        self.tess0 = tess_at(table, np.array([EPOCH]))[0]
        self.n0 = unit(float(row["ra_deg"]), float(row["dec_deg"]))
        self.distance = float(row["distance_au"])
        self.place = wcs.all_world2pix([[float(row["ra_deg"]), float(row["dec_deg"])]], 0)[0]
        self.span = float(times[-1] - times[0])

    def positions(self, distance: float, velocities: np.ndarray, times: np.ndarray, tess: np.ndarray) -> np.ndarray:
        """Cutout (column, row) of each velocity at each time, (velocities, times, 2)."""
        # apparent_radec of every velocity at once, the same elementwise operations in the same order.
        n = self.n0 / np.linalg.norm(self.n0)
        moved = (times - EPOCH)[None, :, None] * velocities[:, None, :]
        p = (distance * n + moved - (tess - self.tess0)).reshape(-1, 3)
        ra = np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360.0
        dec = np.degrees(np.arcsin(p[:, 2] / np.linalg.norm(p, axis=1)))
        flat = self.wcs.all_world2pix(np.stack([ra, dec], axis=1), 0)
        return flat.reshape(len(velocities), len(times), 2)

    def shifts(self, distances: list[float]) -> tuple[np.ndarray, list[tuple[float, np.ndarray]]]:
        """The distinct integer pixel tracks relative to the place at the epoch, with distance and velocity. The
        tracks of each distance come from the process pool from POOLED_DISTANCES distances up, and the first distance
        that gives a track keeps it, in the order of distances."""
        import parallel

        found: dict[bytes, tuple[np.ndarray, float, np.ndarray]] = {}
        items = [(self, distance) for distance in distances]
        answers = parallel.ordered_map(distance_tracks, items, min_items=POOLED_DISTANCES)
        for distance, (grid, tracks) in zip(distances, answers, strict=True):
            for v, track in zip(grid, tracks, strict=True):
                found.setdefault(track.tobytes(), (track, distance, v))
        return np.stack([f[0] for f in found.values()]), [(f[1], f[2]) for f in found.values()]


def distance_tracks(item: tuple[Geometry, float]) -> tuple[np.ndarray, np.ndarray]:
    """The velocity grid of one distance and the integer pixel track of each velocity, relative to the place."""
    geometry, distance = item
    grid = velocity_grid(geometry.n0, distance, geometry.span)
    pix = geometry.positions(distance, grid, geometry.times, geometry.tess)
    return grid, np.rint(pix - geometry.place).astype(int)


def reference_velocity(geometry: Geometry, shift: np.ndarray, first: float) -> tuple[np.ndarray, int, float]:
    """The velocity at the published distance whose displacement from first to the epoch is nearest the published
    shift under either sign, that sign, and the misfit in px."""
    from blind_s19_cross_data import tess_at

    grid = velocity_grid(geometry.n0, geometry.distance, geometry.span)
    ends = np.array([first, EPOCH])
    pix = geometry.positions(geometry.distance, grid, ends, tess_at(geometry.table, ends))
    disp = pix[:, 1] - pix[:, 0]
    misfit = np.stack([np.linalg.norm(disp - sign * shift, axis=1) for sign in (1, -1)])
    s, k = np.unravel_index(np.argmin(misfit), misfit.shape)
    return grid[k], 1 if s == 0 else -1, float(misfit[s, k])


def reversal_guard(table: tuple[np.ndarray, np.ndarray], t0: float, n0: np.ndarray) -> float:
    """blind_search_s19.reversal_null_guard on an in-memory vector table: TESS tangential speed, au per day."""
    from blind_s19_cross_data import tess_at

    from tess.blind_search import escape_speed_au_day

    near = tess_at(table, np.array([t0 - 0.5, t0 + 0.5]))
    velocity = near[1] - near[0]
    speed = float(np.linalg.norm(velocity - (velocity @ n0) * n0))
    if speed < 2.0 * escape_speed_au_day(DISTANCE_LOW + 1.0):
        raise ValueError("time reversal is no null at this place")
    return speed


def read_row(
    row: dict[str, str],
    axes: tuple[Geometry, Geometry],
    images: tuple[tuple[np.ndarray, ...], tuple[np.ndarray, ...]],
    nulls: tuple[tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]],
    kappa: float,
    size: int = TILE,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """The forced score and controls of one published row, and what the injections reuse. size is the side of the
    square the images cover."""
    forward, reverse = axes
    pixels = place_pixels(forward.place)
    distances = list(bracket_distances(forward.distance))
    families = [g.shifts(distances) for g in axes]
    shift = np.array([float(row["shift_x"]), float(row["shift_y"])])
    velocity, sign, misfit = reference_velocity(forward, shift, float(forward.times[0]))
    reference = [g.positions(g.distance, velocity[None], g.times, g.tess)[0] for g in axes]
    displacement = reference[0][-1] - reference[0][0]

    def snr(d: int, offset: Offset) -> np.ndarray:
        u, w = images[d][:2]
        return family_snr(u, w, nulls[d], families[d][0], pixels + np.array(offset), kappa)

    zero = [snr(0, (0, 0)), snr(1, (0, 0))]
    members = [np.isfinite(z) for z in zero]
    if not all(m.any() for m in members):
        raise ValueError("no track of the family has coverage at the published place")
    offsets = translate_offsets(pixels, np.concatenate([f[0] for f in families]), displacement, size)
    rule = "family"
    if len(offsets) < MIN_TRANSLATES:
        tracks = np.rint(np.stack(reference) - forward.place).astype(int)
        offsets = translate_offsets(pixels, tracks, displacement, size)
        rule = "reference"
    controls, dropped = [], []
    for d, name in enumerate(("forward", "reverse")):
        for offset in ([(0, 0)] if d else []) + offsets:
            values = zero[d][members[d]] if offset == (0, 0) else snr(d, offset)[members[d]]
            if np.isfinite(values).all():
                controls.append({"direction": name, "offset": list(offset), "score": float(values.max())})
            else:
                dropped.append({"direction": name, "offset": list(offset)})
    best = np.unravel_index(np.nanargmax(zero[0]), zero[0].shape)
    distance, v = families[0][1][best[0]]
    east = np.cross([0.0, 0.0, 1.0], forward.n0)
    east /= np.linalg.norm(east)
    record = {
        "score": float(zero[0][members[0]].max()),
        "best_distance_au": float(distance),
        "best_v_east_au_day": float(v @ east),
        "best_v_north_au_day": float(v @ np.cross(forward.n0, east)),
        "best_pixel": [int(c) for c in pixels[best[1]]],
        "place_pixel": [float(c) for c in forward.place],
        "trial_distances_au": distances,
        "members": [int(m.sum()) for m in members],
        "members_uncovered": [int((~m).sum()) for m in members],
        "translate_rule": rule,
        "controls": controls,
        "dropped": dropped,
        "reference_displacement_px": [float(c) for c in displacement],
        "published_shift_sign": sign,
        "published_shift_misfit_px": misfit,
    }
    keep = {"pixels": pixels, "shifts": families[0][0], "members": members[0], "track": reference[0]}
    return record, keep


def fit_tile(field: dict[str, np.ndarray], wcs: Any, catalog: Any, flux: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The residual cube of the tile under its star model on the card, and the ePSF grid."""
    import blind_search_ccd as engine
    import remote_field_photometry as rfp

    source = rfp.built_source(catalog, {**field, "flux": flux}, wcs, SECTOR)
    residual, grid = engine.gpu_residual(source)
    return residual.astype(np.float32).astype(np.float64), grid


def score_tile(cube: np.ndarray, axis: np.ndarray, grid: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The Huber score images, weights and matched-filter sums of a residual cube under the V4 background."""
    import blind_search_ccd as engine

    residual, variance = engine.stage3_background(cube, axis, "V4")
    f, w = matched_filter(residual, variance, centre_kernel(grid), workers=engine.MATCHED_FILTER_WORKERS)
    return score_images(f, w), w, f


def evaluate(
    field: dict[str, np.ndarray],
    wcs: Any,
    catalog: Any,
    primary: dict[str, str],
    secondary: dict[str, str] | None,
    table: tuple[np.ndarray, np.ndarray],
) -> dict[str, Any]:
    """One candidate on the card: star model, V4 background, forced scores, controls and injections."""
    import blind_search_ccd as engine
    import blind_search_s19 as s19

    times = np.asarray(field["time"], np.float64)
    size = field["flux"].shape[1]
    t0 = 0.5 * float(times[0] + times[-1])
    reversed_times = reversed_axis(times)
    kappa = huber_kappa()

    axes = (Geometry(wcs, times, table, primary), Geometry(wcs, reversed_times, table, primary))
    speed = reversal_guard(table, t0, axes[0].n0)
    residual, grid = fit_tile(field, wcs, catalog, field["flux"])
    both = (score_tile(residual, times, grid), score_tile(residual[::-1].copy(), reversed_times, grid))
    pool_distances = [trial_distance(k) for k in range(POOL_TOP + 1)]
    pools = [g.shifts(pool_distances)[0] for g in axes]
    seed = engine.NULL_TRACK_SEED
    nulls = (
        null_maps(*both[0][:2], pools[0], seed, kappa),
        null_maps(*both[1][:2], pools[1], seed, kappa),
    )

    # The NumPy null against the engine's on the card, forward axis.
    u, w, f = both[0]
    pad = int(np.abs(pools[0]).max()) + 1
    gpu = engine.GpuStack(u, f, w, (w > 0).astype(np.float64), int(np.argmax(np.diff(times))) + 1, pad)
    shift_list = list(pools[0])
    card = engine.empirical_null(
        gpu, shift_list, (0, w.shape[1], 0, w.shape[2]), kappa, MIN_COVERAGE * len(times), seed=seed
    )
    check = []
    for mine, theirs in zip(nulls[0], card, strict=True):
        live = np.isfinite(mine) & np.isfinite(theirs)
        check.append(
            {
                "compared": int(live.sum()),
                "mask_differs": int((np.isfinite(mine) != np.isfinite(theirs)).sum()),
                "largest_difference": float(np.abs(mine[live] - theirs[live]).max()),
            }
        )
    del gpu
    engine.release_gpu()

    record, keep = read_row(primary, axes, both, nulls, kappa, size)
    result: dict[str, Any] = {
        "bins": len(times),
        "null_tracks": [len(p) for p in pools],
        "null_check": check,
        "tess_tangential_au_day": speed,
        "primary": record,
    }
    if secondary is not None:
        other = (Geometry(wcs, times, table, secondary), Geometry(wcs, reversed_times, table, secondary))
        result["pca"] = read_row(secondary, other, both, nulls, kappa, size)[0]

    flux = flux_e_s(float(primary["v_mag"]))
    amplitude = flux / float(centre_kernel(grid).sum())
    injected = []
    for control in record["controls"]:
        if control["direction"] != "forward":
            continue
        track = keep["track"] + np.array(control["offset"])
        cube = s19.inject(np.array(field["flux"], np.float64), grid, times, [track], amplitude)
        cube_residual, cube_grid = fit_tile(field, wcs, catalog, cube.astype(np.float32))
        cube_images = score_tile(cube_residual, times, cube_grid)
        null = null_maps(*cube_images[:2], pools[0], seed, kappa)
        values = family_snr(
            *cube_images[:2], null, keep["shifts"], keep["pixels"] + np.array(control["offset"]), kappa
        )[keep["members"]]
        inside = np.rint(track).astype(int)
        placed = int(((inside >= 5) & (inside < size - 5)).all(1).sum())
        injected.append(
            {
                "offset": control["offset"],
                "score": float(values.max()) if np.isfinite(values).all() else None,
                "bins_placed": placed,
            }
        )
    result.update(flux_e_s=flux, amplitude=amplitude, injected=injected)
    return result


def read_tile(archive: Path, camera: int, ccd: int) -> tuple[dict[str, np.ndarray], Any, dict[str, Any]]:
    """Three-hour bins of one TESScut tile as field_reader.read_field forms them from four (same bin labels, bin
    reduction and saturation dilation), and the tile's corner and pixels off the science area, which are masked."""
    from astropy.io import fits
    from astropy.wcs import WCS

    import parallel
    from tess.field_reader import bin_edges, reduce_bin, tile_member
    from tess.paired import tile_corner

    member = tile_member(archive, SECTOR, camera, ccd)
    with zipfile.ZipFile(archive) as z, fits.open(z.open(member)) as h:
        data = h[1].data
        t = np.asarray(data["TIME"]).copy()
        quality = np.asarray(data["QUALITY"]).copy()
        cube = np.asarray(data["FLUX"], np.float32).copy()
        left, bottom = tile_corner(h[1].header)
        wcs = WCS(h[2].header)
    if cube.shape[1:] != (TILE, TILE):
        raise ValueError(f"tile of shape {cube.shape[1:]}")
    ok = (quality == 0) & np.isfinite(t)
    if not ok.any():
        raise ValueError("no usable frame")
    if not np.nanmedian(cube[ok]) > 0:
        raise ValueError("nonpositive flux median")
    edges = bin_edges(t, ok)
    items = [(t[(edges == i) & ok], cube[(edges == i) & ok]) for i in np.unique(edges[ok])]
    times, frames, saturated = zip(*parallel.ordered_map(reduce_bin, items), strict=True)
    mask = binary_dilation(np.array(saturated), structure=np.ones((1, 15, 1)))
    column, row = left + np.arange(TILE), bottom + np.arange(TILE)
    science = (
        (column >= SCIENCE_COLUMNS[0])
        & (column <= SCIENCE_COLUMNS[1])
        & ((row >= SCIENCE_ROWS[0]) & (row <= SCIENCE_ROWS[1]))[:, None]
    )
    if not science.any():
        raise ValueError("no science pixel")
    if (mask | ~science[None]).all():
        raise ValueError("no unmasked pixel")
    images = np.asarray(frames)
    if not np.isfinite(images[:, science]).all() or np.all(images[:, science] == 0, axis=0).any():
        raise ValueError("invalid detector support")
    info = {"corner": [left, bottom], "pixels_off_science": int((~science).sum())}
    return {"time": np.asarray(times), "flux": images, "mask": mask | ~science[None]}, wcs, info


def vector_table(data: Path) -> tuple[tuple[np.ndarray, np.ndarray], str]:
    from blind_s19_cross_data import horizons_table

    times, vectors, meta = horizons_table(data, "tess-s19", *VECTOR_SPAN)
    return (times, vectors), meta["sha256"]


def plan(data: Path, out: Path) -> None:
    """Tile centers: the sky midpoint of the reflex track (no intrinsic velocity) that ends at the published place."""
    from blind_s19_cross_data import tess_at

    data.mkdir(parents=True, exist_ok=True)
    table, digest = vector_table(data)
    ends = np.array([FIRST_TIME, EPOCH])
    tess, tess0 = tess_at(table, ends), tess_at(table, np.array([EPOCH]))[0]
    body = []
    for (number, baseline), row in sorted(published(out).items()):
        if baseline != "poly":
            continue
        n0 = unit(float(row["ra_deg"]), float(row["dec_deg"]))
        radec = apparent_radec(ends, tess, EPOCH, tess0, n0, float(row["distance_au"]), np.zeros(3))
        middle = unit(*radec[0]) + unit(*radec[1])
        middle /= np.linalg.norm(middle)
        ra = math.degrees(math.atan2(middle[1], middle[0])) % 360.0
        dec = math.degrees(math.asin(middle[2]))
        body.append((number, row["camera"], row["ccd"], f"{ra:.6f}", f"{dec:.6f}", digest))
    text = tsv(("number", "camera", "ccd", "ra_deg", "dec_deg", "vectors_sha256"), body)
    (out / "plan.tsv").write_text(text)
    print(text, end="")


def utc() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def planned(out: Path, number: int) -> dict[str, str]:
    return next(r for r in rows(out / "plan.tsv") if int(r["number"]) == number)


PROVENANCE = ("number", "service", "bytes", "sha256", "requested_utc", "fetched_utc", "query")


def fetch(data: Path, out: Path, numbers: list[int]) -> None:
    from blind_s19_cross_data import TESSCUT, download

    folder = data / "tiles"
    folder.mkdir(parents=True, exist_ok=True)
    record = out / "provenance.tsv"
    held = rows(record) if record.exists() else []
    for number in numbers:
        path = folder / f"{number:02}.zip"
        if path.exists() and any(int(r["number"]) == number for r in held):
            continue
        total = sum(int(r["bytes"]) for r in held)
        if total >= TOTAL_LIMIT:
            raise SystemExit(f"{total} bytes fetched; the limit is {TOTAL_LIMIT}")
        row = planned(out, number)
        query = urllib.parse.urlencode(
            {"ra": row["ra_deg"], "dec": row["dec_deg"], "y": TILE, "x": TILE, "units": "px", "sector": SECTOR}
        )
        partial = path.with_suffix(".part")
        requested = utc()
        digest, size = download(f"{TESSCUT}?{query}", partial)
        if not zipfile.is_zipfile(partial):
            raise SystemExit(f"candidate {number}: TESScut returned no archive")
        os.replace(partial, path)
        held.append(
            dict(
                zip(PROVENANCE, map(str, (number, "MAST TESScut", size, digest, requested, utc(), query)), strict=True)
            )
        )
        record.write_text(tsv(PROVENANCE, [tuple(r[c] for c in PROVENANCE) for r in held]))
        print(number, size, digest, sep="\t", flush=True)
        if size > TILE_LIMIT or total + size > TOTAL_LIMIT:
            raise SystemExit(f"candidate {number}: {size} bytes, {total + size} in all: over a limit")


def cone(data: Path, out: Path, numbers: list[int]) -> None:
    import remote_field_photometry as rfp

    folder = data / "cones"
    (folder / "queries").mkdir(parents=True, exist_ok=True)
    for number in numbers:
        row = planned(out, number)
        count, digest, _ = rfp.assemble_cone(folder, f"c{number:02}", float(row["ra_deg"]), float(row["dec_deg"]))
        print(number, count, digest, sep="\t", flush=True)


def read_cone(data: Path, number: int) -> Any:
    from astropy.table import Table

    name = f"c{number:02}"
    count = int((data / "cones" / "queries" / f"{name}-count.csv").read_text().splitlines()[1])
    catalog = Table.read(data / "cones" / f"{name}-full.csv", format="ascii.csv")
    catalog.rename_column("designation", "DESIGNATION")
    if not len(catalog) == count == len(set(catalog["DESIGNATION"])):
        raise ValueError("cone disagrees with its count")
    return catalog


def card_free(need_gib: float = 4.0) -> None:
    import torch

    free, _ = torch.cuda.mem_get_info()
    if free < need_gib * 2**30:
        raise SystemExit(f"{free / 2**30:.1f} GiB of card memory free; {need_gib} needed")


def run(data: Path, out: Path, number: int) -> None:
    import torch

    start = time.perf_counter()
    card_free()
    rows_by_key = published(out)
    primary, secondary = rows_by_key[number, "poly"], rows_by_key[number, "PCA"]
    same = all(primary[c] == secondary[c] for c in ("ra_deg", "dec_deg", "distance_au"))
    field, wcs, info = read_tile(data / "tiles" / f"{number:02}.zip", int(primary["camera"]), int(primary["ccd"]))
    table, digest = vector_table(data)
    catalog = read_cone(data, number)
    result = evaluate(field, wcs, catalog, primary, None if same else secondary, table)
    result.update(
        number=number,
        tile=info,
        stars=len(catalog),
        vectors_sha256=digest,
        seconds=round(time.perf_counter() - start, 1),
        peak_card_bytes=int(torch.cuda.max_memory_reserved()),
        run_utc=utc(),
    )
    folder = out / "scores"
    folder.mkdir(exist_ok=True)
    (folder / f"{number:02}.json").write_text(json.dumps(result, indent=1) + "\n")
    print(number, f"S {result['primary']['score']:.3f}", f"{result['seconds']} s", flush=True)


# The second read: straight tracks of constant rate about the published shift.
# Index 0 of docs/evidence/anu_qrng/draw-2026-12-27T032429Z.json.
SECOND_NULL_SEED = 8010
# Offsets of the total displacement from the published shift, in px.
RATE_X = 13
RATE_Y = 2
RATES = tuple((a, b) for a in range(-RATE_X, RATE_X + 1) for b in range(-RATE_Y, RATE_Y + 1))
EXACT = RATES.index((0, 0))
FACTORS = (1.0, 0.7, 0.5)

Images = tuple[np.ndarray, np.ndarray, np.ndarray]


def straight_tracks(times: np.ndarray, displacements: np.ndarray) -> np.ndarray:
    """Integer pixel tracks (n, bins, 2) relative to the point at EPOCH, each at the constant rate that moves it by
    its displacement (n, 2) from the first bin to EPOCH."""
    fraction = (times - EPOCH) / (EPOCH - times[0])
    return np.rint(displacements[:, None, :] * fraction[None, :, None]).astype(int)


def reversed_axis(times: np.ndarray) -> np.ndarray:
    return times[0] + times[-1] - times[::-1]


def fits_tile(tracks: np.ndarray, pixels: np.ndarray, offset: Offset, size: int = TILE) -> np.ndarray:
    """(tracks, pixels): every stacked pixel of the member lies EDGE px or more inside the tile."""
    q = pixels + np.array(offset)
    low = tracks.min(1)[:, None, :] + q[None]
    high = tracks.max(1)[:, None, :] + q[None]
    return ((low >= EDGE) & (high <= size - 1 - EDGE)).all(2)


def second_null(images: Images, tracks: np.ndarray, kappa: float) -> tuple[np.ndarray, np.ndarray]:
    """The null of one family on one time axis, pooled over the pixels of the tile alone."""
    return null_maps(images[0], images[1], tracks, SECOND_NULL_SEED, kappa, mode="constant")


def box_null(total: np.ndarray, square: np.ndarray, weight: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """second_null's pooling by summed-area tables: per pixel, the box of NULL_RADIUS clipped to the image."""

    def pooled(image: np.ndarray) -> np.ndarray:
        table = np.pad(image, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        height, width = image.shape
        y, x = np.arange(height), np.arange(width)
        y0, y1 = np.maximum(y - NULL_RADIUS, 0), np.minimum(y + NULL_RADIUS + 1, height)
        x0, x1 = np.maximum(x - NULL_RADIUS, 0), np.minimum(x + NULL_RADIUS + 1, width)
        high = table[y1][:, x1] - table[y1][:, x0]
        return high - (table[y0][:, x1] - table[y0][:, x0])

    count = pooled(weight)
    live = count >= NULL_MIN_SAMPLES
    mean = np.where(live, pooled(total) / np.maximum(count, 1.0), np.nan)
    second = np.where(live, pooled(square) / np.maximum(count, 1.0), np.nan)
    variance = second - mean * mean
    return mean, np.where(live & (variance > 0), np.sqrt(np.abs(variance)), np.nan)


def card_null(images: Images, tracks: np.ndarray, kappa: float, split: int) -> tuple[np.ndarray, np.ndarray]:
    """second_null with the stacks formed on the card and pooled by box_null."""
    import blind_search_ccd as engine

    u, w, f = images
    gpu = engine.GpuStack(u, f, w, (w > 0).astype(np.float64), split, int(np.abs(tracks).max()) + 1)
    picks = np.random.default_rng(SECOND_NULL_SEED).choice(
        len(tracks), size=min(NULL_COUNT, len(tracks)), replace=False
    )
    total = np.zeros(w.shape[1:])
    square = np.zeros_like(total)
    weight = np.zeros_like(total)
    for k in sorted(picks):
        summed = gpu.stack(tracks[k][:, 0], tracks[k][:, 1]).sum(0)
        ok = (summed[3] >= MIN_COVERAGE * len(w)) & (summed[2] > 0)
        root = gpu.torch.sqrt(gpu.torch.clamp(summed[2], min=1e-30))
        robust = gpu.torch.where(ok, summed[0] / (math.sqrt(kappa) * root), gpu.torch.zeros_like(root))
        total += robust.cpu().numpy()
        square += (robust * robust).cpu().numpy()
        weight += ok.cpu().numpy()
    return box_null(total, square, weight)


def compare_maps(mine: tuple[np.ndarray, np.ndarray], theirs: tuple[np.ndarray, np.ndarray]) -> list[dict[str, Any]]:
    """For the mean and the standard deviation maps: pixels compared, masks that differ, largest difference."""
    found = []
    for a, b in zip(mine, theirs, strict=True):
        live = np.isfinite(a) & np.isfinite(b)
        found.append(
            {
                "compared": int(live.sum()),
                "mask_differs": int((np.isfinite(a) != np.isfinite(b)).sum()),
                "largest_difference": float(np.abs(a[live] - b[live]).max()),
            }
        )
    return found


def direct_flux(
    f: np.ndarray, w: np.ndarray, track: np.ndarray, pixel: np.ndarray, split: int, kernel_sum: float
) -> dict[str, list[float] | None]:
    """The matched-filter flux of one track (bins, 2) at one pixel in e/s and its error, sum F / sum W and
    1 / sqrt(sum W) times the sum of the kernel, over all bins and over the bins of each of the two orbits."""
    found: dict[str, list[float] | None] = {}
    for name, part in (("all", slice(None)), ("orbit1", slice(0, split)), ("orbit2", slice(split, None))):
        sf, sw = stack_at((f[part], w[part]), track[None, part], pixel[None])
        weight = float(sw[0, 0])
        found[name] = None if weight <= 0 else [float(sf[0, 0]) / weight * kernel_sum, kernel_sum / math.sqrt(weight)]
    return found


def reference_member(
    families: list[np.ndarray], pixels: np.ndarray, place: np.ndarray, size: int = TILE
) -> tuple[int, int] | None:
    """(rate index, pixel index) of the member that fits the tile at the place on both axes with the smallest |a| + |b|
    and then the pixel nearest the place: the exact published track at the nearest pixel where that one fits."""
    fits = fits_tile(families[0], pixels, (0, 0), size) & fits_tile(families[1], pixels, (0, 0), size)
    found = [
        (abs(RATES[k][0]) + abs(RATES[k][1]), float(np.hypot(*(pixels[m] - place))), k, m)
        for k, m in zip(*np.nonzero(fits), strict=True)
    ]
    if not found:
        return None
    best = min(found)
    return int(best[2]), int(best[3])


def read_family(
    place: np.ndarray,
    times: np.ndarray,
    displacement: np.ndarray,
    images: tuple[Images, Images],
    kappa: float,
    fallback: bool = False,
    size: int = TILE,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """One family of straight tracks at the place and at its translates on both time axes.

    displacement is the signed published shift. The translates are those that keep the reference track inside the
    tile on both axes: the exact track through the pixel nearest the place, or, with fallback, reference_member when
    that track fails at the place. A member counts only while it fits and has a score at the place and at every
    translate on both axes.
    """
    disps = displacement + np.array(RATES, float)
    families = [straight_tracks(axis, disps) for axis in (times, reversed_axis(times))]
    pixels = place_pixels(place)
    center = np.rint(place).astype(int)
    nulls = [second_null(images[d], families[d], kappa) for d in (0, 1)]
    at_place = fits_tile(families[0], pixels, (0, 0), size) & fits_tile(families[1], pixels, (0, 0), size)
    rate, pixel = EXACT, center
    fits_place = bool(fits_tile(np.stack([family[EXACT] for family in families]), center[None], (0, 0), size).all())
    if not fits_place and fallback:
        nearest = reference_member(families, pixels, place, size)
        if nearest is not None:
            rate, pixel, fits_place = nearest[0], pixels[nearest[1]], True
    reference = np.stack([family[rate] for family in families])
    offsets = translate_offsets(pixel[None], reference, displacement, size) if fits_place else []
    positions: list[tuple[int, Offset]] = [(d, offset) for d in (0, 1) for offset in [(0, 0), *offsets]]

    def snr(d: int, offset: Offset) -> np.ndarray:
        u, w = images[d][:2]
        return family_snr(u, w, nulls[d], families[d], pixels + np.array(offset), kappa)

    values = [snr(d, offset) for d, offset in positions] if fits_place else []
    members = at_place.copy()
    for (d, offset), found in zip(positions, values, strict=False):
        members &= fits_tile(families[d], pixels, offset, size) & np.isfinite(found)
    record: dict[str, Any] = {
        "read": bool(fits_place and members.any()),
        "total": members.size,
        "members_at_place": int(at_place.sum()),
        "members": int(members.sum()) if fits_place else 0,
        "exact_members": int(members[EXACT].sum()) if fits_place else 0,
        "reference_rate": list(RATES[rate]),
        "reference_pixel": [int(c) for c in pixel],
        "translates": [list(offset) for offset in offsets],
    }
    if record["read"]:
        best = np.unravel_index(np.argmax(np.where(members, values[0], -np.inf)), members.shape)
        record.update(
            score=float(values[0][members].max()),
            best_rate=list(RATES[best[0]]),
            best_pixel=[int(c) for c in pixels[best[1]]],
            controls=[
                {"direction": ("forward", "reverse")[d], "offset": list(offset), "score": float(found[members].max())}
                for (d, offset), found in zip(positions, values, strict=True)
                if not (d == 0 and offset == (0, 0))
            ],
        )
    keep = {
        "family": families[0],
        "axis_families": families,
        "members": members,
        "pixels": pixels,
        "rate": rate,
        "pixel": pixel,
        "offsets": offsets,
        "nulls": nulls,
    }
    return record, keep


def evaluate_second(
    field: dict[str, np.ndarray],
    wcs: Any,
    catalog: Any,
    row: dict[str, str],
    sign: int,
    table: tuple[np.ndarray, np.ndarray],
) -> dict[str, Any]:
    """Both families of one candidate on the card, with the injections and direct fluxes of the matched one."""
    import blind_search_ccd as engine
    import blind_search_s19 as s19

    times = np.asarray(field["time"], np.float64)
    size = field["flux"].shape[1]
    axis = reversed_axis(times)
    geometry = Geometry(wcs, times, table, row)
    speed = reversal_guard(table, 0.5 * float(times[0] + times[-1]), geometry.n0)
    kappa = huber_kappa()
    split = int(np.argmax(np.diff(times))) + 1
    shift = np.array([float(row["shift_x"]), float(row["shift_y"])])
    residual, grid = fit_tile(field, wcs, catalog, field["flux"])
    both = (score_tile(residual, times, grid), score_tile(residual[::-1].copy(), axis, grid))
    kernel_sum = float(centre_kernel(grid).sum())
    flux = flux_e_s(float(row["v_mag"]))
    families: dict[str, dict[str, Any]] = {}
    kept: dict[str, dict[str, Any]] = {}
    checks: list[list[dict[str, Any]]] = []
    for name, s in (("matched", sign), ("opposite", -sign)):
        record, keep = read_family(geometry.place, times, s * shift, both, kappa, fallback=name == "matched", size=size)
        record["sign"] = s
        families[name], kept[name] = record, keep
        if record["read"]:
            record["null_check"] = [
                item
                for d in (0, 1)
                for item in compare_maps(keep["nulls"][d], card_null(both[d], keep["axis_families"][d], kappa, split))
            ]
            checks.append(record["null_check"])
    engine.release_gpu()
    result: dict[str, Any] = {
        "bins": len(times),
        "split": split,
        "tess_tangential_au_day": speed,
        "place_pixel": [float(c) for c in geometry.place],
        "flux_e_s": flux,
        "kernel_sum": kernel_sum,
        "families": families,
    }
    matched, keep = families["matched"], kept["matched"]
    injected: list[dict[str, Any]] = []
    if matched["read"]:
        rate, center = keep["rate"], keep["pixel"]
        track = keep["family"][rate]
        result["direct"] = direct_flux(both[0][2], both[0][1], track, center, split, kernel_sum)
        fraction = (times - EPOCH) / (EPOCH - times[0])
        # The exact published track from the subpixel place, or the reference member's track from its own pixel.
        at_place = matched["reference_rate"] == [0, 0] and (center == np.rint(geometry.place)).all()
        start_point = geometry.place if at_place else center
        published_track = start_point + (sign * shift + np.array(RATES[rate]))[None] * fraction[:, None]
        for offset in keep["offsets"]:
            position = published_track + np.array(offset)
            inside = np.rint(position).astype(int)
            placed = int(((inside >= 5) & (inside < size - 5)).all(1).sum())
            pixel = center + np.array(offset)
            base = direct_flux(both[0][2], both[0][1], track, pixel, split, kernel_sum)
            for factor in FACTORS:
                amplitude = factor * flux / kernel_sum
                cube = s19.inject(np.array(field["flux"], np.float64), grid, times, [position], amplitude)
                cube_residual, cube_grid = fit_tile(field, wcs, catalog, cube.astype(np.float32))
                u, w, f = score_tile(cube_residual, times, cube_grid)
                null = second_null((u, w, f), keep["family"], kappa)
                found = family_snr(u, w, null, keep["family"], keep["pixels"] + np.array(offset), kappa)
                members = keep["members"]
                exact = found[rate][members[rate]]
                covered = np.isfinite(found[members]).all()
                injected.append(
                    {
                        "offset": list(offset),
                        "factor": factor,
                        "score": float(found[members].max()) if covered else None,
                        "exact_score": float(exact.max()) if covered and exact.size else None,
                        "bins_placed": placed,
                        "direct": direct_flux(f, w, track, pixel, split, kernel_sum),
                        "base": base,
                    }
                )
    result["injected"] = injected
    return result


def run_second(data: Path, out: Path, number: int) -> None:
    import torch

    start = time.perf_counter()
    card_free()
    row = published(out)[number, "poly"]
    sign = next(
        int(r["sign"]) for r in rows(out / "crosscheck.tsv") if int(r["number"]) == number and r["row"] == "poly"
    )
    field, wcs, info = read_tile(data / "tiles" / f"{number:02}.zip", int(row["camera"]), int(row["ccd"]))
    table, digest = vector_table(data)
    catalog = read_cone(data, number)
    result = evaluate_second(field, wcs, catalog, row, sign, table)
    result.update(
        number=number,
        tile=info,
        stars=len(catalog),
        vectors_sha256=digest,
        seconds=round(time.perf_counter() - start, 1),
        peak_card_bytes=int(torch.cuda.max_memory_reserved()),
        run_utc=utc(),
    )
    folder = out / "second" / "scores"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{number:02}.json").write_text(json.dumps(result, indent=1) + "\n")
    print(number, f"S {result['families']['matched'].get('score')}", f"{result['seconds']} s", flush=True)


def reaches(record: dict[str, Any], injected: list[dict[str, Any]], factor: float, key: str) -> float | None:
    """reach_of over the injections of one factor, on the family score or on the exact track's score."""
    items = [{"offset": i["offset"], "score": i[key]} for i in injected if i["factor"] == factor]
    return reach_of({"primary": {"controls": record["controls"]}, "injected": items})[0]


def share_text(value: float | None) -> str:
    return "-" if value is None else f"{value:.3f}"


def level_text(score: float, controls: list[float]) -> str:
    return str(level(score, controls)[1]) if controls else "-"


def flux_cells(value: list[float] | None) -> tuple[str, str]:
    return ("-", "-") if value is None else (f"{value[0]:.4f}", f"{value[1]:.4f}")


SECOND_COLUMNS = (
    "sign",
    "score",
    "control_median",
    "control_max",
    "controls",
    "at_or_above",
    "level",
    "forward_level",
    "reverse_level",
    "forward_median",
    "reverse_median",
    "reach_1.0",
    "reach_0.7",
    "reach_0.5",
    "exact_reach_1.0",
    "verdict",
    "best_a",
    "best_b",
)


def second_cells(
    name: str, record: dict[str, Any], injected: list[dict[str, Any]]
) -> tuple[tuple[Any, ...], dict[float, float | None]]:
    """The cells of one read family under the second read's level, reach and verdict rules, in SECOND_COLUMNS order,
    and its reach at each flux factor."""
    score, values = record["score"], controls_of(record)
    by_axis = {d: [c["score"] for c in record["controls"] if c["direction"] == d] for d in ("forward", "reverse")}
    reach = {f: reaches(record, injected, f, "score") if name == "matched" else None for f in FACTORS}
    exact = reaches(record, injected, 1.0, "exact_score") if name == "matched" else None
    used = reach[1.0] if exact is not None and exact > 0 else None
    cells = (
        record["sign"],
        f"{score:.3f}",
        median_text(values),
        f"{max(values):.3f}" if values else "-",
        len(values),
        level(score, values)[0] if values else "-",
        level_text(score, values),
        level_text(score, by_axis["forward"]),
        level_text(score, by_axis["reverse"]),
        median_text(by_axis["forward"]),
        median_text(by_axis["reverse"]),
        *(share_text(reach[f]) for f in FACTORS),
        share_text(exact),
        verdict(score, values, used),
        *record["best_rate"],
    )
    return cells, reach


def second_tables(out: Path) -> dict[str, str]:
    results = [json.loads(p.read_text()) for p in sorted((out / "second" / "scores").glob("*.json"))]
    verdicts, members, controls, injections, fluxes = [], [], [], [], []
    ranks: dict[str, list[Fraction]] = {"matched": [], "opposite": []}
    sizes: dict[str, list[int]] = {"matched": [], "opposite": []}
    for result in results:
        number, injected = result["number"], result["injected"]
        for name, record in result["families"].items():
            members.append(
                (
                    number,
                    name,
                    record["total"],
                    record["members_at_place"],
                    record["members"],
                    record["total"] - record["members"],
                    record["exact_members"],
                    *record.get("reference_rate", [0, 0]),
                    len(record["translates"]),
                    "yes" if record["read"] else "no",
                )
            )
            if not record["read"]:
                continue
            score, values = record["score"], controls_of(record)
            cells, reach = second_cells(name, record, injected)
            verdicts.append((number, name, *cells))
            if values and (name == "opposite" or (reach[1.0] is not None and reach[1.0] >= 0.5)):
                ranks[name].append(midrank(score, values))
                sizes[name].append(len(values))
            controls += [(number, name, c["direction"], *c["offset"], f"{c['score']:.4f}") for c in record["controls"]]
        if "direct" in result:
            fluxes.append(
                (
                    number,
                    f"{result['flux_e_s']:.4f}",
                    *(cell for part in ("all", "orbit1", "orbit2") for cell in flux_cells(result["direct"][part])),
                )
            )
        matched = result["families"]["matched"]
        for item in injected:
            _, found = reach_of(
                {
                    "primary": {"controls": matched["controls"]},
                    "injected": [{"offset": item["offset"], "score": item["score"]}],
                }
            )
            direct, base = item["direct"]["all"], item["base"]["all"]
            added = item["factor"] * result["flux_e_s"]
            injections.append(
                (
                    number,
                    item["factor"],
                    *item["offset"],
                    share_text(item["score"]),
                    share_text(item["exact_score"]),
                    found[0][2],
                    flux_cells(direct)[0],
                    "-" if direct is None or base is None else f"{(direct[0] - base[0]) / added:.3f}",
                )
            )
    sets = []
    for name in ("matched", "opposite"):
        if ranks[name]:
            mean, p = permutation_p(ranks[name], sizes[name])
            sets.append((name, len(ranks[name]), f"{float(mean):.4f}", f"{float(p):.4f}"))
        else:
            sets.append((name, 0, "-", "-"))
    return {
        "verdicts.tsv": tsv(("number", "family", *SECOND_COLUMNS), verdicts),
        "members.tsv": tsv(
            (
                "number",
                "family",
                "total",
                "at_place",
                "kept",
                "dropped",
                "exact_pixels",
                "ref_a",
                "ref_b",
                "translates",
                "read",
            ),
            members,
        ),
        "controls.tsv": tsv(("number", "family", "direction", "dx", "dy", "score"), controls),
        "injections.tsv": tsv(
            (
                "number",
                "factor",
                "dx",
                "dy",
                "score",
                "exact_score",
                "exceeds_controls",
                "direct_e_s",
                "recovered_fraction",
            ),
            injections,
        ),
        "flux.tsv": tsv(
            ("number", "flux_e_s", "all", "all_error", "orbit1", "orbit1_error", "orbit2", "orbit2_error"), fluxes
        ),
        "set.tsv": tsv(("family", "places", "mean_midrank", "two_sided_p"), sets),
    }


def check_second_inputs(out: Path) -> None:
    """check_first_inputs for the second read's score files."""
    listed = published(out)
    wanted = sorted(n for n, baseline in listed if baseline == "poly")
    results = [json.loads(p.read_text()) for p in sorted((out / "second" / "scores").glob("*.json"))]
    held = sorted(r["number"] for r in results)
    if held != wanted:
        raise SystemExit(f"second score files cover {held}, the published rows {wanted}")
    for result in results:
        number = result["number"]
        check_common(out, result)
        if not math.isclose(result["flux_e_s"], flux_e_s(float(listed[number, "poly"]["v_mag"])), rel_tol=1e-12):
            raise SystemExit(f"candidate {number}: flux_e_s differs from the flux scale of its magnitude")
        for record in result["families"].values():
            if record["read"]:
                check_null(number, record["null_check"])
        if not all(item["bins_placed"] > 0 for item in result["injected"]):
            raise SystemExit(f"candidate {number}: an injected copy placed no bin")


def write_tables(folder: Path, found: dict[str, str], check: bool) -> None:
    for name, text in found.items():
        if not check:
            (folder / name).write_text(text)
        elif (folder / name).read_text() != text:
            raise SystemExit(f"{name} differs from its recomputation")
        print(folder.name, name, "checked" if check else "written")


def controls_of(record: dict[str, Any]) -> list[float]:
    return [c["score"] for c in record["controls"]]


def reach_of(result: dict[str, Any]) -> tuple[float | None, list[tuple[Offset, float | None, bool]]]:
    """The share of injected translates whose score exceeds every uninjected control but the forward one at the same
    translate. An injection without a score is not recovered and stays in the share."""
    found: list[tuple[Offset, float | None, bool]] = []
    for item in result["injected"]:
        others = [
            c["score"]
            for c in result["primary"]["controls"]
            if not (c["direction"] == "forward" and c["offset"] == item["offset"])
        ]
        offset = (item["offset"][0], item["offset"][1])
        score = item["score"]
        found.append((offset, score, score is not None and all(score > v for v in others)))
    return (sum(f[2] for f in found) / len(found) if found else None), found


def median_text(values: list[float]) -> str:
    return f"{statistics.median(values):.3f}" if values else "-"


def place_check(out: Path, results: list[dict[str, Any]]) -> str:
    """For each published place the pixel its tile's world coordinate system gives it, relative to the published
    cutout_origin, and its distance from the nearest integer pixel."""
    listed = published(out)
    body = []
    for result in results:
        number = result["number"]
        for name, key in (("poly", "primary"), ("PCA", "pca")):
            if key not in result:
                continue
            origin = [int(c) for c in listed[number, name]["cutout_origin"].split(",")]
            rel = [
                c + p - o for c, p, o in zip(result["tile"]["corner"], result[key]["place_pixel"], origin, strict=True)
            ]
            body.append((number, name, *(f"{v:.2f}" for v in rel), f"{math.hypot(*(v - round(v) for v in rel)):.3f}"))
    return tsv(("number", "row", "rel_x", "rel_y", "distance_px"), body)


def sensitivity(results: list[dict[str, Any]]) -> tuple[str, str]:
    """The set statistic of the first read under other choices of places and controls, and each place's level and
    control median on the forward and on the reversed axis alone."""
    held = [r for r in results if (reach_of(r)[0] or 0.0) >= 0.5]

    def axis(result: dict[str, Any], direction: str | None) -> list[float]:
        return [c["score"] for c in result["primary"]["controls"] if direction in (None, c["direction"])]

    cases: list[tuple[str, list[dict[str, Any]], str | None]] = [
        ("all", held, None),
        ("without_10", [r for r in held if r["number"] != 10], None),
        ("without_11", [r for r in held if r["number"] != 11], None),
        ("forward_controls", held, "forward"),
        ("reverse_controls", held, "reverse"),
        ("family_rule", [r for r in held if r["primary"]["translate_rule"] == "family"], None),
    ]
    sets = []
    for name, chosen, direction in cases:
        pairs = [(r["primary"]["score"], axis(r, direction)) for r in chosen]
        pairs = [(score, controls) for score, controls in pairs if controls]
        if pairs:
            mean, p = permutation_p([midrank(s, c) for s, c in pairs], [len(c) for _, c in pairs])
            sets.append((name, len(pairs), f"{float(mean):.4f}", f"{float(p):.4f}"))
    directions = []
    for result in results:
        score = result["primary"]["score"]
        cells: list[Any] = [result["number"]]
        for direction in ("forward", "reverse"):
            controls = axis(result, direction)
            cells += [len(controls), median_text(controls), level_text(score, controls)]
        directions.append(tuple(cells))
    header = ("number", "forward_controls", "forward_median", "forward_level")
    return (
        tsv(("case", "candidates", "mean_midrank", "two_sided_p"), sets),
        tsv((*header, "reverse_controls", "reverse_median", "reverse_level"), directions),
    )


def control_row(result: dict[str, Any]) -> tuple[Any, ...]:
    check_null(0, result["null_check"])
    primary, row = result["primary"], result["row"]
    score, values = primary["score"], controls_of(primary)
    reach = reach_of(result)[0]
    return (
        result["body"],
        result.get("size", TILE),
        row["distance_au"],
        row["shift_x"],
        row["shift_y"],
        f"{result['census_offset_px']:.2f}",
        f"{score:.3f}",
        len(values),
        level(score, values)[0] if values else "-",
        f"{max(values):.3f}" if values else "-",
        len(result["injected"]),
        share_text(reach),
        verdict(score, values, reach),
    )


def control_tables(out: Path) -> dict[str, str]:
    """The positive controls at the known body, one per square size, under the first read's level, reach and verdict
    rules."""
    results = [json.loads(p.read_text()) for p in sorted((out / "control").glob("wd81*.json"))]
    cells = sorted((control_row(result) for result in results), key=lambda c: c[1])
    header = (
        "body",
        "size_px",
        "distance_au",
        "shift_x",
        "shift_y",
        "census_offset_px",
        "score",
        "controls",
        "at_or_above",
        "control_max",
        "injections",
        "reach",
        "verdict",
    )
    found = {"verdicts.tsv": tsv(header, cells)}
    second = [json.loads(p.read_text()) for p in sorted((out / "control").glob("second-wd81*.json"))]
    body = []
    for result in second:
        for name, record in result["families"].items():
            kept = (result["size"], name, record["members"], record["total"], len(record["translates"]))
            if not record["read"]:
                body.append((*kept, "no", *("-" for _ in SECOND_COLUMNS)))
                continue
            check_null(0, record["null_check"])
            body.append((*kept, "yes", *second_cells(name, record, result["injected"])[0]))
    if body:
        columns = ("size_px", "family", "members", "total", "translates", "read", *SECOND_COLUMNS)
        found["second.tsv"] = tsv(columns, body)
    return found


def tables(out: Path) -> dict[str, str]:
    listed = published(out)
    results = [json.loads(p.read_text()) for p in sorted((out / "scores").glob("*.json"))]
    verdicts, controls, injections, crosscheck = [], [], [], []
    ranks: list[Fraction] = []
    sizes: list[int] = []
    for result in results:
        number, primary = result["number"], result["primary"]
        row = listed[number, "poly"]
        values, score = controls_of(primary), primary["score"]
        reach, found = reach_of(result)
        b, share = level(score, values) if values else (0, Fraction(1))
        other = result.get("pca")
        if other and other["controls"]:
            pca = (f"{other['score']:.3f}", str(level(other["score"], controls_of(other))[1]))
        else:
            pca = ("-", "-")
        verdicts.append(
            (
                number,
                row["distance_au"],
                row["v_mag"],
                f"{result['flux_e_s']:.4f}",
                f"{score:.3f}",
                f"{statistics.median(values):.3f}" if values else "-",
                f"{max(values):.3f}" if values else "-",
                len(values),
                b,
                share,
                "-" if reach is None else f"{reach:.3f}",
                median_text([f[1] for f in found if f[1] is not None]),
                verdict(score, values, reach),
                *pca,
            )
        )
        if reach is not None and reach >= 0.5:
            ranks.append(midrank(score, values))
            sizes.append(len(values))
        for name, record in (("poly", primary), ("PCA", other)):
            if record is None:
                continue
            controls += [(number, name, c["direction"], *c["offset"], f"{c['score']:.4f}") for c in record["controls"]]
            crosscheck.append(
                (
                    number,
                    name,
                    listed[number, name]["shift_x"],
                    listed[number, name]["shift_y"],
                    *(f"{v:.2f}" for v in record["reference_displacement_px"]),
                    record["published_shift_sign"],
                    f"{record['published_shift_misfit_px']:.2f}",
                    record["translate_rule"],
                    record["members"][0],
                    record["members"][1],
                    len(record["dropped"]),
                )
            )
        injections += [
            (number, *offset, "-" if value is None else f"{value:.4f}", over) for offset, value, over in found
        ]
    body = []
    if ranks:
        mean, p = permutation_p(ranks, sizes)
        body.append((len(ranks), f"{float(mean):.4f}", f"{float(p):.4f}"))
    cases, directions = sensitivity(results)
    return {
        "place-check.tsv": place_check(out, results),
        "sensitivity.tsv": cases,
        "directions.tsv": directions,
        "verdicts.tsv": tsv(
            (
                "number",
                "distance_au",
                "v_mag",
                "flux_e_s",
                "score",
                "control_median",
                "control_max",
                "controls",
                "at_or_above",
                "level",
                "reach",
                "injected_median",
                "verdict",
                "pca_score",
                "pca_level",
            ),
            verdicts,
        ),
        "controls.tsv": tsv(("number", "row", "direction", "dx", "dy", "score"), controls),
        "injections.tsv": tsv(("number", "dx", "dy", "score", "exceeds_controls"), injections),
        "crosscheck.tsv": tsv(
            (
                "number",
                "row",
                "shift_x",
                "shift_y",
                "track_dx",
                "track_dy",
                "sign",
                "misfit_px",
                "translate_rule",
                "forward_members",
                "reverse_members",
                "dropped_controls",
            ),
            crosscheck,
        ),
        "set.tsv": tsv(("candidates", "mean_midrank", "two_sided_p"), body),
    }


def check_first_inputs(out: Path, results: list[dict[str, Any]]) -> None:
    """The properties of the score files that the tables do not recompute.

    plan.tsv, provenance.tsv, cones.tsv and published.tsv are not bound: they are inputs of the reads, as the cone
    files are.
    """
    listed = published(out)
    wanted = sorted(n for n, baseline in listed if baseline == "poly")
    held = sorted(r["number"] for r in results)
    if held != wanted:
        raise SystemExit(f"score files cover {held}, the published rows {wanted}")
    for result in results:
        number = result["number"]
        check_common(out, result)
        if not math.isclose(result["flux_e_s"], flux_e_s(float(listed[number, "poly"]["v_mag"])), rel_tol=1e-12):
            raise SystemExit(f"candidate {number}: flux_e_s differs from the flux scale of its magnitude")
        check_null(number, result["null_check"])
        if not all(item["bins_placed"] > 0 for item in result["injected"]):
            raise SystemExit(f"candidate {number}: an injected copy placed no bin")
        for name in ("primary", "pca"):
            if name in result and any(result[name]["members_uncovered"]):
                raise SystemExit(f"candidate {number}: {name} has members without coverage")


def check_common(out: Path, result: dict[str, Any]) -> None:
    number = result["number"]
    if result["tile"]["pixels_off_science"] != 0:
        raise SystemExit(f"candidate {number}: pixels off the science area")
    if result["vectors_sha256"] != planned(out, number)["vectors_sha256"]:
        raise SystemExit(f"candidate {number}: other spacecraft vectors than the plan's")


def check_null(number: int, checks: list[dict[str, Any]]) -> None:
    if not checks:
        raise SystemExit(f"candidate {number}: no null check")
    for item in checks:
        if item["mask_differs"] != 0 or not item["largest_difference"] <= NULL_BOUND:
            raise SystemExit(f"candidate {number}: the null maps differ from the card's")


CONTROL_FILES = ("second-wd81-142.json", "wd81-142.json", "wd81.json")


def check_control_inputs(out: Path) -> None:
    """check_first_inputs for the score files of the positive control: the three files of the record, the spacecraft
    vectors of the plan, the flux scale of the body's magnitude, the null of each family read and a bin under every
    injected copy."""
    held = sorted(p.name for p in (out / "control").glob("*.json"))
    if held != sorted(CONTROL_FILES):
        raise SystemExit(f"control score files are {held}, the record's {sorted(CONTROL_FILES)}")
    vectors = {r["vectors_sha256"] for r in rows(out / "plan.tsv")}
    for name in held:
        result = json.loads((out / "control" / name).read_text())
        if {result["vectors_sha256"]} != vectors:
            raise SystemExit(f"control {name}: other spacecraft vectors than the plan's")
        if not math.isclose(result["flux_e_s"], flux_e_s(float(result["row"]["v_mag"])), rel_tol=1e-12):
            raise SystemExit(f"control {name}: flux_e_s differs from the flux scale of its magnitude")
        families = [r for r in result["families"].values() if r["read"]] if "families" in result else [result]
        for record in families:
            checks = record["null_check"]
            if not checks or any(c["mask_differs"] != 0 or not c["largest_difference"] <= NULL_BOUND for c in checks):
                raise SystemExit(f"control {name}: the null maps differ from the card's or are unchecked")
        if not all(item["bins_placed"] > 0 for item in result["injected"]):
            raise SystemExit(f"control {name}: an injected copy placed no bin")


def table(out: Path, check: bool) -> None:
    if check:
        check_first_inputs(out, [json.loads(p.read_text()) for p in sorted((out / "scores").glob("*.json"))])
    write_tables(out, tables(out), check)
    if check and (out / "second").is_dir():
        check_second_inputs(out)
        write_tables(out / "second", second_tables(out), check)
    if (out / "control").is_dir():
        if check:
            check_control_inputs(out)
        write_tables(out / "control", control_tables(out), check)


def medians() -> None:
    """Median search snr of the retained camera 1 CCD 3 injections at 80 au by flux factor, the least-squares line
    through the four medians and the score it gives at each published magnitude (an extrapolation beyond 80 au)."""
    found = rows(STAR / "background-box-size" / "tables" / "injections-grid7-b15.tsv")
    factors = sorted({float(r["factor_of_0.91_e_s"]) for r in found})
    middle = []
    for factor in factors:
        values = [
            float(r["peak_score"])
            for r in found
            if float(r["factor_of_0.91_e_s"]) == factor
            and float(r["delta_au"]) == 80.0
            and math.isfinite(float(r["peak_score"]))
        ]
        middle.append(statistics.median(values))
        print(factor, len(values), f"{middle[-1]:.3f}")
    slope, intercept = np.polyfit(factors, middle, 1)
    print(f"line {intercept:.3f} + {slope:.3f} factor")
    out = HERE / "tables"
    for (number, baseline), row in sorted(published(out).items()):
        if baseline == "poly":
            factor = flux_e_s(float(row["v_mag"])) / REFERENCE_FLUX
            print(number, row["distance_au"], row["v_mag"], f"{factor:.3f}", f"{intercept + slope * factor:.2f}")


def main() -> None:
    args = sys.argv[1:]
    command, rest = (args[0], args[1:]) if args else ("", [])
    if command == "medians" and not rest:
        medians()
    elif command == "plan" and len(rest) == 2:
        plan(Path(rest[0]), Path(rest[1]))
    elif command in ("fetch", "cone") and len(rest) >= 3:
        action = fetch if command == "fetch" else cone
        action(Path(rest[0]), Path(rest[1]), [int(n) for n in rest[2:]])
    elif command == "run" and len(rest) == 3:
        run(Path(rest[0]), Path(rest[1]), int(rest[2]))
    elif command == "second" and len(rest) == 4 and rest[0] == "run":
        run_second(Path(rest[1]), Path(rest[2]), int(rest[3]))
    elif command == "second" and len(rest) == 2 and rest[0] == "table":
        write_tables(Path(rest[1]) / "second", second_tables(Path(rest[1])), False)
    elif command == "table" and rest[1:] in ([], ["--check"]):
        table(Path(rest[0]), bool(rest[1:]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
