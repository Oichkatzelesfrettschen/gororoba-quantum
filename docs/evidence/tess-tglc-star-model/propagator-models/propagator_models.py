"""Compare the orbit propagators and the two frame models of the TESS record with independent references.

    propagator_models.py run --kernel DE440S --horizons DIR [--out FILE]
    propagator_models.py --self-test

PREDICTIONS.md beside this file states the question, the method and the thresholds. DIR caches the JPL Horizons answers.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import importlib
import itertools
import json
import math
import sys
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares, minimize
from scipy.stats import qmc

HERE = Path(__file__).resolve().parent
TESS = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402

GM_SUN = 2.9591220828559115e-04
MASSES = {"jupiter": 1 / 1047.3486, "saturn": 1 / 3497.898, "uranus": 1 / 22902.98, "neptune": 1 / 19412.24}
INNER = 1 / 6023600 + 1 / 408523.71 + 1 / 328900.56 + 1 / 3098708
GM_ALL = GM_SUN * (1 + INNER + sum(MASSES.values()))
PIXEL = math.radians(21.0 / 3600.0)
BTJD = 2457000.0
T0 = 1828.636
SECTORS = {"19": (1816.15, 1841.12), "59": (2910.0, 2936.6), "73": (3285.7, 3312.5)}
SAMPLES = 27
FIELD = (79.8, 31.8)
DISTANCES = (33.0, 36.3, 60.0, 110.0, 200.0)
RADIAL = (-0.5, 0.0, 0.5)
SPEED = 0.9
LIGHT = 173.1446326846693  # au a day
# Distances and velocity (east, north; au a day) of the narrow cross-sector families, from their scripts.
OFFSET_HALF = 0.5
BOXES = {"ccd4": ((31.5, 34.65), (3.498489e-03, 1.345573e-04)), "ccd3": ((34.65, 38.115), (3.846817e-03, 2.959090e-04))}
# Distance of each candidate, whose sector 19 track is the center of its family.
ANCHOR_AU = {"ccd4": 33.0, "ccd3": 36.3}
ADMIT_PX = 1.0  # the same limit as in blind_s19_ccd3_cross_score.py
VR_MARGIN = 1.0 - 1e-6  # radial coordinate 1 of both families, as a share of the bound limit
KERNEL_PX = 0.8  # Gaussian width of the search's image kernel
SAMPLE = 4000  # points of the unit cube drawn for each family
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
Array = np.ndarray
# Line of sight, east and north at T0, the observer then, and (distance, east, north and radial velocity) to start from.
Start = tuple[Array, Array, Array, Array, tuple[float, float, float, float]]


def functions(path: Path, names: tuple[str, ...], given: dict[str, Any]) -> dict[str, Any]:
    """The named top-level functions of a script, compiled from its source without running the rest of it."""
    tree = ast.parse(path.read_text())
    body: list[ast.stmt] = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    if {n.name for n in body if isinstance(n, ast.FunctionDef)} != set(names):
        raise ValueError(f"{path.name} lacks one of {names}")
    space: dict[str, Any] = {"np": np, "math": math, "solve_ivp": solve_ivp, **given}
    future = ast.parse("from __future__ import annotations").body
    exec(compile(ast.Module(future + body, []), str(path), "exec"), space)  # noqa: S102
    # A helper left out of names would fail only when it is first called.
    defined = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)} - set(space)
    left_out = {name for own in names for name in space[own].__code__.co_names} & defined
    if left_out:
        raise ValueError(f"{path.name}: {sorted(left_out)} are called and not extracted")
    return space


def basis(ra_deg: float, dec_deg: float) -> tuple[Array, Array, Array]:
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    n = np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])
    east = np.array([-math.sin(ra), math.cos(ra), 0.0])
    return n, east, np.cross(n, east)


def angle_px(a: Array, b: Array) -> Array:
    """Angle between the rows of two arrays of directions, in TESS pixels."""
    a = a / np.linalg.norm(a, axis=1, keepdims=True)
    b = b / np.linalg.norm(b, axis=1, keepdims=True)
    return np.asarray(2 * np.arcsin(np.linalg.norm(a - b, axis=1) / 2) / PIXEL)


def exact_two_body(r0: Array, v0: Array, days: Array, gm: float) -> Array:
    """Universal-variable two-body motion with closed-form Stumpff functions at 40 digits."""
    import mpmath as mp

    with mp.workdps(40):
        r, v = [mp.mpf(float(x)) for x in r0], [mp.mpf(float(x)) for x in v0]
        mu = mp.mpf(gm)
        size = mp.sqrt(sum(x * x for x in r))
        alpha = 2 / size - sum(x * x for x in v) / mu
        sigma = sum(x * y for x, y in zip(r, v, strict=True)) / mp.sqrt(mu)

        def stumpff(z: Any) -> tuple[Any, Any]:
            if z == 0:
                return mp.mpf(1) / 2, mp.mpf(1) / 6
            root = mp.sqrt(z)
            return mp.re((1 - mp.cos(root)) / z), mp.re((root - mp.sin(root)) / root**3)

        out = []
        for day in days:
            t = mp.mpf(float(day))

            def gap(x: Any, t: Any = t) -> Any:
                c, s = stumpff(alpha * x * x)
                return sigma * x * x * c + (1 - alpha * size) * x**3 * s + size * x - mp.sqrt(mu) * t

            x = mp.findroot(gap, mp.sqrt(mu) * t / size, tol=mp.mpf(10) ** -60)
            c, s = stumpff(alpha * x * x)
            f, g = 1 - x * x * c / size, t - x**3 * s / mp.sqrt(mu)
            out.append([float(f * a + g * b) for a, b in zip(r, v, strict=True)])
    return np.array(out)


def start_states(tess0: Array) -> list[dict[str, Any]]:
    """Heliocentric start states on the field's line of sight, moving east at 0.9 of circular speed."""
    n, east, _ = basis(*FIELD)
    out = []
    for distance in DISTANCES:
        r0 = tess0 + distance * n
        size = float(np.linalg.norm(r0))
        tangential = SPEED * math.sqrt(GM_SUN / size)
        room = math.sqrt(2 * GM_SUN / size - tangential**2)
        for fraction in RADIAL:
            out.append(
                {"distance": distance, "radial": fraction, "r0": r0, "v0": tangential * east + fraction * room * n}
            )
    return out


