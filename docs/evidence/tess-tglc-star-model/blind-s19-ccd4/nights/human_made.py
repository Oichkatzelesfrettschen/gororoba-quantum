"""Whether the CCD 4 body can be a satellite, a probe or debris: distance, motion, size, and the known deep-space craft.

    human_made.py FIT_OUTPUT HORIZONS_JSON

The season places of fit-orbit.txt are fitted again with the distance from Earth held at each value of a grid. No
prediction precedes it. HORIZONS_JSON is fetched from JPL when absent: the five craft that leave the solar system, seen
from Palomar on the first and the last season's date.
"""

import json
import math
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import EarthLocation, get_body_barycentric, get_body_barycentric_posvel
from astropy.time import Time
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "astrometry"))
import second_fit as fit  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

EARTH_GM = 398600.4418  # km^3 s^-2
HILL_KM = 1.496e6
AU_KM = 149597870.7
CRAFT = {"Voyager 1": "-31", "Voyager 2": "-32", "Pioneer 10": "-23", "Pioneer 11": "-24", "New Horizons": "-98"}
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"


def places(path):
    lines = Path(path).read_text().splitlines()
    table = np.array([[float(r.split("\t")[k]) for k in (1, 3, 4, 5, 6)] for r in lines if r[:3] in ("201", "202")])
    time = Time(table[:, 0] + 2457000.0, format="jd", scale="utc")
    palomar = EarthLocation.from_geodetic(-116.8650 * u.deg, 33.3563 * u.deg, 1712 * u.m)
    site = (get_body_barycentric("earth", time) + palomar.get_gcrs_posvel(time)[0]).xyz.to_value(u.au).T
    return table, (time.tdb - fit.START).to_value(u.day), site


EARTH = 3.0404e-6


def path(state, start, days, site):
    """Unit vectors to a body given at a start time, with the Sun, the Earth and Moon and the giant planets as
    masses."""
    when = fit.START + start * u.day
    sim = fit.rebound.Simulation()
    sim.G = fit.GAUSS
    for name, mass in (("sun", 1 + fit.INNER - EARTH), ("earth-moon-barycenter", EARTH), *fit.PLANETS.items()):
        place, speed = get_body_barycentric_posvel(name, when)
        x, v = place.xyz.to_value(u.au), speed.xyz.to_value(u.au / u.day)
        sim.add(m=mass, x=x[0], y=x[1], z=x[2], vx=v[0], vy=v[1], vz=v[2])
    sim.N_active = sim.N
    sim.add(x=state[0], y=state[1], z=state[2], vx=state[3], vy=state[4], vz=state[5])
    sim.integrator = "leapfrog"
    sim.dt = 0.5
    out = np.empty((len(days), 3))
    first = sim.copy()
    for group, sign in ((np.flatnonzero(days >= start), 1), (np.flatnonzero(days < start)[::-1], -1)):
        run = first.copy()
        run.dt = sign * abs(run.dt)
        for k in group:
            run.integrate(days[k] - start)
            p = run.particles[run.N - 1]
            x, v = np.array(p.xyz), np.array(p.vxyz)
            line = x - v * np.linalg.norm(x - site[k]) / fit.LIGHT - site[k]
            out[k] = line / np.linalg.norm(line)
    return out


def held_at(task):
    """Least chi-square of a path that stands at this distance from Palomar in the 2019 season, velocity free."""
    distance, table, days, site = task
    a, d = np.radians(table[:, 1]), np.radians(table[:, 2])
    seen = np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], 1)
    east = np.stack([-np.sin(a), np.cos(a), 0 * a], 1)
    north = np.stack([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)], 1)
    k = int(np.argmin(np.abs(days)))

    def gaps(z):
        n = seen[k] + (z[0] * east[k] + z[1] * north[k]) * 1e-6
        place = site[k] + distance * n / np.linalg.norm(n)
        miss = (seen - path(np.concatenate([place, z[2:5] * 1e-3]), days[k], days, site)) * 206264.806
        return np.concatenate([(miss * east).sum(1) / table[:, 3], (miss * north).sum(1) / table[:, 4]])

    best = math.inf
    speed = math.sqrt(2 * fit.GAUSS / np.linalg.norm(site[k] + distance * seen[k])) * 1e3
    starts = [np.zeros(3)]
    for angle in np.radians(np.arange(0, 360, 60)):
        across = math.cos(angle) * east[k] + math.sin(angle) * north[k]
        starts += [share * speed * (across + out * seen[k]) for share in (0.2, 0.6) for out in (-0.7, 0.0, 0.7)]
    for start in starts:
        try:
            found = least_squares(gaps, np.r_[0.0, 0.0, start], x_scale="jac", diff_step=1e-6, max_nfev=200)
        except ValueError, np.linalg.LinAlgError:
            continue
        best = min(best, 2 * found.cost)
    return distance, best


