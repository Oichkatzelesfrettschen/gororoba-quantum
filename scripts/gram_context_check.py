"""Bind the compiled Kingston program, approved exposure and bit-ordered measurement archive."""

import argparse
import hashlib
import io
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import qpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import check_case_contract
import preflight_check

import gram_context as design
import gram_context_analysis
import gram_contrasts
import law_encoding
import run_archive
from gram_decoder import require


def programs(circuits: list[Any], pubs: list[dict[str, Any]]) -> dict[str, Any]:
    layout = design.LAYOUT
    views = {}
    for c, pub in zip(circuits, pubs, strict=True):
        (part,) = pub["components"]
        key = part["member"]
        arm, task = key.split("_", 1)
        wires = layout if arm in ("joint", "read") else layout[4:] if arm == "reference" else layout[:4]
        require(c.name == pub["name"] and [(r.name, r.size) for r in c.cregs] == [("g0_r0_c", len(wires))], "register")
        first = next(i for i, op in enumerate(c.data) if op.operation.name == "measure")
        end = c.data[first - 1]
        require(
            first > 0 and end.operation.name == "barrier" and {c.find_bit(q).index for q in end.qubits} == set(wires),
            "terminal barrier",
        )
        if task.startswith("xx_"):
            trace = [op.operation.name for op in c.data if c.qubits[58] in op.qubits]
            one = task[3:] in {design.retention.preparation(j) for j in range(16) if j & 4}
            require(
                trace == ["x", "barrier", "x", "barrier"] + (["x"] if one else []) + ["barrier", "measure"],
                "selector sequence",
            )
        if task.startswith(("gram_", "xx_")):
            j = next(j for j in range(16) if design.retention.preparation(j) == task.removeprefix("xx_"))
            for wire in wires:
                index = layout.index(wire)
                if index == 2 and task.startswith("xx_"):
                    continue
                expected = ["x"] if j & (1 << (index % 4)) and not (arm == "read" and index >= 4) else []
                require(
                    [g.operation.name for g in c.data if c.qubits[wire] in g.qubits]
                    == expected + ["barrier", "measure"],
                    "preparation",
                )
        gates: list[list[Any]] = [[], []]
        measured = []
        for op in c.data:
            if op.operation.name == "barrier":
                continue
            qs = tuple(c.find_bit(q).index for q in op.qubits)
            side = int(qs[0] in layout[4:])
            require(set(qs) <= set(layout[4 * side : 4 * side + 4]) and set(qs) <= set(wires), "foreign wire")
            if op.operation.name == "measure":
                measured.append((c.find_bit(op.clbits[0]).index, qs[0]))
            else:
                require(not measured, "nonterminal readout")
                require(op.operation.name in ("x", "sx", "rz", "cz") and not op.clbits, "native operation")
                gates[side].append((op.operation, qs))
        require(sorted(measured) == list(enumerate(wires)) and key not in views, "measurement")
        views[key] = gates
    for key, (left, right) in views.items():
        if key.startswith("joint_"):
            name = key.removeprefix("joint_")
            require(left == views["target_" + name][0], "target payload")
            if name.startswith("xx_"):
                require(
                    sum(op.name == "x" and qs == (58,) for op, qs in left)
                    == 2 + sum(op.name == "x" and qs == (58,) for op, qs in views["target_" + name[3:]][0]),
                    "pulse history",
                )
                require(right == views["joint_" + name[3:]][1], "spectator history")
            else:
                require(left == views["read_" + name][0] and not views["read_" + name][1], "readout payload")
                require(right == views["reference_" + name][1], "reference payload")
    return views


