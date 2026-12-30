"""The phase correction circuits and their readings (scripts/kernel_phase_correction_rule.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.circuit.library import RZGate

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames_check as check  # noqa: E402
import kernel_label_shifts_rule as label_rule  # noqa: E402
import kernel_phase_correction_rule as rule  # noqa: E402

import kernel_echo_frames as earlier  # noqa: E402
import kernel_phase_correction as family  # noqa: E402
import qrng_seeds  # noqa: E402


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def with_fault(circuit: QuantumCircuit, phase: float) -> QuantumCircuit:
    """The device's fault: rz(-phase) on wire 0 at each cz between the wires of PAIR, written apart from corrected."""
    out = QuantumCircuit(circuit.num_qubits, circuit.num_clbits)
    for step in circuit.data:
        out.append(step.operation, step.qubits, step.clbits)
        if step.operation.name == "cz" and {circuit.find_bit(q).index for q in step.qubits} == {0, 1}:
            out.rz(-phase, 0)
    return out


def test_the_correction_cancels_the_planted_fault_and_nothing_else_of_the_circuit_moves() -> None:
    rows = {c.name: c for c in family.circuits()}
    require(len(rows) == 78, f"{len(rows)} circuits")
    free = [c.name for c in rows.values() if not (c.metadata or {}).get("compilation_contract")]
    require(all(n.startswith(family.READ) for n in free), f"circuits that the compiler may simplify: {free}")
    for sign in family.SIGNS:
        want = earlier.law(earlier.source_of(family.KIND, sign).circuit)
        for form in range(family.FORMS):
            base_arm = rows[family.name_of(sign, 0, form)]
            require(np.allclose(earlier.law(base_arm), want, atol=1e-9), base_arm.name)
            for arm, phase in enumerate(family.PHASES):
                circuit = rows[family.name_of(sign, arm, form)]
                require(np.allclose(earlier.law(with_fault(circuit, phase)), want, atol=1e-9), circuit.name)
                gates = [(s.operation.name, s.qubits) for s in circuit.data if s.operation.name != "rz"]
                plain = [(s.operation.name, s.qubits) for s in base_arm.data if s.operation.name != "rz"]
                require(gates == plain, f"{circuit.name} plays other gates than the arm without correction")
                steps = [(s.operation.name, [circuit.find_bit(q).index for q in s.qubits], s) for s in circuit.data]
                after = [steps[n + 1] for n, s in enumerate(steps) if s[0] == "cz" and set(s[1]) == {0, 1}]
                fits = [s[:2] == ("rz", [0]) and float(s[2].operation.params[0]) == phase for s in after]
                extra = sum(s[0] == "rz" for s in steps) - sum(s.operation.name == "rz" for s in base_arm.data)
                require(len(fits) > 0 and all(fits) and extra == 0, f"{circuit.name}: {fits}, {extra} further rz")


def test_the_laws_computed_together_are_the_laws_of_the_circuits() -> None:
    known = family.laws()
    for circuit in family.circuits():
        require(np.allclose(known[circuit.name], earlier.law(circuit), atol=1e-9), circuit.name)


def test_theta_and_vertex_from_the_laws_that_qiskit_gives_for_a_planted_fault() -> None:
    """A route to the shifts apart from the simulator that the fit uses: rz(-0.14) planted in each circuit, the law from
    Qiskit's state vector and the counts of the right and wrong signs from the rule that reads a run."""
    rows = {c.name: c for c in family.circuits()}
    sides: list[list[list[tuple[np.ndarray, np.ndarray]]]] = []
    for sign in family.SIGNS:
        ideal = earlier.law(earlier.source_of(family.KIND, sign).circuit)
        sides.append(
            [
                [
                    label_rule.signed(
                        np.rint(1e7 * earlier.law(with_fault(rows[family.name_of(sign, arm, form)], 0.14))), ideal
                    )
                    for arm in range(len(family.PHASES))
                ]
                for form in range(family.FORMS)
            ]
        )
    right, wrong = (np.array([[[a[k] for a in f] for f in s] for s in sides]) for k in (0, 1))
    found = rule.placement(right, wrong)
    require(found["theta"] == 0.14 and abs(found["damping"] - 1) < 0.02, str(found))
    require(0.11 < found["vertex"] < 0.18 and found["v_by_arm"][2] < 0.1 * found["v_by_arm"][0], str(found))


