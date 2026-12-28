"""Small-body reflectance spectra: slope and one absorption band.

A record holds object flux over solar-analog flux against wavelength, scaled so that its inverse-variance weighted
mean within 100 Angstrom of a stated normalization wavelength is 1. The analog is required metadata, since a spectrum
without the division keeps the solar slope. The slope is percent per 1000 Angstrom of the fitted value at the
normalization wavelength: 100 * 1000 * b / a for the straight line a + b (wavelength - normalization wavelength).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from astropy import units as u
from scipy.optimize import least_squares

NORM_HALF_WIDTH = 100.0  # Angstrom each side of the normalization wavelength
SLOPE_UNIT = "percent per 1000 Angstrom"


@dataclass(frozen=True)
class Reflectance:
    """Reflectance and its error, scaled by the weighted mean near `norm_wavelength` (Angstrom).

    `dropped` counts the input points left out for a non-finite value or an error that is not positive.
    """

    wavelength: np.ndarray  # Angstrom
    reflectance: np.ndarray
    error: np.ndarray
    norm_wavelength: float
    solar_analog: str
    dropped: int = 0

    def __post_init__(self) -> None:
        shape = self.wavelength.shape
        if len(shape) != 1 or self.reflectance.shape != shape or self.error.shape != shape:
            raise ValueError("wavelength, reflectance and error need one common length")
        if not np.all(np.diff(self.wavelength) > 0):
            raise ValueError("wavelengths need to rise")
        if not np.all(self.error > 0):
            raise ValueError("every point needs a positive error")
        if not (isinstance(self.solar_analog, str) and self.solar_analog.strip()):
            raise ValueError("state the solar analog that the flux was divided by")
        if not self.wavelength[0] <= self.norm_wavelength <= self.wavelength[-1]:
            raise ValueError("the normalization wavelength lies outside the spectrum")


def make_reflectance(
    *, wavelength: Any, reflectance: Any, error: Any, norm_wavelength: Any, solar_analog: str
) -> Reflectance:
    """Build a record from values already divided by a solar analog; every argument is required."""
    for name, value in (("wavelength", wavelength), ("norm_wavelength", norm_wavelength)):
        if value is None:
            raise ValueError(f"{name} is required")
    wave = np.asarray(wavelength.to_value(u.AA), dtype=float)
    values, errors = np.asarray(reflectance, dtype=float), np.asarray(error, dtype=float)
    norm = float(norm_wavelength.to_value(u.AA))
    good = np.isfinite(values) & np.isfinite(errors) & (errors > 0)
    dropped = int(len(good) - good.sum())
    wave, values, errors = wave[good], values[good], errors[good]
    near = np.abs(wave - norm) <= NORM_HALF_WIDTH
    if not near.any():
        raise ValueError(f"no good point within {NORM_HALF_WIDTH} Angstrom of the normalization wavelength")
    level = float(np.average(values[near], weights=errors[near] ** -2))
    if not level > 0:
        raise ValueError("the reflectance at the normalization wavelength is not positive")
    return Reflectance(wave, values / level, errors / level, norm, solar_analog, dropped)


def from_fluxes(
    *,
    wavelength: Any,
    flux: Any,
    flux_error: Any,
    analog_flux: Any,
    analog_flux_error: Any,
    norm_wavelength: Any,
    solar_analog: str,
) -> Reflectance:
    """Divide an object flux by the solar-analog flux on the same wavelengths and build the record.

    The two errors add in quadrature point by point; an analog error that is correlated between points is not modeled.
    """
    analog = np.asarray(analog_flux, dtype=float)
    analog_error = np.asarray(analog_flux_error, dtype=float)
    if not np.all(analog > 0):
        raise ValueError("the solar-analog flux needs positive values")
    if not np.all(np.isfinite(analog_error) & (analog_error >= 0)):
        raise ValueError("the solar-analog flux error needs finite values of zero or more")
    values = np.asarray(flux, dtype=float)
    object_error = np.asarray(flux_error, dtype=float)
    if np.any(object_error < 0):
        raise ValueError("the object flux error needs values of zero or more")
    return make_reflectance(
        wavelength=wavelength,
        reflectance=values / analog,
        error=np.hypot(object_error / analog, values * analog_error / analog**2),
        norm_wavelength=norm_wavelength,
        solar_analog=solar_analog,
    )


@dataclass(frozen=True)
class Slope:
    slope: float = np.nan
    slope_error: float = np.nan
    unit: str = SLOPE_UNIT
    refusal: str = ""


def measure_slope(record: Reflectance, ranges: Sequence[tuple[float, float]]) -> Slope:
    """Weighted straight line over the wavelength ranges (Angstrom), which leave out any band."""
    use = np.zeros(len(record.wavelength), dtype=bool)
    for low, high in ranges:
        use |= (record.wavelength >= low) & (record.wavelength <= high)
    if use.sum() < 3:
        return Slope(refusal="fewer than 3 points in the ranges")
    x = record.wavelength[use] - record.norm_wavelength
    design = np.stack([np.ones(len(x)), x], axis=1) / record.error[use, None]
    covariance = np.linalg.inv(design.T @ design)
    a, b = covariance @ (design.T @ (record.reflectance[use] / record.error[use]))
    if not a > 0:
        return Slope(refusal="the fitted line is not positive at the normalization wavelength")
    gradient = 1e5 * np.array([-b / a**2, 1.0 / a])
    return Slope(float(1e5 * b / a), float(np.sqrt(gradient @ covariance @ gradient)))


@dataclass(frozen=True)
class Band:
    """Fractional depth below the continuum at the center (Angstrom) of a Gaussian band of sigma `width`."""

    depth: float = np.nan
    depth_error: float = np.nan
    center: float = np.nan
    center_error: float = np.nan
    width: float = np.nan
    refusal: str = ""


def measure_band(record: Reflectance, *, window: tuple[float, float], guess: float) -> Band:
    """Fit a straight continuum times one Gaussian absorption over `window`, with its center near `guess`."""
    use = (record.wavelength >= window[0]) & (record.wavelength <= window[1])
    if use.sum() < 8:
        return Band(refusal="fewer than 8 points in the window")
    if not window[0] < guess < window[1]:
        return Band(refusal="the guess lies outside the window")
    x, y, error = record.wavelength[use], record.reflectance[use], record.error[use]
    span = window[1] - window[0]

    def residuals(p: np.ndarray) -> np.ndarray:
        a, b, depth, center, width = p
        model = (a + b * (x - guess)) * (1.0 - depth * np.exp(-0.5 * ((x - center) / width) ** 2))
        return np.asarray((model - y) / error)

    step = float(np.min(np.diff(x)))
    start = np.array([float(np.mean(y)), 0.0, 0.02, guess, max(span / 10.0, step)])
    low = np.array([-np.inf, -np.inf, -1.0, window[0], step])
    high = np.array([np.inf, np.inf, 1.0, window[1], span / 3.0])
    scale = np.array([0.1, 1e-4, 0.02, span / 20.0, span / 20.0])
    fit = least_squares(residuals, start, bounds=(low, high), x_scale=scale)
    if not fit.success:
        return Band(refusal="the fit did not converge")
    a, b, depth, center, width = fit.x
    # Under a negative continuum a positive depth fits an emission feature.
    if not min(a + b * (x[0] - guess), a + b * (x[-1] - guess)) > 0:
        return Band(refusal="the fitted continuum is not positive")
    if depth <= 0:
        return Band(refusal="no absorption")
    if min(center - window[0], window[1] - center, width - step) < 0.5 * step or span / 3.0 - width < 0.5 * step:
        return Band(refusal="the band sits at the edge of its range")
    # The parameters differ by orders of magnitude, so rank and inverse are taken on unit-length columns.
    norms = np.linalg.norm(fit.jac, axis=0)
    columns = fit.jac / np.where(norms > 0, norms, 1.0)
    if not np.all(norms > 0) or np.linalg.matrix_rank(columns) < 5:
        return Band(refusal="the data do not constrain every parameter")
    errors = np.sqrt(np.diag(np.linalg.inv(columns.T @ columns))) / norms
    return Band(float(depth), float(errors[2]), float(center), float(errors[3]), float(width))
