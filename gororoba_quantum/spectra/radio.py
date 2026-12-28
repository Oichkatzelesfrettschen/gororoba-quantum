"""Radio-line records and line measurements on a frequency axis, with stated velocity convention and frame.

The record is separate from the optical one: a radio line has a rest frequency, a velocity convention and a
rest frame, all required, held in an astropy SpectralCoord. A velocity window chosen by the caller separates the
line from the line-free channels, which give a degree-1 baseline, the channel noise and the noise correlation.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

import numpy as np
from astropy import units as u
from astropy.coordinates import (
    HCRS,
    ICRS,
    LSRD,
    LSRK,
    CartesianDifferential,
    CartesianRepresentation,
    SkyCoord,
    SpectralCoord,
)
from astropy.time import Time

HI_REST = 1420.405751768 * u.MHz
CONVENTIONS = ("radio", "optical", "relativistic")
# The frame names, the astropy frame each one means and the name SpectralCoord takes for a change of observer.
FRAMES = {"barycentric": "icrs", "heliocentric": "hcrs", "lsrk": "lsrk", "lsrd": "lsrd"}
LAGS = 8  # channel lags of the noise autocorrelation
MIN_FREE = 64  # line-free channels needed for the noise, the baseline and the autocorrelation
MIN_GOOD = 0.9  # share of window channels that must be unmasked
MIN_FLUX_SNR = 3.0
MIN_PEAK_SNR = 4.0
FLANK = (0.15, 0.85)  # flank samples between these fractions of the peak


def _observer(frame: str) -> Any:
    """An observer at rest in the frame, at its origin."""
    still = CartesianRepresentation(
        [0.0, 0.0, 0.0] * u.pc, differentials=CartesianDifferential([0.0, 0.0, 0.0] * u.km / u.s)
    )
    if frame == "heliocentric":
        # The Sun moves about 0.01 km/s against the barycenter; the epoch fixes which value of that motion applies.
        return HCRS(still, obstime=Time("J2000"))
    return {"barycentric": ICRS, "lsrk": LSRK, "lsrd": LSRD}[frame](still)


@dataclass(frozen=True)
class RadioSpectrum:
    """Flux density on a uniform frequency axis; `spectral` carries rest frequency, convention and observer."""

    spectral: Any
    flux: Any
    frame: str

    def __post_init__(self) -> None:
        if self.frame not in FRAMES:
            raise ValueError(f"frame {self.frame!r} is not one of {tuple(FRAMES)}")
        if self.spectral.doppler_convention not in CONVENTIONS or self.spectral.doppler_rest is None:
            raise ValueError("the spectral axis needs a rest frequency and a velocity convention")
        if self.spectral.observer is None or self.spectral.target is None:
            raise ValueError("the spectral axis needs an observer and a target to hold its frame")
        frequency = self.frequency
        if frequency.ndim != 1 or len(frequency) != len(np.atleast_1d(self.flux.value)) or len(frequency) < 2:
            raise ValueError("frequency and flux need the same length of at least 2")
        step = np.diff(frequency)
        if not (np.all(step > 0) or np.all(step < 0)) or np.ptp(step) > 0.01 * np.abs(np.median(step)):
            raise ValueError("the frequency axis is not uniform: channel lags would mix different separations")
        if not self.flux.unit.is_equivalent(u.Jy):
            raise ValueError("the flux needs a flux density unit")

    @property
    def frequency(self) -> np.ndarray:
        return np.asarray(self.spectral.to_value(u.MHz), dtype=float)

    @property
    def velocity(self) -> np.ndarray:
        """Velocity in km/s under the record's own convention."""
        return np.asarray(self.spectral.to(u.km / u.s).value, dtype=float)

    @property
    def convention(self) -> str:
        return str(self.spectral.doppler_convention)

    def in_frame(self, frame: str) -> RadioSpectrum:
        """The same channels with the frequencies an observer at rest in `frame` reads."""
        if frame not in FRAMES:
            raise ValueError(f"frame {frame!r} is not one of {tuple(FRAMES)}")
        moved = self.spectral.with_observer_stationary_relative_to(FRAMES[frame])
        return replace(self, spectral=moved, frame=frame)