def craft(path, days):
    if not path.exists():
        held = {}
        for name, code in CRAFT.items():
            query = {"format": "json", "COMMAND": f"'{code}'", "OBJ_DATA": "NO", "EPHEM_TYPE": "OBSERVER"}
            query |= {"CENTER": "'I41@399'", "TLIST": f"'{days[0]:.4f},{days[1]:.4f}'", "QUANTITIES": "'1,20'"}
            query |= {"ANG_FORMAT": "DEG", "CSV_FORMAT": "YES"}
            with urllib.request.urlopen(f"{HORIZONS}?{urllib.parse.urlencode(query)}", timeout=120) as r:  # noqa: S310
                held[name] = json.loads(r.read())["result"]
        path.write_text(json.dumps(held, indent=1) + "\n")
    out = {}
    for name, text in json.loads(path.read_text()).items():
        rows = [r.split(",") for r in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
        out[name] = [(float(r[3]), float(r[4]), float(r[5])) for r in rows]
    return out


def apart(a, b):
    a, b = np.radians(a), np.radians(b)
    c = math.sin(a[1]) * math.sin(b[1]) + math.cos(a[1]) * math.cos(b[1]) * math.cos(a[0] - b[0])
    return math.degrees(math.acos(c))


def main(fit_output, answer):
    table, days, site = places(fit_output)
    print("1. An orbit about the Earth")
    for rate in (24.3, 102.4):
        period = 360 * 3600 / rate * 86400
        radius = (EARTH_GM * (period / (2 * math.pi)) ** 2) ** (1 / 3)
        print(
            f"  {rate} arcsec a day needs a radius of {radius:.2e} km, {radius / HILL_KM:.0f} times the Earth's reach"
        )
    for name, height in (
        ("low orbit, 550 km", 6928.0),
        ("geostationary", 42164.0),
        ("TESS, 38 to 59 Earth radii", 240000.0),
    ):
        rate = math.degrees(math.sqrt(EARTH_GM / height**3)) * 3600
        print(f"  {name}: {rate:.1f} arcsec a second, a trail of {rate * 30:.0f} arcsec in a 30 s exposure")
    print("2. Distance held, all else free: least chi-square on 11 degrees of freedom")
    grid = (0.02, 0.1, 0.5, 1.0, 5.0, 20.0, 30.0, 34.0, 34.3, 34.38, 34.4, 34.41, 34.42, 34.43, 34.5, 35.0)
    for distance, least in ordered_map(held_at, [(v, table, days, site) for v in grid], min_items=2):
        print(f"  {distance} au: {least:.3g}")
    sun = get_body_barycentric("sun", fit.START + days * u.day).xyz.to_value(u.au).T - site
    line = np.radians(table[:, 1:3])
    seen = np.stack(
        [np.cos(line[:, 1]) * np.cos(line[:, 0]), np.cos(line[:, 1]) * np.sin(line[:, 0]), np.sin(line[:, 1])], 1
    )
    apart_sun = np.degrees(np.arccos((seen * sun).sum(1) / np.linalg.norm(sun, axis=1)))
    print("  degrees from the Sun by season:", ", ".join(f"{v:.0f}" for v in apart_sun))
    print("3. Size")
    magnitude = 22.08 - 5 * math.log10(35.34 * 34.4)
    for albedo in (1.0, 0.2, 0.08):
        size = 1329 / math.sqrt(albedo) * 10 ** (-magnitude / 5)
        print(f"  H about {magnitude:.1f}: {size:.0f} km across at albedo {albedo}")
    faint = 5 * math.log10(1329 / 0.030 * 35.34 * 34.4)
    print(f"  a perfect white object 30 m across at that distance would have magnitude {faint:.0f}")
    print("4. Craft that leave the solar system, from Palomar")
    ends = (table[0, 0] + 2457000, table[-1, 0] + 2457000)
    for name, rows in craft(Path(answer), ends).items():
        gaps = [apart(r[:2], b) for r, b in zip(rows, (table[0, 1:3], table[-1, 1:3]), strict=True)]
        print(f"  {name}: {gaps[0]:.1f} and {gaps[1]:.1f} degrees away, at {rows[0][2]:.0f} and {rows[1][2]:.0f} au")


if __name__ == "__main__":
    main(*sys.argv[1:3])
