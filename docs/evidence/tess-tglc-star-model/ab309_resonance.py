"""Whether (2015 AB309) keeps the 3:2 rhythm with Neptune: its orbit and its errors carried for a million years.

  ab309_resonance.py states WORK       the orbits through the published places alone, without a later season and through
                                       all, each with states one error away to each side, for the last ten as well, and
                                       Pluto and the giant planets, from Horizons
  ab309_resonance.py run [--check]     the angle 3 L - 2 L(Neptune) - perihelion of each state

An orbit in the resonance has an angle that swings about 180 degrees; outside it the angle goes round. All states are
from the center of mass of the Solar System. The Sun, the four giant planets and bodies without mass are stepped
together with a fourth-order symplectic scheme. Pluto must swing by 80 to 86 degrees to each side, its published range
(arXiv:2204.04121), within 3, and Pluto moved outward by 1 au must go round, or the run refuses to report.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "ab309-ztf-seasons"
GM_SUN = 2.9591220828559115e-04 * 365.25**2  # au^3 / yr^2
# DE440 system masses over the Sun's: Jupiter, Saturn, Uranus, Neptune
MASS = np.array([1.0, 126712764.1, 37940584.8418, 5794556.4, 6836527.10058])
MASS[1:] /= 132712440041.279419
TILT = math.radians(23.4392911)
STEP, YEARS, KEPT = 0.125, 1_000_000, 4000


def compiled(function: Any) -> Any:
    import numba

    return numba.njit(cache=False, fastmath=False)(function)


def pull(r: np.ndarray, gm: np.ndarray, a: np.ndarray) -> None:
    a[:] = 0.0
    for i in range(len(r)):
        for j in range(len(gm)):
            if i != j:
                x, y, z = r[j, 0] - r[i, 0], r[j, 1] - r[i, 1], r[j, 2] - r[i, 2]
                s = gm[j] / (x * x + y * y + z * z) ** 1.5
                a[i, 0] += s * x
                a[i, 1] += s * y
                a[i, 2] += s * z


def carried(state: np.ndarray, years: float = YEARS) -> np.ndarray:
    """States (time, body, 6) from a start of the Sun, four planets and bodies without mass; au and years."""
    force = compiled(pull)

    def steps(r: np.ndarray, v: np.ndarray, gm: np.ndarray, h: float, each: int, out: np.ndarray, pull: Any) -> None:
        cube = 2.0 ** (1.0 / 3.0)
        w1 = 1.0 / (2.0 - cube)
        w0 = -cube * w1
        a = np.zeros_like(r)
        for k in range(len(out)):
            for _ in range(each):
                for c, d in ((w1 / 2, w1), ((w0 + w1) / 2, w0), ((w0 + w1) / 2, w1)):
                    r += c * h * v
                    pull(r, gm, a)
                    v += d * h * a
                r += w1 / 2 * h * v
            out[k, :, :3] = r
            out[k, :, 3:] = v

    r, v = state[:, :3].copy(), state[:, 3:].copy()
    gm = GM_SUN * MASS
    for w in (r, v):
        w -= (gm[:, None] * w[:5]).sum(0) / gm.sum()
    out = np.zeros((KEPT, len(r), 6))
    compiled(steps)(r, v, gm, STEP, round(years / STEP / KEPT), out, force)
    return out


def elements(s: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Semi-major axis, eccentricity, longitude of perihelion and mean longitude of Sun-centered states."""
    r, v = s[..., :3], s[..., 3:]
    far = np.linalg.norm(r, axis=-1)
    a = 1 / (2 / far - (v**2).sum(-1) / GM_SUN)
    h = np.cross(r, v)
    e = np.cross(v, h) / GM_SUN - r / far[..., None]
    size = np.linalg.norm(e, axis=-1)
    node = np.arctan2(h[..., 0], -h[..., 1])
    along = np.stack([np.cos(node), np.sin(node), np.zeros_like(node)], -1)
    up = h / np.linalg.norm(h, axis=-1)[..., None]
    across = np.cross(up, along)

    def angle(w: np.ndarray) -> np.ndarray:
        return np.arctan2((w * across).sum(-1), (w * along).sum(-1))

    true = angle(r) - angle(e)
    eccentric = 2 * np.arctan2(np.sqrt(1 - size) * np.sin(true / 2), np.sqrt(1 + size) * np.cos(true / 2))
    peri = node + angle(e)
    return a, size, peri, peri + eccentric - size * np.sin(eccentric)


