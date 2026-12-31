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
import law_encoding  # noqa: E402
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
    lengths: dict[tuple[bool, int], set[int]] = {}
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
        kind, _, _, rest, _, _ = circuit.name.split("-")
        require(rule.lengths()[circuit.name] == clock[0], f"{circuit.name}: {clock[0]}")
        lengths.setdefault((kind.startswith("fill"), int(rest[1:])), set()).add(clock[0])
    require(all(len(v) == 1 for v in lengths.values()), str(lengths))


@pytest.mark.parametrize("label", list(rule.CASES))
def test_readings_of_drawn_jobs(label: str) -> None:
    fault, right = rule.CASES[label]
    draws, laws = np.random.default_rng(qrng_seeds.resolve(SEED)[0]), rule.laws_of(fault)
    read = [rule.verdict(rule.site(rule.drawn(laws, draws), rule.LAYOUT)) for _ in range(5)]
    require(sum(r in right for r in read) >= 4, f"{label}: {read}")


def test_the_simulation_holds_every_planted_case_of_the_code() -> None:
    record = json.loads((ROOT / "docs/evidence/kingston-cz-rest/simulation.json").read_text(encoding="utf-8"))
    require(list(record["cases"]) == list(rule.CASES), str(sorted(set(record["cases"]) ^ set(rule.CASES))))
    require(min(c["right"] for c in record["cases"].values()) >= 0.9, str(record["cases"]))


def test_a_neighbor_that_reads_otherwise_voids_the_site() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    counts = rule.drawn(rule.laws_of(rule.CASES["no rest counts"][0]), draws)
    flipped = rule.INDEX ^ (1 << family.TARGET)
    counts |= {name: law[flipped] for name, law in counts.items() if name.startswith("plain")}
    require(rule.verdict(rule.site(counts, rule.LAYOUT)) == "void", "no shot is kept")


