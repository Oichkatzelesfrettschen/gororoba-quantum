"""Link two TESS detections by one bound orbit: Lambert's problem over two distances, judged by the mean motions.

A detection is a direction from TESS at the middle of a sector and a mean motion across it. Two directions and two
distances fix two places in space, and one orbit joins them in the time between. Its motion in each sector is then
predicted, two components each, and compared with the four measured ones. Two unknowns are fitted, so two degrees of
freedom remain. The method is that of Han et al. 2026 (arXiv 2611.18452, section 2.4).

Places are barycentric, in au and equatorial axes, and times are in days. An orbit is a two-body one about the
barycenter with the mass of the Sun and planets. The light leaves a body its distance over the speed of light before it
is seen.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

GM = 2.959122082855911e-4 * 1.0013419  # Sun and planets, au^3 / day^2
LIGHT = 173.1446326846693  # au / day
AS = 180.0 * 3600.0 / np.pi
POLE = np.array([0.0, -np.sin(np.radians(23.4392911)), np.cos(np.radians(23.4392911))])  # of the ecliptic
STARTS = (22.0, 32.0, 45.0, 65.0, 100.0, 180.0)  # au
SPEEDS = (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9)  # radial speed at the first place, over the escape speed there
NEAR, FAR = 13.5, 1000.0  # au from TESS


@dataclass(frozen=True)
class Sector:
    """The times of a sector about its middle, and TESS at those times; the middle one is the epoch of a detection."""

    times: np.ndarray
    observer: np.ndarray

    @property
    def middle(self) -> int:
        return len(self.times) // 2


def stumpff(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """c2 and c3 of the universal variable, by their series; |z| stays below 1 for arcs of years beyond 15 au."""
    c2, c3 = np.zeros_like(z), np.zeros_like(z)
    a, b = 0.5, 1.0 / 6.0
    power = np.ones_like(z)
    for k in range(10):
        c2, c3 = c2 + a * power, c3 + b * power
        a, b = -a / ((2 * k + 3) * (2 * k + 4)), -b / ((2 * k + 4) * (2 * k + 5))
        power = power * z
    return c2, c3


def propagate(r: np.ndarray, v: np.ndarray, dt: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Place and velocity a time dt later on the two-body orbit; the arrays broadcast over their leading axes."""
    root, far = np.sqrt(GM), np.linalg.norm(r, axis=-1)
    along = (r * v).sum(-1) / root
    alpha = 2.0 / far - (v * v).sum(-1) / GM
    x = root * dt / far
    for _ in range(8):
        c2, c3 = stumpff(alpha * x * x)
        miss = along * x * x * c2 + (1.0 - alpha * far) * x**3 * c3 + far * x - root * dt
        slope = along * x * (1.0 - alpha * x * x * c3) + (1.0 - alpha * far) * x * x * c2 + far
        x = x - miss / slope
    c2, c3 = stumpff(alpha * x * x)
    f, g = 1.0 - x * x * c2 / far, dt - x**3 * c3 / root
    out = f[..., None] * r + g[..., None] * v
    away = np.linalg.norm(out, axis=-1)
    df, dg = root / (away * far) * x * (alpha * x * x * c3 - 1.0), 1.0 - x * x * c2 / away
    return out, df[..., None] * r + dg[..., None] * v


def lambert(r1: np.ndarray, r2: np.ndarray, dt: np.ndarray) -> np.ndarray:
    """The velocity at r1 that reaches r2 after dt, for an arc that is a small part of a turn."""
    v = (r2 - r1) / dt[..., None]
    for _ in range(12):
        v = v + (r2 - propagate(r1, v, dt)[0]) / dt[..., None]
    return v