def reading(out: np.ndarray, body: int) -> dict[str, str]:
    """The angle followed through its turns; it swings when its least and greatest are less than a turn apart."""
    a, e, peri, mean = elements(out[:, body] - out[:, 0])
    neptune = elements(out[:, 4] - out[:, 0])[3]
    angle = np.degrees(np.unwrap(3 * mean - 2 * neptune - peri))
    span = float(np.ptp(angle))
    low = float(angle.min()) % 360
    return {
        "swings": "yes" if span < 360 else "no",
        "angle_low": f"{low:.0f}" if span < 360 else "-",
        "angle_span": f"{span:.0f}",
        "a_mean": f"{a.mean():.2f}",
        "e_low": f"{e.min():.3f}",
        "e_high": f"{e.max():.3f}",
    }


def states_stage(work: Path) -> None:
    sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
    import ab309_ztf_seasons as later

    hsc, warps = later.hsc, later.warps
    turn = np.array([[1, 0, 0], [0, math.cos(TILT), math.sin(TILT)], [0, -math.sin(TILT), math.cos(TILT)]])

    def row(name: str, s: np.ndarray) -> dict[str, str]:
        ecliptic = np.concatenate([turn @ s[:3], turn @ s[3:] * 365.25])
        return {"name": name} | {
            k: repr(float(x)) for k, x in zip(("x", "y", "z", "vx", "vy", "vz"), ecliptic, strict=True)
        }

    planets, epoch = hsc.planets_of(work, True), warps.orbits.EPOCH
    lines = []
    # all from the center of mass of the Solar System, as the orbit itself is
    for name, key in (("Sun", "10"), ("Jupiter", "5"), ("Saturn", "6"), ("Uranus", "7"), ("Neptune", "8")):
        lines.append(row(name, np.concatenate([planets.spline[key](epoch), planets.spline[key](epoch, 1)])))
    query = warps.orbits.vector_query("9") | {
        "START_TIME": f"'JD{epoch}'",
        "STOP_TIME": f"'JD{epoch + 1}'",
        "STEP_SIZE": "'1d'",
    }
    import urllib.parse

    text = warps.get(warps.HORIZONS + urllib.parse.urlencode(query)).decode()
    first = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()[0].split(",")
    pluto = np.array([float(x) for x in first[2:8]])
    if "KM-S" in text:
        raise ValueError("the answer is in km and seconds")
    lines += [
        row("Pluto", pluto),
        row("Pluto 1 au out", np.concatenate([pluto[:3] * (1 + 1 / 39.5), pluto[3:] / math.sqrt(1 + 1 / 39.5)])),
    ]
    for name, (state, arms) in {
        "published places": later.orbit(work, None)[:2],
        "before 2020": later.orbit(work)[:2],
        "all seasons": later.orbit(work, tuple(later.season_sets(work).values()))[:2],
    }.items():
        lines.append(row(name, state))
        for size in (1, -1, 10, -10) if name == "all seasons" else (1, -1):
            lines += [row(f"{name}, {size:+d} on axis {k + 1}", state + size * (s - state)) for k, s in enumerate(arms)]
    warps.write_rows(OUT / "resonance-states.tsv", lines)


def run_text() -> str:
    with (OUT / "resonance-states.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    state = np.array([[float(r[k]) for k in ("x", "y", "z", "vx", "vy", "vz")] for r in rows])
    out = carried(state)
    lines = []
    for k, r in enumerate(rows[5:], 5):
        got = reading(out, k)
        half = float(got["angle_span"]) / 2
        known = 77 < half < 89 if r["name"] == "Pluto" else got["swings"] == "no"
        if r["name"].startswith("Pluto") and not known:
            raise ValueError(f"the control {r['name']} reads {got}")
        lines.append(f"{r['name']}: " + "; ".join(f"{a} {b}" for a, b in got.items()))
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="stage", required=True)
    sub.add_parser("states").add_argument("work", type=Path)
    sub.add_parser("run").add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if args.stage == "states":
        states_stage(args.work)
        return 0
    text = run_text()
    if args.check:
        return int((OUT / "resonance.txt").read_text() != text)
    (OUT / "resonance.txt").write_text(text)
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
