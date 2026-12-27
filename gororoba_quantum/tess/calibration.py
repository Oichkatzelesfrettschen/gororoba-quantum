"""ED138 common-support fits on registered detector tracks, in aperture flux units."""

from functools import partial
from typing import NamedTuple

import numpy as np

import parallel

from .primitives import (
    APERTURE_HALF,
    APERTURE_SIZE,
    MAD_TO_SIGMA,
    MIN_APERTURE_PIXELS,
    sample_epsf_patch,
    sha256_is_odd,
    temporal_exclusion_slice,
    validate_gaia_identifiers,
)


class Fits(NamedTuple):
    amplitude: np.ndarray
    intercept: np.ndarray
    variance: np.ndarray
    energy: np.ndarray
    full_energy: np.ndarray
    pixels: np.ndarray


def background(cube, times, track, index, x, y):
    """Estimate sky and noise outside the moving exclusion tube on both sides."""
    if cube.ndim != 3 or times.shape != (len(cube),) or track.shape != (len(cube), 2):
        raise ValueError("invalid time series")
    if not (
        0 <= index < len(cube)
        and APERTURE_HALF <= x < cube.shape[2] - APERTURE_HALF
        and APERTURE_HALF <= y < cube.shape[1] - APERTURE_HALF
    ):
        raise ValueError("aperture outside cube")
    # An integer cube needs a floating window to hold the exclusion NaNs.
    window_dtype = None if np.issubdtype(cube.dtype, np.floating) else np.float64
    image, around, left = temporal_exclusion_slice(
        cube, times, index, track, x, y, dtype=window_dtype, blank_unplaced=True
    )
    good = np.isfinite(around)
    valid = (good[left].sum(0) >= 3) & (good[~left].sum(0) >= 3) & np.isfinite(image)
    patch = np.full((APERTURE_SIZE, APERTURE_SIZE), np.nan)
    noise = patch.copy()
    if valid.any():
        samples = np.where(good, around, np.nan)[:, valid]
        sky = np.nanmedian(samples, axis=0)
        patch[valid] = image[valid] - sky
        noise[valid] = MAD_TO_SIGMA * np.nanmedian(abs(samples - sky), axis=0)
    return patch, noise


def fit_patch(kernels, patch, noise, common):
    """Use the same pixels for both templates and retain full-aperture normalization."""
    if (
        kernels.shape != (2, APERTURE_SIZE, APERTURE_SIZE)
        or any(a.shape != (APERTURE_SIZE, APERTURE_SIZE) for a in (patch, noise, common))
        or common.dtype != bool
    ):
        raise ValueError("invalid aperture geometry")
    mask = common & np.isfinite(patch) & np.isfinite(noise) & (noise > 0)
    sums = kernels.sum((1, 2))
    if mask.sum() < MIN_APERTURE_PIXELS or not np.isfinite(kernels).all() or (sums <= 0).any():
        return None
    unit = kernels / sums[:, None, None]
    full = ((unit - unit.mean((1, 2), keepdims=True)) ** 2).sum((1, 2))
    k = unit[:, mask]
    h = k - k.mean(1, keepdims=True)
    energy = (h**2).sum(1)
    if (full <= 0).any() or (energy <= 0).any() or (energy < full / 2).any():
        return None
    data = patch[mask]
    amp = (h @ (data - data.mean())) / energy
    var = ((h * noise[mask]) ** 2).sum(1) / energy**2
    intercept = data.mean() - amp * k.mean(1)
    if not np.isfinite([amp, var, intercept]).all() or (var <= 0).any():
        return None
    return amp, intercept, var, energy, full, mask.sum()


def _track(track, *, cube, times, grids, median):
    result = np.full((5, len(times), 2), np.nan)
    pixels = np.zeros(len(times), int)
    for index, (u, v) in enumerate(track):
        x, y = round(u), round(v)
        if not (
            APERTURE_HALF <= x < cube.shape[2] - APERTURE_HALF and APERTURE_HALF <= y < cube.shape[1] - APERTURE_HALF
        ):
            continue
        patch, noise = background(cube, times, track, index, x, y)
        kernels = np.stack([sample_epsf_patch(g, u, v, x, y) for g in (median, grids[index])])
        fit = fit_patch(kernels, patch, noise, np.ones((APERTURE_SIZE, APERTURE_SIZE), bool))
        if fit is not None:
            result[:, index] = fit[:5]
            pixels[index] = fit[5]
    return Fits(*result, pixels)


def measure(times, residual, mask, parameters, path, normal):
    """Return target then negative and positive tracks in increasing absolute offset order."""
    n = len(times)
    if times.shape != (n,) or n < 2 or not np.isfinite(times).all() or not (np.diff(times) > 0).all():
        raise ValueError("invalid clock")
    if residual.ndim != 3 or residual.shape != mask.shape or mask.dtype != bool or len(residual) != n:
        raise ValueError("invalid cube")
    if (
        path.shape != (n, 2)
        or not np.isfinite(path).all()
        or normal.shape != (2,)
        or not np.isclose(np.linalg.norm(normal), 1)
    ):
        raise ValueError("invalid track")
    if parameters.ndim != 2 or parameters.shape[0] != n or parameters.shape[1] < 529:
        raise ValueError("invalid parameter geometry")
    grids = parameters[:, :529].reshape(n, 23, 23)
    if not np.isfinite(grids).all():
        raise ValueError("invalid template")
    offsets = np.linspace(8, 48, 42)
    tracks = path + np.r_[0, -offsets, offsets][:, None, None] * normal
    run = partial(
        _track, cube=np.where(mask, np.nan, residual), times=times, grids=grids, median=np.median(grids, axis=0)
    )
    return Fits(*(np.stack(a) for a in zip(*parallel.ordered_map(run, tracks), strict=True)))


