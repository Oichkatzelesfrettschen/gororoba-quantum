"""Per-bin patch tables of 2010 WD81 under four background windows, against PREDICTIONS-post-gap-carrier.md.

A bin's patch is the star-subtracted frame less the per-pixel median of its background frames, the frames 1.5 to
5.0 days from the bin on both sides. The GLS amplitude is linear in the patch with weights that sum to zero, so a
level and, under symmetric weights, a slope leave it unchanged, and the lowest smooth term it reads is a curvature.
Each window keeps the fit of gls_matched_patch and changes its background frames: both sides from 1.5 days (the
retained gls-gap table, replayed), both sides from 0.5 days, the earlier side alone, the later side alone. The
pixel variances come from the same frames, so the weights change with the window, and a one-sided window accepts a
pixel with four finite samples on its one side where a two-sided window asks four on each. Per bin
and track the table holds the amplitude and variance, the annulus and core medians of the patch, the response h to
a unit core, the amplitude of a quadratic surface fitted to the annulus pixels and continued over the core, the
same for a unit point source (the share of a compact source that the continued surface keeps), the medians of the
frame and of the background median, and the finite background samples before and after the bin. A second table
gives, per bin, the quadratic surface of the whole square's frame less its background median and the amplitude
that surface has at the forward position under equal pixel weights. No random draw enters.

Subcommands:
  measure OUT SECTOR DEST  2010 WD81 in OUT/SECTOR (the tno2_forced_recovery.py layout) -> DEST/patches-SECTOR.npz;
                           stops unless the first window replays OUT/SECTOR/gls-gap.npz, and prints that replay and
                           the support counts only
  read NPZ [--out JSON | --check JSON]
                           the statistics and verdicts of the predictions
  columns OUT SECTOR JSON  exploratory, after the table was read: per bin, the median over the rows of the offset
                           tracks of each column of the frame less its background median, and the amplitude of
                           those medians under equal weights and under the column variances of each background side
                           (CW-1 of post-gap-carrier-results.md), and the same medians of the raw flux, from one
                           background side where a gap leaves a bin no other
  share NPZ COLUMNS [--out JSON | --check JSON]
                           CW-1 scored from the table and the column profile, with the split of the offset tracks
                           by the column their patch is centered on
  --self-test              the window, surface, profile and verdict functions on synthetic input
"""

from __future__ import annotations

import json
import sys
from functools import partial
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import annulus_residual as ar  # noqa: E402
import gls_forced_recovery as gfr  # noqa: E402

import parallel  # noqa: E402
from tess.gls_photometry import MIN_SIDE_SAMPLES, VARIANCE_FLOOR, gls_matched_patch, gls_patch_amplitude  # noqa: E402
from tess.primitives import MAD_TO_SIGMA, MIN_APERTURE_PIXELS, temporal_exclusion_slice, temporal_window  # noqa: E402

# Name, least background lag in days, side of the bin the background frames come from.
WINDOWS = (("both-1.5", 1.5, "both"), ("both-0.5", 0.5, "both"), ("left-1.5", 1.5, "left"), ("right-1.5", 1.5, "right"))
FIELDS = (
    "amplitude",
    "variance",
    "annulus_median",
    "core_median",
    "response_h",
    "smooth_amplitude",
    "kernel_leak",
    "frame_annulus",
    "frame_core",
    "background_annulus",
    "background_core",
    "valid_pixels",
    "core_before",
    "core_after",
    "annulus_before",
    "annulus_after",
)
FRAME_FIELDS = (
    "level",
    "slope_x",
    "slope_y",
    "curve_xx",
    "curve_xy",
    "curve_yy",
    "residual_rms",
    "pixels",
    "amplitude",
)
# Annulus pixels a six-term surface needs, five for each term.
MIN_ANNULUS = 30
# Pixels of the square a frame surface needs.
MIN_FRAME_PIXELS = 1000
OFFSET_TRACKS = slice(1, 85)
# Bins from the first one after the largest time gap: the scored window, the ten-bin window, a mirror before the
# gap and two control windows.
EARLY, TEN, MIRROR, LATER, BEFORE = (0, 4), (0, 10), (-4, 0), (20, 30), (-30, -20)
# Bands of PREDICTIONS-post-gap-carrier.md.
PERSIST = (0.7, 1.4)
POWER = 0.5
ADDED_SAMPLES = 4
SMOOTH = (0.6, 1.4)
STRUCTURED = 0.3
LEAK = 0.3
LEVEL = 0.3
FRAME = (0.3, 3.0)
QUIET = 0.1
TAU = (0.2, 0.5)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def window_patch(a, t, index, path, i, j, t_min, side):
    """The patch of gls_matched_patch with its background from both sides of the bin, or from one.

    Returns the patch, the pixel variances, the frame's own pixels, the background median, and each pixel's finite
    background samples before and after the bin; None where the window gives no fit.
    """
    _, left = temporal_window(t, index, t_min_days=t_min, t_max_days=gfr.T_MAX)
    if side == "both":
        if not left.any() or left.all():
            return None
    elif not (left if side == "left" else ~left).any():
        return None
    data, around, left = temporal_exclusion_slice(
        a,
        t,
        index,
        path,
        i,
        j,
        t_min_days=t_min,
        t_max_days=gfr.T_MAX,
        exclusion_radius_px=ar.CORE_PX,
        dtype=np.float64,
    )
    before = np.isfinite(around[left]).sum(axis=0)
    after = np.isfinite(around[~left]).sum(axis=0)
    enough = {
        "both": (before >= MIN_SIDE_SAMPLES) & (after >= MIN_SIDE_SAMPLES),
        "left": before >= MIN_SIDE_SAMPLES,
        "right": after >= MIN_SIDE_SAMPLES,
    }[side]
    valid = np.isfinite(data) & enough
    if not valid.all() and int(valid.sum()) < MIN_APERTURE_PIXELS:
        return None
    samples = (around if side == "both" else around[left if side == "left" else ~left])[:, valid]
    med = np.nanmedian(samples, axis=0)
    mad = MAD_TO_SIGMA * np.nanmedian(np.abs(samples - med[None, :]), axis=0)
    positive = mad[mad > 0]
    if positive.size == 0:
        return None
    patch, pixel_var, level = (np.full(data.shape, np.nan) for _ in range(3))
    patch[valid] = data[valid] - med
    level[valid] = med
    pixel_var[valid] = np.maximum(mad * mad, VARIANCE_FLOOR * float(np.median(positive * positive)))
    return patch, pixel_var, data, level, before, after


def surface_terms(x, y):
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], axis=-1)


def weighted_surface(terms, values, variance):
    """Coefficients of the inverse-variance least-squares quadratic surface through values."""
    root = 1.0 / np.sqrt(variance)
    return np.linalg.lstsq(terms * root[:, None], values * root, rcond=None)[0]


def smooth_amplitude(kernel, patch, pixel_var, core, x, y):
    """GLS amplitude of the quadratic surface fitted to the annulus pixels and continued over the core."""
    valid = np.isfinite(patch)
    ring = valid & ~core
    if int(ring.sum()) < MIN_ANNULUS:
        return np.nan
    terms = surface_terms(x, y)
    surface = np.where(valid, terms @ weighted_surface(terms[ring], patch[ring], pixel_var[ring]), np.nan)
    fit = gls_patch_amplitude(kernel, surface, pixel_var)
    return np.nan if fit is None else fit.amplitude