def elements_of(r: Array, v: Array, gm: float, jd: float, tilt: float) -> Array:
    """(e, q, tp, node, peri, incl) of a bound equatorial state, ecliptic angles in degrees."""
    turn = np.array([[1, 0, 0], [0, math.cos(tilt), math.sin(tilt)], [0, -math.sin(tilt), math.cos(tilt)]])
    r, v = turn @ r, turn @ v
    h = np.cross(r, v)
    ecc = np.cross(v, h) / gm - r / np.linalg.norm(r)
    e, a = float(np.linalg.norm(ecc)), float(1 / (2 / np.linalg.norm(r) - v @ v / gm))
    node = math.atan2(h[0], -h[1])
    line = np.array([math.cos(node), math.sin(node), 0.0])
    side = np.cross(h / np.linalg.norm(h), line)
    peri = math.atan2(ecc @ side, ecc @ line)
    big = math.atan2(float(r @ v) / math.sqrt(gm * a), 1 - float(np.linalg.norm(r)) / a)
    tp = jd - (big - e * math.sin(big)) * math.sqrt(a**3 / gm)
    return np.array([e, a * (1 - e), tp, *np.degrees([node, peri, math.acos(h[2] / np.linalg.norm(h))])])


def solvers() -> dict[str, tuple[Path, Callable[[Array, Array, Array], Array]]]:
    """Each retained two-body function as (states r0, v0, days) -> positions, all on the mass of the Sun."""
    cross = TESS / "blind_s19_cross_data.py"
    seasons = TESS / "blind_s19_ccd4_seasons.py"
    family = TESS / "blind_s19_candidate_family.py"
    mpc = TESS / "known-body-gate" / "mpc_uncertainty.py"
    limits = TESS / "search-limits" / "known_bodies_by_limit.py"
    factor = ROOT / "gororoba_quantum" / "tess" / "operator_factorization.py"
    tilt = math.radians(23.4392911)
    a = functions(cross, ("stumpff", "kepler"), {"GM_SUN": GM_SUN})
    b = functions(seasons, ("stumpff", "bracketed", "kepler"), {"GM": GM_SUN})
    c = functions(family, ("two_body", "propagate"), {"GM_SUN": GM_SUN})
    d = functions(mpc, ("acceleration", "propagate"), {"GM": GM_SUN, "STEPS": 4000})
    e = functions(limits, ("_ellipse", "_hyperbola", "kepler_state"), {"K_GAUSS": math.sqrt(GM_SUN), "OBLIQUITY": tilt})
    f = functions(factor, ("_rk4_integrate_kepler",), {"GM_SUN_AU3_DAY2": GM_SUN})

    def by_elements(r: Array, v: Array, t: Array) -> Array:
        jd = BTJD + T0
        return np.asarray(e["kepler_state"](elements_of(r, v, GM_SUN, jd, tilt)[None, :], jd + t)[0][0])

    def by_steps(r: Array, v: Array, t: Array) -> Array:
        rows = [f["_rk4_integrate_kepler"](r, v[None, :], 2 * abs(x), 80)[-1 if x > 0 else 0, 0] for x in t]
        return np.array(rows)

    return {
        "cross_data.kepler": (cross, lambda r, v, t: a["kepler"](r[None, :], v[None, :], t)[0]),
        "ccd4_seasons.kepler": (seasons, lambda r, v, t: b["kepler"](r, v, t)),
        "candidate_family.propagate": (family, lambda r, v, t: c["propagate"](0.0, r, v, t)),
        "mpc_uncertainty.propagate": (
            mpc,
            lambda r, v, t: np.array([d["propagate"](np.concatenate([r, v])[None, :], x, GM_SUN)[0, :3] for x in t]),
        ),
        "known_bodies_by_limit.kepler_state": (limits, by_elements),
        "operator_factorization._rk4_integrate_kepler": (factor, by_steps),
    }


