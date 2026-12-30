"""Gauss-Markov GLS patch photometry and multi-sector inverse-variance Walsh-Hadamard track stacking.

Builds on `tess.path_photometry` (matched exclusion tubes), `tess.dyadic_calibration`
(IVW + Gray-decoded Walsh-Hadamard temporal null calibration), and the measured TNO-2
and ED138 support-geometry tables in `docs/evidence/tess-tglc-star-model/`.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np

from .dyadic_calibration import (
    IVWResult,
    WalshCalibrationResult,
    ivw_matched_amplitude,
    walsh_hadamard_null_calibration,
)
from .primitives import (
    APERTURE_HALF,
    EPSF_GRID_SIZE,
    MAD_TO_SIGMA,
    MIN_APERTURE_PIXELS,
    MIN_CENTERED_ENERGY_FRACTION,
    sample_epsf_patch,
    temporal_exclusion_slice,
    temporal_window,
)

# Huber tuning constant: 95 percent asymptotic efficiency at a Gaussian (Huber 1964).
HUBER_C = 1.345
# Background samples a pixel needs on each side of a bin. (1.4826 MAD)^2 / sigma^2 of n Gaussian samples has a first
# percentile of 0.0002 at n = 2 and 0.035 at n = 8, so a one-sided gap otherwise hands a pixel an unearned weight.
MIN_SIDE_SAMPLES = 4
# Relative variance floor: the 5th percentile of (1.4826 MAD)^2 / sigma^2 at n = 8 is 0.10, so the floor caps one
# pixel's weight at ten times the patch median pixel's and rarely binds on a pixel of typical variance.
VARIANCE_FLOOR = 0.1


@dataclass(frozen=True)
class GLSPatchResult:
    """Generalized least-squares (intercept, amplitude) fit on one 11x11 patch."""

    amplitude: float
    intercept: float
    variance: float
    n_valid: int
    energy_fraction: float


@dataclass(frozen=True)
class SectorStackResult:
    """Single-sector GLS track amplitudes, IVW summary, and Walsh-Hadamard calibration."""

    amplitudes: np.ndarray
    variances: np.ndarray
    ivw: IVWResult
    walsh: WalshCalibrationResult


@dataclass(frozen=True)
class MultiSectorResult:
    """Coherent inverse-variance combination across multiple TESS sectors."""

    n_sectors: int
    total_bins: int
    ivw: IVWResult
    walsh: WalshCalibrationResult


def gls_patch_amplitude(
    kernel: np.ndarray,
    patch: np.ndarray,
    pixel_variance: np.ndarray,
    *,
    min_pixels: int = MIN_APERTURE_PIXELS,
    min_energy_fraction: float = MIN_CENTERED_ENERGY_FRACTION,
) -> GLSPatchResult | None:
    """Fit intercept + ePSF amplitude by exact 2x2 inverse-variance GLS.

    Automatically suppresses high-variance pixels (such as imperfectly subtracted bright
    Galactic-plane star wings on the 11x11 perimeter) while returning the exact analytic
    estimator variance `Var(A_hat) = S_w / det(M)`.
    """
    k_arr = np.asarray(kernel, dtype=np.float64)
    p_arr = np.asarray(patch, dtype=np.float64)
    v_arr = np.asarray(pixel_variance, dtype=np.float64)
    if k_arr.shape != p_arr.shape or v_arr.shape != p_arr.shape:
        raise ValueError("kernel, patch, and pixel_variance must share identical shape")
    full_centered = k_arr - float(np.mean(k_arr))
    full_energy = float(np.sum(full_centered**2))
    if not math.isfinite(full_energy) or full_energy <= 0:
        raise ValueError("degenerate ePSF")

    valid = np.isfinite(p_arr) & np.isfinite(v_arr) & (v_arr > 0) & np.isfinite(k_arr)
    n_valid = int(np.sum(valid))
    if n_valid < min_pixels:
        return None

    k_v = k_arr[valid]
    k_centered = k_v - float(np.mean(k_v))
    energy_frac = float(np.sum(k_centered**2) / full_energy)
    if energy_frac < min_energy_fraction:
        return None

    y_v = p_arr[valid]
    w_v = 1.0 / v_arr[valid]
    s_w = float(np.sum(w_v))
    s_wk = float(np.sum(w_v * k_v))
    s_wkk = float(np.sum(w_v * k_v * k_v))
    s_wy = float(np.sum(w_v * y_v))
    s_wky = float(np.sum(w_v * k_v * y_v))

    det = s_w * s_wkk - s_wk * s_wk
    if not math.isfinite(det) or det <= 0:
        return None

    amplitude = (s_w * s_wky - s_wk * s_wy) / det
    intercept = (s_wkk * s_wy - s_wk * s_wky) / det
    variance = s_w / det
    if not (math.isfinite(amplitude) and math.isfinite(intercept) and math.isfinite(variance) and variance > 0):
        return None

    return GLSPatchResult(
        amplitude=float(amplitude),
        intercept=float(intercept),
        variance=float(variance),
        n_valid=n_valid,
        energy_fraction=energy_frac,
    )


def gls_matched_patch(
    a: np.ndarray,
    t: np.ndarray,
    index: int,
    path: np.ndarray,
    i: int,
    j: int,
    *,
    t_min_days: float = 1.5,
    t_max_days: float = 5.0,
    exclusion_radius_px: float = 3.0,
    allow_partial: bool = True,
    variance_floor: float = VARIANCE_FLOOR,
    min_side_samples: int = MIN_SIDE_SAMPLES,
) -> tuple[np.ndarray, np.ndarray] | None:
    """Subtract a local temporal median and estimate per-pixel robust temporal variance.

    A pixel needs `min_side_samples` finite background samples before and after the bin, outside the exclusion
    radius of the path. A pixel variance never falls below `variance_floor` times the median positive variance of
    the patch, a floor that scales with the data; a patch with no positive variance carries no weight information and
    returns None.

    Widening `t_max_days` from 3.0 to 5.0 clears the 2D self-exclusion band for TNO-2
    and ED138 speeds while providing enough background samples per pixel to estimate
    robust temporal variance `(1.4826 * MAD)^2` for GLS down-weighting of crowding residuals.
    """
    if not (np.isfinite(variance_floor) and variance_floor > 0):
        raise ValueError(f"variance_floor must be finite and positive, got {variance_floor!r}")
    if min_side_samples < 1:
        raise ValueError(f"min_side_samples must be at least 1, got {min_side_samples!r}")
    _, left = temporal_window(t, index, t_min_days=t_min_days, t_max_days=t_max_days)
    if not left.any() or left.all():
        return None
    data, around, left = temporal_exclusion_slice(
        a,
        t,
        index,
        path,
        i,
        j,
        t_min_days=t_min_days,
        t_max_days=t_max_days,
        exclusion_radius_px=exclusion_radius_px,
        dtype=np.float64,
    )

    left_count = np.isfinite(around[left]).sum(axis=0)
    right_count = np.isfinite(around[~left]).sum(axis=0)
    valid = np.isfinite(data) & (left_count >= min_side_samples) & (right_count >= min_side_samples)
    if not valid.all() and (not allow_partial or int(np.sum(valid)) < MIN_APERTURE_PIXELS):
        return None

    patch = np.full(data.shape, np.nan, dtype=np.float64)
    pixel_var = np.full(data.shape, np.nan, dtype=np.float64)
    bg_valid = around[:, valid]
    med = np.nanmedian(bg_valid, axis=0)
    mad = MAD_TO_SIGMA * np.nanmedian(np.abs(bg_valid - med[None, :]), axis=0)
    patch[valid] = data[valid] - med
    positive = mad[mad > 0]
    if positive.size == 0:
        return None
    pixel_var[valid] = np.maximum(mad * mad, variance_floor * float(np.median(positive * positive)))
    return patch, pixel_var


def gls_track_amplitudes(
    a: np.ndarray,
    t: np.ndarray,
    path: np.ndarray,
    kernel_grid: np.ndarray,
    *,
    t_min_days: float = 1.5,
    t_max_days: float = 5.0,
    exclusion_radius_px: float = 3.0,
    allow_partial: bool = True,
    variance_floor: float = VARIANCE_FLOOR,
    min_side_samples: int = MIN_SIDE_SAMPLES,
) -> tuple[np.ndarray, np.ndarray]:
    """Measure the per-bin GLS amplitude and its variance along a detector path; NaN marks a bin without support.

    Each bin's kernel is the ePSF grid sampled at the bin's subpixel position and scaled to sum to one, so the
    amplitude is a flux in the cube's unit and amplitudes of different sectors share that unit.
    """
    if a.ndim != 3 or len(t) != a.shape[0] or path.shape != (len(t), 2):
        raise ValueError("inconsistent cube, time, or path geometry")
    if not (np.isfinite(t).all() and np.all(np.diff(t) > 0)):
        raise ValueError("bin times must be finite and strictly increasing; the Walsh order is the time order")
    if not np.isfinite(path).all():
        raise ValueError("path must be finite")
    if kernel_grid.shape != (EPSF_GRID_SIZE, EPSF_GRID_SIZE) or not np.isfinite(kernel_grid).all():
        raise ValueError("kernel_grid must be a finite 23x23 ePSF grid")

    amps = np.full(len(t), np.nan, dtype=np.float64)
    variances = np.full(len(t), np.nan, dtype=np.float64)

    for index, (u, v) in enumerate(path):
        i, j = round(float(u)), round(float(v))
        if not (APERTURE_HALF <= i < a.shape[2] - APERTURE_HALF and APERTURE_HALF <= j < a.shape[1] - APERTURE_HALF):
            continue
        cleaned = gls_matched_patch(
            a,
            t,
            index,
            path,
            i,
            j,
            t_min_days=t_min_days,
            t_max_days=t_max_days,
            exclusion_radius_px=exclusion_radius_px,
            allow_partial=allow_partial,
            variance_floor=variance_floor,
            min_side_samples=min_side_samples,
        )
        if cleaned is None:
            continue
        patch, pixel_var = cleaned
        kernel = sample_epsf_patch(kernel_grid, float(u), float(v), i, j)
        # The sampled response sums to one, so the amplitude is the source's flux inside the 11x11 footprint in the
        # cube's unit, whatever the normalization of the ePSF grid.
        response = float(kernel.sum())
        if not response > 0:
            continue
        fit = gls_patch_amplitude(kernel / response, patch, pixel_var)
        if fit is not None:
            amps[index] = fit.amplitude
            variances[index] = fit.variance
    return amps, variances


def gls_track_stack(
    a: np.ndarray,
    t: np.ndarray,
    path: np.ndarray,
    kernel_grid: np.ndarray,
    *,
    t_min_days: float = 1.5,
    t_max_days: float = 5.0,
    exclusion_radius_px: float = 3.0,
    allow_partial: bool = True,
    variance_floor: float = VARIANCE_FLOOR,
    min_side_samples: int = MIN_SIDE_SAMPLES,
) -> SectorStackResult:
    """Measure per-bin GLS amplitudes along a detector path and apply IVW + Walsh calibration."""
    amps, variances = gls_track_amplitudes(
        a,
        t,
        path,
        kernel_grid,
        t_min_days=t_min_days,
        t_max_days=t_max_days,
        exclusion_radius_px=exclusion_radius_px,
        allow_partial=allow_partial,
        variance_floor=variance_floor,
        min_side_samples=min_side_samples,
    )
    ivw = ivw_matched_amplitude(amps, variances)
    walsh = walsh_hadamard_null_calibration(amps, variances)
    return SectorStackResult(amplitudes=amps, variances=variances, ivw=ivw, walsh=walsh)


def multisector_ivw_combine(sectors: Sequence[SectorStackResult]) -> MultiSectorResult:
    """Combine multiple sectors coherently via inverse-variance weighting and Walsh calibration.

    The caller passes distinct sectors in time order: the Walsh statistic reads bin order, and a sector result
    carries no times to check it against. The same result passed twice is refused.
    """
    if not sectors:
        raise ValueError("sectors must be nonempty")
    if len({id(s) for s in sectors}) != len(sectors):
        raise ValueError("a sector result repeats")
    all_amps = np.concatenate([s.amplitudes for s in sectors])
    all_vars = np.concatenate([s.variances for s in sectors])
    ivw = ivw_matched_amplitude(all_amps, all_vars)
    walsh = walsh_hadamard_null_calibration(all_amps, all_vars)
    return MultiSectorResult(
        n_sectors=len(sectors),
        total_bins=ivw.n_valid,
        ivw=ivw,
        walsh=walsh,
    )


def _weighted_median(values: np.ndarray, weights: np.ndarray) -> float:
    order = np.argsort(values, kind="stable")
    cumulative = np.cumsum(weights[order])
    return float(values[order][np.searchsorted(cumulative, 0.5 * cumulative[-1])])


def _huber_breakpoint(a: np.ndarray, v: np.ndarray, sd: np.ndarray, scale: float, c: float) -> float | None:
    # The clipped score starts at sum(c / sd). Between clipping boundaries
    # its slope is minus the sum of the active inverse variances divided by scale.
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        limits = c * sd * scale
        edges = np.r_[a - limits, a + limits]
        order = np.argsort(edges, kind="stable")
        ordered = edges[order]
        weights = 1.0 / v
        derivative = np.cumsum(np.r_[weights, -weights][order])[:-1] / scale
        lost = np.cumsum(np.maximum(derivative, 0.0) * np.diff(ordered))
        target = float(np.sum(c / sd))
    if not math.isfinite(target) or not np.isfinite(lost).all():
        return None
    crossing = int(np.searchsorted(lost, target))
    if crossing == len(lost) or derivative[crossing] <= 0:
        return None
    preceding = float(lost[crossing - 1]) if crossing else 0.0
    root = float(ordered[crossing] + (target - preceding) / derivative[crossing])
    if not math.isfinite(root) or not ordered[crossing] <= root <= ordered[crossing + 1]:
        return None
    score = float(np.sum(np.clip((a - root) / (sd * scale), -c, c) / sd))
    if not math.isfinite(score) or abs(score) > 512 * np.finfo(np.float64).eps * target:
        return None
    return root


def huber_track_amplitude(
    amplitudes: np.ndarray,
    variances: np.ndarray,
    *,
    c: float = HUBER_C,
    max_iter: int = 200,
    tol: float = 1e-12,
    solver: Literal["irls", "breakpoints"] = "irls",
) -> IVWResult:
    """Huber M-estimate of a track's constant amplitude from per-bin amplitudes and formal variances.

    The estimate mu solves sum_t psi(z_t / s) / sqrt(v_t) = 0 with z_t = (a_t - mu) / sqrt(v_t) and
    psi(x) = clip(x, -c, c), by iteratively reweighted least squares from the inverse-variance weighted median. The
    scale s is 1.4826 times the median absolute z about that start and stays fixed, so the iteration solves a convex
    problem. The standard error is the sandwich s * sqrt(sum psi^2 / v) / sum(psi' / v). For Gaussian bins with
    formal variances, mu tends to the inverse-variance mean with about 1.05 times its variance; a bin far outside
    the bulk enters with weight c / |z / s| in place of 1.
    """
    a = np.asarray(amplitudes, dtype=np.float64)
    v = np.asarray(variances, dtype=np.float64)
    if a.ndim != 1 or a.shape != v.shape:
        raise ValueError("amplitudes and variances must be one-dimensional arrays of equal length")
    if not (math.isfinite(c) and c > 0):
        raise ValueError("the Huber constant must be finite and positive")
    ok = np.isfinite(a) & np.isfinite(v) & (v > 0)
    n = int(ok.sum())
    if n < 3:
        raise ValueError("a robust amplitude needs at least three bins with finite positive variance")
    a, v = a[ok], v[ok]
    sd = np.sqrt(v)
    mu = _weighted_median(a, 1.0 / v)
    scale = MAD_TO_SIGMA * float(np.median(np.abs((a - mu) / sd)))
    if not (math.isfinite(scale) and scale > 0):
        raise ValueError("the normalized residuals have no spread to scale the Huber function")
    if solver not in ("irls", "breakpoints"):
        raise ValueError("unknown Huber solver")
    iterations = range(max_iter)
    if not iterations:
        raise RuntimeError("the Huber iteration did not converge")
    residual_scale = sd * scale
    root = _huber_breakpoint(a, v, sd, scale, c) if solver == "breakpoints" else None
    if root is None:
        step_floor = tol * scale * float(np.min(sd))
        smallest_normal = np.finfo(np.float64).tiny
        for _ in iterations:
            x = np.abs(a - mu) / residual_scale
            weight = np.minimum(1.0, c / np.maximum(x, smallest_normal)) / v
            updated = float(np.sum(weight * a) / np.sum(weight))
            converged = abs(updated - mu) <= step_floor
            mu = updated
            if converged:
                break
        else:
            raise RuntimeError("the Huber iteration did not converge")
    else:
        mu = root
    x = (a - mu) / residual_scale
    psi = np.clip(x, -c, c)
    slope = float(np.sum((np.abs(x) < c) / v))
    if not slope > 0:
        raise ValueError("every bin lies outside the Huber core; the standard error is undefined")
    standard_error = scale * math.sqrt(float(np.sum(psi**2 / v))) / slope
    return IVWResult(amplitude=mu, standard_error=standard_error, snr=mu / standard_error, n_valid=n)
