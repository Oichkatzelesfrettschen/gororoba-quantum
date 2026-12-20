"""Overcomplete dyadic octave-whitened matched filter and multichannel PVI detector.

Unifies scale-by-scale dyadic signal detection across non-stationary colored noise regimes:
- TESS/Kepler exoplanet transit and moving-object pulse detection in 1/f stellar/scattered-light
  drift (Jenkins 2002, ApJ 575, 493; doi:10.1086/341136);
- heliospheric and solar magnetic-field current-sheet / boundary detection via dyadic Partial
  Variance of Increments (PVI) in f^(-5/3) MHD turbulence (Greco et al. 2008, GRL 35, L19111;
  doi:10.1029/2008GL035454);
- localized damped-oscillation / ringdown echo detection in smooth radial or temporal drift.

Mathematical relation to `wheel_algebra.py`:
A dyadic filter with `p` vanishing moments is the closed-form Schur complement of the local
polynomial nuisance block `N = {1, t, ..., t^(p-1)}` in `[s | N]^T [s | N]`. When an octave's
robust noise scale `MAD(W_j[signal])` collapses to floating-point rounding (noiseless polynomial
drift or constant-filled gaps covering > 50% of the octave), that octave lies in the wheel
bottom (`0/0`) uninformative-noise stratum and is excluded rather than divided by rounding noise.

Because undecimated octaves are correlated under white noise and the 3-block (`p = 2`) family
is not a tight frame, octave weights `1 / ((p + 1) << j)` are heuristic support-length weights;
`dyadic_octave_matched_filter` therefore reports both `nominal_snr` (independent-octave
approximation) and `empirical_snr` (calibrated on circularly shifted null evaluations of the
combined multi-octave statistic itself).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from tess.dyadic_calibration import MAD_TO_SIGMA


@dataclass(frozen=True)
class OctaveBandSummary:
    """Per-octave dyadic whitening summary at scale tau = 2**scale_power."""

    scale_power: int
    lag_samples: int
    sigma: float
    inner_product: float
    template_energy: float
    octave_snr: float
    degenerate: bool


@dataclass(frozen=True)
class DyadicMatchedFilterResult:
    """Combined overcomplete dyadic octave-whitened matched filter result."""

    amplitude: float
    nominal_standard_error: float
    nominal_snr: float
    empirical_scale: float
    empirical_snr: float
    active_octaves: int
    octaves: tuple[OctaveBandSummary, ...]


@dataclass(frozen=True)
class MultichannelPVIResult:
    """Dyadic Partial Variance of Increments (PVI) across multichannel vector series.

    Index convention: `pvi[t]` measures the forward increment `channels[t + tau] - channels[t]`.
    For a step discontinuity between `t_jump - 1` and `t_jump` at `tau = 1` (`scale_power = 0`),
    `peak_index` equals `t_jump - 1` (the sample immediately preceding the jump).
    """

    scale_power: int
    lag_samples: int
    pvi: np.ndarray
    robust_scale: float
    peak_index: int
    peak_pvi: float
    standardized: bool


def undecimated_haar_detail(signal: np.ndarray, scale_power: int) -> np.ndarray:
    """Compute shift-invariant (a trous) dyadic Haar detail coefficients at lag 2**scale_power."""
    return undecimated_dyadic_detail(signal, scale_power, vanishing_moments=1)


def undecimated_dyadic_detail(
    signal: np.ndarray,
    scale_power: int,
    *,
    vanishing_moments: int = 2,
) -> np.ndarray:
    """Compute shift-invariant dyadic detail coefficients with 1 (Haar) or 2 (symmetric) vanishing moments.

    - `vanishing_moments=1` (Haar, `[+1, -1] / sqrt(2*tau)`): Schur complement of `{1}` on a
      `2*tau` window; annihilates constant offsets and matches step discontinuities.
    - `vanishing_moments=2` (symmetric 3-block `[-1, +2, -1] / sqrt(6*tau)`): Schur complement
      of `{1, t}` for a middle-third box on a `3*tau` window (pivot `2*tau/3`); annihilates
      constants and linear slopes identically, suppressing smooth drift by `O((omega*tau)^2)`.
    """
    arr = np.asarray(signal, dtype=np.float64)
    if arr.ndim != 1 or not np.isfinite(arr).all():
        raise ValueError("signal must be a finite 1D array")
    if type(scale_power) is not int or scale_power < 0:
        raise ValueError("scale_power must be a nonnegative integer")
    if vanishing_moments not in (1, 2):
        raise ValueError("vanishing_moments must be 1 or 2")
    tau = 1 << scale_power
    span = (vanishing_moments + 1) * tau
    if arr.size < span:
        raise ValueError(f"signal length {arr.size} is shorter than span={span}")

    csum = np.empty(arr.size + 1, dtype=np.float64)
    csum[0] = 0.0
    np.cumsum(arr, out=csum[1:])
    n_out = arr.size - span + 1
    b0 = csum[tau : tau + n_out] - csum[:n_out]
    b1 = csum[2 * tau : 2 * tau + n_out] - csum[tau : tau + n_out]
    if vanishing_moments == 1:
        return (b0 - b1) / math.sqrt(float(2 * tau))
    b2 = csum[3 * tau : 3 * tau + n_out] - csum[2 * tau : 2 * tau + n_out]
    return (2.0 * b1 - b0 - b2) / math.sqrt(float(6 * tau))


def dyadic_octave_matched_filter(
    signal: np.ndarray,
    template: np.ndarray,
    *,
    max_scale_power: int | None = None,
    vanishing_moments: int = 2,
    degenerate_rtol: float = 1.0,
) -> DyadicMatchedFilterResult:
    """Apply an overcomplete dyadic octave-whitened matched filter with combined-null calibration.

    The signal is centred on its median first; both filters annihilate constants, so the
    result is unchanged in exact arithmetic. The stored input at an offset O already carries
    rounding noise near eps * O, so a noiseless signal reads degenerate only while O stays below
    about N times its variation; past that the filter scales rounding noise.
    Octaves whose robust noise scale `1.4826 * MAD(W_j[signal])` falls at or below the
    rounding floor `degenerate_rtol * eps * N * max|signal - median(signal)|` (the wheel
    bottom `0/0` stratum: noiseless polynomial drift or constant-filled gaps) are flagged
    `degenerate=True` and excluded from the combined sum. The floor scales with the data,
    so the decision is invariant under a change of units.

    `empirical_snr` calibrates the combined multi-octave numerator against the weighted sum over
    active octaves of the circular cross-correlations of each octave's zero-padded signal and
    template details, one value per shift; it absorbs cross-octave correlation and non-tight frame
    scaling without assuming independent octaves, and it circularly shifts the detail coefficients
    rather than recomputing them on a shifted signal.
    `nominal_snr` assumes independent white octaves, which the overcomplete octaves are not, so
    its spread under the null can differ from one; `empirical_snr` is the calibrated statistic.
    """
    sig = np.asarray(signal, dtype=np.float64)
    tmpl = np.asarray(template, dtype=np.float64)
    if sig.ndim != 1 or tmpl.shape != sig.shape:
        raise ValueError("signal and template must be 1D arrays of equal length")
    if not (np.isfinite(sig).all() and np.isfinite(tmpl).all()):
        raise ValueError("signal and template must be finite")
    if vanishing_moments not in (1, 2):
        raise ValueError("vanishing_moments must be 1 or 2")
    min_len = 2 * (vanishing_moments + 1)
    if sig.size < min_len:
        raise ValueError(f"signal length must be at least {min_len}")
    if not (math.isfinite(degenerate_rtol) and degenerate_rtol > 0):
        raise ValueError("degenerate_rtol must be finite and positive")
    sig = sig - float(np.median(sig))
    eps = float(np.finfo(np.float64).eps)
    noise_floor = degenerate_rtol * eps * sig.size * float(np.max(np.abs(sig)))

    block_mult = vanishing_moments + 1
    max_possible = (sig.size // block_mult).bit_length() - 1
    if max_scale_power is None:
        j_max = max(0, (sig.size // (8 * block_mult)).bit_length() - 1)
    else:
        if type(max_scale_power) is not int or not (0 <= max_scale_power <= max_possible):
            raise ValueError(f"max_scale_power must be in 0..{max_possible}")
        j_max = max_scale_power

    weighted_num = 0.0
    weighted_den = 0.0
    active_octaves = 0
    octaves: list[OctaveBandSummary] = []
    # Store active (w_sig, w_tmpl, weight) triples for combined circular-shift null calibration.
    active_terms: list[tuple[np.ndarray, np.ndarray, float]] = []

    for j in range(j_max + 1):
        w_sig = undecimated_dyadic_detail(sig, j, vanishing_moments=vanishing_moments)
        w_tmpl = undecimated_dyadic_detail(tmpl, j, vanishing_moments=vanishing_moments)
        med = float(np.median(w_sig))
        mad_sigma = float(MAD_TO_SIGMA * np.median(np.abs(w_sig - med)))
        inner = float(np.dot(w_sig, w_tmpl))
        energy = float(np.dot(w_tmpl, w_tmpl))
        is_degenerate = not math.isfinite(mad_sigma) or mad_sigma <= noise_floor

        if is_degenerate:
            octaves.append(
                OctaveBandSummary(
                    scale_power=j,
                    lag_samples=1 << j,
                    sigma=mad_sigma,
                    inner_product=inner,
                    template_energy=energy,
                    octave_snr=0.0,
                    degenerate=True,
                )
            )
            continue

        active_octaves += 1
        inv_var = 1.0 / (mad_sigma * mad_sigma)
        # Heuristic support-length weighting; empirical_snr calibrates the combined sum directly.
        support_weight = inv_var / float(block_mult << j)
        weighted_num += support_weight * inner
        weighted_den += support_weight * energy
        active_terms.append((w_sig, w_tmpl, support_weight))
        oct_snr = (inner / (mad_sigma * math.sqrt(energy))) if energy > 0 else 0.0
        octaves.append(
            OctaveBandSummary(
                scale_power=j,
                lag_samples=1 << j,
                sigma=mad_sigma,
                inner_product=inner,
                template_energy=energy,
                octave_snr=float(oct_snr),
                degenerate=False,
            )
        )

    if active_octaves == 0:
        raise ValueError("degenerate noise across all dyadic octaves (wheel bottom stratum)")
    if weighted_den <= 0:
        raise ValueError("template has zero energy across all active dyadic octaves")

    amplitude = weighted_num / weighted_den
    nominal_se = 1.0 / math.sqrt(weighted_den)
    nominal_snr = amplitude / nominal_se

    # Combined multi-octave empirical null calibration via FFT circular cross-correlation
    # across all shifts of the signal against the template, absorbing cross-octave correlation.
    n_shifts = sig.size
    combined_corr = np.zeros(n_shifts, dtype=np.float64)
    for w_sig, w_tmpl, weight in active_terms:
        pad_sig = np.zeros(n_shifts, dtype=np.float64)
        pad_tmpl = np.zeros(n_shifts, dtype=np.float64)
        pad_sig[: w_sig.size] = w_sig
        pad_tmpl[: w_tmpl.size] = w_tmpl
        corr = np.fft.irfft(np.fft.rfft(pad_sig) * np.conj(np.fft.rfft(pad_tmpl)), n=n_shifts)
        combined_corr += weight * corr

    corr_med = float(np.median(combined_corr))
    empirical_scale = float(MAD_TO_SIGMA * np.median(np.abs(combined_corr - corr_med)))
    corr_floor = degenerate_rtol * eps * n_shifts * float(np.max(np.abs(combined_corr)))
    if not math.isfinite(empirical_scale) or empirical_scale <= corr_floor:
        raise ValueError("degenerate combined multi-octave null distribution")
    empirical_snr = (weighted_num - corr_med) / empirical_scale

    return DyadicMatchedFilterResult(
        amplitude=float(amplitude),
        nominal_standard_error=float(nominal_se),
        nominal_snr=float(nominal_snr),
        empirical_scale=float(empirical_scale),
        empirical_snr=float(empirical_snr),
        active_octaves=active_octaves,
        octaves=tuple(octaves),
    )


def dyadic_multichannel_pvi(
    channels: np.ndarray,
    scale_power: int = 0,
    *,
    standardize_channels: bool = True,
    degenerate_rtol: float = 1.0,
) -> MultichannelPVIResult:
    """Compute robust dyadic Partial Variance of Increments (PVI) on a multichannel series.

    For `channels` of shape `(N, C)` and dyadic lag `tau = 2**scale_power`, `increments[t]`
    equals `channels[t + tau] - channels[t]`. When `standardize_channels=True` (default),
    each channel's increments are scaled by their own robust MAD so mixed-unit feature cubes
    (such as temperature, velocity and magnetic field of a solar-wind series)
    contribute on equal footing; constant/zero-variance channels are dropped from the norm.
    Set `standardize_channels=False` for same-unit Euclidean vector fields such as `(Bx, By, Bz)`.
    A channel counts as constant when its increment MAD falls at or below the rounding floor
    `degenerate_rtol * eps * N * max|channel - median(channel)|`, which scales with its units.
    """
    arr = np.asarray(channels, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[1] < 1 or not np.isfinite(arr).all():
        raise ValueError("channels must be a finite 2D array of shape (N, C)")
    if type(scale_power) is not int or scale_power < 0:
        raise ValueError("scale_power must be a nonnegative integer")
    tau = 1 << scale_power
    if arr.shape[0] <= tau:
        raise ValueError(f"series length {arr.shape[0]} must exceed lag tau={tau}")
    if not (math.isfinite(degenerate_rtol) and degenerate_rtol > 0):
        raise ValueError("degenerate_rtol must be finite and positive")
    eps = float(np.finfo(np.float64).eps)

    increments = arr[tau:] - arr[:-tau]
    if standardize_channels:
        med_c = np.median(increments, axis=0)
        mad_c = MAD_TO_SIGMA * np.median(np.abs(increments - med_c[None, :]), axis=0)
        spread = np.max(np.abs(arr - np.median(arr, axis=0)[None, :]), axis=0)
        keep = mad_c > degenerate_rtol * eps * arr.shape[0] * spread
        if not np.any(keep):
            raise ValueError("all channels have degenerate increment variance")
        scaled = (increments[:, keep] - med_c[None, keep]) / mad_c[None, keep]
        norms = np.linalg.norm(scaled, axis=1)
    else:
        norms = np.linalg.norm(increments, axis=1)

    med_norm = float(np.median(norms))
    mad_norm = float(MAD_TO_SIGMA * np.median(np.abs(norms - med_norm)))
    robust_scale = max(med_norm, mad_norm)
    norm_floor = degenerate_rtol * eps * norms.size * float(np.max(norms))
    if not math.isfinite(robust_scale) or robust_scale <= norm_floor:
        raise ValueError("degenerate multichannel increment norm distribution")

    pvi = norms / robust_scale
    peak_idx = int(np.argmax(pvi))
    return MultichannelPVIResult(
        scale_power=scale_power,
        lag_samples=tau,
        pvi=pvi,
        robust_scale=robust_scale,
        peak_index=peak_idx,
        peak_pvi=float(pvi[peak_idx]),
        standardized=standardize_channels,
    )
