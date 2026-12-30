"""The circuits that part a turn made in a wait from one made by a cz (scripts/kernel_cz_rest_rule.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from qiskit import QuantumCircuit

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_cz_rest_rule as rule  # noqa: E402

import kernel_cz_rest as family  # noqa: E402
import kernel_echo_frames as earlier  # noqa: E402
import qrng_seeds  # noqa: E402

SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#976"
TIMES = {"cz": 20, "x": 8, "sx": 8}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def counts_with(gate: float, wait: float, offset: float = 0.0, over: float = 0.0) -> dict[str, Any]:
    """Laws from Qiskit's state vector: rz(gate) behind each cz, wait and offset radians for each dt of a delay of the
    center, the first only in circuits that hold a cz, and over radians too much in each x of the center."""
    out = {}
    for source in family.design():
        circuit = QuantumCircuit(source.num_qubits, source.num_clbits, name=source.name)
        gated = source.count_ops().get("cz", 0) > 0
        for step in source.data:
            circuit.append(step.operation, step.qubits, step.clbits)
            wires = [source.find_bit(q).index for q in step.qubits]
            if step.operation.name == "cz" and wires == [0, family.TARGET]:
                circuit.rz(gate, 0)
            if step.operation.name == "cz" and wires == [0, 1]:
                circuit.rz(-0.05, 0)
            if step.operation.name == "delay" and 0 in wires:
                circuit.rz((offset + (wait if gated else 0.0)) * step.operation.params[0], 0)
            if step.operation.name == "x" and wires == [0]:
                circuit.rx(over, 0)
        out[source.name] = np.rint(1e6 * earlier.law(circuit))
    return out


def test_the_two_parts_come_back_from_the_state_vector() -> None:
    found = rule.site(counts_with(0.1, 2e-4, offset=1e-4, over=0.02), rule.LAYOUT)
    for bit, state in found["neighbor_in"].items():
        for rest in family.RESTS:
            # The wait between the pulses is turned round; the pulses take the rest of its time.
            free = rest - 2 * family.SX_DT
            want = 7 * 2e-4 * (rest + free) / 2
            require(abs(state["waits"][rest] - want) < 4e-3, f"{bit} {rest}: {state['waits'][rest]} for {want}")
            require(abs(state["gates"][rest] - 7 * 2e-4 * family.SX_DT) < 4e-3, f"{bit} {rest}: {state['gates']}")
        require(max(abs(v + 7 * 2e-4 * 2 * family.SX_DT) for v in state["pulses"].values()) < 4e-3, str(state))
        require(abs(state["seven_in_a_row"] - 0.7) < 4e-3, str(state["seven_in_a_row"]))
        require(abs(state["filled_adds"]) < 4e-3, str(state["filled_adds"]))
    require(abs(found["planted_off"]) < 1e-3, str(found["planted_off"]))


def test_every_wait_of_a_rest_takes_the_same_time_on_every_wire() -> None:
    lengths: dict[tuple[bool, int, int], set[int]] = {}
    for circuit in family.design():
        if circuit.name.startswith(family.READ):
            continue
        clock = [0] * family.WIRES
        for step in circuit.data:
            wires = [circuit.find_bit(q).index for q in step.qubits]
            if step.operation.name in ("barrier", "cz"):
                for w in wires:
                    clock[w] = max(clock[q] for q in wires)
            size = step.operation.params[0] if step.operation.name == "delay" else TIMES.get(step.operation.name, 0)
            for w in wires:
                clock[w] += int(size)
        kind, _, count, rest, _ = circuit.name.split("-")
        lengths.setdefault((kind.startswith("fill"), int(count[1:]), int(rest[1:])), set()).add(clock[0])
    require(all(len(v) == 1 for v in lengths.values()), str(lengths))


@pytest.mark.parametrize("label", list(rule.CASES))
def test_readings_of_drawn_jobs(label: str) -> None:
    fault, right = rule.CASES[label]
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    read = [rule.verdict(rule.site(rule.drawn(fault, draws), rule.LAYOUT)) for _ in range(5)]
    require(sum(r in right for r in read) >= 4, f"{label}: {read}")


def test_the_simulation_holds_every_planted_case_of_the_code() -> None:
    record = json.loads((ROOT / "docs/evidence/kingston-cz-rest/simulation.json").read_text(encoding="utf-8"))
    require(list(record["cases"]) == list(rule.CASES), str(sorted(set(record["cases"]) ^ set(rule.CASES))))
    require(min(c["right"] for c in record["cases"].values()) >= 0.95, str(record["cases"]))


def test_a_neighbor_that_reads_otherwise_voids_the_site() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    counts = rule.drawn(rule.CASES["no rest counts"][0], draws)
    flipped = rule.INDEX ^ (1 << family.TARGET)
    counts |= {name: law[flipped] for name, law in counts.items() if name.startswith("plain")}
    require(rule.verdict(rule.site(counts, rule.LAYOUT)) == "void", "no shot is kept")
