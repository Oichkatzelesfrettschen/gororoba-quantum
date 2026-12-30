"""How far the sector 59 and sector 86 map positions of 2018 PO175 lie from its fitted orbit, in the orbit's errors.

    po175_sector_orbit.py ORBIT OUT

ORBIT holds the tables of po175_orbit_fit.py (mpc-observations.tsv, places.tsv, orbit.tsv).  OUT holds
localize.json and geometry.json of po175_sector.py and receives orbit-distance.json.  Every input is a retained
file.  Exploratory, read after the verdicts.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
# isort: off
# The orbit module imports the installed rebound, so it comes before po175_sector, whose path holds a rebound.py.
import po175_orbit_fit as orbit  # noqa: E402
import rebound  # noqa: E402
import po175_sector as sector  # noqa: E402

# isort: on
import numpy as np  # noqa: E402
from astropy.time import Time  # noqa: E402

# The published places alone do not depend on the Pan-STARRS1 places and lead; the others are cross-checks.
FITS = (("A", "ZTF"), ("B", "ZTF"), ("A", "ZTF+PS1"))
SECTORS = ("59", "86")


def state_of(elements: dict[str, float]) -> np.ndarray:
    """The inverse of po175_orbit_fit.elements: barycentric ecliptic elements to the equatorial state."""
    sim = rebound.Simulation()  # type: ignore[attr-defined]  # mypy resolves rebound to gororoba_quantum's
    sim.G = orbit.b.GAUSS
    sim.add(m=1 + orbit.b.INNER + sum(orbit.b.PLANETS.values()))
    angles = {
        key: math.radians(elements[name])
        for key, name in (("inc", "i_deg"), ("Omega", "node_deg"), ("omega", "peri_deg"), ("M", "anomaly_deg"))
    }
    sim.add(primary=sim.particles[0], m=0.0, a=elements["a_au"], e=elements["e"], **angles)
    body = sim.particles[1]
    c, s = math.cos(orbit.TILT), math.sin(orbit.TILT)
    back = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]).T
    state = np.concatenate([back @ body.xyz, back @ body.vxyz])
    gap = orbit.elements(state)[:6] - [elements[name] for name in orbit.ELEMENTS[:6]]
    gap[3:6] = (gap[3:6] + 180.0) % 360.0 - 180.0
    if not np.abs(gap).max() < 1e-7:
        raise ValueError("the state does not give the elements back")
    return state


def at_time(mjd: float, state: np.ndarray) -> dict[str, Any]:
    """An observation from Palomar in the direction of the state at a UTC date."""
    probe = {"data": "ZTF", "station": "I41", "mjd": mjd, "ra": 0.0, "dec": 0.0, "se": 1.0, "sn": 1.0}
    x, y, z = orbit.lines_a(state, *orbit.sites_a([probe]))[0]
    return probe | {"ra": math.degrees(math.atan2(y, x)) % 360.0, "dec": math.degrees(math.asin(z))}


def main(tables: Path, out: Path) -> None:
    if abs(orbit.a.T0 + 2457000.0 - 2458828.6) > 1e-9:
        raise ValueError("the fit's epoch differs from the epoch of the JPL elements")
    published = orbit.published(tables / "mpc-observations.tsv")
    data = {"ZTF": published, "ZTF+PS1": published + orbit.stacked(tables / "places.tsv")}
    jpl = {r["element"]: float(r["value"]) for r in orbit.table(tables / "orbit.tsv") if r["fitter"] == "JPL"}
    state = state_of(jpl)
    solved = orbit.parallel.ordered_map(orbit.fit_one, [(fitter, data[name]) for fitter, name in FITS], min_items=2)
    results = {(fitter, name): result for (fitter, name), result in zip(FITS, solved, strict=True)}
    geometry = json.loads((out / "geometry.json").read_text())["sectors"]
    localize = json.loads((out / "localize.json").read_text())["sectors"]
    epochs: dict[str, Any] = {}
    for number in SECTORS:
        # BTJD is TDB at the barycenter; the minutes of light time do not change a covariance here.
        mjd = float(Time(geometry[number]["middle_btjd"] + 2457000.0, format="jd", scale="tdb").utc.mjd)
        seen = at_time(mjd, state)
        fits = {}
        for (fitter, name), result in results.items():
            miss, cov = orbit.predicted(fitter, result, [seen])
            fits[f"{fitter} {name}"] = {"covariance": cov.tolist(), "jpl_less_orbit": miss.tolist()}
        epochs[number] = {"mjd_utc": mjd, "fits": fits}
    inputs = [tables / n for n in ("mpc-observations.tsv", "places.tsv", "orbit.tsv")] + [HERE / "po175_orbit_fit.py"]
    record = {
        "inputs": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        "epochs": epochs,
        "distance": sector.orbit_distances(localize, geometry, epochs),
    }
    sector.write_json(out / "orbit-distance.json", record)
    print(json.dumps(record["distance"], indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
