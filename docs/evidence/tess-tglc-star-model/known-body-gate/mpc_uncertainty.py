"""3-sigma sky-plane position error of a body from the retained MPC orbit record.

  mpc_uncertainty.py [--check]

The record mpc-orb-2018-RW137.json is the answer of the public MPC get-orb service. Its Cartesian state (heliocentric,
ecliptic J2000) and six displaced states are integrated to the start, the middle and the end of TESS sector 19 under
the point-mass attraction of the Sun and the giant planets taken together. The central-difference Jacobian of the
position maps the covariance, and the major axis of its projection on the sky of the geocenter is the error.
The run stops when the energy of the nominal state drifts or a second difference step moves an axis. Neither check
reads the frame of the record, so two retained JPL Horizons answers do (queried 2026-12-25): the MPC state at its epoch
against the heliocentric ecliptic vector, and the nominal astrometric place at each date against the geocentric one.
The two-body path leaves 83 to 86 arcsec of the Horizons place over 6.5 years; a wrong frame leaves degrees.

The U parameter of the MPC record (3) does not enter the class: it rates the runoff per decade outside the observed
arc, and sector 19 lies inside the arc of 47 observations over 6 oppositions, 2018 to 2026, where the fit interpolates.
mpc-uncertainty.tsv holds the result; --check recomputes it, compares and writes nothing."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from astropy import units as u
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
from astropy.utils import iers

iers.conf.auto_download = False

HERE = Path(__file__).resolve().parent
RECORD = HERE / "mpc-orb-2018-RW137.json"
RESULT = HERE / "mpc-uncertainty.tsv"
VECTORS = HERE / "jpl-horizons-2018-RW137-vectors.txt"
PLACES = HERE / "jpl-horizons-2018-RW137-geocentric.txt"
SOURCE = "MPC orbit covariance"
# au per axis for the state at epoch, degrees on the sky for the nominal place
STATE_TOLERANCE, PLACE_TOLERANCE = 1e-4, 0.05
LIGHT_DAYS_PER_AU = 0.0057755183
EPOCHS = {"start": "2019-11-28T00:00:00", "middle": "2019-12-10T00:00:00", "end": "2019-12-23T00:00:00"}
# Sun plus Jupiter, Saturn, Uranus and Neptune, au^3/day^2
GM = 0.01720209895**2 * (1 + 1 / 1047.3486 + 1 / 3497.898 + 1 / 22902.98 + 1 / 19412.24)
STEPS = 4000
# Displacements of the Jacobian in units of the listed uncertainties: the first gives the result, the second checks it.
DIFFERENCE_STEPS = (1.0, 10.0)
ENERGY_TOLERANCE, JACOBIAN_TOLERANCE = 1e-10, 1e-4
# Stored values hold three decimals of an arcsecond.
CHECK_TOLERANCE = 0.002


def acceleration(r: np.ndarray) -> np.ndarray:
    return np.asarray(-GM * r / np.linalg.norm(r, axis=1, keepdims=True) ** 3)


def propagate(states: np.ndarray, days: float) -> np.ndarray:
    """Fourth-order Runge-Kutta over states of shape (n, 6), all in one array."""
    r, v = states[:, :3].copy(), states[:, 3:].copy()
    h = days / STEPS
    for _ in range(STEPS):
        k1r, k1v = v, acceleration(r)
        k2r, k2v = v + h / 2 * k1v, acceleration(r + h / 2 * k1r)
        k3r, k3v = v + h / 2 * k2v, acceleration(r + h / 2 * k2r)
        k4r, k4v = v + h * k3v, acceleration(r + h * k3r)
        r = r + h / 6 * (k1r + 2 * k2r + 2 * k3r + k4r)
        v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
    return np.concatenate([r, v], axis=1)


def energy(state: np.ndarray) -> float:
    return float(0.5 * state[3:] @ state[3:] - GM / np.linalg.norm(state[:3]))


def read_record(path: Path) -> tuple[str, dict[str, Any], np.ndarray, np.ndarray, np.ndarray]:
    """Name, orbit record, state, listed 1-sigma and covariance of the state."""
    answer = json.loads(path.read_text())[0]["mpc_orb"]
    orbit = answer[0] if isinstance(answer, list) else answer
    car = orbit["CAR"]
    if car["coefficient_names"][:6] != ["x", "y", "z", "vx", "vy", "vz"]:
        raise ValueError("the record holds no Cartesian state in the expected order")
    if orbit["system_data"]["refsys"] != "Ecliptic" or orbit["epoch_data"]["timesystem"] != "TDT":
        raise ValueError("the record stands in another frame or time scale")
    state = np.array(car["coefficient_values"][:6], float)
    sigma = np.array(car["coefficient_uncertainties"][:6], float)
    covariance = np.zeros((6, 6))
    for i in range(6):
        for j in range(i, 6):
            covariance[i, j] = covariance[j, i] = car["covariance"][f"cov{i}{j}"]
    if not np.allclose(np.sqrt(np.diag(covariance)), sigma, rtol=0.01, atol=0.0):
        raise ValueError("the covariance disagrees with the listed uncertainties")
    name = f"({orbit['designation_data']['unpacked_primary_provisional_designation']})"
    return name, orbit, state, sigma, covariance


def horizons_rows(path: Path) -> list[list[str]]:
    """The comma-separated cells of the data lines of one retained Horizons answer."""
    block = path.read_text().split("$$SOE")[1].split("$$EOE")[0]
    return [[cell.strip() for cell in line.split(",")] for line in block.strip().splitlines()]


def to_ecliptic(orbit: dict[str, Any]) -> np.ndarray:
    """The rotation from equatorial to the ecliptic axes of the record."""
    eps = np.radians(float(orbit["system_data"]["EclipticObliquityArcseconds"]) / 3600)
    return np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])


def geocentric(orbit: dict[str, Any], state: np.ndarray, t: Time) -> np.ndarray:
    """The body from the geocenter in ecliptic axes, au."""
    earth = get_body_barycentric("earth", t).xyz.to(u.au).value
    sun = get_body_barycentric("sun", t).xyz.to(u.au).value
    return np.asarray(state[:3] - to_ecliptic(orbit) @ (earth - sun))


def place(orbit: dict[str, Any], state: np.ndarray, t: Time) -> tuple[float, float]:
    """Astrometric right ascension and declination in degrees: the body where it stood one light time earlier."""
    light = np.linalg.norm(geocentric(orbit, state, t)) * LIGHT_DAYS_PER_AU
    rho = to_ecliptic(orbit).T @ (geocentric(orbit, state, t) - light * state[3:])
    return math.degrees(math.atan2(rho[1], rho[0])) % 360, math.degrees(math.asin(rho[2] / np.linalg.norm(rho)))


def separation(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Degrees between two places a small angle apart."""
    return math.hypot((a[0] - b[0]) * math.cos(math.radians(b[1])), a[1] - b[1])


