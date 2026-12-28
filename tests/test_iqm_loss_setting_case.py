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


NONE = dict.fromkeys(case.LEAST, 0.0)


def shares(cause: dict[str, float], t1: float = 0.0) -> case.Shares:
    """Wrong shares without shots; t1 is the loss of a cycle with pulses by relaxation."""
    out = {}
    for cell, end in itertools.product(case.cells(), case.ENDS):
        pulses, _, gates = cell
        time = gates * (case.CZ_SECONDS / (case.CZ_SECONDS + case.PULSE_SECONDS) if pulses == "bare" else 1.0)
        lost = 1 - (1 - case.wrong_by(cause, *cell, end)) * (1 - t1) ** time
        out[(*cell, end)] = (0.05 + 0.85 * lost, 1e-6)
    return out


def test_each_cause_shows_in_its_own_contrast() -> None:
    for name, cause in case.CAUSES.items():
        made = case.assess(shares(cause, 0.005), NONE)["contrasts"]
        found = {k for k, row in made.items() if row[3] == "present"}
        require(found == case.TRUE[name] - {"sequences differ"}, f"{name}: {made}")
    require("void" in case.assess({k: (0.3, 1e-6) for k in shares({})}, NONE), "a blind reading is read")


def test_the_sequences_are_complementary_at_every_length() -> None:
    for n, phase in itertools.product((2, 4, 8, 16), (0.0, 0.7, 2.0, 3.1)):
        turns = np.exp(1j * phase * np.arange(n))
        total = sum(float(abs(case.signs(n)[end][:n] @ turns)) ** 2 for end in case.ENDS)
        require(abs(total - 2 * n) < 1e-9, f"{n} gates, phase {phase}: {total}")


def test_only_a_loss_with_a_phase_parts_the_sequences() -> None:
    for name in ("each gate", "pulses beside a gate", "a loss that keeps its phase"):
        row = {k: (v, 5e-4) for k, (v, _) in shares(case.CAUSES[name]).items()}
        differ = case.sequences(row)["differ"]
        require(differ == ("sequences differ" in case.TRUE[name]), f"{name}: {case.sequences(row)}")


def test_the_published_errors_are_taken_off() -> None:
    law = shares({"pulse": 0.03})
    made = case.assess(law, NONE)["contrasts"]["pulses"]
    require(made[3] == "present", f"{made}")
    made = case.assess(law, NONE | {"pulses": made[0]})["contrasts"]["pulses"]
    require(made[3] == "absent", f"{made}")


def test_the_published_model_reads_the_center_and_its_waits() -> None:
    directory = str(case.CASE_DIR / "calibration")
    rows = {c["name"]: c for c in ROWS}
    for patch in STARS:
        value = {
            k: case.published_share((rows[f"{k}-both-c0"], patch, directory))
            for k in ("zero-1-0-e0", "zero-1-0-e1", "rest-1-16-e1", "idle-1-16-e1")
        }
        require(value["zero-1-0-e0"] < 0.1 and value["zero-1-0-e1"] < 0.2, f"{patch}: {value}")
        least = min(value["rest-1-16-e1"], value["idle-1-16-e1"])
        require(value["zero-1-0-e1"] + 0.01 < least < 0.4, f"{patch}: {value}")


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
    known = [{"contrasts": NONE}] * 2
    found = case.read_shots([c["name"] for c in ROWS], shots, [list(p) for p in STARS], known)
    states = {q: {k for k, r in made["contrasts"].items() if r[3] == "present"} for q, made in found["stars"].items()}
    require(states == {"QB8": {"couplers", "gates"}, "QB16": set()}, f"{states}")
    for made in found["stars"].values():
        rule, common = made["contrasts"], made["one offset a circuit"]["contrasts"]
        require(all(common[k][:2] == rule[k][:2] for k in rule), "the offset moves an error, no value")
        # The first gate rests on cells with up to six entries of one circuit.
        require(common["first gate"][2] > 1.4 * rule["first gate"][2], f"{common['first gate']}")
        require(all(common[k][2] >= rule[k][2] for k in rule), "a common offset lowers no error")
    require(
        max(abs(v) for row in found["joint_errors"].values() for v in row.values()) < 0.01, "joint errors from none"
    )
