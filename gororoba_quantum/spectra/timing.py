"""Pulse arrival times: residuals of a timing model, its free parameters and its noise, and a search for a sinusoid.

PINT reads the files, evaluates the model and gives the design matrix and the noise basis. This module holds the algebra
that takes both out of the residuals together: a flat prior on the timing parameters, the Gaussian prior of the noise
model on its basis, white noise on the rest. The statistic of a frequency is twice the gain in log likelihood of a sine
and a cosine.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy.linalg import cho_factor, cho_solve, eigh

DAY = 86400.0
YEAR = 365.25


@dataclass(frozen=True)
class Arrivals:
    """Residuals (s) at topocentric times (d) with white-noise errors, model columns and the noise basis."""

    days: np.ndarray
    residual: np.ndarray
    sigma: np.ndarray
    design: np.ndarray
    names: tuple[str, ...]
    basis: np.ndarray
    variance: np.ndarray

    def __post_init__(self) -> None:
        n = len(self.days)
        if not (len(self.residual) == len(self.sigma) == len(self.design) == len(self.basis) == n):
            raise ValueError("the arrays do not describe the same arrivals")
        if self.variance.shape != self.basis.shape[1:]:
            raise ValueError("the noise basis needs one variance for each column")
        if not (np.isfinite(self.residual).all() and (self.sigma > 0).all() and (self.variance > 0).all()):
            raise ValueError("a residual is not finite, or an error or a noise variance is not positive")


def from_pint(model: Any, toas: Any) -> Arrivals:
    from pint.residuals import Residuals

    design, names, _ = model.designmatrix(toas)
    basis, variance = model.noise_model_designmatrix(toas), model.noise_model_basis_weight(toas)
    if basis is None:
        basis, variance = np.zeros((len(toas), 0)), np.zeros(0)
    basis, variance = ordered(np.asarray(basis, dtype=float), np.asarray(variance, dtype=float))
    return Arrivals(
        np.asarray(toas.get_mjds().value, dtype=float),
        np.asarray(Residuals(toas, model, subtract_mean=False).time_resids.to_value("s"), dtype=float),
        np.asarray(model.scaled_toa_uncertainty(toas).to_value("s"), dtype=float),
        np.asarray(design, dtype=float),
        tuple(names),
        basis,
        variance,
    )


def ordered(basis: np.ndarray, variance: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The noise columns in an order of their own. PINT's order follows the hash seed of the process, and a seeded draw
    of the noise would then differ from run to run."""
    order = np.lexsort(np.vstack([basis, variance]))
    return basis[:, order], variance[order]


def load(par: Path, tim: Path) -> tuple[Any, Any]:
    from pint.models import get_model_and_toas

    return get_model_and_toas(str(par), str(tim), usepickle=False, allow_name_mixing=True)