def solver_task(item: dict[str, Any]) -> dict[str, float]:
    days = np.array([-12.5, 12.5, 400.0, 1095.0, 1500.0])
    truth = exact_two_body(item["r0"], item["v0"], days, GM_SUN)
    out = {}
    for name, (_, call) in solvers().items():
        gap = np.linalg.norm(call(item["r0"], item["v0"], days) - truth, axis=1)
        out[name] = float((gap / item["distance"] / PIXEL).max())
    return out


def epochs() -> tuple[Array, Array]:
    times = np.concatenate([np.linspace(*SECTORS[s], SAMPLES) for s in SECTORS])
    return times, np.repeat(list(SECTORS), SAMPLES)


class Bodies:
    """Barycentric places and velocities of the Sun, the Earth and the giant planets from one JPL kernel."""

    def __init__(self, kernel: str) -> None:
        self.kernel = kernel

    def at(self, name: str, times: Array) -> tuple[Array, Array]:
        import astropy.units as u
        from astropy.coordinates import get_body_barycentric_posvel
        from astropy.time import Time

        place, speed = get_body_barycentric_posvel(
            name, Time(BTJD + times, format="jd", scale="tdb"), ephemeris=self.kernel
        )
        return place.xyz.to_value(u.au).T, speed.xyz.to_value(u.au / u.day).T


def integrator() -> Any:
    """The REBOUND package, past the helper module of that name in gororoba_quantum."""
    if not hasattr(sys.modules.get("rebound"), "Simulation"):
        sys.modules.pop("rebound", None)
    before = sys.path[:]
    sys.path[:] = [p for p in before if not (Path(p) / "rebound.py").is_file()]
    try:
        module = importlib.import_module("rebound")
    finally:
        sys.path[:] = before
    if not hasattr(module, "Simulation"):
        raise RuntimeError("rebound resolves to a module that is not the REBOUND package")
    return module


def n_body(bodies: Bodies, r0: Array, v0: Array, times: Array) -> tuple[Array, Array]:
    """Barycentric places of the test particle and of the Sun at the times, from a heliocentric start at T0."""
    rebound = integrator()
    start = np.array([T0])
    sun, sun_v = (x[0] for x in bodies.at("sun", start))
    path, suns = np.empty((len(times), 3)), np.empty((len(times), 3))
    for chosen in (np.flatnonzero(times >= T0), np.flatnonzero(times < T0)[::-1]):
        sim = rebound.Simulation()
        sim.G = GM_SUN
        sim.integrator = "ias15"
        sim.add(m=1 + INNER, **dict(zip(("x", "y", "z", "vx", "vy", "vz"), [*sun, *sun_v], strict=True)))
        for name, mass in MASSES.items():
            p, v = (x[0] for x in bodies.at(name, start))
            sim.add(m=mass, **dict(zip(("x", "y", "z", "vx", "vy", "vz"), [*p, *v], strict=True)))
        sim.add(m=0.0, **dict(zip(("x", "y", "z", "vx", "vy", "vz"), [*(r0 + sun), *(v0 + sun_v)], strict=True)))
        for k in chosen:
            sim.integrate(times[k] - T0, exact_finish_time=1)
            path[k], suns[k] = sim.particles[-1].xyz, sim.particles[0].xyz
    return path, suns


