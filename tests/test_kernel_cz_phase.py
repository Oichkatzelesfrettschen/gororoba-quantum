"""The repeated cz circuits and their readings (scripts/kernel_cz_phase_rule.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_cz_phase_rule as rule  # noqa: E402

import kernel_cz_phase as family  # noqa: E402
import qrng_seeds  # noqa: E402

SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#963"
LAYOUT = [151, 138, 150, 152]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def with_fault(circuit: QuantumCircuit, center: float, neighbor: float, wire: int) -> QuantumCircuit:
    """rz on both qubits at each cz of the center with wire, planted in the gates and not in the model of drawn."""
    out = QuantumCircuit(circuit.num_qubits, circuit.num_clbits, name=circuit.name)
    for step in circuit.data:
        out.append(step.operation, step.qubits, step.clbits)
        if step.operation.name == "cz" and circuit.find_bit(step.qubits[1]).index == wire:
            out.rz(center, 0)
            out.rz(neighbor, wire)
    return out


@pytest.mark.parametrize(("center", "wire"), [(0.12, 1), (0.12, 2), (-0.14, 1), (0.19, 3), (0.0, 1)])
def test_the_reading_returns_a_phase_planted_in_the_gates(center: float, wire: int) -> None:
    """The laws come from Qiskit's state vector, a route apart from the simulation of the rule."""
    counts = {c.name: np.rint(1e7 * family.law(with_fault(c, center, 0.3, wire))) for c in family.design()}
    layout = [151, *np.roll([138, 150, 152], wire - 1).tolist()]  # the subject coupler stands on wire
    found = rule.site(counts, layout)
    for qubit, read in found["couplers"].items():
        want = center if qubit == "138" else 0.0
        require(abs(read["z_gate"] - want) < 1e-4 and abs(read["zz_gate"]) < 1e-4, f"{qubit}: {read}")
    require(abs(found["planted_off"]) < 1e-4 and found["least_assignment"] == 1.0, str(found))
    verdict = "absent" if center == 0 else "found" if center > 0 else "other sign"
    require(rule.verdict(found) == verdict, str(found))


def test_a_frequency_is_taken_off_and_the_guards_void() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    counts = rule.drawn(rule.Fault(rate=50 * rule.KHZ, neighbor=-20 * rule.KHZ), 20, draws)
    found = rule.site(counts, LAYOUT)
    read = found["couplers"]["138"]
    require(read["z_raw"] > 0.015 and abs(read["z_gate"]) < 0.006 and abs(read["zz_gate"]) < 0.006, str(read))
    require(rule.verdict(found) == "absent", str(found))
    opposite, even = np.zeros(16), np.zeros(16)
    opposite[1], even[:2] = 4096, 2048  # the center turned by half a turn after 4 cz
    bad = {
        "no planted angle": {**counts, **{f"planted-w1-b0-n16-{a}": counts[f"gate-w1-b0-n16-{a}"] for a in "xy"}},
        "too large a turn": {**counts, "gate-w1-b0-n4-x": opposite, "gate-w1-b0-n4-y": even},
        "no length": {**counts, **{f"gate-w1-b1-n16-{a}": np.full(16, 256) for a in "xy"}},
        "readout": {**counts, "read-1-c0": np.full(16, 256)},
    }
    for label, changed in bad.items():
        require(rule.verdict(rule.site(changed, LAYOUT)) == "void", label)


def test_a_cz_that_turns_too_far_reads_mixed_and_not_found() -> None:
    """A phase on 11 alone, planted as cp after each cz: half of it is a Z phase of the center, half a ZZ phase."""
    counts = {}
    for source in family.design():
        out = QuantumCircuit(4, 4, name=source.name)
        for step in source.data:
            out.append(step.operation, step.qubits, step.clbits)
            if step.operation.name == "cz":
                out.cp(0.24, *step.qubits)
        counts[source.name] = np.rint(1e7 * family.law(out))
    found = rule.site(counts, LAYOUT)
    read = found["couplers"]["138"]
    require(abs(read["z_gate"] - 0.12) < 1e-4 and abs(read["zz_gate"] + 0.12) < 1e-4, str(read))
    require(rule.verdict(found) == "mixed", str(found))


def test_the_sites_are_those_of_the_case_in_any_order_of_their_neighbors() -> None:
    layouts = [[109, 118, 108, 110], [151, 138, 150, 152], [53, 54, 39, 52]]
    require(family.placed(layouts) == [1, 2, 0], str(family.placed(layouts)))
    require(family.placed(layouts[:2]) is None, "a site missing")
    require(family.placed([[109, 118, 108, 110], [150, 138, 151, 152], [53, 54, 39, 52]]) is None, "another center")


def test_the_compiled_check_refuses_another_gate_angle_or_coupler() -> None:
    layouts = [[center, *near] for center, near in family.SITES.items()]

    def compiled(change: str = "") -> list[QuantumCircuit]:
        out = []
        for source in family.design():
            circuit = QuantumCircuit(
                QuantumRegister(156), *(ClassicalRegister(4, f"r{n}") for n in range(3)), name=source.name
            )
            for n, layout in enumerate(layouts):
                low = 4 * ((n + 1) % 3 if change == "registers" else n)
                circuit.compose(source, qubits=layout, clbits=range(low, low + 4), inplace=True)
            if source.name == "gate-w1-b0-n16-x" and change == "gate":
                del circuit.data[next(n for n, s in enumerate(circuit.data) if s.operation.name == "cz")]
            if source.name == "planted-w1-b0-n16-x" and change == "angle":
                circuit.rz(0.01, 151)
            if source.name == "zero-w0-b0-n0-x" and change == "spectator":
                circuit.x(0)
            if source.name == "zero-w0-b0-n0-x" and change == "bits":
                at = [n for n, s in enumerate(circuit.data) if s.operation.name == "measure"][:2]
                first, second = (circuit.data[n] for n in at)
                circuit.data[at[0]] = first.replace(clbits=second.clbits)
                circuit.data[at[1]] = second.replace(clbits=first.clbits)
            if source.name == "zero-w0-b0-n0-x" and change == "unread":
                del circuit.data[next(n for n, s in enumerate(circuit.data) if s.operation.name == "measure")]
            out.append(circuit)
        return out

    record: dict[str, Any] = {
        "groups": [{"tile_template": {"assignments": [{"initial_layout": x} for x in layouts]}}],
        "execution_pubs": [
            {"name": c.name, "components": [{"member": c.name, "registers_by_replica": [["r0"], ["r1"], ["r2"]]}]}
            for c in family.design()
        ],
    }
    require(family.compiled_failures(record, compiled()) == [], "the circuits of the case")
    for change in ("gate", "angle", "spectator", "bits", "registers", "unread"):
        require(bool(family.compiled_failures(record, compiled(change))), f"another {change}")


def test_a_small_simulation_gives_each_case_its_verdict() -> None:
    cases = rule.simulate(trials=3)["cases"]
    for label, verdict in (
        ("lead, +0.12", "found"),
        ("no phase", "absent"),
        ("a cz that turns too far by 0.24", "mixed"),
    ):
        require(cases[label]["verdicts"] == {verdict: 1.0}, f"{label}: {cases[label]}")


@pytest.mark.audit
def test_the_simulation_record_is_recomputed() -> None:
    path = ROOT / "docs/evidence/kingston-cz-phase/simulation.json"
    require(json.loads(path.read_text(encoding="utf-8")) == rule.simulate(), "simulation.json differs")