def verify(case: Path, run: Path, planning: bool = False) -> float:
    require(not check_case_contract.check_case_dir(case, require_approval=not planning), "case approval")
    meta = json.loads((case / "case_meta.json").read_bytes())
    template = json.loads((case / "record.json").read_bytes())
    record = json.loads((run / "record.json").read_bytes())
    require(record["state"] in ("planned", "submission_started", "submitted"), "state")
    if planning:
        require(
            run.resolve() == case.resolve() and record["state"] == "planned" and "submission" not in record, "plan only"
        )
    elif record["state"] == "planned":
        require(
            run.resolve() != case.resolve() and "submission" not in record and "pre_send_check_command" not in record,
            "distinct dry comparison",
        )
        require(record["backends"]["ibm_kingston"]["operational"] is True, "operational")
    ibm = meta["ibm"]
    require(
        meta["case_id"] == "kingston-gram-context"
        and meta["backend"] == "ibm_kingston"
        and meta["expected_seconds"] == 70
        and meta["expected_cost"] == dict(unit="seconds", value=70),
        "cost",
    )
    require(
        ibm
        == dict(
            account="default",
            family=design.FAMILY,
            rep_delay_s=0.00002,
            max_execution_seconds=90,
            max_total_execution_seconds=90,
            reserve_seconds=30,
            exclude_qubits=[],
            pin_layout=True,
            readout_pair_in_job=True,
            check_cmd=f'"$PYTHON" ../scripts/gram_context_check.py ../results/live/{case.name}',
        ),
        "contract",
    )
    for key in ("policy", "shots", "experiment_digest", "instance_sha256_12", "execution_pubs"):
        require(record[key] == template[key], f"changed {key}")
    policy = record["policy"]
    require(
        policy["rep_delay_seconds"] == 0.00002
        and policy["max_execution_seconds"] == 90
        and meta["shots"] == record["shots"] == design.SHOTS
        and meta["qrng_seed_refs"] == [policy["seed_transpiler"], policy["seed_simulator"]],
        "exposure",
    )
    require(
        record["code_commit"]["sources_modified"] is False
        and not policy["twirl"]
        and policy["dd"] is None
        and policy["isolated_reference"] is False,
        "source",
    )
    budget = record["budget_plan"]
    pubs = record["execution_pubs"]
    require(
        len(pubs) == 128
        and budget["admitted"] is True
        and budget["reserve_seconds"] == 30
        and budget["combined_ceiling_seconds"] == budget["max_total_execution_seconds"] == 90
        and budget["jobs"]
        == [dict(backend="ibm_kingston", kind="static", batch_index=1, pubs=128, ceiling_seconds=90)],
        "budget",
    )
    (group,) = record["groups"]
    (site,) = group["replicas"]
    require(
        group["backend"] == "ibm_kingston"
        and group["group"] == design.FAMILY
        and site["initial_layout"] == list(design.LAYOUT)
        and sorted(site["physical_qubits"]) == sorted(design.LAYOUT)
        and 0.65 <= site["score"] <= 1,
        "placement",
    )
    calibration = group["placed_qubit_calibration"]
    require(
        set(calibration) == set(map(str, design.LAYOUT))
        and all(0 <= v["readout_error"] <= 0.04 for v in calibration.values()),
        "readout",
    )
    require(
        record["compiled_ideal_validation"]
        == dict(
            method="branch-resolved statevector on active compiled replica wires",
            absolute_tolerance=1e-10,
            all_candidates_passed=True,
        ),
        "compiled laws",
    )
    simulated = {}
    members = design.group().members
    require(len(group["members"]) == len(members) == len(pubs), "size")
    for m, row, pub in zip(members, group["members"], pubs, strict=True):
        (rep,) = row["replicas"]
        require(abs(rep["duration_s"] - pub["target_gate_lower_bound_dt"] * 4e-9) < 1e-15, "scheduled duration")
        law = np.asarray(rep["noisy"])
        counts = np.rint(law * design.SHOTS)
        require(np.allclose(counts / design.SHOTS, law, rtol=0, atol=0.000000501), "model grid")
        simulated[m.name] = counts.astype(np.int64)
        (part,) = pub["components"]
        require(
            m.name == row["name"] == part["member"]
            and part["group"] == design.FAMILY
            and part["registers_by_replica"] == [["g0_r0_c"]]
            and not part["reference"]
            and pub["backend"] == "ibm_kingston"
            and pub["kind"] == "static",
            "binding",
        )
        require(
            np.allclose(m.ideal, law_encoding.dense(row["ideal"]), atol=1e-10, rtol=0)
            and row["duration_bound"] == "scheduled"
            and pub["target_gate_lower_bound_dt"] > 0,
            "ideal or duration",
        )
    forecast = gram_context_analysis.analyze(simulated)
    require(
        forecast["health"] == "pass" and 10 * min(forecast["paired_xx_assignment"]) >= 9 * design.SHOTS,
        "forecast controls",
    )
    require(
        all(
            10 * min(v["assignment"]) >= 9 * design.SHOTS and 2 * min(v["signed"]) >= design.SHOTS
            for v in forecast["views"].values()
        ),
        "model margin",
    )
    seconds = 2 + design.SHOTS * sum(0.00002 + 4e-9 * p["target_gate_lower_bound_dt"] for p in pubs)
    require(1.36 * seconds <= 70, "time")
    for check in (preflight_check.baseline, preflight_check.budget, preflight_check.seeds):
        ok, why = check("ibm", run)
        require(ok, why)
    if record["state"] != "planned" or "submission" in record or "pre_send_check_command" in record:
        require(record["pre_send_check_command"] == ibm["check_cmd"], "submission check")
        require(record["submission"]["planned_backends"] == ["ibm_kingston"], "backend")
        for check in (preflight_check.fresh_read, preflight_check.health):
            ok, why = check("ibm", run)
            require(ok, why)
    if record["state"] == "submitted":
        (job,) = record["submission"]["jobs"]
        options = job["options"]
        require(
            job["batch_index"] == job["batch_count"] == 1
            and job["qpy_archive_sha256"] == run_archive.archive_sha256(case)
            and options["default_shots"] == design.SHOTS
            and options["max_execution_time"] == 90
            and options["execution"]["init_qubits"] is True
            and options["execution"]["rep_delay"] == 0.00002
            and options["execution"]["meas_type"] == "classified"
            and options["dynamical_decoupling"]["enable"] is False
            and all(options["twirling"][k] in (None, False) for k in ("enable_gates", "enable_measure")),
            "job settings",
        )
        require(
            record["submission"]["complete"] is True
            and job["shots"] == design.SHOTS
            and job["pubs"] == pubs
            and job["backend"] == "ibm_kingston"
            and job["kind"] == "static"
            and re.fullmatch("[a-z0-9]+", job["job_id"]) is not None,
            "receipt",
        )
    archive = run_archive.read_archive(run, expected_sha256=run_archive.archive_sha256(case))
    programs(qpy.load(io.BytesIO(archive)), pubs)
    return seconds


