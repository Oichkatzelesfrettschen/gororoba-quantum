"""Trailing loss and track curvature of fast-moving sources over a TESS full-frame cadence, as an analytic table.

Usage:
    fast_mover_trailing.py [OUT]

OUT defaults to fast-movers/trailing-table.tsv beside this file. The run takes no random input and writes the same
bytes each time on one machine.

Geometry. TESS looks away from the Sun, so a source at heliocentric distance r lies at opposition (geocentric
distance r - 1 au, line of sight along the Sun-Earth line) or, at the bounding case, at quadrature (geocentric
distance sqrt(r^2 - 1) au, line of sight perpendicular to it). Earth moves on a circular orbit of 1 au with the speed
sqrt(GM / 1 au); the velocity of TESS about Earth (a 13.7 day orbit of a few tens of Earth radii) is left out, so the
sagitta columns bound the heliocentric-parallax curvature alone. The apparent rate is the part of the body's velocity
relative to Earth that is perpendicular to the line of sight, over the geocentric distance. The heliocentric velocity
of the body runs over the disk of radius sqrt(2 GM / r) perpendicular to the line of sight, so the rate runs from
max(0, c - R) / delta to (c + R) / delta, with c the Earth speed perpendicular to the line of sight and R the escape
speed.

Trailing loss. A source of unit flux trailed uniformly over L pixels in a Gaussian PSF of width sigma gives the image
I = G convolved with a uniform segment. The point-source matched filter has peak S/N proportional to <G, I> /
sqrt(<G, G>), the filter matched to the trail <I, I> / sqrt(<I, I>), both relative to an untrailed source of equal
flux under the point filter, whose S/N is sqrt(<G, G>). With u = L / (4 sigma) and v = L / (2 sigma),
    point fraction   = sqrt(pi) erf(u) / (2 u),
    trailed fraction = sqrt(sqrt(pi) erf(v) / v - (1 - exp(-v^2)) / v^2).
Both closed forms are checked here against numerical integration of the images.

PSF width. sigma = 0.8 pixel is the Gaussian kernel of Han, Audenaert, Shporer, Muthukrishna and Ricker (arXiv
2611.18452v1, Section 2), quoted in detection-budget.md. The second moment of the 225 ePSF tiles of the stage 2 grid
(scratch grids.npy, 23 by 23 samples at half-pixel spacing, negatives clipped) gives a median per-axis width of 1.02
pixel inside the 11 pixel window, so 1.0 pixel is tabulated as the wide-PSF sensitivity.
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
from tess.blind_search import (  # noqa: E402
    ARCSEC_PER_RAD,
    AU_KM,
    GM_SUN_KM3_S2,
    escape_speed_au_day,
)

PIXEL_ARCSEC = 21.0
RADII_AU = (2.0, 3.0, 5.0, 9.0, 15.0, 20.0, 30.0)
GEOMETRIES = ("opposition", "quadrature")
CADENCES_MIN = (30.0, 180.0)
SIGMAS_PX = (0.8, 1.0)
SECTOR_DAYS = 25.0
HALF_STEPS = 100
SPEED_FRACTIONS = (0.0, 0.25, 0.5, 0.75, 1.0)
ANGLES = 16
GM_AU3_DAY2 = GM_SUN_KM3_S2 * 86_400.0**2 / AU_KM**3
EARTH_SPEED_AU_DAY = math.sqrt(GM_AU3_DAY2)
CLOSED_FORM_TOLERANCE = 1e-3
HEADER = (
    "r_au",
    "geometry",
    "cadence_min",
    "sigma_px",
    "delta_au",
    "rate_min_arcsec_h",
    "rate_max_arcsec_h",
    "trail_min_px",
    "trail_max_px",
    "point_fraction_at_min",
    "point_fraction_at_max",
    "trailed_fraction_at_min",
    "trailed_fraction_at_max",
    "sagitta_cadence_px_max",
    "sagitta_sector_px_max",
    "sagitta_sector_px_stationary",
    "linear_residual_cadence_px_max",
    "linear_residual_sector_px_max",
    "linear_residual_sector_px_stationary",
)


def point_fraction(length_px, sigma_px):
    """Peak S/N kept by the point-source filter against a source trailed over length_px."""
    u = length_px / (4.0 * sigma_px)
    return 1.0 if u == 0.0 else math.sqrt(math.pi) * math.erf(u) / (2.0 * u)


def trailed_fraction(length_px, sigma_px):
    """Peak S/N kept by the filter matched to the trail."""
    v = length_px / (2.0 * sigma_px)
    if v == 0.0:
        return 1.0
    return math.sqrt(math.sqrt(math.pi) * math.erf(v) / v - (1.0 - math.exp(-v * v)) / (v * v))


def trail_image_fractions(length_px, sigma_px, angle, step_px, samples):
    """The two fractions from sums over a pixel lattice of step_px, the trail built from midpoint shifts."""
    half = length_px / 2.0 + 7.0 * sigma_px
    axis = np.arange(-half, half + step_px, step_px)
    shifts = (np.arange(samples) + 0.5) / samples * length_px - length_px / 2.0

    def gauss(x):
        return np.exp(-(x * x) / (2.0 * sigma_px**2)) / math.sqrt(2.0 * math.pi * sigma_px**2)

    point = np.outer(gauss(axis), gauss(axis))
    trail = np.zeros_like(point)
    for s in shifts:
        trail += np.outer(gauss(axis - s * math.sin(angle)), gauss(axis - s * math.cos(angle)))
    trail /= samples
    gg, gi, ii = (point * point).sum(), (point * trail).sum(), (trail * trail).sum()
    return gi / gg, math.sqrt(ii / gg)


def check_closed_forms():
    """Assert both closed forms against the lattice sums at three lengths and two trail angles."""
    worst = 0.0
    for sigma in SIGMAS_PX:
        for length in (0.5, 2.0, 6.0):
            for angle in (0.0, math.radians(30.0)):
                point, trailed = trail_image_fractions(length, sigma, angle, 0.05, 400)
                worst = max(
                    worst, abs(point - point_fraction(length, sigma)), abs(trailed - trailed_fraction(length, sigma))
                )
    if worst >= CLOSED_FORM_TOLERANCE:
        raise AssertionError(f"closed form differs from the lattice sum by {worst:.3e}")
    return worst


def geometry(r_au, name, side):
    """Return the body position at mid-epoch, the unit line of sight and the two tangent unit vectors.

    side is +1 or -1: the sign of the line of sight at quadrature (ahead of or behind Earth on its orbit).
    """
    z = np.array([0.0, 0.0, 1.0])
    if name == "opposition":
        los = np.array([1.0, 0.0, 0.0])
        position = np.array([r_au, 0.0, 0.0])
    else:
        if r_au <= 1.0:
            raise ValueError("quadrature needs r > 1 au")
        los = np.array([0.0, float(side), 0.0])
        position = np.array([1.0, side * math.sqrt(r_au * r_au - 1.0), 0.0])
    return position, los, np.cross(z, los), z


def earth_position(t_days):
    """Earth on a circular orbit of 1 au at t days from mid-epoch, at (1, 0, 0) with velocity (0, v, 0) at t = 0."""
    w = EARTH_SPEED_AU_DAY * np.asarray(t_days)
    return np.stack([np.cos(w), np.sin(w), np.zeros_like(w)], axis=-1)


def rk4_track(position, velocities, span_days):
    """Heliocentric positions (steps, bodies, 3) of bodies on Kepler orbits, from -span/2 to +span/2."""
    dt = span_days / 2.0 / HALF_STEPS

    def acceleration(x):
        return -GM_AU3_DAY2 * x / np.linalg.norm(x, axis=-1, keepdims=True) ** 3

    def run(h):
        x = np.tile(position, (len(velocities), 1))
        v = velocities.copy()
        out = [x.copy()]
        for _ in range(HALF_STEPS):
            k1x, k1v = v, acceleration(x)
            k2x, k2v = v + 0.5 * h * k1v, acceleration(x + 0.5 * h * k1x)
            k3x, k3v = v + 0.5 * h * k2v, acceleration(x + 0.5 * h * k2x)
            k4x, k4v = v + h * k3v, acceleration(x + h * k3x)
            x = x + h / 6.0 * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
            v = v + h / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
            out.append(x.copy())
        return np.array(out)

    return np.concatenate([run(-dt)[:0:-1], run(dt)], axis=0)


def track_deviations(bodies, e1, e2, span_days):
    """Sagitta and linear-motion residual in pixels of the apparent track of each body (steps, bodies, 3).

    The sagitta is the largest distance of the track from the chord between its ends, which is zero when the body
    and Earth move in one plane (a track along the ecliptic). The linear residual is the largest distance between the
    track and the position at the same time of uniform motion along that chord, the quantity a shift-and-stack along
    straight tracks of constant speed leaves unmatched.
    """
    steps = bodies.shape[0]
    times = np.linspace(-span_days / 2.0, span_days / 2.0, steps)
    direction = bodies - earth_position(times)[:, None, :]
    direction /= np.linalg.norm(direction, axis=-1, keepdims=True)
    cos = np.einsum("tbk,bk->tb", direction, direction[HALF_STEPS])
    scale = ARCSEC_PER_RAD / PIXEL_ARCSEC
    x = np.einsum("tbk,k->tb", direction, e1) / cos * scale
    y = np.einsum("tbk,k->tb", direction, e2) / cos * scale
    chord_x, chord_y = x[-1] - x[0], y[-1] - y[0]
    length = np.hypot(chord_x, chord_y)
    offset = np.abs((x - x[0]) * chord_y - (y - y[0]) * chord_x)
    fraction = np.linspace(0.0, 1.0, steps)[:, None]
    residual = np.hypot(x - x[0] - fraction * chord_x, y - y[0] - fraction * chord_y)
    return offset.max(axis=0) / np.where(length > 0, length, 1.0), residual.max(axis=0)


def velocity_disk(escape, e1, e2):
    """Heliocentric velocities with no line-of-sight part: the origin and rings of the escape disk."""
    angles = np.arange(ANGLES) * 2.0 * math.pi / ANGLES
    ring = [f * escape * (math.cos(a) * e1 + math.sin(a) * e2) for f in SPEED_FRACTIONS[1:] for a in angles]
    return np.array([np.zeros(3), *ring])


def rates(r_au, name):
    """Geocentric distance and the apparent-rate range in rad per day at opposition or quadrature."""
    position, los, _, _ = geometry(r_au, name, 1)
    delta = float(np.linalg.norm(position - np.array([1.0, 0.0, 0.0])))
    earth_velocity = np.array([0.0, EARTH_SPEED_AU_DAY, 0.0])
    c = float(np.linalg.norm(earth_velocity - (earth_velocity @ los) * los))
    escape = escape_speed_au_day(r_au)
    return delta, max(0.0, c - escape) / delta, (c + escape) / delta


def deviations(r_au, name):
    """Largest sagitta and linear residual over the velocity disk for each span, and the zero-velocity sector values."""
    escape = escape_speed_au_day(r_au)
    spans = [m / 1440.0 for m in CADENCES_MIN] + [SECTOR_DAYS]
    best = np.zeros((2, len(spans)))
    stationary = np.zeros(2)
    for side in (1, -1) if name == "quadrature" else (1,):
        position, _, e1, e2 = geometry(r_au, name, side)
        velocities = velocity_disk(escape, e1, e2)
        for k, days in enumerate(spans):
            values = np.array(track_deviations(rk4_track(position, velocities, days), e1, e2, days))
            best[:, k] = np.maximum(best[:, k], values.max(axis=1))
            if days == SECTOR_DAYS:
                stationary = np.maximum(stationary, values[:, 0])
    return best, stationary


def table_rows():
    rows = []
    to_px_per_hour = ARCSEC_PER_RAD / PIXEL_ARCSEC / 24.0
    for r_au in RADII_AU:
        for name in GEOMETRIES:
            delta, rate_min, rate_max = rates(r_au, name)
            best, stationary = deviations(r_au, name)
            for k, cadence in enumerate(CADENCES_MIN):
                lo_px = rate_min * to_px_per_hour * cadence / 60.0
                hi_px = rate_max * to_px_per_hour * cadence / 60.0
                for sigma in SIGMAS_PX:
                    rows.append(
                        (
                            r_au,
                            name,
                            cadence,
                            sigma,
                            delta,
                            rate_min * to_px_per_hour * PIXEL_ARCSEC,
                            rate_max * to_px_per_hour * PIXEL_ARCSEC,
                            lo_px,
                            hi_px,
                            point_fraction(lo_px, sigma),
                            point_fraction(hi_px, sigma),
                            trailed_fraction(lo_px, sigma),
                            trailed_fraction(hi_px, sigma),
                            best[0, k],
                            best[0, 2],
                            stationary[0],
                            best[1, k],
                            best[1, 2],
                            stationary[1],
                        )
                    )
    return rows


def format_row(row):
    out = []
    for value in row:
        out.append(value if isinstance(value, str) else f"{value:.5g}")
    return "\t".join(out)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "fast-movers" / "trailing-table.tsv"
    worst = check_closed_forms()
    print(f"closed forms agree with the lattice sums to {worst:.3e} (tolerance {CLOSED_FORM_TOLERANCE})")
    lines = ["\t".join(HEADER)] + [format_row(r) for r in table_rows()]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(f"wrote {len(lines) - 1} rows to {out.name}")


if __name__ == "__main__":
    main()
