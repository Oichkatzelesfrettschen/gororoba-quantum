"""Link two TESS detections by one bound orbit: Lambert's problem over two distances, judged by the mean motions.

A detection is a direction from TESS at the middle of a sector and a mean motion across it. Two directions and two
distances fix two places in space, and one orbit joins them in the time between. Its motion in each sector is then
predicted, two components each, and compared with the four measured ones. Two unknowns are fitted, so two degrees of
freedom remain. The method is that of Han et al. 2026 (arXiv 2611.18452, section 2.4).

Places are barycentric, in au and equatorial axes, and times are in days. An orbit is a two-body one about the
barycenter with the mass of the Sun and planets. The light leaves a body its distance over the speed of light before it
is seen.

The search covers distances of 13.5 to 1,000 au at the first sector and arcs that are a small part of a turn. Directions
at the celestial poles have no east, and orbits far inside 15 au overflow the series, so both give NaN and no link.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import NamedTuple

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


class Search(NamedTuple):
    """Where `link` looks: starting distances in au, radial speeds over the bound range, steps of distance, and whether
    the orbits outside the limits of `allowed` are passed over."""

    starts: tuple[float, ...] = STARTS
    speeds: int = 21
    steps: int = 41
    limits: bool = True


SEARCH = Search()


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
    u: np.ndarray,
    measured: np.ndarray,
    sigma: float,
    sectors: tuple[Sector, Sector],
    limit: float = 4.0,
    search: Search = SEARCH,
) -> tuple[np.ndarray, np.ndarray]:
    """Least chi-square of an allowed orbit for each pair, infinite where none is found, and its [1 / distance, speed].

    u is [pair, sector, axis], measured [pair, 4] in arcsec a day. Over a short arc the orbit of least chi-square is
    often one the limits refuse, while allowed ones lie beside it under the level. So each of a row of radial speeds
    gets its own best distance, the distances about it that can stay under twice the root of the limit are all tried,
    and finer grids about the best allowed one follow."""

    def chi(x: np.ndarray, lines: np.ndarray, rates: np.ndarray) -> np.ndarray:
        return (motions(x, lines, sectors) - rates) / sigma

    def bounded(x: np.ndarray) -> np.ndarray:
        inverse = np.clip(x[..., 0], 1.0 / FAR, 1.0 / NEAR)
        # the heliocentric distance is an au more or less, which the margin of 5 percent covers
        fastest = 1.05 * np.sqrt(2.0 * GM * inverse)
        return np.stack([inverse, np.clip(x[..., 1], -fastest, fastest)], -1)

    n = len(u)
    best, where = np.full(n, np.inf), np.full((n, 2), np.nan)

    def keep(x: np.ndarray) -> np.ndarray:
        """Try starts [pair, start, 2] and hold the best allowed one; returns their misfits."""
        shape = (n, x.shape[1])
        lines = np.broadcast_to(u[:, None], (*shape, 2, 3))
        miss = chi(x, lines, np.broadcast_to(measured[:, None], (*shape, 4)))
        r, v, *_ = orbit(x, lines, sectors)
        score = np.where(allowed(r, v) if search.limits else True, (miss * miss).sum(-1), np.inf)
        score = np.where(np.isfinite(score), score, np.inf)
        at = score.argmin(1)
        low = score[np.arange(n), at]
        better = low < best
        best[better], where[better] = low[better], x[np.arange(n), at][better]
        return miss

    # one best distance for each distance of the ladder and each speed, by Newton steps in the inverse distance
    share = np.linspace(-1.0, 1.0, search.speeds)
    start = np.array([(1.0 / d, f * np.sqrt(2.0 * GM / d)) for d in search.starts for f in share])
    x = bounded(np.broadcast_to(start, (n, *start.shape)).copy())
    step = np.array([1e-6, 0.0])
    for _ in range(5):
        miss = keep(x)
        slope = (keep(x + step) - miss) / step[0]
        steep = np.maximum((slope * slope).sum(-1), 1e-300)
        move = np.zeros_like(x)
        move[..., 0] = (slope * miss).sum(-1) / steep
        x = bounded(x - np.nan_to_num(move))
    # the best start of each speed, and the distances about it that can hold an allowed orbit under the limit
    miss = keep(x)
    cost = np.nan_to_num((miss * miss).sum(-1), nan=np.inf).reshape(n, len(search.starts), search.speeds)
    pick = cost.argmin(1)
    grid = x.reshape(n, len(search.starts), search.speeds, 2)
    line = np.take_along_axis(grid, pick[:, None, :, None], axis=1)[:, 0]
    width = np.take_along_axis(np.sqrt(steep).reshape(cost.shape), pick[:, None], axis=1)[:, 0]
    spread = np.minimum(2.0 * np.sqrt(limit) / width, 0.02)
    across = np.linspace(-1.0, 1.0, search.steps)
    near = np.repeat(line[:, :, None], search.steps, axis=2)
    near[..., 0] += spread[..., None] * across
    keep(bounded(near.reshape(n, -1, 2)))
    # finer grids about the best allowed orbit
    size = np.stack([np.median(spread, axis=1) * (across[1] - across[0]), 0.001 * np.ones(n)], -1)
    size[:, 1] = np.nan_to_num(np.sqrt(2.0 * GM * where[:, 0]), nan=0.0) * (share[1] - share[0])
    offsets = np.stack(np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 9), indexing="ij"), -1).reshape(-1, 2)
    for _ in range(5):
        center = np.where(np.isfinite(where), where, 1.0 / FAR)
        keep(bounded(center[:, None] + size[:, None] * offsets))
        size = size * 0.4
    # Newton steps in both from there, which end at the least misfit where that orbit is allowed
    x = np.where(np.isfinite(where), where, 1.0 / FAR)[:, None]
    for _ in range(6):
        miss = keep(x)
        slopes = np.stack([(keep(x + d) - miss) / d.sum() for d in np.diag([1e-6, 1e-7])], -1)
        normal = np.einsum("...ki,...kj->...ij", slopes, slopes)
        scale = np.sqrt(np.einsum("...ii->...i", normal)) + 1e-300
        normal = normal / (scale[..., None] * scale[..., None, :]) + 1e-9 * np.eye(2)
        pull = np.einsum("...ki,...k->...i", slopes, miss) / scale
        x = bounded(x - np.nan_to_num(np.linalg.solve(normal, pull[..., None])[..., 0] / scale))
    keep(x)
    return best, where
