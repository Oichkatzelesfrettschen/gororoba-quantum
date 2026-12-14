"""Test the admission boundary and both directions of the interval decision."""

import json
from pathlib import Path

import gram_retention_check as check
import gram_transfer_check
import pytest

import gram_retention
from gram_decoder import require

CASE = Path(__file__).resolve().parents[2] / "results/live/2026-12-14T042517.940281Z"


@pytest.mark.audit
def test_planning() -> None:
    seconds = gram_transfer_check._verify(CASE, CASE, standalone=False, retention=True, planning=True)
    require(0 < seconds * 1.36 <= 18, "model")


@pytest.mark.parametrize("fault", ["score", "ideal", "roster", "reference", "width", "register", "price"])
@pytest.mark.audit
def test_guard(tmp_path: Path, fault: str) -> None:
    record = json.loads((CASE / "record.json").read_bytes())
    group = record["groups"][0]
    if fault == "score":
        group["replicas"][0]["score"] = 0.79
    if fault == "ideal":
        group["members"][0]["ideal"] = [0] * 16
    if fault == "roster":
        record["execution_pubs"].pop()
    if fault == "reference":
        next(p["components"][0] for p in record["execution_pubs"] if p["components"][0]["reference"])["reference"] = (
            False
        )
    if fault == "width":
        group["replicas"].pop()
    if fault == "register":
        record["execution_pubs"][0]["components"][0]["registers_by_replica"].reverse()
    if fault == "price":
        record["budget_plan"]["combined_ceiling_seconds"] = 21
    (tmp_path / "record.json").write_text(json.dumps(record))
    with pytest.raises(ValueError):
        gram_transfer_check._verify(tmp_path, CASE, standalone=False, retention=True, planning=True)


def test_reverse_bound() -> None:
    for status, expected in (("void", "void"), ("unresolved", "refuted")):
        row = dict(signed={"x": -2}, nulls={"x": 0}, pairs={})
        out = gram_retention.interpret(dict(status=status, shots=20, sites=[row], delta_totals=[-3, 3]))
        require(out["status"] == expected and out["interaction_resolved"] == (expected != "void"), "status")


@pytest.mark.audit
def test_model_margin() -> None:
    record = json.loads((CASE / "record.json").read_bytes())
    check.screen(record)
    record["groups"][0]["members"][0]["replicas"][0]["noisy"] = [1 / 16] * 16
    with pytest.raises(ValueError, match="model margin"):
        check.screen(record)
    next(iter(record["groups"][0]["placed_qubit_calibration"].values()))["readout_error"] = 0.05
    with pytest.raises(ValueError, match="readout screen"):
        check.screen(record)


@pytest.mark.audit
def test_native_anchor() -> None:
    import io

    from qiskit import qpy

    import run_archive

    record = json.loads((CASE / "record.json").read_bytes())
    circuits = qpy.load(io.BytesIO(run_archive.read_archive(CASE)))
    gram_transfer_check.check_anchor(circuits, record)
    index = next(j for j, p in enumerate(record["execution_pubs"]) if p["components"][0]["reference"])
    circuits[index].x(record["groups"][0]["replicas"][0]["initial_layout"][0])
    with pytest.raises(ValueError, match="anchor payload"):
        gram_transfer_check.check_anchor(circuits, record)


@pytest.mark.audit
def test_unsigned_plan(tmp_path: Path) -> None:
    contract = json.loads((CASE / "case_meta.json").read_bytes())
    contract["approval_quote"] = None
    (tmp_path / "case_meta.json").write_text(json.dumps(contract))
    (tmp_path / "CASE.md").write_bytes((CASE / "CASE.md").read_bytes())
    (tmp_path / "record.json").write_bytes((CASE / "record.json").read_bytes())
    with pytest.raises(ValueError, match="missing approval"):
        gram_transfer_check._verify(CASE, tmp_path, standalone=False, retention=True, planning=False)


def test_anchor_projection() -> None:
    from qiskit import QuantumCircuit

    record = {
        "execution_pubs": [{"components": [{"member": key}]} for key in ("rot", "rot_isolated")],
        "groups": [{"replicas": [{"physical_qubits": [1, 2]}]}],
    }
    alone = QuantumCircuit(3, 2)
    alone.rz(0.5, 1)
    alone.cz(1, 2)
    alone.measure([1, 2], [0, 1])
    packed = alone.copy()
    packed.x(0)
    gram_transfer_check.check_anchor([packed, alone], record)
    changed = alone.copy()
    changed.x(1)
    with pytest.raises(ValueError, match="anchor payload"):
        gram_transfer_check.check_anchor([packed, changed], record)
    coupled = packed.copy()
    coupled.cz(0, 1)
    with pytest.raises(ValueError, match="coupled anchor"):
        gram_transfer_check.check_anchor([coupled, alone], record)
    with pytest.raises(ValueError, match="extra isolated operation"):
        gram_transfer_check.check_anchor([packed, packed], record)
