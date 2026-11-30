"""A comparison successor reuses validated rows and retrieves only missing inputs."""

import copy
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import compare_submitted_circuits as comparison
import pytest


def fixture_rows(tmp_path, monkeypatch):
    from qiskit import QuantumCircuit, qpy

    circuit = QuantumCircuit(1, name="reference")
    circuit.x(0)
    path = tmp_path / "isa.qpy"
    with path.open("wb") as stream:
        qpy.dump([circuit], stream)
    jobs = [{"job_id": name, "run": f"results/live/{name}", "pub_count": 1} for name in ("seeded", "missing")]
    audit = tmp_path / "audit.json"
    audit.write_text(json.dumps({"jobs": jobs}))
    script = tmp_path / "scripts/compare_submitted_circuits.py"
    script.parent.mkdir()
    script.write_bytes(Path(comparison.__file__).read_bytes())
    repository = Path(comparison.__file__).resolve().parents[1]
    for name in comparison.DIRECT_DEPENDENCIES:
        destination = tmp_path / name
        destination.parent.mkdir(exist_ok=True)
        destination.write_bytes((repository / name).read_bytes())
    monkeypatch.setattr(comparison, "ROOT", tmp_path)
    monkeypatch.setattr(comparison, "AUDIT", audit)
    monkeypatch.setattr(comparison, "expected_order", lambda job: (path, ["reference"]))
    row = {
        "job_id": "seeded",
        "run": "results/live/seeded",
        "retained_file": "isa.qpy",
        "retained_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "order_source": "record.json submission.jobs[].pubs",
        "expected_pubs": ["reference"],
        "items": 1,
        "item_kinds": ["CircuitItem"],
        "positional_matches": 1,
        "submitted_qpy_sha256": [comparison.qpy_digest(circuit)],
    }
    seed = tmp_path / "seed.json"
    seed.write_text(json.dumps({"schema": comparison.SCHEMA, "jobs": [row]}))
    return seed, row, circuit


def test_existing_destination_refuses_before_service(tmp_path, monkeypatch) -> None:
    output = tmp_path / "comparison.json"
    output.write_text("retained")

    def forbidden(*args):
        raise RuntimeError("service construction must remain unreachable")

    monkeypatch.setattr(comparison.ibm_account, "open_service", forbidden)
    with pytest.raises(SystemExit, match="already exists"):
        comparison.write(output)
    if output.read_text() != "retained":
        raise RuntimeError("an occupied comparison path changed")


def test_successor_reuses_seed_and_binds_only_missing_reads(tmp_path, monkeypatch) -> None:
    from qiskit_ibm_runtime.quantum_program import CircuitItem

    seed, row, circuit = fixture_rows(tmp_path, monkeypatch)
    prior = seed.read_bytes()
    reads = []

    def job(job_id):
        reads.append(job_id)
        return SimpleNamespace(inputs={"quantum_program": SimpleNamespace(items=[CircuitItem(circuit)])})

    service = SimpleNamespace(job=job)
    monkeypatch.setattr(comparison.ibm_account, "open_service", lambda constructor: service)
    monkeypatch.setitem(sys.modules, "live_run", SimpleNamespace(_instance_hash=lambda service: "fixture"))
    output = tmp_path / "successor.json"
    comparison.write(output, seed)
    retained = json.loads(output.read_text())
    if reads != ["missing"] or retained["jobs"][0] != row or seed.read_bytes() != prior:
        raise RuntimeError("the successor must preserve its seed and retrieve only missing job inputs")
    comparison.check(output)
    retained["provenance"]["retrieved_job_ids"] = ["seeded"]
    output.write_text(json.dumps(retained))
    with pytest.raises(SystemExit, match="retrieved job identities"):
        comparison.check(output)


