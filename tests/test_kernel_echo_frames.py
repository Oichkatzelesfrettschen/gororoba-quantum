"""The echo and frame circuits keep one law and one clock per source, and the rule names a planted error."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from qiskit import QuantumCircuit

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames_check as check  # noqa: E402
import kernel_echo_frames_rule as rule  # noqa: E402

import kernel_echo_frames as family  # noqa: E402

COUNT_SEED = 4449  # index 60 of docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json
SPENT = {"sx": family.SX_DT, "x": family.SX_DT, "cz": family.CZ_DT}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def clocks(circuit: QuantumCircuit) -> list[int]:
    """Time that each wire's instructions take."""
    out = [0] * family.WIRES
    for step in circuit.data:
        for qubit in step.qubits:
            name = step.operation.name
            out[circuit.find_bit(qubit).index] += step.operation.duration if name == "delay" else SPENT.get(name, 0)
    return out


@pytest.fixture(scope="module")
def rows() -> dict:
    return {c.name: c for c in family.circuits()}


def test_every_form_keeps_the_law_of_its_source_and_reads_the_exact_value(rows: dict) -> None:
    require(len(rows) == check.CIRCUITS == 244, f"{len(rows)} circuits")
    dist = {}
    for key in family.selector_wires():
        want = family.law(family.source_of(*key).circuit)
        for echo in family.ECHOES:
            for form in ("c0", "f0", "f7"):
                name = family.label(*key, echo, form)
                dist[name] = family.law(rows[name])
                require(np.allclose(dist[name], want, atol=1e-9), name)
    found = family.readings(dist, family.selector_wires())
    for operand, exact in family.EXACT.items():
        for echo in family.ECHOES:
            for form in ("fixed", "random"):
                require(abs(found[f"{operand}_{echo}_{form}"] - exact) < 1e-6, f"{operand} {echo} {form}")


def test_both_factors_leave_the_clock_and_the_gates(rows: dict) -> None:
    for operand, kind, sign in family.selector_wires():
        base = rows[family.label(operand, kind, sign, "off", "c0")]
        pulses = base.count_ops()
        for form in ("c0", "c1", *(f"f{n}" for n in range(family.FRAMES))):
            off, on = (rows[family.label(operand, kind, sign, echo, form)] for echo in family.ECHOES)
            require(clocks(off) == clocks(on) == clocks(base), f"{on.name}: another clock")
            require(len(set(clocks(on))) == 1, f"{on.name}: the wires end apart")
            count, same = on.count_ops(), off.count_ops()
            require((count["cz"], count["sx"]) == (pulses["cz"], pulses["sx"]) == (same["cz"], same["sx"]), on.name)
            require(same.get("x", 0) == 0 and count["x"] > 0 and count["x"] % 2 == 0, f"{on.name}: {count}")


def test_no_wire_takes_an_echo_before_its_first_gate(rows: dict) -> None:
    for name in ("e1pie26-cplx-plus-on-f3", "s124-real-minus-on-c0"):
        circuit, begun = rows[name], set()
        for step in circuit.data:
            wires = [circuit.find_bit(q).index for q in step.qubits]
            if step.operation.name == "x":
                require(wires[0] in begun, f"{name}: an echo on wire {wires[0]} before its first gate")
            elif step.operation.name in ("sx", "cz"):
                begun.update(wires)


CELLS = rule.CELLS


@pytest.mark.parametrize(
    ("squares", "contrast", "name"),
    [
        ((1, 50, 50, 50), 0.4, "quiet"),
        ((1, 1, 1, 1), 0.05, "unread"),
        ((50, 1, 1, 1), 0.4, "either"),
        ((50, 50, 1, 1), 0.4, "echo"),
        ((50, 1, 50, 1), 0.4, "frames"),
        ((50, 50, 50, 1), 0.4, "both together"),
        ((50, 50, 50, 50), 0.4, "neither"),
        ((50, 26, 26, 26), 0.4, "neither"),
        ((50, 1, 1, 1), 0.05, "neither"),
    ],
)
def test_the_verdict_names_what_removes_the_imbalance(squares: tuple[int, ...], contrast: float, name: str) -> None:
    """squares: mean square per cell in the order of CELLS, in units of its error."""
    mean = {cell: (float(v), 1.0) for cell, v in zip(CELLS, squares, strict=True)}
    found = rule.verdict(mean, dict.fromkeys(CELLS, contrast))
    require(found == name, f"{found} instead of {name}")


@pytest.mark.parametrize(
    ("levels", "name"),
    [
        ((0.30, 0.30, 0.30, 0.40), "none"),
        ((0.30, 0.30, 0.34, 0.40), "echo"),
        ((0.30, 0.34, 0.30, 0.40), "frames"),
        ((0.30, 0.34, 0.34, 0.40), "both"),
        ((0.30, 0.319, 0.319, 0.40), "none"),
    ],
)
def test_the_gain_names_the_factor_that_raises_the_contrast(levels: tuple[float, ...], name: str) -> None:
    found = rule.gain({cell: (v, 0.004) for cell, v in zip(CELLS, levels, strict=True)})
    require(found == name, f"{found} instead of {name}")


