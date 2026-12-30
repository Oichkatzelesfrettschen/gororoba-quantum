"""Forced flux and score of a body on a known track in a residual cube, and the paired change of two scores.

The residual and variance cubes are (bins, rows, columns). A track holds the pixel position (column, row) of the body
at several instants of each bin, (bins, instants, 2). Place 0 is the track itself; the other places are the track
shifted by whole pixels, the null of the same motion through other pixels. F = sum(w k residual) and W = sum(w k^2)
over a stamp, k the Gaussian smeared over the instants and w the inverse pixel variance.
"""

from __future__ import annotations

import math
import warnings
from typing import NamedTuple

import numpy as np

from tess.dyadic_calibration import MAD_TO_SIGMA
from tess.gls_photometry import HUBER_C

HALF = 7
SIGMA_PX = 0.8
MIN_BINS = 60
MIN_PLACES = 30
CLIP_SIGMA = 6.0
MIN_GROUPS = 8


class PairedChange(NamedTuple):
    mean_log_ratio: float
    standard_error: float
    bodies: int
    groups: int


def offset_places(count: int = 48, inner: float = 14.0, outer: float = 40.0) -> np.ndarray:
    """(count + 1, 2) whole-pixel shifts: the track first, then golden-angle places between the two radii."""
    if count < 1 or not 0 < inner < outer:
        raise ValueError("offset places need a positive count and 0 < inner < outer")
    k = np.arange(1, count + 1)
    angle = k * np.pi * (3 - np.sqrt(5))
    radius = np.sqrt(inner**2 + (outer**2 - inner**2) * (k - 0.5) / count)
    ring = np.rint(np.stack([radius * np.cos(angle), radius * np.sin(angle)], 1))
    off: np.ndarray = np.concatenate([[[0, 0]], ring]).astype(int)
    if len({tuple(o) for o in off}) != count + 1:
        raise ValueError("offset places coincide")
    return off


def track_kernel(frac: np.ndarray, half: int = HALF, sigma: float = SIGMA_PX) -> np.ndarray:
    """(bins, (2 half + 1)^2) pixel-center Gaussian averaged over the instants of each bin, rows before columns.

    frac holds the position of each instant relative to the stamp center, (bins, instants, 2) as (column, row).
    """
    if frac.ndim != 3 or frac.shape[-1] != 2 or frac.size == 0 or not np.isfinite(frac).all():
        raise ValueError("frac must be finite with shape (bins, instants, 2) and no empty axis")
    if half < 1 or not sigma > 0:
        raise ValueError("half must be at least 1 and sigma positive")
    off = np.arange(-half, half + 1, dtype=np.float64)
    yy, xx = (a.ravel() for a in np.meshgrid(off, off, indexing="ij"))
    r2 = (xx[None, None] - frac[..., 0:1]) ** 2 + (yy[None, None] - frac[..., 1:2]) ** 2
    kernel: np.ndarray = np.exp(-r2 / (2 * sigma**2)).mean(1) / (2 * np.pi * sigma**2)
    return kernel