def test_bad_seed_stops_before_service(tmp_path, monkeypatch) -> None:
    seed, row, _ = fixture_rows(tmp_path, monkeypatch)
    row["submitted_qpy_sha256"] = ["0" * 64]
    seed.write_text(json.dumps({"schema": comparison.SCHEMA, "jobs": [row]}))

    def forbidden(*args):
        raise RuntimeError("a malformed seed must remain offline")

    monkeypatch.setattr(comparison.ibm_account, "open_service", forbidden)
    with pytest.raises(SystemExit, match="submitted items"):
        comparison.write(tmp_path / "successor.json", seed)


def test_publication_preserves_concurrently_occupied_path(tmp_path) -> None:
    output = tmp_path / "comparison.json"
    output.write_text("retained concurrent acquisition")
    with pytest.raises(FileExistsError):
        comparison._retain(output, {"jobs": []})
    if output.read_text() != "retained concurrent acquisition":
        raise RuntimeError("exclusive publication replaced concurrent retained bytes")


def test_pooled_validation_preserves_serial_results_and_first_failure(tmp_path, monkeypatch) -> None:
    _, row, _ = fixture_rows(tmp_path, monkeypatch)
    second = {**row, "job_id": "missing", "run": "results/live/missing"}
    rows = [row, second]
    audited = {job["job_id"]: job for job in comparison.audit_jobs()}
    for workers in ("1", "2"):
        monkeypatch.setenv("GOROROBA_WORKERS", workers)
        comparison._check_rows(rows, audited)
        broken = copy.deepcopy(rows)
        for entry in broken:
            entry["positional_matches"] = 0
        with pytest.raises(SystemExit, match="seeded: an item differs"):
            comparison._check_rows(broken, audited)


def test_offline_rebind_preserves_service_origin_and_checks_archived_collector(tmp_path, monkeypatch) -> None:
    from qiskit_ibm_runtime.quantum_program import CircuitItem

    seed, _, circuit = fixture_rows(tmp_path, monkeypatch)
    service = SimpleNamespace(
        job=lambda job_id: SimpleNamespace(inputs={"quantum_program": SimpleNamespace(items=[CircuitItem(circuit)])})
    )
    monkeypatch.setattr(comparison.ibm_account, "open_service", lambda constructor: service)
    monkeypatch.setitem(sys.modules, "live_run", SimpleNamespace(_instance_hash=lambda service: "fixture"))
    predecessor = tmp_path / "service-comparison.json"
    comparison.write(predecessor, seed)
    predecessor_bytes = predecessor.read_bytes()
    source = tmp_path / "scripts/compare_submitted_circuits.py"
    snapshot = tmp_path / "collector.txt"
    snapshot.write_bytes(source.read_bytes())
    source.write_text(source.read_text() + "\n# replaced fixture collector\n")

    def forbidden(*args):
        raise RuntimeError("offline validation must not open the service")

    monkeypatch.setattr(comparison.ibm_account, "open_service", forbidden)
    successor = tmp_path / "offline-comparison.json"
    comparison.rebind(successor, predecessor, snapshot)
    comparison.check(successor)
    old, new = json.loads(predecessor_bytes), json.loads(successor.read_text())
    if old["jobs"] != new["jobs"] or old["provenance"]["retrieved_utc"] != new["provenance"]["retrieved_utc"]:
        raise RuntimeError("offline validation must preserve real service rows and retrieval time")
    if predecessor.read_bytes() != predecessor_bytes:
        raise RuntimeError("offline validation changed its predecessor")
    retained = successor.read_bytes()
    new["provenance"]["sources_sha256"].pop("gororoba_quantum/parallel.py")
    successor.write_text(json.dumps(new))
    with pytest.raises(SystemExit, match="provenance source identities differ"):
        comparison.check(successor)
    successor.write_bytes(retained)
    dependency = tmp_path / "gororoba_quantum/parallel.py"
    dependency_bytes = dependency.read_bytes()
    dependency.write_text("changed repository dependency")
    with pytest.raises(SystemExit, match="provenance source changed"):
        comparison.check(successor)
    dependency.write_bytes(dependency_bytes)
    snapshot.write_text("wrong historical collector")
    with pytest.raises(SystemExit, match="provenance source changed"):
        comparison.check(successor)


