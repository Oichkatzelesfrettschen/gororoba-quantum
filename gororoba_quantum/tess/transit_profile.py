"""Exposure-averaged circular transits with quadratic limb darkening and local baselines."""

from functools import lru_cache
from operator import index

import numpy as np

DAY = 86400.0


def barycentric(midpoints, ra, dec, longitude, latitude, elevation):
    """Convert aware UTC midpoints at an east-positive geodetic site to BJD TDB."""
    if not all(t.utcoffset() is not None and t.utcoffset().total_seconds() == 0 for t in midpoints):
        raise ValueError("UTC midpoints required")
    if not (
        0 <= ra < 360 and abs(dec) <= 90 and abs(longitude) <= 180 and abs(latitude) <= 90 and np.isfinite(elevation)
    ):
        raise ValueError("invalid target or site")
    from astropy import units as u
    from astropy.coordinates import EarthLocation, SkyCoord, solar_system_ephemeris
    from astropy.time import Time
    from astropy.utils import iers

    location = EarthLocation.from_geodetic(longitude * u.deg, latitude * u.deg, elevation * u.m)
    target = SkyCoord(ra, dec, unit="deg", frame="icrs")
    with iers.conf.set_temp("auto_download", False), solar_system_ephemeris.set("builtin"):
        times = Time(midpoints, scale="utc", location=location)
        return (times.tdb + times.light_travel_time(target, kind="barycentric")).jd


@lru_cache(maxsize=8)
def _quadrature(order: int) -> tuple[np.ndarray, np.ndarray]:
    """Only the integration order determines the transformed nodes and weights."""
    x, weights = np.polynomial.legendre.leggauss(order)
    angle = x * np.pi / 2
    nodes = 1 + np.sin(angle)
    factors = weights * np.cos(angle)
    nodes.flags.writeable = factors.flags.writeable = False
    return nodes, factors


def occulted(z, k, limb, order=32):
    """Integrate full and partial stellar annuli, using stellar radius as the unit."""
    z = np.asarray(z, dtype=float)
    a, b = limb
    if not (0 < k < 1 and a >= 0 and a + 2 * b >= 0 and a + b <= 1 and np.isfinite(z).all() and (z >= 0).all()):
        raise ValueError("invalid planet or intensity law")
    lo = np.minimum(abs(z - k), 1)
    hi = np.minimum(z + k, 1)
    full = np.maximum(k - z, 0) ** 2
    core = (1 - a - b) * full + (2 / 3) * (a + 2 * b) * (1 - (1 - full) ** 1.5) - b * (full - full**2 / 2)
    # The sine substitution removes the square-root singularity at each tangency.
    if isinstance(order, (bool, np.bool_)) or index(order) < 1:
        raise ValueError("expected a positive integer quadrature order")
    nodes, factors = _quadrature(index(order))
    r = lo[..., None] + (hi - lo)[..., None] * nodes / 2
    mu = np.sqrt(np.maximum(0, 1 - r * r))
    intensity = 1 - a * (1 - mu) - b * (1 - mu) ** 2
    cos_phi = (r * r + z[..., None] ** 2 - k * k) / np.maximum(2 * r * z[..., None], 1e-100)
    arc = np.arccos(np.clip(cos_phi, -1, 1))
    partial = (hi - lo) / 2 * np.sum(factors * r * intensity * arc, axis=-1)
    return (core + partial) / (1 - a / 3 - b / 6)


def profile(hours, k, scale, impact, period, exposure, limb, dilution=0.0, order=32):
    """Return relative flux. Dilution is the fraction of total light from other sources."""
    if not (0 <= impact < 1 + k < scale and 0 < exposure < period * DAY and 0 <= dilution < 1):
        raise ValueError("invalid transit geometry or exposure")
    phase = 2 * np.pi * (np.asarray(hours)[..., None] / 24 + np.arange(-2, 3) * exposure / (5 * DAY)) / period
    separation = np.sqrt(impact**2 + (scale**2 - impact**2) * np.sin(phase) ** 2)
    loss = occulted(separation, k, limb, order)
    return 1 - (1 - dilution) * np.where(np.cos(phase) > 0, loss, 0).mean(axis=-1)


