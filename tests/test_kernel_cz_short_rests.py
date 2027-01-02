"""The circuits that follow the turn of a qubit over short rests behind a cz (scripts/kernel_cz_short_rests_rule.py)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from qiskit import QuantumCircuit

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_cz_short_rests_rule as rule  # noqa: E402

import kernel_cz_phase as earlier  # noqa: E402
import kernel_cz_short_rests as family  # noqa: E402

TIMES = {"x": family.SX_DT, "sx": family.SX_DT}


def time_of(step: Any, wires: list[int]) -> int:
    """Time on the star of 151, in dt."""
    if step.operation.name == "cz":
        return family.LONGEST if family.TARGET in wires else family.CZ_DT
    return int(step.operation.params[0]) if step.operation.name == "delay" else TIMES.get(step.operation.name, 0)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def dip(rest: float) -> float:
    return -0.1 if 0 < rest < 100 else 0.05 if rest else 0.0


def counts_with(gate: float, qubit: float, offset: float = 0.0) -> dict[str, Any]:
    """Laws from Qiskit's state vector. Behind a rest since a cz with the target, the next cz with the target turns the
    center by gate times dip, and the next cz of any coupler ends a rest that turned it by qubit times dip."""
    out = {}
    for source in family.design():
        circuit = QuantumCircuit(source.num_qubits, source.num_clbits, name=source.name)
        since: float | None = None
        for step in source.data:
            wires = [source.find_bit(q).index for q in step.qubits]
            name = step.operation.name
            if name == "cz" and 0 in wires and not source.name.startswith("legs"):
                if since is not None:
                    circuit.rz(qubit * dip(since) + (gate * dip(since) if family.TARGET in wires else 0.0), 0)
                since = 0.0 if family.TARGET in wires else None
            circuit.append(step.operation, step.qubits, step.clbits)
            if name == "delay" and wires[0] == 0:
                circuit.rz(offset * step.operation.params[0], 0)
                since = None if since is None else since + step.operation.params[0]
        out[source.name] = np.rint(1e6 * earlier.law(circuit))
    return out


@pytest.mark.parametrize(
    ("gate", "qubit", "place"), ((1.0, 0.0, "in the gate"), (0.0, 1.0, "in the qubit"), (0.5, 0.5, "between"))
)
def test_the_place_of_the_swing_comes_back_from_the_state_vector(gate: float, qubit: float, place: str) -> None:
    found = rule.site(counts_with(gate, qubit, offset=1e-4), rule.LAYOUT)
    for part in ("dip", "return"):
        require(abs(found[part] - qubit) < 0.02, f"{part} {found[part]}")
        require(f", {part} {place}," in rule.verdict(found), rule.verdict(found))
    for bit, state in found["neighbor_in"].items():
        for rest, more in state["gate"].items():
            require(abs(more - 6 * dip(rest)) < 5e-3, f"{bit} G({rest}) {more}")
        require(abs(state["swing"] + 0.9) < 5e-3, str(state["swing"]))


def test_pairs_hold_half_of_the_short_rests() -> None:
    for rest in family.RESTS["pairs"]:
        waits = family.waits("pairs", rest)
        require(
            len(waits) == family.MANY and waits.count(family.LONG) == 4 and waits[::2][:3] == [rest] * 3, str(waits)
        )


def test_each_rest_is_played_as_named_and_the_last_wait_is_long() -> None:
    for circuit in family.design():
        kind, *parts = circuit.name.split("-")
        if kind not in family.RESTS or kind == "early":
            continue
        number, rest = parts[1:3]
        steps = [
            (s.operation.name, [circuit.find_bit(q).index for q in s.qubits], s.operation.params) for s in circuit.data
        ]
        played: list[int] = []
        for name, wires, params in steps:
            if name == "cz":
                played.append(0 if family.TARGET in wires else -1)
            elif name == "delay" and wires[0] == 0 and played and played[-1] >= 0:
                played[-1] += int(params[0])
        want = family.waits(kind, int(rest[1:]))
        require([p for p in played if p >= 0] == want and number == f"n{family.MANY}", f"{circuit.name}: {played}")


def test_a_circuit_and_the_one_taken_off_it_last_equally_long() -> None:
    spans: dict[tuple[str, str], set[int]] = {}
    for circuit in family.design():
        kind, *rest = circuit.name.split("-")
        if kind.removeprefix(family.STILL) not in family.RESTS:
            continue
        clock = [0] * family.WIRES
        for step in circuit.data:
            wires = [circuit.find_bit(q).index for q in step.qubits]
            if step.operation.name in ("barrier", "cz"):
                for w in wires:
                    clock[w] = max(clock[q] for q in wires)
            size = time_of(step, wires)
            for w in wires:
                clock[w] += int(size)
        spans.setdefault((kind.removeprefix(family.STILL), rest[2]), set()).add(clock[0])
    require(all(len(v) == 1 for v in spans.values()), str({k: v for k, v in spans.items() if len(v) > 1}))


def test_the_cz_with_the_target_follow_each_other_after_one_time_in_other() -> None:
    """Else a slow memory of their coupler would read as a phase of the qubit."""
    apart = set()
    for circuit in family.design():
        if not circuit.name.startswith("other-"):
            continue
        now, starts = 0, []
        for step in circuit.data:
            wires = [circuit.find_bit(q).index for q in step.qubits]
            if step.operation.name == "cz" and family.TARGET in wires:
                starts.append(now)
            if 0 in wires:
                now += time_of(step, wires)
        apart |= set(np.diff(starts).tolist())
    require(apart == {2 * family.LONG + family.LONGEST + family.CZ_DT}, str(apart))


def test_no_rest_is_shorter_than_the_machine_takes() -> None:
    require(all(not rest or rest >= 2 for rests in family.RESTS.values() for rest in rests), str(family.RESTS))


def test_the_lift_of_the_pulses_does_not_withhold_the_verdict_but_a_tilt_does() -> None:
    for fault, want in ((rule.Fault(lift=0.5), "slow curve"), (rule.Fault(tilt=0.3), "tips")):
        found = rule.site({name: family.SHOTS * law for name, law in rule.laws_of(fault).items()}, rule.LAYOUT)
        require(rule.verdict(found).startswith(want), rule.verdict(found))


@pytest.mark.parametrize(
    ("fault", "want"),
    (
        (rule.Fault(size=0.0), "not reproduced"),
        (rule.Fault(narrow=2, center=5), "moved to 5"),
    ),
)
def test_a_swing_that_is_gone_or_elsewhere_is_named_and_recorded(fault: rule.Fault, want: str) -> None:
    found = rule.site({name: family.SHOTS * law for name, law in rule.laws_of(fault).items()}, rule.LAYOUT)
    kept = json.loads(json.dumps(rule.written(found)))
    require(kept["verdict"] == want, kept["verdict"])
    require(len(kept["neighbor_in"]["0"]["gate"]) == len(family.SWEEP), "the record lacks a rest")


def test_a_mean_of_no_length_is_void_and_can_be_written() -> None:
    laws = {name: family.SHOTS * law for name, law in rule.laws_of(rule.Fault()).items()}
    for name in laws:
        if name.startswith("plain-b1-n7-t8-"):
            laws[name] = np.full(16, family.SHOTS / 16)
    found = rule.site(laws, rule.LAYOUT)
    kept = json.loads(json.dumps(rule.written(found)))
    require(kept["verdict"] == "void" and kept["neighbor_in"]["1"] is None, str(kept["verdict"]))


def test_only_the_sites_of_the_case_are_placed() -> None:
    sites = [list(layout) for layout in family.LAYOUTS]
    require(family.placed(sites[::-1]) == [3, 2, 1, 0], "the order of the sites")
    swapped = [[151, 150, 152, 138], *sites[1:]]
    require(family.placed(swapped) is None and family.placed(sites[1:]) is None, "another site was taken")


def test_a_start_of_no_length_is_void() -> None:
    laws = {name: family.SHOTS * law for name, law in rule.laws_of(rule.Fault()).items()}
    for name in laws:
        if name.startswith("start-b1-"):
            laws[name] = np.repeat([0.0, family.SHOTS / 8], 8)
    require(rule.verdict(rule.site(laws, rule.LAYOUT)) == "void", "a start without a length was read")


def test_a_subject_that_would_lose_its_state_is_not_sent() -> None:
    good = {"target:t1:138": 280e-6, "target:t2:151": 220e-6, "target:t1:151": 280e-6}
    for change, count in (
        ({}, 0),
        ({"target:t1:138": 120e-6}, 1),
        ({"target:t1:151": 100e-6}, 1),
        ({"target:t2:151": None}, 1),
    ):
        record = {"groups": [{"calibration_fingerprint": {**good, **change}}]}
        require(len(family.short_lived(record)) == count, str(change))


def test_a_collected_job_is_read_and_a_damaged_one_refused(tmp_path: Path) -> None:
    """The whole way from the files of a run, in the form of the last job."""
    last = ROOT / "results/live/2027-01-01T015934.681689Z"
    head, group = json.loads((last / "collect.json").read_text(encoding="utf-8"))
    once = {**next(iter(group["executed"].values())), "shots": family.SHOTS}
    order = (2, 0, 3, 1)
    laws = [rule.laws_of(rule.Fault(size=float(n == 0))) for n in order]
    measured = {c.name: [[round(float(p), 6) for p in law[c.name]] for law in laws] for c in family.design()}
    group |= {"group": family.FAMILY, "measured": measured, "executed": dict.fromkeys(measured, once)}
    members = [{"components": [{"member": c.name}]} for c in family.design()]
    replicas = [{"initial_layout": list(family.LAYOUTS[n])} for n in order]
    record = {"execution_pubs": members, "groups": [{"replicas": replicas}]}

    def read(record: dict[str, Any]) -> dict[str, Any]:
        (tmp_path / "collect.json").write_text(json.dumps([head, group]), encoding="utf-8")
        (tmp_path / "record.json").write_text(json.dumps(record), encoding="utf-8")
        return rule.analyze(tmp_path)

    found = read(record)
    require([s["center"] for s in found["sites"]] == [151, 53, 109, 67], "the order of the sites")
    require("dip in the gate, return in the gate" in found["verdict"], found["verdict"])
    with pytest.raises(ValueError, match="another order"):
        read({**record, "execution_pubs": members[::-1]})
    with pytest.raises(ValueError, match="placements"):
        read({**record, "groups": [{"replicas": replicas[:3]}]})


def test_only_the_exposure_of_the_case_is_sent() -> None:
    layouts = [list(layout) for layout in family.LAYOUTS]
    case = {
        "backends": ["ibm_kingston"],
        "max_replicas": 4,
        "shots": 1024,
        "rep_delay": 2e-5,
        "max_execution_seconds": 35,
        "max_total_execution_seconds": 35,
        "reserve_seconds": 60,
        "exclude_qubits": {"ibm_kingston": frozenset(range(156)) - set(sum(layouts, []))},
        "pin_layout": {"backend": "ibm_kingston", "qubits": layouts[0], "replicas": layouts},
        "dd": None,
        "twirl": None,
        "isolated_reference": False,
    }
    require(family.exposure_holds(argparse.Namespace(**case)), "the case is refused")
    swapped = {"backend": "ibm_kingston", "qubits": layouts[1], "replicas": layouts[1:] + layouts[:1]}
    for change in (
        {"shots": 2048},
        {"dd": "XX"},
        {"twirl": "all"},
        {"isolated_reference": True},
        {"rep_delay": 1e-4},
        {"max_replicas": 3},
        {"max_execution_seconds": 60},
        {"max_total_execution_seconds": 60},
        {"exclude_qubits": None},
        {"backends": ["ibm_fez"]},
        {"pin_layout": None},
        {"pin_layout": swapped},
        {"reserve_seconds": 0},
    ):
        require(not family.exposure_holds(argparse.Namespace(**{**case, **change})), str(change))


def test_all_that_one_turn_is_read_from_stands_in_a_row() -> None:
    names = [c.name for c in family.design()]
    for copy in family.PASSES:
        for kind, bit, rest in (
            ("plain", 0, 8),
            ("plain", 1, 310),
            ("other", 0, 0),
            ("other", 1, 8),
            ("early", 0, 310),
        ):
            both = ((kind, family.MANY), (family.STILL + kind, 0))
            sent = [
                names.index(family.sent_as(family.name_of(k, bit, n, rest, a), copy)) for k, n in both for a in "xy"
            ]
            require(max(sent) - min(sent) < 8, f"{kind} {bit} {rest}: {sent}")


def test_a_change_in_the_two_middle_passes_is_withheld() -> None:
    laws = {n: 1e6 * law for n, law in rule.laws_of(rule.Fault(inner=1.0)).items()}
    require(rule.verdict(rule.site(laws, rule.LAYOUT)) == "drifts", "a change that is even in time went unseen")