def _service(circuit, reads):
    from qiskit_ibm_runtime.quantum_program import CircuitItem

    def job(job_id):
        reads.append(job_id)
        return SimpleNamespace(inputs={"quantum_program": SimpleNamespace(items=[CircuitItem(circuit)])})

    return SimpleNamespace(job=job)


def test_append_retrieves_only_jobs_without_a_row_and_keeps_existing_rows(tmp_path, monkeypatch) -> None:
    _, row, circuit = fixture_rows(tmp_path, monkeypatch)
    rows = comparison.default_rows()
    provenance = {
        "origin": "service",
        "retrieved_utc": "2026-10-28T00:00:00+00:00",
        "operation": "read existing job inputs; submissions and uploads excluded",
        "runtime_versions": comparison.runtime_versions(),
        "collector_sha256": "0" * 64,
    }
    comparison._retain(rows / "seeded.json", comparison._row_document(row, provenance))
    prior = (rows / "seeded.json").read_bytes()
    reads: list[str] = []
    monkeypatch.setattr(comparison.ibm_account, "open_service", lambda constructor: _service(circuit, reads))
    monkeypatch.setitem(sys.modules, "live_run", SimpleNamespace(_instance_hash=lambda service: "fixture"))
    comparison.append_rows(rows)
    if reads != ["missing"] or (rows / "seeded.json").read_bytes() != prior:
        raise RuntimeError("an append must read only the job without a row and keep every existing row's bytes")
    comparison.append_rows(rows)
    if reads != ["missing"]:
        raise RuntimeError("a complete ledger needs no service read")
    tampered = json.loads((rows / "missing.json").read_text())
    tampered["row"]["submitted_qpy_sha256"] = ["0" * 64]
    (rows / "missing.json").write_text(json.dumps(tampered))
    with pytest.raises(SystemExit, match="differ from the retained circuits"):
        comparison.check_rows(rows)