def fit(hours, flux, error, period, exposure, *, impact, scale, limb, dilution=0.0, degree=1, free_scale=False):
    """Fit one event near hour zero. Return conditional errors from time-clustered scores."""
    t, y, sigma = (np.asarray(a, dtype=float) for a in (hours, flux, error))
    if t.ndim != 1 or t.shape != y.shape or y.shape != sigma.shape or degree not in (0, 1, 2):
        raise ValueError("invalid data dimensions or baseline")
    if (
        not all(np.isfinite(x).all() for x in (t, y, sigma))
        or np.any(np.diff(t) <= 0)
        or min(y.min(), sigma.min()) <= 0
    ):
        raise ValueError("invalid times, flux or errors")
    if min(np.sum(t < -2), np.sum(t > 2)) < 10 or np.sum(abs(t) < 1) < 35:
        raise ValueError("insufficient coverage")
    norm = np.median(y[abs(t) > 2])
    design = np.polynomial.polynomial.polyvander(t / 3.5, degree)
    initial = [0.0, 0.15, 1.0] + [0.0] * degree
    lower = [-0.6, 0.01, 0.7] + [-0.3] * degree
    upper = [0.6, 0.35, 1.3] + [0.3] * degree
    if free_scale:
        initial.append(scale)
        lower.append(3.0)
        upper.append(12.0)

    def residual(p):
        shape = profile(t - p[0], p[1], p[-1] if free_scale else scale, impact, period, exposure, limb, dilution)
        return (shape * (design @ p[2 : 3 + degree]) * norm - y) / sigma

    from scipy.optimize import least_squares

    out = least_squares(residual, initial, bounds=(lower, upper), x_scale="jac")
    if not out.success or np.any(out.active_mask) or np.linalg.matrix_rank(out.jac) < len(initial):
        raise ValueError("unidentified or boundary solution")
    p = out.x
    radius = p[1]
    fitted_scale = p[-1] if free_scale else scale
    influence = np.linalg.pinv(out.jac) * out.fun
    errors = {}
    for minutes in (10, 20, 40):
        labels = np.floor(t * 60 / minutes).astype(int)
        scores = np.array([influence[:, labels == label].sum(axis=1) for label in np.unique(labels)])
        errors[str(minutes)] = (np.linalg.norm(scores, axis=0) * np.sqrt(len(scores) / (len(scores) - 1))).tolist()
    duration = 24 * period / np.pi * np.arcsin(np.sqrt(((1 + radius) ** 2 - impact**2) / (fitted_scale**2 - impact**2)))
    return dict(
        offset_hours=p[0],
        radius_ratio=radius,
        scale=fitted_scale,
        duration_hours=duration,
        depth=1 - profile(0, radius, fitted_scale, impact, period, exposure, limb, dilution),
        baseline=p[2 : 3 + degree].tolist(),
        rms_ppm=np.sqrt(np.mean((out.fun * sigma / norm) ** 2)) * 1e6,
        cluster_se=errors,
        n=len(t),
    )


def ephemeris(cycles, midpoints, timing_errors=None):
    """Fit a linear clock at the weighted mean cycle. Residuals set the variance scale."""
    c, t = (np.asarray(v, dtype=float) for v in (cycles, midpoints))
    if (
        c.ndim != 1
        or t.shape != c.shape
        or len(c) < 4
        or not np.isfinite(c).all()
        or not np.isfinite(t).all()
        or np.any(c != np.floor(c))
        or np.any(np.diff(c) <= 0)
        or np.any(np.diff(t) <= 0)
    ):
        raise ValueError("expected at least four ordered, distinct cycles and times")
    sigma = np.ones_like(c) if timing_errors is None else np.asarray(timing_errors, dtype=float)
    if sigma.shape != c.shape or not np.isfinite(sigma).all() or np.any(sigma <= 0):
        raise ValueError("expected one positive timing error per visit")
    w = (sigma.min() / sigma) ** 2
    center = np.average(c, weights=w)
    epoch = np.average(t, weights=w)
    x = c - center
    information = w @ (x * x)
    if information <= 0:
        raise ValueError("insufficient weighted baseline")
    leverage = w * (1 / w.sum() + x**2 / information)
    if np.any(leverage >= 1):
        raise ValueError("singular deleted fit")
    period = (w * x) @ (t - epoch) / information
    residual = (t - epoch) - period * x
    scatter = np.sqrt(w @ (residual**2) / (len(t) - 2))
    return dict(
        cycle=center,
        epoch=epoch,
        period_days=period,
        epoch_se_seconds=scatter * DAY / np.sqrt(w.sum()),
        period_se_seconds=scatter * DAY / np.sqrt(information),
        residual_seconds=(residual * DAY).tolist(),
        held_out_seconds=(DAY * residual / (1 - leverage)).tolist(),
    )


def physical(radius_ratio, scale, period_days, solar_radii):
    """Infer a planet radius and circular stellar density in the negligible planet mass limit."""
    from astropy.constants import G, R_jup, R_sun

    if not (
        0 < radius_ratio < 1
        and scale > 1 + radius_ratio
        and period_days > 0
        and solar_radii > 0
        and np.isfinite([scale, period_days, solar_radii]).all()
    ):
        raise ValueError("unphysical scale")
    return dict(
        jupiter_radii=radius_ratio * solar_radii * R_sun.value / R_jup.value,
        stellar_kg_m3=3 * np.pi * scale**3 / (G.value * (period_days * DAY) ** 2),
    )
