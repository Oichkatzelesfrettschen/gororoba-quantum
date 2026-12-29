"""Compare the Lambert solver of the two-sector linker with that of ADAM Core, Izzo's method in Rust.

  sector_link_lambert.py [--check]

Needs adam-core (0.9.0 for the retained table) beside numpy; an interpreter of its own will do. Writes
sector-linking/lambert.tsv, or compares it. The record is sector-linking/PREDICTIONS-lambert.md.
"""

from __future__ import annotations

import importlib
import itertools
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import sector_link_control as control  # noqa: E402

import parallel  # noqa: E402
from tess import sector_link  # noqa: E402

TABLE = control.OUT / "lambert.tsv"
OWN = sector_link.lambert
STRIDE = 23
ARCS = (27.0, 1095.0, 1470.0)


def ecliptic() -> np.ndarray:
    """Rows that turn equatorial axes into ecliptic ones; ADAM Core calls an orbit prograde by the third axis."""
    x = np.array([1.0, 0.0, 0.0])
    return np.stack([x, np.cross(sector_link.POLE, x), sector_link.POLE])


def adam(r1: np.ndarray, r2: np.ndarray, dt: np.ndarray) -> np.ndarray:
    """ADAM Core's velocity at r1, in the call of sector_link.lambert; NaN where the input is not finite."""
    solve = importlib.import_module("adam_core.dynamics.lambert").solve_lambert
    turn, shape = ecliptic(), np.broadcast_shapes(r1.shape, r2.shape)
    a, b = (np.broadcast_to(r, shape).reshape(-1, 3) @ turn.T for r in (r1, r2))
    t = np.broadcast_to(dt, shape[:-1]).reshape(-1)
    good = np.isfinite(a).all(1) & np.isfinite(b).all(1) & np.isfinite(t) & (t > 0)
    out = np.full(a.shape, np.nan)
    if good.any():
        out[good] = solve(np.ascontiguousarray(a[good]), np.ascontiguousarray(b[good]), t[good], mu=sector_link.GM)[0]
    return (out @ turn).reshape(shape)


def limits() -> tuple[np.ndarray, np.ndarray]:
    """Places and velocities on 216 orbits at and near the limits of the linker."""
    places, speeds = [], []
    for q, e, tilt, node, f in itertools.product(
        (15.001, 40.0, 300.0), (0.0, 0.5, 0.899), (0.0, 30.0, 59.99), (0.0, 130.0), (0.0, 70.0, 180.0, 290.0)
    ):
        i, w, true = np.radians([tilt, node, f])
        p = q * (1 + e)
        r = p / (1 + e * np.cos(true)) * np.array([np.cos(true), np.sin(true), 0.0])
        v = np.sqrt(sector_link.GM / p) * np.array([-np.sin(true), e + np.cos(true), 0.0])
        lean = np.array([[1, 0, 0], [0, np.cos(i), -np.sin(i)], [0, np.sin(i), np.cos(i)]])
        turn = np.array([[np.cos(w), -np.sin(w), 0], [np.sin(w), np.cos(w), 0], [0, 0, 1]])
        places.append(turn @ lean @ r @ ecliptic())
        speeds.append(turn @ lean @ v @ ecliptic())
    return np.array(places), np.array(speeds)


