"""Whether the CCD 4 body librates in Neptune's 3:2 resonance: its orbit sample beside the Sun and four giant planets.

    blind_s19_ccd4_resonance.py OUT [--megayears 10] [--orbits 60]

The states of the planets' systems come from JPL Horizons at the epoch of the sample. Two real bodies are
the controls: Pluto, which librates, and Quaoar at 43 au, which does not. The angle is 3 L - 2 L(Neptune) - longitude of perihelion, barycentric.
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import math
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

import rebound

HERE = Path(__file__).resolve().parent
ORBITS = HERE / "blind-s19-ccd4" / "seasons" / "orbits-three-seasons.tsv.gz"
# The epoch of the sample, JD 2458828.6 UTC, on the time scale of Horizons vectors
EPOCH = 2458828.6 + 69.184 / 86400
YEAR = 365.25
# G in au^3 / (solar mass day^2); the Sun takes the terrestrial planets' mass
G, SUN = 2.9591220828559115e-04, 1.0000059769
PLANETS = {"5": 1 / 1047.348644, "6": 1 / 3497.9018, "7": 1 / 22902.98, "8": 1 / 19412.26}
CONTROLS = {"Pluto": "9", "Quaoar": "50000;"}
TILT = math.radians(23.4392911)


def horizons(command):
    query = {"format": "json", "COMMAND": f"'{command}'", "OBJ_DATA": "'NO'", "EPHEM_TYPE": "'VECTORS'"}
    query |= {"CENTER": "'500@0'", "REF_PLANE": "'ECLIPTIC'", "VEC_TABLE": "'2'", "OUT_UNITS": "'AU-D'"}
    query |= {"TLIST": f"'{EPOCH}'", "CSV_FORMAT": "'YES'"}
    url = f"https://ssd.jpl.nasa.gov/api/horizons.api?{urllib.parse.urlencode(query)}"
    with urllib.request.urlopen(url, timeout=120) as answer:  # noqa: S310
        text = json.load(answer)["result"]
    row = text.split("$$SOE")[1].split("$$EOE")[0].strip().split(",")
    return np.array([float(v) for v in row[2:8]])


def ecliptic(states):
    turn = np.array([[1, 0, 0], [0, math.cos(TILT), math.sin(TILT)], [0, -math.sin(TILT), math.cos(TILT)]])
    return np.concatenate([states[:, :3] @ turn.T, states[:, 3:] @ turn.T], 1)


def spread(angles):
    """The smallest arc, degrees, that holds every angle of a series; a circulating one fills the circle."""
    a = np.sort(np.mod(angles, 360.0))
    return 360.0 - float(np.max(np.diff(np.append(a, a[0] + 360.0))))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out", type=Path)
    parser.add_argument("--megayears", type=float, default=10.0)
    parser.add_argument("--orbits", type=int, default=60)
    parser.add_argument("--step", type=float, default=0.4)
    args = parser.parse_args(argv)
    sample = np.loadtxt(io.StringIO(gzip.decompress(ORBITS.read_bytes()).decode()), skiprows=1)
    sample = ecliptic(sample[:: len(sample) // args.orbits][: args.orbits])
    names = [*CONTROLS, *(f"orbit {k}" for k in range(len(sample)))]
    states = np.concatenate([np.array([horizons(c) for c in CONTROLS.values()]), sample])
    sim = rebound.Simulation()
    sim.G = G
    for mass, state in [(SUN, horizons("10")), *((m, horizons(c)) for c, m in PLANETS.items())]:
        sim.add(m=mass, x=state[0], y=state[1], z=state[2], vx=state[3], vy=state[4], vz=state[5])
    sim.N_active = 5
    for s in states:
        sim.add(m=0.0, x=s[0], y=s[1], z=s[2], vx=s[3], vy=s[4], vz=s[5])
    sim.move_to_com()
    sim.integrator = "whfast"
    sim.dt = args.step * YEAR
    start = sim.energy()
    times = np.arange(0.0, args.megayears * 1e6, 2000.0) * YEAR
    angle, axis = np.empty((len(times), len(states))), np.empty((len(times), len(states)))
    for k, t in enumerate(times):
        sim.integrate(t, exact_finish_time=0)
        center = sim.com()
        neptune = sim.particles[4].orbit(primary=center).l
        for j in range(len(states)):
            o = sim.particles[5 + j].orbit(primary=center)
            angle[k, j] = math.degrees(3 * o.l - 2 * neptune - o.pomega) % 360.0
            axis[k, j] = o.a
    print(
        f"rebound {rebound.__version__}, {args.megayears:g} million years by {args.step:g} years,",
        f"energy drift {abs(sim.energy() / start - 1):.1e}",
    )
    lines = ["body\tcenter_deg\tarc_deg\tmean_a_au\tleast_a_au\tlargest_a_au"]
    for j, name in enumerate(names):
        middle = math.degrees(np.angle(np.exp(1j * np.radians(angle[:, j])).mean())) % 360.0
        lines.append(
            f"{name}\t{middle:.1f}\t{spread(angle[:, j]):.1f}\t{axis[:, j].mean():.4f}"
            f"\t{axis[:, j].min():.4f}\t{axis[:, j].max():.4f}"
        )
    args.out.write_text("\n".join(lines) + "\n")
    arcs = np.array([spread(angle[:, j]) for j in range(len(CONTROLS), len(names))])
    for line in lines[: 1 + len(CONTROLS)]:
        print(line)
    print(
        f"orbits {len(arcs)}: librating (arc under 340 degrees) {(arcs < 340).sum()};",
        f"arc {arcs.min():.1f} to {arcs.max():.1f}",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