def test_the_passes_run_there_twice_back_and_there_again() -> None:
    names = [c.name for c in family.design()]
    turns = [[n[:-3] for n in names if n.endswith(f"-p{copy}")] for copy in family.PASSES]
    require(turns[1] == turns[0][::-1] and turns[2:] == turns[1::-1], "the order of the passes")
    size = len(turns[0])
    for copy in family.PASSES:
        one = names[copy * (size + 2) :][: size + 2]
        reads = {f"{family.READ}-{bit}-c{copy}" for bit in (0, 1)}
        require(set(one[size // 2 : size // 2 + 2]) == reads, "each pass is read in its middle")
        require([n[:-3] for n in one if n not in reads] == turns[copy], "no pass is mixed")


def test_a_dead_center_voids_the_site() -> None:
    laws = {c.name: np.full(len(rule.INDEX), 16.0) for c in family.design()}
    require(rule.verdict(rule.site(laws, rule.LAYOUT)) == "void", "a mean of no length")


def test_a_bent_drift_moves_the_parts_by_little() -> None:
    laws = rule.laws_of(rule.Fault(bend=20 * rule.KHZ))
    found = rule.site({name: 1e6 * law for name, law in laws.items()}, rule.LAYOUT)
    parts = [abs(s[p][family.PAIRED]) for s in found["neighbor_in"].values() for p in ("gates", "waits")]
    require(max(parts) < 0.05, str(parts))
    require(max(abs(v) for s in found["neighbor_in"].values() for v in s["moved"].values()) > 0.1, "the passes show it")


def test_parts_of_opposite_sign_in_the_two_states_do_not_cancel() -> None:
    laws = rule.laws_of(rule.CASES["waits, 0.44 and -0.44 rad"][0])
    found = rule.site({name: 1e6 * law for name, law in laws.items()}, rule.LAYOUT)
    waits = [s["waits"][family.PAIRED] for s in found["neighbor_in"].values()]
    require(abs(sum(waits)) < 0.01 and min(map(abs, waits)) > 0.4, str(waits))
    require(rule.verdict(found) == "waits", rule.verdict(found))


def test_the_vector_model_agrees_with_the_state_vector() -> None:
    fault = rule.Fault(first=0.1, offset=1e-4)
    sent = counts_with(0.1, 0.0, offset=1e-4)
    for name in ("row-b1-n7-t0-y", "stillplain-b0-n0-t310-x"):
        kind, bit, repeats, rest = name.split("-")[0], int(name.split("-")[1][1:]), int(name.split("-")[2][1:]), 0
        rest = int(name.split("-")[3][1:])
        seen = rule.center(fault._replace(first=0.1 - 1e-4 * rule.GATE), kind, bit, repeats, rest, 1e-4)
        law = sent[family.sent_as(name, 0)]
        want = float((law * (1 - 2 * (rule.INDEX & 1))).sum() / law.sum())
        length = float(np.hypot(seen[0], seen[1]))
        require(abs(seen["xy".index(name[-1])] / length - want) < 2e-3, f"{name}: {seen} for {want}")


def test_the_check_refuses_another_order_of_the_circuits(monkeypatch: pytest.MonkeyPatch) -> None:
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


@pytest.mark.parametrize("offset", (-6, 12))
def test_no_direction_of_a_tilt_names_a_cause(offset: int) -> None:
    for azimuth in np.arange(12) * np.pi / 6:
        tilt = (0.24 * float(np.cos(azimuth)), 0.24 * float(np.sin(azimuth)))
        laws = rule.laws_of(rule.Fault(0.1, offset=offset * rule.KHZ, tilts=(tilt, tilt)))
        read = rule.verdict(rule.site({n: 1e7 * law for n, law in laws.items()}, rule.LAYOUT))
        require(read in ("void", "tips", "nothing added"), f"{azimuth}: {read}")


def test_a_collected_run_is_read_from_its_files(tmp_path: Path) -> None:
    """The four stars in another order than the case, each with its own fault, as live_run writes them."""
    layouts: list[list[int]] = [
        [53, 39, 54, 52, 33, 55],
        [151, 150, 152, 138, 149, 153],
        [67, 57, 68, 66, 47, 69],
        [109, 108, 110, 118, 107, 111],
    ]
    faults = {
        151: rule.CASES["waits, 0.58 and 0.29 rad"][0],
        109: rule.CASES["gates, 0.31 rad in all, regained in 20 dt"][0],
        53: rule.CASES["no rest counts"][0],
        67: rule.CASES["the neighbor leaves 1 in 15 us, as at 66"][0],
    }
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    sent = [rule.drawn(rule.laws_of(faults[layout[0]]), draws) for layout in layouts]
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
    require(found["verdicts"] == {"151": "waits", "109": "gates, fast"}, str(found["verdicts"]))
    beside = {s["center"]: s["verdict"] for s in found["sites"]}
    require((beside[53], beside[67]) == ("nothing added", "void"), str(beside))
    json.dumps(found, allow_nan=False)
    group["executed"] = dict.fromkeys(names, ran | {"shots": 4096})
    (tmp_path / "collect.json").write_text(json.dumps([head, group]), encoding="utf-8")
    with pytest.raises(ValueError, match="shots"):
        rule.analyze(tmp_path)
    group["executed"] = dict.fromkeys(names, ran)
    (tmp_path / "collect.json").write_text(json.dumps([head, group]), encoding="utf-8")
    (tmp_path / "record.json").write_text(json.dumps(record | {"execution_pubs": pubs[::-1]}), encoding="utf-8")
    with pytest.raises(ValueError, match="another order"):
        rule.analyze(tmp_path)


def test_a_reading_that_strays_in_one_pass_is_seen() -> None:
    laws = {n: 1e6 * law for n, law in rule.laws_of(rule.CASES["no rest counts"][0]).items()}
    name = f"{family.READ}-1-c2"
    worse = 0.9 * laws[name] + 0.1 * laws[name][rule.INDEX ^ 1]
    found = rule.site(laws | {name: worse}, rule.LAYOUT)
    require(rule.verdict(found) == "drifts" and found["assignment_moved"] > 0.09, str(found["assignment_moved"]))


@pytest.mark.parametrize("turn", (1, 2, 3))
def test_a_step_between_two_passes_cancels(turn: int) -> None:
    fault = rule.CASES["no rest counts"][0]
    low, high = rule.laws_of(fault), rule.laws_of(fault._replace(offset=25 * rule.KHZ))
    names = [c.name for c in family.design()]
    cut = turn * len(names) // len(family.PASSES)
    laws = {n: 1e6 * (high if k >= cut else low)[n] for k, n in enumerate(names)}
    parts = [abs(s[p][310]) for s in rule.site(laws, rule.LAYOUT)["neighbor_in"].values() for p in ("gates", "waits")]
    require(max(parts) < 0.02, str(parts))


def test_a_planted_control_of_no_length_voids_the_site() -> None:
    laws = {n: 1e6 * law for n, law in rule.laws_of(rule.CASES["no rest counts"][0]).items()}
    require(rule.verdict(rule.site(laws, rule.LAYOUT)) == "nothing added", "the control holds")
    zero, one = rule.growth.right_of(rule.pooled(laws), 0)
    for name, law in laws.items():
        if name.startswith("planted"):
            # A hundredth of the length is left in the right direction, once the readout is taken off.
            part = 0.01 * (np.cos if "-x-" in name else np.sin)(family.PLANTED)
            raw = part * (zero + one - 1) + zero - one
            laws[name] = np.outer(law.reshape(-1, 2).sum(axis=1), [(1 + raw) / 2, (1 - raw) / 2]).ravel()
    counts = rule.pooled(laws)
    planted, start = (rule.growth.plane(counts, kind, 0, 0)[0] for kind in ("planted", "row"))
    require(abs(rule.growth.angle(planted, start) - family.PLANTED) < 0.01, "the direction holds")
    require(rule.verdict(rule.site(laws, rule.LAYOUT)) == "void", "a direction out of noise")


def test_every_copy_has_the_law_of_its_own_circuit() -> None:
    group = family.group()
    for member in group.members:
        require(np.array_equal(member.ideal, earlier.law(member.circuit)), member.circuit.name)
