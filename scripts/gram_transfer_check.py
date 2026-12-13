"""Enforce the reviewed Kingston transfer bounds on each approval-wrapper view."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

import check_case_contract
import preflight_check


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def verify(run: Path, case: Path, *, planning: bool = False) -> float:
    require(
        not check_case_contract.check_case_dir(case, require_approval=not planning), "invalid case or missing approval"
    )
    record = json.loads((run / "record.json").read_text())
    reference = json.loads((case / "record.json").read_text())
    require(record["state"] in ("planned", "submission_started", "submitted"), "inadmissible run state")
    if planning:
        require(
            record["state"] == "planned" and "submission" not in record and "pre_send_check_command" not in record,
            "planning view only",
        )
    require(record["shots"] == 8192 and record["policy"]["rep_delay_seconds"] == 20e-6, "wrong exposure")
    (timing,) = record["execution_contract"]["backends"]
    require(
        timing["name"] == "ibm_kingston"
        and timing["repetition_delay_seconds"] == record["policy"]["rep_delay_seconds"],
        "delay mismatch",
    )
    require(record["code_commit"]["sources_modified"] is False, "uncommitted program")
    for key in ("experiment_digest", "instance_sha256_12", "shots", "policy"):
        require(record[key] == reference[key], f"changed {key}")
    budget = record["budget_plan"]
    require(
        budget["jobs"] == reference["budget_plan"]["jobs"]
        and budget["max_total_execution_seconds"] == 20
        and budget["reserve_seconds"] == 20,
        "job envelope changed",
    )
    require(
        record["policy"]["max_execution_seconds"] == 20
        and len(budget["jobs"]) == 1
        and budget["jobs"][0]["ceiling_seconds"] == 20
        and budget["admitted"] is True,
        "invalid job ceiling",
    )
    (group,) = record["groups"]
    (original,) = reference["groups"]
    replicas = group["replicas"]
    require(
        group["backend"] == "ibm_kingston" and group["group"] == "pathion_gram_transfer" and 8 <= len(replicas) <= 39,
        "wrong group or insufficient width",
    )
    scores = [rep["score"] for rep in replicas]
    require(all(math.isfinite(v) for v in scores), "nonfinite score")
    require(group["replica_floor"] == 0.5 and min(scores) >= 0.5 * max(scores) > 0, "invalid replica floor")
    backend = record["backends"]["ibm_kingston"]
    require(backend["operational"] is True, "inactive")
    excluded = set(map(int, backend["excluded_qubits"])) | {0, 1, 2, 3, 4, 16}
    used = {q for replica in replicas for q in replica["physical_qubits"]}
    require(all(type(q) is int and 0 <= q < backend["capabilities"]["num_qubits"] for q in used), "invalid qubit")
    require(len(used) == 4 * len(replicas) and used.isdisjoint(excluded), "overlap or excluded site")
    for index, replica in enumerate(replicas):
        require(
            replica["index"] == index and replica["prefix"] == f"r{index}_" and len(replica["physical_qubits"]) == 4,
            "replica mismatch",
        )
    expected = [p["components"][0]["member"] for p in reference["execution_pubs"]]
    require(sorted(expected) == sorted(m["name"] for m in original["members"]), "member list mismatch")
    pubs = record["execution_pubs"]
    require(len(pubs) == len(expected) == 35 and len(set(expected)) == 35, "incomplete acquisition")
    members = {m["name"]: m for m in group["members"]}
    require(len(group["members"]) == len(members) == len(expected), "member count")
    for name, pub, template in zip(expected, pubs, reference["execution_pubs"], strict=True):
        member = members[name]
        require(pub["name"] == template["name"] and member["duration_bound"] == "scheduled", "PUB identity or timing")

        (component,) = pub["components"]
        require(
            pub["backend"] == "ibm_kingston"
            and pub["kind"] == "static"
            and component["member"] == name
            and component["group"] == group["group"],
            "unexpected circuit",
        )
        reference_row = component["reference"]
        require(
            reference_row is template["components"][0]["reference"] and reference_row is member["reference"],
            "wrong isolation",
        )
        active = replicas[:1] if reference_row else replicas
        require(
            member["replica_qubits"] == [rep["physical_qubits"] for rep in active]
            and component["register_prefix"] == "g0_"
            and component["registers_by_replica"] == [[f"g0_r{i}_c"] for i in range(len(active))],
            "replica join",
        )
        sites = set(replicas[0]["physical_qubits"]) if reference_row else used
        require(
            set(component["physical_qubits"]) == sites
            and len(component["registers_by_replica"]) == (1 if reference_row else len(replicas)),
            "wrong sites or register count",
        )
        require(pub["target_gate_lower_bound_dt"] > 0, "missing duration")
    require(sum(p["components"][0]["reference"] for p in pubs) == 1, "isolated control missing")
    for check in (preflight_check.baseline, preflight_check.budget, preflight_check.seeds):
        passed, reason = check("ibm", run)
        require(passed, reason)
    if record["state"] != "planned" or "submission" in record or "pre_send_check_command" in record:
        require(isinstance(record.get("submission"), dict), "missing submission")
        require(record["submission"].get("planned_backends") == ["ibm_kingston"], "wrong backend")
        for check in (preflight_check.fresh_read, preflight_check.health):
            passed, reason = check("ibm", run)
            require(passed, reason)
    if record["state"] == "submitted":
        receipt = record["submission"]
        (job,) = receipt["jobs"]
        require(
            receipt["complete"] is True
            and job["backend"] == group["backend"]
            and job["kind"] == "static"
            and job["shots"] == record["shots"]
            and job["pubs"] == pubs
            and isinstance(job["job_id"], str)
            and bool(job["job_id"].strip()),
            "incomplete or mismatched receipt",
        )
    seconds = 2 + record["shots"] * sum(
        record["policy"]["rep_delay_seconds"] + 4e-9 * p["target_gate_lower_bound_dt"] for p in pubs
    )
    require(1.36 * seconds <= 12, "estimate exceeds case")
    return float(seconds)


if __name__ == "__main__":
    import sys

    print(verify(Path(os.environ["RUN"]), Path(sys.argv[1])))
