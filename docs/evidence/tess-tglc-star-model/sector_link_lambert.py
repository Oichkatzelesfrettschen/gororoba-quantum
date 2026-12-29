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


def adam(r1: np.ndarray, r2: np.ndarray, dt: np.ndarray, **settings: Any) -> np.ndarray:
    """ADAM Core's velocity at r1, in the call of sector_link.lambert; NaN where the input is not finite. ADAM Core
    takes the sense of motion, so each arc gets the sense that goes the short way round, as the linker's step does."""
    solve = importlib.import_module("adam_core.dynamics.lambert").solve_lambert
    turn, shape = ecliptic(), np.broadcast_shapes(r1.shape, r2.shape)
    a, b = (np.broadcast_to(r, shape).reshape(-1, 3) @ turn.T for r in (r1, r2))
    t = np.broadcast_to(dt, shape[:-1]).reshape(-1)
    good = np.isfinite(a).all(1) & np.isfinite(b).all(1) & np.isfinite(t) & (t > 0)
    out = np.full(a.shape, np.nan)
    onward = np.cross(a, b)[:, 2] >= 0
    for sense in (True, False):
        pick = good & (onward == sense)
        if pick.any():
            ends = (np.ascontiguousarray(r[pick]) for r in (a, b))
            out[pick] = solve(*ends, t[pick], mu=sector_link.GM, prograde=sense, **settings)[0]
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
    """Chi-square by both solvers at the orbit that the linker finds with its own, infinite where refused."""
    lines, rates, other = task
    both = (control.sectors()["19"], control.sectors()[other])
    out = []
    with np.errstate(all="ignore"):
        x = sector_link.link(lines, rates, control.HAN, both, control.LEVEL)[1]
        try:
            for solver in (OWN, adam):
                sector_link.lambert = solver
                miss = (sector_link.motions(x, lines, both) - rates) / control.HAN
                good = sector_link.allowed(*sector_link.orbit(x, lines, both)[:2])
                out.append(np.where(good, (miss * miss).sum(-1), np.inf))
        finally:
            sector_link.lambert = OWN
    return np.stack(out, 1)


def trial_arcs(other: str) -> list[str]:
    """How far each velocity ends from the second place, on the starts of the linker for every 230th same-body pair,
    over the length of the arc."""
    u = control.pair_sets(other)[0]["same body"][0][:: 10 * STRIDE]
    both = (control.sectors()["19"], control.sectors()[other])
    starts = sector_link.ladder()
    x = np.broadcast_to(starts, (len(u), *starts.shape))
    r1, own, r2, _, near, far = sector_link.orbit(x, np.broadcast_to(u[:, None], (*x.shape[:2], 2, 3)), both)
    gone = both[1].times[both[1].middle] - both[0].times[both[0].middle] - (far - near) / sector_link.LIGHT
    bound = (own * own).sum(-1) < 2 * sector_link.GM / np.linalg.norm(r1, axis=-1)
    text = []
    for name, v in (("the linker's", own), ("ADAM Core's", adam(r1, r2, gone))):
        tasks = list(zip(r1.reshape(-1, 3), v.reshape(-1, 3), gone.reshape(-1), strict=True))
        end = np.array(parallel.ordered_map(integrated, tasks)).reshape(r2.shape)
        miss = np.linalg.norm(end - r2, axis=-1) / np.linalg.norm(r2 - r1, axis=-1)
        for kind, pick in (("bound", bound), ("unbound", ~bound)):
            if pick.any():
                head = f"added: starts of the linker, sector {other}, {kind}, miss of {name} arc"
                text.append(f"{head}, {(miss[pick] > 1e-6).sum()} above 1e-6\t{pick.sum()}\t{miss[pick].max():.1e}")
    return text


