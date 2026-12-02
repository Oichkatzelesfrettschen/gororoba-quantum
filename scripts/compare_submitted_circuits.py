"""Compare the circuits IBM received for every retained job, position by position, with the run's record.

Each retained run keeps its ISA circuits in isa.qpy, one circuit per PUB and
named by the PUB, and its record.json lists, per submitted job, the ordered
PUBs that job carried (``submission.jobs[].pubs``). The recovered wide-control
job keeps no record; its submitted-circuits.qpy holds the job's circuits in
submission order. The service returns a job's submitted program through
job.inputs: a QuantumProgram whose CircuitItem entries are the circuits the
executor ran, in order.

For every job of results/live/qpu-job-retention-audit.json this script
builds the expected ordered circuit list (isa.qpy circuits by the job's PUB
names, or the retained submission order) and records, per job, the expected
PUB names, the number of items the service returned, their item kinds, and
how many items equal the expected circuit at the same position under
QuantumCircuit equality (same DAG: gates, operands, parameters, global
phase).

``--write --out NEW --seed PREVIOUS`` needs the service and the account's
credential store. It validates and reuses the previous v3 rows, retrieves only
missing inputs, and publishes a new comparison exclusively after every row
checks. The successor binds the audit, seed, collector and replay versions;
existing comparison bytes remain immutable. ``--check --out NEW`` needs no network:
it requires the file to name exactly the audit's jobs and runs, every
retained circuit file to keep its recorded digest, each job's item count to
equal both its expected PUB list and the audit's pub_count, and the QPY
sha256 that --write recorded for every submitted item to equal the QPY
sha256 of the expected circuit at the same position, recomputed from the
retained file. A circuit the service returns and the equal archived circuit
serialize to identical QPY bytes, so the gate re-derives the comparison
rather than trusting a recorded count.

``--rebind PREVIOUS --collector-snapshot ARCHIVED_TEXT --out NEW`` validates a
retained v4 comparison offline. The v5 successor preserves its actual retrieval
time and rows while recording a distinct offline-validation time and source chain.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import io
import json
import os
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import ibm_account  # noqa: E402
from parallel import ordered_map  # noqa: E402

AUDIT = ROOT / "results/live/qpu-job-retention-audit.json"
OUT = ROOT / "docs/evidence/submitted_circuits/comparison.json"
SCHEMA = "submitted-circuit-comparison-v3"
SUCCESSOR_SCHEMA = "submitted-circuit-comparison-v4"
REBIND_SCHEMA = "submitted-circuit-comparison-v5"
# One immutable file per audited job under ROWS/qiskit-<release>/<job_id>.json: a retention appends one row, and the
# check re-derives every row from the retained circuits, so no file binds the audit's or this script's bytes.
ROWS = Path("docs/evidence/submitted_circuits/jobs")
ROW_SCHEMA = "submitted-circuit-row-v1"
ROW_PROVENANCE = {"origin", "retrieved_utc", "operation", "runtime_versions", "collector_sha256"}
DIRECT_DEPENDENCIES = (
    "gororoba_quantum/ibm_account.py",
    "gororoba_quantum/parallel.py",
    "gororoba_quantum/live_run.py",
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


PROGRAM_MANIFEST = "submitted-program.json"
PROGRAM_TEMPLATES = "submitted-isa.qpy"
"""A run with dynamical decoupling or twirling (record policy dd or twirl) submits circuits the executor rewrote from
isa.qpy; scripts/retain_submitted_program.py retains the service's circuits as PROGRAM_TEMPLATES, each checked equal to
its rebuild, and lists them per job in PROGRAM_MANIFEST with the digest of every file it wrote."""


REBUILD_CHECKS = {
    "CircuitItem": ["circuit", "kind"],
    "SamplexItem": ["circuit", "kind", "samplex", "samplex_arguments", "shape"],
}
PROGRAM_SAMPLEXES = "submitted-samplex.json.gz"
TWIRLING_RANDOMIZATIONS = 32
"""live_run.TWIRLING_RANDOMIZATIONS: a twirled job's program shots count one randomization."""