def bin_row(kernel, core, x, y, patch, pixel_var, data, level, before, after):
    stats = ar.bin_statistics(kernel, patch, pixel_var, core)
    if stats is None:
        return None
    valid = np.isfinite(patch)
    ring, disk = valid & ~core, valid & core
    return [
        *stats,
        smooth_amplitude(kernel, patch, pixel_var, core, x, y),
        smooth_amplitude(kernel, np.where(valid, kernel, np.nan), pixel_var, core, x, y),
        float(np.median(data[ring])),
        float(np.median(data[disk])),
        float(np.median(level[ring])),
        float(np.median(level[disk])),
        int(valid.sum()),
        float(np.median(before[disk])),
        float(np.median(after[disk])),
        float(np.median(before[ring])),
        float(np.median(after[ring])),
    ]


def sampled_kernel(grid, x, y):
    """The ePSF grid on pixels at (x, y) from the source, scaled to unit sum; None without positive response."""
    kernel = map_coordinates(grid, [11 + 2 * y, 11 + 2 * x], order=1)
    response = float(kernel.sum())
    return kernel / response if response > 0 else None


def track(path, a, t, grid):
    """Every window's per-bin rows of one track, NaN marking a bin without a fit."""
    out = np.full((len(WINDOWS), len(t), len(FIELDS)), np.nan)
    yy, xx = np.indices((11, 11))
    for index, (u, v) in enumerate(path):
        i, j = round(float(u)), round(float(v))
        if not (5 <= i < a.shape[2] - 5 and 5 <= j < a.shape[1] - 5):
            continue
        x, y = xx + i - 5 - u, yy + j - 5 - v
        kernel = sampled_kernel(grid, x, y)
        if kernel is None:
            continue
        core = x**2 + y**2 <= ar.CORE_PX**2
        for number, (_, t_min, side) in enumerate(WINDOWS):
            cleaned = window_patch(a, t, index, path, i, j, t_min, side)
            if cleaned is None:
                continue
            row = bin_row(kernel, core, x, y, *cleaned)
            if row is not None:
                out[number, index] = row
    return out


def frame_row(index, a, t, xy, grid):
    """One bin: the surface of the square's frame less its background median, and its amplitude on the forward track."""
    row = np.full(len(FRAME_FIELDS), np.nan)
    use, left = temporal_window(t, index, t_min_days=WINDOWS[0][1], t_max_days=gfr.T_MAX)
    if not left.any() or left.all():
        return row
    yy, xx = np.indices(a.shape[1:], dtype=float)
    cx, cy = (a.shape[2] - 1) / 2, (a.shape[1] - 1) / 2
    terms = surface_terms(xx - cx, yy - cy)
    frames = a[use]
    seen = np.isfinite(frames).sum(axis=0) >= 2 * MIN_SIDE_SAMPLES
    med, mad = (np.full(a.shape[1:], np.nan) for _ in range(2))
    med[seen] = np.nanmedian(frames[:, seen], axis=0)
    mad[seen] = MAD_TO_SIGMA * np.nanmedian(np.abs(frames[:, seen] - med[seen]), axis=0)
    difference = a[index] - med
    ok = np.isfinite(difference) & (mad > 0)
    if int(ok.sum()) < MIN_FRAME_PIXELS:
        return row
    variance = np.maximum(mad[ok] ** 2, VARIANCE_FLOOR * float(np.median(mad[ok] ** 2)))
    coefficients = weighted_surface(terms[ok], difference[ok], variance)
    rms = float(np.sqrt(np.mean((difference[ok] - terms[ok] @ coefficients) ** 2 / variance)))
    amplitude = np.nan
    u, v = xy[index]
    i, j = round(float(u)), round(float(v))
    if 5 <= i < a.shape[2] - 5 and 5 <= j < a.shape[1] - 5:
        py, px = np.indices((11, 11))
        x, y = px + i - 5 - u, py + j - 5 - v
        kernel = sampled_kernel(grid, x, y)
        if kernel is not None:
            surface = surface_terms(x + u - cx, y + v - cy) @ coefficients
            fit = gls_patch_amplitude(kernel, surface, np.ones((11, 11)))
            amplitude = np.nan if fit is None else fit.amplitude
    row[:] = [*coefficients, rms, int(ok.sum()), amplitude]
    return row


def frame_rows(a, t, xy, grid):
    """Per bin, through the process pool: the row of frame_row."""
    return np.stack(parallel.ordered_map(partial(frame_row, a=a, t=t, xy=xy, grid=grid), range(len(t))))


def replay(tables, retained):
    """Largest relative difference of the first window from the retained table; stops beyond REPLAY_RTOL."""
    worst = {}
    for column, name in ((0, "amplitudes"), (1, "variances")):
        new, old = tables[0, :, :, column], retained[name]
        require(new.shape == old.shape, f"{name}: shape differs from the retained table")
        require(np.array_equal(np.isfinite(new), np.isfinite(old)), f"{name}: fitted bins differ")
        ok = np.isfinite(old)
        scale = np.maximum(np.abs(old[ok]), np.abs(old[ok]).mean())
        worst[name] = float(np.max(np.abs(new[ok] - old[ok]) / scale))
        require(worst[name] <= ar.REPLAY_RTOL, f"{name}: replay differs by {worst[name]:.3g}")
    return worst


# Bins from the first one after the gap, and the columns of the square, of the column profile.
PROFILE_BINS = (-30, -20, -10, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 15, 20, 25, 30)
PROFILE_COLUMNS = (40, 101)


def background_difference(a, t, index, side="both"):
    """The frame less the per-pixel median of its background frames, and the pixel variances of those frames.

    The background comes from both sides of the bin or from one; None where the side holds no frame. The variance
    floor is VARIANCE_FLOOR of the median over the square, where window_patch takes the median over its patch.
    """
    use, left = temporal_window(t, index, t_min_days=WINDOWS[0][1], t_max_days=gfr.T_MAX)
    if side == "both":
        if not left.any() or left.all():
            return None
        frames, least = a[use], 2 * MIN_SIDE_SAMPLES
    else:
        keep = left if side == "left" else ~left
        if not keep.any():
            return None
        frames, least = a[use][keep], MIN_SIDE_SAMPLES
    seen = np.isfinite(frames).sum(axis=0) >= least
    med, variance = (np.full(a.shape[1:], np.nan) for _ in range(2))
    med[seen] = np.nanmedian(frames[:, seen], axis=0)
    mad = MAD_TO_SIGMA * np.nanmedian(np.abs(frames[:, seen] - med[seen]), axis=0)
    positive = mad[mad > 0]
    if positive.size:
        variance[seen] = np.maximum(mad * mad, VARIANCE_FLOOR * float(np.median(positive * positive)))
    return a[index] - med, variance


def band_medians(difference, rows, axis):
    """Median of each column (axis 0) or row (axis 1) of the difference over the given rows or columns."""
    part = difference[rows[0] : rows[1]] if axis == 0 else difference[:, rows[0] : rows[1]]
    out = np.full(part.shape[1 - axis], np.nan)
    held = np.isfinite(part).any(axis=axis)
    out[held] = np.nanmedian(part[:, held] if axis == 0 else part[held], axis=axis)
    return out