def test_every_block_holds_one_frame_at_every_arm_and_sign() -> None:
    rows = [c.name for c in family.design()]
    require(rows[0].startswith(family.READ) and rows[-1].startswith(family.READ), "readout circuits")
    short = {family.direct_name(bit, n, axis) for bit in (0, 1) for n in family.REPEATS for axis in "xy"}
    require(set(rows[1:13]) == short, f"direct circuits: {rows[1:13]}")
    forms = []
    for start in range(13, 77, 8):
        block = rows[start : start + 8]
        require(len({n.rsplit("-", 1)[1] for n in block}) == 1, f"frames of one block: {block}")
        require(len({(n.split("-")[1], n.split("-")[2]) for n in block}) == 8, f"arms of one block: {block}")
        forms.append(block[0].rsplit("-", 1)[1])
    require(len(set(forms)) == family.FORMS and forms != sorted(forms), "blocks in their sending order")


@pytest.mark.parametrize(
    ("phase", "rest", "reading"),
    [(0.14, 0.036, "corrects"), (0.0, 0.079, "refuted"), (0.14, 0.0, "corrects"), (-0.14, 0.036, "refuted")],
)
def test_readings_of_planted_jobs(phase: float, rest: float, reading: str) -> None:
    draws = np.random.default_rng(qrng_seeds.resolve("qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#4")[0])
    case = rule.Case(phase, 1.0, rest, True, 0.39)
    places = [rule.drawn(case, draws), *(rule.drawn(c, draws) for c in rule.CONTROLS.values())]
    found = rule.judge(places)
    require(found == {"reading": reading, "control_holds": True, "verdict": reading}, f"{found} {places[0]}")


def test_unequal_noise_of_the_arms_is_no_correction() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve("qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#4")[0])
    controls = [rule.drawn(c, draws) for c in rule.CONTROLS.values()]
    own = rule.drawn(rule.Case(0.0, 1.0, 0.0, False, 0.39, by_arm=(0.10, 0.03, 0.10, 0.03)), draws)
    require(own["fall"] <= rule.FALL, str(own))
    require(rule.judge([own, *controls])["verdict"] in ("refuted", "open"), str(own))


def test_a_second_error_leaves_the_verdict_and_alone_gives_none() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve("qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#6")[0])
    controls = [rule.drawn(c, draws) for c in rule.CONTROLS.values()]
    for rival, size in rule.RIVALS:
        for theta, want in ((0.14, "corrects"), (0.0, None)):
            own = rule.drawn(rule.Case(theta, 1.0, 0.036, True, 0.39, rival, size), draws)
            found = rule.judge([own, *controls])["reading"]
            require(found == want if want else found != "corrects", f"{rival}, theta {theta}: {found} {own}")


def test_a_control_with_the_same_phase_fails_the_control() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve("qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#5")[0])
    case = rule.Case(0.14, 1.0, 0.036, True, 0.39)
    places = [rule.drawn(case, draws) for _ in family.LAYOUTS]
    require(rule.judge(places)["verdict"] == "control failed", str(places[1]))


def record_of(layouts: list[list[int]]) -> dict[str, Any]:
    members = [c.name for c in family.circuits()]
    placed = sorted(q for layout in layouts for q in layout)
    pubs = [
        {
            "backend": "ibm_kingston",
            "kind": "static",
            "target_gate_lower_bound_dt": 100,
            "components": [{"member": m, "physical_qubits": placed}],
        }
        for m in members
    ]
    return {
        "shots": family.SHOTS,
        "policy": {
            "rep_delay_seconds": family.REP_DELAY_SECONDS,
            "dd": False,
            "twirl": False,
            "max_execution_seconds": family.CEILING_SECONDS,
            "design": {
                "max_total_execution_seconds": family.CEILING_SECONDS,
                "reserve_seconds": family.RESERVE_SECONDS,
            },
        },
        "execution_pubs": pubs,
        "groups": [
            {
                "group": family.FAMILY,
                "replicas": [{"initial_layout": x} for x in layouts],
                "calibration_fingerprint": {f"e{a}:{q}": 0.01 for q in placed for a in ("01", "10")},
                "tile_template": {
                    "assignments": [{"initial_layout": x, "template_on_couplers": True} for x in layouts]
                },
            }
        ],
    }