def absorb(line: Array, observer: Array, times: Array, start: Start, kepler: Any, free: bool = False) -> dict[str, Any]:
    """The four parameters of the search family fitted to directions, with the direction at T0 held unless free."""
    n, east, north, tess0, (distance, ve, vn, vr) = start
    scale = np.array([1.0, 1e-4, 1e-4, 1e-3, PIXEL, PIXEL])[: 6 if free else 4]

    def path(z: Array) -> Array:
        d, a, b, c = np.array([distance, ve, vn, vr]) + z[:4] * scale[:4]
        x, y = z[4:] * PIXEL if free else (0.0, 0.0)
        ahead = n + x * east + y * north
        state = (tess0 + d * ahead / np.linalg.norm(ahead))[None, :], (a * east + b * north + c * n)[None, :]
        return np.asarray(kepler(*state, times - T0)[0] - observer)

    def gaps(z: Array) -> Array:
        p = path(z)
        return np.asarray((p / np.linalg.norm(p, axis=1, keepdims=True) - line) / PIXEL).ravel()

    def share(z: Array) -> float:
        """Squared speed as a share of the squared escape speed: below 1 for a bound member."""
        d, a, b, c = np.array([distance, ve, vn, vr]) + z[:4] * scale[:4]
        return float((a * a + b * b + c * c) * np.linalg.norm(tess0 + d * n) / (2 * GM_SUN))

    options: dict[str, Any] = {"x_scale": "jac", "xtol": 1e-14, "ftol": 1e-14, "gtol": 1e-14, "max_nfev": 400}
    fit = least_squares(gaps, np.zeros(len(scale)), **options)
    unlimited = share(fit.x)
    if unlimited >= 1:
        # The family holds bound members alone, so an unbound best fit gives way to the best one at the limit.
        fit = least_squares(
            lambda z: np.append(gaps(z), 1e4 * max(0.0, share(z) - VR_MARGIN)), np.zeros(len(scale)), **options
        )
    if not fit.success:
        raise RuntimeError(f"the family fit did not converge: {fit.message}")
    d, a, b, c = np.array([distance, ve, vn, vr]) + fit.x[:4] * scale[:4]
    span = SECTORS["19"][1] - SECTORS["19"][0]
    return {
        "residual": angle_px(path(fit.x), line),
        "distance": float(d),
        "bound": share(fit.x) < 1,
        "bound_without_limit": unlimited < 1,
        "rate_shift_px": [float(x * span / distance / PIXEL) for x in (a - ve, b - vn)],
        "radial_shift": float(c - vr),
    }


def by_sector(values: Array, labels: Array) -> dict[str, float]:
    return {s: float(values[labels == s].max()) for s in SECTORS}


def model_task(item: tuple[str, dict[str, Any]]) -> dict[str, Any]:
    kernel, state = item
    bodies = Bodies(kernel)
    times, labels = epochs()
    sun, _ = bodies.at("sun", times)
    earth, _ = bodies.at("earth", times)
    path, suns = n_body(bodies, state["r0"], state["v0"], times)
    line = path - earth
    line /= np.linalg.norm(line, axis=1, keepdims=True)
    kepler = functions(TESS / "blind_s19_cross_data.py", ("stumpff", "kepler"), {"GM_SUN": GM_SUN})["kepler"]
    helio = kepler(state["r0"][None, :], state["v0"][None, :], times - T0)[0] - (earth - sun)
    sun0, sun0_v = (x[0] for x in bodies.at("sun", np.array([T0])))
    seasons = functions(TESS / "blind_s19_ccd4_seasons.py", ("stumpff", "bracketed", "kepler"), {"GM": GM_ALL})[
        "kepler"
    ]
    bary = seasons(state["r0"] + sun0, state["v0"] + sun0_v, times - T0) - earth
    n, east, north = basis(*FIELD)
    origin = state["r0"] - state["distance"] * n
    # The held direction is the reference's own at T0; the Earth stands in for TESS in reference and model alike.
    v = state["v0"]
    fit = absorb(
        line, earth - sun, times, (n, east, north, origin, (state["distance"], v @ east, v @ north, v @ n)), kepler
    )
    return {
        "distance_au": state["distance"],
        "radial_fraction": state["radial"],
        "raw_heliocentric_px": by_sector(angle_px(helio, line), labels),
        "raw_barycentric_px": by_sector(angle_px(bary, line), labels),
        "absorbed_px": by_sector(fit["residual"], labels),
        "distance_shift_percent": 100 * (fit["distance"] / state["distance"] - 1),
        "rate_shift_px": fit["rate_shift_px"],
        "fit_bound": fit["bound"],
        "free_fit_bound": fit["bound_without_limit"],
        "sun_control_au": float(np.linalg.norm(suns - sun, axis=1).max()),
    }


def horizons(cache: Path, name: str, options: dict[str, str]) -> tuple[Array, Array, dict[str, str]]:
    """Vectors (au) at Horizons, cached as answered, with the sha256 of the answer."""
    path = cache / f"{name}.json"
    query = {
        "format": "json", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES", "EPHEM_TYPE": "VECTORS", "REF_PLANE": "FRAME",
        "VEC_TABLE": "1", "OUT_UNITS": "AU-D", "CSV_FORMAT": "YES", **options,
    }  # fmt: skip
    if not path.exists():
        with urllib.request.urlopen(f"{HORIZONS}?{urllib.parse.urlencode(query)}", timeout=300) as answer:  # noqa: S310
            path.write_bytes(answer.read())
    body = path.read_bytes()
    result = json.loads(body)["result"]
    if "$$SOE" not in result:
        raise ValueError(f"Horizons gave no table for {name}: {result[-400:]}")
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    target = next(x.strip() for x in result.splitlines() if x.startswith("Target body name"))
    record = {"target": " ".join(target.split()), "sha256": hashlib.sha256(body).hexdigest()}
    return np.array([float(r[0]) for r in rows]) - BTJD, np.array([[float(x) for x in r[2:5]] for r in rows]), record


