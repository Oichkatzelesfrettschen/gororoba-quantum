"""Exercise paired scheduling and executor chronology on bounded fixtures."""

# ruff: noqa: S101

from copy import deepcopy
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from kingston_matched_epochs import (
    CORRECTION,
    ECHO,
    EPOCHS,
    MIN_EPOCHS,
    PUBS_PER_EPOCH,
    SIGNED_WIDTH,
    Publication,
    angle_pair,
    check_probe,
    check_registers,
    corrections,
    manifest,
    paired_line,
    signed_windows,
    source_data,
    timed_epochs,
)
from qiskit import QuantumCircuit


def test_only_archived_target_cz_receives_correction() -> None:
    source = QuantumCircuit(60, 1, name="layout")
    source.cz(53, 59)
    for _ in range(41):
        source.cz(39, 53)
    source.measure(53, 0)
    control = corrections(source, 0.0)
    corrected = corrections(source, CORRECTION)
    assert control.data[0] == corrected.data[0]
    assert control.data[-1] == corrected.data[-1]
    for position in range(1, 83, 2):
        zero, offset = control.data[position], corrected.data[position]
        assert zero.operation.name == offset.operation.name == "rz"
        assert control.find_bit(zero.qubits[0]).index == corrected.find_bit(offset.qubits[0]).index == 53
        assert zero.operation.params == [0.0]
        assert offset.operation.params == [CORRECTION]
        assert control.data[position + 1] == corrected.data[position + 1]
    assert len(source.data) == 43
    with pytest.raises(ValueError, match="expected 41"):
        corrections(QuantumCircuit(60, name="wrong-layout"), CORRECTION)


@pytest.fixture
def design() -> dict[str, Any]:
    circuit = QuantumCircuit(1)
    pairs = [
        (
            Publication(family, str(i), "control", "source", circuit),
            Publication(family, str(i), "test", "source", circuit),
        )
        for family, count in (("echo", 37), ("angle", 25))
        for i in range(count)
    ]
    return manifest(pairs, [])


def test_every_pair_reverses_at_every_epoch(design: dict[str, Any]) -> None:
    first_arms: dict[tuple[str, str], str] = {}
    for epoch in range(EPOCHS):
        start = epoch * PUBS_PER_EPOCH
        pubs = design["pubs"][start : start + PUBS_PER_EPOCH]
        for first, second in zip(pubs[::2], pubs[1::2], strict=True):
            identity = (first["family"], first["pair"])
            assert identity == (second["family"], second["pair"])
            assert first["arm"] != second["arm"]
            if epoch:
                assert first["arm"] != first_arms[identity]
            first_arms[identity] = first["arm"]
    assert design["shots"] == 507_904


def launch_times(design: dict[str, Any]) -> list[dict[str, Any]]:
    first = datetime(2026, 1, 1, tzinfo=UTC)
    return [
        {
            "start": (first + timedelta(seconds=2 * epoch)).isoformat(),
            "stop": (first + timedelta(seconds=2 * epoch + 1)).isoformat(),
            "parts": [{"idx_item": row["pub_index"], "size": 1} for row in design["pubs"] if row["epoch"] == epoch],
        }
        for epoch in range(EPOCHS)
    ]


def test_time_eligibility_and_overlap(design: dict[str, Any]) -> None:
    chunks = launch_times(design)
    names = [row["pub_name"] for row in design["pubs"]]
    ready = timed_epochs(design, {"chunk_timing": chunks[::-1]}, names)
    assert ready["timing_status"] == "eligible"
    assert [row["epoch"] for row in ready["epochs"]] == list(range(EPOCHS))
    trend = paired_line(ready["epochs"], {index: index / 10 for index in range(EPOCHS)})
    assert trend["change_across_observed_span"] == pytest.approx(0.7)
    assert trend["slope_per_second"] == pytest.approx(0.05)

    chunks[1]["start"] = chunks[0]["start"]
    partly_overlapped = timed_epochs(design, {"chunk_timing": chunks}, names)
    assert partly_overlapped["timing_status"] == "eligible"
    assert len(partly_overlapped["epochs"]) == MIN_EPOCHS

    one = deepcopy(chunks[0])
    one["parts"] = [part for chunk in chunks for part in chunk["parts"]]
    assert timed_epochs(design, {"chunk_timing": [one]}, names)["timing_status"] == "insufficient_disjoint_epochs"
    assert timed_epochs(design, {"chunk_timing": [one]}, names)["epochs"] == []
    with pytest.raises(ValueError, match="runtime program order"):
        timed_epochs(design, {"chunk_timing": chunks}, names[::-1])