def apart(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The difference of two velocities over the size of the second."""
    return np.asarray(np.linalg.norm(a - b, axis=-1) / np.linalg.norm(b, axis=-1))


def integrated(task: tuple[np.ndarray, np.ndarray, float]) -> np.ndarray:
    """The place on an orbit after an arc by numerical integration, which neither solver uses."""
    from scipy.integrate import solve_ivp

    r, v, arc = task

    def pull(_: float, y: np.ndarray) -> np.ndarray:
        return np.r_[y[3:], -sector_link.GM * y[:3] / np.linalg.norm(y[:3]) ** 3]

    end: np.ndarray = solve_ivp(pull, (0.0, arc), np.r_[r, v], method="DOP853", rtol=1e-13, atol=1e-16).y[:3, -1]
    return end


def at_best(task: tuple[np.ndarray, np.ndarray, str]) -> np.ndarray:
    """Chi-square by both solvers at the orbit that the linker finds with its own; NaN for a pair without one."""
    lines, rates, other = task
    both = (control.sectors()["19"], control.sectors()[other])
    out = []
    with np.errstate(all="ignore"):
        chi, x = sector_link.link(lines, rates, control.HAN, both, control.LEVEL)
        for solver in (OWN, adam):
            sector_link.lambert = solver
            miss = (sector_link.motions(x, lines, both) - rates) / control.HAN
            out.append(np.where(np.isfinite(chi), (miss * miss).sum(-1), np.nan))
    sector_link.lambert = OWN
    return np.stack(out, 1)


def after() -> list[str]:
    """Two checks added once the first table was read: which solver holds the orbit, and whether both agree where the
    linker ends."""
    text = []
    r, v = limits()
    for arc in ARCS:
        end = np.array(parallel.ordered_map(integrated, [(a, b, arc) for a, b in zip(r, v, strict=True)]))
        dt = np.full(len(r), arc)
        turn = np.degrees(np.arctan2(np.linalg.norm(np.cross(r, end), axis=1), (r * end).sum(1)))
        for name, solver in (("the linker's", OWN), ("ADAM Core's", adam)):
            off = apart(solver(r, end, dt), v)
            far = off > 1e-6
            last = f", their arcs at most {turn[far].max():.5f} degrees" if far.any() else ""
            head = f"added: integrated limit orbits, {arc:.0f} days, {name} velocity"
            text.append(f"{head}, {far.sum()} above 1e-6{last}\t{len(r)}\t{off.max():.1e}")
    for other in control.PAIRS:
        u, m = (s[::STRIDE] for s in control.pair_sets(other)[0]["same body"])
        tasks = [(u[i : i + 20], m[i : i + 20], other) for i in range(0, len(u), 20)]
        chi = np.concatenate(parallel.ordered_map(at_best, tasks, min_items=2)).T
        held = np.isfinite(chi[0])
        gap = np.abs(chi[0] - chi[1])[held].max()
        text.append(f"added: sector {other}, same body, chi-square at the linker's orbit\t{held.sum()}\t{gap:.1e}")
    return text


def linked(task: tuple[np.ndarray, np.ndarray, str, bool]) -> np.ndarray:
    """Chi-square of each pair with one of the two solvers."""
    lines, rates, other, own = task
    both = (control.sectors()["19"], control.sectors()[other])
    sector_link.lambert = OWN if own else adam
    try:
        with np.errstate(all="ignore"):
            return sector_link.link(lines, rates, control.HAN, both, control.LEVEL)[0]
    finally:
        sector_link.lambert = OWN


def bodies(other: str) -> list[str]:
    """The catalogued bodies at their true distances: the velocities, and the motions they give in both sectors."""
    held = control.sectors()
    both, k = (held["19"], held[other]), list(control.MIDDLE).index(other)
    lines = control.known()[1]
    u = np.stack([lines[:, 0], lines[:, k]], 1)
    x = control.true_orbit(other)
    r1, v1, r2, _, near, far = sector_link.orbit(x, u, both)
    gone = both[1].times[both[1].middle] - both[0].times[both[0].middle] - (far - near) / sector_link.LIGHT
    second = adam(r1, r2, gone)
    ours = sector_link.motions(x, u, both)
    sector_link.lambert = adam
    try:
        theirs = sector_link.motions(x, u, both)
    finally:
        sector_link.lambert = OWN
    return [
        f"bodies, sector {other}, velocity\t{len(x)}\t{apart(v1, second).max():.1e}",
        f"bodies, sector {other}, motion in arcsec a day\t{len(x)}\t{np.abs(ours - theirs).max():.1e}",
    ]


def table() -> str:
    text = ["case\tcount\tlargest_difference"]
    for other in control.PAIRS:
        text += bodies(other)
    r, v = limits()
    allowed = sector_link.allowed(r, v)
    for arc in ARCS:
        dt = np.full(len(r), arc)
        end = sector_link.propagate(r, v, dt)[0]
        a, b = OWN(r, end, dt), adam(r, end, dt)
        text.append(f"limit orbits, {arc:.0f} days, velocity\t{allowed.sum()}\t{apart(a, b)[allowed].max():.1e}")
        text.append(f"limit orbits, {arc:.0f} days, ADAM Core and the orbit\t{len(r)}\t{apart(b, v).max():.1e}")
    for other in control.PAIRS:
        sets: Any = control.pair_sets(other)[0]
        for kind, stride in (("same body", STRIDE), ("two false peaks, moved on", 5 * STRIDE)):
            u, m = (s[::stride] for s in sets[kind])
            tasks = [(u[i : i + 20], m[i : i + 20], other, own) for own in (True, False) for i in range(0, len(u), 20)]
            chi = np.concatenate(parallel.ordered_map(linked, tasks, min_items=2)).reshape(2, -1)
            ours, theirs = chi < control.LEVEL
            low = chi[:, (chi < 10).any(0)]
            most = f"{np.abs(low[0] - low[1]).max():.1e}" if low.size else "none"
            name = f"links, sector {other}, {kind}"
            text.append(f"{name}: {ours.sum()} and {theirs.sum()}, {(ours != theirs).sum()} differ\t{len(u)}\t{most}")
    return "\n".join(text + after()) + "\n"


def main(argv: list[str]) -> int:
    if argv not in ([], ["--check"]):
        raise SystemExit(__doc__)
    text = table()
    print(text, end="")
    if argv:
        same = TABLE.read_text() == text
        print("the retained table" if same else "NOT the retained table")
        return int(not same)
    TABLE.write_text(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