def known_body(cache: Path) -> dict[str, Any]:
    """The family of the search fitted to 2018 PO175 as TESS sees it at Horizons."""
    lines, observers, times, labels, records = [], [], [], [], {}
    for sector, (begin, end) in {"t0": (T0, T0 + 0.5), **SECTORS}.items():
        span = {"START_TIME": f"'JD {begin + BTJD:.4f}'", "STOP_TIME": f"'JD {end + BTJD:.4f}'", "STEP_SIZE": "'12 h'"}
        body = {"COMMAND": "'DES=2018 PO175;'", "CENTER": "'500@-95'", "VEC_CORR": "'LT'"}
        t, seen, records[f"body-{sector}"] = horizons(cache, f"body-{sector}", {**body, **span})
        _, tess, records[f"tess-{sector}"] = horizons(
            cache, f"tess-{sector}", {"COMMAND": "'-95'", "CENTER": "'500@10'", **span}
        )
        if len(seen) != len(tess):
            raise ValueError("the two Horizons tables differ in length")
        lines.append(seen)
        observers.append(tess)
        times.append(t)
        labels.append(np.repeat(sector, len(t)))
    at0, tess0 = lines[0][0], observers[0][0]
    line, observer = np.concatenate(lines[1:]), np.concatenate(observers[1:])
    line = line / np.linalg.norm(line, axis=1, keepdims=True)
    when, label = np.concatenate(times[1:]), np.concatenate(labels[1:])
    distance = float(np.linalg.norm(at0))
    n = at0 / distance
    east = np.cross([0.0, 0.0, 1.0], n)
    east /= np.linalg.norm(east)
    kepler = functions(TESS / "blind_s19_cross_data.py", ("stumpff", "kepler"), {"GM_SUN": GM_SUN})["kepler"]
    speed = SPEED * math.sqrt(GM_SUN / distance)
    fit = absorb(line, observer, when, (n, east, np.cross(n, east), tess0, (distance, speed, 0.0, 0.0)), kepler)
    return {
        "body": "2018 PO175",
        "distance_au": distance,
        "absorbed_px": by_sector(fit["residual"], label),
        "distance_shift_percent": 100 * (fit["distance"] / distance - 1),
        "fit_bound": fit["bound"],
        "horizons": records,
    }


def variants(kernel: str, cache: Path) -> list[dict[str, Any]]:
    """Exploratory: one orbit at 36.3 au refitted with TESS as the observer, a free direction and fewer sectors."""
    bodies = Bodies(kernel)
    kepler = functions(TESS / "blind_s19_cross_data.py", ("stumpff", "kepler"), {"GM_SUN": GM_SUN})["kepler"]
    tables = [horizons(cache, f"tess-{s}", {}) for s in SECTORS]
    times = np.concatenate([t for t, _, _ in tables])
    labels = np.concatenate([np.repeat(s, len(t)) for s, (t, _, _) in zip(SECTORS, tables, strict=True)])
    sun = bodies.at("sun", times)[0]
    places = {"tess": np.concatenate([v for _, v, _ in tables]), "earth": bodies.at("earth", times)[0] - sun}
    now = np.array([T0])
    origins = {
        "tess": horizons(cache, "tess-t0", {})[1][0],
        "earth": (bodies.at("earth", now)[0] - bodies.at("sun", now)[0])[0],
    }
    n, east, north = basis(*FIELD)
    out = []
    for observer, free, sectors in (
        ("earth", False, ("19", "59", "73")),
        ("tess", False, ("19", "59", "73")),
        ("tess", True, ("19", "59", "73")),
        ("tess", False, ("19", "59")),
        ("tess", False, ("19", "73")),
        ("tess", False, ("19",)),
    ):
        state = start_states(origins[observer])[4]
        path, _ = n_body(bodies, state["r0"], state["v0"], times)
        line = path - sun - places[observer]
        line /= np.linalg.norm(line, axis=1, keepdims=True)
        use, v = np.isin(labels, sectors), state["v0"]
        start = (n, east, north, origins[observer], (state["distance"], v @ east, v @ north, v @ n))
        fit = absorb(line[use], places[observer][use], times[use], start, kepler, free)
        raw = kepler(state["r0"][None, :], v[None, :], times - T0)[0] - places[observer]
        out.append(
            {
                "observer": observer,
                "free_direction": free,
                "sectors": list(sectors),
                "raw_px": by_sector(angle_px(raw, line), labels),
                "absorbed_px": float(fit["residual"].max()),
                "distance_shift_percent": 100 * (fit["distance"] / state["distance"] - 1),
                "rate_shift_px": fit["rate_shift_px"],
                "fit_bound": fit["bound"],
            }
        )
    return out