class Marginal:
    """Inner products x C^-1 y with the timing parameters and the correlated noise marginalized."""

    def __init__(self, data: Arrivals) -> None:
        self.data, self.white = data, 1.0 / data.sigma
        columns = np.hstack([data.design, data.basis]) * self.white[:, None]
        self.scale = np.linalg.norm(columns, axis=0)
        if not (self.scale > 0).all():
            raise ValueError("a model column is zero at every arrival")
        self.columns = columns / self.scale
        prior = np.concatenate([np.zeros(data.design.shape[1]), 1.0 / data.variance]) / self.scale**2
        self.factor = cho_factor(self.columns.T @ self.columns + np.diag(prior))

    def residue(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        white = (x.T * self.white).T
        return white, self.columns.T @ white

    def inner(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        (wx, bx), (wy, by) = self.residue(x), self.residue(y)
        return np.asarray(wx.T @ wy - bx.T @ cho_solve(self.factor, by))

    def parameters(self, residual: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
        """Best shift of each timing parameter, in the parameter unit of its design column, and its standard error."""
        k = self.data.design.shape[1]
        _, b = self.residue(self.data.residual if residual is None else residual)
        covariance = cho_solve(self.factor, np.eye(len(self.scale)))
        return (covariance @ b)[:k] / self.scale[:k], np.sqrt(np.diag(covariance)[:k]) / self.scale[:k]

    def noise(self, rng: np.random.Generator, count: int) -> np.ndarray:
        """Draws (arrivals, count) of the noise model alone."""
        d = self.data
        white = d.sigma[:, None] * rng.standard_normal((len(d.days), count))
        weights = np.sqrt(d.variance)[:, None] * rng.standard_normal((len(d.variance), count))
        return np.asarray(white + d.basis @ weights)


def frequency_grid(days: np.ndarray, shortest: float = 30.0, oversample: int = 3) -> np.ndarray:
    """Frequencies (1/d) from one cycle in the span to one in SHORTEST days, OVERSAMPLE to each resolution element."""
    span = float(np.ptp(days))
    return np.arange(1.0 / span, 1.0 / shortest, 1.0 / (oversample * span))


def quadratures(days: np.ndarray, frequency: float) -> np.ndarray:
    phase = 2 * np.pi * frequency * (days - days.mean())
    return np.stack([np.sin(phase), np.cos(phase)], axis=1)


class Scan:
    """The sinusoid statistic at each frequency of a grid, for any number of residual vectors."""

    def __init__(self, marginal: Marginal, grid: np.ndarray, floor: float = 1e-3) -> None:
        self.marginal, self.grid = marginal, grid
        templates = np.hstack([quadratures(marginal.data.days, f) for f in grid])
        white, held = marginal.residue(templates)
        self.left = (white - marginal.columns @ cho_solve(marginal.factor, held)).T * marginal.white
        blocks = [self.left[2 * i : 2 * i + 2] @ templates[:, 2 * i : 2 * i + 2] for i in range(len(grid))]
        self.gram = np.array([(b + b.T) / 2 for b in blocks])
        # The least share of a sinusoid's weight, over its phases, that the timing model and the noise basis leave.
        pairs = white.T.reshape(len(grid), 2, -1)
        self.kept = np.array([eigh(g, w @ w.T, eigvals_only=True)[0] for g, w in zip(self.gram, pairs, strict=True)])
        self.usable = self.kept > floor

    def __call__(self, residual: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(statistic, amplitude in s) at each frequency, NaN where the model leaves nothing of the sinusoid."""
        x = (self.left @ residual).reshape(len(self.grid), 2, -1)
        statistic, amplitude = (np.full((len(self.grid), x.shape[2]), np.nan) for _ in range(2))
        ok = self.usable
        best = np.linalg.solve(self.gram[ok], x[ok])
        statistic[ok] = np.einsum("fij,fij->fj", x[ok], best)
        amplitude[ok] = np.linalg.norm(best, axis=1)
        return statistic, amplitude


def allowed(statistic: np.ndarray, drop: float) -> np.ndarray:
    """The frequencies (first axis) that the data do not exclude: statistic within DROP of the largest one."""
    return np.asarray(statistic >= np.nanmax(statistic, axis=0) - drop)


def named(statistic: np.ndarray, drop: float, oversample: int = 3, least: float = 0.0) -> np.ndarray:
    """True where the largest statistic is over LEAST and every allowed frequency lies within one resolution element of
    it, so that the scan names one period. A grid step is 1/OVERSAMPLE of an element. Without LEAST the scan also names
    1 to 2 percent of pure noise; take the highest statistic that the noise model rarely passes. A frequency that the
    timing model absorbs has no statistic and never stands in the way of a name."""
    places = np.arange(len(statistic))[:, None]
    far = np.abs(places - np.nanargmax(statistic, axis=0)) > oversample
    return np.asarray(~(allowed(statistic, drop) & far).any(axis=0) & (np.nanmax(statistic, axis=0) > least))
