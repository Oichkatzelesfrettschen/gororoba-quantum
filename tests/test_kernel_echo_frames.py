"""The echo and frame circuits keep one law and one clock per source, and the rule names a planted error."""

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


def played(circuit: QuantumCircuit) -> list[tuple[int, str, tuple[int, ...]]]:
    """Start, name and wires of every sx and cz."""
    clock, out = [0] * family.WIRES, []
    for step in circuit.data:
        name, wires = step.operation.name, tuple(circuit.find_bit(q).index for q in step.qubits)
        if name in ("sx", "cz"):
            out.append((max(clock[w] for w in wires), name, wires))
        for wire in wires:
            clock[wire] += step.operation.duration if name == "delay" else SPENT.get(name, 0)
    return sorted(out)


@pytest.fixture(scope="module")
def rows() -> dict:
    return {c.name: c for c in family.circuits()}


def test_every_form_keeps_the_law_of_its_source_and_reads_the_exact_value(rows: dict) -> None:
    require(len(rows) == 104, f"{len(rows)} circuits")
    dist = {}
    for key in family.selector_wires():
        want = family.law(family.source_of(*key[1:]).circuit)
        for echo in family.ECHOES:
            for form in rule.FORMS:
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
            require(played(off) == played(on) == played(base), f"{on.name}: a gate at another time")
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


def planted(gain: float = 0.0, frame: float = 0.0, placements: int = 5, noise: float = 1.0) -> dict:
    """The reading of drawn shares: gain, what the echo adds to the contrast; frame, the scatter of the frames."""
    draws = np.random.default_rng(COUNT_SEED)
    sign = np.array([-1, 1, -1, 1])
    p = np.full((placements, 2, family.COPIES + family.FRAMES, 4), 0.5) + 0.075 * sign
    p[:, 1] += gain / 4 * sign
    p[:, :, family.COPIES :] += frame * draws.normal(size=(placements, 1, family.FRAMES, 4))
    if noise > 1:
        weight = (family.SHOTS - 1) / (noise - 1) - 1
        p = draws.beta(p * weight, (1 - p) * weight)
    return rule.judge(draws.binomial(family.SHOTS, p) / family.SHOTS, family.SHOTS)


@pytest.mark.parametrize(
    ("errors", "reading"),
    [
        ({}, "none"),
        ({"noise": 3.0}, "none"),
        ({"gain": 0.015}, "none"),
        ({"gain": -0.05}, "none"),
        ({"gain": 0.06}, "waits"),
        ({"frame": 0.02}, "gates"),
        ({"gain": 0.06, "frame": 0.02}, "both"),
        ({"gain": 0.08, "frame": 0.03, "placements": 4, "noise": 1.54}, "both"),
    ],
)
def test_the_reading_names_the_planted_error(errors: dict[str, Any], reading: str) -> None:
    found = planted(**errors)
    require(found["reading"] == reading, f"{found}")


def test_relaxation_moves_the_population_and_keeps_the_trace() -> None:
    size = 2**family.WIRES
    rho = np.zeros((1, size, size), dtype=complex)
    rho[0, 5, 5] = 1  # wires 0 and 2 in 1
    law = np.real(np.diagonal(rule.relaxed(rho, 0.25)[0]))
    want = {5: 0.5625, 4: 0.1875, 1: 0.1875, 0: 0.0625}
    require(all(abs(law[n] - want.get(n, 0.0)) < 1e-12 for n in range(size)), f"{law}")


def test_a_circuit_with_one_outcome_gives_no_reading() -> None:
    p = np.full((5, 2, family.COPIES + family.FRAMES, 4), 0.5)
    p[1, 0, : family.COPIES, 2] = 1.0
    with pytest.raises(ValueError, match="one outcome"):
        rule.judge(p, family.SHOTS)


def test_a_reading_needs_four_placements() -> None:
    with pytest.raises(ValueError, match="placements"):
        planted(placements=3)