def report(run: Path) -> dict[str, Any]:
    root = run.resolve(strict=True)
    digests: dict[str, str] = {}

    def load(name: str, expected: str | None = None) -> Any:
        path = (root / name).resolve(strict=True)
        require(path == root / name, "archive path")
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if expected is None:
            digests[name] = digest
        else:
            require(digest == expected, "archive digest")
        return json.loads(raw)

    plan = load("record.json")
    info, data = load("collect.json")
    (receipt,) = plan["submission"]["jobs"]
    job = receipt["job_id"]
    require(
        plan["state"] == "submitted"
        and re.fullmatch("[a-z0-9]+", job) is not None
        and data["job_id"] == job
        and info["submission_complete"] is True
        and list(info["jobs"]) == [job],
        "job",
    )
    item = info["jobs"][job]
    require(
        item["backend"] == data["backend"] == receipt["backend"] == "ibm_kingston"
        and data["group"] == design.FAMILY
        and item["kind"] == "static",
        "backend",
    )
    base = f"raw/{job}/"
    index = load(base + "acquisition-index.json")
    files = index["files"]
    names = {f"pub_{i:02d}.json" for i in range(128)}
    require(
        index["job_id"] == job
        and set(files) == names | {"result_metadata.json"}
        and {p.name for p in (root / base).glob("pub_*.json")} == names
        and item["raw"] == dict(directory=base[:-1], files=files)
        and all(isinstance(v, str) for v in files.values()),
        "files",
    )
    n = design.SHOTS
    require(load(base + "result_metadata.json", files["result_metadata.json"])["shots"] == n, "metadata")
    hist = {}
    lag: dict[str, Any] = {}
    preparations = {design.retention.preparation(j): j for j in range(16)}
    calibrations = set()
    for i, pub in enumerate(plan["execution_pubs"]):
        name = f"pub_{i:02d}.json"
        row = load(base + name, files[name])
        key = pub["components"][0]["member"]
        executed = data["executed"][key]
        require(
            row["pub_index"] == i
            and row["pub_name"] == pub["name"] == executed["pub"]
            and executed["shots"] == n
            and executed["calibration_changed_during_shots"] is False,
            "execution",
        )
        require(set(row["registers"]) == {"g0_r0_c"}, "register")
        reg = row["registers"]["g0_r0_c"]
        words = reg["bitstrings"]
        width = 8 if key.startswith(("joint_", "read_")) else 4
        require(
            isinstance(words, list)
            and len(words) == reg["num_shots"] == n
            and reg["num_bits"] == width
            and all(isinstance(s, str) and len(s) == width and set(s) <= {"0", "1"} for s in words),
            "words",
        )
        series = np.array([int(s, 2) for s in words], dtype=np.int64)
        counts = np.bincount(series, minlength=1 << width)
        arm, task = key.split("_", 1)
        if task.removeprefix("xx_") in preparations:
            j = preparations[task.removeprefix("xx_")]
            lag[key] = [gram_contrasts.adjacency(series, j)]
            if arm == "joint":
                lag[key].append(gram_contrasts.adjacency(series >> 4, j))
        require(isinstance(executed["calibration"], str) and bool(executed["calibration"]), "calibration")
        require(datetime.fromisoformat(executed["calibration"]).utcoffset() is not None, "calibration timezone")
        calibrations.add(executed["calibration"])
        (law,) = data["measured"][key]
        dense = np.asarray(law_encoding.dense(law))
        require(dense.shape == counts.shape and np.allclose(counts / n, dense, rtol=0, atol=0.000000501), "histogram")
        hist[key] = counts
    require(hist.keys() == data["executed"].keys() == data["measured"].keys(), "members")
    require(len(calibrations) == 1, "between-circuit calibration change")
    return dict(job=job, digests=digests, selector_lag=lag, **gram_context_analysis.analyze(hist))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--report", type=Path)
    args = parser.parse_args()
    run = args.case if args.plan else args.report or Path(os.environ["RUN"])
    seconds = verify(args.case, run, args.plan)
    print(json.dumps(report(run), indent=2, sort_keys=True) if args.report else seconds)
