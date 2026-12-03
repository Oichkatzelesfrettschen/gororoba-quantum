"""Hermetic, bounded-fixture contracts and regressions for scripts/a5_qpu_granular_audit.py."""

from __future__ import annotations

from pathlib import Path

import a5_qpu_granular_audit as audit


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


def test_path_component_matching_rejects_run12_vs_run123_prefix(tmp_path: Path) -> None:
    """Evidence for run-123 must link run-123 only and never match run-12 by raw string prefix."""
    if audit.path_matches_run_dir(
        "results/quantum_inspire/runs/run-123/results.json", "results/quantum_inspire/runs/run-12"
    ):
        raise AssertionError("path_matches_run_dir matched run-123 under run-12")
    if not audit.path_matches_run_dir(
        "results/quantum_inspire/runs/run-12/results.json", "results/quantum_inspire/runs/run-12"
    ):
        raise AssertionError("path_matches_run_dir failed exact child match for run-12")

    audit._build_synthetic_fixture(tmp_path)
    res = audit.build_result(tmp_path)
    qi_tiers = res["provenance_join"]["join_tiers_by_provider"]["quantum_inspire"]
    if qi_tiers.get("joined_evidence_or_claim") != 1 or qi_tiers.get("unlinked_retained") != 1:
        raise AssertionError(f"run-12 falsely linked to run-123 evidence: {qi_tiers}")
    unlinked_ids = {u["job_id"] for u in res["provenance_join"]["unlinked_retained_jobs"]}
    if "99912" not in unlinked_ids or "999123" in unlinked_ids:
        raise AssertionError(f"unexpected unlinked QI job IDs: {unlinked_ids}")


def test_timing_gate_rejects_runtime_ms_null_timestamp_and_file_level_timestamp(tmp_path: Path) -> None:
    """Acquisition metadata (runtime_ms, null timestamps, file-level timestamps) must stay exploratory."""
    cases = {
        "bare_bitstrings": ["0101", "1010"],
        "runtime_ms": [{"bits": "0101", "runtime_ms": 12.5}, {"bits": "1010", "runtime_ms": 13.0}],
        "null_timestamp": [{"bits": "0101", "timestamp_ns": None}, {"bits": "1010", "timestamp_ns": None}],
        "constant_timestamp": [{"bits": "0101", "timestamp_ns": 1000}, {"bits": "1010", "timestamp_ns": 1000}],
        "file_level_timestamp": {"timestamp": "2026-11-10T00:00:00Z", "runtime_ms": 12.5, "shots": ["0101", "1010"]},
        "cadence_without_provenance": {"shot_period_s": 4e-4, "shots": ["0101", "1010"]},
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
    """Non-null increasing per-shot timestamps or provenanced cadence pass the timing gate."""
    per_shot_dir = tmp_path / "valid_per_shot"
    audit._build_synthetic_fixture(
        per_shot_dir,
        raw_payload=[{"bits": "0101", "timestamp_ns": 1000}, {"bits": "1010", "timestamp_ns": 2000}],
    )
    g1 = audit.build_result(per_shot_dir)["tuna17_timing_gate"]
    if g1["files_with_validated_per_shot_timing"] != 1:
        raise AssertionError(f"valid per-shot timestamps rejected: {g1}")

    cadence_dir = tmp_path / "valid_cadence"
    audit._build_synthetic_fixture(
        cadence_dir,
        raw_payload={"shot_period_s": 4e-4, "cadence_source": "calibrated_hardware_clock", "shots": ["0101", "1010"]},
    )
    g2 = audit.build_result(cadence_dir)["tuna17_timing_gate"]
    if g2["files_with_verified_cadence"] != 1:
        raise AssertionError(f"provenanced cadence rejected: {g2}")


def test_ibm_prefixed_run_and_simulator_classification(tmp_path: Path) -> None:
    """IBM retention entries with 'results/live/...' must not double-prefix, and emulators classify cleanly."""
    import json

    audit._build_synthetic_fixture(tmp_path)
    audit_p = tmp_path / "results/live/qpu-job-retention-audit.json"
    data = json.loads(audit_p.read_text(encoding="utf-8"))
    data["jobs"][0]["run"] = "results/live/2026-11-30T000000Z"
    audit_p.write_text(json.dumps(data), encoding="utf-8")

    # Add a QI usage dump mentioning unlinked job 99912; it must NOT link 99912 as scientific claim evidence.
    (tmp_path / "docs/evidence/quantum_inspire").mkdir(parents=True)
    (tmp_path / "docs/evidence/quantum_inspire/usage.json").write_text(
        json.dumps({"jobs": [{"job": 99912, "backend_type_id": 7, "status": "completed"}]}),
        encoding="utf-8",
    )

    res = audit.build_result(tmp_path)
    tiers = res["provenance_join"]["join_tiers_by_provider"]
    if tiers["ibm"].get("joined_claim_and_key") != 1:
        raise AssertionError(f"prefixed IBM run failed claim+key join: {tiers}")
    if tiers["quantum_inspire"].get("unlinked_retained") != 1:
        raise AssertionError(f"usage.json falsely linked unlinked QI job: {tiers}")

    for prov, bk, expected in (
        ("iqm", "garnet:mock", True),
        ("iqm", "garnet", False),
        ("quandela", "sim:belenos", True),
        ("quandela", "qpu:belenos", False),
        ("quantum_inspire", "QXsinglenodesimulator", True),
        ("quantum_inspire", "Rydberg", True),
        ("quantum_inspire", "tuna_17", False),
    ):
        if audit.is_mock_or_simulator_backend(prov, bk) is not expected:
            raise AssertionError(f"wrong simulator classification for ({prov}, {bk})")


def test_reused_input_circuit_hash_does_not_falsely_link_unclaimed_run(tmp_path: Path) -> None:
    """Two QI runs sharing cases_sha256 and input .cq sha256 must not link the unclaimed run via input hashes."""
    import json

    audit._build_synthetic_fixture(tmp_path)
    shared_case_sha = "b" * 64
    shared_circuit_sha = "c" * 64

    # Make run-123 (evidenced by path) and run-12 (unclaimed) share the exact same input case & circuit digests.
    for run_name, job_num in (("run-12", 99912), ("run-123", 999123)):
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
    # Put the shared input hashes into docs/evidence/ev_scoped.json; run-12 must STILL remain unlinked!
    ev_p = tmp_path / "docs/evidence/ev_scoped.json"
    ev_obj = json.loads(ev_p.read_text(encoding="utf-8"))
    ev_obj["reused_cases_sha256"] = shared_case_sha
    ev_obj["reused_circuit_sha256"] = shared_circuit_sha
    ev_p.write_text(json.dumps(ev_obj), encoding="utf-8")

    res = audit.build_result(tmp_path)
    qi_tiers = res["provenance_join"]["join_tiers_by_provider"]["quantum_inspire"]
    if qi_tiers.get("unlinked_retained") != 1 or qi_tiers.get("joined_evidence_or_claim") != 1:
        raise AssertionError(f"unclaimed QI run falsely linked via reused input hash: {qi_tiers}")


def test_self_test_entrypoint() -> None:
    audit.run_self_test()
