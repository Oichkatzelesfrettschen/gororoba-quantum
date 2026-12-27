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
from astropy.coordinates import EarthLocation, get_body_barycentric
from astropy.time import Time
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "astrometry"))
import second_fit as fit  # noqa: E402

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


def held_at(distance, table, days, site):
    """Least chi-square of a Sun-bound or unbound path that stands at this distance from Palomar in the 2019 season."""
    a, d = np.radians(table[:, 1]), np.radians(table[:, 2])
    seen = np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], 1)
    east = np.stack([-np.sin(a), np.cos(a), 0 * a], 1)
    north = np.stack([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)], 1)
    k = int(np.argmin(np.abs(days)))

    def gaps(z):
        n = seen[k] + (z[0] * east[k] + z[1] * north[k]) * 1e-6
        place = site[k] + distance * n / np.linalg.norm(n)
        state = np.concatenate([place, z[2:5] * 1e-3])
        miss = (seen - fit.places(state, days - days[k], site)) * 206264.806
        return np.concatenate([(miss * east).sum(1) / table[:, 3], (miss * north).sum(1) / table[:, 4]])

    best = math.inf
    speed = math.sqrt(fit.GAUSS / np.linalg.norm(site[k] + distance * seen[k])) * 1e3
    for angle in np.arange(0, 360, 60):
        way = speed * (math.cos(math.radians(angle)) * east[k] + math.sin(math.radians(angle)) * north[k])
        for start in (way, 0.3 * way):
            try:
                found = least_squares(gaps, np.r_[0.0, 0.0, start], x_scale="jac", diff_step=1e-6, max_nfev=60)
            except ValueError, np.linalg.LinAlgError:
                continue
            best = min(best, 2 * found.cost)
    return best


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
    for distance in (0.002, 0.01, 0.1, 1.0, 5.0, 20.0, 30.0, 34.0, 34.3, 34.38, 34.39, 34.4, 34.41, 34.42, 34.5, 35.0):
        print(f"  {distance} au: {held_at(distance, table, days, site):.3g}")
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