@pytest.mark.parametrize("mode", ["missing", "duplicate", "non_scalar", "naive_time"])
def test_reject_incomplete_or_ambiguous_membership(design: dict[str, Any], mode: str) -> None:
    chunks = launch_times(design)
    names = [row["pub_name"] for row in design["pubs"]]
    if mode == "missing":
        chunks[0]["parts"].pop()
    elif mode == "duplicate":
        chunks[1]["parts"].append(chunks[0]["parts"][0])
    elif mode == "non_scalar":
        chunks[0]["parts"][0]["size"] = 2
    else:
        chunks[0]["start"] = "2026-01-01T00:00:00"
    assert timed_epochs(design, {"chunk_timing": chunks}, names)["timing_status"] == "unresolved"


def test_reject_missing_template_with_full_pub_count(design: dict[str, Any]) -> None:
    chunks = launch_times(design)
    names = [row["pub_name"] for row in design["pubs"]]
    design["pubs"][-1]["template_id"] = design["pubs"][-2]["template_id"]
    with pytest.raises(ValueError, match="complete template set"):
        timed_epochs(design, {"chunk_timing": chunks}, names)


def test_archive_record_digest_precedes_path_binding(tmp_path: Path) -> None:
    run = tmp_path / "results/live" / ECHO
    run.mkdir(parents=True)
    (run / "record.json").write_text('{"submission": {"jobs": [{"job_id": "../../other"}]}}')
    with pytest.raises(ValueError, match="retained record digest differs"):
        source_data(tmp_path, ECHO)