def column_amplitude(profile, u, v, grid, variance=None):
    """Amplitude at (u, v) of a patch that repeats the column medians down its rows.

    The pixel weights are equal, or the inverse of a column variance repeated down the rows.
    """
    i, j = round(float(u)), round(float(v))
    if not 5 <= i < len(profile) - 5:
        return np.nan
    yy, xx = np.indices((11, 11))
    kernel = sampled_kernel(grid, xx + i - 5 - u, yy + j - 5 - v)
    patch = np.tile(profile[i - 5 : i + 6], (11, 1))
    weights = np.ones((11, 11)) if variance is None else np.tile(variance[i - 5 : i + 6], (11, 1))
    if kernel is None or not (np.isfinite(patch).all() and np.isfinite(weights).all()):
        return np.nan
    fit = gls_patch_amplitude(kernel, patch, weights)
    return np.nan if fit is None else fit.amplitude


SIDES = ("both", "left", "right")


def profile_bin(step, a, t, xy, grid, raw):
    """One profile bin: the track position, each column's median over the rows of the offset tracks, their amplitude.

    Per background side: the amplitude of the column medians under equal weights and under the column medians of the
    pixel variances. With the raw flux, the same medians of the raw frame less its background median.
    """
    lo, hi = PROFILE_COLUMNS
    reach = int(np.ceil(np.abs(gfr.OFFSETS).max()))
    index = gap_bin(t) + step
    u, v = xy[index]
    row = round(float(v))
    rows = (max(row - reach, 0), min(row + reach + 1, a.shape[1]))
    entry = {"track": [rounded(u), rounded(v)], "equal_amplitude": {}, "weighted_amplitude": {}}
    for side in SIDES:
        pair = background_difference(a, t, index, side)
        if pair is None:
            entry["equal_amplitude"][side] = entry["weighted_amplitude"][side] = None
            continue
        medians, variances = (band_medians(part, rows, 0) for part in pair)
        entry["equal_amplitude"][side] = rounded(column_amplitude(medians, u, v, grid))
        entry["weighted_amplitude"][side] = rounded(column_amplitude(medians, u, v, grid, variances))
        if side == "both":
            entry["column_amplitude"] = entry["equal_amplitude"][side]
            entry["columns"] = [rounded(value, 3) for value in medians[lo:hi]]
            entry["column_variance"] = [rounded(value, 3) for value in variances[lo:hi]]
            entry["rows"] = [rounded(value, 3) for value in band_medians(pair[0], (lo, hi), 1)[lo:hi]]
    if raw is not None:
        # A gap longer than the largest background lag leaves the bins beside it one side of background frames.
        held = [(side, background_difference(raw, t, index, side)) for side in ("both", "right", "left")]
        side, unmodeled = next(((side, pair) for side, pair in held if pair is not None), (None, None))
        require(unmodeled is not None, f"bin {step} has no background frame in the raw flux")
        entry["raw_columns"] = [rounded(value, 3) for value in band_medians(unmodeled[0], rows, 0)[lo:hi]]
        if side != "both":
            entry["raw_side"] = side
    return entry


def column_profile(a, t, xy, grid, raw=None):
    """The profile bins about the gap, through the process pool."""
    entries = parallel.ordered_map(partial(profile_bin, a=a, t=t, xy=xy, grid=grid, raw=raw), PROFILE_BINS)
    along = xy[-1] - xy[0]
    return {
        "gap_bin": gap_bin(t),
        "first_column": PROFILE_COLUMNS[0],
        "along": [rounded(v) for v in along / np.linalg.norm(along)],
        "bins": {str(step): entry for step, entry in zip(PROFILE_BINS, entries, strict=True)},
    }


def columns(out, n, target):
    import tno2_forced_recovery as tf

    require(not target.exists(), f"{target} exists")
    src = tf.source(out, n)
    require(src is not None, f"sector {n}: square leaves the science pixels")
    times, pos = tf.ephemeris(out / str(n) / "ephem.json")
    t = src.time
    a, grid = gfr.residual(src)
    xy = src.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0)
    plan = json.loads((out / str(n) / "plan.json").read_text())
    raw = np.asarray(src.flux, dtype=float).copy()
    raw[src.pixel_mask] = np.nan
    record = {"sector": n, "ccd": plan["ccd"], "square": plan["square"]} | column_profile(a, t, xy, grid, raw)
    target.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")


def gap_bin(time):
    return int(np.argmax(np.diff(time))) + 1


def measure(out, n, dest):
    import tno2_forced_recovery as tf

    target = dest / f"patches-{n}.npz"
    require(not target.exists(), f"{target} exists")
    folder = out / str(n)
    src = tf.source(out, n)
    require(src is not None, f"sector {n}: square leaves the science pixels")
    times, pos = tf.ephemeris(folder / "ephem.json")
    t = src.time
    a, grid = gfr.residual(src)
    xy = src.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0)
    rev = src.wcs.all_world2pix(np.stack([np.interp(t[0] + t[-1] - t, times, c) for c in pos.T], 1), 0)
    along = xy[-1] - xy[0]
    normal = np.array([-along[1], along[0]]) / np.linalg.norm(along)
    curves = [xy + o * normal for o in gfr.OFFSETS] + [rev]
    tables = np.stack(parallel.ordered_map(partial(track, a=a, t=t, grid=grid), curves), axis=1)
    with np.load(folder / "gls-gap.npz") as retained:
        require(np.array_equal(retained["time"], t), "the bin times differ from the retained table")
        for name, worst in replay(tables, retained).items():
            print(f"sector {n} replay {name}: largest relative difference {worst:.3g}")
    frames = frame_rows(a, t, xy, grid)
    partial_file = dest / f"patches-{n}.partial.npz"
    np.savez_compressed(
        partial_file,
        tables=tables,
        frames=frames,
        time=t,
        windows=np.array([w[0] for w in WINDOWS]),
        fields=np.array(FIELDS),
        frame_fields=np.array(FRAME_FIELDS),
        offsets=np.r_[gfr.OFFSETS, 0.0],
    )
    partial_file.replace(target)
    for name, row in support(tables, t).items():
        print(f"sector {n} support {name}: {json.dumps(row)}")


def support(tables, time):
    """Per window, over the offset tracks in the scored bins: fitted share of the first window's fits, and samples.

    core_gain is the median over track and bin pairs of the window's core samples, before and after the bin
    together, less those of the first window on the same pair.
    """
    first = gap_bin(time)
    bins = slice(first + EARLY[0], first + EARLY[1])
    field = {name: k for k, name in enumerate(FIELDS)}
    block = tables[:, OFFSET_TRACKS, bins]
    fitted = np.isfinite(block[..., 0])
    out = {}
    for number, (name, _, _) in enumerate(WINDOWS):
        samples = block[..., field["core_before"]] + block[..., field["core_after"]]
        out[name] = {
            "fitted_share": rounded(fitted[number].sum() / fitted[0].sum()),
            "core_gain": middle(samples[number] - samples[0]),
        } | {key: middle(block[number, ..., field[key]]) for key in FIELDS[11:]}
    return out


def rounded(value, digits=4):
    value = float(value)
    return float(f"{value:.{digits}g}") + 0.0 if np.isfinite(value) else None


def middle(values):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    return rounded(np.median(values)) if values.size else None


def across_tracks(values):
    """Median over tracks of each bin, NaN where no track holds the bin."""
    out = np.full(values.shape[1], np.nan)
    held = np.isfinite(values).any(axis=0)
    out[held] = np.nanmedian(values[:, held], axis=0)
    return out


def time_constant(time, profile):
    """Days of the exponential through bins one to nine of a ten-bin profile of one sign; None otherwise."""
    lag, values = time[1:] - time[0], profile[1:]
    if not (np.isfinite(values).all() and (np.all(values < 0) or np.all(values > 0))):
        return None
    slope = float(np.polyfit(lag, np.log(np.abs(values)), 1)[0])
    return rounded(-1.0 / slope, 3) if slope < 0 else None


