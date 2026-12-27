"""The level-2 case: its planned outcomes, its readings against a three-level simulation, and its limits."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_level2_case as case  # noqa: E402


def test_the_plan_tells_the_causes_apart() -> None:
    expected = {k: v["outcome"] for k, v in case.plan()["expected"].items()}
    for device in case.DEVICES:
        for cause, outcome in (
            ("no share outside", "absent"),
            ("first pulse, level 2", "level 2"),
            ("first CZ, level 2", "level 2"),
            ("first pulse, a state no swap moves", "outside, not level 2"),
        ):
            if expected[f"{cause}; {device}"] != outcome:
                raise AssertionError((cause, device, expected[f"{cause}; {device}"]))


def turn(step: dict[str, object], low: int) -> np.ndarray:
    """The matrix of a pulse between levels low and low + 1 of a qutrit."""
    args = step["args"]
    if not isinstance(args, dict):
        raise TypeError(args)
    half, phase = args["angle"] / 2, args["phase"]
    gate = np.eye(3, dtype=complex)
    gate[low, low] = gate[low + 1, low + 1] = np.cos(half)
    gate[low, low + 1] = -1j * np.sin(half) * np.exp(-1j * phase)
    gate[low + 1, low] = -1j * np.sin(half) * np.exp(1j * phase)
    return gate


def test_every_reading_moves_the_levels_as_the_table_says() -> None:
    for phase in (0.0, np.pi / 2):
        for kind, target in case.READ_AS.items():
            for level in range(3):
                state = np.eye(3, dtype=complex)[level]
                for step in case.reading(kind, "QB8", phase):
                    state = turn(step, int(step["name"] == "prx_12")) @ state
                if abs(abs(state[target[level]]) - 1) > 1e-9:
                    raise AssertionError((kind, level, np.abs(state)))


def test_the_circuits_return_the_center_to_its_level() -> None:
    patch = ("QB13", "QB3", "QB8", "QB9")
    for phase in (0.0, np.pi / 2):
        for name, steps in case.preparations(patch, phase).items():
            state = np.zeros((2, 2, 3, 2), dtype=complex)
            state[0, 0, 0, 0] = 1
            for step in steps:
                where = [patch.index(q) for q in step["locus"]]
                if step["name"] == "cz":
                    index: list[Any] = [slice(None)] * 4
                    index[where[0]] = index[where[1]] = 1
                    state[tuple(index)] *= -1
                    continue
                gate = turn(step, int(step["name"] == "prx_12"))[: state.shape[where[0]], : state.shape[where[0]]]
                state = np.moveaxis(np.tensordot(gate, state, axes=(1, where[0])), 0, where[0])
            share = (np.abs(state) ** 2).sum((0, 1, 3))
            if abs(share[2 if name == "level-2" else 0] - 1) > 1e-9:
                raise AssertionError((name, share))


def test_a_weak_swap_is_unread() -> None:
    shares = case.planned("first pulse, level 2", "level 2 reads 0")
    shares["level-2", "both"] = shares["level-2", "as-is"]
    shares["level-2", "swap12"] = shares["level-2", "as-is"]
    if case.assess(shares)["outcome"] != "unread":
        raise AssertionError(case.assess(shares))