def test_signed_clocks_require_sequential_full_jobs() -> None:
    circuit = QuantumCircuit(1)
    pairs = [
        (
            Publication(family, str(i), "a", "member", circuit),
            Publication(family, str(i), "b", "member", circuit),
        )
        for family, count in (("echo", 37), ("angle", 25), ("probe", 7))
        for i in range(count)
    ]
    plan = manifest(pairs, [], signed=True)
    assert plan["shots"] == 565248
    base = datetime(2026, 1, 1, tzinfo=UTC)
    jobs: list[dict[str, Any]] = []
    for i in range(EPOCHS):
        start = base + timedelta(seconds=10 * i)
        clocks = [(start + timedelta(seconds=n)).isoformat() for n in range(6)]
        jobs.append(
            {
                "job_id": f"{i:020d}",
                "epoch": i,
                "shots": 512,
                "rep_delay": 0.00002,
                "backend": "ibm_kingston",
                "calibration": base.isoformat(),
                "pub_names": [p["pub_name"] for p in plan["pubs"] if p["epoch"] == i],
                "metrics": {
                    "usage": {"status": "complete", "qpu_charge_time_seconds": 5},
                    "timestamps": {"created": clocks[0], "running": clocks[0], "finished": clocks[5]},
                },
                "executor": {
                    "chunk_timing": [
                        {
                            "start": clocks[2],
                            "stop": clocks[5],
                            "parts": [{"idx_item": j, "size": 1} for j in range(SIGNED_WIDTH)],
                        }
                    ]
                },
            }
        )
    for i in range(4):
        a, b = [[(p["family"], p["pair"]) for p in plan["pubs"] if p["epoch"] == e] for e in (i, 7 - i)]
        assert a == b
    for field, value in (("epoch", True), ("shots", 512.0), ("pub_index", 1), ("pub_name", "dup")):
        bad_plan = deepcopy(plan)
        bad_plan["pubs"][0][field] = value
        with pytest.raises(ValueError):
            signed_windows(bad_plan, jobs)
    bad_plan = deepcopy(plan)
    bad_plan["pubs"][0] = bad_plan["pubs"][1] | {"pub_index": 0}
    with pytest.raises(ValueError, match="repeated signed"):
        signed_windows(bad_plan, jobs)
    extra = deepcopy(jobs)
    extra[0]["executor"]["chunk_timing"] *= 2
    with pytest.raises(ValueError, match="one complete"):
        signed_windows(plan, extra)
    result = signed_windows(plan, jobs)
    assert (result["timing_status"], result["span_seconds"], result["charge_seconds"]) == ("structure_only", 70, 40)
    for field, bad in [
        ("job_id", " "),
        ("job_id", jobs[0]["job_id"]),
        ("epoch", True),
        ("shots", 512.0),
        ("rep_delay", 0.0),
        ("calibration", clocks[0]),
        ("pub_names", jobs[0]["pub_names"]),
    ]:
        with pytest.raises(ValueError):
            signed_windows(plan, [jobs[0], jobs[1] | {field: bad}, *jobs[2:]])
    for key, value in (
        ("status", "pending"),
        ("qpu_charge_time_seconds", 11),
        ("qpu_charge_time_seconds", True),
        ("qpu_charge_time_seconds", 0),
        ("qpu_charge_time_seconds", 1),
    ):
        broken = deepcopy(jobs)
        broken[0]["metrics"]["usage"][key] = value
        with pytest.raises(ValueError, match="charge"):
            signed_windows(plan, broken)
    for seconds in (0.000001, 1.42, 8):
        broken = deepcopy(jobs)
        stop = (base + timedelta(seconds=2 + seconds)).isoformat()
        broken[0]["executor"]["chunk_timing"][0]["stop"] = stop
        broken[0]["metrics"]["timestamps"]["finished"] = max(stop, jobs[0]["metrics"]["timestamps"]["finished"])
        with pytest.raises(ValueError, match="duration"):
            signed_windows(plan, broken)
    for key in ("metrics", "executor"):
        broken = deepcopy(jobs)
        broken[0][key], broken[1][key] = broken[1][key], broken[0][key]
        with pytest.raises(ValueError, match="clocks"):
            signed_windows(plan, broken)
    for seconds, pattern in ((7, "duration"), (90, "isolated"), (8000, "stale")):
        adjusted = deepcopy(jobs)
        for epoch, job in enumerate(adjusted):
            shift = timedelta(seconds=epoch * (seconds - 10) if seconds == 7 else seconds if epoch == 7 else 0)
            for obj in (job["metrics"]["timestamps"], job["executor"]["chunk_timing"][0]):
                for k, v in obj.items():
                    if k != "parts":
                        obj[k] = (datetime.fromisoformat(v) + shift).isoformat()
        with pytest.raises(ValueError, match=pattern):
            signed_windows(plan, adjusted)
    jobs[0]["executor"]["chunk_timing"][0]["parts"].pop()
    with pytest.raises(ValueError, match="omits"):
        signed_windows(plan, jobs)


def test_probe_and_replica_register_binding() -> None:
    from qiskit import ClassicalRegister, QuantumRegister

    from kernel_phase_correction import direct

    source = direct(1, 4, "y")
    q = QuantumCircuit(QuantumRegister(6), ClassicalRegister(6, "g0_r0_c"))
    q.compose(source, inplace=True)
    paths = [list(range(6))]
    item = Publication("probe", "b1-n4", "y", "direct-b1-n4-y", q)
    check_probe(q, paths, 1, 4, "y")
    check_registers(item, paths)
    with pytest.raises(ValueError, match="measurement"):
        check_registers(item, [[0, 2, 1, 3, 4, 5]])
    for j in (0, next(i for i, op in enumerate(q.data) if op.name == "rz" and op.params[0] < 0)):
        changed = q.copy()
        del changed.data[j]
        with pytest.raises(ValueError, match="partner"):
            check_probe(changed, paths, 1, 4, "y")
    body = QuantumCircuit(54)
    for _ in range(41):
        body.cz(53, 39)
    control, corrected = angle_pair(("a", "b", body))
    assert control.circuit == corrections(body, 0.0)
    assert corrected.circuit == corrections(body, CORRECTION)


def test_register_bit_order_cannot_alias_flat_bit_indices() -> None:
    from qiskit import ClassicalRegister
    from qiskit.circuit import Clbit

    bits = [Clbit() for _ in range(6)]
    circuit = QuantumCircuit(6)
    circuit.add_bits(bits)
    circuit.add_register(ClassicalRegister(name="g0_r0_c", bits=bits[::-1]))
    circuit.measure(range(6), bits)
    item = Publication("probe", "readout", "0", "read-0-c0", circuit)
    with pytest.raises(ValueError, match="register"):
        check_registers(item, [list(range(6))])
