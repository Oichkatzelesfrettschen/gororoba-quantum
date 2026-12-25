"""Hermetic, bounded-fixture contracts and regressions for scripts/a5_qpu_granular_audit.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import a5_qpu_granular_audit as audit
import pytest


def test_provider_scoped_job_id_rejects_cross_provider_collision(tmp_path: Path) -> None:
    """An IQM job sharing the exact job_id of a linked IBM job must remain unlinked."""
    audit._build_synthetic_fixture(tmp_path)
    res = audit.build_result(tmp_path)
    audit.validate(res)

    tiers = res["provenance_join"]["join_tiers_by_provider"]
    if tiers["ibm"].get("joined_claim_and_key") != 1:
        raise AssertionError(f"linked IBM job did not join: {tiers}")
    if tiers["iqm"].get("unlinked_retained") != 1:
        raise AssertionError(f"unrelated IQM job falsely joined via cross-provider job_id collision: {tiers}")


def test_path_component_matching_rejects_prefix_and_parent_traversal(tmp_path: Path) -> None:
    """Evidence for run-123 must link run-123 only; reject raw prefixes and '..' traversal."""
    if audit.path_matches_run_dir(
        "results/quantum_inspire/runs/run-123/results.json", "results/quantum_inspire/runs/run-12"
    ):
        raise AssertionError("path_matches_run_dir matched run-123 under run-12")
    if audit.path_matches_run_dir(
        "results/quantum_inspire/runs/run-12/../run-123/results.json", "results/quantum_inspire/runs/run-12"
    ):
        raise AssertionError("path_matches_run_dir accepted '..' traversal")
    if not audit.path_matches_run_dir(
        "results/quantum_inspire/runs/./run-12//results.json", "results/quantum_inspire/runs/run-12"
    ):
        raise AssertionError("path_matches_run_dir failed normalized exact child match for run-12")

    audit._build_synthetic_fixture(tmp_path)
    res = audit.build_result(tmp_path)
    qi_tiers = res["provenance_join"]["join_tiers_by_provider"]["quantum_inspire"]
    if qi_tiers.get("joined_evidence_or_claim") != 1 or qi_tiers.get("unlinked_retained") != 1:
        raise AssertionError(f"run-12 falsely linked to run-123 evidence: {qi_tiers}")
    unlinked_ids = {u["job_id"] for u in res["provenance_join"]["unlinked_retained_jobs"]}
    if "99912" not in unlinked_ids or "999123" in unlinked_ids:
        raise AssertionError(f"unexpected unlinked QI job IDs: {unlinked_ids}")


def test_timing_gate_rejects_invalid_timestamps_and_placeholder_cadence(tmp_path: Path) -> None:
    """Acquisition metadata, non-monotonic/negative/naive timestamps, and placeholder cadence stay exploratory."""
    cases = {
        "bare_bitstrings": ["0101", "1010"],
        "runtime_ms": [{"bits": "0101", "runtime_ms": 12.5}, {"bits": "1010", "runtime_ms": 13.0}],
        "null_timestamp": [{"bits": "0101", "timestamp_ns": None}, {"bits": "1010", "timestamp_ns": None}],
        "constant_timestamp": [{"bits": "0101", "timestamp_ns": 1000}, {"bits": "1010", "timestamp_ns": 1000}],
        "decreasing_timestamp": [{"bits": "0101", "timestamp_ns": 5000}, {"bits": "1010", "timestamp_ns": 1000}],
        "negative_epoch": [{"bits": "0101", "timestamp_s": -20.0}, {"bits": "1010", "timestamp_s": -10.0}],
        "date_only_iso": [{"bits": "0101", "timestamp": "2026-11-10"}, {"bits": "1010", "timestamp": "2026-11-11"}],
        "naive_iso": [
            {"bits": "0101", "timestamp": "2026-11-10T00:00:01"},
            {"bits": "1010", "timestamp": "2026-11-10T00:00:02"},
        ],
        "file_level_timestamp": {"timestamp": "2026-11-10T00:00:00Z", "runtime_ms": 12.5, "shots": ["0101", "1010"]},
        "orphan_parallel_array": {"shot_timestamps_ns": [1000, 2000]},
        "cadence_without_provenance": {"shot_period_s": 4e-4, "shots": ["0101", "1010"]},
        "cadence_placeholder": {"shot_period_s": 0.02, "cadence_source": "guess", "shots": ["0101", "1010"]},
        "cadence_single_shot": {
            "shot_period_s": 4e-4,
            "cadence_source": "calibrated_hardware_clock",
            "shots": ["0101"],
        },
    }
    for name, payload in cases.items():
        case_dir = tmp_path / name
        audit._build_synthetic_fixture(case_dir, raw_payload=payload)
        gate = audit.build_result(case_dir)["tuna17_timing_gate"]
        if gate["files_with_validated_per_shot_timing"] != 0 or gate["files_with_verified_cadence"] != 0:
            raise AssertionError(f"false positive timing/cadence on {name}: {gate}")
        if gate["frequency_50hz_status"] != "exploratory_no_validated_per_shot_timing_or_cadence":
            raise AssertionError(f"50 Hz gate did not stay exploratory on {name}: {gate}")


def test_timing_gate_accepts_validated_per_shot_timing_and_provenanced_cadence(tmp_path: Path) -> None:
    """Monotonic UTC/non-negative per-shot timestamps or provenanced cadence pass the timing gate."""
    per_shot_dir = tmp_path / "valid_per_shot"
    audit._build_synthetic_fixture(
        per_shot_dir,
        raw_payload=[
            {"bits": "0101", "timestamp": "2026-11-10T00:00:01Z"},
            {"bits": "1010", "timestamp": "2026-11-10T00:00:02Z"},
        ],
    )
    g1 = audit.build_result(per_shot_dir)["tuna17_timing_gate"]
    if g1["files_with_validated_per_shot_timing"] != 1:
        raise AssertionError(f"valid UTC per-shot timestamps rejected: {g1}")

    cadence_dir = tmp_path / "valid_cadence"
    audit._build_synthetic_fixture(
        cadence_dir,
        raw_payload={
            "shots": ["0101", "1010"],
            "metadata": {"shot_period_s": 4e-4, "cadence_source": "calibrated_hardware_clock"},
        },
    )
    g2 = audit.build_result(cadence_dir)["tuna17_timing_gate"]
    if g2["files_with_verified_cadence"] != 1:
        raise AssertionError(f"nested provenanced cadence rejected: {g2}")


def test_ibm_shared_isa_qpy_input_hash_does_not_falsely_link(tmp_path: Path) -> None:
    """Two IBM jobs sharing an isa.qpy compiled input digest must not link the unclaimed job."""
    audit._build_synthetic_fixture(tmp_path)
    shared_isa_sha = "d" * 64
    audit_p = tmp_path / "results/live/qpu-job-retention-audit.json"
    data = json.loads(audit_p.read_text(encoding="utf-8"))
    data["jobs"][0]["source_files"]["results/live/2026-11-30T000000Z/isa.qpy"] = shared_isa_sha
    data["jobs"].append(
        {
            "job_id": "ibm_unclaimed_02",
            "backend": "ibm_kingston",
            "status": "DONE",
            "created_at": "2026-11-30T02:00:00Z",
            "run": "2026-11-30T020000Z",
            "source_files": {"results/live/2026-11-30T020000Z/isa.qpy": shared_isa_sha},
        }
    )
    audit_p.write_text(json.dumps(data), encoding="utf-8")

    ev_p = tmp_path / "docs/evidence/ev_scoped.json"
    ev_obj = json.loads(ev_p.read_text(encoding="utf-8"))
    ev_obj["submitted_isa_qpy_sha256"] = shared_isa_sha
    ev_p.write_text(json.dumps(ev_obj), encoding="utf-8")

    res = audit.build_result(tmp_path)
    audit.validate(res)
    ibm_tiers = res["provenance_join"]["join_tiers_by_provider"]["ibm"]
    if ibm_tiers.get("joined_claim_and_key") != 1 or ibm_tiers.get("unlinked_retained") != 1:
        raise AssertionError(f"unclaimed IBM job falsely linked via isa.qpy input digest: {ibm_tiers}")


def test_kaggle_empty_sha_boilerplate_and_census_dump_do_not_falsely_link(tmp_path: Path) -> None:
    """Empty-file SHA-256, worker stderr/stdout/pip logs, and census dumps must not link Kaggle runs."""
    audit._build_synthetic_fixture(tmp_path)
    kg_dir = tmp_path / "results/kaggle/2026-11-10T000000Z-demo-kernel"
    kg_dir.mkdir(parents=True)
    (kg_dir / "submission.json").write_text(
        json.dumps({"kernel": "demo-kernel", "machine_shape": "cpu", "pushed_utc": "2026-11-10T00:00:00Z"}),
        encoding="utf-8",
    )
    stderr_sha = "e" * 64
    (kg_dir / "collect.json").write_text(
        json.dumps(
            {
                "state": "COMPLETE",
                "files": {
                    "output/stderr.txt": audit.EMPTY_SHA256,
                    "output/stdout.txt": stderr_sha,
                    "output/pip.txt": audit.EMPTY_SHA256,
                },
            }
        ),
        encoding="utf-8",
    )
    # Put EMPTY_SHA256 and stderr_sha into an unrelated evidence file, plus a schema-excluded census dump.
    ev_p = tmp_path / "docs/evidence/ev_scoped.json"
    ev_obj = json.loads(ev_p.read_text(encoding="utf-8"))
    ev_obj["empty_digest"] = audit.EMPTY_SHA256
    ev_obj["worker_stdout_digest"] = stderr_sha
    ev_p.write_text(json.dumps(ev_obj), encoding="utf-8")

    census_dir = tmp_path / "docs/evidence/custom-census"
    census_dir.mkdir(parents=True)
    (census_dir / "census.json").write_text(
        json.dumps(
            {
                "schema": "simulator-counter-census-v1",
                "runs": ["results/kaggle/2026-11-10T000000Z-demo-kernel"],
            }
        ),
        encoding="utf-8",
    )

    res = audit.build_result(tmp_path)
    audit.validate(res)
    kg_tiers = res["provenance_join"]["join_tiers_by_provider"]["kaggle"]
    if kg_tiers.get("unlinked_retained") != 1:
        raise AssertionError(f"Kaggle run falsely linked via empty/boilerplate hash or census dump: {kg_tiers}")
    if "docs/evidence/custom-census/census.json" not in res["provenance_join"]["evidence_excluded_by_schema"]:
        raise AssertionError("simulator-counter-census-v1 dump was not excluded by schema")


def test_corrupt_json_and_a5_242_mutation_fail_validation(tmp_path: Path) -> None:
    """Corrupt provider/evidence/raw JSON and mutated A5-242 status must fail validate() loudly."""
    d_a5 = tmp_path / "mutated_a5_242"
    audit._build_synthetic_fixture(d_a5)
    ledger_p = d_a5 / "docs/evidence/a5-exceptional-fibers/ledger.tsv"
    ledger_p.write_text(ledger_p.read_text(encoding="utf-8").replace("\tboundary\t", "\tproved\t"), encoding="utf-8")
    with pytest.raises(RuntimeError, match="A5-242 ledger status must stay boundary"):
        audit.validate(audit.build_result(d_a5))

    d_resolved = tmp_path / "changed_resolved"
    audit._build_synthetic_fixture(d_resolved)
    before = audit.build_result(d_resolved)
    with (d_resolved / audit.A5_LEDGER_FILES[1]).open("a", encoding="utf-8") as handle:
        handle.write("A5-998\tmethod\tN-\tany\tclaim\tproved\tbasis\t-\tf\t\t2026-11-12\n")
    if audit.build_result(d_resolved)["a5_ledger"] == before["a5_ledger"]:
        raise AssertionError("a row added to the resolved ledger file leaves the audit unchanged")

    d_corrupt_ev = tmp_path / "corrupt_ev"
    audit._build_synthetic_fixture(d_corrupt_ev)
    (d_corrupt_ev / "docs/evidence/broken.json").write_text("{not valid json", encoding="utf-8")
    with pytest.raises(RuntimeError, match="evidence JSON parse errors"):
        audit.validate(audit.build_result(d_corrupt_ev))

    d_corrupt_raw = tmp_path / "corrupt_raw"
    audit._build_synthetic_fixture(d_corrupt_raw)
    (d_corrupt_raw / "results/quantum_inspire/runs/run-12/raw/c0.cq.json").write_text("{broken", encoding="utf-8")
    with pytest.raises(RuntimeError, match="Tuna-17 raw JSON parse errors"):
        audit.validate(audit.build_result(d_corrupt_raw))

    d_corrupt_prov = tmp_path / "corrupt_prov"
    audit._build_synthetic_fixture(d_corrupt_prov)
    (d_corrupt_prov / "results/iqm/runs/iqm-run-1/submission.json").write_text("{broken", encoding="utf-8")
    with pytest.raises(RuntimeError, match="provider JSON parse errors"):
        audit.validate(audit.build_result(d_corrupt_prov))


def test_reused_qi_input_hashes_ledger_int_guard_and_statuses(tmp_path: Path) -> None:
    """Reused QI input hashes and coincidental ledger integers do not link; per-job statuses parse accurately."""
    audit._build_synthetic_fixture(tmp_path)
    shared_case_sha = "b" * 64
    shared_circuit_sha = "c" * 64
    for run_name, job_num in (("run-12", 9991234), ("run-123", 9991235)):
        sub_p = tmp_path / f"results/quantum_inspire/runs/{run_name}/submission.json"
        sub_p.write_text(
            json.dumps(
                {
                    "backend": "tuna_17",
                    "submitted_utc": "2026-11-11T00:00:00Z",
                    "cases_sha256": shared_case_sha,
                    "jobs": [{"job": job_num, "sha256": shared_circuit_sha}],
                }
            ),
            encoding="utf-8",
        )
    # Add QI results.json marking job 9991234 as failed.
    (tmp_path / "results/quantum_inspire/runs/run-12/results.json").write_text(
        json.dumps({"jobs": [{"job": {"id": 9991234, "status": "failed"}}]}),
        encoding="utf-8",
    )
    # Put coincidental 7-digit count 9991234 (without 'job' keyword) into a tuna_17 ledger row.
    ledger_p = tmp_path / "docs/evidence/a5-exceptional-fibers/ledger.tsv"
    ledger_p.write_text(
        ledger_p.read_text(encoding="utf-8")
        + "A5-999\tmethod\tN-\t-\tTuna_17 shot total 9991234 shots\tsurvives\ttuna_17\t-\tf\t\t2026-11-12\n",
        encoding="utf-8",
    )
    ev_p = tmp_path / "docs/evidence/ev_scoped.json"
    ev_obj = json.loads(ev_p.read_text(encoding="utf-8"))
    ev_obj["reused_cases_sha256"] = shared_case_sha
    ev_obj["reused_circuit_sha256"] = shared_circuit_sha
    ev_obj["bool_job"] = {"backend": "tuna_17", "job_id": True}
    ev_p.write_text(json.dumps(ev_obj), encoding="utf-8")

    res = audit.build_result(tmp_path)
    audit.validate(res)
    qi_tiers = res["provenance_join"]["join_tiers_by_provider"]["quantum_inspire"]
    if qi_tiers.get("unlinked_retained") != 1 or qi_tiers.get("joined_evidence_or_claim") != 1:
        raise AssertionError(f"unclaimed QI run falsely linked via input hash or coincidental int: {qi_tiers}")
    unlinked_qi = [u for u in res["provenance_join"]["unlinked_retained_jobs"] if u["provider"] == "quantum_inspire"]
    if len(unlinked_qi) != 1 or unlinked_qi[0]["status"] != "failed":
        raise AssertionError(f"QI per-job failed status not parsed from results.json: {unlinked_qi}")


def test_cli_out_and_check_roundtrip(tmp_path: Path) -> None:
    """CLI --out and --check produce byte-identical validated JSON records."""
    fixture = tmp_path / "repo"
    out_file = tmp_path / "audit.json"
    audit._build_synthetic_fixture(fixture)
    script_path = Path(audit.__file__).resolve()
    subprocess.run(
        [sys.executable, str(script_path), "--root", str(fixture), "--out", str(out_file)],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [sys.executable, str(script_path), "--root", str(fixture), "--check", str(out_file)],
        check=True,
        capture_output=True,
        text=True,
    )


def test_timing_gate_ignores_simulator_backend_timestamps(tmp_path: Path) -> None:
    """Valid timestamps on QXsinglenodesimulator runs must not flip Tuna-17 hardware 50 Hz status."""
    audit._build_synthetic_fixture(
        tmp_path,
        raw_payload=[
            {"bits": "0101", "timestamp": "2026-11-10T00:00:01Z"},
            {"bits": "1010", "timestamp": "2026-11-10T00:00:02Z"},
        ],
    )
    sub_p = tmp_path / "results/quantum_inspire/runs/run-12/submission.json"
    sub_obj = json.loads(sub_p.read_text(encoding="utf-8"))
    sub_obj["backend"] = "QXsinglenodesimulator"
    sub_p.write_text(json.dumps(sub_obj), encoding="utf-8")

    res = audit.build_result(tmp_path)
    audit.validate(res)
    gate = res["tuna17_timing_gate"]
    if gate["raw_shot_files_inspected"] != 0 or gate["excluded_non_tuna17_raw_files"] != 1:
        raise AssertionError(f"simulator raw file was not excluded from Tuna-17 timing gate: {gate}")
    if gate["frequency_50hz_status"] != "exploratory_no_validated_per_shot_timing_or_cadence":
        raise AssertionError(f"simulator timestamps flipped Tuna-17 50 Hz status: {gate}")


def test_iqm_corrupt_or_missing_raw_artifact_fails_validation(tmp_path: Path) -> None:
    """IQM collected runs are verified via iqm_records.read_run; tampered/missing raw bytes fail closed."""
    audit._build_synthetic_fixture(tmp_path)
    iqm_dir = tmp_path / "results/iqm/runs/iqm-run-1"
    raw_dir = iqm_dir / "raw"
    raw_dir.mkdir(parents=True)

    c0_bytes = b'{"name":"c0"}\n'
    (iqm_dir / "c0.json").write_bytes(c0_bytes)
    c0_sha = audit.sha256_file(iqm_dir / "c0.json")
    cases_obj = {
        "schema": "iqm-circuit-case-v1",
        "jobs": [{"job": "j0", "shots": 2, "options": {}, "circuits": [{"file": "c0.json", "sha256": c0_sha}]}],
    }
    (iqm_dir / "cases.json").write_text(json.dumps(cases_obj), encoding="utf-8")
    cases_sha = audit.sha256_file(iqm_dir / "cases.json")
    (iqm_dir / "submission.json").write_text(
        json.dumps(
            {
                "schema": "iqm-submission-v1",
                "approval": "owner-fixture",
                "job": "j0",
                "qc": "garnet",
                "job_id": "iqm_verified_01",
                "submitted_at": "2026-11-30T01:00:00Z",
                "cases_sha256": cases_sha,
            }
        ),
        encoding="utf-8",
    )
    (raw_dir / "job.json").write_text(
        json.dumps({"id": "iqm_verified_01", "status": "completed", "metrics": {"billed_seconds": 1}}),
        encoding="utf-8",
    )
    (raw_dir / "measurements.json").write_text(json.dumps([{"m": [[0], [1]]}]), encoding="utf-8")
    (raw_dir / "measurement_counts.json").write_text(json.dumps([{"0": 1, "1": 1}]), encoding="utf-8")
    meas_sha = audit.sha256_file(raw_dir / "measurements.json")
    raw_shas = {
        "job.json": audit.sha256_file(raw_dir / "job.json"),
        "measurements.json": meas_sha,
        "measurement_counts.json": audit.sha256_file(raw_dir / "measurement_counts.json"),
    }
    (iqm_dir / "results.json").write_text(
        json.dumps(
            {
                "schema": "iqm-results-v1",
                "job_id": "iqm_verified_01",
                "status": "completed",
                "shots_per_circuit": [2],
                "raw_sha256": raw_shas,
            }
        ),
        encoding="utf-8",
    )
    # Reference meas_sha in evidence so a valid run links, whereas a tampered raw file must fail and NOT link.
    ev_p = tmp_path / "docs/evidence/ev_scoped.json"
    ev_obj = json.loads(ev_p.read_text(encoding="utf-8"))
    ev_obj["iqm_meas_sha256"] = meas_sha
    ev_p.write_text(json.dumps(ev_obj), encoding="utf-8")

    ok_res = audit.build_result(tmp_path)
    audit.validate(ok_res)
    if ok_res["provenance_join"]["join_tiers_by_provider"]["iqm"].get("joined_evidence_or_claim") != 1:
        raise AssertionError(f"valid iqm_records run failed to link: {ok_res['provenance_join']}")

    # Tamper raw/measurements.json bytes without updating results.json raw_sha256: must fail validation and NOT link!
    (raw_dir / "measurements.json").write_text(json.dumps([{"m": [[1], [1]]}]), encoding="utf-8")
    bad_res = audit.build_result(tmp_path)
    if bad_res["provenance_join"]["join_tiers_by_provider"]["iqm"].get("unlinked_retained") != 1:
        raise AssertionError(f"tampered IQM run still admitted raw_sha256: {bad_res['provenance_join']}")
    with pytest.raises(RuntimeError, match="provider JSON parse errors"):
        audit.validate(bad_res)


def test_self_test_entrypoint() -> None:
    audit.run_self_test()