def after() -> list[str]:
    """Two checks added once the first table was read: which solver holds the orbit, and whether both agree where the
    linker ends."""
    text = []
    r, v = limits()
    for arc in ARCS:
        end = np.array(parallel.ordered_map(integrated, [(a, b, arc) for a, b in zip(r, v, strict=True)]))
        dt = np.full(len(r), arc)
        near = np.maximum(np.linalg.norm(r, axis=1), np.linalg.norm(end, axis=1)) <= sector_link.FAR
        tight = adam(r, end, dt, tol=1e-14, max_iter=200)
        for name, got in (
            ("the linker's", OWN(r, end, dt)),
            ("ADAM Core's", adam(r, end, dt)),
            ("ADAM Core's at a tolerance of 1e-14 and 200 steps,", tight),
        ):
            off = apart(got, v)
            for place, pick in (("within 1,000 au", near), ("beyond", ~near)):
                head = f"added: integrated limit orbits {place}, {arc:.0f} days, {name} velocity"
                text.append(f"{head}, {(off[pick] > 1e-8).sum()} above 1e-8\t{pick.sum()}\t{off[pick].max():.1e}")
        end = sector_link.propagate(r, -v, dt)[0]
        back = apart(adam(r, end, dt), OWN(r, end, dt))[near]
        text.append(f"added: those within 1,000 au run backward, {arc:.0f} days\t{near.sum()}\t{back.max():.1e}")
    for other in control.PAIRS:
        text += trial_arcs(other)
        u, m = (s[::STRIDE] for s in control.pair_sets(other)[0]["same body"])
        tasks = [(u[i : i + 20], m[i : i + 20], other) for i in range(0, len(u), 20)]
        chi = np.concatenate(parallel.ordered_map(at_best, tasks, min_items=2)).T
        held = np.isfinite(chi)
        gap = np.abs(chi[0] - chi[1])[held.all(0)].max()
        head = f"added: sector {other}, same body, chi-square at the linker's orbit"
        text.append(f"{head}, {(chi < control.LEVEL).sum(1).tolist()} link\t{held.sum(1).tolist()}\t{gap:.1e}")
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
        f"bodies, sector {other}, velocity\t{len(x)}\t{apart(second, v1).max():.1e}",
        f"bodies, sector {other}, motion in arcsec a day\t{len(x)}\t{np.abs(ours - theirs).max():.1e}",
    ]


def links(mark: str, body: int, false: int) -> list[str]:
    """What both solvers link of every 23rd same-body pair and every 115th false pair, from the two places given on."""
    text = []
    for other in control.PAIRS:
        sets: Any = control.pair_sets(other)[0]
        for kind, (start, stride) in (
            ("same body", (body, STRIDE)),
            ("two false peaks, moved on", (false, 5 * STRIDE)),
        ):
            u, m = (s[start::stride] for s in sets[kind])
            tasks = [(u[i : i + 20], m[i : i + 20], other, own) for own in (True, False) for i in range(0, len(u), 20)]
            chi = np.concatenate(parallel.ordered_map(linked, tasks, min_items=2)).reshape(2, -1)
            ours, theirs = chi < control.LEVEL
            # a pair that has an orbit with one solver alone counts as an infinite difference
            low = chi[:, (chi < 10).any(0)]
            most = f"{np.abs(low[0] - low[1]).max():.1e}" if low.size else "none"
            name = f"{mark}links, sector {other}, {kind}"
            text.append(f"{name}: {ours.sum()} and {theirs.sum()}, {(ours != theirs).sum()} differ\t{len(u)}\t{most}")
    return text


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
        text.append(f"limit orbits, {arc:.0f} days, velocity\t{allowed.sum()}\t{apart(b, a)[allowed].max():.1e}")
        text.append(f"limit orbits, {arc:.0f} days, ADAM Core and the orbit\t{len(r)}\t{apart(b, v).max():.1e}")
    text += links("", 0, 0)
    return "\n".join(text + after() + links("second sample: ", 11, 57)) + "\n"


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
