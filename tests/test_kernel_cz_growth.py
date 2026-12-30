"""The circuits that repeat a cz by many counts, and their readings (scripts/kernel_cz_growth_rule.py)."""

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
        ("a swing of 0.3 rad in 2400 dt", "swings"),
        ("a swing of 0.3 rad in 60 dt", "swings"),
        ("the pulse before the first gate adds 0.5", "start"),
        ("the pulse before the first gate adds 0.5, faded in 1000 dt", "start"),
        ("a swing of 0.3 rad in 20 dt", "swings"),
        ("the pulse behind the last gate adds 0.5", "end"),
        ("first gates 0.65, rested in 100 dt", "recovers"),
        ("a planted angle played at 0.8 of its size", "void"),
    ],
)
def test_readings_of_drawn_jobs(label: str, reading: str) -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    found = rule.site(rule.drawn(rule.CASES[label], 20, draws), rule.LAYOUT)
    require(rule.verdict(found) == reading, str(found))


def test_a_neighbor_that_never_reads_as_prepared_voids_the_star() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    counts = rule.drawn(rule.CASES["equal angles of 0.077"], 20, draws)
    flipped = rule.INDEX ^ (1 << family.TARGET)
    counts |= {name: law[flipped] for name, law in counts.items() if name.startswith("row-b") and "-n0-" not in name}
    require(rule.verdict(rule.site(counts, rule.LAYOUT)) == "void", "no shot is kept")


def test_the_gates_of_the_neighbors_alone_are_read_against_their_own_time() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    fault = rule.Fault(rate=100 * rule.KHZ)
    counts = rule.drawn(fault, 20, draws)
    found = rule.site(counts, rule.LAYOUT)
    turns = [s["outer_alone"] for s in found["neighbor_in"].values()]
    turns += found["turn_16_of_the_other_couplers"].values()
    require(max(map(abs, turns)) < 0.08, str(turns))


def test_the_sites_are_those_of_the_case() -> None:
    layouts = [[109, 110, 108, 118, 111, 107], [151, 150, 152, 138, 149, 153], [53, 39, 54, 52, 33, 55]]
    layouts.append([67, 57, 68, 66, 47, 69])
    require(family.placed(layouts) == [1, 2, 0, 3], str(family.placed(layouts)))
    layouts[1] = [151, 150, 138, 152, 149, 131]
    require(family.placed(layouts) is None, "another target neighbor")


def test_the_simulation_holds_every_planted_case_of_the_code() -> None:
    record = json.loads((ROOT / "docs/evidence/kingston-cz-growth/simulation.json").read_text(encoding="utf-8"))
    require(list(record["verdicts"]) == list(rule.CASES), str(sorted(set(record["verdicts"]) ^ set(rule.CASES))))


def test_a_sign_behind_an_earlier_verdict_is_named() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    fault = rule.Fault(each=(0, 0, 0.04), start=(0.5, 100), swing=(0.3, 2400))
    subject = rule.site(rule.drawn(fault, 20, draws), rule.LAYOUT)
    require(rule.verdict(subject) == "swings", rule.verdict(subject))
    require("a wait before the first gate counts" in rule.beside(subject), str(rule.beside(subject)))


def test_two_states_that_turn_by_opposite_signs_do_not_agree() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    subject = rule.site(rule.drawn(rule.CASES["the pulse before the first gate adds 0.5"], 20, draws), rule.LAYOUT)
    waited = subject["neighbor_in"]["1"]["wait_before_adds"]
    subject["neighbor_in"]["1"]["wait_before_adds"] = {rest: -turn for rest, turn in waited.items()}
    require(rule.verdict(subject) != "start", "opposite signs read as one effect")


def test_a_coupler_that_remembers_the_shot_before_is_no_start() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    fault = rule.CASES["first gates 0.5, 0.7 kept, rested in 5000 dt, 0.3 missing from the shot before"]
    read = {rule.verdict(rule.site(rule.drawn(fault, 20, draws), rule.LAYOUT)) for _ in range(5)}
    require(read <= {"lasts", "open"}, str(read))


@pytest.mark.parametrize("arm", [("after", rule.family.GAPPED, rule.family.TRAIL), ("lead", rule.family.GAPPED, 310)])
def test_an_arm_without_a_direction_gives_no_verdict(arm: tuple[str, int, int]) -> None:
    kind, count, rest = arm
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    counts = rule.drawn(rule.CASES["the pulse behind the last gate adds 0.5"], 20, draws)
    require(rule.verdict(rule.site(counts, rule.LAYOUT)) == "end", "the arms as drawn")
    index = np.arange(64)
    for bit in (0, 1):
        for axis in "xy":  # as many shots in 0 as in 1, for each reading of the other qubits
            law = counts[rule.family.name_of(kind, bit, count, rest, axis)]
            law[:] = (law + law[index ^ 1]) / 2
    read = rule.verdict(rule.site(counts, rule.LAYOUT))
    require(read == "void", read)
