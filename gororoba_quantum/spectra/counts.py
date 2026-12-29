"""X-ray count spectra: integer counts by channel, Cash and W statistics, one line over a linear continuum.

A record holds counts, channel energy bounds, exposure, background counts and the background scale: source over
background, exposure times extraction area, so the background expected in the source region is the scale times the
rate expected in the background region. No response matrix is applied: energies are channel energies and a line flux
is counts per second in channel space. Errors are Poisson; a Gaussian chi-square does not enter.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from astropy import units as u
from scipy.optimize import least_squares
from scipy.special import ndtr, xlogy

ENERGY_KIND = "channel energies"
MIN_CHANNELS = 6
TINY = 1e-12  # floor of a model count, so a count above zero keeps a finite logarithm


@dataclass(frozen=True)
class CountSpectrum:
    """Counts by channel; `background` and `background_scale` are both None when no background was measured."""

    counts: np.ndarray
    emin: np.ndarray  # keV
    emax: np.ndarray  # keV
    exposure: float  # s
    background: np.ndarray | None
    background_scale: float | None

    energy_kind = ENERGY_KIND

    def __post_init__(self) -> None:
        shape = self.counts.shape
        if len(shape) != 1 or self.emin.shape != shape or self.emax.shape != shape:
            raise ValueError("counts, emin and emax need one common length")
        if not (np.all(self.emax > self.emin) and np.all(self.emin[1:] >= self.emax[:-1] - 1e-9)):
            raise ValueError("energy bounds need emax above emin and channels in rising order without overlap")
        if not (np.isfinite(self.exposure) and self.exposure > 0):
            raise ValueError("the exposure needs a positive time")
        if (self.background is None) != (self.background_scale is None):
            raise ValueError("background counts and the background scale come together")
        for name, values in (("counts", self.counts), ("background", self.background)):
            if values is None:
                continue
            if values.shape != shape or not np.issubdtype(values.dtype, np.integer) or np.any(values < 0):
                raise ValueError(f"{name} needs non-negative integers, one a channel")
        scale = self.background_scale
        if scale is not None and not (np.isfinite(scale) and scale > 0):
            raise ValueError("the background scale needs a positive number")


def make_counts(
    *, counts: Any, emin: Any, emax: Any, exposure: Any, background: Any, background_scale: Any
) -> CountSpectrum:
    """Build a record. Every argument is required; `background=None` with `background_scale=None` states that none
    was measured."""
    for name, value in (("counts", counts), ("emin", emin), ("emax", emax), ("exposure", exposure)):
        if value is None:
            raise ValueError(f"{name} is required")
    return CountSpectrum(
        np.asarray(counts),
        np.asarray(emin.to_value(u.keV), dtype=float),
        np.asarray(emax.to_value(u.keV), dtype=float),
        float(exposure.to_value(u.s)),
        None if background is None else np.asarray(background),
        None if background_scale is None else float(background_scale),
    )


def cash(counts: np.ndarray, model: np.ndarray) -> np.ndarray:
    """Cash statistic of each channel: twice the Poisson log likelihood ratio against a model equal to the counts."""
    model = np.maximum(model, TINY)
    ratio = np.where(counts > 0, counts / model, 1.0)
    return np.asarray(2.0 * (model - counts + xlogy(counts, ratio)))


def profiled_background(counts: np.ndarray, background: np.ndarray, model: np.ndarray, scale: float) -> np.ndarray:
    """Background-region expectation b that maximizes both Poisson likelihoods at source model `model`.

    It is the non-negative root of scale (1 + scale) b^2 + ((1 + scale) m - scale (S + B)) b - B m = 0.
    """
    model = np.maximum(model, TINY)
    quadratic = scale * (1.0 + scale)
    linear = (1.0 + scale) * model - scale * np.add(counts, background, dtype=float)
    root = np.sqrt(linear**2 + 4.0 * quadratic * background * model)
    return np.asarray(np.maximum(root - linear, 0.0) / (2.0 * quadratic))


def wstat(counts: np.ndarray, background: np.ndarray, model: np.ndarray, scale: float) -> np.ndarray:
    """W statistic of each channel: the Cash statistics of both regions with the background profiled out."""
    model = np.maximum(model, TINY)
    b = profiled_background(counts, background, model, scale)
    return np.asarray(cash(counts, model + scale * b) + cash(background, b))


@dataclass(frozen=True)
class CountLine:
    """Line energy (keV), flux (counts/s), continuum c0 + c1 (E - reference) in counts/s/keV and the statistic."""

    energy: float = np.nan
    energy_error: float = np.nan
    flux: float = np.nan
    flux_error: float = np.nan
    continuum0: float = np.nan
    continuum1: float = np.nan
    reference: float = np.nan
    statistic: float = np.nan
    energy_kind: str = ENERGY_KIND
    refusal: str = ""

    def continuum(self, energy: float) -> float:
        return self.continuum0 + self.continuum1 * (energy - self.reference)


def model_counts(record: CountSpectrum, parameters: np.ndarray, sigma: float, reference: float) -> np.ndarray:
    """Expected source counts per channel for parameters (energy, flux, c0, c1)."""
    energy, flux, c0, c1 = parameters
    continuum = (c0 + c1 * (0.5 * (record.emin + record.emax) - reference)) * (record.emax - record.emin)
    line = flux * (ndtr((record.emax - energy) / sigma) - ndtr((record.emin - energy) / sigma))
    return np.asarray(record.exposure * (continuum + line))


def start_and_bounds(record: CountSpectrum, guess: float, sigma: float) -> tuple[np.ndarray, Any]:
    """Starting parameters from the raw counts, and the energy held within three line widths of the guess."""
    net = record.counts.astype(float)
    if record.background is not None:
        net = net - record.background_scale * record.background
    density = net / (record.exposure * (record.emax - record.emin))
    center = 0.5 * (record.emin + record.emax)
    near = np.abs(center - guess) <= 2.0 * sigma
    level = max(float(np.median(density[~near])), 1.0 / (record.exposure * np.ptp(center))) if (~near).any() else 0.0
    flux = float(np.sum((density[near] - level) * (record.emax - record.emin)[near]))
    start = np.array([guess, max(flux, 0.0), level, 0.0])
    low = np.array([guess - 3.0 * sigma, -np.inf, -np.inf, -np.inf])
    high = np.array([guess + 3.0 * sigma, np.inf, np.inf, np.inf])
    return start, (low, high)


def measure_line(record: CountSpectrum, *, guess: float, sigma: float) -> CountLine:
    """Fit a Gaussian line of the stated width `sigma` (keV, held fixed) near `guess` over a linear continuum.

    The statistic is W with a background and Cash without one. Errors come from the Hessian: covariance 2 H^-1.
    A flux can be negative, and its error states whether it differs from zero; a fit whose line and continuum
    together give a negative count in any channel is refused.
    """
    if not sigma > 0:
        raise ValueError("the line width needs a positive number")
    if len(record.counts) < MIN_CHANNELS:
        return CountLine(refusal=f"fewer than {MIN_CHANNELS} channels")
    reference = float(0.5 * (record.emin[0] + record.emax[-1]))

    def terms(parameters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Each channel's statistic and the sign of counts minus the fitted expectation."""
        model = np.maximum(model_counts(record, parameters, sigma, reference), TINY)
        if record.background is None or record.background_scale is None:
            return cash(record.counts, model), np.sign(record.counts - model)
        scale = record.background_scale
        total = model + scale * profiled_background(record.counts, record.background, model, scale)
        return wstat(record.counts, record.background, model, scale), np.sign(record.counts - total)

    def residuals(parameters: np.ndarray) -> np.ndarray:
        value, sign = terms(parameters)
        return np.asarray(sign * np.sqrt(np.maximum(value, 0.0)))

    def total(parameters: np.ndarray) -> float:
        return float(np.sum(terms(parameters)[0]))

    start, bounds = start_and_bounds(record, guess, sigma)
    scale = np.array([sigma, 10.0 / record.exposure, abs(start[2]) + 10.0 / record.exposure, abs(start[2]) + 1e-4])
    fit = least_squares(residuals, start, bounds=bounds, x_scale=scale)
    if not fit.success:
        return CountLine(refusal="the fit did not converge")
    if min(fit.x[0] - bounds[0][0], bounds[1][0] - fit.x[0]) < 0.05 * sigma:
        return CountLine(refusal="the line energy sits at the edge of its range")
    # The parameters differ by orders of magnitude, so rank and inverse are taken on unit-length columns.
    norms = np.linalg.norm(fit.jac, axis=0)
    columns = fit.jac / np.where(norms > 0, norms, 1.0)
    if not np.all(norms > 0) or np.linalg.matrix_rank(columns) < len(start):
        return CountLine(refusal="the data do not constrain every parameter")
    # A Poisson rate is positive. The statistic clamps the model at TINY, so a negative channel costs nothing where no
    # count was seen; its Hessian then describes the clamp and no source.
    if not np.all(model_counts(record, fit.x, sigma, reference) > 0):
        return CountLine(refusal="the fit predicts a negative count in a channel")
    steps = 0.1 * np.sqrt(np.diag(np.linalg.inv(columns.T @ columns))) / norms
    offsets = np.diag(steps)
    hessian = np.empty((4, 4))
    for i in range(4):
        for j in range(i, 4):
            corner = [total(fit.x + a * offsets[i] + b * offsets[j]) for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1))]
            hessian[i, j] = hessian[j, i] = (corner[0] - corner[1] - corner[2] + corner[3]) / (4 * steps[i] * steps[j])
    if not np.all(np.linalg.eigvalsh(hessian) > 0):
        return CountLine(refusal="the statistic has no minimum in every direction")
    errors = np.sqrt(np.diag(2.0 * np.linalg.inv(hessian)))
    return CountLine(
        energy=float(fit.x[0]),
        energy_error=float(errors[0]),
        flux=float(fit.x[1]),
        flux_error=float(errors[1]),
        continuum0=float(fit.x[2]),
        continuum1=float(fit.x[3]),
        reference=reference,
        statistic=total(fit.x),
    )
