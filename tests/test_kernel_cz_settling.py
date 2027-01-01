"""The circuits that follow the phase behind a cz and the return of the gate (scripts/kernel_cz_settling_rule.py)."""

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
import kernel_cz_settling_rule as rule  # noqa: E402

import kernel_cz_settling as family  # noqa: E402
import kernel_echo_frames as earlier  # noqa: E402
import law_encoding  # noqa: E402
import qrng_seeds  # noqa: E402

SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#981"
TIMES = {"cz": 20, "x": 8, "sx": 8}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def counts_with(gate: float, shift: float, axis: float, offset: float = 0.0) -> dict[str, Any]:
    """Laws from Qiskit's state vector: rz(gate) behind each cz; in circuits with a cz, shift radians in the first 2 dt
    behind it and a pulse that starts at once about an axis turned by axis; offset radians for each dt of a delay."""
    out = {}
    for source in family.design():
        circuit = QuantumCircuit(source.num_qubits, source.num_clbits, name=source.name)
        behind = -1.0
        for step in source.data:
            wires = [source.find_bit(q).index for q in step.qubits]
            name = step.operation.name
            touched = name == "x" and wires == [0] and behind == 0
            if touched:
                circuit.rz(-axis, 0)
            circuit.append(step.operation, step.qubits, step.clbits)
            if touched:
                circuit.rz(axis, 0)
            if name == "cz":
                circuit.rz(gate, 0)
                behind = 0
            elif 0 in wires and name in ("x", "delay"):
                time = step.operation.params[0] if name == "delay" else family.SX_DT
                if behind == 0:
                    circuit.rz(shift, 0)
                if name == "delay":
                    circuit.rz(offset * time, 0)
                behind += time if behind >= 0 else 0
        out[source.name] = np.rint(1e6 * earlier.law(circuit))
    return out


def test_the_readings_come_back_from_the_state_vector() -> None:
    gate, shift, axis = 0.1, 0.02, -0.03
    found = rule.site(counts_with(gate, shift, axis, offset=1e-4), rule.LAYOUT)
    for bit, state in found["neighbor_in"].items():
        # Two pulses turn round what lies between them, and an axis off by a in the first turns the qubit by -2 a.
        for start, turn in state["phase"].items():
            want = 0.0 if start else -14 * (axis + shift)
            require(abs(turn - want) < 4e-3, f"{bit} D({start}) {turn} for {want}")
        require(abs(state["pair_adds"] + 14 * (axis + shift)) < 4e-3, str(state["pair_adds"]))
        require(abs(state["misfit"]) < 4e-3, str(state["misfit"]))
        require(abs(state["seven_in_a_row"] - 7 * gate - shift) < 4e-3, str(state["seven_in_a_row"]))
        for rest, more in state["gate"].items():
            require(abs(more - 6 * shift) < 4e-3, f"{bit} G({rest}) {more}")
    require(abs(found["planted_off"]) < 1e-3, str(found["planted_off"]))


@pytest.mark.parametrize("law", ("EDGE", "FADED_2", "FADED_5"))
def test_a_pair_reads_the_phase_at_its_two_places(law: str) -> None:
    """The identity behind the reading holds for pulses of 8 dt, relaxation and a law that changes during a pulse."""
    seen = rule.expected(rule.Fault(getattr(rule, law)))
    require(max(abs(s["misfit"]) for s in seen.values()) < 0.02, str(seen))
    # The job of 2026-12-31 read D(0) = -0.12 and -0.20, and the pair 0.32 and 0.29, so D(8) = -0.44 and -0.49.
    for bit, first, later in (("0", -0.12, -0.44), ("1", -0.20, -0.49)):
        curve = seen[bit]["phase"]
        require(abs(curve["0"] - first) < 0.05 and abs(curve["8"] - later) < 0.05, f"{law} {bit}: {curve}")


def test_every_circuit_of_one_wait_lasts_equally_long_on_every_wire() -> None:
    spans: dict[str, set[int]] = {}
    for circuit in family.design():
        if circuit.name.startswith((family.READ, "start", "planted", "legs")):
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
        require(rule.lengths()[circuit.name] == clock[0], f"{circuit.name}: {clock[0]}")
        spans.setdefault(circuit.name.split("-")[3], set()).add(clock[0])
    require(all(len(v) == 1 for v in spans.values()), str(spans))


