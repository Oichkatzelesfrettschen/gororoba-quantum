"""Directional uncertainty for masked fields and irregular moving-source stamps."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares
from scipy.signal import fftconvolve

from . import pixel_localization as px


@dataclass(frozen=True)
class Projection:
    influence: np.ndarray
    nominal: np.ndarray
    covariance: np.ndarray
    condition: float
    effective_rank: float

    @property
    def inflation(self) -> np.ndarray:
        return np.sqrt(self.covariance.diagonal() / self.nominal.diagonal())


def project(
    jacobian: np.ndarray, sigma: np.ndarray, action: Callable[[np.ndarray], np.ndarray], *, interior: bool
) -> Projection:
    """Include nuisance columns. The action multiplies raw data covariance by all influence columns."""
    j, s = np.asarray(jacobian, float), np.asarray(sigma, float)
    if not interior or j.ndim != 2 or not 0 < j.shape[1] <= len(j) or s.shape != (len(j),):
        raise ValueError("need an interior fit and a tall design with one deviation per observation")
    if not (np.isfinite(j).all() and np.isfinite(s).all() and (s > 0).all()):
        raise ValueError("invalid design or scale")
    u, singular, vt = np.linalg.svd(j / s[:, None], full_matrices=False)
    if singular[-1] <= singular[0] * max(j.shape) * np.finfo(float).eps:
        raise ValueError("rank deficient weighted design")
    inverse = (vt.T / singular) @ u.T
    influence = inverse / s
    applied = np.asarray(action(influence.T), float)
    if applied.shape != influence.T.shape or not np.isfinite(applied).all():
        raise ValueError("invalid covariance action")
    cov = influence @ applied
    if not np.isfinite(cov).all() or not np.allclose(cov, cov.T, atol=1e-12, rtol=1e-8):
        raise ValueError("asymmetric or nonfinite projected covariance")
    cov = (cov + cov.T) / 2
    if np.linalg.eigvalsh(cov)[0] <= 0:
        raise ValueError("degenerate projected covariance")
    power = (singular / singular[0]) ** 2
    return Projection(
        influence,
        inverse @ inverse.T,
        cov,
        float(singular[0] / singular[-1]),
        float(power.sum() ** 2 / (power @ power)),
    )


def spatial_action(mask: np.ndarray, kernel: np.ndarray) -> Callable[[np.ndarray], np.ndarray]:
    """Apply a centered stationary covariance on the retained pixels with zero extension."""
    if (
        mask.ndim != 2
        or mask.dtype != bool
        or not mask.any()
        or kernel.ndim != 2
        or any(n % 2 == 0 for n in kernel.shape)
    ):
        raise ValueError("need a nonempty support and an odd covariance kernel")
    if not np.isfinite(kernel).all() or not np.allclose(kernel, kernel[::-1, ::-1]):
        raise ValueError("invalid lag symmetry")

    def apply(columns: np.ndarray) -> np.ndarray:
        field = np.zeros((*mask.shape, columns.shape[1]))
        field[mask] = columns
        return fftconvolve(field, kernel[:, :, None], mode="same", axes=(0, 1))[mask]

    return apply


def empirical_kernel(residual: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """Fixed denominator keeps the autocorrelation positive semidefinite. Missing pairs attenuate long lags."""
    if keep.dtype != bool or residual.ndim != 2 or residual.shape != keep.shape or keep.sum() < 2:
        raise ValueError("insufficient residual support")
    samples = residual[keep]
    if not np.isfinite(samples).all() or np.ptp(samples) == 0:
        raise ValueError("invalid residuals")
    field = np.zeros(keep.shape)
    field[keep] = samples - samples.mean()
    return fftconvolve(field, field[::-1, ::-1]) / len(samples)


def innovations(times: np.ndarray, cadence: float, rho: float) -> np.ndarray:
    """Whiten stationary unit variance noise with correlation rho per cadence."""
    t = np.asarray(times, float)
    if t.ndim != 1 or len(t) < 2 or not np.isfinite(t).all() or not np.all(np.diff(t) > 0):
        raise ValueError("need increasing exposure times")
    if not 0 <= rho < 1 or not 0 < cadence < np.inf:
        raise ValueError("invalid correlation or cadence")
    if rho == 0:
        return np.eye(len(t))
    exponents = np.log(rho) * np.diff(t) / cadence
    scale = 1 / np.sqrt(-np.expm1(2 * exponents))
    return np.diag(np.r_[1, scale]) - np.diag(np.exp(exponents) * scale, -1)


def contrast(white: np.ndarray) -> np.ndarray:
    """Project off the transformed constant along one axis of a separable design."""
    column = white.sum(axis=1)
    return white - np.outer(column, column @ white) / (column @ column)


def motion_fit(
    images: np.ndarray, path: np.ndarray, times: np.ndarray, cadence: float, rho: float, spatial: np.ndarray
):
    """Fit a correction to a pixel path on a fixed rectangle. Reject boundary and rank failures."""
    frames, seed = np.asarray(images, float), np.asarray(path, float)
    if frames.ndim != 3 or len(times) != len(frames) or seed.shape != (len(times), 2):
        raise ValueError("misaligned stamps")
    n, h, w = frames.shape
    if spatial.shape != (h * w, h * w) or not np.isfinite(spatial).all() or not np.allclose(spatial, spatial.T):
        raise ValueError("invalid pixel covariance")
    if not np.isfinite(frames).all() or not np.isfinite(seed).all():
        raise ValueError("nonfinite pixel or position")
    left = contrast(innovations(times, cadence, rho))
    right = contrast(np.linalg.solve(np.linalg.cholesky(spatial), np.eye(h * w)))
    dt = times - np.mean(times)
    x, y = np.arange(w) - seed[:, 0, None], np.arange(h) - seed[:, 1, None]
    data = left @ frames.reshape(n, -1) @ right.T

    def model(p):
        return left @ px.source_model(p, x, y, dt) @ right.T

    def slopes(p):
        # The original centering subtracts only nuisance terms annihilated by these contrasts.
        planes = px.source_model(p, x, y, dt, derivative=True).T.reshape(6, n, h * w)
        return (left @ planes @ right.T).reshape(6, -1).T

    initial = np.array([0.0, 0.0, 0.0, 0.0, 1.0, 0.9])
    template = model(initial)
    power = np.sum(template**2)
    if power <= np.finfo(float).eps:
        raise ValueError("static template")
    initial[4] = max(0.0, float(np.sum(template * data) / power))
    fit = least_squares(
        lambda p: (model(p) - data).ravel(), initial, jac=slopes, bounds=(px.LOWER, px.UPPER), max_nfev=60
    )
    dof = (n - 1) * (h * w - 1) - 6
    interior = (
        fit.success
        and not fit.active_mask.any()
        and np.all(fit.x > px.LOWER + 1e-7)
        and np.all(fit.x < px.UPPER - 1e-7)
    )
    stats = px.curvature(fit.jac, 2 * fit.cost, dof, interior=bool(interior))
    return fit.x, stats


def null_limits(trials: int) -> tuple[float, float]:
    """Minimum exchangeable rank p and 95% upper probability after zero independent flags."""
    if type(trials) is not int or trials <= 0:
        raise ValueError("need a positive trial count")
    return 1 / (trials + 1), float(-np.expm1(np.log(0.05) / trials))


def clipped_ceiling(weights: np.ndarray, clip: float) -> float:
    """Maximum normalized clipped score for the supplied nonnegative exposures."""
    w = np.asarray(weights, float)
    if w.ndim != 1 or not np.isfinite(w).all() or (w < 0).any() or not (w > 0).any() or not 0 < clip < np.inf:
        raise ValueError("invalid weights or clipping threshold")
    relative = np.sqrt(w / w.max())
    return float(clip * relative.sum() / np.linalg.norm(relative))
