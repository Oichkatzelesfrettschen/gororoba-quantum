"""Strap band or scattered light: the after-gap offset bias of TESS sector 59 against detector column, and remedies.

The predictions are those of PREDICTIONS-strap-or-scatter.md. The after-gap window of a field is scanned across the
columns of its own square: the path moves by whole columns, so every scan position keeps the rows, the frames, the
background samples and the subpixel phase, and the column alone changes. A band that follows the listed strap columns
leaves a bias near those columns; light that covers this part of the CCD leaves it at every position.

At equal pixel weights the amplitude is a sum of patch values under weights that sum to zero, and a whole-column move
keeps those weights. A pattern of columns that lies inside the scan therefore adds to zero over the scan positions. A
smooth surface that crosses the scan has no such cancellation: its curvature adds at each position, and so does its
slope by the subpixel distance between the track and the center of its patch.

A field folder holds 59/ and cones/ in the layout of tno2_forced_recovery.py. No random draw enters.

  place TNO2 FOLDER N          far field N (1 to 3): the moved ephemeris, the probe and the plan; reads headers, no flux
  fetch FOLDER | cone FOLDER   its four TESScut tiles; its Gaia cone
  scan FOLDER NPZ              amplitude, variance and equal-weight amplitude per position, offset track and bin
  verdict NPZ [--out JSON | --check JSON]
                               the scan statistics and their verdicts
  match JSON JSON COLUMNS [--out JSON | --check JSON]
                               two verdict records laid over each other by the distance to their strap groups; the
                               column profile is that of the second field
  remedies FOLDER NPZ          the track tables without a remedy, with each column's median taken from each frame,
                               and with the listed columns masked, each without and with a source on each track
  far NPZ COLUMNS [--out JSON | --check JSON]
                               the far field: its offset median from the first table of remedies, and the background
                               level from the column profile of post_gap_patches.py
  score NPZ [--out JSON | --check JSON]
                               the bias each remedy removes and the signal it costs
  tracks NPZ [--out JSON | --check JSON]
                               the ten bins after the gap without a remedy: S/N of each offset track, medians per bin
                               and the correlation between tracks some places apart
  --self-test
"""

from __future__ import annotations

import json
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import bin_order  # noqa: E402
import gls_forced_recovery as gfr  # noqa: E402
import post_gap_fresh_fields as ff  # noqa: E402
import strap_distance as sd  # noqa: E402

import parallel  # noqa: E402
from tess.gls_photometry import gls_matched_patch, gls_patch_amplitude  # noqa: E402
from tess.primitives import sample_epsf_patch  # noqa: E402

SECTOR = 59
# Whole columns by which the path moves inside its square.
SHIFTS = tuple(range(-60, 66))
WINDOW, CONTROL = range(0, 10), range(20, 30)
OFFSETS = gfr.OFFSETS[gfr.OFFSETS != 0]
# A position is far when its patch centers stay FAR columns or more from every listed strap column.
FAR = 15.0
BAND, SCATTER = 0.2, 0.5
ZERO_SUM = 0.1
# Free squares near field 1, in the order of use: columns and rows by which the read path moves.
FAR_MOVES = ((160, -20), (-176, -20), (160, -300))
LEVEL = 300.0
SCREEN = ff.SCREEN
REMEDIES = ("none", "columns", "mask")
FLUX = 0.91  # e/s, the flux the search measured for 2010 WD81
REMOVED, KEPT, QUIETER = 0.25, 0.9, 0.5
# Columns from the first strap column of a group over which two scans are compared, and the least moves that put the
# two groups apart.
TWICE, LEAST_TRACKS = 2.0, 20
EXCESS, USUAL, ABOVE = 3.0, (0.9, 1.1), 1.5
# Bins counted from the gap, where the background is low.
QUIET = (20, 50)
BAND_COLUMNS, APART = np.arange(-4.0, 15.5), 20
ALIKE, SLOPES = 0.9, (0.7, 1.3)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def bin_fit(a: np.ndarray, t: np.ndarray, index: int, path: np.ndarray, grid: np.ndarray) -> tuple[float, float, float]:
    """The gls-gap amplitude and variance of one bin and the amplitude of the same patch at equal pixel weights."""
    u, v = (float(x) for x in path[index])
    i, j = round(u), round(v)
    if not (5 <= i < a.shape[2] - 5 and 5 <= j < a.shape[1] - 5):
        return np.nan, np.nan, np.nan
    cleaned = gls_matched_patch(a, t, index, path, i, j, t_max_days=gfr.T_MAX)
    kernel = sample_epsf_patch(grid, u, v, i, j)
    response = float(kernel.sum())
    if cleaned is None or not response > 0:
        return np.nan, np.nan, np.nan
    patch, variance = cleaned
    fit = gls_patch_amplitude(kernel / response, patch, variance)
    equal = gls_patch_amplitude(kernel / response, patch, np.ones_like(patch))
    if fit is None or equal is None:
        return np.nan, np.nan, np.nan
    return fit.amplitude, fit.variance, equal.amplitude