def reference_line(bodies: Bodies, r0: Array, v0: Array, times: Array, light: bool = False) -> tuple[Array, Array]:
    """Directions of the n-body path from the Earth and the heliocentric Earth; light adds the light time."""
    earth, sun = bodies.at("earth", times)[0], bodies.at("sun", times)[0]
    line = n_body(bodies, r0, v0, times)[0] - earth
    if light:
        seen = times - np.linalg.norm(line, axis=1) / LIGHT
        line = n_body(bodies, r0, v0, seen)[0] - earth
    return line / np.linalg.norm(line, axis=1, keepdims=True), earth - sun


def heading_task(item: tuple[str, float, float]) -> dict[str, Any]:
    """Exploratory: the fit of the three sectors for a tangential velocity at this angle from east toward north."""
    kernel, distance, heading = item
    bodies = Bodies(kernel)
    kepler = functions(TESS / "blind_s19_cross_data.py", ("stumpff", "kepler"), {"GM_SUN": GM_SUN})["kepler"]
    times, _ = epochs()
    n, east, north = basis(*FIELD)
    now = np.array([T0])
    origin = (bodies.at("earth", now)[0] - bodies.at("sun", now)[0])[0]
    r0 = origin + distance * n
    speed = SPEED * math.sqrt(GM_SUN / float(np.linalg.norm(r0)))
    ve, vn = speed * math.cos(math.radians(heading)), speed * math.sin(math.radians(heading))
    line, observer = reference_line(bodies, r0, ve * east + vn * north, times)
    fit = absorb(line, observer, times, (n, east, north, origin, (distance, ve, vn, 0.0)), kepler)
    return {
        "distance_au": distance,
        "heading_deg": heading,
        "absorbed_px": float(fit["residual"].max()),
        "distance_shift_percent": 100 * (fit["distance"] / distance - 1),
    }


def corner_task(item: tuple[str, str, tuple[float, ...], bool]) -> dict[str, Any] | None:
    """Exploratory: a true orbit at one point of a family's box, and its best member in S59 and S73.

    A member of the CCD 3 family also keeps the admission rule in sector 19, as in blind_s19_ccd3_cross_score.py."""
    kernel, name, unit, only_admitted = item
    (near, far), velocity = BOXES[name]
    bodies = Bodies(kernel)
    kepler = functions(TESS / "blind_s19_cross_data.py", ("stumpff", "kepler"), {"GM_SUN": GM_SUN})["kepler"]
    times, labels = epochs()
    early, times = times[labels == "19"], times[labels != "19"]
    n, east, north = basis(*FIELD)
    now = np.array([T0])
    origin = (bodies.at("earth", now)[0] - bodies.at("sun", now)[0])[0]
    span = SECTORS["19"][1] - SECTORS["19"][0]

    def state(c: Array) -> tuple[Array, Array] | None:
        # Even in distance for CCD 4 and in its logarithm for CCD 3, as in the script of each family.
        along = (c[0] + 1) / 2
        distance = near * (far / near) ** along if name == "ccd3" else near + (far - near) * along
        step = PIXEL * distance / span
        r0 = origin + distance * n
        v = (velocity[0] + OFFSET_HALF * c[1] * step) * east + (velocity[1] + OFFSET_HALF * c[2] * step) * north
        room = 2 * GM_SUN / float(np.linalg.norm(r0)) - float(v @ v)
        return None if room <= 0 else (r0, v + c[3] * math.sqrt(room) * VR_MARGIN * n)

    truth = state(np.array(unit))
    if truth is None:
        return None
    line, observer = reference_line(bodies, *truth, times)
    early_line, early_observer = reference_line(bodies, *truth, early)
    anchor = velocity[0] * east + velocity[1] * north
    center = kepler((origin + ANCHOR_AU[name] * n)[None, :], anchor[None, :], early - T0)[0] - early_observer

    def from_center(p: Array) -> float:
        """Largest distance in sector 19 from the track of the candidate, which the CCD 3 family limits to one pixel."""
        return float(angle_px(p, center).max())

    outside = from_center(early_line)
    if only_admitted and outside > ADMIT_PX:
        return {"family": name, "unit": list(unit), "orbit_from_center_s19_px": outside}

    def early_track(member: tuple[Array, Array]) -> Array:
        return np.asarray(kepler(member[0][None, :], member[1][None, :], early - T0)[0] - early_observer)

    def gaps(c: Array) -> Array:
        member = state(c)
        if member is None:
            return np.full(3 * len(times), 1e3)
        p = kepler(member[0][None, :], member[1][None, :], times - T0)[0] - observer
        return np.asarray((p / np.linalg.norm(p, axis=1, keepdims=True) - line) / PIXEL).ravel()

    def room_left(c: Array) -> Array:
        """What the admission rule leaves at each sector 19 epoch, in pixels; negative outside the family."""
        member = state(c)
        return np.full(len(early), -1e3) if member is None else ADMIT_PX - angle_px(early_track(member), center)

    fits = []
    for shrink in (1.0, 0.9, 0.5, 0.0):
        begin = np.clip(np.array(unit) * shrink, -0.999, 0.999)
        at = least_squares(gaps, begin, bounds=(-1, 1), x_scale=0.1, max_nfev=400).x
        if name == "ccd3" and room_left(at).min() < 0:
            rule = {"type": "ineq", "fun": room_left}
            for first in (begin, at, 0.5 * at):
                bound = minimize(
                    lambda c: float((gaps(c) ** 2).sum()),
                    first,
                    method="SLSQP",
                    bounds=[(-1, 1)] * 4,
                    constraints=rule,
                    options={"maxiter": 300, "ftol": 1e-10},
                )
                if room_left(bound.x).min() > -1e-6:
                    fits.append(bound.x)
        else:
            fits.append(at)
    if not fits:
        raise RuntimeError(f"no start reached a member of {name} for {unit}")
    misses = [np.linalg.norm(gaps(at).reshape(-1, 3), axis=1) for at in fits]
    k = min(range(len(fits)), key=lambda i: float((misses[i] ** 2).mean()))
    member = state(fits[k])
    if member is None:
        raise ValueError("the best member is unbound")
    late = labels[labels != "19"]
    return {
        "family": name,
        "unit": list(unit),
        "best_member_px": float(misses[k].max()),
        "best_member_rms_px": float(np.sqrt((misses[k] ** 2).mean())),
        "best_member_rms_px_by_sector": {s: float(np.sqrt((misses[k][late == s] ** 2).mean())) for s in ("59", "73")},
        "orbit_from_center_s19_px": outside,
        "member_from_center_s19_px": from_center(early_track(member)),
    }