def test_equal_devices_give_the_exact_law_when_no_error_is_planted(rows: dict) -> None:
    """Without loss the simulated circuit is the ideal one, with both echo settings, so its clock and signs hold."""
    errors = rule.devices({"detuning": 0.0}, np.random.default_rng(COUNT_SEED))
    errors = {k: v[:1] if isinstance(v, np.ndarray) else v for k, v in errors.items()}
    name = family.label(*rule.KEYS[1], "on", "f1")
    with pytest.MonkeyPatch.context() as patch:
        for part, value in (("GATE_LOSS", 0.0), ("CZ_LOSS", 0.0), ("WRONG", 0.0), ("T2", 1e9)):
            patch.setattr(rule, part, value)
        law = rule.noisy_laws((rows[name], errors))[0]
    require(bool(np.allclose(law, family.law(rows[name]), atol=1e-6)), f"{np.abs(law - family.law(rows[name])).max()}")


def test_the_check_refuses_a_slow_gate_and_a_plan_beside_the_case(rows: dict) -> None:
    layouts = [[10 * n + w for w in range(1, 7)] for n in range(4, 9)]

    def plan(**other: Any) -> dict:
        placed = other.get("layouts", layouts)
        qubits = [q for row in placed for q in row]
        pubs = [
            {
                "kind": "static",
                "backend": "ibm_kingston",
                "target_gate_lower_bound_dt": other.get("time", 4554) + (other.get("late", 0) if "-on-" in name else 0),
                "components": [{"member": name, "physical_qubits": other.get("played", qubits)}],
                **other.get("pub", {}),
            }
            for name in [*list(rows)[: other.get("count", len(rows))], *other.get("more", [])]
        ]
        design = {"max_total_execution_seconds": 30.0, "reserve_seconds": other.get("reserve", 60.0)}
        return {
            "shots": other.get("shots", family.SHOTS),
            "policy": {
                "rep_delay_seconds": other.get("delay", 0.00002),
                "dd": other.get("dd"),
                "twirl": False,
                "max_execution_seconds": other.get("ceiling", 30),
                "design": design,
            },
            "execution_pubs": pubs,
            "groups": [
                {
                    "group": family.FAMILY,
                    "replicas": [{"initial_layout": row} for row in placed],
                    "tile_template": {
                        "assignments": [
                            {"initial_layout": row, "template_on_couplers": other.get("coupled", True)}
                            for row in placed
                        ]
                    },
                    "calibration_fingerprint": {f"{side}:{q}": 0.01 for side in ("e01", "e10") for q in qubits}
                    | other.get("read", {}),
                }
            ],
        }

    qubits = [q for row in layouts for q in row] + [7]
    length: dict[check.Gate, int] = {(name, (q,)): family.SX_DT for name in ("sx", "x") for q in qubits}
    length |= {("cz", (a, b)): family.CZ_DT for a in qubits for b in qubits}
    names = set(rows)
    require(check.failures(plan(), length, 4e-9, names) == [], f"{check.failures(plan(), length, 4e-9, names)}")
    slow = length | {("cz", (layouts[0][1], layouts[0][4])): 20}
    require(check.failures(plan(), slow, 4e-9, names) != [], "slow cz: admitted")
    require(check.failures(plan(), length, 2e-9, names) != [], "another dt: admitted")
    last = next(reversed(rows))
    refused: dict[str, dict[str, Any]] = {
        "three placements": {"layouts": layouts[:3]},
        "a placement twice": {"layouts": [*layouts[:4], layouts[0]]},
        "excluded qubit": {"layouts": [*layouts[:4], [7, *layouts[4][1:]]]},
        "other qubits played": {"played": [0, 1, 2, 3, 4, 7]},
        "off the couplers": {"coupled": False},
        "a bit that reads wrong": {"read": {f"e10:{layouts[0][0]}": 0.14}},
        "other shots": {"shots": 100},
        "other delay": {"delay": 0.001},
        "no delay": {"delay": None},
        "echo pulses of the runner": {"dd": "XX"},
        "another ceiling": {"ceiling": 300},
        "no reserve": {"reserve": 0.0},
        "another device": {"pub": {"backend": "ibm_fez"}},
        "feedback": {"pub": {"kind": "dynamic"}},
        "a circuit missing": {"count": len(rows) - 1},
        "an unknown circuit": {"count": len(rows) - 1, "more": ["other"]},
        "one circuit twice": {"more": [last]},
        "longer circuits with an echo": {"late": 1000},
        "price": {"time": 12000},
    }
    for name, other in refused.items():
        require(check.failures(plan(**other), length, 4e-9, names) != [], f"{name}: admitted")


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
    require(rule.assignment(good) == [1.0] * family.WIRES, "a right placement")
    wrong = {**good, f"{family.READ}-1-c0": np.eye(size)[size - 1 - 8] * 100}  # wire 3 reads 0 in one copy of four
    require(rule.assignment(wrong) == [1.0, 1.0, 1.0, 0.75, 1.0, 1.0], f"{rule.assignment(wrong)}")


