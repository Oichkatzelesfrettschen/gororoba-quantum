"""Enforce the reviewed Kingston transfer bounds on each approval-wrapper view."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any

import check_case_contract
import preflight_check


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def verify(run: Path, case: Path, *, planning: bool = False) -> float:
    return _verify(run, case, planning=planning, standalone=False)


def verify_standalone(run: Path, case: Path, *, planning: bool = False) -> float:
    """Check the independent exposure with its own cost and acquisition rules."""
    return _verify(run, case, planning=planning, standalone=True)


def _verify(run: Path, case: Path, *, planning: bool, standalone: bool, retention: bool = False) -> float:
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
    shots, ceiling, expected_seconds = (512, 10, 5) if standalone else (8192, 20, 12)
    family = "pathion_gram_transfer"
    omitted = [0, 1, 2, 3, 4, 16]
    slug = "standalone"
    if retention:
        import gram_retention

        family = gram_retention.FAMILY
        omitted = gram_retention.EXCLUDED
        shots, ceiling, expected_seconds = gram_retention.SHOTS, 20, 18
        slug = "retention"
    if standalone or retention:
        import qrng_seeds

        meta = json.loads((case / "case_meta.json").read_text())
        policy = record["policy"]
        require(
            meta["case_id"] == f"kingston-gram-{slug}"
            and meta["backend"] == "ibm_kingston"
            and meta["shots"] == shots
            and meta["expected_seconds"] == expected_seconds
            and meta["qrng_seed_refs"] == [policy["seed_transpiler"], policy["seed_simulator"]]
            and meta["ibm"]["account"] == "default"
            and meta["ibm"]["max_total_execution_seconds"] == meta["ibm"]["max_execution_seconds"] == ceiling
            and meta["ibm"]["reserve_seconds"] == 20
            and meta["ibm"]["rep_delay_s"] == 20e-6
            and meta["ibm"]["family"] == family
            and meta["ibm"]["readout_pair_in_job"] is True
            and meta["ibm"]["pin_layout"] is False
            and meta["ibm"]["exclude_qubits"] == omitted
            and meta["ibm"]["check_cmd"] == f'"$PYTHON" ../scripts/gram_{slug}_check.py ../results/live/{case.name}',
            "standalone contract mismatch",
        )
        require(
            policy["min_remaining_seconds"] == 20
            and policy["local_compute"]["threads"] == 3
            and policy["isolated_reference"] is retention
            and policy["seeds"] == 1
            and policy["joint_candidates"] == 3
            and policy["dd"] is None
            and policy["twirl"] is False
            and policy["operator_excluded_qubits"] == {"ibm_kingston": omitted},
            "standalone policy mismatch",
        )
    require(record["shots"] == shots and record["policy"]["rep_delay_seconds"] == 20e-6, "wrong exposure")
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
        and budget["max_total_execution_seconds"] == ceiling
        and budget["reserve_seconds"] == 20,
        "job envelope changed",
    )
    require(
        record["policy"]["max_execution_seconds"] == ceiling
        and len(budget["jobs"]) == 1
        and budget["jobs"][0]["ceiling_seconds"] == ceiling
        and budget["admitted"] is True,
        "invalid job ceiling",
    )
    (group,) = record["groups"]
    (original,) = reference["groups"]
    replicas = group["replicas"]
    require(
        group["backend"] == "ibm_kingston" and group["group"] == family and 8 <= len(replicas) <= 39,
        "wrong group or insufficient width",
    )
    if standalone or retention:
        compiler, simulator = [qrng_seeds.resolve(ref) for ref in meta["qrng_seed_refs"]]
        require(
            compiler[0] == group["seed_transpiler"]
            and simulator[0] == record["seed_simulator"]
            and compiler[0] != simulator[0]
            and compiler[1] == simulator[1]
            and (compiler[2], simulator[2]) == (0, 1),
            "wrong seed assignment",
        )
        require(all(sorted(x["initial_layout"]) == sorted(x["physical_qubits"]) for x in replicas), "layout mismatch")
    scores = [rep["score"] for rep in replicas]
    require(all(math.isfinite(v) for v in scores), "nonfinite score")
    require(group["replica_floor"] == 0.5 and min(scores) >= 0.5 * max(scores) > 0, "invalid replica floor")
    backend = record["backends"]["ibm_kingston"]
    require(backend["operational"] is True, "inactive")
    excluded = set(map(int, backend["excluded_qubits"])) | set(omitted)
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
    count = 34 if standalone else 35
    if retention:
        require(min(scores) >= 0.8 and policy["max_replicas"] == gram_retention.WIDTH, "phase score or width")
        require(meta["expected_cost"] == {"unit": "seconds", "value": expected_seconds}, "phase cost")
        keys, anchor = gram_retention.names()
        count = len(keys)
        require(set(expected) == keys and len(replicas) == gram_retention.WIDTH, "phase roster")
        require(record["compiled_ideal_validation"]["all_candidates_passed"] is True, "compiled ideals")
    require(len(pubs) == len(expected) == count and len(set(expected)) == count, "incomplete acquisition")
    if standalone:
        from pathion_gram_moment_tower import basis_blocks

        science = {b.name + suffix for b in basis_blocks() for suffix in ("_p1", "_p2")}
        require(science | {"gram_readout_0", "gram_readout_1"} == set(expected), "wrong standalone membership")
        require(
            budget["jobs"]
            == [dict(backend="ibm_kingston", kind="static", batch_index=1, pubs=count, ceiling_seconds=ceiling)]
            and budget["combined_ceiling_seconds"] == ceiling,
            "wrong job envelope",
        )
    if retention:
        require(
            budget["jobs"]
            == [dict(backend="ibm_kingston", kind="static", batch_index=1, pubs=count, ceiling_seconds=ceiling)]
            and budget["combined_ceiling_seconds"] == ceiling,
            "phase budget",
        )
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
        if standalone:
            require(
                member["dynamic"] is False
                and member["reference"] is False
                and member["ideal"] == next(m["ideal"] for m in original["members"] if m["name"] == name)
                and member["replica_prefixes"] == [rep["prefix"] for rep in replicas],
                "standalone circuit mismatch",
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
        if retention:
            require(
                member["dynamic"] is False
                and reference_row is (name == anchor)
                and member["ideal"] == next(m["ideal"] for m in original["members"] if m["name"] == name)
                and member["replica_prefixes"] == [rep["prefix"] for rep in active],
                "phase circuit",
            )
        sites = set(replicas[0]["physical_qubits"]) if reference_row else used
        require(
            set(component["physical_qubits"]) == sites
            and len(component["registers_by_replica"]) == (1 if reference_row else len(replicas)),
            "wrong sites or register count",
        )
        require(pub["target_gate_lower_bound_dt"] > 0, "missing duration")
    require(sum(p["components"][0]["reference"] for p in pubs) == int(not standalone), "wrong isolation count")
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
    require(1.36 * seconds <= expected_seconds, "estimate exceeds case")
    if standalone or retention:
        check_wiring(run, record, retention=retention)
    return float(seconds)


def check_anchor(circuits: list[Any], record: dict[str, Any]) -> None:
    """Compare native gates on the anchor wires, independent of the other replicas."""
    pubs = record["execution_pubs"]
    by_name = {p["components"][0]["member"]: c for p, c in zip(pubs, circuits, strict=True)}
    (isolated,) = (k for k in by_name if k.endswith("_isolated"))
    active = set(record["groups"][0]["replicas"][0]["physical_qubits"])

    def project(circuit: Any, alone: bool) -> list[Any]:
        gates = []
        for inst in circuit.data:
            wires = tuple(circuit.find_bit(q).index for q in inst.qubits)
            if inst.operation.name == "barrier":
                continue
            if active.isdisjoint(wires):
                require(not alone, "extra isolated operation")
                continue
            require(active.issuperset(wires), "coupled anchor")
            gates.append((inst.operation, wires, tuple(circuit.find_bit(c).index for c in inst.clbits)))
        return gates

    packed = project(by_name[isolated.removesuffix("_isolated")], False)
    require(bool(packed) and packed == project(by_name[isolated], True), "anchor payload")


def check_wiring(run: Path, record: dict[str, Any], *, retention: bool = False) -> None:
    """Each recorded bit must measure its own initial physical wire."""
    import io

    from qiskit import qpy

    import run_archive

    circuits = qpy.load(io.BytesIO(run_archive.read_archive(run)))
    if retention:
        check_anchor(circuits, record)
    replicas = record["groups"][0]["replicas"]
    wires = [q for replica in replicas for q in replica["initial_layout"]]
    for circuit, pub in zip(circuits, record["execution_pubs"], strict=True):
        registers = [[reg.name] for reg in circuit.cregs]
        require(
            circuit.name == pub["name"]
            and registers == pub["components"][0]["registers_by_replica"]
            and all(reg.size == 4 for reg in circuit.cregs),
            "compiled registers",
        )
        pairs = sorted(
            (circuit.find_bit(op.clbits[0]).index, circuit.find_bit(op.qubits[0]).index)
            for op in circuit.data
            if op.operation.name == "measure"
        )
        active = wires[:4] if retention and pub["components"][0]["reference"] else wires
        require(pairs == list(enumerate(active)), "compiled measurement order")


if __name__ == "__main__":
    import sys

    print(verify(Path(os.environ["RUN"]), Path(sys.argv[1])))