def test_the_check_admits_the_placements_of_the_case_and_refuses_a_turned_one() -> None:
    length: dict[tuple[str, tuple[int, ...]], int] = {}
    for a in range(156):
        length[("sx", (a,))] = length[("x", (a,))] = family.SX_DT
        for b in range(156):
            length[("cz", (a, b))] = family.CZ_DT
    names = {c.name for c in family.circuits()}
    layouts = [list(x) for x in family.LAYOUTS]
    good = check.failures(record_of(layouts), length, 4e-9, names, family)
    require(not good, str(good))
    # The automorphism of the spider that would put the correction on the coupler 53-54.
    turned = [[53, 54, 39, 52, 55, 33], *layouts[1:]]
    found = check.failures(record_of(turned), length, 4e-9, names, family)
    require(any("not those of the case" in line for line in found), str(found))
    other = [layouts[0], [67, 68, 66, 57, 69, 65], layouts[2]]
    require(not check.failures(record_of(other), length, 4e-9, names, family), "a control with its wires exchanged")


def test_the_check_reads_the_correction_in_the_compiled_circuits() -> None:
    chosen = [family.name_of("plus", arm, 1) for arm in range(len(family.PHASES))]
    rows = {c.name: c for c in family.circuits()}
    record = record_of([list(x) for x in family.LAYOUTS])
    record["execution_pubs"] = [{"name": n, "components": [{"member": n}]} for n in chosen]
    compiled = []
    for name in chosen:
        whole = QuantumCircuit(156, name=name)
        for layout in family.LAYOUTS:
            for step in rows[name].data:
                if step.operation.name != "measure":
                    whole.append(step.operation, [layout[rows[name].find_bit(q).index] for q in step.qubits])
        compiled.append(whole)
    require(not family.compiled_failures(record, compiled), "the circuits of the case")
    place = next(
        n
        for n, s in enumerate(compiled[2].data)
        if s.operation.name == "rz" and float(s.operation.params[0]) == family.PHASES[2]
    )
    del compiled[2].data[place]
    require(len(family.compiled_failures(record, compiled)) == 2, "a circuit without one rz")
    require(len(family.compiled_failures(record, compiled[:1])) == 3, "circuits that the plan lacks")


def test_the_check_refuses_a_spoiled_correction() -> None:
    name = family.name_of("plus", 2, 1)
    row = next(c for c in family.circuits() if c.name == name)
    record = record_of([list(x) for x in family.LAYOUTS])
    record["execution_pubs"] = [{"name": name, "components": [{"member": name}]}]

    def compiled(spoil: str) -> QuantumCircuit:
        whole = QuantumCircuit(156, name=name)
        done = False
        for place, layout in enumerate(family.LAYOUTS):
            for step in row.data:
                wires = [layout[row.find_bit(q).index] for q in step.qubits]
                pair = step.operation.name == "cz" and set(wires) == set(layout[:2])
                turn = step.operation.name == "rz" and float(step.operation.params[0]) == family.PHASES[2]
                if step.operation.name == "measure":
                    continue
                if spoil == "before the cz" and place == 0 and pair and not done:
                    whole.rz(family.PHASES[2], layout[0])
                if turn and place == 0 and not done:
                    done = True
                    if spoil == "size":
                        whole.rz(family.PHASES[1], layout[0])
                    elif spoil == "qubit":
                        whole.rz(family.PHASES[2], layout[1])
                    if spoil:
                        continue
                whole.append(step.operation, wires)
        return whole

    require(not family.compiled_failures(record, [compiled("")]), "the circuit of the case")
    for spoil in ("size", "qubit", "before the cz"):
        require(len(family.compiled_failures(record, [compiled(spoil)])) == 1, spoil)
    other = family.name_of("plus", 1, 1)
    record["execution_pubs"][0]["components"] = [{"member": other}]
    require(len(family.compiled_failures(record, [compiled("")])) == 3, "the circuit of another arm")


def test_repeated_cz_read_a_planted_phase_and_its_sign() -> None:
    rows = [c for c in family.circuits() if c.name.startswith(family.DIRECT)]
    for phase in (0.0, 0.05, 0.14, -0.14, 0.30):
        counts = {c.name: 4096 * earlier.law(with_fault(c, phase)) for c in rows}
        found = rule.direct(counts)
        require(abs(found["z"] + phase) < 1e-4 and abs(found["zz"]) < 1e-4 and found["error"] < 0.0015, str(found))
    faint = {c.name: np.full(64, 64.0) for c in rows}
    require(rule.direct(faint)["z"] is None, "no angle without a mean")


