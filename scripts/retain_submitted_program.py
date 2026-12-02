"""Retain the program IBM received for a run whose executor rewrote its ISA circuits: dynamical decoupling or twirling.

live_run.py turns dynamical decoupling (record policy dd) and Pauli twirling (policy twirl) on through the client-side
Sampler's options, and qiskit_ibm_runtime.executor_sampler.prepare.prepare then rewrites each ISA circuit before
submission: the DD pass pads idle windows, and twirling replaces the circuit with a parametrized template and a
samplomatic Samplex that draws the randomizations. The circuits the service holds therefore differ from isa.qpy.

For each job of such a run this script rebuilds the program with the same code path (live_run.configure_sampler with
the record's policy and shots, then prepare on the record's PUBs in order, on the backend's Target) and requires each
rebuilt item to equal the submitted item of job.inputs at its position: the same item kind, shape and samplex
arguments; the same circuit once parameters are matched by name (Parameter equality compares a per-object UUID, so two
builds of one template differ there alone); and an equal Samplex once the service copy is finalized (a deserialized
Samplex is unfinalized, and Samplex equality compares that flag). Only then does it write, exclusively:

- submitted-isa.qpy: the service's own circuits, in submission order, so their QPY digests equal those
  scripts/compare_submitted_circuits.py records from job.inputs;
- submitted-samplex.json.gz, for twirled jobs: each Samplex as samplomatic's samplex_to_json, keyed by its template;
- submitted-program.json: per job and position, the PUB, its template's name and QPY sha256, the item kind and the
  rebuild checks, with the two files' sha256 and the runtime versions.

samplex_to_json embeds each Samplex's circuits under Qiskit's process-local automatic names, so a second rebuild
reproduces equal Samplexes (11 of 11 on the retained twirled run) but not equal samplex bytes; the run's audit row
binds the bytes retained first, and a rerun validates them and skips.

compare_submitted_circuits.py compares such a run against submitted-isa.qpy through the manifest, so its offline check
needs no Target. A run whose record sets neither dd nor twirl is left unchanged. Needs the service and the account of
the run (GOROROBA_IBM_ACCOUNT).

Usage: "$PYTHON" scripts/retain_submitted_program.py RUN
"""

from __future__ import annotations

import gzip
import hashlib
import importlib.metadata
import io
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import ibm_account  # noqa: E402
from parallel import ordered_map  # noqa: E402

PROGRAM = "submitted-program.json"
TEMPLATES = "submitted-isa.qpy"
SAMPLEXES = "submitted-samplex.json.gz"
SCHEMA = "submitted-program-v1"
METHOD = (
    "live_run.configure_sampler(backend, 'static', twirl, dd, [], shots) then "
    "qiskit_ibm_runtime.executor_sampler.prepare.prepare(isa circuits in PUB order, sampler.options, None, "
    "add_tags=False, backend=backend); each item compared with job.inputs['quantum_program'].items"
)


class RetentionError(RuntimeError):
    """A refused retention; raised as an ordinary exception so it crosses parallel.py's process pool intact."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RetentionError(message)


def rewrites(record: dict[str, Any]) -> bool:
    """Whether the executor rewrote the run's ISA circuits before submission."""
    policy = record.get("policy") or {}
    return bool(policy.get("dd") or policy.get("twirl"))


def same_circuit(rebuilt: Any, submitted: Any) -> bool:
    """Circuit equality once each parameter is matched to the submitted parameter of the same name."""
    names = {parameter.name: parameter for parameter in submitted.parameters}
    if sorted(names) != sorted(parameter.name for parameter in rebuilt.parameters) or len(names) != len(
        submitted.parameters
    ):
        return False
    if names:
        rebuilt = rebuilt.assign_parameters({parameter: names[parameter.name] for parameter in rebuilt.parameters})
    return bool(rebuilt == submitted)