def normal(xy: np.ndarray) -> np.ndarray:
    along = xy[-1] - xy[0]
    return np.array([-along[1], along[0]]) / np.linalg.norm(along)


def scan_position(
    shift: int, a: np.ndarray, t: np.ndarray, xy: np.ndarray, grid: np.ndarray, bins: list[int]
) -> np.ndarray:
    """(offset track, bin, 3) of the path moved by shift columns."""
    paths = [xy + (shift, 0) + o * normal(xy) for o in OFFSETS]
    return np.array([[bin_fit(a, t, index, path, grid) for index in bins] for path in paths])


def scanned(a: np.ndarray, t: np.ndarray, xy: np.ndarray, grid: np.ndarray, left: int) -> dict[str, np.ndarray]:
    gap = int(np.argmax(np.diff(t))) + 1
    bins = [gap + k for k in (*WINDOW, *CONTROL)]
    require(bins[-1] < len(t), "the scan bins leave the sector")
    work = partial(scan_position, a=a, t=t, xy=xy, grid=grid, bins=bins)
    return {
        "fits": np.stack(parallel.ordered_map(work, SHIFTS, min_items=1)).astype(np.float32),
        "shifts": np.array(SHIFTS),
        "columns": np.array([sd.science_column(left, (xy + o * normal(xy))[bins, 0]) for o in OFFSETS]),
        "time": t[bins],
    }


def track_scores(fits: np.ndarray) -> np.ndarray:
    """(position, track) inverse-variance S/N of a window; NaN where a bin has no fit."""
    amplitude, variance = fits[..., 0].astype(float), fits[..., 1].astype(float)
    return np.asarray((amplitude / variance).sum(axis=-1) / np.sqrt((1 / variance).sum(axis=-1)))


def middle(values: np.ndarray) -> np.ndarray:
    """Median over the tracks of each position; NaN where under half of the tracks have a value."""
    held = np.isfinite(values).sum(axis=1) * 2 >= values.shape[1]
    out = np.full(len(values), np.nan)
    out[held] = np.nanmedian(values[held], axis=1)
    return out


def strap_group(columns: np.ndarray) -> tuple[int, int]:
    """First and last column of the M2 group above the path: three pairs, whose first columns lie 4 apart."""
    first = min(c for c in sd.STRAPS if c > columns.max())
    require(sd.STRAPS[first] == "M2" and first + 9 in sd.STRAPS, f"no M2 group starts at column {first}")
    return first, first + 9


def verdicts(fits: np.ndarray, shifts: np.ndarray, columns: np.ndarray) -> dict[str, Any]:
    window, control = slice(0, len(WINDOW)), slice(len(WINDOW), None)
    group = strap_group(columns[:, window])
    score, equal = middle(track_scores(fits[:, :, window])), middle(fits[:, :, window, 2].astype(float).sum(axis=-1))
    quiet = middle(track_scores(fits[:, :, control]))
    # The path drifts to lower columns, so the control bins leave the square at the lowest moves; no verdict uses them.
    require(bool(np.isfinite(np.r_[score, equal]).all()), "a scan position has no score")
    start = float(score[list(shifts).index(0)])
    centers = columns[:, window].reshape(-1)[None, :] + shifts[:, None]
    distance = np.abs(centers[:, :, None] - np.array(sorted(sd.STRAPS))).min(axis=(1, 2))
    far = {
        "below": (distance >= FAR) & (centers.max(axis=1) < group[0]),
        "above": (distance >= FAR) & (centers.min(axis=1) > group[1]),
    }
    require(all(int(side.sum()) >= 10 for side in far.values()), "a side holds under ten far positions")
    share = {name: float(np.median(score[side])) / start for name, side in far.items()}
    if max(abs(v) for v in share.values()) <= BAND:
        reading = "band"
    else:
        reading = "scatter" if min(share.values()) >= SCATTER else "mixed"
    peak = int(np.argmax(score))
    on_group = bool(centers[peak].min() <= group[1] and centers[peak].max() >= group[0])
    # The sum over the scan is zero track by track, and a median over the tracks is not linear.
    each = fits[:, :, window, 2].astype(float).sum(axis=-1)
    each = each[:, np.isfinite(each).all(axis=0)]
    require(each.shape[1] * 2 >= fits.shape[1], "under half of the tracks have a fit at every position")
    mean = float(np.median(each.mean(axis=0) / np.abs(each).max(axis=0)))
    r = sd.rounded
    return {
        "strap_group": list(group),
        "score_at_the_path": r(start),
        "far_share": {name: r(v) for name, v in share.items()},
        "far_positions": {name: int(side.sum()) for name, side in far.items()},
        "far_range": {name: [r(float(score[side].min())), r(float(score[side].max()))] for name, side in far.items()},
        "control_range": [r(float(np.nanmin(quiet))), r(float(np.nanmax(quiet)))],
        "SS-2": reading,
        "peak": {
            "score": r(float(score[peak])),
            "center_column": r(float(centers[peak, 0]), 6),
            "columns": [r(float(centers[peak].min()), 6), r(float(centers[peak].max()), 6)],
        },
        "SS-3": "holds" if on_group and score[peak] >= abs(start) else "fails",
        "equal_weight_mean_over_largest": r(mean),
        "SS-4": "holds" if abs(mean) <= ZERO_SUM else "fails",
        "positions": {
            str(int(s)): [r(float(c), 6), r(float(w)), r(float(e)), r(float(q)) if np.isfinite(q) else None]
            for s, c, w, e, q in zip(shifts, centers[:, 0], score, equal, quiet, strict=True)
        },
    }