def forced_flux(
    residual: np.ndarray,
    variance: np.ndarray,
    track: np.ndarray,
    offsets: np.ndarray,
    *,
    half: int = HALF,
    sigma: float = SIGMA_PX,
) -> tuple[np.ndarray, np.ndarray]:
    """F and W of every place in every bin, each (places, bins).

    A stamp that leaves the frame gives F = W = 0, and so does a bin without a usable pixel; a pixel with a
    non-finite value or a variance at or below zero carries weight 0. F / W is the flux of the bin.

    The loop over the places is serial: 49 places and 189 bins take 37 ms on the build host, under the 100 ms
    exception of the parallel.py rule.
    """
    if residual.ndim != 3 or residual.shape != variance.shape or residual.size == 0:
        raise ValueError("residual and variance must be non-empty cubes of one shape")
    bins, ny, nx = residual.shape
    if track.ndim != 3 or track.shape[0] != bins or track.shape[1] == 0 or track.shape[2] != 2:
        raise ValueError("track must have shape (bins of the cube, instants, 2) with at least one instant")
    if not np.isfinite(track).all():
        raise ValueError("track must be finite")
    if offsets.ndim != 2 or offsets.shape[0] == 0 or offsets.shape[1] != 2:
        raise ValueError("offsets must have shape (places, 2) with at least one place")
    center = np.rint(track.mean(1)).astype(np.int64)
    kernel = track_kernel(track - center[:, None], half, sigma)
    off = np.arange(-half, half + 1)
    dy, dx = (a.ravel() for a in np.meshgrid(off, off, indexing="ij"))
    pos = center[None] + offsets[:, None]
    valid = (pos >= half).all(-1) & (pos[..., 0] < nx - half) & (pos[..., 1] < ny - half)
    f, w = np.zeros(valid.shape), np.zeros(valid.shape)
    for p, place in enumerate(pos):
        t = np.nonzero(valid[p])[0]
        r, c = place[t, 1, None] + dy, place[t, 0, None] + dx
        a, q = residual[t[:, None], r, c], variance[t[:, None], r, c]
        usable = np.isfinite(a) & np.isfinite(q) & (q > 0)
        inverse = np.where(usable, 1.0 / np.where(usable, q, 1.0), 0.0)
        f[p, t] = (np.where(usable, a, 0.0) * inverse * kernel[t]).sum(1)
        w[p, t] = (inverse * kernel[t] ** 2).sum(1)
    return f, w