def same_arguments(rebuilt: Any, submitted: Any) -> bool:
    """Samplex argument equality by content: the same specifications, the same bound names and equal bound values.
    A TensorInterface's repr shows its specifications alone, so two different bound arrays print alike."""
    import numpy as np

    if list(rebuilt.specs) != list(submitted.specs) or sorted(rebuilt) != sorted(submitted):
        return False
    for name in rebuilt:
        left, right = rebuilt[name], submitted[name]
        if isinstance(left, np.ndarray) or isinstance(right, np.ndarray):
            if not (np.shape(left) == np.shape(right) and np.array_equal(left, right)):
                return False
        elif left != right:
            return False
    return True


REBUILD_CHECKS = {
    "CircuitItem": ["circuit", "kind"],
    "SamplexItem": ["circuit", "kind", "samplex", "samplex_arguments", "shape"],
}
"""The rebuild checks each item kind records; compare_submitted_circuits.py requires exactly these keys."""


def same_item(rebuilt: Any, submitted: Any) -> dict[str, bool]:
    """The rebuild checks of one item; every value must hold."""
    checks = {
        "kind": type(rebuilt).__name__ == type(submitted).__name__,
        "circuit": same_circuit(rebuilt.circuit, submitted.circuit),
    }
    if hasattr(submitted, "samplex"):
        samplex = submitted.samplex
        if not samplex._finalized:
            samplex.finalize()
        checks["shape"] = tuple(rebuilt.shape) == tuple(submitted.shape)
        checks["samplex_arguments"] = same_arguments(rebuilt.samplex_arguments, submitted.samplex_arguments)
        checks["samplex"] = bool(rebuilt.samplex == samplex)
    return checks


def check_item(task: tuple[str, int, str, Any, Any]) -> tuple[Any, str | None, dict[str, Any]]:
    """One submitted item against its rebuild: the service's template, its serialized Samplex and its manifest row."""
    job_id, position, name, built, item = task
    checks = same_item(built, item)
    require(sorted(checks) == REBUILD_CHECKS[type(item).__name__], f"{name}: rebuild checks {sorted(checks)}")
    where = f"{job_id}: item {position} ({name})"
    require(all(checks.values()), f"{where} differs from its rebuild: {checks}")
    samplex = None
    if hasattr(item, "samplex"):
        from samplomatic.serialization.samplex_serializer import samplex_to_json

        samplex = samplex_to_json(item.samplex)
    template = item.circuit
    row = {
        "pub": name,
        "kind": type(item).__name__,
        "template": template.name,
        "template_qpy_sha256": qpy_digest(template),
        "parameters": len(template.parameters),
        "rebuild_checks": checks,
    }
    return template, samplex, row


def qpy_digest(circuit: Any) -> str:
    from qiskit import qpy

    buffer = io.BytesIO()
    qpy.dump(circuit, buffer)
    return hashlib.sha256(buffer.getvalue()).hexdigest()