def test_the_reading_pulse_waits_as_long_behind_the_last_cz_in_every_circuit() -> None:
    for circuit in family.design():
        steps = [(s.operation.name, s.operation.params) for s in circuit.data if s.qubits[0] == circuit.qubits[0]]
        gates = [n for n, (name, _) in enumerate(steps) if name == "cz"]
        if gates:
            behind = steps[gates[-1] + 1 :]
            time = sum(int(p[0]) if name == "delay" else TIMES["x"] * (name == "x") for name, p in behind)
            require(time == family.LONG, f"{circuit.name}: {time}")


def test_each_first_pulse_starts_at_its_place() -> None:
    for circuit in family.design():
        kind = circuit.name.split("-")[0]
        if kind not in family.PULSED:
            continue
        steps = [(s.operation.name, s.operation.params) for s in circuit.data if s.qubits[0] == circuit.qubits[0]]
        now, places = -1, []
        for name, params in steps:
            if name == "cz":
                now = 0
            elif now >= 0 and name in ("x", "delay"):
                places += [now] if name == "x" else []
                now += int(params[0]) if name == "delay" else TIMES["x"]
        require(tuple(places) == (family.starts_of(kind) or ()) * family.MANY, f"{circuit.name}: {places}")


@pytest.mark.parametrize("label", [label for label in rule.CASES if label != rule.BLIND])
def test_readings_of_drawn_jobs(label: str) -> None:
    fault, right = rule.CASES[label]
    draws, laws = np.random.default_rng(qrng_seeds.resolve(SEED)[0]), rule.laws_of(fault)
    read = [rule.verdicts(rule.site(rule.drawn(laws, draws), rule.LAYOUT)) for _ in range(5)]
    for n, question in enumerate(("phase", "gate")):
        require(sum(r[question] in right[n] for r in read) >= 3, f"{label}: {[r[question] for r in read]}")


def test_the_simulation_holds_every_planted_case_of_the_code() -> None:
    record = json.loads((ROOT / "docs/evidence/kingston-cz-settling/simulation.json").read_text(encoding="utf-8"))
    require(list(record["cases"]) == list(rule.CASES), str(sorted(set(record["cases"]) ^ set(rule.CASES))))
    for label, case in record["cases"].items():
        require(case["phase"]["right"] >= 0.9, f"{label}: {case}")
        require(case["gate"]["right"] >= 0.9 or label == rule.BLIND, f"{label}: {case}")
        require(json.loads(json.dumps(rule.expected(rule.CASES[label][0]))) == case["expected"], label)


def test_noise_makes_few_fronts_and_hides_few_large_ones() -> None:
    record = json.loads((ROOT / "docs/evidence/kingston-cz-settling/simulation.json").read_text(encoding="utf-8"))
    missed = {float(change): named.get("None", 0.0) for change, named in record["fronts"].items()}
    require(list(missed) == list(rule.CHANGES) and missed[0.0] >= 0.99 and missed[0.3] <= 0.02, str(missed))


def test_a_law_is_found_again_without_noise() -> None:
    for label, want in (("109 as read, regained in 8 dt", 8 * np.log(5)), ("109, back in one step at 12 dt", 17)):
        laws = rule.laws_of(rule.CASES[label][0])
        back = rule.site({name: 1e7 * law for name, law in laws.items()}, rule.LAYOUT)["recovery"]
        for found in back.values():
            require(abs(found["t80_dt"] - want) < 0.5, f"{label}: {back}")


def test_a_front_is_read_in_each_state_alone() -> None:
    one = {0: -0.1, 2: -0.6, 4: -0.5, 8: -0.4, 16: -0.2, 40: -0.05, 120: 0.0}
    for other in ({d: -v for d, v in one.items()}, dict.fromkeys(one, 0.0)):
        states = [{"phase": curve, "misfit": 0.0} for curve in (one, other)]
        read = rule.phase_of({"neighbor_in": dict(enumerate(states))})
        alone = not any(other.values())
        require(read.startswith("front by 2 in one state" if alone else "front by 2, "), read)
        require(read.endswith("settled by 16 or 40"), read)


def test_waits_come_off_the_gate() -> None:
    """Six waits add what the curve of the pulses says, but for the first 4 dt, which no pulse reads."""
    laws = rule.laws_of(rule.Fault(rule.with_waits((rule.Law(), rule.Law()), 0.08, 40)))
    seen = rule.state(rule.pooled({name: 1e7 * law for name, law in laws.items()}), 0)
    require(seen is not None, "a mean of length")
    for rest, more in (seen or {})["gate"].items():
        left = more - rule.by_waits((seen or {})["phase"], rest)
        require(abs(left) < 0.012 < more + 0.012, f"{rest}: {more} leaves {left}")