def test_a_job_without_custody_or_with_two_calibrations_is_void() -> None:
    head = {
        "submission_complete": True,
        "jobs_without_recorded_id": [],
        "jobs": {"a": {}},
        "pub_calibration": {"1": {"q": 1}, "2": {"q": 1}},
    }
    ran = {"calibration": "t", "calibration_changed_during_shots": False}
    require(rule.custody(head, {"a": ran, "b": ran}) == [], f"{rule.custody(head, {'a': ran, 'b': ran})}")
    for change in ({"calibration": "u"}, {"calibration_changed_during_shots": True}):
        require(len(rule.custody(head, {"a": ran, "b": ran | change})) == 1, f"{change}")
    require(rule.custody(head, {"a": ran | {"calibration": None}}) != [], "an unknown calibration")
    others: list[dict[str, Any]] = [
        {"submission_complete": False},
        {"jobs_without_recorded_id": ["x"]},
        {"jobs": {"a": {}, "b": {}}},
        {"pub_calibration": {"1": {"q": 1}, "2": {"q": 2}}},
    ]
    for other in others:
        require(len(rule.custody(head | other, {"a": ran})) == 1, f"{other}")


def test_a_collected_run_is_read_from_its_files(rows: dict, tmp_path: Path) -> None:
    """Five placements without errors, one of which reads a wire wrong."""
    draws = np.random.default_rng(COUNT_SEED)
    measured: dict[str, list[list[float]]] = {}
    for name, circuit in rows.items():
        law = family.law(circuit)
        measured[name] = [list(draws.multinomial(family.SHOTS, law / law.sum()) / family.SHOTS) for _ in range(5)]
        if name.startswith(f"{family.READ}-1"):
            measured[name][2] = list(np.roll(np.array(measured[name][2]), -1))
    head = {
        "submission_complete": True,
        "jobs_without_recorded_id": [],
        "jobs": {"a": {}},
        "pub_calibration": {"1": {"q": 1}, "2": {"q": 1}},
    }
    ran = {"shots": family.SHOTS, "calibration": "t", "calibration_changed_during_shots": False}
    executed = dict.fromkeys(rows, ran)
    group = {"group": family.FAMILY, "job_id": "a", "measured": measured, "executed": executed}
    (tmp_path / "collect.json").write_text(json.dumps([head, group]), encoding="utf-8")
    found = rule.analyze(tmp_path)
    require(found["excluded_placements"] == [2], f"{found['excluded_placements']}")
    require(found["reading"] == "none", f"{found}")
    kept = [n for n in range(5) if n != 2]
    for echo in family.ECHOES:
        for form in rule.FORMS:
            zero = {
                key: np.mean(
                    [family.selector_zero(np.array(measured[family.label(*key, echo, form)][n]), wire) for n in kept]
                )
                for key, wire in family.selector_wires().items()
            }
            want = sum((1 if key[2] == "plus" else -1) * share for key, share in zero.items())
            require(abs(found["contrast_by_form"][echo][form] - want) < 1e-4, f"{echo} {form}")
    (tmp_path / "collect.json").write_text(json.dumps([head | {"jobs": {}}, group]), encoding="utf-8")
    with pytest.raises(ValueError, match="void"):
        rule.analyze(tmp_path)