def inside(value, band):
    return value is not None and band[0] <= value <= band[1]


def statistics(tables, frames, time):
    require(tables.shape[0] == len(WINDOWS) and tables.shape[3] == len(FIELDS), "the table has another layout")
    first = gap_bin(time)
    require(first + BEFORE[0] >= 0 and first + LATER[1] <= len(time), "a window leaves the sector")
    field = {name: k for k, name in enumerate(FIELDS)}
    offsets = tables[:, OFFSET_TRACKS]

    def cut(span):
        return slice(first + span[0], first + span[1])

    def bins(number, name):
        return across_tracks(offsets[number, :, :, field[name]])

    def total(values, span):
        part = values[cut(span)]
        return float(part.sum()) if np.isfinite(part).all() else float("nan")

    def ratio(numerator, denominator):
        return (
            rounded(numerator / denominator)
            if np.isfinite(numerator) and denominator not in (0.0,) and np.isfinite(denominator)
            else None
        )

    amplitude = bins(0, "amplitude")
    smooth = bins(0, "smooth_amplitude")
    level_form = across_tracks(
        offsets[0, :, :, field["response_h"]]
        * (offsets[0, :, :, field["core_median"]] - offsets[0, :, :, field["annulus_median"]])
    )
    snr = across_tracks(offsets[0, :, :, field["amplitude"]] / np.sqrt(offsets[0, :, :, field["variance"]]))
    scale = total(amplitude, EARLY)
    require(np.isfinite(scale) and scale != 0, "the standard window has no amplitude in the scored bins")
    ten = cut(TEN)
    standard = {
        "amplitude": [rounded(v) for v in amplitude[ten]],
        "snr": [rounded(v) for v in snr[ten]],
        "smooth_amplitude": [rounded(v) for v in smooth[ten]],
        "level_form": [rounded(v) for v in level_form[ten]],
        "kernel_leak": middle(offsets[0, :, cut(EARLY), field["kernel_leak"]]),
        "time_constant_days": time_constant(time[ten], amplitude[ten]),
        "smooth_time_constant_days": time_constant(time[ten], smooth[ten]),
    } | {name: [rounded(v) for v in bins(0, name)[ten]] for name in FIELDS[7:11]}
    sums = {
        label: {
            "amplitude": rounded(total(amplitude, span)),
            "smooth_amplitude": rounded(total(smooth, span)),
            "level_form": rounded(total(level_form, span)),
        }
        for label, span in (("early", EARLY), ("mirror", MIRROR), ("later", LATER), ("before", BEFORE))
    }
    held = support(tables, time)
    windows = {}
    for number, (name, _, _) in enumerate(WINDOWS):
        values = bins(number, "amplitude")
        windows[name] = held[name] | {
            "amplitude": [rounded(v) for v in values[ten]],
            "early": rounded(total(values, EARLY)),
            "mirror": rounded(total(values, MIRROR)),
            "later": rounded(total(values, LATER)),
            "share_of_standard": ratio(total(values, EARLY), scale),
        }
    surface = frames[:, FRAME_FIELDS.index("amplitude")]
    frame = {
        "amplitude": [rounded(v) for v in surface[ten]],
        "curvature": [rounded(v) for v in (frames[:, 3] + frames[:, 5])[ten]],
        "residual_rms": [rounded(v) for v in frames[ten, 6]],
        "early": rounded(total(surface, EARLY)),
        "later": rounded(total(surface, LATER)),
    }
    shares = {
        "smooth": ratio(total(smooth, EARLY), scale),
        "level_form": ratio(total(level_form, EARLY), scale),
        "frame_surface": ratio(total(surface, EARLY), scale),
        "smooth_later": ratio(total(smooth, LATER), scale),
        "mirror": ratio(total(amplitude, MIRROR), scale),
        "later": ratio(total(amplitude, LATER), scale),
    }
    amplitudes, variances = tables[0, :, :, field["amplitude"]], tables[0, :, :, field["variance"]]
    spread = across_tracks(np.abs(amplitudes[OFFSET_TRACKS] - amplitude[None, :]))
    reported = {
        name: {
            "amplitude": [rounded(v) for v in amplitudes[number, ten]],
            "snr": [rounded(v) for v in (amplitudes[number] / np.sqrt(variances[number]))[ten]],
        }
        for name, number in (("forward", 0), ("reverse", tables.shape[1] - 1))
    } | {
        "offset_scatter": [rounded(MAD_TO_SIGMA * v) for v in spread[ten]],
        "windows": {
            name: {
                "core_less_annulus": rounded(
                    total(
                        across_tracks(
                            offsets[number, :, :, field["core_median"]] - offsets[number, :, :, field["annulus_median"]]
                        ),
                        EARLY,
                    )
                ),
                "smooth_amplitude": rounded(total(bins(number, "smooth_amplitude"), EARLY)),
                "variance": rounded(total(bins(number, "variance"), EARLY)),
            }
            for number, (name, _, _) in enumerate(WINDOWS)
        },
    }
    record = {
        "reported": reported,
        "bins": len(time),
        "gap_bin": first,
        "gap_days": rounded(np.diff(time).max()),
        "standard": standard,
        "sums": sums,
        "windows": windows,
        "frame": frame,
        "shares": shares,
    }
    record["verdicts"] = verdicts(record)
    return record


def verdicts(record):
    """The verdict of each prediction; "no test" where a power check fails or a scored quantity is missing."""
    windows, shares, standard = record["windows"], record["shares"], record["standard"]
    out = {}
    for name in ("both-0.5", "left-1.5", "right-1.5"):
        row = windows[name]
        powered = (
            row["fitted_share"] is not None and row["fitted_share"] >= POWER and row["share_of_standard"] is not None
        )
        if name == "both-0.5" and powered:
            powered = row["core_gain"] is not None and row["core_gain"] >= ADDED_SAMPLES
        out[f"PG-1 {name}"] = (
            "no test" if not powered else "holds" if inside(row["share_of_standard"], PERSIST) else "fails"
        )

    def scored(key, holds):
        return "no test" if shares[key] is None else "holds" if holds(shares[key]) else "fails"

    if shares["mirror"] is None or shares["later"] is None:
        out["PG-2 mirror and later bins"] = "no test"
    else:
        quiet = all(abs(shares[key]) <= QUIET for key in ("mirror", "later"))
        out["PG-2 mirror and later bins"] = "holds" if quiet else "fails"
    leak, late = standard["kernel_leak"], shares["smooth_later"]
    if leak is None or abs(leak) > LEAK or late is None or abs(late) > QUIET or shares["smooth"] is None:
        out["PG-3 smooth surface"] = "no test"
    elif inside(shares["smooth"], SMOOTH):
        out["PG-3 smooth surface"] = "holds"
    elif shares["smooth"] <= STRUCTURED:
        out["PG-3 smooth surface"] = "fails: structured"
    else:
        out["PG-3 smooth surface"] = "fails: mixed"
    out["PG-4 level form"] = scored("level_form", lambda share: share > LEVEL)
    out["PG-5 frame surface"] = scored("frame_surface", lambda share: inside(share, FRAME))
    if out["PG-3 smooth surface"] != "holds":
        out["PG-6 time constant"] = "not scored"
    elif standard["smooth_time_constant_days"] is None:
        out["PG-6 time constant"] = "no test"
    else:
        out["PG-6 time constant"] = "holds" if inside(standard["smooth_time_constant_days"], TAU) else "fails"
    return out


