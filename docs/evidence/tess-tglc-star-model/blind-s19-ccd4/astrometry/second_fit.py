"""A second orbit fit of the season places, sharing no code with fit_orbit.py: REBOUND for the motion, its own geometry.

    second_fit.py FIT_OUTPUT

It reads the table of places (epoch, RA, Dec, errors) that fit_orbit.py prints, and nothing else of it.
"""

import sys
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import EarthLocation, get_body_barycentric, get_body_barycentric_posvel
from astropy.time import Time
from scipy.optimize import least_squares

import rebound

# Mass over that of the Sun, each planet with its moons; the inner planets are added to the Sun.
PLANETS = {"jupiter": 1 / 1047.348644, "saturn": 1 / 3497.9018, "uranus": 1 / 22902.98, "neptune": 1 / 19412.26}
INNER = 5.9762e-6
LIGHT = 173.1446326846693  # au a day
GAUSS = 0.01720209895**2
START = Time(2458829.0, format="jd", scale="tdb")


def system(state):
    sim = rebound.Simulation()
    sim.G = GAUSS
    for name, mass in (("sun", 1 + INNER), *PLANETS.items()):
        place, speed = get_body_barycentric_posvel(name, START)
        x, v = place.xyz.to_value(u.au), speed.xyz.to_value(u.au / u.day)
        sim.add(m=mass, x=x[0], y=x[1], z=x[2], vx=v[0], vy=v[1], vz=v[2])
    sim.N_active = len(PLANETS) + 1
    sim.add(x=state[0], y=state[1], z=state[2], vx=state[3], vy=state[4], vz=state[5])
    return sim


def places(state, days, site):
    """Astrometric unit vectors at the given days from START, light's travel time included."""
    order = np.argsort(days)
    out = np.empty((len(days), 3))
    late = order[days[order] >= 0]
    early = order[days[order] < 0][::-1]
    for group in (late, early):
        sim = system(state)
        for k in group:
            sim.integrate(days[k])
            p = sim.particles[len(PLANETS) + 1]
            x, v = np.array(p.xyz), np.array(p.vxyz)
            line = x - site[k]
            for _ in range(3):
                line = x - v * np.linalg.norm(line) / LIGHT - site[k]
            out[k] = line / np.linalg.norm(line)
    return out


def main(path):
    lines = Path(path).read_text().splitlines()
    table = [row.split("\t") for row in lines if row[:3] == "202" or row[:3] == "201"]
    epoch, ra, dec, east, north = np.array([[float(r[k]) for k in (1, 3, 4, 5, 6)] for r in table]).T
    time = Time(epoch + 2457000.0, format="jd", scale="utc")
    palomar = EarthLocation.from_geodetic(-116.8650 * u.deg, 33.3563 * u.deg, 1712 * u.m)
    site = (get_body_barycentric("earth", time) + palomar.get_gcrs_posvel(time)[0]).xyz.to_value(u.au).T
    days = (time.tdb - START).to_value(u.day)
    a, d = np.radians(ra), np.radians(dec)
    seen = np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], 1)
    to_east = np.stack([-np.sin(a), np.cos(a), 0 * a], 1)
    to_north = np.stack([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)], 1)

    def gaps(state):
        miss = (seen - places(state, days, site)) * 206264.806
        return np.concatenate([(miss * to_east).sum(1) / east, (miss * to_north).sum(1) / north])

    # A body 34.4 au away in the observed direction on a circular orbit's speed, in the direction of its motion.
    k = int(np.argmin(np.abs(days)))
    ends = seen[-1] - seen[0]
    x = site[k] + 34.4 * seen[k]
    ends -= (ends @ x) * x / (x @ x)
    start = np.concatenate([x, ends / np.linalg.norm(ends) * np.sqrt(GAUSS / np.linalg.norm(x))])
    scale = np.array([1e-2] * 3 + [1e-5] * 3)
    fit = least_squares(lambda z: gaps(start + z * scale), np.zeros(6), diff_step=1e-4, x_scale="jac", max_nfev=300)
    state = start + fit.x * scale
    jac = np.stack([(gaps(state + h) - gaps(state - h)) / 2 for h in np.diag(scale) * 1e-2], 1)
    cov = np.linalg.inv(jac.T @ jac) * np.outer(scale, scale) * 1e-4

    def elements(s):
        r, v = s[:3], s[3:]
        big = GAUSS * (1 + INNER + sum(PLANETS.values()))
        axis = 1 / (2 / np.linalg.norm(r) - v @ v / big)
        h = np.cross(r, v)
        e = np.linalg.norm(np.cross(v, h) / big - r / np.linalg.norm(r))
        tilt = np.radians(23.4392911)
        pole = h / np.linalg.norm(h) @ np.array([0, -np.sin(tilt), np.cos(tilt)])
        return np.array([axis, e, np.degrees(np.arccos(pole)), axis * (1 - e)])

    base = elements(state)
    slope = np.stack([(elements(state + h) - elements(state - h)) / 2 for h in np.diag(scale) * 1e-2], 1) / (
        scale * 1e-2
    )
    error = np.sqrt(np.diag(slope @ cov @ slope.T))
    print(f"rebound {rebound.__version__}, places {len(table)}, chi-square {2 * fit.cost:.1f} on {2 * len(table) - 6}")
    for name, v, s in zip(("a au", "e", "i deg", "q au"), base, error, strict=True):
        print(f"{name} {v:.5f} +- {s:.5f}")
    print("barycentric distance on the start date, au:", round(float(np.linalg.norm(state[:3])), 4))


if __name__ == "__main__":
    main(sys.argv[1])