def spread(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """How the misses of an even sample are spread, and how they depend on the radial coordinate."""
    miss = np.array([x["best_member_px"] for x in rows])
    rms = np.array([x["best_member_rms_px"] for x in rows])
    radial = np.array([x["unit"][3] for x in rows])
    bands = ((-1.0, -0.99), (-0.99, -0.95), (-0.95, -0.9), (-0.9, 0.9), (0.9, 1.0))
    return {
        "orbits": len(rows),
        "share_above_px": {str(x): float((miss > x).mean()) for x in (0.1, 0.25, 0.5, 1.0)},
        "median_px": float(np.median(miss)),
        "largest_px": float(miss.max()),
        "worst": sorted(rows, key=lambda x: -float(x["best_member_px"]))[:12],
        "mean_signal_kept": float(np.exp(-(rms**2) / (4 * KERNEL_PX**2)).mean()),
        "largest_px_by_radial": [
            {"from": a, "to": b, "orbits": int(use.sum()), "largest_px": float(miss[use].max()) if use.any() else None}
            for a, b in bands
            for use in [(radial >= a) & (radial < b)]
        ],
    }


def exploratory(kernel: str, cache: Path) -> dict[str, Any]:
    """Everything added after the predictions were tested."""
    headings = [(kernel, d, h) for d in (33.0, 36.3) for h in (0.0, 45.0, 90.0, 135.0, 180.0, 225.0, 270.0, 315.0)]
    sides = list(itertools.product((-1.0, 1.0), repeat=4))
    halves = [tuple(x / 2 for x in side) for side in sides]
    points = [(kernel, name, unit, name == "ccd3") for name in BOXES for unit in (*sides, *halves)]
    # One edge of each box, from inside to the bound limit.
    edge = [(kernel, "ccd4", (-1.0, 1.0, -1.0, x), False) for x in (-0.9, -0.95, -0.98, -0.99, -0.995, -0.999, -1.0)]
    # The same edge of the CCD 3 box, at the nearest distance that the admission rule lets in.
    edge += [(kernel, "ccd3", (-0.5567, 1.0, -1.0, x), True) for x in (-0.9, -0.98, -0.99, -1.0)]
    even = 2 * qmc.Halton(4, scramble=False).random(SAMPLE + 1)[1:] - 1
    sample = [(kernel, name, tuple(map(float, unit)), name == "ccd3") for name in BOXES for unit in even]
    fine, coarse = tuple(np.linspace(-1, 1, 9)), (-1.0, -0.5, 0.0, 0.5, 1.0)
    grid = [
        (kernel, "ccd3", tuple(map(float, unit)), True)
        for unit in itertools.product(fine, coarse, coarse, (-1.0, -0.99, -0.5, 0.0, 0.5, 0.99, 1.0))
    ]
    bound = [x for x in parallel.ordered_map(corner_task, grid, min_items=2) if x is not None]
    admitted = sorted((x for x in bound if "best_member_px" in x), key=lambda x: -float(x["best_member_px"]))
    drawn = [
        x for x in parallel.ordered_map(corner_task, sample, min_items=2) if x is not None and "best_member_px" in x
    ]
    side = (-1.0, -0.75, -0.5, 0.0, 0.5, 0.75, 1.0)
    limit = {
        name: [
            x
            for x in parallel.ordered_map(
                corner_task,
                [
                    (kernel, name, (float(a), b, c, -1.0), name == "ccd3")
                    for a in np.linspace(-1, 1, steps)
                    for b in side
                    for c in side
                ],
                min_items=2,
            )
            if x is not None and "best_member_px" in x
        ]
        for name, steps in (("ccd4", 21), ("ccd3", 81))
    }
    bodies = Bodies(kernel)
    times, labels = epochs()
    state = start_states((bodies.at("earth", np.array([T0]))[0] - bodies.at("sun", np.array([T0]))[0])[0])[4]
    still = reference_line(bodies, state["r0"], state["v0"], times)[0]
    light = reference_line(bodies, state["r0"], state["v0"], times, light=True)[0]
    return {
        "observer_and_sectors": variants(kernel, cache),
        "headings": parallel.ordered_map(heading_task, headings, min_items=2),
        "box_points": [x for x in parallel.ordered_map(corner_task, points, min_items=2) if x is not None],
        "edges": parallel.ordered_map(corner_task, edge, min_items=2),
        "even_sample": {name: spread([x for x in drawn if x["family"] == name]) for name in BOXES},
        "inward_limit": {name: spread(rows) for name, rows in limit.items()},
        "ccd3_grid": {"points": len(grid), "bound": len(bound), "admitted": len(admitted), "worst": admitted[:12]},
        "light_time_px": by_sector(angle_px(still, light), labels),
    }


def ephemeris_gap(kernel: str) -> float:
    """Largest difference of the heliocentric Earth, builtin against the kernel, in arcsec at 30 au."""
    times = np.arange(1100.0, 4400.0, 5.0)
    places = [Bodies(k).at("earth", times)[0] - Bodies(k).at("sun", times)[0] for k in ("builtin", kernel)]
    return float(np.degrees(np.linalg.norm(places[0] - places[1], axis=1).max() / 30.0) * 3600.0)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def self_test() -> None:
    """The comparison sees a planted error, and the fit returns its own family."""
    n, east, north = basis(*FIELD)
    r0, v0, days = 36.0 * n, 0.9 * math.sqrt(GM_SUN / 36.0) * east, np.array([1500.0])
    truth = exact_two_body(r0, v0, days, GM_SUN)
    wrong = exact_two_body(r0, v0 * 1.001, days, GM_SUN)
    if angle_px(truth, truth)[0] != 0 or not 0.5 < angle_px(wrong, truth)[0] < 2:
        raise AssertionError("the comparison misses a speed error of one part in a thousand")
    kepler = functions(TESS / "blind_s19_cross_data.py", ("stumpff", "kepler"), {"GM_SUN": GM_SUN})["kepler"]
    times, _ = epochs()
    still = np.zeros((len(times), 3))
    still[:, 0] = np.cos(times * 0.0172)
    still[:, 1] = np.sin(times * 0.0172)
    speed = float(v0 @ east)
    line = kepler(r0[None, :], v0[None, :], times - T0)[0] - still
    line /= np.linalg.norm(line, axis=1, keepdims=True)
    fit = absorb(line, still, times, (n, east, north, np.zeros(3), (36.2, speed * 1.001, 1e-6, 1e-6)), kepler)
    if fit["residual"].max() > 1e-4 or abs(fit["distance"] - 36.0) > 1e-3:
        raise AssertionError("the fit does not return a member of its own family")
    print("self-test passed")


def run(kernel: str, cache: Path) -> dict[str, Any]:
    cache.mkdir(parents=True, exist_ok=True)
    bodies = Bodies(kernel)
    now = np.array([T0])
    states = start_states((bodies.at("earth", now)[0] - bodies.at("sun", now)[0])[0])
    solved = parallel.ordered_map(solver_task, states, min_items=2)
    models = parallel.ordered_map(model_task, [(kernel, s) for s in states], min_items=2)
    paths = {path for path, _ in solvers().values()}
    return {
        "kernel_sha256": digest(Path(kernel)),
        "sources": {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)},
        "solver_px": {name: max(row[name] for row in solved) for name in solved[0]},
        "models": models,
        "known_body": known_body(cache),
        "exploratory": exploratory(kernel, cache),
        "ephemeris_arcsec_at_30_au": ephemeris_gap(kernel),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", nargs="?", choices=("run",))
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--kernel")
    parser.add_argument("--horizons", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.mode != "run" or not args.kernel or not args.horizons:
        parser.error("run needs --kernel and --horizons")
    text = json.dumps(run(args.kernel, args.horizons), indent=1, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