# CW-1 of post-gap-carrier-results.md: the bands of the weighted column profile.
CW_RATIO = (0.7, 1.4)
CW_QUIET = 2.0
CW_WINDOW = {"both": "both-1.5", "left": "left-1.5", "right": "right-1.5"}
LEVEL_COLUMNS = slice(0, 25)
PAIR_COLUMN = 38


def column_share(record, profile, amplitudes, offsets):
    """CW-1 from the statistics of the table, the column profile, and the standard amplitudes of the tracks."""
    first = record["gap_bin"]
    require(profile["gap_bin"] == first, "the profile and the table differ in their gap bin")
    bins = profile["bins"]
    early, ten = [str(k) for k in range(*EARLY)], [str(k) for k in range(*TEN)]
    outside = [key for key in bins if key not in ten]
    sides, sums = {}, {}
    for side, window in CW_WINDOW.items():
        weighted = {key: bins[key]["weighted_amplitude"][side] for key in bins}
        equal = {key: bins[key]["equal_amplitude"][side] for key in bins}
        require(
            all(weighted[key] is not None and equal[key] is not None for key in ten), f"{side}: a bin lacks a profile"
        )
        measured = record["windows"][window]["early"]
        sums[side] = sum(weighted[key] for key in early)
        covered = all(weighted[key] is not None for key in outside)
        beyond = {key: weighted[key] for key in outside if weighted[key] is not None and abs(weighted[key]) > CW_QUIET}
        sides[side] = {
            "weighted": [weighted[key] for key in ten],
            "weighted_sum": rounded(sums[side]),
            "window_sum": measured,
            "ratio": rounded(sums[side] / measured),
            "equal_ratio": rounded(sum(equal[key] for key in early) / measured),
            "ratio_clause": "holds" if inside(sums[side] / measured, CW_RATIO) else "fails",
            "largest_outside": rounded(max(abs(weighted[key]) for key in outside if weighted[key] is not None)),
            "outside_beyond": beyond,
            "outside_missing": [key for key in outside if weighted[key] is None],
            "quiet_clause": "fails" if beyond else "holds" if covered else "no test",
        }
    order = abs(sums["left"]) > abs(sums["both"]) > abs(sums["right"])
    clauses = [sides[side][key] for side in sides for key in ("ratio_clause", "quiet_clause")]
    mirror = [str(k) for k in range(*MIRROR)]
    level = [float(np.median(bins[key]["columns"][LEVEL_COLUMNS])) for key in bins]
    pair = [bins[key]["columns"][PAIR_COLUMN] for key in bins]
    centers = {}
    for key in ten:
        column = np.round(bins[key]["track"][0] - profile["along"][1] * offsets[OFFSET_TRACKS]).astype(int)
        values = amplitudes[OFFSET_TRACKS, first + int(key)]
        centers[key] = {
            str(c): [int((column == c).sum()), middle(values[column == c])] for c in sorted(set(column.tolist()))
        }
    forward, standard = record["reported"]["forward"]["amplitude"], record["standard"]["amplitude"]
    raw = {}
    for key in bins:
        if "raw_columns" in bins[key]:
            field = float(np.median(bins[key]["raw_columns"][LEVEL_COLUMNS]))
            excess = bins[key]["raw_columns"][PAIR_COLUMN] - field
            raw[key] = {
                "level": rounded(field),
                "column_78_less_level": rounded(excess),
                "share": rounded(excess / field),
            }
    return {
        "raw_flux": raw,
        "sides": sides,
        "order_clause": "holds" if order else "fails",
        "CW-1": "fails" if not order or "fails" in clauses else "holds" if set(clauses) == {"holds"} else "no test",
        "later_side_mirror": {
            "weighted": rounded(sum(bins[key]["weighted_amplitude"]["right"] for key in mirror)),
            "table": record["windows"]["right-1.5"]["mirror"],
        },
        "level_of_columns_40_to_64": {key: rounded(value) for key, value in zip(bins, level, strict=True)},
        "column_78": dict(zip(bins, pair, strict=True)),
        "level_to_column_78_correlation": rounded(np.corrcoef(level, pair)[0, 1]),
        "tracks_by_center_column": centers,
        "forward_less_offset_median": [rounded(f - m) for f, m in zip(forward, standard, strict=True)],
    }


def share(path, columns_path):
    profile = json.loads(Path(columns_path).read_text())
    with np.load(path) as data:
        return column_share(read(path), profile, data["tables"][0, :, :, 0], data["offsets"])


def read(path):
    with np.load(path) as data:
        require(tuple(data["fields"]) == FIELDS and tuple(data["frame_fields"]) == FRAME_FIELDS, "the fields differ")
        require(tuple(data["windows"]) == tuple(w[0] for w in WINDOWS), "the windows differ")
        return statistics(data["tables"], data["frames"], data["time"])


def noise(seed, shape):
    """Deterministic values in (-1, 1) without a random generator."""
    index = np.arange(int(np.prod(shape)), dtype=float) + 1.0
    return (np.modf(np.sin(index * 12.9898 + seed * 78.233) * 43758.5453)[0]).reshape(shape)