def main() -> int:
    require(len(sys.argv) == 2, "usage: retain_submitted_program.py RUN")
    run = Path(sys.argv[1])
    if not (run / "record.json").is_file():
        print(f"retain_submitted_program: {run} keeps no record.json; its retention names its own circuit files")
        return 0
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))
    if not rewrites(record):
        print(f"retain_submitted_program: {run} submitted its ISA circuits unchanged; nothing to retain")
        return 0
    present = [name for name in (TEMPLATES, SAMPLEXES, PROGRAM) if (run / name).exists()]
    if (run / PROGRAM).exists():
        # The manifest is written last, so its presence marks a finished retention: a rerun of retain_run.sh after a
        # later step failed validates the retained files and goes on.
        manifest = json.loads((run / PROGRAM).read_text(encoding="utf-8"))
        for entry in manifest["files"].values():
            digest = hashlib.sha256((run / entry["file"]).read_bytes()).hexdigest()
            require(digest == entry["sha256"], f"{run / entry['file']} differs from {PROGRAM}")
        print(f"retain_submitted_program: {run / PROGRAM} already retained; its files keep their digests")
        return 0
    require(not present, f"{run} holds {present} without {PROGRAM}: an interrupted retention; inspect and trash them")

    from qiskit import qpy
    from qiskit_ibm_runtime import QiskitRuntimeService
    from qiskit_ibm_runtime.executor_sampler.prepare import prepare

    import live_run

    policy = record["policy"]
    with (run / "isa.qpy").open("rb") as stream:
        isa = {circuit.name: circuit for circuit in qpy.load(stream)}
    service = ibm_account.open_service(QiskitRuntimeService)
    ibm_account.require_instance(
        ibm_account.recorded_instance(run), live_run._instance_hash(service), f"{run}: program rebuild"
    )
    jobs = (record.get("submission") or {}).get("jobs", [])
    require(bool(jobs), "record.json lists no submitted job")
    circuits: list[Any] = []
    samplexes: dict[str, str] = {}
    manifest_jobs = []
    for entry in jobs:
        names = [pub["name"] for pub in entry["pubs"]]
        backends = {pub["backend"] for pub in entry["pubs"]}
        kinds = {pub["kind"] for pub in entry["pubs"]}
        require(len(backends) == 1, f"{entry['job_id']}: PUBs name {sorted(backends)} backends")
        require(len(kinds) == 1, f"{entry['job_id']}: PUBs mix kinds {sorted(kinds)}")
        backend = service.backend(backends.pop())
        # configure_sampler applies DD and twirling to static jobs only, so the job's own kind selects the rewrite;
        # rep_delay and max_execution_time are execution options outside the QuantumProgram prepare() returns.
        # A nonuniform pub_shots allocation submits each shot tier as its own job; the record's shots is their maximum.
        shots = live_run._recorded_job_shots(record, entry)
        sampler = live_run.configure_sampler(
            backend, kinds.pop(), policy.get("twirl"), policy.get("dd"), [], shots=shots
        )
        rebuilt, _ = prepare([isa[name] for name in names], sampler.options, None, add_tags=False, backend=backend)
        submitted = service.job(entry["job_id"]).inputs["quantum_program"]
        require(rebuilt.shots == submitted.shots, f"{entry['job_id']}: shots {rebuilt.shots} != {submitted.shots}")
        require(len(rebuilt.items) == len(submitted.items) == len(names), f"{entry['job_id']}: item counts differ")
        # Each item's rebuild comparison, Samplex serialization and QPY digest is independent and CPU-bound.
        tasks = [
            (entry["job_id"], position, name, built, item)
            for position, (name, built, item) in enumerate(zip(names, rebuilt.items, submitted.items, strict=True))
        ]
        items = []
        for template, samplex, record_item in ordered_map(check_item, tasks, min_items=1):
            require(all(template.name != kept.name for kept in circuits), f"template name {template.name} repeats")
            circuits.append(template)
            if samplex is not None:
                samplexes[template.name] = samplex
            items.append(record_item)
        manifest_jobs.append({"job_id": entry["job_id"], "shots": submitted.shots, "items": items})

    with (run / TEMPLATES).open("xb") as stream:
        qpy.dump(circuits, stream)
    files = {"templates": {"file": TEMPLATES, "sha256": hashlib.sha256((run / TEMPLATES).read_bytes()).hexdigest()}}
    if samplexes:
        payload = json.dumps(samplexes, sort_keys=True).encode()
        with (run / SAMPLEXES).open("xb") as stream:
            stream.write(gzip.compress(payload, mtime=0))
        files["samplexes"] = {"file": SAMPLEXES, "sha256": hashlib.sha256((run / SAMPLEXES).read_bytes()).hexdigest()}
    manifest = {
        "schema": SCHEMA,
        "method": METHOD,
        "policy": {"dd": policy.get("dd"), "twirl": live_run.twirl_policy(policy.get("twirl"))},
        "runtime_versions": {
            name: importlib.metadata.version(name) for name in ("qiskit", "qiskit-ibm-runtime", "samplomatic")
        },
        "files": files,
        "jobs": manifest_jobs,
    }
    with (run / PROGRAM).open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"retain_submitted_program: wrote {run / PROGRAM} ({len(circuits)} items, each equal to its rebuild)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RetentionError as error:
        raise SystemExit(f"retain_submitted_program: {error}") from None
