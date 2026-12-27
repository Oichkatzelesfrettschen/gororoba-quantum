"""Case that reads the third level of QB8 with the swap of levels 1 and 2 (scripts/iqm_level2_case.py)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import iqm_level2_case as case  # noqa: E402

PATCH = ("QB13", "QB3", "QB8", "QB9")
LEVELS = 3
Array = np.ndarray[Any, np.dtype[Any]]


def gate(step: dict[str, Any]) -> Array:
    """prx on levels 0 and 1, or prx_12 on levels 1 and 2, of a three-level system."""
    angle, phase = step["args"]["angle"], step["args"]["phase"]
    low = 1 if step["name"] == "prx_12" else 0
    out = np.eye(LEVELS, dtype=complex)
    out[low, low] = out[low + 1, low + 1] = np.cos(angle / 2)
    out[low + 1, low] = -1j * np.sin(angle / 2) * np.exp(1j * phase)
    out[low, low + 1] = -1j * np.sin(angle / 2) * np.exp(-1j * phase)
    return out


def populations(circuit: dict[str, Any]) -> Array:
    """Shares of the levels of QB8 at the end, without errors. A CZ turns the sign of a pair of ones."""
    state = np.zeros((LEVELS,) * 4, dtype=complex)
    state[0, 0, 0, 0] = 1
    for step in circuit["instructions"]:
        at = [PATCH.index(q) for q in step["locus"]]
        if step["name"] == "cz":
            index: list[Any] = [slice(None)] * 4
            index[at[0]] = index[at[1]] = 1
            state[tuple(index)] *= -1
        elif step["name"] != "measure":
            state = np.moveaxis(np.tensordot(gate(step), state, axes=(1, at[0])), 0, at[0])
    law = np.abs(state) ** 2
    return np.asarray(law.sum(axis=tuple(n for n in range(4) if n != case.CENTER)))


def test_every_preparation_reads_its_level_without_errors() -> None:
    rows = case.circuits(PATCH)
    if not (len(rows) == 88):
        raise AssertionError
    for row in rows:
        name, kind = next(
            (row["name"][: -len(f"-{k}-c0")], k) for k in case.READINGS if row["name"][:-3].endswith(f"-{k}")
        )
        level = case.READ_AS[kind][2 if name == "level-2" else 0]
        if populations(row)[level] != pytest.approx(1, abs=1e-9):
            raise AssertionError(row["name"])


def test_every_cell_has_the_same_mean_position() -> None:
    places: dict[str, list[int]] = {}
    for n, row in enumerate(case.circuits(PATCH)):
        places.setdefault(row["name"][:-3], []).append(n)
    if not ({sum(v) for v in places.values()} == {4 * 87 / 2}):
        raise AssertionError


@pytest.mark.parametrize("second", [0.0, 0.5, 0.97, 1.0])
@pytest.mark.parametrize("unmoved_reads", [0.0, 0.5, 1.0])
def test_the_bounds_are_exact_for_every_reading_of_what_is_outside(second: float, unmoved_reads: float) -> None:
    levels, p, share = np.array([0.02, 0.97, second]), np.array([0.8, 0.05, 0.09]), 0.06

    def ones(shares: Array, outside: float) -> Array:
        # Level i is read as READ_AS[k][i].
        return np.array([shares @ levels[list(case.READ_AS[k])] + outside * unmoved_reads for k in case.READINGS])

    d, w = case.bounds(ones(p, share), ones(np.eye(3)[0], 0.0), ones(np.eye(3)[2], 0.0)[:2])
    if not (d == pytest.approx(p[2] - p[1])):
        raise AssertionError
    if not (w == pytest.approx(3 * p[2] + share)):
        raise AssertionError
    if not (d <= p[2] <= w / 3):
        raise AssertionError


def job(share: float, moved: float = 1.0) -> dict[tuple[str, str], list[float]]:
    """Shares of ones with the given share in level 2 after every preparation."""
    levels, out = np.array([0.02, 0.97, 0.75]), {}
    for prep in case.COUNTS | {"level-2": (True, 0, 0.0)}:
        second = share if prep != "none" else 0.0
        p = np.array([0, 1 - moved, moved]) if prep == "level-2" else np.array([1 - second, 0, second])
        for kind in case.readings_of(prep):
            q = p.astype(float)
            if kind in ("swap12", "both"):
                q[1], q[2] = (1 - moved) * q[1] + moved * q[2], (1 - moved) * q[2] + moved * q[1]
            if kind in ("swap01", "both"):
                q[0], q[1] = q[1], q[0]
            out[prep, kind] = [float(q @ levels)] * case.COPIES
    return out


def test_verdicts() -> None:
    if not (set(case.assess(job(0.11), 0.005)["outcome"].values()) == {"level 2"}):
        raise AssertionError
    if not (set(case.assess(job(0.0), 0.005)["outcome"].values()) == {"none"}):
        raise AssertionError


@pytest.mark.parametrize("moved", [0.0, 0.5])
def test_a_pulse_that_does_not_swap_levels_1_and_2_is_unread(moved: float) -> None:
    result = case.assess(job(0.11, moved), 0.008)
    if not (result["outcome"] == "unread"):
        raise AssertionError
    if not (result["share_that_prx_12_moves"] == pytest.approx(moved, abs=1e-3)):
        raise AssertionError


def test_an_offset_of_one_circuit_voids_every_positive_reading() -> None:
    shares = job(0.11)
    shares["pulses", "swap01"] = [v + 0.2 for v in shares["pulses", "swap01"]]
    if case.assess(shares, 0.005)["outcome"] != "offsets between circuits":
        raise AssertionError


@pytest.mark.parametrize("excited", [0.0, 0.02, 0.04])
def test_an_excited_start_shared_by_all_preparations(excited: float) -> None:
    """A start in level 1 lowers w by twice its size for an unmoved share, and leaves d of a clean job at 0."""
    levels = np.array([0.02, 0.97, 0.75])

    def ones(p: Array, unmoved: float) -> Array:
        return np.array([p @ levels[list(case.READ_AS[k])] + unmoved * 0.5 for k in case.READINGS])

    start = np.array([1 - excited, excited, 0.0])
    second = np.array([ones(np.array([excited, 0.0, 1 - excited]), 0.0)[n] for n in range(2)])
    d, w = case.bounds(ones(start * 0.89, 0.11), ones(start, 0.0), second)
    print(d, w)
    if not (abs(d) <= 0.11 * excited + 1e-3 and w == pytest.approx(0.11, abs=0.02)):
        raise AssertionError((d, w))