def self_test():
    time = np.r_[np.arange(60) * 0.125, 60 * 0.125 + 1.44 + np.arange(60) * 0.125]
    cube = 0.2 * noise(1, (120, 40, 40))
    cube[:, 7, 9] = np.nan
    path = np.stack([12.3 + 0.12 * np.arange(120), 20.6 + 0.01 * np.arange(120)], axis=1)
    for index in (5, 40, 59, 60, 61, 70, 119):
        i, j = round(path[index, 0]), round(path[index, 1])
        ours = window_patch(cube, time, index, path, i, j, 1.5, "both")
        theirs = gls_matched_patch(cube, time, index, path, i, j, t_max_days=gfr.T_MAX)
        require((ours is None) == (theirs is None), "the two-sided window fits where gls_matched_patch does not")
        if ours is not None:
            require(
                np.array_equal(ours[0], theirs[0], equal_nan=True), "the two-sided patch differs from gls_matched_patch"
            )
            require(
                np.array_equal(ours[1], theirs[1], equal_nan=True),
                "the two-sided variance differs from gls_matched_patch",
            )
    stepped = cube.copy()
    stepped[60:] += 5.0
    i, j = round(path[62, 0]), round(path[62, 1])
    sides = {
        side: float(np.nanmedian(window_patch(stepped, time, 62, path, i, j, 1.5, side)[0]))
        for side in ("both", "left", "right")
    }
    require(abs(sides["left"] - 5.0) < 0.2, "a background from before the step misses the step")
    require(abs(sides["right"]) < 0.2, "a background from after the step keeps the step")
    require(0.2 < sides["both"] < 4.8, "a two-sided median of equal halves sits outside the step")
    require(
        window_patch(stepped, time, 0, path, round(path[0, 0]), round(path[0, 1]), 1.5, "left") is None,
        "a bin without earlier frames has a left window",
    )

    loud = cube.copy()
    loud[72:] *= 10.0
    quiet_var = float(np.nanmedian(window_patch(loud, time, 62, path, i, j, 1.5, "left")[1]))
    loud_var = float(np.nanmedian(window_patch(loud, time, 62, path, i, j, 1.5, "right")[1]))
    require(quiet_var < 0.1 and loud_var > 1.0, "a one-sided window takes its variance from the other side")
    lag = time - time[100]
    earlier = int(((-lag >= 1.5) & (-lag <= gfr.T_MAX)).sum())
    later = int(((lag >= 1.5) & (lag <= gfr.T_MAX)).sum())
    counts = window_patch(cube, time, 100, path, round(path[100, 0]), round(path[100, 1]), 1.5, "both")
    require(earlier - later >= 10, "control: the bin has like counts of frames on its two sides")
    require(
        abs(int(counts[4].max()) - earlier) <= 1 and abs(int(counts[5].max()) - later) <= 1,
        "the sample counts before and after the bin are exchanged or miscounted",
    )
    i, j = round(path[62, 0]), round(path[62, 1])
    levels = {
        side: float(np.nanmedian(window_patch(stepped, time, 62, path, i, j, 1.5, side)[3])) for side in SIDES[1:]
    }
    require(abs(levels["left"]) < 0.2 and abs(levels["right"] - 5.0) < 0.2, "the level is not the background median")
    sparse = cube.copy()
    seen_before = np.flatnonzero((time[62] - time >= 1.5) & (time[62] - time <= gfr.T_MAX))
    sparse[seen_before[3:], j - 4, i + 4] = np.nan
    sparse[seen_before[4:], j - 4, i - 4] = np.nan
    thin = window_patch(sparse, time, 62, path, i, j, 1.5, "left")[0]
    require(np.isnan(thin[1, 9]), "a pixel with three samples on its one side is fitted")
    require(np.isfinite(thin[1, 1]), "a pixel with four samples on its one side is dropped")
    i, j = round(path[116, 0]), round(path[116, 1])
    require(
        window_patch(cube, time, 116, path, i, j, 1.5, "left") is not None
        and window_patch(cube, time, 116, path, i, j, 1.5, "right") is None,
        "a bin with earlier frames alone fits on the wrong side",
    )

    yy, xx = np.indices((11, 11))
    x, y = xx - 5.2, yy - 4.9
    kernel = np.exp(-(x**2 + y**2) / 1.2)
    kernel /= kernel.sum()
    core = x**2 + y**2 <= ar.CORE_PX**2
    var = 1.0 + 0.3 * np.abs(noise(2, (11, 11)))
    bowl = 0.4 + 0.02 * x - 0.01 * y + 0.03 * x * x + 0.01 * x * y + 0.02 * y * y
    direct = gls_patch_amplitude(kernel, bowl, var).amplitude
    require(abs(direct) > 0.05, "control: the bowl has no amplitude")
    require(
        abs(smooth_amplitude(kernel, bowl, var, core, x, y) - direct) < 1e-9,
        "the continued surface misses a quadratic patch",
    )
    truth = np.array([0.4, 0.02, -0.01, 0.03, 0.01, 0.02])
    spiked, loud = bowl.copy().ravel(), np.ones(121)
    spiked[7] += 50.0
    loud[7] = 1e12
    terms = surface_terms(x, y).reshape(121, 6)
    require(
        np.abs(weighted_surface(terms, spiked, loud) - truth).max() < 1e-3,
        "the surface fit ignores the pixel variances",
    )
    require(
        np.abs(weighted_surface(terms, spiked, np.ones(121)) - truth).max() > 1e-2,
        "control: the spike leaves an equal-weight surface in place",
    )
    bumped = bowl.copy()
    bumped[5, 5] += 5.0
    require(core[5, 5], "control: the bumped pixel lies off the core")
    require(
        abs(smooth_amplitude(kernel, bumped, var, core, x, y) - direct) < 1e-9, "the surface fit reads the core pixels"
    )
    marred, harsh = bowl.copy(), var.copy()
    marred[0, 0] += 50.0
    harsh[0, 0] = 1e12
    require(
        abs(smooth_amplitude(kernel, marred, harsh, core, x, y) - gls_patch_amplitude(kernel, bowl, harsh).amplitude)
        < 1e-6,
        "the continued surface ignores the pixel variances",
    )
    leak = smooth_amplitude(kernel, kernel, var, core, x, y)
    require(abs(leak) < LEAK, f"the continued surface keeps {leak:.3f} of a point source")
    both = smooth_amplitude(kernel, bowl + 0.7 * kernel, var, core, x, y)
    require(abs(both - (direct + 0.7 * leak)) < 1e-9, "the continued surface is not linear in the patch")
    holed = np.where(noise(3, (11, 11)) > 0.9, np.nan, bowl)
    require(
        np.isnan(smooth_amplitude(kernel, np.where(core, bowl, np.nan), var, core, x, y)),
        "a patch without an annulus has a surface",
    )
    require(
        np.isfinite(smooth_amplitude(kernel, holed, np.where(np.isfinite(holed), var, np.nan), core, x, y)),
        "a patch with holes has no surface",
    )

    grid = np.zeros((23, 23))
    gy, gx = np.indices((23, 23)) - 11
    grid[:] = np.exp(-(gx**2 + gy**2) / 4.8)
    sy, sx = np.indices((40, 40), dtype=float)
    planted = cube.copy()
    planted[70] += 0.7 + 0.004 * (sx - 19.5) ** 2 + 0.002 * (sy - 19.5) ** 2
    # A corner block that swings among the frames and spikes in the planted one: its variance takes it out of the fit.
    planted[:, 1:5, 1:5] += 40.0 * np.cos(2.4 * np.arange(120))[:, None, None]
    planted[70, 1:5, 1:5] = 900.0
    rows = frame_rows(planted, time, path, grid)
    require(
        abs(rows[70, 3] - 0.004) < 4e-4 and abs(rows[70, 5] - 0.002) < 4e-4, "the frame surface misses a planted bowl"
    )
    require(abs(rows[40, 3]) < 4e-4 and abs(rows[40, 5]) < 4e-4, "control: a frame without a bowl has a curvature")
    require(rows[70, 8] < -5 * abs(rows[40, 8]) and rows[70, 8] < 0, "a convex bowl does not give a negative amplitude")
    require(abs(rows[70, 0] - 0.7) < 0.05, "the frame surface misses a planted level")
    require(np.isnan(rows[0]).all(), "a bin without earlier frames has a frame surface")
    require(rows[40, 7] == 40 * 40 - 1, "the frame surface counts other pixels than the finite ones")
    require(0.3 < rows[40, 6] < 3.0, "the residual of a noise frame is far from one standard deviation")
    u, v = path[70]
    py, px = np.indices((11, 11))
    lx, ly = px + round(u) - 5 - u, py + round(v) - 5 - v
    there = surface_terms(lx + u - 19.5, ly + v - 19.5) @ rows[70, :6]
    expected = gls_patch_amplitude(sampled_kernel(grid, lx, ly), there, np.ones((11, 11))).amplitude
    require(abs(rows[70, 8] - expected) < 1e-9 * abs(expected), "the frame amplitude is not that of its surface")

    banded = 0.2 * noise(5, (120, 140, 120))
    banded[60:70, :, 64:67] += 3.0
    banded[60:70, 70:72, :] -= 2.0
    banded[60:70, :, 57:59] += 3.0
    # The offset tracks span rows 13 to 109: a band on rows 30 to 89 holds most of them and under half of all rows.
    banded[60:70, 30:90, 80:82] += 4.0
    # Columns that vary among the later frames alone: a later-side background gives them a large variance.
    swing = 6.0 * np.cos(2.4 * np.arange(48))[:, None, None]
    banded[72:, :, 57:59] += swing
    banded[72:, :, 64:67] += swing
    profile = column_profile(banded, time, path + 40.0, grid)
    after, quiet = profile["bins"]["0"], profile["bins"]["-10"]
    require(profile["first_column"] == 40 and len(after["columns"]) == 61, "the column profile has another span")
    require(all(abs(after["columns"][k] - 3.0) < 0.3 for k in (24, 25, 26)), "the column profile misses a planted band")
    require(
        abs(after["columns"][20]) < 0.3 and abs(quiet["columns"][25]) < 0.3,
        "control: the band leaves its columns or bins",
    )
    require(all(abs(after["rows"][k] + 2.0) < 0.3 for k in (30, 31)), "the row profile misses a planted band")
    # The track of bin 0 sits near column 59.5: a band on columns 57 and 58 lies on the wing of its patch.
    require(after["column_amplitude"] < -0.3, "a band beside the track does not lower the amplitude")
    require(
        abs(quiet["column_amplitude"]) < 0.2 * abs(after["column_amplitude"]),
        "control: a quiet bin has a column amplitude",
    )

    require(all(abs(after["columns"][k] - 4.0) < 0.3 for k in (40, 41)), "the column medians span other rows")
    equal, weighted = after["equal_amplitude"], after["weighted_amplitude"]
    require(equal["both"] == after["column_amplitude"], "the two-sided equal amplitude has two values")
    require(
        abs(weighted["right"]) < 0.2 * abs(equal["right"]), "a varying band keeps its weight under a later background"
    )
    require(abs(weighted["left"]) > 0.8 * abs(equal["left"]), "a band quiet before the bin loses its weight")
    require(profile["bins"]["-30"]["equal_amplitude"]["both"] is not None, "control: an early bin has no profile")
    # A gap longer than the largest background lag: the bins beside it hold one side of background frames.
    wide = np.r_[np.arange(60) * 0.125, 60 * 0.125 + 6.5 + np.arange(60) * 0.125]
    lone = column_profile(banded, wide, path + 40.0, grid, raw=banded)
    edge = lone["bins"]["0"]
    require(
        edge["equal_amplitude"]["both"] is None and "columns" not in edge,
        "a bin with one background side has a two-sided profile",
    )
    require(
        edge["raw_side"] == "right" and lone["bins"]["-1"]["raw_side"] == "left",
        "the raw profile of a bin beside a long gap takes another side",
    )
    require(all(abs(edge["raw_columns"][k] - 4.0) < 0.3 for k in (40, 41)), "a one-sided raw profile misses a band")
    require(
        "raw_side" not in column_profile(banded, time, path + 40.0, grid, raw=banded)["bins"]["0"],
        "a two-sided raw profile names a side",
    )
    spreads = after["column_variance"]
    require(
        min(spreads[17], spreads[18]) > 3.0 * spreads[20] and spreads[20] < 0.1,
        "the column variance is not that of the background frames",
    )
    require(abs(spreads[17] - after["columns"][17]) > 1.0, "the column variance repeats the column median")
    ramp = np.arange(120.0)
    slope = column_amplitude(ramp, 50.4, 60.0, grid)
    lx, ly = px + 50 - 5 - 50.4, py + 0.0
    direct = gls_patch_amplitude(sampled_kernel(grid, lx, ly - 5), np.tile(ramp[45:56], (11, 1)), np.ones((11, 11)))
    require(abs(slope) > 1e-3, "a ramp across columns has no amplitude beside its center")
    require(abs(slope - direct.amplitude) < 1e-9, "the column amplitude is not that of the repeated columns")
    require(
        abs(
            gls_patch_amplitude(
                sampled_kernel(grid, lx, ly - 5), np.tile(ramp[45:56], (11, 1)).T, np.ones((11, 11))
            ).amplitude
        )
        < 1e-9,
        "control: a ramp down the rows has an amplitude at a centered row",
    )

    curved = ramp * ramp
    high = gls_patch_amplitude(
        sampled_kernel(grid, px + 51 - 5 - 50.6, ly - 5), np.tile(curved[46:57], (11, 1)), np.ones((11, 11))
    )
    require(
        abs(column_amplitude(curved, 50.6, 60.0, grid) - high.amplitude) < 1e-9,
        "the patch is not centered on the nearest column",
    )

    def table(
        shares,
        fitted=(1.0, 1.0, 1.0),
        smooth=0.9,
        leak=0.1,
        level=0.5,
        gained=6.0,
        stray=0.0,
        frame=0.8,
        tau=0.3,
        late=0.0,
        uneven=False,
    ):
        tables = np.full((4, 86, 120, len(FIELDS)), np.nan)
        field = {name: k for k, name in enumerate(FIELDS)}
        profile = np.zeros(120)
        profile[60:70] = -np.exp(-np.arange(10) * 0.125 / 0.3)
        for number, share in enumerate((1.0, *shares)):
            block = tables[number]
            block[..., field["amplitude"]] = share * profile + 1e-4 * noise(4, (86, 120))
            block[..., field["variance"]] = 1e-4
            slow = np.zeros(120)
            slow[60:70] = -np.exp(-np.arange(10) * 0.125 / tau)
            slow[80:90] = late * profile[60:70]
            block[..., field["smooth_amplitude"]] = smooth * slow
            block[:, 56:60, field["amplitude"]] += stray * profile[60:64]
            block[..., field["kernel_leak"]] = leak
            block[..., field["response_h"]] = 1.0
            block[..., field["core_median"]] = level * profile
            block[..., field["annulus_median"]] = 0.0
            block[..., 7:11] = 0.0
            block[..., field["valid_pixels"]] = 121
            block[..., 12:] = 20.0 + (gained / 2 if number == 1 else 0.0)
            if uneven and number < 2:
                # Earlier counts of 4, 4, 8 against 4, 8, 8 by track: the medians differ by 4, the paired gain by 0.
                cycle = np.array([[4.0, 4.0, 8.0], [4.0, 8.0, 8.0]])[number]
                block[..., field["core_before"]] = np.resize(cycle, 86)[:, None]
            if number:
                drop = round(84 * (1 - fitted[number - 1]))
                block[1 : 1 + drop, 60:64] = np.nan
        frames = np.zeros((120, len(FRAME_FIELDS)))
        frames[:, 8] = frame * profile
        return statistics(tables, frames, time)["verdicts"]

    good = table((0.95, 1.0, 1.05))
    require(set(good.values()) == {"holds"}, f"a table that meets every band does not hold: {good}")
    require(table((0.3, 1.0, 1.0))["PG-1 both-0.5"] == "fails", "a window that loses the excess passes")
    require(
        table((0.95, 1.0, 1.0), fitted=(1.0, 0.25, 1.0))["PG-1 left-1.5"] == "no test",
        "a window with a quarter of the fits is scored",
    )
    require(
        table((0.95, 1.0, 1.0), gained=2.0)["PG-1 both-0.5"] == "no test", "a window that gains two samples is scored"
    )
    require(
        table((0.95, 1.0, 1.0), smooth=0.1)["PG-3 smooth surface"] == "fails: structured",
        "a structured excess passes as smooth",
    )
    require(
        table((0.95, 1.0, 1.0), smooth=0.45)["PG-3 smooth surface"] == "fails: mixed", "a mixed excess is not named"
    )
    require(table((0.95, 1.0, 1.0), leak=0.5)["PG-3 smooth surface"] == "no test", "a leaking surface is scored")
    require(
        table((0.95, 1.0, 1.0), smooth=0.1)["PG-6 time constant"] == "not scored",
        "a time constant is scored without a smooth surface",
    )
    require(table((0.95, 1.0, 1.0), level=0.1)["PG-4 level form"] == "fails", "a level form of a tenth passes")
    require(table((0.95, 1.8, 1.0))["PG-1 left-1.5"] == "fails", "a window that nearly doubles the excess passes")
    require(table((0.6, 1.0, 1.0))["PG-1 both-0.5"] == "fails", "a share of 0.6 lies inside the band from 0.7")
    require(table((0.95, 1.0, 1.45))["PG-1 right-1.5"] == "fails", "a share of 1.45 lies inside the band to 1.4")
    require(table((0.95, 1.0, 1.0), gained=4.0)["PG-1 both-0.5"] == "holds", "a gain of four samples is not scored")
    require(
        table((0.95, 1.0, 1.0), gained=0.0, uneven=True)["PG-1 both-0.5"] == "no test",
        "medians that differ by four pass for a paired gain of zero",
    )
    empty = {
        "windows": {name: {"fitted_share": 1.0, "share_of_standard": None, "core_gain": 6.0} for name, _, _ in WINDOWS},
        "shares": dict.fromkeys(("smooth", "level_form", "frame_surface", "smooth_later", "mirror", "later")),
        "standard": {"kernel_leak": 0.1, "smooth_time_constant_days": None},
    }
    missing = verdicts(empty)
    require(
        all(missing[key] == "no test" for key in missing if key != "PG-6 time constant"),
        f"a record without its scored quantities has a verdict: {missing}",
    )
    require(
        table((0.95, 1.0, 1.0), smooth=1.7)["PG-3 smooth surface"] == "fails: mixed", "a surface above its band holds"
    )
    require(
        table((0.95, 1.0, 1.0), stray=0.5)["PG-2 mirror and later bins"] == "fails", "an excess before the gap passes"
    )
    require(table((0.95, 1.0, 1.0), frame=0.1)["PG-5 frame surface"] == "fails", "a frame surface of a tenth holds")
    require(table((0.95, 1.0, 1.0), frame=5.0)["PG-5 frame surface"] == "fails", "a frame surface of five times holds")
    require(
        table((0.95, 1.0, 1.0), tau=1.0)["PG-3 smooth surface"] == "holds", "control: a slow surface leaves its band"
    )
    require(table((0.95, 1.0, 1.0), tau=1.0)["PG-6 time constant"] == "fails", "a time constant of a day holds")
    require(
        table((0.95, 1.0, 1.0), late=0.5)["PG-3 smooth surface"] == "no test", "a surface in the later bins is scored"
    )

    def scored(scale=0.9, stray=0.0, blank=False):
        tables = np.full((4, 86, 120, len(FIELDS)), np.nan)
        shape = np.zeros(120)
        shape[60:70] = -np.exp(-np.arange(10) * 0.125 / 0.3)
        sizes = (1.0, 0.8, 1.8, 0.7)
        for number, size in enumerate(sizes):
            tables[number, :, :, 0] = size * shape
            tables[number, :, :, 1] = 1e-4
            tables[number, :, :, 2:] = 0.0
        tables[0, 1:43, 69, 0] = -2.0
        record = statistics(tables, np.zeros((120, len(FRAME_FIELDS))), time)
        steps = {str(k): k for k in (-10, -4, -3, -2, -1, *range(10), 20)}
        entries = {}
        for key, k in steps.items():
            weights = {side: scale * size * shape[60 + k] for side, size in zip(SIDES, (1.0, 1.8, 0.7), strict=True)}
            if k == -10:
                weights["right"] = None if blank else weights["right"] + stray
            entries[key] = {
                "track": [50.4 - 0.1 * k, 60.0],
                "weighted_amplitude": weights,
                "equal_amplitude": {side: None if value is None else 2.0 * value for side, value in weights.items()},
                "columns": [0.1 * k] * 38 + [-0.3 * k] + [0.0] * 22,
                "raw_columns": [100.0] * 38 + [108.0] + [100.0] * 22,
            }
        profile = {"gap_bin": 60, "along": [-1.0, 0.01], "bins": entries}
        offsets = np.r_[0.0, np.linspace(-48, 48, 84), 0.0]
        return column_share(record, profile, tables[0, :, :, 0], offsets)

    fair = scored()
    require(fair["CW-1"] == "holds", f"a profile at 0.9 of the excess fails: {fair['sides']}")
    require(
        abs(fair["sides"]["left"]["ratio"] - 0.9) < 1e-3 and abs(fair["sides"]["both"]["equal_ratio"] - 1.8) < 2e-3,
        "the ratios are not those of the profile",
    )
    require(scored(scale=0.5)["CW-1"] == "fails", "a profile at half the excess holds")
    stirred = scored(stray=-5.0)
    require(
        stirred["CW-1"] == "fails"
        and stirred["sides"]["right"]["quiet_clause"] == "fails"
        and stirred["sides"]["left"]["quiet_clause"] == "holds",
        "a later-side profile of 5 outside the ten bins holds",
    )
    unseen = scored(blank=True)
    require(
        unseen["sides"]["right"]["quiet_clause"] == "no test" and unseen["CW-1"] == "no test",
        "a control bin without a profile counts as quiet",
    )
    require(fair["level_to_column_78_correlation"] == -1.0, "the level and the pair column do not anticorrelate")
    require(
        fair["raw_flux"]["0"] == {"level": 100.0, "column_78_less_level": 8.0, "share": 0.08},
        "the raw share is not the pair column over the level",
    )
    # In bin 9 the track column is 49.5: the 42 tracks of negative offset center on column 50, the others on 49.
    require(
        fair["tracks_by_center_column"]["9"] == {"49": [42, rounded(-np.exp(-9 * 0.125 / 0.3))], "50": [42, -2.0]},
        f"the tracks split by another column: {fair['tracks_by_center_column']['9']}",
    )
    print("post_gap_patches self-test: passed")


