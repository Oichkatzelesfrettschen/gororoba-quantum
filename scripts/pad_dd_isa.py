"""Retain the dynamical-decoupling-padded ISA circuits of a run as submitted-isa.qpy.

live_run.py turns dynamical decoupling on through the sampler options, and the runtime's executor pads each ISA circuit
with its DD pass before submission, so the circuits IBM received differ from the run's isa.qpy. This script applies the
same pass (qiskit_ibm_runtime.executor.dynamical_decoupling.generate_dd_pass_manager with the record's sequence and
skip_reset_qubits, as live_run.py sets them) to isa.qpy on the backend's Target, requires every padded circuit to equal
the submitted circuit at its position in each job's job.inputs, and only then writes submitted-isa.qpy exclusively.
scripts/compare_submitted_circuits.py compares a DD run against that file, so its offline check needs no Target.

A run whose record sets no dd is left unchanged. Needs the service and the account of the run (GOROROBA_IBM_ACCOUNT).

Usage: "$PYTHON" scripts/pad_dd_isa.py RUN
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

PADDED_ISA = "submitted-isa.qpy"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"pad_dd_isa: {message}")


def main() -> int:
    require(len(sys.argv) == 2, "usage: pad_dd_isa.py RUN")
    run = Path(sys.argv[1])
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))
    sequence = (record.get("policy") or {}).get("dd")
    if not sequence:
        print(f"pad_dd_isa: {run} uses no dynamical decoupling; nothing to retain")
        return 0
    output = run / PADDED_ISA
    require(not output.exists(), f"{output} exists; retained circuits are never rewritten")

    from qiskit import qpy
    from qiskit_ibm_runtime.executor.dynamical_decoupling import generate_dd_pass_manager
    from qiskit_ibm_runtime.options_models.dynamical_decoupling import DynamicalDecouplingOptions

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
    import ibm_account

    with (run / "isa.qpy").open("rb") as stream:
        isa = {circuit.name: circuit for circuit in qpy.load(stream)}
    service = ibm_account.open_service()
    jobs = (record.get("submission") or {}).get("jobs", [])
    require(bool(jobs), "record.json lists no submitted job")
    padded: dict[str, object] = {}
    for entry in jobs:
        backend = service.backend(entry.get("backend") or record["backends"][0]["name"])
        options = DynamicalDecouplingOptions(enable=True, sequence_type=sequence, skip_reset_qubits=True)
        manager = generate_dd_pass_manager(backend, options)
        items = [item.circuit for item in service.job(entry["job_id"]).inputs["quantum_program"].items]
        names = [pub["name"] for pub in entry["pubs"]]
        require(len(items) == len(names), f"{entry['job_id']}: {len(items)} submitted items for {len(names)} PUBs")
        for position, (name, item) in enumerate(zip(names, items, strict=True)):
            circuit = manager.run(isa[name])
            require(circuit == item, f"{entry['job_id']}: item {position} ({name}) differs from the padded ISA circuit")
            padded[name] = circuit
    with output.open("xb") as stream:
        qpy.dump([padded[name] for name in isa if name in padded], stream)
    print(f"pad_dd_isa: wrote {output} ({len(padded)} circuits, each equal to its submitted item)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
