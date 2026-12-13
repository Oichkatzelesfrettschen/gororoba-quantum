"""Forced photometry along time-dependent tracks on a common detector grid."""

import warnings
from functools import partial

import numpy as np
from scipy.ndimage import map_coordinates

import parallel


def matched_patch(a, t, index, path, i, j, *, allow_partial=False):
    """Subtract a local median with the same exclusion tube on every trial path."""
    dtimes = t - t[index]
    use = (abs(dtimes) >= 1.5) & (abs(dtimes) <= 3)
    left = dtimes[use] < 0
    if not left.any() or left.all():
        return None
    yy, xx = np.indices((11, 11))
    positions = path[use]
    around = a[use, j - 5 : j + 6, i - 5 : i + 6]
    around[(xx + i - 5 - positions[:, 0, None, None]) ** 2 + (yy + j - 5 - positions[:, 1, None, None]) ** 2 <= 9] = (
        np.nan
    )
    data = a[index, j - 5 : j + 6, i - 5 : i + 6]
    valid = np.isfinite(data) & np.isfinite(around[left]).any(0) & np.isfinite(around[~left]).any(0)
    if not valid.all() and (not allow_partial or valid.sum() < 60):
        return None
    patch = np.full(data.shape, np.nan)
    patch[valid] = data[valid] - np.nanmedian(around[:, valid], axis=0)
    return patch


def patch_amplitude(kernel, patch):
    """Fit an intercept and template on observed pixels with at least half the centered energy."""
    full = kernel - kernel.mean()
    energy = np.sum(full**2)
    if not np.isfinite(energy) or energy <= 0:
        raise ValueError("degenerate ePSF")
    valid = np.isfinite(patch)
    if valid.all():
        return np.sum(full * patch) / energy
    if valid.sum() < 60:
        return np.nan
    k = kernel[valid]
    centered = k - k.mean()
    norm = np.sum(centered**2)
    if norm < energy / 2:
        return np.nan
    data = patch[valid]
    return np.sum(centered * (data - data.mean())) / norm


def _measure(off, *, curve, normal, t, data, grid, matched, allow_partial=False):
    a = clean = data
    values = np.full(len(t), np.nan)
    pathxy = curve + off * normal
    for index, (u, v) in enumerate(pathxy):
        i, j = round(u), round(v)
        if not (5 <= i < data.shape[2] - 5 and 5 <= j < data.shape[1] - 5):
            continue
        patch = (
            matched_patch(a, t, index, pathxy, i, j, allow_partial=allow_partial)
            if matched
            else clean[index, j - 5 : j + 6, i - 5 : i + 6]
        )
        if patch is None or (not allow_partial and not np.isfinite(patch).all()):
            continue
        yy, xx = np.indices((11, 11))
        kernel = map_coordinates(grid, [11 + 2 * (yy + j - 5 - v), 11 + 2 * (xx + i - 5 - u)], order=1)
        values[index] = patch_amplitude(kernel, patch)
    return values


def track_amplitudes(t, w, mask, residual, parameters, times, sky, offsets, *, matched, allow_partial=False):
    """Yield target and displaced amplitudes, preserving gaps by exposure."""
    if allow_partial and not matched:
        raise ValueError("partial support requires matched cleaning")
    if residual.ndim != 3 or residual.shape != mask.shape or len(t) != len(residual):
        raise ValueError("inconsistent image geometry")
    if len(t) < 2 or sky.shape != (len(times), 2) or not np.isfinite(sky).all():
        raise ValueError("invalid ephemeris")
    if not (times.min() <= t.min() and times.max() >= t.max()):
        raise ValueError("ephemeris does not cover observations")
    xy = w.all_world2pix(np.stack([np.interp(t, times, col) for col in sky.T], 1), 0)
    rev = w.all_world2pix(np.stack([np.interp(t[0] + t[-1] - t, times, axis) for axis in sky.T], 1), 0)
    if not (np.all(np.diff(times) > 0) and np.all(np.diff(t) > 0) and np.isfinite([xy, rev]).all()):
        raise ValueError("invalid ephemeris or WCS projection")
    if not np.isfinite(parameters).all() or len(parameters) != len(t):
        raise ValueError("failed fit in accepted bin")
    along = xy[-1] - xy[0]
    if np.linalg.norm(along) == 0:
        raise ValueError("stationary track")
    normal = np.array([-along[1], along[0]]) / np.linalg.norm(along)
    a = residual.astype(float)
    a[mask] = np.nan
    grid = np.nanmedian(parameters[:, :529], axis=0).reshape(23, 23)
    clean = a
    if not matched:
        y, x = np.indices(a.shape[1:])
        bg = a.copy()
        for frame, (u, v) in zip(bg, xy, strict=True):
            frame[(x - u) ** 2 + (y - v) ** 2 <= 9] = np.nan

        clean = np.full_like(a, np.nan)
        for j, time in enumerate(t):
            dtimes = t - time
            b = (abs(dtimes) >= 1.5) & (abs(dtimes) <= 3)
            if not (np.any(b & (dtimes < 0)) and np.any(b & (dtimes > 0))):
                continue
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="All-NaN slice encountered")
                median = np.nanmedian(bg[b], axis=0)
            valid = np.isfinite(bg[b & (dtimes < 0)]).any(0) & np.isfinite(bg[b & (dtimes > 0)]).any(0)
            clean[j, valid] = a[j, valid] - median[valid]
    for tag, curve in [("forward", xy), ("reverse", rev), ("row_reverse", xy[::-1])]:
        worker = partial(
            _measure,
            curve=curve,
            normal=normal,
            t=t,
            data=clean,
            grid=grid,
            matched=matched,
            allow_partial=allow_partial,
        )
        yield tag, np.stack(parallel.ordered_map(worker, offsets))


def contrasts(rows):
    """Summarize each track on its own support for the original estimator."""
    means, medians, counts = [], [], []
    for row in rows:
        values = row[np.isfinite(row)]
        counts.append(len(values))
        medians.append(np.median(values) if len(values) >= 50 else np.nan)
        means.append(np.mean(values) if len(values) >= 50 else np.nan)
    for estimator, amps in [("mean", means), ("median", medians)]:
        controls = np.array(amps[1:])
        controls = controls[np.isfinite(controls)]
        if not (len(controls) >= 40 and np.isfinite(amps[0])):
            raise ValueError("insufficient support or degenerate controls")
        center = np.median(controls)
        sigma = 1.4826 * np.median(abs(controls - center))
        if not (sigma > 0):
            raise ValueError("insufficient support or degenerate controls")
        yield estimator, amps, counts, len(controls), center, sigma
