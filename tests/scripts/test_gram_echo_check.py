"""Challenge exposure matching, inference units and timing attribution."""

import io
import json
from pathlib import Path

import gram_echo_check as check
import numpy as np
import pytest
from qiskit import ClassicalRegister, QuantumCircuit, qpy

import gram_echo as design
import gram_echo_analysis as analysis
import run_archive
from gram_decoder import require

CASE = Path(__file__).resolve().parents[2] / "results/live/2026-12-14T232048.482721Z"


def test_mirror_and_perturbation() -> None:
    members = design.group().members
    labels = [(v, a, t) for m in members for v, _, a, t in [m.name.split("_", 3)]]
    require(labels == labels[::-1], "contrast or timing control")
    n = design.SHOTS
    hist = {m.name: np.rint(m.ideal * n).astype(np.int64) for m in members}
    report = analysis.analyze(hist)
    require(
        report["health"] == "pass" and all(x["total"] == 0 for x in report["phase"].values()),
        "contrast or timing control",
    )
    for j in range(16):
        for r in range(2):
            row = hist[f"joint_{r}_xx_{design.retention.preparation(j)}"]
            row[17 * j] -= 100
            row[(17 * j) ^ 5] += 100
    views = analysis.analyze(hist)["views"]
    result = views["joint"]["contrasts"]["xx_minus_idle"]
    require(result["rate"]["total"] == 3200 and result["asymmetry"]["total"] == 0, "contrast or timing control")
    require(result["permutation"] == dict(extreme=2, assignments=65536), "contrast or timing control")
    require(views["paired"]["contrasts"]["xx_minus_idle"]["rate"]["total"] == 0, "contrast or timing control")
    row[:] = 0
    row[0] = n
    require(analysis.analyze(hist)["health"] == "void", "contrast or timing control")
    row[0] += 1
    with pytest.raises(ValueError, match="counts"):
        analysis.analyze(hist)


def test_assignment_unit() -> None:
    require(analysis.randomization([1, -1] * 8)["extreme"] == 65536, "contrast or timing control")
    require(analysis.randomization([1] * 8 + [0] * 8)["extreme"] == 512, "contrast or timing control")
    with pytest.raises(ValueError, match="blocks"):
        analysis.randomization([1] * 32)


def test_timing() -> None:
    a, b, c = [f"2026-12-14T10:00:0{i}+00:00" for i in range(3)]
    rows = {k: dict(start=a, stop=b, window_unavailable_reason=None) for k in ("x", "y")}
    require(not analysis.timing(rows, list(rows))["disjoint_in_submission_order"], "contrast or timing control")
    rows["y"].update(start=b, stop=c)
    require(analysis.timing(rows, list(rows))["disjoint_in_submission_order"], "contrast or timing control")
    require(not analysis.timing(rows, ["y", "x"])["disjoint_in_submission_order"], "contrast or timing control")
    rows["y"].update(stop=b)
    with pytest.raises(ValueError, match="window"):
        analysis.timing(rows, list(rows))


def test_matched_duration() -> None:
    circuits = []
    pubs = []
    wires = design.LAYOUT[:4]
    for arm, ticks in (("base", 10), ("idle", 26), ("xx", 26)):
        c = QuantumCircuit(59, name=arm)
        c.add_register(ClassicalRegister(4, "g0_r0_c"))
        if arm == "idle":
            c.delay(16, 58, unit="dt")
        elif arm == "xx":
            c.x(58)
            c.barrier(58)
            c.x(58)
        c.barrier(*wires)
        c.barrier(*wires)
        c.measure(list(wires), range(4))
        circuits.append(c)
        pubs.append(
            dict(name=arm, target_gate_lower_bound_dt=ticks, components=[dict(member=f"target_0_{arm}_gram_readout_0")])
        )
    check.programs(circuits, pubs)
    pubs[1]["target_gate_lower_bound_dt"] = 25
    with pytest.raises(ValueError, match="matched duration"):
        check.programs(circuits, pubs)


@pytest.mark.audit
def test_timing_mutant() -> None:
    circuits = qpy.load(io.BytesIO(run_archive.read_archive(CASE, expected_sha256=run_archive.archive_sha256(CASE))))
    pubs = json.loads((CASE / "record.json").read_bytes())["execution_pubs"]
    check.programs(circuits, pubs)
    idle = next(i for i, c in enumerate(circuits) if c.data[0].operation.name == "delay")
    pubs[idle]["target_gate_lower_bound_dt"] += 1
    with pytest.raises(ValueError, match="matched duration"):
        check.programs(circuits, pubs)


def test_pre_send_options() -> None:
    execution = dict(scheduler_timing=True, init_qubits=True, rep_delay=0.00002, meas_type="classified")
    options = dict(
        default_shots=design.SHOTS,
        max_execution_time=190,
        execution=execution,
        dynamical_decoupling=dict(enable=False),
        twirling=dict(enable_gates=None, enable_measure=None),
    )
    job = dict(
        batch_index=1,
        batch_count=1,
        qpy_archive_sha256="abc",
        pubs=[],
        kind="static",
        backend="ibm_kingston",
        shots=design.SHOTS,
        options=options,
    )
    check.check_options(job, "abc", [])
    execution["init_qubits"] = False
    with pytest.raises(ValueError, match="job settings"):
        check.check_options(job, "abc", [])


def test_condition_on_omitted_arm() -> None:
    from itertools import permutations

    scores = (2, 5, 11)
    for x, y, omitted in permutations(design.ARMS):
        for slot in range(3):
            differences = [
                scores[p.index(x)] - scores[p.index(y)] for p in permutations(design.ARMS) if p[slot] == omitted
            ]
            require(len(differences) == 2 and sum(differences) == 0, "conditional sign orbit")


def test_partition_conditions_on_word_and_copy() -> None:
    n = design.SHOTS
    hist = {m.name: np.rint(m.ideal * n).astype(np.int64) for m in design.group().members}
    row = hist[f"joint_0_xx_{design.retention.preparation(15)}"]
    row[:] = 0
    for mask in (0, 4, 64, 69):
        row[255 ^ mask] = n // 4
    result = check.gram_echo_partition.partition(hist)["joint"]["xx"]
    require(result["centered_numerator"] == 0 and result["counts"][1][1][1] == n // 4, "conditional independence")
    row[255 ^ 4] -= 1
    row[255 ^ 64] -= 1
    row[255] += 1
    row[255 ^ 68] += 1
    result = check.gram_echo_partition.partition(hist)["joint"]["xx"]
    require(result["centered_numerator"] == n and result["data"] == n // 4, "fixed margins")
    row[255] += 1
    with pytest.raises(ValueError, match="control histogram"):
        check.gram_echo_partition.partition(hist)


def test_parity_prediction() -> None:
    prediction = check.gram_echo_partition.predict
    common = prediction([[[4, 4, 4]], [[4, 4, 4]]], 8)
    require(common["observed_errors"] == common["pair_sse"] == 0, "double flips preserve parity")
    require(common["product_excess_numerator"] == 64 and common["product_sse"] == [1024, 1024], "product bias")
    shifted = prediction([[[4, 4, 2]], [[4, 4, 0]]], 8)
    require(shifted["pair_sse"] == 1024 and shifted["product_sse"] == [1024, 0], "copy direction")