def check_frame(path: Path, places: dict[str, tuple[float, float]]) -> None:
    """Refuse a record whose state or nominal places stand away from the retained Horizons answers."""
    _, orbit, state, _, _ = read_record(path)
    (row,) = (r for r in horizons_rows(VECTORS) if float(r[0]) == orbit["epoch_data"]["epoch"] + 2400000.5)
    off = np.abs(state[:3] - np.array(row[2:5], float)).max()
    if off > STATE_TOLERANCE:
        raise ValueError(f"the state at epoch stands {off:.2e} au from the Horizons vector")
    for label, held in zip(EPOCHS, horizons_rows(PLACES), strict=True):
        apart = separation(places[label], (float(held[3]), float(held[4])))
        if apart > PLACE_TOLERANCE:
            raise ValueError(f"{label}: the nominal place stands {apart:.3f} deg from the Horizons place")


def major_axis(
    orbit: dict[str, Any], state: np.ndarray, jacobian: np.ndarray, covariance: np.ndarray, t: Time
) -> float:
    """3-sigma major axis in arcsec of the position error on the sky of the geocenter."""
    rho = geocentric(orbit, state, t)
    delta = np.linalg.norm(rho)
    n = rho / delta
    a = np.cross(n, [0.0, 0.0, 1.0])
    a /= np.linalg.norm(a)
    sky = np.stack([a, np.cross(n, a)])
    projected = sky @ (jacobian @ covariance @ jacobian.T) @ sky.T / delta**2
    return 3 * math.sqrt(float(np.linalg.eigvalsh(projected)[-1])) * math.degrees(1) * 3600


def axes(path: Path = RECORD) -> tuple[str, dict[str, float]]:
    """The body and its 3-sigma major axis at each epoch of sector 19; the nominal places pass check_frame."""
    name, orbit, state, sigma, covariance = read_record(path)
    epoch = Time(orbit["epoch_data"]["epoch"], format="mjd", scale="tt")
    shifts = [scale * np.diag(sigma) for scale in DIFFERENCE_STEPS]
    states = np.concatenate([state[None]] + [state + sign * d for d in shifts for sign in (1, -1)])
    out: dict[str, float] = {}
    places: dict[str, tuple[float, float]] = {}
    for label, iso in EPOCHS.items():
        t = Time(iso, scale="utc")
        moved = propagate(states, float(t.tt.mjd - epoch.mjd))
        nominal = moved[0]
        places[label] = place(orbit, nominal, t)
        if abs(energy(nominal) / energy(state) - 1) > ENERGY_TOLERANCE:
            raise ValueError(f"{label}: the propagation does not conserve energy")
        values = []
        for k, d in enumerate(shifts):
            plus, minus = moved[1 + 12 * k : 7 + 12 * k], moved[7 + 12 * k : 13 + 12 * k]
            jacobian = (plus[:, :3] - minus[:, :3]).T / (2 * np.diag(d))
            values.append(major_axis(orbit, nominal, jacobian, covariance, t))
        if abs(values[1] / values[0] - 1) > JACOBIAN_TOLERANCE:
            raise ValueError(f"{label}: the Jacobian depends on the difference step")
        out[label] = values[0]
    check_frame(path, places)
    return name, out


def table(name: str, values: dict[str, float]) -> str:
    """The text of mpc-uncertainty.tsv; sigma3_arcsec is the largest of the three epochs."""
    cells = [name, SOURCE, f"{max(values.values()):.3f}", *(f"{values[k]:.3f}" for k in EPOCHS)]
    header = ["name", "source", "sigma3_arcsec", *EPOCHS]
    return "\t".join(header) + "\n" + "\t".join(cells) + "\n"


def agrees(stored: str, computed: str) -> bool:
    a, b = (list(csv.reader(text.splitlines(), delimiter="\t")) for text in (stored, computed))
    return (
        len(a) == len(b) == 2
        and a[0] == b[0]
        and a[1][:2] == b[1][:2]
        and len(a[1]) == len(b[1])
        and all(abs(float(x) - float(y)) <= CHECK_TOLERANCE for x, y in zip(a[1][2:], b[1][2:], strict=True))
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = table(*axes())
    print(text, end="")
    if args.check:
        same = agrees(RESULT.read_text(), text)
        print(f"{RESULT.name} {'matches' if same else 'differs from the record'}")
        return 0 if same else 1
    RESULT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