def make_radio(
    *, frequency: Any, flux: Any, rest_frequency: Any, convention: str, frame: str, ra: Any, dec: Any
) -> RadioSpectrum:
    """Build a record. Every argument is required: nothing about convention, frame or direction is assumed."""
    if convention not in CONVENTIONS:
        raise ValueError(f"convention {convention!r} is not one of {CONVENTIONS}")
    if frame not in FRAMES:
        raise ValueError(f"frame {frame!r} is not one of {tuple(FRAMES)}")
    # The distance and zero motion of the target are placeholders: only its direction enters a frame change.
    target = SkyCoord(
        ra=ra,
        dec=dec,
        distance=1.0 * u.Mpc,
        pm_ra_cosdec=0.0 * u.mas / u.yr,
        pm_dec=0.0 * u.mas / u.yr,
        radial_velocity=0.0 * u.km / u.s,
    )
    spectral = SpectralCoord(
        frequency, observer=_observer(frame), target=target, doppler_rest=rest_frequency, doppler_convention=convention
    )
    return RadioSpectrum(spectral, flux, frame)


def frequency_of(velocity: Any, rest_frequency: Any, convention: str) -> Any:
    """Frequency of a velocity, for a source that tabulates velocity."""
    if convention not in CONVENTIONS:
        raise ValueError(f"convention {convention!r} is not one of {CONVENTIONS}")
    equivalency = getattr(u, f"doppler_{convention}")(rest_frequency)
    return velocity.to(u.MHz, equivalencies=equivalency)


@dataclass(frozen=True)
class RadioLine:
    """Flux in Jy km/s, velocities and width in km/s; a refused quantity is NaN and its reason is stated."""

    flux: float = np.nan
    flux_error: float = np.nan
    centroid: float = np.nan
    centroid_error: float = np.nan
    midpoint: float = np.nan
    midpoint_error: float = np.nan
    width: float = np.nan
    width_error: float = np.nan
    noise_factor: float = np.nan
    refusal: str = ""
    width_refusal: str = ""


def _autocorrelation(residual: np.ndarray, free: np.ndarray) -> np.ndarray:
    """Correlation of the line-free residuals at lags 0 to LAGS, over pairs that are both line-free."""
    rho = np.zeros(LAGS + 1)
    variance = np.mean(residual[free] ** 2)
    rho[0] = 1.0
    for lag in range(1, LAGS + 1):
        both = free[lag:] & free[:-lag]
        if both.any():
            rho[lag] = np.mean(residual[lag:][both] * residual[:-lag][both]) / variance
    return rho


def _spread(weights: np.ndarray, rho: np.ndarray) -> float:
    """w'Rw for the Toeplitz correlation matrix of `rho`, never below the uncorrelated w'w."""
    white = float(weights @ weights)
    cross = sum(rho[lag] * float(weights[lag:] @ weights[:-lag]) for lag in range(1, len(rho)))
    return max(white, white + 2.0 * cross)