def submitted_program(run: Path, job_id: str) -> dict[str, Any] | None:
    """The manifest entry of one job of a run whose executor rewrote its circuits, None for an unrewritten run.

    The manifest's files must keep their digests, its policy must be the record's, every item must carry exactly the
    rebuild checks of its kind with each one true, the job's shots must give the record's shots, and the samplex file
    must hold exactly the templates of the job's SamplexItems. scripts/reconcile_qpu_inventory.py binds the manifest
    and both files in the run's audit row, so a coordinated rewrite of a file and its manifest digest changes the
    audit."""
    import gzip

    record = json.loads((run / "record.json").read_text(encoding="utf-8"))
    policy = record.get("policy") or {}
    manifest_path = run / PROGRAM_MANIFEST
    if not (policy.get("dd") or policy.get("twirl")):
        require(not manifest_path.exists(), f"{run}: an unrewritten run carries {PROGRAM_MANIFEST}")
        return None
    require(manifest_path.is_file(), f"{run}: a run with dd or twirl retains no {PROGRAM_MANIFEST}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(manifest.get("schema") == "submitted-program-v1", f"{manifest_path}: unknown schema")
    # live_run.twirl_policy: a twirl target ("gates", "measure") stays a string, and both targets read True.
    twirl = policy.get("twirl")
    expected_policy = {"dd": policy.get("dd"), "twirl": twirl if twirl in ("gates", "measure") else bool(twirl)}
    require(manifest.get("policy") == expected_policy, f"{manifest_path}: policy differs from the record")
    files = manifest["files"]
    require(files["templates"]["file"] == PROGRAM_TEMPLATES, f"{manifest_path}: templates file differs")
    require(
        files.get("samplexes", {}).get("file", PROGRAM_SAMPLEXES) == PROGRAM_SAMPLEXES, f"{manifest_path}: samplex file"
    )
    require(set(files) <= {"templates", "samplexes"}, f"{manifest_path}: unknown file entries")
    for entry in files.values():
        digest = hashlib.sha256((run / entry["file"]).read_bytes()).hexdigest()
        require(digest == entry["sha256"], f"{run / entry['file']} changed")
    samplex_templates: set[str] = set()
    for job in manifest["jobs"]:
        job_samplexes = {item["template"] for item in job["items"] if item["kind"] == "SamplexItem"}
        for item in job["items"]:
            require(
                sorted(item["rebuild_checks"]) == REBUILD_CHECKS[item["kind"]], f"{item['pub']}: rebuild check keys"
            )
            require(all(item["rebuild_checks"].values()), f"{manifest_path}: {item['pub']} failed its rebuild")
        per_randomization = TWIRLING_RANDOMIZATIONS if job_samplexes else 1
        # live_run._recorded_job_shots: a job of a nonuniform pub_shots allocation records its own shots.
        entries = [
            entry for entry in (record.get("submission") or {}).get("jobs", []) if entry.get("job_id") == job["job_id"]
        ]
        require(len(entries) == 1, f"{manifest_path}: {job['job_id']} is not one job of the record")
        recorded = entries[0].get("shots", record["shots"])
        require(job["shots"] * per_randomization == recorded, f"{manifest_path}: {job['job_id']} shots differ")
        samplex_templates |= job_samplexes
    require(("samplexes" in files) == bool(samplex_templates), f"{manifest_path}: samplex file mismatch")
    if samplex_templates:
        retained = json.loads(gzip.decompress((run / PROGRAM_SAMPLEXES).read_bytes()))
        require(set(retained) == samplex_templates, f"{run / PROGRAM_SAMPLEXES}: templates differ from the manifest")
    for job in manifest["jobs"]:
        if job["job_id"] == job_id:
            return dict(job)
    raise SystemExit(f"{job_id}: {manifest_path} lists no such job")


def program_digests(job: dict[str, Any]) -> list[str] | None:
    """The template QPY digests a rewritten job's manifest records, in submission order; None for an unrewritten job."""
    run = ROOT / job["run"]
    if not (run / "record.json").is_file():
        return None
    program = submitted_program(run, job["job_id"])
    return None if program is None else [item["template_qpy_sha256"] for item in program["items"]]


def item_kinds(job: dict[str, Any]) -> list[str]:
    """The item kinds a job's submitted program must hold: CircuitItem, or the kinds its program manifest lists."""
    run = ROOT / job["run"]
    if not (run / "record.json").is_file():
        return ["CircuitItem"]
    program = submitted_program(run, job["job_id"])
    return ["CircuitItem"] if program is None else sorted({item["kind"] for item in program["items"]})


def audit_jobs() -> list[dict[str, Any]]:
    return list(json.loads(AUDIT.read_text(encoding="utf-8"))["jobs"])


def expected_order(job: dict[str, Any]) -> tuple[Path, list[str] | None]:
    """The retained circuit file and, for a recorded run, the job's ordered PUB names."""
    run = ROOT / job["run"]
    record = run / "record.json"
    if (run / "isa.qpy").is_file() and record.is_file():
        submission = json.loads(record.read_text(encoding="utf-8")).get("submission") or {}
        for entry in submission.get("jobs", []):
            if entry.get("job_id") == job["job_id"]:
                names = [pub["name"] for pub in entry["pubs"]]
                program = submitted_program(run, job["job_id"])
                if program is None:
                    return run / "isa.qpy", names
                require([item["pub"] for item in program["items"]] == names, f"{job['job_id']}: manifest PUBs differ")
                return run / PROGRAM_TEMPLATES, [item["template"] for item in program["items"]]
        raise SystemExit(f"{job['job_id']}: record.json lists no such submitted job")
    path = run / "submitted-circuits.qpy"
    require(path.is_file(), f"{job['run']} retains no circuit file")
    return path, None


def qpy_digest(circuit: Any) -> str:
    """sha256 of a circuit's QPY serialization; equal service and archived circuits serialize identically."""
    from qiskit import qpy

    buffer = io.BytesIO()
    qpy.dump(circuit, buffer)
    return hashlib.sha256(buffer.getvalue()).hexdigest()


def expected_circuits(path: Path, names: list[str] | None) -> list[Any]:
    """The retained circuits a job's items must equal, in order: the file's own order, or the named PUBs."""
    from qiskit import qpy

    with path.open("rb") as stream:
        retained = list(qpy.load(stream))
    if names is None:
        return retained
    by_name = {circuit.name: circuit for circuit in retained}
    require(all(name in by_name for name in names), f"{path}: a PUB name is missing")
    return [by_name[name] for name in names]


def retrieve_row(service: Any, instance: str, job: dict[str, Any]) -> dict[str, Any]:
    """One audited job's comparison row: its submitted program read through job.inputs, compared in order with the
    retained circuits the job's record names."""
    path, names = expected_order(job)
    expected = expected_circuits(path, names)
    if names is None:
        names = [circuit.name for circuit in expected]
        source = "retained submission order"
    else:
        source = "record.json submission.jobs[].pubs"
    ibm_account.require_instance(
        ibm_account.recorded_instance(ROOT / job["run"]), instance, f"{job['job_id']}: submitted-circuit lookup"
    )
    items = service.job(job["job_id"]).inputs["quantum_program"].items
    circuits = [getattr(item, "circuit", None) for item in items]
    matched = sum(
        got is not None and index < len(expected) and got == expected[index] for index, got in enumerate(circuits)
    )
    return {
        "job_id": job["job_id"],
        "run": job["run"],
        "retained_file": path.relative_to(ROOT).as_posix(),
        "retained_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "order_source": source,
        "expected_pubs": names,
        "items": len(items),
        "item_kinds": sorted({type(item).__name__ for item in items}),
        "positional_matches": matched,
        "submitted_qpy_sha256": [qpy_digest(c) if c is not None else None for c in circuits],
    }


def write(output: Path = OUT, seed: Path | None = None) -> int:
    output = output.resolve()
    seed = seed.resolve() if seed is not None else None
    require(not output.exists(), "comparison output already exists; retain it and choose a new successor path")
    if seed is not None:
        seed.relative_to(ROOT)
    audited = audit_jobs()
    seeded: dict[str, dict[str, Any]] = {}
    if seed is not None:
        previous = json.loads(seed.read_text(encoding="utf-8"))
        require(previous.get("schema") == SCHEMA, "seed must be the retained v3 comparison")
        _check_rows(previous["jobs"], {job["job_id"]: job for job in audited}, complete=False)
        seeded = {row["job_id"]: row for row in previous["jobs"]}

    from qiskit_ibm_runtime import QiskitRuntimeService

    import live_run

    service = ibm_account.open_service(QiskitRuntimeService)
    rows = []
    retrieved = []
    for job in audited:
        if job["job_id"] in seeded:
            rows.append(seeded[job["job_id"]])
            continue
        rows.append(retrieve_row(service, live_run._instance_hash(service), job))
        retrieved.append(job["job_id"])
        print(json.dumps({k: v for k, v in rows[-1].items() if k != "expected_pubs"}), flush=True)
    _check_rows(rows, {job["job_id"]: job for job in audited})
    files = [AUDIT, ROOT / "scripts/compare_submitted_circuits.py"] + ([seed] if seed else [])
    document = {
        "schema": SUCCESSOR_SCHEMA,
        "jobs": rows,
        "provenance": {
            "retrieved_utc": datetime.now(UTC).isoformat(),
            "operation": "read existing job inputs; submissions and uploads excluded",
            "sources_sha256": {
                path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in files
            },
            "seed_file": seed.relative_to(ROOT).as_posix() if seed else None,
            "retrieved_job_ids": retrieved,
            "runtime_versions": {name: importlib.metadata.version(name) for name in ("qiskit", "qiskit-ibm-runtime")},
        },
    }
    _retain(output, document)
    return 0


def _retain(output: Path, document: dict[str, Any]) -> None:
    """Publish complete bytes exclusively, preserving every prior comparison."""
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(json.dumps(document, indent=1) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, output)
        directory = os.open(output.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _check_rows(rows: list[dict[str, Any]], audited: dict[str, Any], *, complete: bool = True) -> None:
    actual = {(row["job_id"], row["run"]) for row in rows}
    expected_identities = {(job_id, job["run"]) for job_id, job in audited.items()}
    require(actual == expected_identities if complete else actual <= expected_identities, "jobs differ")
    require(len(rows) == len(actual), "a job appears twice")
    tasks = []
    for row in rows:
        # The file and PUB order come from the audited job's record, not from
        # the receipt, so a changed record fails even when the receipt follows it.
        path, names = expected_order(audited[row["job_id"]])
        relative = path.relative_to(ROOT).as_posix()
        job = audited[row["job_id"]]
        tasks.append((row, path, names, relative, job["pub_count"], item_kinds(job), program_digests(job)))
    ordered_map(_check_job, tasks, min_items=1)


def _check_job(task: tuple[dict[str, Any], Path, list[str] | None, str, int, list[str], list[str] | None]) -> None:
    row, path, names, relative, pub_count, kinds, manifest_digests = task
    require(relative == row["retained_file"], f"{row['job_id']}: retained file differs")
    require(hashlib.sha256(path.read_bytes()).hexdigest() == row["retained_sha256"], f"{path} changed")
    circuits = expected_circuits(path, names)
    source = "retained submission order" if names is None else "record.json submission.jobs[].pubs"
    require(row["order_source"] == source, f"{row['job_id']}: order source differs from the record")
    require(row["expected_pubs"] == [c.name for c in circuits], f"{row['job_id']}: PUB order differs from the record")
    require(row["items"] == pub_count == len(row["expected_pubs"]), f"{row['job_id']}: item and PUB counts differ")
    expected = [qpy_digest(circuit) for circuit in circuits]
    require(len(row["submitted_qpy_sha256"]) == row["items"], f"{row['job_id']}: item digests are incomplete")
    mismatched = [
        k for k, (got, want) in enumerate(zip(row["submitted_qpy_sha256"], expected, strict=True)) if got != want
    ]
    require(not mismatched, f"{row['job_id']}: submitted items {mismatched} differ from the retained circuits")
    require(manifest_digests in (None, expected), f"{row['job_id']}: manifest template digests differ")
    require(row["positional_matches"] == row["items"], f"{row['job_id']}: an item differs from its circuit")
    require(row["item_kinds"] == kinds, f"{row['job_id']}: item kinds {row['item_kinds']}")


def rebind(output: Path, predecessor: Path, collector_snapshot: Path) -> int:
    """Revalidate real service rows offline and retain their historical retrieval identity."""
    output, predecessor, collector_snapshot = output.resolve(), predecessor.resolve(), collector_snapshot.resolve()
    require(not output.exists(), "comparison output already exists; choose a new successor path")
    predecessor_name = predecessor.relative_to(ROOT).as_posix()
    snapshot_name = collector_snapshot.relative_to(ROOT).as_posix()
    previous = json.loads(predecessor.read_text())
    require(previous.get("schema") == SUCCESSOR_SCHEMA, "offline rebind requires a v4 service comparison")
    check(predecessor, collector_snapshot=collector_snapshot)
    provenance = previous["provenance"]
    sources = dict(provenance["sources_sha256"])
    for name in ("scripts/compare_submitted_circuits.py", predecessor_name, snapshot_name, *DIRECT_DEPENDENCIES):
        sources[name] = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    document = {
        "schema": REBIND_SCHEMA,
        "jobs": previous["jobs"],
        "provenance": {
            **provenance,
            "sources_sha256": sources,
            "offline_rebind": {
                "operation": "offline validation and collector-source rebinding; provider reads excluded",
                "validated_utc": datetime.now(UTC).isoformat(),
                "predecessor_file": predecessor_name,
                "collector_snapshot_file": snapshot_name,
            },
        },
    }
    _retain(output, document)
    return 0


def check(output: Path = OUT, *, collector_snapshot: Path | None = None) -> int:
    data = json.loads(output.read_text(encoding="utf-8"))
    require(data.get("schema") in {SCHEMA, SUCCESSOR_SCHEMA, REBIND_SCHEMA}, "unexpected schema")
    rows = data["jobs"]
    _check_rows(rows, {job["job_id"]: job for job in audit_jobs()})
    if data["schema"] in {SUCCESSOR_SCHEMA, REBIND_SCHEMA}:
        provenance = data["provenance"]
        seed_name = provenance["seed_file"]
        required_sources = {AUDIT.relative_to(ROOT).as_posix(), "scripts/compare_submitted_circuits.py"}
        if seed_name is not None:
            require(isinstance(seed_name, str), "seed source path must be a string")
            (ROOT / seed_name).resolve().relative_to(ROOT)
            required_sources.add(seed_name)
        if data["schema"] == REBIND_SCHEMA:
            origin = provenance["offline_rebind"]
            required_sources.update((origin["predecessor_file"], origin["collector_snapshot_file"]))
            required_sources.update(DIRECT_DEPENDENCIES)
        require(set(provenance["sources_sha256"]) == required_sources, "provenance source identities differ")
        for name, digest in provenance["sources_sha256"].items():
            path = (
                collector_snapshot
                if collector_snapshot is not None and name == "scripts/compare_submitted_circuits.py"
                else ROOT / name
            )
            require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"{name}: provenance source changed")
        require(
            set(provenance["runtime_versions"]) == {"qiskit", "qiskit-ibm-runtime"},
            "provenance runtime identities differ",
        )
        for name, version in provenance["runtime_versions"].items():
            require(importlib.metadata.version(name) == version, f"{name}: replay runtime differs")
        previous = json.loads((ROOT / seed_name).read_text()) if seed_name else {"jobs": []}
        seeded = {row["job_id"]: row for row in previous["jobs"]}
        require(all(row == seeded[row["job_id"]] for row in rows if row["job_id"] in seeded), "seeded rows changed")
        missing = {row["job_id"] for row in rows} - seeded.keys()
        retrieved = provenance["retrieved_job_ids"]
        require(set(retrieved) == missing and len(retrieved) == len(missing), "retrieved job identities differ")
        if data["schema"] == REBIND_SCHEMA:
            predecessor = ROOT / origin["predecessor_file"]
            previous_data = json.loads(predecessor.read_text())
            require(previous_data.get("schema") == SUCCESSOR_SCHEMA, "offline predecessor must be a v4 comparison")
            check(predecessor, collector_snapshot=ROOT / origin["collector_snapshot_file"])
            require(rows == previous_data["jobs"], "offline successor changed the real service comparison rows")
            for key in ("retrieved_utc", "operation", "seed_file", "retrieved_job_ids", "runtime_versions"):
                require(
                    provenance[key] == previous_data["provenance"][key], f"offline successor changed retrieval {key}"
                )
    items = sum(row["items"] for row in rows)
    print(f"submitted circuits: {len(rows)} jobs, {items} items, each equal to its expected circuit in order")
    return 0


def runtime_versions() -> dict[str, str]:
    return {name: importlib.metadata.version(name) for name in ("qiskit", "qiskit-ibm-runtime")}


def default_rows() -> Path:
    """The row ledger of the running Qiskit: QPY bytes follow the Qiskit release, so each release keeps its own."""
    return ROOT / ROWS / f"qiskit-{runtime_versions()['qiskit']}"


def _row_document(row: dict[str, Any], provenance: dict[str, Any]) -> dict[str, Any]:
    return {"schema": ROW_SCHEMA, "row": row, "provenance": provenance}


def append_rows(directory: Path) -> int:
    """Retrieve and retain a row for each audited job the ledger lacks; existing rows keep their bytes."""
    directory = directory.resolve()
    require(directory == default_rows().resolve(), f"rows of this Qiskit go to {default_rows().relative_to(ROOT)}")
    audited = audit_jobs()
    present = {path.stem for path in directory.glob("*.json")}
    missing = [job for job in audited if job["job_id"] not in present]
    if missing:
        from qiskit_ibm_runtime import QiskitRuntimeService

        import live_run

        service = ibm_account.open_service(QiskitRuntimeService)
        instance = live_run._instance_hash(service)
        collector = hashlib.sha256((ROOT / "scripts/compare_submitted_circuits.py").read_bytes()).hexdigest()
        for job in missing:
            row = retrieve_row(service, instance, job)
            _check_rows([row], {job["job_id"]: job}, complete=False)
            provenance = {
                "origin": "service",
                "retrieved_utc": datetime.now(UTC).isoformat(),
                "operation": "read existing job inputs; submissions and uploads excluded",
                "runtime_versions": runtime_versions(),
                "collector_sha256": collector,
            }
            _retain(directory / f"{job['job_id']}.json", _row_document(row, provenance))
    print(f"submitted-circuit rows: {len(missing)} retrieved, {len(audited) - len(missing)} already retained")
    return check_rows(directory)


def split(comparison: Path, directory: Path) -> int:
    """Retain each row of a whole-audit comparison as its own row file, offline, after re-deriving every row."""
    comparison, directory = comparison.resolve(), directory.resolve()
    require(directory == default_rows().resolve(), f"rows of this Qiskit go to {default_rows().relative_to(ROOT)}")
    data = json.loads(comparison.read_text(encoding="utf-8"))
    require(data.get("schema") in {SUCCESSOR_SCHEMA, REBIND_SCHEMA}, "split reads a v4 or v5 comparison")
    provenance = data["provenance"]
    require(provenance["runtime_versions"] == runtime_versions(), "the comparison was retrieved under another runtime")
    _check_rows(data["jobs"], {job["job_id"]: job for job in audit_jobs()})
    origin = {
        "file": comparison.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(comparison.read_bytes()).hexdigest(),
    }
    for row in data["jobs"]:
        _retain(
            directory / f"{row['job_id']}.json",
            _row_document(
                row,
                {
                    "origin": origin,
                    "retrieved_utc": provenance["retrieved_utc"],
                    "operation": provenance["operation"],
                    "runtime_versions": provenance["runtime_versions"],
                    "collector_sha256": provenance["sources_sha256"]["scripts/compare_submitted_circuits.py"],
                },
            ),
        )
    return check_rows(directory)


def check_rows(directory: Path) -> int:
    """Offline: the ledger holds exactly one row per audited job, each retrieved under the running Qiskit, and every
    row's submitted digests equal the retained circuits' QPY digests recomputed now."""
    directory = directory.resolve()
    versions = runtime_versions()
    require(directory.name == f"qiskit-{versions['qiskit']}", f"{directory.name}: rows of another Qiskit release")
    rows = []
    for path in sorted(directory.glob("*.json")):
        document = json.loads(path.read_text(encoding="utf-8"))
        require(document.get("schema") == ROW_SCHEMA, f"{path.name}: unexpected schema")
        require(set(document) == {"schema", "row", "provenance"}, f"{path.name}: unexpected keys")
        require(document["row"]["job_id"] == path.stem, f"{path.name}: names another job")
        provenance = document["provenance"]
        require(set(provenance) == ROW_PROVENANCE, f"{path.name}: provenance keys differ")
        require(provenance["runtime_versions"]["qiskit"] == versions["qiskit"], f"{path.name}: another Qiskit")
        rows.append(document["row"])
    _check_rows(rows, {job["job_id"]: job for job in audit_jobs()})
    items = sum(row["items"] for row in rows)
    print(f"submitted circuits: {len(rows)} job rows, {items} items, each equal to its expected circuit in order")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--rebind", type=Path, help="revalidate a retained v4 comparison offline into a new successor")
    mode.add_argument("--append", action="store_true", help="retrieve a row for each audited job the ledger lacks")
    mode.add_argument("--check-rows", action="store_true", help="check the row ledger offline")
    mode.add_argument("--split", type=Path, help="retain each row of a v4 or v5 comparison as its own row file")
    parser.add_argument("--rows", type=Path, help="row ledger directory; default: this Qiskit release's")
    parser.add_argument("--collector-snapshot", type=Path, help="exact historical collector text; required by --rebind")
    parser.add_argument(
        "--out", type=Path, default=OUT, help="comparison to retain or check; existing bytes are immutable"
    )
    parser.add_argument(
        "--seed", type=Path, help="validated v3 comparison whose job rows are reused without service reads"
    )
    args = parser.parse_args()
    rows = args.rows or default_rows()
    if args.append:
        return append_rows(rows)
    if args.check_rows:
        return check_rows(rows)
    if args.split is not None:
        return split(args.split, rows)
    if args.rows is not None:
        parser.error("--rows requires --append, --check-rows or --split")
    if args.rebind is not None:
        if args.collector_snapshot is None or args.seed is not None:
            parser.error("--rebind requires --collector-snapshot and excludes --seed")
        return rebind(args.out, args.rebind, args.collector_snapshot)
    if args.collector_snapshot is not None:
        parser.error("--collector-snapshot requires --rebind")
    if args.seed is not None and not args.write:
        parser.error("--seed requires --write")
    return write(args.out, args.seed) if args.write else check(args.out)


if __name__ == "__main__":
    sys.exit(main())