def test_the_passes_run_there_twice_back_and_there_again() -> None:
    names = [c.name for c in family.design()]
    turns = [[n[:-3] for n in names if n.endswith(f"-p{copy}")] for copy in family.PASSES]
    require(turns[1] == turns[0][::-1] and turns[2:] == turns[1::-1], "the order of the passes")


def test_a_dead_center_voids_the_site() -> None:
    laws = {c.name: np.full(len(rule.INDEX), 16.0) for c in family.design()}
    found = rule.site(laws, rule.LAYOUT)
    require(set(rule.verdicts(found).values()) == {"void"}, "a mean of no length")
    record = json.loads(json.dumps(rule.written(found)))
    require(record["neighbor_in"] == {"0": None, "1": None}, "the record keeps the states that were not read")
    require(set(record["verdicts"].values()) == {"void"}, str(record["verdicts"]))


def test_the_check_refuses_another_order_or_length(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(family.first, "played_otherwise", lambda *_: [])
    pubs: list[dict[str, Any]] = [
        {"components": [{"member": c.name}], "target_gate_lower_bound_dt": rule.lengths()[c.name]}
        for c in family.design()
    ]
    require(family.compiled_failures({"execution_pubs": pubs}, []) == [], "the order of the case")
    swapped = [*pubs[:9], pubs[10], pubs[9], *pubs[11:]]
    require(len(family.compiled_failures({"execution_pubs": swapped}, [])) == 1, "two circuits in each other's place")
    n = next(k for k, c in enumerate(family.design()) if c.name.startswith("stillplain"))
    short = pubs[n] | {"target_gate_lower_bound_dt": pubs[n]["target_gate_lower_bound_dt"] - 140}
    found = family.compiled_failures({"execution_pubs": [*pubs[:n], short, *pubs[n + 1 :]]}, [])
    require(len(found) == 1 and "equally long" in found[0], str(found))


def test_a_collected_run_is_read_from_its_files(tmp_path: Path) -> None:
    """The four stars in another order than the case, each with its own fault, as live_run writes them."""
    layouts: list[list[int]] = [
        [53, 39, 54, 52, 33, 55],
        [151, 150, 152, 138, 149, 153],
        [67, 57, 68, 66, 47, 69],
        [109, 108, 110, 118, 107, 111],
    ]
    labels = {151: "151 as fitted, the axis off only at once", 109: "109 as read, regained in 2 dt"}
    faults = [rule.CASES[labels.get(layout[0], "nothing")][0] for layout in layouts]
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    sent = [rule.drawn(rule.laws_of(fault), draws) for fault in faults]
    names = [c.name for c in family.design()]
    measured = {n: [law_encoding.encode([round(v / family.SHOTS, 6) for v in one[n]]) for one in sent] for n in names}
    ran = {"shots": family.SHOTS, "calibration": "t", "calibration_changed_during_shots": False}
    head = {
        "submission_complete": True,
        "jobs_without_recorded_id": [],
        "jobs": {"a": {}},
        "pub_calibration": {"1": {}},
    }
    group = {"group": family.FAMILY, "job_id": "a", "measured": measured, "executed": dict.fromkeys(names, ran)}
    pubs = [{"components": [{"member": n}]} for n in names]
    record = {"groups": [{"replicas": [{"initial_layout": layout} for layout in layouts]}], "execution_pubs": pubs}
    (tmp_path / "collect.json").write_text(json.dumps([head, group]), encoding="utf-8")
    (tmp_path / "record.json").write_text(json.dumps(record), encoding="utf-8")
    found = rule.analyze(tmp_path)
    require(found["verdicts"]["109"] == "back by 8", str(found["verdicts"]))
    require(found["verdicts"]["151"].startswith("front by 2, settled by"), str(found["verdicts"]))
    json.dumps(found, allow_nan=False)
    (tmp_path / "record.json").write_text(json.dumps(record | {"execution_pubs": pubs[::-1]}), encoding="utf-8")
    with pytest.raises(ValueError, match="another order"):
        rule.analyze(tmp_path)


def test_every_copy_has_the_law_of_its_own_circuit() -> None:
    for member in family.group().members:
        require(np.array_equal(member.ideal, earlier.law(member.circuit)), member.circuit.name)
