"""Mutate the retained Kingston plan without touching its archive."""

import json
from pathlib import Path

import gram_transfer_check
import pytest

CASE = Path(__file__).resolve().parents[2] / "results/live/2026-12-12T184146.637291Z"


def test_plan() -> None:
    if not 8 < gram_transfer_check.verify(CASE, CASE, planning=True) < 9:
        raise AssertionError("unexpected Target duration")


@pytest.mark.parametrize(
    "fault", ["register", "reference", "oracle", "time", "missing", "state", "backend", "delay", "overlap"]
)
def test_invalid_plan(tmp_path: Path, fault: str) -> None:
    record = json.loads((CASE / "record.json").read_text())
    pubs = record["execution_pubs"]
    component = pubs[0]["components"][0]
    if fault == "register":
        component["registers_by_replica"].reverse()
    elif fault == "reference":
        component["reference"] = True
    elif fault == "oracle":
        record["compiled_ideal_validation"]["all_candidates_passed"] = False
    elif fault == "time":
        pubs[0]["target_gate_lower_bound_dt"] += 20000
    elif fault == "missing":
        pubs.pop()
    elif fault == "state":
        record["state"] = "submission_started"
    elif fault == "backend":
        record["submission"] = {"planned_backends": []}
    elif fault == "delay":
        record["execution_contract"]["backends"][0]["repetition_delay_seconds"] *= 2
    elif fault == "overlap":
        replicas = record["groups"][0]["replicas"]
        replicas[1]["physical_qubits"] = replicas[0]["physical_qubits"]
    (tmp_path / "record.json").write_text(json.dumps(record))
    with pytest.raises(ValueError):
        gram_transfer_check.verify(tmp_path, CASE, planning=True)


def test_prefix_case() -> None:
    case = CASE.parent / "2026-12-13T063559.299454Z"
    if not 8 < gram_transfer_check.verify(case, case, planning=True) < 9:
        raise AssertionError("unexpected prefix duration")


@pytest.mark.parametrize("fault", ["score", "site", "ceiling", "jobs"])
def test_malformed_reference(tmp_path: Path, fault: str) -> None:
    record = json.loads((CASE / "record.json").read_bytes())
    for name in ("case_meta.json", "CASE.md"):
        (tmp_path / name).write_bytes((CASE / name).read_bytes())
    rep = record["groups"][0]["replicas"][-1]
    if fault == "score":
        rep["score"] = float("nan")
    elif fault == "site":
        rep["physical_qubits"][0] = 10000
    elif fault == "ceiling":
        record["policy"]["max_execution_seconds"] = 3600
    else:
        record["budget_plan"]["jobs"] *= 2
    (tmp_path / "record.json").write_text(json.dumps(record))
    with pytest.raises(ValueError):
        gram_transfer_check.verify(tmp_path, tmp_path, planning=True)
