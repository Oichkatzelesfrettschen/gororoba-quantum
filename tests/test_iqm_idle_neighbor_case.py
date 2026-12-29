"""The circuits, the ideal bits and the verdicts of the idle-neighbor case."""

from __future__ import annotations

import collections
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_idle_neighbor_case as case  # noqa: E402

STARS = (("QB13", "QB3", "QB8", "QB9"), ("QB15", "QB17", "QB16", "QB20"))


def played(steps: list[dict[str, Any]], patch: tuple[str, ...], at_gate: dict[str, int], fails: bool = False) -> Any:
    """Bits of a star whose pulses exchange levels and whose gates set the levels of at_gate (none: leave them).
    fails: the first turn 01 of the center after the gate does nothing. Level 2 reads 1."""
    level, after = dict.fromkeys(patch, 0), False
    for step in steps:
        if step["name"] in ("cz", "delay"):
            level.update(at_gate)
            after = True
            continue
        (qubit,) = step["locus"]
        pair = (1, 2) if step["name"] == "prx_12" else (0, 1)
        if fails and after and qubit == patch[case.CENTER] and pair == (0, 1):
            fails = False
        elif level[qubit] in pair:
            level[qubit] = pair[1 - pair.index(level[qubit])]
    return [min(level[q], 1) for q in patch]


@pytest.mark.parametrize("cell", case.cells())
def test_the_ideal_bits_are_those_of_the_steps(cell: tuple[str, str, str]) -> None:
    gates, setting, kind = cell
    for patch in STARS:
        if played(case.steps_of(patch, gates, setting, kind, 0.3), patch, {}) != case.ideal(setting, kind):
            raise AssertionError(cell)


@pytest.mark.parametrize(
    ("kind", "level_2", "failing"),
    [("stay", False, False), ("flip", True, True), ("twice", False, True), ("second", True, False)],
)
def test_the_readings_part_level_2_from_a_pulse_that_fails(kind: str, level_2: bool, failing: bool) -> None:
    patch = STARS[0]
    steps = case.steps_of(patch, "1", case.ALL_ONE, kind, 0.0)
    center, suspect = patch[case.CENTER], patch[case.SUSPECT]
    right = case.ideal(case.ALL_ONE, kind)
    for bits, wrong in (
        (played(steps, patch, {center: 2, suspect: 0}), level_2),
        (played(steps, patch, {suspect: 0}, fails=True), failing),
    ):
        if (bits[case.CENTER] != right[case.CENTER]) != wrong or bits[case.SUSPECT] == right[case.SUSPECT]:
            raise AssertionError((kind, bits, right))


def test_each_block_holds_every_circuit_and_no_gate_touches_the_suspect() -> None:
    rows = case.circuits(STARS, 7)
    names = [row["name"] for row in rows]
    if len(rows) != 96 or len(set(names)) != 96:
        raise AssertionError(len(rows))
    third = len(rows) // case.COPIES
    blocks = [[n[: -len("-c0")] for n in names[k * third : (k + 1) * third]] for k in range(case.COPIES)]
    if blocks[0] != blocks[1][::-1] or blocks[0] != blocks[2]:
        raise AssertionError("the blocks differ")
    suspects = {patch[case.SUSPECT] for patch in STARS}
    if any(step["name"] == "cz" and suspects & set(step["locus"]) for row in rows for step in row["instructions"]):
        raise AssertionError("a gate touches a suspect")


def verdict(cause: str, share: float, moved: float) -> str:
    seen = collections.Counter(case.planned((cause, share, moved, 0.0, (11, t))) for t in range(9))
    return seen.most_common(1)[0][0]


@pytest.mark.parametrize("cause", ["level 2", "a pulse that fails"])
def test_a_planted_cause_is_found(cause: str) -> None:
    if verdict(cause, 0.006, 0.78) != cause:
        raise AssertionError(cause)


def test_no_cause_and_a_weak_turn_give_no_verdict() -> None:
    if verdict("neither", 0.0, 0.78) != "the pattern does not recur":
        raise AssertionError("a pattern without a cause")
    if not verdict("level 2", 0.006, 0.5).startswith("void"):
        raise AssertionError("a turn that moves half was accepted")


def test_shots_of_a_wrong_shape_are_refused() -> None:
    with pytest.raises(Exception, match="eight bits"):
        case.read_shots(["1-c1g1s1o1-flip-r0-c0"], [{"m": np.zeros((5, 4), dtype=int)}], [list(p) for p in STARS])