def main():
    command, *args = sys.argv[1:] or [""]
    if command == "--self-test" and not args:
        self_test()
    elif command == "measure" and len(args) == 3:
        measure(Path(args[0]).resolve(), int(args[1]), Path(args[2]).resolve())
    elif command == "columns" and len(args) == 3:
        columns(Path(args[0]).resolve(), int(args[1]), Path(args[2]).resolve())
    elif command == "share" and len(args) in (2, 4) and (len(args) == 2 or args[2] in ("--out", "--check")):
        record = share(Path(args[0]), Path(args[1]))
        text = json.dumps(record, indent=1, sort_keys=True) + "\n"
        if len(args) == 2:
            print(text, end="")
        elif args[2] == "--out":
            require(not Path(args[3]).exists(), f"{args[3]} exists")
            Path(args[3]).write_text(text)
        else:
            require(Path(args[3]).read_text() == text, f"{args[3]} differs from the table and the profile")
            print(f"{Path(args[3]).name} reproduced")
    elif command == "read" and len(args) in (1, 3) and (len(args) == 1 or args[1] in ("--out", "--check")):
        text = json.dumps(read(Path(args[0])), indent=1, sort_keys=True) + "\n"
        if len(args) == 1:
            print(text, end="")
        elif args[1] == "--out":
            target = Path(args[2])
            require(not target.exists(), f"{target} exists")
            target.write_text(text)
        else:
            require(Path(args[2]).read_text() == text, f"{args[2]} differs from the table")
            print(f"{Path(args[2]).name} reproduced")
    else:
        raise SystemExit(
            "usage: post_gap_patches.py measure OUT SECTOR DEST | read NPZ [--out JSON | --check JSON]"
            " | columns OUT SECTOR JSON | share NPZ COLUMNS [--out JSON | --check JSON] | --self-test"
        )


if __name__ == "__main__":
    main()