def test_split_retains_one_row_per_job_and_refuses_an_occupied_row(tmp_path, monkeypatch) -> None:
    _, row, _ = fixture_rows(tmp_path, monkeypatch)
    missing = copy.deepcopy(row) | {"job_id": "missing", "run": "results/live/missing"}
    source = tmp_path / "comparison.json"
    source.write_text(
        json.dumps(
            {
                "schema": comparison.SUCCESSOR_SCHEMA,
                "jobs": [row, missing],
                "provenance": {
                    "retrieved_utc": "2026-10-28T00:35:31+00:00",
                    "operation": "read existing job inputs; submissions and uploads excluded",
                    "runtime_versions": comparison.runtime_versions(),
                    "sources_sha256": {"scripts/compare_submitted_circuits.py": "1" * 64},
                },
            }
        )
    )
    rows = comparison.default_rows()
    comparison.split(source, rows)
    written = json.loads((rows / "missing.json").read_text())
    expected_origin = {"file": "comparison.json", "sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
    if written["row"] != missing or written["provenance"]["origin"] != expected_origin:
        raise RuntimeError("a split row must carry its comparison row and the comparison's identity")
    with pytest.raises(FileExistsError):
        comparison.split(source, rows)


def test_check_rows_refuses_a_ledger_of_another_qiskit_release(tmp_path, monkeypatch) -> None:
    fixture_rows(tmp_path, monkeypatch)
    other = tmp_path / comparison.ROWS / "qiskit-0.0.0"
    other.mkdir(parents=True)
    with pytest.raises(SystemExit, match="rows of another Qiskit release"):
        comparison.check_rows(other)


def rewritten_run(tmp_path, monkeypatch, *, policy, manifest: bool = True, kind: str = "SamplexItem"):
    """A twirled or DD run: isa.qpy names the PUB, the retained template carries the service's own name."""
    import gzip

    from qiskit import QuantumCircuit, qpy

    run = tmp_path / "results/live/rewritten"
    run.mkdir(parents=True)
    with (run / "isa.qpy").open("wb") as stream:
        qpy.dump([QuantumCircuit(1, name="pub_01")], stream)
    record = {
        "policy": policy,
        "shots": 1024,
        "submission": {"jobs": [{"job_id": "rjob", "pubs": [{"name": "pub_01"}]}]},
    }
    (run / "record.json").write_text(json.dumps(record))
    if manifest:
        template = QuantumCircuit(1, name="circuit-7")
        with (run / comparison.PROGRAM_TEMPLATES).open("wb") as stream:
            qpy.dump([template], stream)
        files = {"templates": {"file": comparison.PROGRAM_TEMPLATES}}
        if kind == "SamplexItem":
            (run / comparison.PROGRAM_SAMPLEXES).write_bytes(gzip.compress(json.dumps({"circuit-7": "{}"}).encode()))
            files["samplexes"] = {"file": comparison.PROGRAM_SAMPLEXES}
        for entry in files.values():
            entry["sha256"] = hashlib.sha256((run / entry["file"]).read_bytes()).hexdigest()
        item = {
            "pub": "pub_01",
            "kind": kind,
            "template": "circuit-7",
            "template_qpy_sha256": comparison.qpy_digest(template),
            "rebuild_checks": dict.fromkeys(comparison.REBUILD_CHECKS[kind], True),
        }
        shots = 1024 // 32 if kind == "SamplexItem" else 1024
        document = {
            "schema": "submitted-program-v1",
            "policy": {"dd": policy.get("dd"), "twirl": bool(policy.get("twirl"))},
            "files": files,
            "jobs": [{"job_id": "rjob", "shots": shots, "items": [item]}],
        }
        (run / comparison.PROGRAM_MANIFEST).write_text(json.dumps(document))
    monkeypatch.setattr(comparison, "ROOT", tmp_path)
    return run, {"job_id": "rjob", "run": "results/live/rewritten"}


def mutate_manifest(run, change) -> None:
    path = run / comparison.PROGRAM_MANIFEST
    document = json.loads(path.read_text())
    change(document)
    path.write_text(json.dumps(document))


def test_twirled_run_compares_against_the_retained_templates(tmp_path, monkeypatch) -> None:
    _, job = rewritten_run(tmp_path, monkeypatch, policy={"dd": "XX", "twirl": True})
    path, names = comparison.expected_order(job)
    if path.name != comparison.PROGRAM_TEMPLATES or names != ["circuit-7"]:
        raise AssertionError((path, names))
    if comparison.item_kinds(job) != ["SamplexItem"]:
        raise AssertionError(comparison.item_kinds(job))
    circuits = comparison.expected_circuits(path, names)
    if comparison.program_digests(job) != [comparison.qpy_digest(c) for c in circuits]:
        raise AssertionError("the manifest's template digests equal the retained templates'")


def test_dd_run_without_a_program_manifest_fails(tmp_path, monkeypatch) -> None:
    _, job = rewritten_run(tmp_path, monkeypatch, policy={"dd": "XX"}, manifest=False)
    with pytest.raises((SystemExit, ValueError), match="retains no"):
        comparison.expected_order(job)


def test_changed_template_file_fails(tmp_path, monkeypatch) -> None:
    run, job = rewritten_run(tmp_path, monkeypatch, policy={"twirl": True})
    (run / comparison.PROGRAM_TEMPLATES).write_bytes(b"changed")
    with pytest.raises((SystemExit, ValueError), match="changed"):
        comparison.expected_order(job)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d["jobs"][0]["items"][0].update(pub="pub_02"), "manifest PUBs differ"),
        (lambda d: d["jobs"][0]["items"][0]["rebuild_checks"].update(circuit=False), "failed its rebuild"),
        (lambda d: d["jobs"][0]["items"][0]["rebuild_checks"].pop("samplex"), "rebuild check keys"),
        (lambda d: d["jobs"][0]["items"][0]["rebuild_checks"].clear(), "rebuild check keys"),
        (lambda d: d["policy"].update(dd="XY4"), "policy differs"),
        (lambda d: d["jobs"][0].update(shots=1024), "shots differ"),
        (lambda d: d["files"]["samplexes"].update(file="../other.json.gz"), "samplex file"),
        (lambda d: d["jobs"][0]["items"][0].update(template="circuit-8"), "templates differ from the manifest"),
    ],
)
def test_mutated_manifest_fails(tmp_path, monkeypatch, change, message) -> None:
    run, job = rewritten_run(tmp_path, monkeypatch, policy={"twirl": True})
    mutate_manifest(run, change)
    with pytest.raises((SystemExit, ValueError, KeyError), match=message):
        comparison.expected_order(job)