def test_an_error_of_changing_sign_is_seen_and_noise_is_not() -> None:
    draws = np.random.default_rng(COUNT_SEED)
    wires = family.selector_wires()

    def counts(tilt: float) -> list[dict]:
        out = []
        for place in range(family.REPLICAS):
            table = {}
            for (operand, kind, sign), wire in wires.items():
                t = (family.EXACT[operand] - 8) / 8
                signal = 0.4 * ((1 + t) if kind == "cplx" else (1 - t)) / 2
                for echo, form in CELLS:
                    shift = tilt / (1 - t) * (-1) ** place * (kind == "cplx") if form == "fixed" else 0.0
                    p = 0.5 + (signal + shift) / 2 * (1 if sign == "minus" else -1)
                    for name in rule.FORMS[form]:
                        zero = draws.binomial(family.SHOTS, p)
                        law = np.zeros(2**family.WIRES)
                        law[0], law[1 << wire] = zero, family.SHOTS - zero
                        table[family.label(operand, kind, sign, echo, name)] = law
            out.append(table)
        return out

    planted, clean = rule.judge(counts(0.12)), rule.judge(counts(0.0))
    require({r["verdict"] for r in planted.values()} == {"frames"}, f"{planted}")
    require({r["verdict"] for r in clean.values()} == {"quiet"}, f"{clean}")


def test_the_check_refuses_a_slow_gate_and_a_plan_beside_the_case() -> None:
    layout = [109, 110, 108, 118, 111, 107]
    pub = {"components": ["a"], "target_gate_lower_bound_dt": 3000}

    def plan(layouts: list[list[int]], shots: int = family.SHOTS, delay: float = 0.00002) -> dict:
        template = {"assignments": [{"initial_layout": row} for row in layouts]}
        return {
            "shots": shots,
            "policy": {"rep_delay_seconds": delay},
            "execution_pubs": [pub] * check.CIRCUITS,
            "groups": [{"group": family.FAMILY, "tile_template": template}],
        }

    qubits = [*layout, 7]
    length: dict[check.Gate, int] = {(name, (q,)): family.SX_DT for name in ("sx", "x") for q in qubits}
    length |= {("cz", (a, b)): family.CZ_DT for a in qubits for b in qubits}
    good = plan([layout] * 5)
    require(check.failures(good, length, 4e-9) == [], f"{check.failures(good, length, 4e-9)}")
    slow = length | {("cz", (layout[1], layout[4])): 20}
    refused: dict[str, tuple[dict, dict[check.Gate, int]]] = {
        "slow cz": (good, slow),
        "four placements": (plan([layout] * 4), length),
        "excluded qubit": (plan([[7, *layout[1:]]] * 5), length),
        "other shots": (plan([layout] * 5, shots=100), length),
        "price": (plan([layout] * 5, delay=0.001), length),
    }
    for name, (record, times) in refused.items():
        require(check.failures(record, times, 4e-9) != [], f"{name}: admitted")


def test_a_collected_job_gives_the_counts_of_the_rule_and_refuses_a_gap(rows: dict) -> None:
    draws = np.random.default_rng(COUNT_SEED)
    laws = {}
    for name, circuit in rows.items():
        size = 2**circuit.num_clbits
        laws[name] = [draws.multinomial(family.SHOTS, np.full(size, 1 / size)) for _ in range(5)]
    measured = {n: [list(np.round(v / family.SHOTS, 6)) for v in row] for n, row in laws.items()}
    executed = {n: {"shots": family.SHOTS} for n in laws}
    counts = rule.collected({"measured": measured, "executed": executed}, set(rows))
    require(len(counts) == 5, f"{len(counts)} placements")
    for name, row in laws.items():
        for placement, value in enumerate(row):
            require(bool((counts[placement][name] == value).all()), f"{name} placement {placement} differs")
    with pytest.raises(ValueError, match="shots"):
        rule.collected({"measured": measured, "executed": {n: {"shots": 100} for n in laws}}, set(rows))
    measured.popitem()
    with pytest.raises(ValueError, match="circuits"):
        rule.collected({"measured": measured, "executed": executed}, set(rows))


def test_a_placement_with_a_wire_that_reads_wrong_is_found() -> None:
    size = 2**family.WIRES
    good = {f"{family.READ}-{bit}-c{n}": np.eye(size)[bit * (size - 1)] * 100 for bit in (0, 1) for n in range(2)}
    require(rule.assignment(good) == 1.0, "a right placement")
    wrong = {**good, f"{family.READ}-1-c0": np.eye(size)[size - 1 - 8] * 100}  # wire 3 reads 0 in half the shots
    require(rule.assignment(wrong) == 0.5, f"{rule.assignment(wrong)}")
