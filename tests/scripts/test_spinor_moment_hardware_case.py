"""Tests for scripts/spinor_moment_hardware_case.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
# Pool workers unpickle the chunk function by its module name, so the test loads the script under its own name.
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "spinor_moment_hardware_case", ROOT / "scripts" / "spinor_moment_hardware_case.py"
)
if SPEC is None or SPEC.loader is None:
    raise ImportError("scripts/spinor_moment_hardware_case.py")
case = importlib.util.module_from_spec(SPEC)
sys.modules["spinor_moment_hardware_case"] = case
SPEC.loader.exec_module(case)


def test_self_test_fixtures() -> None:
    case.self_test()


def test_circuits_prepare_the_sharpness_spinors() -> None:
    for rank in (3, 4):
        psi = case.spinor(case.run(case.CIRCUITS[f"r{rank}"]), rank)
        overlap = abs(np.vdot(case.parent.sharp_spinor(rank), psi))
        if abs(overlap - 1) > 1e-12:
            raise AssertionError((rank, overlap))


def test_settings_rebuild_the_moment() -> None:
    reading = case.read(case.density(case.run(case.CIRCUITS["r3"])), 3)
    if abs(reading["value"] / 8 - 1 / 24) > 1e-12:
        raise AssertionError(reading["value"])


def test_moment_is_blind_to_d_phases_and_the_witness_is_not() -> None:
    state = case.phased((0.0, 0.3, 1.1, 2.0))
    if abs(case.read(case.density(state), 4)["value"]) > 1e-20:
        raise AssertionError("a D-phase variant moves the moment")
    fidelity, _ = case.witness(case.density(state), case.reference_group())
    if fidelity > 0.99:
        raise AssertionError(fidelity)


def test_a_rank_two_spinor_reads_one_eighth() -> None:
    _, gates = case.ARMS["minus_rank_two"]
    value = case.read(case.density(case.run(gates)), 4)["value"] / 8
    if abs(value - 1 / 8) > 1e-12:
        raise AssertionError(value)