def test_manifest_template_digest_that_differs_is_visible(tmp_path, monkeypatch) -> None:
    run, job = rewritten_run(tmp_path, monkeypatch, policy={"twirl": True})
    mutate_manifest(run, lambda d: d["jobs"][0]["items"][0].update(template_qpy_sha256="0" * 64))
    if comparison.program_digests(job) == [
        comparison.qpy_digest(c) for c in comparison.expected_circuits(*comparison.expected_order(job))
    ]:
        raise AssertionError("_check_job compares these digests; a changed one must differ")


def test_unrewritten_run_keeps_isa_and_circuit_items(tmp_path, monkeypatch) -> None:
    _, job = rewritten_run(tmp_path, monkeypatch, policy={}, manifest=False)
    path, names = comparison.expected_order(job)
    if path.name != "isa.qpy" or names != ["pub_01"] or comparison.item_kinds(job) != ["CircuitItem"]:
        raise AssertionError((path, names))


def test_randomization_count_matches_live_run() -> None:
    text = (Path(comparison.__file__).resolve().parents[1] / "gororoba_quantum/live_run.py").read_text()
    if f"TWIRLING_RANDOMIZATIONS = {comparison.TWIRLING_RANDOMIZATIONS}" not in text:
        raise AssertionError("the comparison's randomization count must equal live_run's")


def test_check_job_refuses_a_manifest_digest_that_differs(tmp_path, monkeypatch) -> None:
    run, job = rewritten_run(tmp_path, monkeypatch, policy={"twirl": True})
    path, names = comparison.expected_order(job)
    circuits = comparison.expected_circuits(path, names)
    digests = [comparison.qpy_digest(c) for c in circuits]
    row = {
        "job_id": "rjob",
        "run": job["run"],
        "retained_file": path.relative_to(tmp_path).as_posix(),
        "retained_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "order_source": "record.json submission.jobs[].pubs",
        "expected_pubs": names,
        "items": 1,
        "item_kinds": ["SamplexItem"],
        "positional_matches": 1,
        "submitted_qpy_sha256": digests,
    }
    task = (row, path, names, row["retained_file"], 1, ["SamplexItem"])
    comparison._check_job((*task, digests))
    with pytest.raises((SystemExit, ValueError), match="manifest template digests differ"):
        comparison._check_job((*task, ["0" * 64]))


def test_a_job_of_a_nonuniform_allocation_uses_its_own_shots(tmp_path, monkeypatch) -> None:
    run, job = rewritten_run(tmp_path, monkeypatch, policy={"twirl": True})
    record = json.loads((run / "record.json").read_text())
    record["shots"], record["submission"]["jobs"][0]["shots"] = 4096, 1024
    (run / "record.json").write_text(json.dumps(record))
    path, _ = comparison.expected_order(job)
    if path.name != comparison.PROGRAM_TEMPLATES:
        raise AssertionError("the job's own shots, not the record's maximum, set its program shots")
