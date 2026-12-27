"""Case that crosses CZ gates with pulses, couplers and stars (scripts/iqm_loss_setting_case.py)."""

from __future__ import annotations

import collections
import itertools
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_link_check as link_check  # noqa: E402
import iqm_loss_setting_case as case  # noqa: E402

import qrng_seeds  # noqa: E402

STARS = (("QB13", "QB3", "QB8", "QB9"), ("QB11", "QB15", "QB16", "QB17"))
ROWS = case.circuits(STARS, qrng_seeds.resolve(case.SEED)[0])


def require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def part(circuit: case.Step, patch: tuple[str, ...]) -> case.Step:
    """The steps of one star, named as those of the first, without waits."""
    rename = dict(zip(patch, STARS[0], strict=True))
    steps = [
        {**s, "locus": [rename[q] for q in s["locus"]]}
        for s in circuit["instructions"]
        if s["name"] in ("prx", "cz") and set(s["locus"]) <= set(patch)
    ]
    return {"name": circuit["name"], "instructions": [*steps, case.star.measure(STARS[0])]}


def test_every_star_ends_where_the_reader_expects_it() -> None:
    for circuit in ROWS:
        where, end = circuit["name"].split("-")[4], int(circuit["name"].split("-")[3][1])
        for n, patch in enumerate(STARS):
            own = part(circuit, patch)
            if where in ("both", "again", "third", ("first", "second")[n]):
                bits = link_check.ideal_bits(own, STARS[0])
                require(tuple(bits) == (0, 0, end, 0), f"{circuit['name']} {patch}: {bits}")
            else:
                require(len(own["instructions"]) == 1, f"{circuit['name']}: the star at rest is driven")


def test_the_cells_hold_their_gates_and_the_copies_run_backward() -> None:
    names = [c["name"] for c in ROWS]
    require(len(names) == len(set(names)) <= case.base.MAX_CIRCUITS, "names repeat or are too many")
    half = len(names) // 2
    require([n[:-1] for n in names[:half]] == [n[:-1] for n in names[half:]][::-1], "the second block is no mirror")
    for circuit in ROWS:
        pulses, couplers, gates, _, where, _ = circuit["name"].split("-")
        for patch in STARS if where == "both" else ():
            steps = part(circuit, patch)["instructions"]
            kinds = collections.Counter(s["name"] for s in steps)
            played = int(gates) if pulses in case.LADDER else 0
            require(kinds["cz"] == played, f"{circuit['name']}: {kinds}")
            pairs = {tuple(s["locus"]) for s in steps if s["name"] == "cz"}
            require(len(pairs) == min(int(couplers), played), f"{circuit['name']}: {pairs}")
            pulsed = 8 * int(gates) if pulses in ("pulsed", "idle") else 0
            require(kinds["prx"] in (pulsed + 7, pulsed + 8), f"{circuit['name']}: {kinds}")


def shares(cause: dict[str, float]) -> dict[tuple[str, int, int, int], tuple[float, float]]:
    out = {}
    for cell, end in itertools.product(case.cells(), case.ENDS):
        first, lost = case.expected_loss(cause, *cell)
        out[(*cell, end)] = (0.05 + 0.85 * (first * (0.25 if end else 0.75) + (1 - first) * lost), 1e-6)
    return out


def test_each_cause_shows_in_its_own_contrast() -> None:
    for name, cause in case.CAUSES.items():
        made = case.assess(shares(cause))["contrasts"]
        found = {k for k, row in made.items() if row[2] == "present"}
        require(found == case.TRUE[name], f"{name}: {made}")
    require("void" in case.assess({k: (0.3, 1e-6) for k in shares({})}), "a blind reading is read")


def test_the_reader_finds_a_loss_on_one_star_alone() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(case.PLAN_SEED)[0])
    law, sound = shares(case.CAUSES["couplers"]), shares({})
    shots = []
    for circuit in ROWS:
        pulses, couplers, gates, end, _, _ = circuit["name"].split("-")
        key = (pulses, int(couplers), int(gates), int(end[1]))
        wrong = np.zeros((2000, 8), dtype=int)
        for n, table in enumerate((law, sound)):
            wrong[:, 4 * n + case.CENTER] = draws.random(2000) < table[key][0]
        wrong[:, [case.CENTER, 4 + case.CENTER]] ^= int(end[1])
        shots.append({"m": wrong.tolist()})
    found = case.read_shots([c["name"] for c in ROWS], shots, [list(p) for p in STARS])
    states = {q: {k for k, r in made["contrasts"].items() if r[2] == "present"} for q, made in found["stars"].items()}
    require(states == {"QB8": {"couplers", "gates"}, "QB16": set()}, f"{states}")
    require(
        max(abs(v) for row in found["joint_errors"].values() for v in row.values()) < 0.01, "joint errors from none"
    )
