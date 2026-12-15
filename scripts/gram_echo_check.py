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

import gram_contrasts
import gram_echo as design
import gram_echo_analysis
import gram_echo_partition
import law_encoding
import parallel
import run_archive
from gram_decoder import require


def programs(circuits: list[Any], pubs: list[dict[str, Any]]) -> None:
    durations = {}
    phase: dict[str, list[tuple[Any, tuple[int, ...]]]] = {}
    words = {design.retention.preparation(j): j for j in range(16)}
    for c, pub in zip(circuits, pubs, strict=True):
        key = pub["components"][0]["member"]
        view, r, arm, task = key.split("_", 3)
        wires = design.LAYOUT if view == "joint" else design.LAYOUT[:4]
        require(
            c.name == pub["name"] and [(reg.name, reg.size) for reg in c.cregs] == [("g0_r0_c", len(wires))], "register"
        )
        ops = [(op.operation.name, tuple(c.find_bit(q).index for q in op.qubits)) for op in c.data]
        require(
            ops[-len(wires) - 1] == ("barrier", wires)
            and ops[-len(wires) :] == [("measure", (q,)) for q in wires]
            and [c.find_bit(op.clbits[0]).index for op in c.data[-len(wires) :]] == list(range(len(wires))),
            "terminal readout",
        )
        body = ops[: -len(wires) - 1]
        if arm == "phase":
            require(
                all(
                    name in ("barrier", "x", "sx", "rz", "cz")
                    and (set(qs) <= set(wires[:4]) or set(qs) <= set(wires[4:]))
                    for name, qs in body
                ),
                "phase gates",
            )
            trace = [(op.operation, qs) for op, (_, qs) in zip(c.data[: len(body)], body, strict=True)]
            require(phase.setdefault(task, trace) == trace, "phase replica")
            continue
        prefix = {"base": [], "idle": [("delay", (58,))], "xx": [("x", (58,)), ("barrier", (58,)), ("x", (58,))]}[arm]
        require(body[: len(prefix) + 1] == prefix + [("barrier", wires)], "matched prefix")
        if arm == "idle":
            delay = c.data[0].operation
            require(delay.unit == "dt" and delay.duration == 2 * design.X_TICKS, "idle ticks")
        expected = [("x", (q,)) for k, q in enumerate(wires) if words[task] & (1 << (k % 4))]
        require(sorted(body[len(prefix) + 1 :]) == sorted(expected), "prepared word")
        durations[view, r, task, arm] = pub["target_gate_lower_bound_dt"]
    for view, r, task, arm in durations:
        if arm == "xx":
            require(
                durations[view, r, task, arm]
                == durations[view, r, task, "idle"]
                == durations[view, r, task, "base"] + 2 * design.X_TICKS,
                "matched duration",
            )


def check_options(job: dict[str, Any], digest: str, pubs: list[dict[str, Any]]) -> None:
    options = job["options"]
    require(
        job["batch_index"] == job["batch_count"] == 1
        and job["qpy_archive_sha256"] == digest
        and job["pubs"] == pubs
        and job["kind"] == "static"
        and job["backend"] == "ibm_kingston"
        and job["shots"] == design.SHOTS
        and options["default_shots"] == design.SHOTS
        and options["max_execution_time"] == 190
        and options["execution"]["scheduler_timing"] is True
        and options["execution"]["init_qubits"] is True
        and options["execution"]["rep_delay"] == 0.00002
        and options["execution"]["meas_type"] == "classified"
        and options["dynamical_decoupling"]["enable"] is False
        and all(options["twirling"][k] in (None, False) for k in ("enable_gates", "enable_measure")),
        "job settings",
    )


