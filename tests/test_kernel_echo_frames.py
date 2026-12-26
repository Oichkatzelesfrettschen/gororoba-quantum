"""The echo and frame circuits keep one law and one clock per source, and the rule names a planted error."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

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
    require(len(rows) == check.CIRCUITS == 104, f"{len(rows)} circuits")
    dist = {}
    for key in family.selector_wires():
        want = family.law(family.source_of(*key[1:]).circuit)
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
        for form in (*(f"c{n}" for n in range(family.COPIES)), *(f"f{n}" for n in range(family.FRAMES))):
            off, on = (rows[family.label(operand, kind, sign, echo, form)] for echo in family.ECHOES)
            require(clocks(off) == clocks(on) == clocks(base), f"{on.name}: another clock")
            require(len(set(clocks(on))) == 1, f"{on.name}: the wires end apart")
            count, same = on.count_ops(), off.count_ops()
            require((count["cz"], count["sx"]) == (pulses["cz"], pulses["sx"]) == (same["cz"], same["sx"]), on.name)
            require(same.get("x", 0) == 0 and count["x"] > 0 and count["x"] % 2 == 0, f"{on.name}: {count}")


def test_an_echo_undoes_a_steady_phase_a_shared_coupling_and_a_wrong_pulse_angle() -> None:
    """One wait of two neighbors, with the sign of each wire's phase followed through the pulses."""
    for time in (40, 83, 400):
        signs = {}
        for wire in (0, 1):
            circuit = QuantumCircuit(family.WIRES)
            family.wait(circuit, wire, time, echo=True)
            sign, turn, sense, trace = 1, 0.0, 1, list[int]()
            for step in circuit.data:
                name = step.operation.name
                if name == "rz":
                    sense = -sense
                elif name == "x":
                    trace += [0] * family.SX_DT
                    sign, turn = -sign, turn + sense
                else:
                    trace += [sign] * step.operation.duration
            require(len(trace) == time, f"{len(trace)} dt, not {time}")
            require(sign == 1 and turn == 0 and abs(sum(trace)) <= 3, f"wire {wire}, {time} dt: {sum(trace)}")
            signs[wire] = np.array(trace)
        shared = int((signs[0] * signs[1]).sum())
        require(abs(shared) <= 3 * family.SX_DT, f"{time} dt: a shared phase of {shared}")


def test_no_wire_takes_an_echo_before_its_first_gate(rows: dict) -> None:
    for name in ("e1pie26-cplx-plus-on-f3", "e1pie26-real-minus-on-c0"):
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
        ((0.30, 0.30, 0.30, 0.30), "none"),
        ((0.30, 0.30, 0.34, 0.40), "echo"),
        ((0.30, 0.34, 0.30, 0.34), "frames"),
        ((0.30, 0.34, 0.34, 0.40), "both"),
        ((0.30, 0.319, 0.319, 0.33), "none"),
        ((0.19, 0.26, 0.17, 0.32), "both"),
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
                    p = 0.5 + (signal + shift) / 2 * (1 if sign == "plus" else -1)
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


def test_frames_that_scatter_do_not_make_a_gain() -> None:
    """The scatter between frames is one draw for all placements, so more placements do not shrink its error."""
    shift = 0.1 * np.random.default_rng(COUNT_SEED).normal(size=family.FRAMES)
    table = {}
    for (operand, kind, sign), wire in family.selector_wires().items():
        for n in range(family.FRAMES):
            law = np.zeros(2**family.WIRES)
            law[0] = 0.5 + (0.1 + shift[n] / 4) * (1 if sign == "plus" else -1)
            law[1 << wire] = 1 - law[0]
            table[family.label(operand, kind, sign, "off", f"f{n}")] = law * family.SHOTS
    want = float(shift.std(ddof=1)) / math.sqrt(family.FRAMES)
    for placements in (5, 8):
        found = rule.cell_of([table] * placements, "e1pie26", "off", "random")
        require(math.isclose(found.error, want), f"{placements} placements: {found.error}, not {want}")
        require(math.isclose(found.contrast, 0.4 + float(shift.mean())), f"{found.contrast}")


def test_a_turned_contrast_is_no_gain() -> None:
    level = {cell: (value, 0.004) for cell, value in zip(CELLS, (0.1, -0.4, -0.4, -0.4), strict=True)}
    require(rule.gain(level) == "none", "a contrast of the wrong sign counts as a gain")


def test_the_check_refuses_a_slow_gate_and_a_plan_beside_the_case() -> None:
    layouts = [[10 * n + w for w in range(1, 7)] for n in range(4, 9)]

    def plan(**other: Any) -> dict:
        pub = {"kind": "static", "backend": "ibm_kingston", "target_gate_lower_bound_dt": other.get("time", 4554)}
        names = [f"m{n % other.get('names', check.CIRCUITS)}" for n in range(check.CIRCUITS)]
        template = {"assignments": [{"initial_layout": row} for row in other.get("layouts", layouts)]}
        return {
            "shots": other.get("shots", family.SHOTS),
            "policy": {"rep_delay_seconds": other.get("delay", 0.00002), "dd": other.get("dd"), "twirl": False},
            "execution_pubs": [pub | other.get("pub", {}) | {"components": [{"member": n}]} for n in names],
            "groups": [{"group": family.FAMILY, "tile_template": template}],
        }

    qubits = [q for row in layouts for q in row] + [7]
    length: dict[check.Gate, int] = {(name, (q,)): family.SX_DT for name in ("sx", "x") for q in qubits}
    length |= {("cz", (a, b)): family.CZ_DT for a in qubits for b in qubits}
    require(check.failures(plan(), length, 4e-9) == [], f"{check.failures(plan(), length, 4e-9)}")
    slow = length | {("cz", (layouts[0][1], layouts[0][4])): 20}
    require(check.failures(plan(), slow, 4e-9) != [], "slow cz: admitted")
    refused: dict[str, dict[str, Any]] = {
        "three placements": {"layouts": layouts[:3]},
        "a placement twice": {"layouts": [*layouts[:4], layouts[0]]},
        "excluded qubit": {"layouts": [*layouts[:4], [7, *layouts[4][1:]]]},
        "other shots": {"shots": 100},
        "other delay": {"delay": 0.001},
        "no delay": {"delay": None},
        "echo pulses of the runner": {"dd": "XX"},
        "another device": {"pub": {"backend": "ibm_fez"}},
        "feedback": {"pub": {"kind": "dynamic"}},
        "one circuit twice": {"names": check.CIRCUITS - 1},
        "price": {"time": 12000},
    }
    for name, other in refused.items():
        require(check.failures(plan(**other), length, 4e-9) != [], f"{name}: admitted")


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
    right = {bit: np.eye(size)[bit * (size - 1)] * 100 for bit in (0, 1)}
    good = {f"{family.READ}-{bit}-c{n}": right[bit] for bit in (0, 1) for n in range(family.COPIES)}
    require(rule.assignment(good) == 1.0, "a right placement")
    wrong = {**good, f"{family.READ}-1-c0": np.eye(size)[size - 1 - 8] * 100}  # wire 3 reads 0 in one copy of four
    require(rule.assignment(wrong) == 0.75, f"{rule.assignment(wrong)}")