def background(profile: dict[str, Any]) -> float:
    """Raw level at the first bin after the gap, from a column profile."""
    return float(np.median(profile["bins"]["0"]["raw_columns"][sd.LEVEL_COLUMNS]))


def band_match(first: dict[str, Any], second: dict[str, Any], profile: dict[str, Any]) -> dict[str, Any]:
    """The window scores of two scans by distance from their strap groups, against the scans laid apart.

    A position stands for its first center, that of the first offset track in the first bin; the centers of the window
    reach 3.8 columns lower. profile is the column profile of the second field.
    """

    def curve(record: dict[str, Any], at: np.ndarray) -> np.ndarray:
        rows = np.array(sorted((v[0] - record["strap_group"][0], v[1]) for v in record["positions"].values())).T
        require(bool(rows[0, 0] <= at[0] and rows[0, -1] >= at[-1]), "a scan does not reach the columns compared")
        return np.interp(at, *rows)

    def alike(move: int) -> float:
        moved = curve(second, BAND_COLUMNS + move)
        return float(np.corrcoef(base, moved)[0, 1]) if np.ptp(moved) > 0 else 0.0

    base, other = curve(first, BAND_COLUMNS), curve(second, BAND_COLUMNS)
    apart = {move: alike(move) for move in range(-45, 41) if abs(move) >= APART}
    slope, aligned = float(base @ other / (base @ base)), alike(0)
    level = background(profile)
    holds = aligned >= ALIKE and SLOPES[0] <= slope <= SLOPES[1] and aligned > max(apart.values())
    r = sd.rounded
    return {
        "strap_groups": [first["strap_group"], second["strap_group"]],
        "correlation": r(aligned),
        "slope": r(slope),
        "largest_correlation_apart": r(max(apart.values())),
        "level_after_gap": r(level),
        "SS-7": "no test" if level < LEVEL else "holds" if holds else "fails",
    }


def without_columns(a: np.ndarray) -> np.ndarray:
    """Each frame less the median of each of its columns."""
    out = a.copy()
    held = np.isfinite(a).any(axis=1)
    level = np.zeros((a.shape[0], a.shape[2]))
    level[held] = np.nanmedian(np.moveaxis(a, 1, 2)[held], axis=1)
    out -= level[:, None, :]
    return out


def treated(a: np.ndarray, remedy: str, listed: np.ndarray) -> np.ndarray:
    if remedy == "columns":
        return without_columns(a)
    if remedy == "mask":
        out = a.copy()
        out[:, :, listed] = np.nan
        return out
    return a


def with_source(a: np.ndarray, path: np.ndarray, grid: np.ndarray, flux: float) -> np.ndarray:
    """The cube with a source of this flux inside the 11 pixel patch of each bin of a path."""
    out = a.copy()
    for index, (u, v) in enumerate(path):
        i, j = round(float(u)), round(float(v))
        if 5 <= i < a.shape[2] - 5 and 5 <= j < a.shape[1] - 5:
            kernel = sample_epsf_patch(grid, float(u), float(v), i, j)
            out[index, j - 5 : j + 6, i - 5 : i + 6] += flux * kernel / kernel.sum()
    return out


def remedy_track(path: np.ndarray, a: np.ndarray, t: np.ndarray, grid: np.ndarray, listed: np.ndarray) -> np.ndarray:
    """(remedy, without and with the source, bin, amplitude and variance) of one track."""
    planted = with_source(a, path, grid, FLUX)
    out = np.empty((len(REMEDIES), 2, len(t), 2))
    for number, remedy in enumerate(REMEDIES):
        for source, cube in enumerate((a, planted)):
            fits = gfr.gls_track_amplitudes(treated(cube, remedy, listed), t, path, grid, t_max_days=gfr.T_MAX)
            out[number, source] = np.stack(fits, axis=-1)
    return out