def test_the_check_reads_the_repeated_cz() -> None:
    name = family.direct_name(1, 4, "y")
    row = family.direct(1, 4, "y")
    record = record_of([list(x) for x in family.LAYOUTS])
    record["execution_pubs"] = [{"name": name, "components": [{"member": name}]}]
    whole = QuantumCircuit(156, name=name)
    for layout in family.LAYOUTS:
        for step in row.data:
            if step.operation.name not in ("measure", "barrier"):
                whole.append(step.operation, [layout[row.find_bit(q).index] for q in step.qubits])
    require(not family.compiled_failures(record, [whole]), "the circuit of the case")
    turned = whole.copy()
    place = max(n for n, s in enumerate(turned.data) if s.operation.name == "cz") + 1
    require(turned.data[place].operation.name == "rz", "the y reading starts with its turn")
    turned.data[place] = turned.data[place].replace(operation=RZGate(np.pi / 2))
    require(len(family.compiled_failures(record, [turned])) == 1, "the other sign of the y reading")
    lone = whole.copy()
    del lone.data[next(n for n, s in enumerate(lone.data) if s.operation.name == "x")]
    require(len(family.compiled_failures(record, [lone])) == 1, "qubit 39 left in 0")
    del whole.data[next(n for n, s in enumerate(whole.data) if s.operation.name == "cz")]
    require(len(family.compiled_failures(record, [whole])) == 2, "a cz less on one placement")


def test_a_whole_job_with_the_phase_at_53_reads_as_predicted(tmp_path: Path) -> None:
    draws = np.random.default_rng(qrng_seeds.resolve("qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#6")[0])
    rows = family.circuits()
    layouts = [family.LAYOUTS[n] for n in (1, 0, 2)]
    measured = {}
    for circuit in rows:
        spoiled = earlier.law(with_fault(circuit, 0.14))
        laws = [spoiled if layout[0] == 53 else family.laws()[circuit.name] for layout in layouts]
        measured[circuit.name] = [
            list(draws.multinomial(family.SHOTS, 0.4 * law / law.sum() + 0.6 / len(law)) / family.SHOTS)
            if "-f" in circuit.name
            else list(draws.multinomial(family.SHOTS, law / law.sum()) / family.SHOTS)
            for law in laws
        ]
    ran = {"calibration": "one", "calibration_changed_during_shots": False, "shots": family.SHOTS}
    head = {"submission_complete": True, "jobs": {"one": {}}, "pub_calibration": {"one": {}}}
    entry = {"group": family.FAMILY, "measured": measured, "executed": {c.name: ran for c in rows}}
    (tmp_path / "collect.json").write_text(json.dumps([head, entry]), encoding="utf-8")
    replicas = [{"initial_layout": list(x)} for x in layouts]
    (tmp_path / "record.json").write_text(json.dumps({"groups": [{"replicas": replicas}]}), encoding="utf-8")
    found = rule.analyze(tmp_path)
    require(found["verdict"] == "corrects" and found["phase"] == "found", str(found))
    states = [rule.state_of(z) for z in (-0.14, 0.0, 0.14, None)]
    require(states == ["found", "absent", "other sign", "not read"], str(states))
    phases = [p["direct"]["z"] for p in found["placements"]]
    require(abs(phases[0] + 0.14) < 0.005 and max(map(abs, phases[1:])) < 0.005, str(phases))
    require([p["qubit_of_wire"][0] for p in found["placements"]] == [53, 67, 109], str(found))


def test_a_label_without_shots_leaves_no_verdict() -> None:
    shape = (len(family.SIGNS), family.FORMS, len(family.PHASES), rule.LABELS)
    right, wrong = np.full(shape, 80), np.full(shape, 48)
    right[0, 1, 2, 5] = wrong[0, 1, 2, 5] = 0
    with np.errstate(all="ignore"), pytest.raises(ValueError, match="V has no value"):
        rule.placement(right, wrong)


def test_the_check_refuses_a_further_rz_in_one_arm() -> None:
    names = [family.name_of("plus", arm, 1) for arm in (0, 2)]
    rows = {c.name: c for c in family.circuits()}
    record = record_of([list(x) for x in family.LAYOUTS])
    record["execution_pubs"] = [{"name": n, "components": [{"member": n}]} for n in names]
    compiled = []
    for name in names:
        whole = QuantumCircuit(156, name=name)
        for layout in family.LAYOUTS:
            for step in rows[name].data:
                wires = [layout[rows[name].find_bit(q).index] for q in step.qubits]
                if step.operation.name == "cz" and wires[0] == 53 and name == names[1] and not whole.metadata:
                    whole.rz(0.16, 53)
                    whole.metadata = {"spoiled": True}
                if step.operation.name != "measure":
                    whole.append(step.operation, wires)
        compiled.append(whole)
    require(len(family.compiled_failures(record, compiled)) == 1, "a further rz before a cz")
