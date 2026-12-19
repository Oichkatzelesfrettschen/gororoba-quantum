"""2D angle-dependent TESS self-exclusion geometry, Gauss-Markov GLS patch photometry,
and multi-sector inverse-variance Walsh-Hadamard track stacking.

Builds on `tess.path_photometry` (matched exclusion tubes), `tess.dyadic_calibration`
(IVW + Gray-decoded Walsh-Hadamard temporal null calibration), and the measured TNO-2
and ED138 support-geometry tables in `docs/evidence/tess-tglc-star-model/`.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import map_coordinates

from tess.dyadic_calibration import (
    MAD_TO_SIGMA,
    IVWResult,
    WalshCalibrationResult,
    ivw_matched_amplitude,
    walsh_hadamard_null_calibration,
)


@dataclass(frozen=True)
class SelfExclusionBand2D:
    """Exact 2D lattice self-exclusion geometry on a square patch [-w, w]^2."""

    rate_px_per_day: float
    angle_deg: float
    t_min_days: float
    t_max_days: float
    exclusion_radius_px: float
    patch_half_width_px: int
    corner_reach_px: float
    blanked_pixels: int
    kills_complete_support: bool
    min_t_max_to_clear_days: float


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


def self_exclusion_band_2d(
    rate_px_per_day: float,
    angle_deg: float,
    *,
    t_min_days: float = 1.5,
    t_max_days: float = 3.0,
    exclusion_radius_px: float = 3.0,
    patch_half_width_px: int = 5,
) -> SelfExclusionBand2D:
    """Evaluate exact 2D integer-lattice self-exclusion on [-w, w]^2 at track angle `angle_deg`.

    A pixel `(dx, dy)` in `[-w, w]^2` with along-track coordinate `d = dx*cos(theta) + dy*sin(theta)`
    and cross-track coordinate `c = -dx*sin(theta) + dy*cos(theta)` is masked in every forward
    background bin `dt in [t_min, t_max]` iff `max((d - r*t_min)^2, (d - r*t_max)^2) + c^2 <= R^2`.
    Diagonal tracks (`|theta| ~ 45 deg`) extend the patch corner reach from `w` to `w * sqrt(2)`,
    explaining complete-support collapse on diagonal tracks such as ED138 sector 104 (`-38.3 deg`).
    """
    if not (math.isfinite(rate_px_per_day) and rate_px_per_day > 0):
        raise ValueError("rate_px_per_day must be finite and positive")
    if not math.isfinite(angle_deg):
        raise ValueError("angle_deg must be finite")
    if not (math.isfinite(t_min_days) and math.isfinite(t_max_days) and 0 < t_min_days < t_max_days):
        raise ValueError("require 0 < t_min_days < t_max_days")
    if not (math.isfinite(exclusion_radius_px) and exclusion_radius_px > 0):
        raise ValueError("exclusion_radius_px must be finite and positive")
    if type(patch_half_width_px) is not int or patch_half_width_px < 0:
        raise ValueError("patch_half_width_px must be a nonnegative integer")

    rad = math.radians(angle_deg)
    cos_t = math.cos(rad)
    sin_t = math.sin(rad)
    grid = np.arange(-patch_half_width_px, patch_half_width_px + 1, dtype=np.float64)
    yy, xx = np.meshgrid(grid, grid, indexing="ij")
    d = xx * cos_t + yy * sin_t
    c2 = (-xx * sin_t + yy * cos_t) ** 2
    r2 = exclusion_radius_px**2

    # Forward lag side [t_min, t_max]: pixel is blanked iff both endpoints lie in the disk.
    in_min = (d - rate_px_per_day * t_min_days) ** 2 + c2 <= r2
    in_max = (d - rate_px_per_day * t_max_days) ** 2 + c2 <= r2
    blanked = in_min & in_max
    blanked_count = int(np.sum(blanked))

    # Minimum t_max needed so NO pixel in [-w, w]^2 satisfies in_min & in_max:
    # For each pixel already inside the t_min disk, it clears once d + sqrt(R^2 - c^2) < r * t_max.
    if np.any(in_min):
        clear_d = d[in_min] + np.sqrt(np.maximum(0.0, r2 - c2[in_min]))
        min_t_max = float(np.max(clear_d) / rate_px_per_day)
    else:
        min_t_max = float(t_min_days)

    corner_reach = float(patch_half_width_px * (abs(cos_t) + abs(sin_t)))
    return SelfExclusionBand2D(
        rate_px_per_day=float(rate_px_per_day),
        angle_deg=float(angle_deg),
        t_min_days=float(t_min_days),
        t_max_days=float(t_max_days),
        exclusion_radius_px=float(exclusion_radius_px),
        patch_half_width_px=patch_half_width_px,
        corner_reach_px=corner_reach,
        blanked_pixels=blanked_count,
        kills_complete_support=blanked_count > 0,
        min_t_max_to_clear_days=min_t_max,
    )


def gls_patch_amplitude(
    kernel: np.ndarray,
    patch: np.ndarray,
    pixel_variance: np.ndarray,
    *,
    min_pixels: int = 60,
    min_energy_fraction: float = 0.5,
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
    variance_floor: float = 1e-12,
) -> tuple[np.ndarray, np.ndarray] | None:
    """Subtract a local temporal median and estimate per-pixel robust temporal variance.

    Widening `t_max_days` from 3.0 to 5.0 clears the 2D self-exclusion band for TNO-2
    and ED138 speeds while providing enough background samples per pixel to estimate
    robust temporal variance `(1.4826 * MAD)^2` for GLS down-weighting of crowding residuals.
    """
    dtimes = t - t[index]
    use = (np.abs(dtimes) >= t_min_days) & (np.abs(dtimes) <= t_max_days)
    left = dtimes[use] < 0
    if not left.any() or left.all():
        return None

    yy, xx = np.indices((11, 11))
    positions = path[use]
    around = np.array(a[use, j - 5 : j + 6, i - 5 : i + 6], dtype=np.float64, copy=True)
    r2 = exclusion_radius_px**2
    blank = (xx + i - 5 - positions[:, 0, None, None]) ** 2 + (yy + j - 5 - positions[:, 1, None, None]) ** 2 <= r2
    around[blank] = np.nan

    data = np.asarray(a[index, j - 5 : j + 6, i - 5 : i + 6], dtype=np.float64)
    valid = np.isfinite(data) & np.isfinite(around[left]).any(0) & np.isfinite(around[~left]).any(0)
    if not valid.all() and (not allow_partial or int(np.sum(valid)) < 60):
        return None

    patch = np.full(data.shape, np.nan, dtype=np.float64)
    pixel_var = np.full(data.shape, np.nan, dtype=np.float64)
    bg_valid = around[:, valid]
    med = np.nanmedian(bg_valid, axis=0)
    mad = MAD_TO_SIGMA * np.nanmedian(np.abs(bg_valid - med[None, :]), axis=0)
    patch[valid] = data[valid] - med
    pixel_var[valid] = np.maximum(mad * mad, variance_floor)
    return patch, pixel_var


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
    variance_floor: float = 1e-12,
) -> SectorStackResult:
    """Measure per-bin GLS amplitudes along a detector path and apply IVW + Walsh calibration."""
    if a.ndim != 3 or len(t) != a.shape[0] or path.shape != (len(t), 2):
        raise ValueError("inconsistent cube, time, or path geometry")
    if kernel_grid.shape != (23, 23) or not np.isfinite(kernel_grid).all():
        raise ValueError("kernel_grid must be a finite 23x23 ePSF grid")

    amps = np.full(len(t), np.nan, dtype=np.float64)
    variances = np.full(len(t), np.nan, dtype=np.float64)
    yy, xx = np.indices((11, 11))

    for index, (u, v) in enumerate(path):
        i, j = round(float(u)), round(float(v))
        if not (5 <= i < a.shape[2] - 5 and 5 <= j < a.shape[1] - 5):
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
        )
        if cleaned is None:
            continue
        patch, pixel_var = cleaned
        kernel = map_coordinates(kernel_grid, [11 + 2 * (yy + j - 5 - v), 11 + 2 * (xx + i - 5 - u)], order=1)
        fit = gls_patch_amplitude(kernel, patch, pixel_var)
        if fit is not None:
            amps[index] = fit.amplitude
            variances[index] = fit.variance

    ivw = ivw_matched_amplitude(amps, variances)
    walsh = walsh_hadamard_null_calibration(amps, variances)
    return SectorStackResult(amplitudes=amps, variances=variances, ivw=ivw, walsh=walsh)


def multisector_ivw_combine(sectors: Sequence[SectorStackResult]) -> MultiSectorResult:
    """Combine multiple sectors coherently via inverse-variance weighting and Walsh calibration."""
    if not sectors:
        raise ValueError("sectors must be nonempty")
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
