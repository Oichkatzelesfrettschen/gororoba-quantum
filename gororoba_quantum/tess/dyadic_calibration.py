"""Closed-form TESS self-exclusion geometry, Walsh-Hadamard temporal null calibration,
and exact 2^n-dimensional Cayley-Dickson bentness and associator scaling laws.

Every quantity here is deterministic and seed-free. The module connects:
- TESS moving-object forced photometry (`path_photometry.matched_patch`),
- exact 2^n Walsh-Hadamard temporal sign controls on target-track bin weights, and
- exact closed-form Cayley-Dickson invariants for `coherent_cd_sign.associator_return`
  and `cd_kernel` twisted-dyadic schedules across arbitrary dimensions 2^n.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from cd_core import cd_sign

MAD_TO_SIGMA = 1.4826


@dataclass(frozen=True)
class SelfExclusionBand:
    """Closed-form along-track self-exclusion geometry for `matched_patch`."""

    rate_px_per_day: float
    t_min_days: float
    t_max_days: float
    exclusion_radius_px: float
    patch_half_width_px: int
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


@dataclass(frozen=True)
class CDAlgebraProfile:
    """Exact rational structural invariants of the 2^bits Cayley-Dickson algebra."""

    bits: int
    dim: int
    linear_twist_mismatches: int
    cariow_row_twist_mismatches: int
    cariow_multiplications: int
    associator_mean: Fraction
    associator_fraction: Fraction
    return_probability: Fraction
    uniform_floor: Fraction
    visibility_ratio: Fraction


def self_exclusion_band(
    rate_px_per_day: float,
    *,
    t_min_days: float = 1.5,
    t_max_days: float = 3.0,
    exclusion_radius_px: float = 3.0,
    patch_half_width_px: int = 5,
) -> SelfExclusionBand:
    """Compute the along-track pixel band masked in every one-sided background bin.

    In `path_photometry.matched_patch`, a pixel at along-track offset `d` (cross-track 0)
    lies inside the exclusion disk of radius `R` at every lag `dt` in `[t_min, t_max]`
    whenever `r * t_max - R <= d <= r * t_min + R`. That interval is nonempty whenever
    `r <= 2 * R / (t_max - t_min)`, and kills complete support when it intersects
    `[-patch_half_width_px, patch_half_width_px]`.
    """
    if not (math.isfinite(rate_px_per_day) and rate_px_per_day > 0):
        raise ValueError("rate_px_per_day must be finite and positive")
    if not (math.isfinite(t_min_days) and math.isfinite(t_max_days) and 0 < t_min_days < t_max_days):
        raise ValueError("require 0 < t_min_days < t_max_days")
    if not (math.isfinite(exclusion_radius_px) and exclusion_radius_px > 0):
        raise ValueError("exclusion_radius_px must be finite and positive")
    if type(patch_half_width_px) is not int or patch_half_width_px < 0:
        raise ValueError("patch_half_width_px must be a nonnegative integer")

    r_crit = 2.0 * exclusion_radius_px / (t_max_days - t_min_days)
    band_low = rate_px_per_day * t_max_days - exclusion_radius_px
    band_high = rate_px_per_day * t_min_days + exclusion_radius_px
    band_nonempty = band_low <= band_high
    kills_complete = band_nonempty and not (band_high < -patch_half_width_px or band_low > patch_half_width_px)
    # Clearing complete support requires either band_low > band_high (t_max > t_min + 2R/r)
    # or band_low > patch_half_width_px (t_max > (patch_half_width_px + R)/r).
    t_max_empty = t_min_days + 2.0 * exclusion_radius_px / rate_px_per_day
    t_max_outside = (patch_half_width_px + exclusion_radius_px) / rate_px_per_day
    min_t_max = min(t_max_empty, t_max_outside)
    return SelfExclusionBand(
        rate_px_per_day=float(rate_px_per_day),
        t_min_days=float(t_min_days),
        t_max_days=float(t_max_days),
        exclusion_radius_px=float(exclusion_radius_px),
        patch_half_width_px=patch_half_width_px,
        critical_rate_px_per_day=float(r_crit),
        band_low_px=float(band_low),
        band_high_px=float(band_high),
        band_nonempty=bool(band_nonempty),
        kills_complete_support=bool(kills_complete),
        min_t_max_to_clear_days=float(min_t_max),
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


def walsh_hadamard_null_calibration(
    amplitudes: np.ndarray,
    variances: np.ndarray,
) -> WalshCalibrationResult:
    """Calibrate a target track's IVW sum against its own 2^n Walsh-Hadamard sign flips.

    Valid bins are zero-padded to the next power of two (at least 16) in time order so that
    `W[0]` equals the exact IVW numerator `sum(w_i * a_i)` and `W[1:]` spans orthogonal
    dyadic sign flips on the same target-track variance profile. Modes are partitioned by
    exact Walsh sequency (zero-crossing count): high-sequency modes (`sequency >= N // 2`)
    suppress low-frequency scattered-light drift while low-sequency modes
    (`1 <= sequency < N // 2`) capture it.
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
    sequencies = _walsh_sequencies(dyadic_len)
    dc_sum = float(spectrum[0])
    ctrl_all = spectrum[1:]
    ctrl_high = spectrum[sequencies >= dyadic_len // 2]
    ctrl_low = spectrum[(sequencies >= 1) & (sequencies < dyadic_len // 2)]

    full_mad = float(MAD_TO_SIGMA * np.median(np.abs(ctrl_all - np.median(ctrl_all))))
    high_mad = float(MAD_TO_SIGMA * np.median(np.abs(ctrl_high - np.median(ctrl_high))))
    low_mad = float(MAD_TO_SIGMA * np.median(np.abs(ctrl_low - np.median(ctrl_low))))
    if not (full_mad > 0 and high_mad > 0):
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


def cd_sign_bent_and_associator_profile(bits: int) -> CDAlgebraProfile:
    """Return exact closed-form Cayley-Dickson invariants at dimension 2**bits (bits >= 2).

    - Bentness of `S_n[k, p] = s(p, k ^ p)` fixes every linear triple-twist mismatch count
      at `D * (D - 1) // 2`.
    - Row sums `(2 - D)` for `k = 0` and `+2` for `k != 0` fix the optimal row-only twist
      (Cariow schedule) at `(D^2 - 3D + 4) // 2` mismatches and `(D^2 - D + 4) // 2`
      general multiplications.
    - The mean basis associator sign is `(7 * 2^(n-2) - 3) / 2^(3n-4)`, whose square is
      the exact all-zero return probability of `coherent_cd_sign.associator_return(bits)`.
    """
    if type(bits) is not int or bits < 2:
        raise ValueError("bits must be an integer >= 2")
    dim = 1 << bits
    linear_mismatches = (dim * (dim - 1)) // 2
    cariow_mismatches = (dim * dim - 3 * dim + 4) // 2
    cariow_muls = dim + cariow_mismatches
    assoc_mean = Fraction(7 * (1 << (bits - 2)) - 3, 1 << (3 * bits - 4))
    assoc_frac = (assoc_mean + 1) / 2
    ret_prob = assoc_mean * assoc_mean
    uniform_floor = Fraction(1, 1 << (3 * bits))
    return CDAlgebraProfile(
        bits=bits,
        dim=dim,
        linear_twist_mismatches=linear_mismatches,
        cariow_row_twist_mismatches=cariow_mismatches,
        cariow_multiplications=cariow_muls,
        associator_mean=assoc_mean,
        associator_fraction=assoc_frac,
        return_probability=ret_prob,
        uniform_floor=uniform_floor,
        visibility_ratio=ret_prob / uniform_floor,
    )


def cd_sign_table_2d_walsh_spectrum(bits: int) -> tuple[np.ndarray, int]:
    """Compute the 2D Walsh-Hadamard transform and row-sum L1 norm of S_n[k, p] = s(p, k^p)."""
    if type(bits) is not int or not (1 <= bits <= 8):
        raise ValueError("bits must be an integer in 1..8 for dense 2D spectrum verification")
    dim = 1 << bits
    table = np.empty((dim, dim), dtype=np.float64)
    for k in range(dim):
        for p in range(dim):
            table[k, p] = float(cd_sign(dim, p, k ^ p))
    row_l1 = int(round(float(np.sum(np.abs(np.sum(table, axis=1))))))
    w2 = np.apply_along_axis(fwht_1d, 1, np.apply_along_axis(fwht_1d, 0, table))
    return w2, row_l1