def frame(line: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """East and north at a direction."""
    east = np.stack([-line[..., 1], line[..., 0], np.zeros_like(line[..., 0])], -1)
    east = east / np.linalg.norm(east, axis=-1, keepdims=True)
    return east, np.cross(line, east)


def motion(lines: np.ndarray, sector: Sector) -> np.ndarray:
    """Mean motion in arcsec a day, east and north, of directions [..., time, axis] on the plane at the middle one."""
    base = lines[..., sector.middle, :]
    east, north = frame(base)
    depth = (lines * base[..., None, :]).sum(-1)
    plane = np.stack([(lines * e[..., None, :]).sum(-1) / depth for e in (east, north)], -1) * AS
    t = sector.times - sector.times.mean()
    slope: np.ndarray = (plane * t[:, None]).sum(-2) / (t * t).sum()
    return slope


def seen(r: np.ndarray, v: np.ndarray, sector: Sector, distance: np.ndarray) -> np.ndarray:
    """Directions from TESS over a sector of a body at r, with velocity v, when its light of mid-sector leaves it."""
    t = sector.times - sector.times[sector.middle]
    away = np.broadcast_to(distance[..., None], (*distance.shape, len(t)))
    for _ in range(2):
        path, _ = propagate(r[..., None, :], v[..., None, :], t - (away - distance[..., None]) / LIGHT)
        lines = path - sector.observer
        away = np.linalg.norm(lines, axis=-1)
    return lines / away[..., None]


def orbit(x: np.ndarray, u: np.ndarray, sectors: tuple[Sector, Sector]) -> tuple[np.ndarray, ...]:
    """Places and velocities at both sectors, and both distances.

    x holds 1 / distance at the first sector and the body's own radial speed between the two; the part of the change
    in distance that TESS makes by moving with the Earth is taken out of the second, so it stays under escape speed."""
    first, second = sectors
    dt = second.times[second.middle] - first.times[first.middle]
    near = 1.0 / x[..., 0]
    moved = second.observer[second.middle] - first.observer[first.middle]
    far = np.maximum(near + x[..., 1] * dt - (u.sum(-2) * moved).sum(-1) / 2.0, 1.0)
    r1 = first.observer[first.middle] + near[..., None] * u[..., 0, :]
    r2 = second.observer[second.middle] + far[..., None] * u[..., 1, :]
    gone = dt - (far - near) / LIGHT
    v1 = lambert(r1, r2, gone)
    return r1, v1, r2, propagate(r1, v1, gone)[1], near, far


def motions(x: np.ndarray, u: np.ndarray, sectors: tuple[Sector, Sector]) -> np.ndarray:
    r1, v1, r2, v2, near, far = orbit(x, u, sectors)
    return np.concatenate(
        [motion(seen(r1, v1, sectors[0], near), sectors[0]), motion(seen(r2, v2, sectors[1], far), sectors[1])], -1
    )


def allowed(r: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Bound and prograde, eccentricity under 0.9, perihelion beyond 15 au, inclination under 60 degrees."""
    far = np.linalg.norm(r, axis=-1)
    alpha = 2.0 / far - (v * v).sum(-1) / GM
    h = np.cross(r, v)
    bend = np.linalg.norm(np.cross(v, h) / GM - r / far[..., None], axis=-1)
    nearest = (h * h).sum(-1) / GM / (1.0 + bend)
    tilt = (h @ POLE) / np.linalg.norm(h, axis=-1)
    good: np.ndarray = (alpha > 0) & (bend < 0.9) & (nearest > 15.0) & (tilt > 0.5)
    return good


def reach(u: np.ndarray, measured: np.ndarray, sectors: tuple[Sector, Sector]) -> np.ndarray:
    """The least misfit of the ladder of starts for each pair, in arcsec a day; a pair far from it has no orbit."""
    start = ladder()
    lines = np.broadcast_to(u[:, None], (len(u), len(start), 2, 3))
    miss = motions(np.broadcast_to(start, (len(u), *start.shape)), lines, sectors) - measured[:, None]
    least: np.ndarray = np.nan_to_num(np.sqrt((miss * miss).sum(-1)), nan=np.inf).min(1)
    return least


def ladder() -> np.ndarray:
    return np.array([(1.0 / d, f * np.sqrt(2.0 * GM / d)) for d in STARTS for f in SPEEDS])


def link(
    u: np.ndarray, measured: np.ndarray, sigma: float, sectors: tuple[Sector, Sector]
) -> tuple[np.ndarray, np.ndarray]:
    """Least chi-square of an allowed orbit for each pair, infinite where none is found, and its [1 / distance, speed].

    u is [pair, sector, axis], measured [pair, 4] in arcsec a day. Each radial speed of a fixed ladder gets its own
    best distance; the best of those start the fit of both."""

    def chi(x: np.ndarray, lines: np.ndarray, rates: np.ndarray) -> np.ndarray:
        return (motions(x, lines, sectors) - rates) / sigma

    def bounded(x: np.ndarray) -> np.ndarray:
        dt = sectors[1].times[sectors[1].middle] - sectors[0].times[sectors[0].middle]
        inverse = np.clip(x[..., 0], 1.0 / FAR, 1.0 / NEAR)
        # the heliocentric distance is an au more or less, which the margin of 5 percent covers
        speed = 1.05 * np.sqrt(2.0 * GM * inverse)
        return np.stack([inverse, np.clip(x[..., 1], np.maximum(-speed, (NEAR - 1.0 / inverse) / dt), speed)], -1)

    n = len(u)
    start = ladder()
    x = np.broadcast_to(start, (n, *start.shape)).copy()
    lines, rates = (
        np.broadcast_to(u[:, None], (n, len(start), 2, 3)),
        np.broadcast_to(measured[:, None], (n, len(start), 4)),
    )
    x = bounded(x)
    best, where = np.full(n, np.inf), np.full((n, 2), np.nan)

    def keep(x: np.ndarray, miss: np.ndarray) -> None:
        r, v, *_ = orbit(x, lines, sectors)
        score = np.where(allowed(r, v), (miss * miss).sum(-1), np.inf)
        at = score.argmin(1)
        low = score[np.arange(n), at]
        better = low < best
        best[better], where[better] = low[better], x[np.arange(n), at][better]

    step = np.array([1e-6, 1e-7])
    for both in (False,) * 4 + (True,) * 6:
        miss = chi(x, lines, rates)
        keep(x, miss)
        slopes = np.stack([(chi(x + step * e, lines, rates) - miss) / step[k] for k, e in enumerate(np.eye(2))], -1)
        if both:
            normal = np.einsum("...ki,...kj->...ij", slopes, slopes)
            scale = np.sqrt(np.einsum("...ii->...i", normal)) + 1e-300
            normal = normal / (scale[..., None] * scale[..., None, :]) + 1e-9 * np.eye(2)
            pull = np.einsum("...ki,...k->...i", slopes, miss) / scale
            move = np.linalg.solve(normal, pull[..., None])[..., 0] / scale
        else:
            move = np.zeros_like(x)
            move[..., 0] = (slopes[..., 0] * miss).sum(-1) / (slopes[..., 0] ** 2).sum(-1)
        x = bounded(x - np.nan_to_num(move))
    keep(x, chi(x, lines, rates))
    return best, where