def measure_line(spectrum: RadioSpectrum, window: tuple[float, float], correlated: bool = True) -> RadioLine:
    """Measure the line inside `window` (km/s, the record's convention and frame).

    `correlated=False` forces the noise factor to 1; it exists as a control and understates the errors of
    correlated channels.
    """
    velocity, flux = spectrum.velocity, np.asarray(spectrum.flux.to_value(u.Jy), dtype=float)
    if velocity[0] > velocity[-1]:
        velocity, flux = velocity[::-1], flux[::-1]
    low, high = window
    if not low < high:
        return RadioLine(refusal="the window is empty")
    if low <= velocity[0] or high >= velocity[-1]:
        return RadioLine(refusal="the window reaches outside the axis")
    inside = (velocity >= low) & (velocity <= high)
    good = np.isfinite(flux)
    use = inside & good
    free = ~inside & good
    if inside.sum() < 3 or use.sum() < MIN_GOOD * inside.sum():
        return RadioLine(refusal="too few good channels in the window")
    if free.sum() < MIN_FREE:
        return RadioLine(refusal=f"fewer than {MIN_FREE} line-free channels")

    scaled = (velocity - velocity.mean()) / np.ptp(velocity)
    design = np.stack([np.ones(len(velocity)), scaled], axis=1)
    solve = np.linalg.pinv(design[free])
    baseline = design @ (solve @ flux[free])
    residual = np.where(good, flux - baseline, 0.0)
    sigma = float(np.sqrt(np.sum(residual[free] ** 2) / (free.sum() - 2)))
    if not sigma > 0:
        return RadioLine(refusal="the line-free channels show no noise")
    rho = _autocorrelation(residual, free) if correlated else np.eye(1, LAGS + 1)[0]

    # A masked window channel takes its neighbors' interpolation; `fill` carries the weight back to them.
    at = np.flatnonzero(inside)
    sources = np.flatnonzero(use)
    fill = np.stack([np.interp(at, sources, row) for row in np.eye(len(sources))], axis=1)
    v = velocity[at]
    signal = fill @ (flux[sources] - baseline[sources])
    width = np.abs(np.gradient(velocity))[at]

    def error(weights: np.ndarray) -> tuple[float, float]:
        """Error of the linear estimator with these weights on the window values, and its noise factor."""
        full = np.zeros(len(velocity))
        full[sources] += fill.T @ weights
        # The baseline under the window is the one under the source channels, carried through `fill` as the values are.
        full[free] -= solve.T @ (design[sources].T @ (fill.T @ weights))
        spread = _spread(full, rho)
        return sigma * float(np.sqrt(spread)), float(np.sqrt(spread / (full @ full)))

    total = float(signal @ width)
    total_error, factor = error(width)
    if not total >= MIN_FLUX_SNR * total_error:
        return RadioLine(noise_factor=factor, refusal=f"not detected: flux below {MIN_FLUX_SNR} errors")
    centroid = float(signal @ (v * width)) / total
    centroid_error, _ = error((v - centroid) * width / total)
    line = RadioLine(total, total_error, centroid, centroid_error, noise_factor=factor)

    peak = int(np.argmax(signal))
    level = 0.5 * float(signal[peak])
    if signal[peak] < MIN_PEAK_SNR * sigma:
        return replace(line, width_refusal=f"peak below {MIN_PEAK_SNR} noise units")
    above = np.flatnonzero(signal >= level)
    if above[0] == 0 or above[-1] == len(signal) - 1:
        return replace(line, width_refusal="the profile is above half peak at a window edge")

    def crossing(first: int, step: int) -> tuple[float, np.ndarray]:
        """Velocity where the flank through channel `first` crosses half peak; `step` points out of the line."""
        bounds = (FLANK[0] * signal[peak], FLANK[1] * signal[peak])
        chosen = [first, first + step]
        for direction, start in ((step, first + step), (-step, first)):
            j = start + direction
            while 0 <= j < len(signal) and bounds[0] <= signal[j] <= bounds[1]:
                chosen.append(j)
                j += direction
        index = np.array(sorted(chosen))
        fit = np.linalg.pinv(np.stack([np.ones(len(index)), v[index] - v[first]], axis=1))
        offset, slope = fit @ signal[index]
        if slope * step >= 0:  # the fitted flank does not fall outward: keep the two channels that bracket
            index = np.array(sorted((first, first + step)))
            fit = np.linalg.pinv(np.stack([np.ones(2), v[index] - v[first]], axis=1))
            offset, slope = fit @ signal[index]
        shift = (level - offset) / slope
        weights = np.zeros(len(signal))
        weights[index] = -(fit[0] + shift * fit[1]) / slope
        weights[peak] += 0.5 / slope
        return float(v[first] + shift), weights

    left, left_weights = crossing(int(above[0]), -1)
    right, right_weights = crossing(int(above[-1]), 1)
    if not v[0] <= left < right <= v[-1]:
        return replace(line, width_refusal="no pair of half-peak crossings inside the window")
    midpoint_error, _ = error(0.5 * (left_weights + right_weights))
    width_error, _ = error(right_weights - left_weights)
    return replace(
        line,
        midpoint=0.5 * (left + right),
        midpoint_error=midpoint_error,
        width=right - left,
        width_error=width_error,
    )