def bin_scale(f: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Per bin, 1.4826 median |F / sqrt(W)| over the offset places of every body; f and w are (..., places, bins)."""
    if f.shape != w.shape or f.ndim < 2 or f.shape[-2] < 2 or f.size == 0:
        raise ValueError("f and w must share a shape (..., places, bins) with at least one offset place")
    z = np.where(w > 0, f / np.sqrt(np.where(w > 0, w, 1.0)), np.nan)[..., 1:, :]
    if not np.isfinite(z).any():
        raise ValueError("no offset place holds data")
    with warnings.catch_warnings():
        # A bin without any offset-place sample yields NaN, and track_scores gives it a zero score term.
        warnings.simplefilter("ignore", RuntimeWarning)
        scale: np.ndarray = MAD_TO_SIGMA * np.nanmedian(np.abs(z), axis=tuple(range(z.ndim - 1)))
    return scale


def calibrated_bins(scale: np.ndarray) -> np.ndarray:
    """The bins whose scale is finite and positive."""
    usable: np.ndarray = np.isfinite(scale) & (scale > 0)
    return usable


def track_scores(
    f: np.ndarray, w: np.ndarray, scale: np.ndarray, clip: float = HUBER_C
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Score, its ceiling and the bins with data of each place; f and w are (..., places, bins), scale (bins,).

    The score is sum psi(F / sqrt(W) / scale) sqrt(W) / sqrt(sum W), psi clipped at clip as in
    tess.blind_search.score_images, whose clip is the default. The ceiling is the score with every bin at the clip.
    A bin whose scale is not finite and positive has no calibration: it enters neither the score, the sum of W, the
    ceiling nor the count of bins with data.
    """
    if f.shape != w.shape or f.shape[-1] != len(scale) or f.size == 0:
        raise ValueError("f, w and scale must be non-empty and agree on the bins")
    if not (math.isfinite(clip) and clip > 0):
        raise ValueError("the clip must be finite and positive")
    calibrated = calibrated_bins(scale)
    ok = (w > 0) & calibrated
    z = np.where(ok, f / np.sqrt(np.where(ok, w, 1.0)), np.nan) / np.where(calibrated, scale, 1.0)
    psi = np.where(ok, np.nan_to_num(np.clip(z, -clip, clip)), 0)
    root = np.where(ok, np.sqrt(w), 0)
    n = ok.sum(-1)
    norm = np.sqrt(np.where(n > 0, np.where(ok, w, 0).sum(-1), 1.0))
    return (psi * root).sum(-1) / norm, clip * root.sum(-1) / norm, n


def offset_null(
    score: np.ndarray, bins: np.ndarray, min_bins: int = MIN_BINS, min_places: int = MIN_PLACES
) -> tuple[np.ndarray, np.ndarray]:
    """Mean and standard deviation of the score over the offset places with more than min_bins bins.

    score and bins are (..., places); a body with fewer than min_places such places reads NaN in both.

    The loop over the bodies is serial: 4,157 bodies take 41 ms on the build host, under the 100 ms exception of
    the parallel.py rule.
    """
    if score.shape != bins.shape or score.ndim < 1 or score.shape[-1] < 2 or min_places < 2:
        raise ValueError("score and bins must share a shape (..., places) and the null needs two places")
    use = bins[..., 1:] > min_bins
    count = use.sum(-1)
    mu, sd = np.full(count.shape, np.nan), np.full(count.shape, np.nan)
    for index in np.ndindex(count.shape):
        if count[index] >= min_places:
            values = score[index][1:][use[index]]
            mu[index], sd[index] = values.mean(), values.std(ddof=1)
    return mu, sd


def flux_amplitudes(f: np.ndarray, w: np.ndarray, scale: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Median of F / W over the bins of each place, and the inverse-variance mean of the bins near that median.

    A bin enters the mean when it has a scale and lies within CLIP_SIGMA scaled standard errors of the median. f and
    w are (..., places, bins); a place without data reads NaN in the median and 0 in the mean.
    """
    if f.shape != w.shape or f.shape[-1] != len(scale):
        raise ValueError("f, w and scale disagree on the bins")
    if f.size == 0:
        raise ValueError("f and w must be non-empty")
    ok = w > 0
    safe = np.where(ok, w, 1.0)
    with warnings.catch_warnings():
        # A place without a bin of data yields NaN, and the caller's bin count excludes it.
        warnings.simplefilter("ignore", RuntimeWarning)
        median: np.ndarray = np.nanmedian(np.where(ok, f / safe, np.nan), -1)
    calibrated = calibrated_bins(scale)
    pull = np.abs(np.nan_to_num((f - median[..., None] * w) / np.sqrt(safe) / np.where(calibrated, scale, 1.0)))
    near = ok & calibrated & (pull <= CLIP_SIGMA)
    mean = np.where(near, f, 0).sum(-1) / np.maximum(np.where(near, w, 0).sum(-1), 1e-30)
    return median, mean


def paired_change(z_before: np.ndarray, z_after: np.ndarray, groups: np.ndarray) -> PairedChange:
    """Mean ln(z_after / z_before) over bodies, with its leave-one-group-out jackknife standard error.

    Bodies of one group share noise, for example one image core, and are left out together. groups holds whole
    numbers, a group may hold one body, and fewer than MIN_GROUPS groups are refused: with a few groups the spread of
    the leave-one-out means can collapse to zero.
    """
    if groups.dtype.kind not in "iu":
        raise ValueError("group labels must be whole numbers, not floating point, which admits NaN")
    if not (z_before.ndim == 1 and z_before.shape == z_after.shape == groups.shape):
        raise ValueError("z_before, z_after and groups must be vectors of one length")
    if (
        not (np.isfinite(z_before).all() and np.isfinite(z_after).all())
        or (z_before <= 0).any()
        or (z_after <= 0).any()
    ):
        raise ValueError("every score must be finite and positive; the caller counts and leaves out the rest")
    keys = np.unique(groups)
    g = len(keys)
    if g < MIN_GROUPS:
        raise ValueError(f"the jackknife needs {MIN_GROUPS} groups or more, not {g}")
    d = np.log(z_after / z_before)
    left = np.array([d[groups != key].mean() for key in keys])
    error = np.sqrt((g - 1) / g * ((left - left.mean()) ** 2).sum())
    return PairedChange(float(d.mean()), float(error), len(d), g)