def verify(case: Path, run: Path, planning: bool = False) -> float:
    require(not check_case_contract.check_case_dir(case, require_approval=not planning), "case approval")
    draw = Path(__file__).resolve().parents[1] / design.DRAW
    require(
        hashlib.sha256(draw.read_bytes()).hexdigest()
        == "989ba02016a97d58ee0eb933560894cbc76b67bfbc5203d59614e10a567e1de4",
        "assignment digest",
    )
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
        meta["case_id"] == "kingston-gram-echo"
        and meta["backend"] == "ibm_kingston"
        and meta["expected_seconds"] == 150
        and meta["expected_cost"] == dict(unit="seconds", value=150),
        "cost",
    )
    require(
        ibm
        == dict(
            account="default",
            family=design.FAMILY,
            rep_delay_s=0.00002,
            max_execution_seconds=190,
            max_total_execution_seconds=190,
            reserve_seconds=30,
            exclude_qubits=[],
            pin_layout=True,
            readout_pair_in_job=True,
            check_cmd=f'"$PYTHON" ../scripts/gram_echo_check.py ../results/live/{case.name}',
        ),
        "contract",
    )
    for key in ("policy", "shots", "experiment_digest", "instance_sha256_12", "execution_pubs"):
        require(record[key] == template[key], f"changed {key}")
    policy = record["policy"]
    require(
        policy["rep_delay_seconds"] == 0.00002
        and policy["max_execution_seconds"] == 190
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
        len(pubs) == design.SIZE
        and budget["admitted"] is True
        and budget["reserve_seconds"] == 30
        and budget["combined_ceiling_seconds"] == budget["max_total_execution_seconds"] == 190
        and budget["jobs"]
        == [dict(backend="ibm_kingston", kind="static", batch_index=1, pubs=design.SIZE, ceiling_seconds=190)],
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
    forecast = gram_echo_analysis.analyze(simulated)
    require(
        forecast["health"] == "pass"
        and all(10 * v["assignment"] >= 9 * design.SHOTS for v in forecast["views"].values()),
        "forecast controls",
    )
    seconds = 2 + design.SHOTS * sum(0.00002 + 4e-9 * p["target_gate_lower_bound_dt"] for p in pubs)
    require(68 * seconds / 48.813 <= 150, "time")
    for check in (preflight_check.baseline, preflight_check.budget, preflight_check.seeds):
        ok, why = check("ibm", run)
        require(ok, why)
    if record["state"] != "planned" or "submission" in record or "pre_send_check_command" in record:
        require(record["pre_send_check_command"] == ibm["check_cmd"], "submission check")
        require(record["submission"]["planned_backends"] == ["ibm_kingston"], "backend")
        (planned,) = record["submission"]["planned_jobs"]
        check_options(planned, run_archive.archive_sha256(case), pubs)
        for check in (preflight_check.fresh_read, preflight_check.health):
            ok, why = check("ibm", run)
            require(ok, why)
    if record["state"] == "submitted":
        (job,) = record["submission"]["jobs"]
        check_options(job, run_archive.archive_sha256(case), pubs)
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


def read_pub(
    item: tuple[Path, str, str, int, dict[str, Any], dict[str, Any], Any],
) -> tuple[str, np.ndarray, list[Any], str]:
    root, relative, digest, i, pub, executed, law = item
    path = (root / relative).resolve(strict=True)
    require(path == root / relative, "archive path")
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, "archive digest")
    row = json.loads(raw)
    key = pub["components"][0]["member"]
    n = design.SHOTS
    preparations = {design.retention.preparation(j): j for j in range(16)}
    lag: list[Any] = []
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
    arm, _, _, task = key.split("_", 3)
    if task in preparations:
        j = preparations[task]
        lag = [gram_contrasts.adjacency(series, j)]
        if arm == "joint":
            lag.append(gram_contrasts.adjacency(series >> 4, j))
    require(isinstance(executed["calibration"], str) and bool(executed["calibration"]), "calibration")
    require(datetime.fromisoformat(executed["calibration"]).utcoffset() is not None, "calibration timezone")
    dense = np.asarray(law_encoding.dense(law))
    require(dense.shape == counts.shape and np.allclose(counts / n, dense, rtol=0, atol=0.000000501), "histogram")
    return key, counts, lag, executed["calibration"]


def report(run: Path, *, partition: bool = False) -> dict[str, Any]:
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
    names = {f"pub_{i:02d}.json" for i in range(design.SIZE)}
    require(
        index["job_id"] == job
        and set(files) == names | {"result_metadata.json"}
        and {p.name for p in (root / base).glob("pub_*.json")} == names
        and item["raw"] == dict(directory=base[:-1], files=files)
        and all(isinstance(v, str) for v in files.values()),
        "files",
    )
    n = design.SHOTS
    metadata = load(base + "result_metadata.json", files["result_metadata.json"])
    require(metadata["shots"] == n, "metadata")
    order = [p["components"][0]["member"] for p in plan["execution_pubs"]]
    windows = gram_echo_analysis.timing(data["executed"], order)
    chunks = metadata["executor"]["chunk_timing"]
    spans: list[list[tuple[datetime, datetime]]] = [[] for _ in order]
    for chunk in chunks:
        start, stop = (datetime.fromisoformat(chunk[k]) for k in ("start", "stop"))
        require(start < stop, "chunk")
        for part in chunk["parts"]:
            idx = part["idx_item"]
            require(type(idx) is int and 0 <= idx < len(order), "chunk index")
            spans[idx].append((start, stop))
    for key, times in zip(order, spans, strict=True):
        require(
            bool(times)
            and [min(t[0] for t in times).isoformat(), max(t[1] for t in times).isoformat()] == windows["windows"][key],
            "raw timing",
        )
    hist = {}
    lag: dict[str, Any] = {}
    items = []
    for i, pub in enumerate(plan["execution_pubs"]):
        name = f"pub_{i:02d}.json"
        key = order[i]
        (law,) = data["measured"][key]
        items.append((root, base + name, files[name], i, pub, data["executed"][key], law))
    calibrations = set()
    for key, counts, diagnostics, calibration in parallel.ordered_map(read_pub, items, min_items=2):
        hist[key] = counts
        if diagnostics:
            lag[key] = diagnostics
        calibrations.add(calibration)
    require(hist.keys() == data["executed"].keys() == data["measured"].keys(), "members")
    require(len(calibrations) == 1, "between-circuit calibration change")
    analysis = gram_echo_analysis.analyze(hist)
    if partition:
        return dict(job=job, digests=digests, health=analysis["health"], partition=gram_echo_partition.partition(hist))
    return dict(job=job, digests=digests, selector_lag=lag, timing=windows, **analysis)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--report", type=Path)
    mode.add_argument("--partition", type=Path)
    args = parser.parse_args()
    run = args.case if args.plan else args.report or args.partition or Path(os.environ["RUN"])
    seconds = verify(args.case, run, args.plan)
    print(
        json.dumps(report(run, partition=bool(args.partition)), indent=2, sort_keys=True)
        if args.report or args.partition
        else seconds
    )
