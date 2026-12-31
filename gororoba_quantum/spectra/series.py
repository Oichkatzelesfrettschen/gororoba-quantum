"""Uneven time series: a trend, red noise fitted from the series itself, and the sinusoid scan of timing.py.

The noise is white plus a smooth power spectrum A / (1 + (f / f0)^g) on a Fourier basis twice as long as the series. Its
four parameters maximize the likelihood with the trend marginalized, so a sinusoid counts by its excess over the
fitted spectrum at its own frequency.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from gororoba_quantum.spectra.timing import Arrivals
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize

FASTEST = 4.0  # d, the shortest period of the red noise; shorter variation counts as white


@dataclass(frozen=True)
class Series:
    """Values at Julian dates; a day without a measurement is absent."""

    days: np.ndarray
    values: np.ndarray

    def __post_init__(self) -> None:
        if len(self.days) != len(self.values) or not (np.diff(self.days) > 0).all():
            raise ValueError("the days do not increase, or the arrays differ in length")
        if not np.isfinite(self.values).all():
            raise ValueError("a value is not finite")

    def between(self, first: float, last: float) -> Series:
        keep = (self.days >= first) & (self.days < last)
        return Series(self.days[keep], self.values[keep])


def load_sorce(path: Path) -> Series:
    """Daily total solar irradiance at 1 au (W/m^2) of SORCE TIM; columns 3 and 5 of the level 3 text file."""
    rows = [line.split() for line in path.read_text().splitlines() if line and not line.startswith(";")]
    table = np.array([[float(r[2]), float(r[4])] for r in rows])
    return _measured(table)


def load_tsis(path: Path) -> Series:
    """Daily total solar irradiance at 1 au (W/m^2) of TSIS-1 TIM, from the LISIRD table."""
    rows = [line.split(",") for line in path.read_text().splitlines()[1:]]
    return _measured(np.array([[float(r[11]), float(r[1])] for r in rows]))


def _measured(table: np.ndarray) -> Series:
    table = table[table[:, 1] > 0]
    return Series(table[:, 0], table[:, 1])


def trend(days: np.ndarray, degree: int = 2) -> np.ndarray:
    x = 2 * (days - days.mean()) / np.ptp(days)
    return np.stack([x**k for k in range(degree + 1)], axis=1)


def fourier(days: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(basis, frequency of each column) on a period of twice the span."""
    step = 1 / (2 * np.ptp(days))
    f = step * np.arange(1, int(1 / (FASTEST * step)) + 1)
    phase = 2 * np.pi * np.outer(days - days.mean(), f)
    return np.hstack([np.sin(phase), np.cos(phase)]), np.concatenate([f, f])


def spectrum(f: np.ndarray, log_power: float, log_corner: float, slope: float) -> np.ndarray:
    """Variance of each basis column."""
    return np.asarray(np.exp(log_power) / (1 + (f / np.exp(log_corner)) ** slope))


def with_noise(series: Series, white_only: bool = False) -> tuple[Arrivals, np.ndarray]:
    """The series with its fitted noise, ready for timing.Marginal, and (log white, log power, log corner, slope)."""
    if len(series.days) < 20 or np.ptp(series.days) < 4 * FASTEST or np.ptp(series.values) == 0:
        raise ValueError("the series is too short or constant")
    y = series.values - series.values.mean()
    design = trend(series.days)
    basis, f = fourier(series.days)
    names = tuple(f"trend {k}" for k in range(design.shape[1]))
    k, n = design.shape[1], len(y)
    if white_only:
        rest = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
        sigma = float(np.sqrt(rest @ rest / (n - k)))
        none = np.zeros((n, 0)), np.zeros(0)
        return Arrivals(series.days, y, np.full(n, sigma), design, names, *none), np.array([np.log(sigma)])
    columns = np.hstack([design, basis])
    gram, held, total = columns.T @ columns, columns.T @ y, float(y @ y)

    def cost(p: np.ndarray) -> float:
        variance = spectrum(f, *p[1:])
        white = np.exp(-2 * p[0])
        try:
            factor = cho_factor(gram * white + np.diag(np.concatenate([np.zeros(k), 1 / variance])))
        except np.linalg.LinAlgError:
            return np.inf
        fit = total * white - held @ cho_solve(factor, held) * white**2
        size = 2 * n * p[0] + np.log(variance).sum() + 2 * np.log(np.diag(factor[0])).sum()
        return float((fit + size) / 2)

    scatter = np.log(np.std(np.diff(y)))
    start = np.array([scatter - 1, 2 * np.log(np.std(y)) - np.log(len(f) / 8), np.log(1 / 30), 3.0])
    limits = [(scatter - 7, scatter + 2), (start[1] - 12, start[1] + 8), (np.log(1 / 2000), np.log(1 / 5)), (0.5, 8.0)]
    best = minimize(cost, start, method="L-BFGS-B", bounds=limits)
    best = min((best, minimize(cost, best.x, method="Nelder-Mead", bounds=limits)), key=lambda b: float(b.fun))
    p = np.asarray(best.x)
    return Arrivals(series.days, y, np.full(n, np.exp(p[0])), design, names, basis, spectrum(f, *p[1:])), p
