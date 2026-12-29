"""The circuits, the ideal bits and the verdicts of the idle-neighbor case."""

from __future__ import annotations

import collections
import itertools
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_idle_neighbor_case as case  # noqa: E402

STARS = (("QB13", "QB3", "QB8", "QB9"), ("QB11", "QB17", "QB16", "QB20"))
Bits = list[int]


def played(steps: list[dict[str, Any]], patch: tuple[str, ...], center: int | None = None, fails: bool = False) -> Bits:
    """Bits of a star whose pulses exchange levels. center: its level after the gate, and the suspect ends wrong.
    fails: the first turn 01 of the center after the gate does nothing. Level 2 reads 1."""
    level, after = dict.fromkeys(patch, 0), False
    for step in steps:
        if step["name"] == "barrier":
            continue
        if step["name"] in ("cz", "delay"):
            after = True
            level[patch[case.CENTER]] = level[patch[case.CENTER]] if center is None else center
            continue
        (qubit,) = step["locus"]
        pair = (1, 2) if step["name"] == "prx_12" else (0, 1)
        if fails and after and qubit == patch[case.CENTER] and pair == (0, 1):
            fails = False
        elif level[qubit] in pair:
            level[qubit] = pair[1 - pair.index(level[qubit])]
    return [min(level[q], 1) for q in patch]


def starts(steps: list[dict[str, Any]], patch: tuple[str, ...]) -> list[tuple[str, tuple[str, ...], int, int]]:
    """Each step with its start and end in ns, played as early as its qubits are free."""
    free, out = dict.fromkeys(patch, 0), []
    for step in steps:
        begin = max(free[q] for q in step["locus"])
        end = begin + {"prx": 16, "prx_12": 40, "cz": 40, "delay": 40, "barrier": 0}[step["name"]]
        free.update(dict.fromkeys(step["locus"], end))
        out.append((step["name"], tuple(step["locus"]), begin, end))
    return out


@pytest.mark.parametrize("cell", case.cells())
def test_the_ideal_bits_are_those_of_the_steps(cell: tuple[str, str]) -> None:
    for patch, copy in itertools.product(STARS, range(case.COPIES)):
        if played(case.steps_of(patch, *cell, copy), patch) != case.ideal(cell[1]):
            raise AssertionError(cell)


@pytest.mark.parametrize("timing", ["early", "overlap", "held", "wait"])
def test_the_untouched_leaf_turns_back_when_the_timing_says(timing: str) -> None:
    patch = STARS[0]
    rows = starts(case.steps_of(patch, timing, "flip", 0), patch)
    gate = next(row for row in rows if row[0] in ("cz", "delay"))
    leaf = [row for row in rows if row[1] == (patch[case.SUSPECT],)][-1]
    reading = [row for row in rows if row[1] == (patch[case.CENTER],)][-1]
    during = leaf[2] < gate[3]
    if during != (timing in ("early", "overlap")) or (reading[2] == gate[3]) != (timing == "early"):
        raise AssertionError((timing, gate, leaf, reading))


@pytest.mark.parametrize(
    ("kind", "in_two", "in_zero", "failing"),
    [
        ("stay", False, True, False),
        ("flip", True, True, True),
        ("twice", False, True, True),
        ("second", True, False, False),
    ],
)
def test_the_readings_tell_the_causes_apart(kind: str, in_two: bool, in_zero: bool, failing: bool) -> None:
    steps, right = case.steps_of(STARS[0], "held", kind, 0), case.ideal(kind)[case.CENTER]
    for bits, wrong in (
        (played(steps, STARS[0], center=2), in_two),
        (played(steps, STARS[0], center=0), in_zero),
        (played(steps, STARS[0], fails=True), failing),
    ):
        if (bits[case.CENTER] != right) != wrong:
            raise AssertionError((kind, bits, right))


def test_no_coherence_survives_the_copies() -> None:
    def turn(low: int, angle: float, phase: float) -> Any:
        out = np.eye(3, dtype=complex)
        c, s = np.cos(angle / 2), -1j * np.sin(angle / 2)
        out[low : low + 2, low : low + 2] = [[c, s * np.exp(-1j * phase)], [s * np.exp(1j * phase), c]]
        return out

    gen = np.random.default_rng(3)
    state = gen.normal(size=(3, 3)) + 1j * gen.normal(size=(3, 3))
    state = state @ state.conj().T
    for kind in ("flip", "second", "lift"):
        mean = np.zeros((2, 3))
        for copy in range(case.COPIES):
            total = np.eye(3, dtype=complex)
            for step in case.reading(kind, "QB8", copy):
                low = int(step["name"] == "prx_12")
                total = turn(low, 0.93 * step["args"]["angle"], step["args"]["phase"]) @ total
            for n, start in enumerate((state, np.diag(np.diag(state)))):
                mean[n] += np.real(np.diag(total @ start @ total.conj().T)) / case.COPIES
        if not np.allclose(mean[0], mean[1], atol=1e-9):
            raise AssertionError((kind, mean))


def test_the_blocks_reverse_and_no_gate_touches_a_suspect() -> None:
    rows = case.circuits(STARS, 7)
    names = [row["name"] for row in rows]
    if len(rows) != 96 or len(set(names)) != 96:
        raise AssertionError(len(rows))
    place: dict[str, int] = collections.Counter()
    for n, name in enumerate(names):
        place[name[: -len("-c0")]] += n
    if len(set(place.values())) != 1:
        raise AssertionError("a circuit stands off the mean position")
    suspects = {patch[case.SUSPECT] for patch in STARS}
    if any(step["name"] == "cz" and suspects & set(step["locus"]) for row in rows for step in row["instructions"]):
        raise AssertionError("a gate touches a suspect")


@pytest.mark.parametrize("name", list(case.PLANTED))
def test_a_planted_cause_is_found(name: str) -> None:
    seen = collections.Counter(case.planned((name, 1.4, 0.85, 0.0, (11, t))) for t in range(7))
    if seen.most_common(1)[0][0] != case.PLANTED[name][2]:
        raise AssertionError((name, seen))


def test_a_weak_turn_is_void() -> None:
    if not case.planned(("level 2 by the wait", 1.0, 0.5, 0.0, (11,))).startswith("void"):
        raise AssertionError("a turn that moves half was accepted")


def test_shots_of_a_wrong_shape_are_refused() -> None:
    with pytest.raises(Exception, match="eight bits"):
        case.read_shots(["held-flip-r0-c0"], [{"m": np.zeros((5, 4), dtype=int)}], [list(p) for p in STARS])