def contrast(amplitude, variance, *, exclude=None):
    """Pair both signs on identical bins. The median template supplies primary weights."""
    if amplitude.ndim != 3 or amplitude.shape != variance.shape or amplitude.shape[0::2] != (85, 2):
        raise ValueError("expected target and 42 offsets per side with two fits")
    n = amplitude.shape[1]
    if n == 0:
        raise ValueError("empty time axis")
    ok = np.isfinite(amplitude).all(2) & np.isfinite(variance).all(2) & (variance > 0).all(2)
    common = ok[0] & ok[1:43] & ok[43:]
    valid = np.broadcast_to(common, (2, 42, n))
    delta = (amplitude[0] - amplitude[1:]).reshape(2, 42, n, 2)
    variance = np.asarray(variance, dtype=float)
    var = (variance[0] + variance[1:]).reshape(2, 42, n, 2)
    # Dividing the smallest valid variance by each variance keeps the
    # same normalized weights without overflowing the reciprocal.
    scale = np.min(var, axis=2, where=valid[..., None], initial=np.inf, keepdims=True)
    weights = np.divide(scale, var, out=np.zeros_like(var, dtype=float), where=valid[..., None])
    totals = weights.sum(2, keepdims=True)
    weights = np.divide(weights, totals, out=np.zeros_like(weights), where=totals > 0)
    concentration = (weights**2).sum(2)
    effective = np.divide(1, concentration, out=np.zeros_like(concentration), where=concentration > 0)
    count = common.sum(1)
    keep = (count >= 50) & (effective[:, :, 0] >= 30).all(0)
    if exclude is not None:
        if exclude.shape != (42,) or exclude.dtype != bool:
            raise ValueError("invalid pair exclusions")
        keep &= ~exclude
    delta = np.where(valid[..., None], delta, 0)
    equal = delta.sum(2) / np.maximum(count, 1)[None, :, None]
    weighted = (delta * weights[..., 0:1]).sum(2)
    diagnostic = (delta[..., 1] * weights[..., 1]).sum(2)
    means = np.concatenate([equal, weighted, diagnostic[..., None]], axis=2)
    means[:, ~keep] = np.nan
    scores = np.full(5, np.nan)
    if keep.sum() >= 20:
        values = means[:, keep]
        center = np.median(values, axis=(0, 1))
        spread = MAD_TO_SIGMA * np.median(abs(values - center), axis=(0, 1))
        np.divide(center, spread, out=scores, where=np.isfinite(spread) & (spread > 0))
    m0, b0, m1, b1 = scores[:4]
    effects = np.array(
        [
            (b0 - m0 + b1 - m1) / 2,
            (m1 - m0 + b1 - b0) / 2,
            (b1 - b0) - (m1 - m0),
            (abs(m1) - abs(m0) + abs(b1) - abs(b0)) / 2,
        ]
    )
    return dict(
        scores=scores,
        effects=effects,
        means=means,
        common=common,
        keep=keep,
        count=count,
        effective=effective,
        maximum=weights.max(2),
    )


def registration_counts(xy, magnitude, motion, identifiers, size, *, edge=4.0, separation=4.0):
    """Bound candidate counts before path exclusion, saturation and mutual matching.

    The neighbor pool omits missing motions. Adding those neighbors can only
    remove matches. Pixel centers have integer coordinates starting at zero.
    """
    from scipy.spatial import cKDTree

    if not np.isfinite([size, edge, separation]).all() or size <= 0 or edge < 0 or separation <= 0:
        raise ValueError("invalid catalog geometry")
    n = len(identifiers)
    if xy.shape != (n, 2) or magnitude.shape != (n,) or motion.shape != (n, 2):
        raise ValueError("inconsistent catalog")
    if not np.isfinite(xy).all() or not np.isfinite(magnitude).all():
        raise ValueError("nonfinite astrometry")
    validate_gaia_identifiers(identifiers)
    bright = (magnitude <= 14) & np.isfinite(motion).all(1)
    distance = cKDTree(xy[bright]).query(xy, k=2)[0][:, 1]
    inside = ((xy >= edge) & (xy <= size - 1 - edge)).all(1)
    keep = bright & (magnitude >= 10) & (distance >= separation) & inside
    ids = [identifiers[i] for i in np.flatnonzero(keep)]
    odd = np.array([sha256_is_odd(x) for x in ids], bool)
    quadrant = (xy[keep][odd] >= (size - 1) / 2) @ [1, 2]
    return (
        [int((~odd).sum()), int(odd.sum()), *np.bincount(quadrant, minlength=4).tolist()],
        sorted(np.array(ids)[~odd].tolist()),
        sorted(np.array(ids)[odd].tolist()),
    )