def score(amplitude: np.ndarray, variance: np.ndarray, keep: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per track, the inverse-variance S/N and amplitude over the kept bins that have a fit."""
    held = np.isfinite(amplitude) & np.isfinite(variance) & keep
    weight = np.where(held, 1 / np.where(held, variance, 1.0), 0.0)
    total = weight.sum(axis=-1)
    summed = (weight * np.where(held, amplitude, 0.0)).sum(axis=-1)
    return summed / np.sqrt(total), summed / total


def spread(values: np.ndarray) -> np.ndarray:
    """1.4826 times the median distance from the median, over the first axis."""
    return 1.4826 * np.nanmedian(np.abs(values - np.nanmedian(values, axis=0)), axis=0)


def error_ratios(offsets: np.ndarray, least: float = 1.0) -> np.ndarray:
    """Per bin, the scatter over the given offset tracks of the amplitude over its formal error, LEAST or more.

    A bin with a fit on fewer than LEAST_TRACKS of them has no ratio.
    """
    ratio = np.full(offsets.shape[1], np.nan)
    held = np.isfinite(offsets[..., 0]).sum(axis=0) >= LEAST_TRACKS
    ratio[held] = np.maximum(least, spread(offsets[:, held, 0] / np.sqrt(offsets[:, held, 1])))
    return ratio


def scaled(tables: np.ndarray) -> np.ndarray:
    """The tables without a remedy, with each bin's error raised to what the offset tracks across the path show.

    A track above the path takes the ratios of the tracks below it and the reverse, so no track sets its own weight;
    the two sides lie 16 rows or more apart and share no patch pixel. The forward and reverse tracks take all 84.
    """
    out = tables[:, 0].copy()
    sides = (slice(1, 43), slice(43, 85))
    for own, other in (sides, sides[::-1]):
        out[own, ..., 1] *= np.nan_to_num(error_ratios(tables[other, 0, 0]), nan=1.0) ** 2
    out[[0, 85], ..., 1] *= np.nan_to_num(error_ratios(tables[1:85, 0, 0]), nan=1.0) ** 2
    return out


def remedy_scores(tables: np.ndarray, time: np.ndarray) -> dict[str, Any]:
    """Per remedy: the offset median and scatter, and the S/N and flux that a planted source adds to its own track.

    source_over_scatter is that S/N over the offset scatter: what the source stands out by where the scatter of the
    offset tracks, not the formal error, is the noise.
    """
    gap = int(np.argmax(np.diff(time))) + 1
    everything = np.ones(len(time), bool)
    dropped = everything.copy()
    dropped[gap : gap + bin_order.WIDTH] = False
    out: dict[str, Any] = {}
    r = sd.rounded
    for name, table, keep in (
        ("none", tables[:, 0], everything),
        ("drop", tables[:, 0], dropped),
        ("columns", tables[:, 1], everything),
        ("mask", tables[:, 2], everything),
        ("scaled", scaled(tables), everything),
    ):
        (each, flux), (planted, more) = (
            score(table[:, source, :, 0], table[:, source, :, 1], keep) for source in (0, 1)
        )
        bare = each[1:85]
        scatter, gain = float(spread(bare)), float(np.median(planted[1:85] - bare))
        out[name] = {
            "offset_median": r(float(np.median(bare))),
            "offset_scatter": r(scatter),
            "source_snr": r(gain),
            "source_over_scatter": r(gain / scatter) if scatter > 0 else None,
            "source_flux_share": r(float(np.median((more - flux)[1:85] / FLUX))),
            "bins": int(np.median(np.isfinite(table[1:85, 0, :, 0][:, keep]).sum(axis=1))),
            "forward": r(float(each[0])),
            "reverse": r(float(each[85])),
        }
    return out


def remedy_verdicts(tables: np.ndarray, time: np.ndarray) -> dict[str, Any]:
    rows = remedy_scores(tables, time)
    before = rows["none"]
    passes = abs(before["offset_median"]) >= SCREEN
    record: dict[str, Any] = {"remedies": rows, "flux": FLUX, "screen": SCREEN, "passes": passes}
    for name in ("drop", "columns", "mask", "scaled"):
        after = rows[name]
        bias = before["offset_median"]
        after["bias_left"] = sd.rounded(after["offset_median"] / bias) if bias else None
        after["snr_kept"] = sd.rounded(after["source_snr"] / before["source_snr"])
    after = rows["columns"]
    if not passes:
        record |= {"RM-1": "no test", "RM-2": "no test", "RM-3": "no test"}
    else:
        removed = abs(after["offset_median"]) < SCREEN and abs(after["bias_left"]) <= REMOVED
        kept = after["snr_kept"] >= KEPT and after["source_flux_share"] >= KEPT * before["source_flux_share"]
        drop = rows["drop"]
        quieter = (
            abs(drop["offset_median"]) < SCREEN
            and drop["offset_scatter"] <= QUIETER * after["offset_scatter"]
            and drop["snr_kept"] >= KEPT
        )
        record |= {
            name: "holds" if held else "fails" for name, held in (("RM-1", removed), ("RM-2", kept), ("RM-3", quieter))
        }
    contrast = {name: rows[name]["source_over_scatter"] for name in ("none", "drop", "scaled")}
    if None in contrast.values():
        record["RM-4"] = "no test"
    else:
        held = (
            abs(rows["scaled"]["offset_median"]) < SCREEN
            and contrast["scaled"] >= contrast["drop"]
            and contrast["scaled"] >= TWICE * contrast["none"]
        )
        record["RM-4"] = "holds" if held else "fails"
    return record


def far_verdict(tables: np.ndarray, time: np.ndarray, profile: dict[str, Any]) -> dict[str, Any]:
    """The offset median of the far field, scored where its background after the gap is high enough."""
    level = background(profile)
    rows = remedy_scores(tables, time)
    median = rows["none"]["offset_median"]
    if level < LEVEL:
        verdict = "no test"
    else:
        verdict = "holds" if abs(median) < SCREEN else "fails"
    return {
        "level_after_gap": sd.rounded(level),
        "least_level": LEVEL,
        "offset_median": median,
        "offset_scatter": rows["none"]["offset_scatter"],
        "offset_median_without_ten_bins": rows["drop"]["offset_median"],
        "SS-5": verdict,
    }


def repeats(ratios: np.ndarray, first: int, last: int) -> dict[str, float | None]:
    """Median rank correlation over the offset tracks between two bins of [first, last), by bins apart.

    Bins some places apart share detector pixels, so the bins of low background give the baseline, which is not zero.
    """
    # Equal values share the mean of their ranks, and a bin of one value has no order to compare.
    ranks = ((ratios[:, None] > ratios).sum(axis=1) + (ratios[:, None] >= ratios).sum(axis=1)) / 2
    whole = np.isfinite(ratios).all(axis=0) & (np.ptp(ranks, axis=0) > 0)
    out: dict[str, float | None] = {}
    for apart in (1, 2, 4, 8):
        pairs = [k for k in range(first, min(last, len(whole)) - apart) if whole[k] and whole[k + apart]]
        values = [float(np.corrcoef(ranks[:, k], ranks[:, k + apart])[0, 1]) for k in pairs]
        out[str(apart)] = sd.rounded(float(np.median(values))) if values else None
    return out


def track_windows(tables: np.ndarray, time: np.ndarray) -> dict[str, Any]:
    """The window after the gap on each offset track, in the order of the offsets."""
    amplitude, variance = np.moveaxis(tables[1:85, 0, 0], -1, 0)
    start = int(np.argmax(np.diff(time))) + 1
    window = slice(start, start + len(WINDOW))
    each = amplitude[:, window] / np.sqrt(variance[:, window])
    total = np.nansum(amplitude[:, window] / variance[:, window], axis=1)
    score = total / np.sqrt(np.nansum(1 / variance[:, window], axis=1))
    ratio = error_ratios(tables[1:85, 0, 0], 0.0)
    outside = np.ones(len(time), bool)
    outside[window] = False
    masked = tables[1:85, 2, 0, window, 0]
    shared = np.isfinite(masked) & np.isfinite(amplitude[:, window])
    half = len(score) // 2

    def alike(k: int) -> float:
        # Tracks 42 and 43 lie 16 rows apart, on the two sides of the path, so pairs stay on one side.
        first, second = np.r_[score[: half - k], score[half:-k]], np.r_[score[k:half], score[half + k :]]
        return float(np.corrcoef(first, second)[0, 1])

    r = sd.rounded
    others = ratio[outside & np.isfinite(ratio)]
    complete = bool(np.isfinite(ratio[window]).all()) and window.stop <= len(time) and len(others) > 0
    require(complete, "a bin after the gap, or every other, has no ratio")
    low, usual = float(ratio[window].min()), float(np.median(others))
    ratios = amplitude / np.sqrt(variance)
    return {
        "SS-8": "holds" if low >= EXCESS and USUAL[0] <= usual <= USUAL[1] else "fails",
        "bins_alike": {
            "after_the_gap": repeats(ratios, start, start + len(WINDOW)),
            "quiet": repeats(ratios, start + QUIET[0], start + QUIET[1]),
        },
        "error_ratio": [r(float(v)) for v in ratio[window]],
        "error_ratio_outside": r(usual),
        "bins_above_outside": {
            str(int(k) - start): r(float(ratio[k])) for k in np.flatnonzero(outside & (np.nan_to_num(ratio) > ABOVE))
        },
        "weight_share": r(float(np.nanmedian(np.nansum(1 / variance[:, window], 1) / np.nansum(1 / variance, 1)))),
        "changed_by_mask": r(float(np.mean(masked[shared] != amplitude[:, window][shared]))),
        "window_score": [r(float(v)) for v in score],
        "bin_medians": [r(float(v)) for v in np.nanmedian(each, axis=0)],
        "correlation_by_tracks_apart": {str(k): r(alike(k)) for k in (1, 2, 4, 8)},
    }


def place(tno2: Path, folder: Path, number: int) -> dict[str, Any]:
    """Far field number: the read path moved, checked for its strap distance and against the read pixels."""
    import tno2_forced_recovery as tf

    target = folder / str(SECTOR)
    require(not (target / "tile0.zip").exists(), f"{target} holds tiles; its place is fixed")
    target.mkdir(parents=True, exist_ok=True)
    corner, ccd, wcs, times, pos = sd.frame("tno2", SECTOR, tno2, None)
    t = ff.gap_time()
    move = FAR_MOVES[number - 1]
    shift = np.asarray(move, float)
    aim = ff.detector(wcs, corner, times, pos, t) + shift
    body = (tno2 / str(SECTOR) / "ephem.json").read_text()
    tf.SECTORS = {SECTOR: tf.SECTORS[SECTOR]}
    for turn in range(ff.ROUNDS):
        sky = wcs.all_pix2world(wcs.all_world2pix(pos, 0) + shift, 0)
        (target / "ephem.json").write_text(ff.moved_table(body, sky))
        tf.plan(folder)
        _, probe_corner, probe_wcs = tf.ccd_member(target / "probe.zip", SECTOR, ccd)
        moved_times, moved = tf.ephemeris(target / "ephem.json")
        got = ff.detector(probe_wcs, probe_corner, moved_times, moved, t)
        miss = got - aim
        if np.abs(miss).max() <= ff.TOLERANCE:
            break
        shift = shift - miss
        (target / "probe.zip").rename(target / f"probe-round{turn}.zip")
    else:
        raise ValueError(f"the far field lies {miss} from its place after {ff.ROUNDS} rounds")
    plan = json.loads((target / "plan.json").read_text())
    require(plan["science"] and unread(plan["square"]), "the far square leaves the science pixels or holds read ones")
    column = sd.science_column(0, got[0])
    distance, strap = sd.strap_distance(column)
    require(distance >= 50, f"the far track lies {distance} columns from column {strap}")
    record = {
        "moved_by": list(move),
        "square": plan["square"],
        "science_column_after_gap": sd.rounded(column, 6),
        "row_after_gap": sd.rounded(float(got[1]), 5),
        "miss": [sd.rounded(float(v), 5) for v in miss],
        "strap_distance": sd.rounded(distance),
        "nearest_strap": int(strap),
    }
    (folder / "placement.json").write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    return record


def unread(square: list[int]) -> bool:
    """The square misses the read square, both read strips, field 1 and the 13 listed fields that stay unread."""
    left, bottom = square
    others = [(ff.READ_SQUARE[0] + c, ff.READ_SQUARE[1] + r) for c, r in ff.FIELDS]
    beside = all(abs(left - c) >= sd.SIZE or abs(bottom - r) >= sd.SIZE for c, r in others)
    strip = left <= 1726 and left + sd.SIZE - 1 >= 1208 and bottom <= 1627 and bottom + sd.SIZE - 1 >= 1490
    return beside and not strip and ff.fresh(square)


def field(folder: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int, np.ndarray]:
    """Residual cube, bin times, path, its time reversal, left edge and ePSF grid, as the retained tables."""
    import tno2_forced_recovery as tf

    src = tf.source(folder, SECTOR)
    require(src is not None, "the square leaves the science pixels")
    times, pos = tf.ephemeris(folder / str(SECTOR) / "ephem.json")
    t = np.asarray(src.time)
    a, grid = gfr.residual(src)

    def path(when: np.ndarray) -> np.ndarray:
        return np.asarray(src.wcs.all_world2pix(np.stack([np.interp(when, times, c) for c in pos.T], 1), 0))

    left = json.loads((folder / str(SECTOR) / "plan.json").read_text())["square"][0]
    return a, t, path(t), path(t[0] + t[-1] - t), left, grid


def scan(folder: Path, target: Path) -> None:
    require(not target.exists(), f"{target} exists")
    a, t, xy, _, left, grid = field(folder)
    np.savez_compressed(target, allow_pickle=False, **scanned(a, t, xy, grid, left))


def remedies(folder: Path, target: Path) -> None:
    require(not target.exists(), f"{target} exists")
    a, t, xy, back, left, grid = field(folder)
    listed = np.array([sd.science_column(left, u) in sd.STRAPS for u in range(a.shape[2])])
    paths = [xy + o * normal(xy) for o in gfr.OFFSETS] + [back]
    work = partial(remedy_track, a=a, t=t, grid=grid, listed=listed)
    np.savez_compressed(target, tables=np.stack(parallel.ordered_map(work, paths, min_items=1)), time=t)


def synthetic(kind: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """A quiet cube of 48 bins with one gap, and after it a column band or a curved surface that decays."""
    t = np.r_[np.arange(24) * 0.25, 7.5 + np.arange(24) * 0.25]
    yy, xx = np.indices((40, 60), dtype=float)
    ripple = 0.1 * np.sin(np.arange(48)[:, None, None] * 2.4 + 1.7 * xx + 2.9 * yy)
    shape = np.isin(xx, (30, 31, 34, 35)) * 5.0 if kind == "band" else 0.05 * (xx - 30) ** 2
    decay = np.where(np.arange(48) >= 24, np.exp(-(np.arange(48) - 24) / 4.0), 0.0)
    grid = np.exp(-0.5 * ((np.indices((23, 23)) - 11) ** 2).sum(axis=0) / 9.0)
    path = np.stack([20.3 + 0.45 * (np.arange(48) - 24), np.full(48, 19.8)], axis=1)
    return ripple + decay[:, None, None] * shape, t, path, grid


def self_test() -> None:
    require(len(OFFSETS) == 84 and SHIFTS[0] == -60 and SHIFTS[-1] == 65, "the scan holds other positions")
    for move in FAR_MOVES:
        square = [ff.READ_SQUARE[0] + move[0], ff.READ_SQUARE[1] + move[1]]
        require(unread(square) and sd.strap_distance(967.85 + move[0])[0] > 50, f"the far square {move}")
    require(not unread([943, 1202]) and not unread([943 - 256, 1202]), "a read or listed square is free")
    require(not unread([1300, 1488]) and not unread([1165 + 139, 1202]), "a read strip or a listed field is free")

    # At equal weights a band inside the scan adds to zero, and a curved surface that crosses it does not.
    for kind, least, most in (("band", 0.0, 0.1), ("curve", 0.2, 1.0)):
        a, t, path, grid = synthetic(kind)
        got = np.array([bin_fit(a, t, 24, path + (s, 0), grid)[2] for s in range(-14, 34)])
        level = float(got.mean() / np.abs(got).max())
        require(float(np.abs(got).max()) > 5, f"{kind}: no signal after the gap")
        require(least <= abs(level) <= most, f"{kind}: scan mean {level:.3f}")

    require(strap_group(np.array([967.85])) == (973, 982), "the group of field 1")
    for number, (columns_moved, _) in enumerate(ff.FIELDS, start=1):
        first = strap_group(np.array([967.85 + columns_moved]))[0]
        require(abs(first - 973 - columns_moved) < 1, f"listed field {number} lies below another group: {first}")

    # The verdict functions on scores of a known form.
    shifts, columns = np.array(SHIFTS), np.tile(967.85 - 0.33 * np.arange(20), (84, 1))

    def table(profile: Any) -> np.ndarray:
        fits = np.ones((len(shifts), 84, 20, 3), np.float32)
        for k, s in enumerate(shifts):
            fits[k, :, :10, 0] = fits[k, :, :10, 2] = profile(967.85 + s)
            fits[k, :, 10:, 0] = 0.01
        return fits

    def band(c: float) -> float:
        return 2.0 if 973 <= c < 985 else -1.0 if 961 <= c < 973 or 985 <= c < 997 else 0.0

    read = verdicts(table(band), shifts, columns)
    require((read["SS-2"], read["SS-3"], read["SS-4"]) == ("band", "holds", "holds"), "a band is no band")
    read = verdicts(table(lambda c: -1.0), shifts, columns)
    require(
        (read["SS-2"], read["SS-3"], read["SS-4"]) == ("scatter", "fails", "fails"), "scattered light is no scatter"
    )
    require(verdicts(table(lambda c: band(c) - 0.3), shifts, columns)["SS-2"] == "mixed", "a mixture is not mixed")
    one_side = verdicts(table(lambda c: band(c) - (0.6 if c > 996 else 0.0)), shifts, columns)
    require(one_side["SS-2"] == "mixed", "a bias on one side alone reads as a band")

    # Two scans of one band match at any level near one; another shape or a band of twice the size does not.
    def humps(c: float, size: float = 1.0) -> float:
        d = c - 973
        peaks = 3 * np.exp(-((d - 2.4) ** 2) / 4) + 2 * np.exp(-((d - 9.4) ** 2) / 4) - np.exp(-((d - 14) ** 2))
        return size * (peaks + 0.05 * np.sin(1.3 * c))

    one = verdicts(table(humps), shifts, columns)
    bright = {"bins": {"0": {"raw_columns": [400.0] * 61}}}
    require(
        band_match(one, verdicts(table(lambda c: humps(c, 1.2) + 0.1), shifts, columns), bright)["SS-7"] == "holds",
        "match",
    )
    for other in (lambda c: humps(c, 2.0), lambda c: -humps(c), lambda c: humps(c - 3)):
        require(
            band_match(one, verdicts(table(other), shifts, columns), bright)["SS-7"] == "fails", "another band matches"
        )

    # Remedies: the column median removes the band, keeps a planted source, and leaves other cubes alone.
    a, t, path, grid = synthetic("band")
    path = path + (6, 0)
    listed = np.isin(np.arange(60), (30, 31, 34, 35))
    tables = np.stack([remedy_track(path + (0, o), a, t, grid, listed) for o in (-2, 0, 2)])
    require(bool(np.nanmax(np.abs(tables[:, 0, 0, 24:28, 0])) > 5), "the band leaves no bias")
    require(bool(np.nanmax(np.abs(tables[:, 1, 0, 24:28, 0])) < 1.5), "the column median leaves the band")
    gain = np.nanmedian(tables[:, 1, 1, :, 0] - tables[:, 1, 0, :, 0])
    require(0.8 * FLUX < gain < 1.1 * FLUX, f"the column median leaves {gain:.3f} of a source of {FLUX}")
    t = np.r_[np.arange(60) * 0.25, 20 + np.arange(60) * 0.25]
    full = np.zeros((86, 3, 2, 120, 2))
    full[..., 1] = 1.0
    full[:, :, 1, :, 0] = FLUX
    full[:, 0, :, 60:70, 0] -= 6.0
    rows = remedy_verdicts(full, t)
    require((rows["RM-1"], rows["RM-2"]) == ("holds", "holds"), f"a removed bias fails: {rows}")
    uneven = full.copy()
    uneven[1:85, 1, :, 60:70, 0] += np.linspace(-3, 3, 84)[:, None, None]
    require(remedy_verdicts(uneven, t)["RM-3"] == "holds", "dropped bins are no quieter than an uneven remedy")
    alike = full.copy()
    alike[1:85, :2, :, 80:90, 0] += np.linspace(-3, 3, 84)[:, None, None, None]
    require(remedy_verdicts(alike, t)["RM-3"] == "fails", "two remedies of one scatter differ")
    worse = full.copy()
    worse[:, 1, :, 60:70, 0] -= 3.5
    require(remedy_verdicts(worse, t)["RM-1"] == "fails", "a bias that stays holds")
    lost = full.copy()
    lost[:, 1, 1, :, 0] = 0.8 * FLUX
    require(remedy_verdicts(lost, t)["RM-2"] == "fails", "a lost source holds")
    calm = full.copy()
    calm[:, 0, :, 60:70, 0] += 5.9
    require(remedy_verdicts(calm, t)["RM-1"] == "no test", "a field without a bias tests a remedy")
    profile = {"bins": {"0": {"raw_columns": [400.0] * 61}}}
    require(
        far_verdict(calm, t, profile)["SS-5"] == "holds" and far_verdict(full, t, profile)["SS-5"] == "fails", "far"
    )
    dim = {"bins": {"0": {"raw_columns": [299.0] * 61}}}
    require(far_verdict(calm, t, dim)["SS-5"] == "no test", "a dim far field is scored")
    print("self-test passed")


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    paths = [Path(p).resolve() for p in args if not p.startswith("--")]
    if command == "--self-test" and not args:
        self_test()
    elif command == "place" and len(args) == 3 and args[2] in ("1", "2", "3"):
        print(json.dumps(place(paths[0], paths[1], int(args[2])), sort_keys=True))
    elif command in ("fetch", "cone") and len(args) == 1:
        import tno2_forced_recovery as tf

        tf.SECTORS = {SECTOR: tf.SECTORS[SECTOR]}
        (tf.cone if command == "cone" else tf.fetch)(paths[0], [SECTOR])
    elif command in ("scan", "remedies") and len(args) == 2:
        (scan if command == "scan" else remedies)(*paths)
    elif command == "match" and len(args) in (3, 5) and (len(args) == 3 or args[3] in ("--out", "--check")):
        ff.emit(band_match(*(json.loads(p.read_text()) for p in paths[:3])), args[3:])
    elif command in ("verdict", "score", "far", "tracks") and args:
        count = 2 if command == "far" else 1
        tail = args[count:]
        require(not tail or (len(tail) == 2 and tail[0] in ("--out", "--check")), "usage")
        with np.load(paths[0]) as data:
            if command == "verdict":
                record = verdicts(data["fits"], data["shifts"], data["columns"])
            elif command == "score":
                record = remedy_verdicts(data["tables"], data["time"])
            elif command == "tracks":
                record = track_windows(data["tables"], data["time"])
            else:
                record = far_verdict(data["tables"], data["time"], json.loads(paths[1].read_text()))
        ff.emit(record, tail)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
