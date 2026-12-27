"""TESS self-exclusion geometry and Walsh-Hadamard sign-flip diagnostics for track photometry.

Every quantity here is deterministic and seed-free. `self_exclusion_band` gives the along-track band that
`path_photometry.matched_patch` blanks in every one-sided background bin; `walsh_hadamard_null_calibration`
compares a track's inverse-variance sum with its own orthogonal sign flips, a variance diagnostic that calibrates
no bias (see its docstring).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .primitives import MAD_TO_SIGMA


@dataclass(frozen=True)
class SelfExclusionBand:
    """Closed-form along-track self-exclusion geometry for `matched_patch`."""

    rate_px_per_day: float
    t_min_days: float
    t_max_days: float
    exclusion_radius_px: float
    patch_half_width_px: int
    track_angle_deg: float
    blanked_pixels: int
    critical_rate_px_per_day: float
    band_low_px: float
    band_high_px: float
    band_nonempty: bool
    kills_complete_support: bool
    min_t_max_to_clear_days: float


@dataclass(frozen=True)
class IVWResult:
    """Inverse-variance weighted matched amplitude summary."""

    amplitude: float
    standard_error: float
    snr: float
    n_valid: int


@dataclass(frozen=True)
class WalshCalibrationResult:
    """Exact 2^n Walsh-Hadamard orthogonal temporal sign-control calibration."""

    dyadic_length: int
    dc_sum: float
    ivw_amplitude: float
    full_mad: float
    high_sequency_mad: float
    snr_full: float
    snr_high_sequency: float
    drift_ratio: float


def _patch_offsets(theta, radius, half_width):
    """Along-track offsets on both background sides and cross-track squared offsets of the patch pixels."""
    grid = np.arange(-half_width, half_width + 1, dtype=np.float64)
    dy, dx = np.meshgrid(grid, grid, indexing="ij")
    along = (dx * math.cos(theta) + dy * math.sin(theta)).ravel()
    cross2 = ((-dx * math.sin(theta) + dy * math.cos(theta)) ** 2).ravel()
    # Side -1 mirrors the lag, which mirrors the along-track offset.
    return np.stack([along, -along]), np.broadcast_to(cross2, (2, cross2.size)), radius**2


def _blanked(rate, t_min, t_max, offsets):
    """Pixels blanked at every lag of one background side, any side, as a boolean per pixel."""
    along, cross2, r2 = offsets
    # The squared distance to the displaced disk centre is convex in the lag,
    # so blanking at both window ends blanks every lag between them.
    ends = np.maximum((along - rate * t_min) ** 2, (along - rate * t_max) ** 2) + cross2
    return np.any(ends <= r2, axis=0)


def self_exclusion_band(
    rate_px_per_day: float,
    *,
    t_min_days: float = 1.5,
    t_max_days: float = 3.0,
    exclusion_radius_px: float = 3.0,
    patch_half_width_px: int = 5,
    track_angle_deg: float = 0.0,
) -> SelfExclusionBand:
    """Compute the self-exclusion geometry of `path_photometry.matched_patch` for a track.

    A patch pixel loses one background side when the exclusion disk of radius R, centred on the moving object
    displaced by r * dt along the track, covers it at every lag dt in [t_min, t_max]; the complete patch then fails.
    `blanked_pixels` counts such pixels of the (2w + 1)^2 square exactly, from their along- and cross-track
    offsets at the track angle. The on-axis band [r * t_max - R, r * t_min + R] (`band_low_px`, `band_high_px`)
    is nonempty whenever r <= 2R / (t_max - t_min). `min_t_max_to_clear_days` is the infimum of the t_max values
    that clear every pixel (each t_max strictly above it clears; the blanked set shrinks as t_max grows), never below
    t_min. Sampled lags that include both window ends blank the same pixels as the continuous window (the squared
    distance is convex in the lag), and sampled lags that miss an end blank at least as many. The predicate places
    the object on a pixel centre: `kills_complete_support` False means the pixel-centred bin keeps its complete patch,
    while bins at other sub-pixel phases can still lose it.
    """
    if not (math.isfinite(rate_px_per_day) and rate_px_per_day > 0):
        raise ValueError("rate_px_per_day must be finite and positive")
    if not (math.isfinite(t_min_days) and math.isfinite(t_max_days) and 0 < t_min_days < t_max_days):
        raise ValueError("require 0 < t_min_days < t_max_days")
    if not (math.isfinite(exclusion_radius_px) and exclusion_radius_px > 0):
        raise ValueError("exclusion_radius_px must be finite and positive")
    if type(patch_half_width_px) is not int or patch_half_width_px < 0:
        raise ValueError("patch_half_width_px must be a nonnegative integer")
    if not math.isfinite(track_angle_deg):
        raise ValueError("track_angle_deg must be finite")
    offsets = _patch_offsets(math.radians(track_angle_deg), exclusion_radius_px, patch_half_width_px)
    count = int(np.sum(_blanked(rate_px_per_day, t_min_days, t_max_days, offsets)))
    # A pixel inside the disk at t_min stays inside until r * t_max passes along + sqrt(R^2 - cross^2),
    # so the largest such crossing over the pixels and sides is the infimum.
    along, cross2, r2 = offsets
    inside = (along - rate_px_per_day * t_min_days) ** 2 + cross2 <= r2
    exits = (along[inside] + np.sqrt(np.maximum(0.0, r2 - cross2[inside]))) / rate_px_per_day
    threshold = max(t_min_days, float(np.max(exits))) if exits.size else t_min_days
    return SelfExclusionBand(
        rate_px_per_day=float(rate_px_per_day),
        t_min_days=float(t_min_days),
        t_max_days=float(t_max_days),
        exclusion_radius_px=float(exclusion_radius_px),
        patch_half_width_px=patch_half_width_px,
        track_angle_deg=float(track_angle_deg),
        blanked_pixels=count,
        critical_rate_px_per_day=float(2.0 * exclusion_radius_px / (t_max_days - t_min_days)),
        band_low_px=float(rate_px_per_day * t_max_days - exclusion_radius_px),
        band_high_px=float(rate_px_per_day * t_min_days + exclusion_radius_px),
        band_nonempty=bool(rate_px_per_day * (t_max_days - t_min_days) <= 2.0 * exclusion_radius_px),
        kills_complete_support=count > 0,
        min_t_max_to_clear_days=float(threshold),
    )


def ivw_matched_amplitude(amplitudes: np.ndarray, variances: np.ndarray) -> IVWResult:
    """Compute the inverse-variance weighted amplitude, standard error, and S/N."""
    amps = np.asarray(amplitudes, dtype=np.float64)
    var = np.asarray(variances, dtype=np.float64)
    if amps.ndim != 1 or var.shape != amps.shape:
        raise ValueError("amplitudes and variances must be 1D arrays of equal length")
    valid = np.isfinite(amps) & np.isfinite(var) & (var > 0)
    n_valid = int(np.sum(valid))
    if n_valid == 0:
        raise ValueError("no valid bins with finite amplitude and positive variance")
    weights = 1.0 / var[valid]
    weight_sum = float(np.sum(weights))
    amp_hat = float(np.sum(weights * amps[valid]) / weight_sum)
    se = 1.0 / math.sqrt(weight_sum)
    return IVWResult(
        amplitude=amp_hat,
        standard_error=se,
        snr=amp_hat / se,
        n_valid=n_valid,
    )


def fwht_1d(values: np.ndarray) -> np.ndarray:
    """Unnormalized 1D fast Walsh-Hadamard transform on a power-of-two array."""
    arr = np.asarray(values, dtype=np.float64)
    if arr.ndim != 1 or arr.size == 0 or (arr.size & (arr.size - 1)) != 0:
        raise ValueError("fwht_1d requires a nonempty 1D power-of-two array")
    out = arr.copy()
    half = 1
    while half < out.size:
        blocks = out.reshape(-1, 2 * half)
        left = blocks[:, :half].copy()
        right = blocks[:, half:].copy()
        blocks[:, :half] = left + right
        blocks[:, half:] = left - right
        half <<= 1
    return out


def _walsh_sequencies(length: int) -> np.ndarray:
    """Return the exact sequency (sign-change count) of each natural-order Hadamard index."""
    bits = length.bit_length() - 1
    seq = np.empty(length, dtype=np.int64)
    for k in range(length):
        # Bit-reverse k across `bits` bits to obtain Paley index, then Gray-decode to sequency.
        rev = 0
        tmp = k
        for _ in range(bits):
            rev = (rev << 1) | (tmp & 1)
            tmp >>= 1
        g = rev
        shift = 1
        while shift < bits:
            g ^= g >> shift
            shift <<= 1
        seq[k] = g
    return seq


@lru_cache(maxsize=9, typed=True)
def _cached_walsh_sequencies(length: int) -> np.ndarray:
    return np.frombuffer(_walsh_sequencies(length).tobytes(), dtype=np.int64)


def walsh_hadamard_null_calibration(
    amplitudes: np.ndarray,
    variances: np.ndarray,
) -> WalshCalibrationResult:
    """Calibrate a target track's IVW sum against its own 2^n Walsh-Hadamard sign flips.

    Valid bins are zero-padded to the next power of two (at least 16) in bin order, so `W[0]` equals the IVW
    numerator `sum(w_i * a_i)` and `W[1:]` are the Hadamard sign flips of the padded sequence. Each control has the
    variance of `W[0]` for independent bins; restricted to the valid span the flips are orthogonal only when the valid
    count is a power of two. Invalid bins are dropped, so sequency counts sign changes over bin order, and a time
    gap is compressed. High-sequency modes (`sequency >= N // 2`) are read as the drift-free scatter and
    low-sequency modes (`1 <= sequency < N // 2`) as the drift-carrying one.

    Scope: the controls measure the scatter of an unbiased sum of independent bins. A constant residual b along the
    track (crowding or star-subtraction bias) enters `W[0]` as b * sum(w) and, under uniform weights, cancels in
    every control, so it reads as signal; background bins shared between neighbouring time bins correlate the
    amplitudes, which the high-sequency controls under-weight. A detection claim therefore also needs spatial offset
    and time-reversed track controls (`paired.paired_contrast`). Unequal weights and zero padding leak a constant
    signal into the controls, which inflates their scatter.
    """
    amps = np.asarray(amplitudes, dtype=np.float64)
    var = np.asarray(variances, dtype=np.float64)
    if amps.ndim != 1 or var.shape != amps.shape:
        raise ValueError("amplitudes and variances must be 1D arrays of equal length")
    valid = np.isfinite(amps) & np.isfinite(var) & (var > 0)
    n_valid = int(np.sum(valid))
    if n_valid < 16:
        raise ValueError("walsh_hadamard_null_calibration requires at least 16 valid bins")

    weights = 1.0 / var[valid]
    weighted = weights * amps[valid]
    weight_sum = float(np.sum(weights))
    dyadic_len = 1 << (n_valid - 1).bit_length()
    padded = np.zeros(dyadic_len, dtype=np.float64)
    padded[:n_valid] = weighted

    spectrum = fwht_1d(padded)
    # Retain the common 16 to 4096 bin lengths, whose arrays total less than 64 KiB.
    sequencies = _cached_walsh_sequencies(dyadic_len) if dyadic_len <= 4096 else _walsh_sequencies(dyadic_len)
    dc_sum = float(spectrum[0])
    ctrl_all = spectrum[1:]
    ctrl_high = spectrum[sequencies >= dyadic_len // 2]
    ctrl_low = spectrum[(sequencies >= 1) & (sequencies < dyadic_len // 2)]

    full_mad = float(MAD_TO_SIGMA * np.median(np.abs(ctrl_all - np.median(ctrl_all))))
    high_mad = float(MAD_TO_SIGMA * np.median(np.abs(ctrl_high - np.median(ctrl_high))))
    low_mad = float(MAD_TO_SIGMA * np.median(np.abs(ctrl_low - np.median(ctrl_low))))
    if not (full_mad > 0 and high_mad > 0 and math.isfinite(low_mad)):
        raise ValueError("degenerate Walsh-Hadamard control distribution")

    return WalshCalibrationResult(
        dyadic_length=dyadic_len,
        dc_sum=dc_sum,
        ivw_amplitude=dc_sum / weight_sum,
        full_mad=full_mad,
        high_sequency_mad=high_mad,
        snr_full=dc_sum / full_mad,
        snr_high_sequency=dc_sum / high_mad,
        drift_ratio=low_mad / high_mad,
    )
