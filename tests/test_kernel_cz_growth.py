"""The circuits that repeat a cz by many counts, and their readings (scripts/kernel_cz_growth_rule.py)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from qiskit import QuantumCircuit

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_cz_growth_rule as rule  # noqa: E402

import kernel_cz_growth as family  # noqa: E402
import kernel_echo_frames as earlier  # noqa: E402
import qrng_seeds  # noqa: E402

SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#970"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def counts_with(center: tuple[float, float], partner: float) -> dict[str, Any]:
    """Laws from Qiskit's state vector, with rx and rz of the center and rz of its neighbor at each of their cz."""
    out = {}
    for source in family.design():
        circuit = QuantumCircuit(source.num_qubits, source.num_clbits, name=source.name)
        for step in source.data:
            circuit.append(step.operation, step.qubits, step.clbits)
            if step.operation.name == "cz" and {source.find_bit(q).index for q in step.qubits} == {0, family.TARGET}:
                circuit.rx(center[0], 0)
                circuit.rz(center[1], 0)
                circuit.rz(partner, family.TARGET)
        out[source.name] = np.rint(1e6 * earlier.law(circuit))
    return out


def test_equal_turns_come_back_on_both_qubits_and_every_count() -> None:
    found = rule.site(counts_with((0.0, 0.12), -0.07), rule.LAYOUT)
    for bit, state in found["neighbor_in"].items():
        for n, turn in state["turn_by_count"].items():
            require(abs(turn - 0.12 * int(n)) < 2e-3, f"{bit} {n}: {turn}")
        require(abs(state["once"]) < 5e-3 and max(map(abs, state["busy_adds"].values())) < 5e-3, str(state))
        require(abs(found["partner"][f"turn_16_center_in_{bit}"] + 16 * 0.07) < 5e-3, str(found["partner"]))
    require(abs(found["planted_off"]) < 1e-3 and rule.verdict(found) == "equal", str(found))


def test_a_gate_that_tips_the_qubit_reads_one_gate() -> None:
    found = rule.site(counts_with((0.12, 0.10), 0.0), rule.LAYOUT)
    require(rule.verdict(found) == "one gate", str(found["neighbor_in"]))


@pytest.mark.parametrize(
    ("label", "reading"),
    [
        ("first gates 0.35, halved each gate, rested in 100 dt", "recovers"),
        ("the same, rested in 5000 dt", "lasts"),
        ("equal angles of 2.0", "equal"),
        ("equal angles of 0.08, the start tipped by 0.1", "equal"),
        ("a shift of 0.6 rad in all, faded in 60 dt", "fades"),
        ("first gates 0.65, rested in 100 dt", "recovers"),
        ("a planted angle played at 0.8 of its size", "void"),
    ],
)
def test_readings_of_drawn_jobs(label: str, reading: str) -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    found = rule.site(rule.drawn(rule.CASES[label], 20, draws), rule.LAYOUT)
    require(rule.verdict(found) == reading, str(found))


def test_the_sites_are_those_of_the_case() -> None:
    layouts = [[109, 110, 108, 118, 111, 107], [151, 150, 152, 138, 149, 153], [53, 39, 54, 52, 33, 55]]
    require(family.placed(layouts) == [1, 2, 0], str(family.placed(layouts)))
    layouts[1] = [151, 150, 138, 152, 149, 131]
    require(family.placed(layouts) is None, "another target neighbor")
