"""Sequential four-depth Kingston acquisition through the approved-run account lock."""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import io
import json
import logging
import math
import os
import re
import sys
import time
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from functools import partial
from pathlib import Path
from types import MappingProxyType
from typing import Any, NamedTuple

import ibm_account
import kingston_windows as kw
import parallel
from kingston_windows import BACKEND, CAP, DELAY, LIMIT, RESERVE, SHOTS, WIDTH, WINDOWS, Refusal, require

PLAN = "14b23ced717c42d9e8e7983662327563b360fbdfa00edf31f4614ff3d00c6490"
ROOT = Path(__file__).resolve().parents[1]
POLICY: dict[str, Any] = dict(
    backend=BACKEND,
    shots=SHOTS,
    windows=WINDOWS,
    width=WIDTH,
    max_execution_seconds=LIMIT,
    max_total_execution_seconds=CAP,
    reserve_seconds=RESERVE,
    rep_delay=DELAY,
    scheduler_timing=True,
    maximum_union_risk=0.05,
    minimum_idle_seconds=15,
    minimum_window_seconds=kw.MIN_WIDTH,
    twirl=False,
    dd=False,
    init_qubits=True,
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def archive_digest(directory: Path) -> str:
    with (directory / "reference.qpy").open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


class CircuitBank(NamedTuple):
    """One verified QPY load owns its templates and static instruction support."""

    templates: Mapping[str, Any]
    probe: Any


def reference(folder: Path) -> tuple[dict[str, Any], CircuitBank, bytes]:
    from qiskit import qpy

    raw = (folder / "plan.json").read_bytes()
    require(sha(raw) == PLAN, "four-depth plan digest")
    plan = json.loads(raw)
    data = (folder / "reference.qpy").read_bytes()
    require(sha(data) == plan["reference_qpy_sha256"], "four-depth QPY digest")
    circuits = qpy.load(io.BytesIO(data))
    bank = {q.name: q for q in circuits}
    require(len(circuits) == len(bank) == WIDTH and plan["shots"] == WINDOWS * WIDTH * SHOTS, "exposure")
    for block in blocks(plan):
        require({row["template_id"] for row in block} == bank.keys(), "circuit membership")
    return plan, CircuitBank(MappingProxyType(bank), support(bank)), data


def blocks(plan: dict[str, Any]) -> list[list[dict[str, Any]]]:
    rows = plan["pubs"]
    require(len(rows) == WINDOWS * WIDTH, "incomplete series")
    return [rows[i : i + WIDTH] for i in range(0, len(rows), WIDTH)]


def compile_one(circuit: Any, *, target: Any) -> float:
    from qiskit import transpile

    import live_run as live

    compiled = transpile(
        circuit,
        target=target,
        initial_layout=list(range(circuit.num_qubits)),
        routing_method="none",
        optimization_level=0,
        num_processes=1,
    )
    require(
        compiled == circuit and compiled.cregs == circuit.cregs and compiled.clbits == circuit.clbits,
        "fresh compile differs",
    )
    duration = float(live.duration_s(compiled, target))
    require(math.isfinite(duration) and duration > 0, "missing duration")
    return duration


def client_versions() -> dict[str, str]:
    """Bind the client stack without importing the SDK in the pre-send subprocess."""
    from importlib.metadata import version

    packages = (
        "qiskit",
        "qiskit-aer",
        "qiskit-ibm-runtime",
        "rustworkx",
        "numpy",
        "scipy",
        "sympy",
        "ibm-cloud-sdk-core",
        "ibm-platform-services",
        "ibm-quantum-schemas",
        "samplomatic",
        "qiskit-mitigation",
        "pydantic",
        "requests",
        "urllib3",
    )
    return {"python": sys.version.split()[0], **{pkg: version(pkg) for pkg in packages}}


def source_hashes() -> dict[str, str]:
    paths = [
        Path(__file__),
        ROOT / "scripts/approved_run.sh",
        ROOT / "packaging/kingston-client.conf",
        *(
            ROOT / "gororoba_quantum" / f"{name}.py"
            for name in ("ibm_account", "live_run", "kingston_windows", "parallel", "qpu_planning")
        ),
    ]
    return {p.name: sha(p.read_bytes()) for p in paths}


def operations(circuit: Any) -> dict[Any, Any]:
    """Collect distinct static instructions with the same key as live.target_violations."""
    import live_run as live

    wires = {q: i for i, q in enumerate(circuit.qubits)}
    seen = {}
    for op in circuit.data:
        require(not op.is_control_flow(), "nonstatic circuit")
        if op.name != "barrier":
            args = tuple(wires[q] for q in op.qubits)
            params = tuple((type(v), v) for v in live._params(op))
            seen[(op.name, args, params)] = op
    return seen


def support(bank: dict[str, Any]) -> Any:
    from qiskit import QuantumCircuit

    merged: dict[Any, Any] = {}
    for group in parallel.ordered_map(operations, list(bank.values())):
        merged.update(group)
    probe = QuantumCircuit(max(q.num_qubits for q in bank.values()), 1)
    for (_, args, _), op in merged.items():
        probe.append(op.operation, list(args), [0] if op.name == "measure" else [])
    return probe


def require_current(calibration: str, remaining: int, shot_loop_seconds: float = 0.0) -> None:
    """Even zero queue delay must leave room for every remaining window and pause."""
    require(1 <= remaining <= WINDOWS, "window count")
    require(math.isfinite(shot_loop_seconds) and shot_loop_seconds >= 0, "invalid scheduled duration")
    window = max(kw.MIN_WIDTH, shot_loop_seconds / WINDOWS)
    minimum = remaining * window + (remaining - 1) * POLICY["minimum_idle_seconds"]
    age = datetime.now(UTC) - kw.instant(calibration)
    require(timedelta(0) <= age < timedelta(seconds=7200 - minimum), "expired calibration or insufficient time")


def fresh(
    service: Any, plan: dict[str, Any], bank: CircuitBank, remaining: int = WINDOWS, shot_loop_seconds: float = 0.0
) -> tuple[Any, dict[str, Any]]:
    import live_run as live
    import qpu_planning

    snap = live.take_snapshot(service, BACKEND, (0, 1, 2, 3, 4, 16))
    require(snap.operational and snap.status_msg == "active" and snap.backend.name == BACKEND, "backend unavailable")
    require_current(snap.calibration, remaining, shot_loop_seconds)
    target = snap.backend.target
    config = snap.backend.configuration()
    ceiling = getattr(config, "max_experiments", None)
    require(
        WIDTH * SHOTS <= live.MAX_JOB_EXECUTIONS
        and (ceiling is None or ceiling >= WIDTH)
        and not qpu_planning.shot_ceiling_violations(snap.backend, SHOTS),
        "backend capacity",
    )
    require(qpu_planning.repetition_delay(snap.backend, DELAY) == DELAY, "unsupported repetition delay")
    health = kw.screen(snap.properties, plan["sources"])
    circuits = [bank.probe]
    require(not any(live.compiled_violations(q, snap) for q in circuits), "excluded instruction or wire")
    live.check_target_matches_properties(circuits, target, snap.properties, "Kingston")
    values = live.calibration_values(circuits, target, snap.properties)
    return snap, {
        "instance_sha256_12": live._instance_hash(service),
        "calibration": snap.calibration,
        "values": values,
        "health": health,
        "delay_range": list(config.rep_delay_range),
    }


def quota(service: Any, instance: str, charges: list[int]) -> dict[str, Any]:
    import live_run as live

    require(service.jobs(limit=1, pending=True, instance=service.active_instance()) == [], "pending instance job")
    usage = service.usage()
    require(
        live._instance_hash(service) == instance
        and usage["instance_id"] == service.active_instance()
        and usage["usage_limit_seconds"] == 600
        and usage["usage_limit_reached"] is False,
        "instance or quota",
    )
    remaining = usage["usage_remaining_seconds"]
    return {"remaining": remaining, "reserved": kw.reserve(charges, remaining), "settled": sum(charges)}


def sampler_for(backend: Any, tags: list[str], *, shots: int = SHOTS, limit: int = LIMIT) -> Any:
    import live_run as live

    sampler = live.configure_sampler(backend, "static", False, None, tags, shots, limit, rep_delay=DELAY)
    sampler.options.twirling.enable_gates = False
    sampler.options.twirling.enable_measure = False
    sampler.options.dynamical_decoupling.enable = False
    sampler.options.execution.init_qubits = True
    return sampler


def compare_item(task: tuple[Any, Any]) -> bool:
    item, circuit = task
    return bool(
        type(item).__name__ == "CircuitItem"
        and item.shape == ()
        and item.circuit_arguments.shape == (0,)
        and item.circuit.name == circuit.name
        and item.circuit.global_phase == circuit.global_phase
        and item.circuit.qregs == circuit.qregs
        and item.circuit.qubits == circuit.qubits
        and item.circuit.clbits == circuit.clbits
        and item.circuit.data == circuit.data
        and item.circuit.cregs == circuit.cregs
    )


def check_program(
    program: Any, circuits: list[Any], tags: list[str], *, width: int = WIDTH, shots: int = SHOTS, limit: int = LIMIT
) -> None:
    require(program.meas_level == "classified", "measurement level")
    post = program.passthrough_data["post_processor"]
    opts = post["options"]
    execution = opts["execution"]
    require(
        len(program.items) == len(circuits) == width and program.shots == post["shots"] == shots, "provider exposure"
    )
    require(
        post["twirling"] is False
        and post["meas_type"] == "classified"
        and opts["twirling"]["enable_gates"] is False
        and opts["twirling"]["enable_measure"] is False
        and opts["max_execution_time"] == limit
        and execution["scheduler_timing"] is True
        and execution["stretch_values"] is False
        and execution["rep_delay"] == DELAY
        and execution["init_qubits"] is True
        and opts["dynamical_decoupling"]["enable"] is False
        and opts["environment"]["job_tags"] == tags,
        "provider options",
    )
    require(post["circuits_metadata"] == [q.metadata for q in circuits], "provider metadata")
    require(
        all(parallel.ordered_map(compare_item, list(zip(program.items, circuits, strict=True)))),
        "provider circuit order",
    )


def prepare_block(
    bank: Mapping[str, Any], block: list[dict[str, Any]], backend: Any, tags: list[str]
) -> tuple[Any, list[Any]]:
    from qiskit_ibm_runtime.executor_sampler.prepare import prepare

    sampler = sampler_for(backend, tags)
    circuits = [bank[row["template_id"]].copy(name=row["pub_name"]) for row in block]
    program, options = prepare(circuits, sampler.options, backend=backend)
    require(
        options.max_execution_time == LIMIT
        and options.execution.rep_delay == DELAY
        and options.execution.scheduler_timing is True
        and options.environment.job_tags == tags,
        "executor options",
    )
    check_program(program, circuits, tags)
    return sampler, circuits


def make_plan(service: Any, plan: dict[str, Any], bank: CircuitBank) -> tuple[Any, dict[str, Any]]:
    require(BACKEND in {b.name for b in service.backends()}, "Kingston not accessible")
    snap, target = fresh(service, plan, bank)
    durations = parallel.ordered_map(partial(compile_one, target=snap.backend.target), list(bank.templates.values()))
    seconds = (sum(durations) + WIDTH * DELAY) * SHOTS
    require(kw.MIN_WIDTH <= seconds < LIMIT, "shot loop outside envelope")
    shot_loop_seconds = round(seconds * WINDOWS, 9)
    require_current(target["calibration"], WINDOWS, shot_loop_seconds)
    binding = {
        "policy": POLICY,
        "plan_sha256": PLAN,
        "qpy_sha256": plan["reference_qpy_sha256"],
        "source": source_hashes(),
        "dependencies": client_versions(),
        "target": target,
        "shot_loop_seconds": shot_loop_seconds,
    }
    return snap, binding


def verify_approval(directory: Path, digest: str, binding: dict[str, Any]) -> None:
    import live_run as live

    require(re.fullmatch("[a-f0-9]{64}", digest), "noncanonical digest")
    require(sha((directory / "plan.json").read_bytes()) == PLAN, "approved manifest changed")
    planned, errors = live._read_approved(directory, digest)
    require(not errors and planned is not None and planned["binding"] == binding, "approved plan changed")
    require(not (directory / live.APPROVAL_CONSUMED_FILE).exists(), "spent approval")
    require(archive_digest(directory) == binding["qpy_sha256"], "approved QPY changed")


def held_lock() -> Path:
    """Require the inherited descriptor of the default account wrapper."""
    state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "gororoba-quantum"
    lock_dir = Path(os.environ.get("GOROROBA_IBM_LOCK_DIR") or state).resolve()
    lock = lock_dir / f"ibm-submit-{sha(b'')[:16]}.lock"
    require(
        not ibm_account.account_name() and not lock.is_symlink() and os.path.samestat(lock.stat(), os.fstat(9)),
        "approved runner lock",
    )
    with lock.open("rb") as probe:
        try:
            fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            pass
        else:
            raise Refusal("wrapper lock absent")
    fcntl.flock(9, fcntl.LOCK_EX | fcntl.LOCK_NB)
    return lock_dir


def executor_inputs(job: Any) -> dict[str, Any]:
    """Read the SDK job response once, before RuntimeDecoder drops two execution options."""
    from qiskit_ibm_runtime import RuntimeDecoder

    adapter = job._api_client._api.program_job(job.job_id())
    with adapter.session.get(adapter.get_url("self"), params={}, headers=adapter._HEADER_JSON_ACCEPT) as response:
        response.raise_for_status()
        wire = response.json()
        params = wire["params"]
        require(wire["id"] == job.job_id() and params["schema_version"] == "v2.0", "executor schema")
        options = params["options"]
        require(
            options["scheduler_timing"] is True
            and options["stretch_values"] is False
            and options["init_qubits"] is True
            and options["rep_delay"] == DELAY
            and not options.get("experimental"),
            "wire settings",
        )
        decoded: dict[str, Any] = response.json(cls=RuntimeDecoder)["params"]
        return decoded


def receipt(
    service: Any,
    run: Path,
    entry: dict[str, Any],
    circuits: list[Any],
    block: list[dict[str, Any]],
    sources: list[dict[str, Any]],
    target: dict[str, Any],
    previous: str | None,
) -> dict[str, Any]:
    import live_run as live

    job = service.job(entry["job_id"])
    require(
        job.job_id() == entry["job_id"] and job.backend().name == BACKEND and sorted(job.tags) == sorted(entry["tags"]),
        "job identity",
    )
    result = job.result(timeout=600)
    require(str(job.status()) == "DONE", "nonterminal or failed job")
    raw = live.write_raw_result(run, entry["job_id"], job, result, [r["pub_name"] for r in block])
    entry["raw"] = raw
    usage = live.wait_for_usage(job, WIDTH, SHOTS)
    require(usage["usage_status"] == "final" and usage["job_status"] == "DONE", "unsettled job")
    entry["final_charge"] = usage["qpu_charge_time_seconds"]
    value = Decimal(entry["final_charge"])
    require(
        value.is_finite() and value == value.to_integral_value() and 2 <= value <= LIMIT,
        "nonintegral or excessive charge",
    )
    charge = int(value)
    latest = live.snapshot_metrics(run, entry["job_id"], job)
    payload = (run / raw["directory"] / latest).read_bytes()
    entry["metrics_sha256"] = sha(payload)
    metrics = json.loads(payload)
    entry["metrics"] = latest
    metadata = live._jsonable(result.metadata)
    window = kw.window(metrics, metadata, target["calibration"], previous, charge)
    chunk = metadata["executor"]["chunk_timing"][0]
    for props in [
        job.properties(),
        *(job.backend().properties(refresh=True, datetime=kw.instant(chunk[key])) for key in ("start", "stop")),
    ]:
        require(
            props is not None
            and live.same_calibration_instant(props.last_update_date.isoformat(), target["calibration"]),
            "execution calibration",
        )
    inputs = executor_inputs(job)
    executor = inputs["options"]
    actual = executor.execution
    require(
        actual.init_qubits is True
        and actual.rep_delay == DELAY
        and not actual.stretch_values
        and not executor.experimental,
        "executor settings",
    )
    program = inputs["quantum_program"]
    check_program(program, circuits, entry["tags"])
    options = program.passthrough_data["post_processor"]["options"]
    require(metadata["shots"] == SHOTS and metadata["options"] == live._jsonable(options), "result options")
    require(
        all(r.metadata["circuit_metadata"] == q.metadata for r, q in zip(result, circuits, strict=True)),
        "result metadata",
    )
    require(all((live.scheduled_duration(r)[0] or 0) > 0 for r in result), "scheduler timing")
    entry["options_sha256"] = sha(json.dumps(metadata["options"], sort_keys=True).encode())
    counts = kw.check_counts(block, sources, result)
    return window | counts


def check_balance(before: dict[str, Any], after: dict[str, Any], charge: int = 0) -> None:
    """Require continuity between quota reads, including the idle interval."""
    require(Decimal(str(after["remaining"])) == Decimal(str(before["remaining"])) - charge, "unmatched debit")


def execute(
    service: Any, bank: CircuitBank, plan: dict[str, Any], record: dict[str, Any], run: Path, args: Any
) -> None:
    import live_run as live

    lock_dir = held_lock()
    binding = record["binding"]
    target = binding["target"]
    owner = args.reviewed_record
    dry = args.approved_record
    verify_approval(owner, args.reviewed_sha256, binding)
    verify_approval(dry, args.approved_record_sha256, binding)
    require(
        args.reviewed_sha256 != args.approved_record_sha256 and owner.resolve() != dry.resolve(),
        "independent reviewed record required",
    )
    marker = lock_dir / "ibm-kingston-reserved.json"
    require(not marker.exists(), "outstanding Kingston reservation")
    submission: dict[str, Any] = {
        "complete": False,
        "jobs": [],
        "reviewed_sha256": args.reviewed_sha256,
        "approved_sha256": args.approved_record_sha256,
    }
    record["submission"] = submission
    record["state"] = "submitting"
    windows: list[dict[str, Any]] = []
    charges: list[int] = []

    balance = record["budget"]
    reservation: dict[str, Any] = {}

    def check_reservation() -> None:
        require(not marker.is_symlink() and json.loads(marker.read_bytes()) == reservation, "lost reservation")

    def checkpoint() -> None:
        live.write_json(run, record)

    for i, block in enumerate(blocks(plan)):
        tags = live._recovery_tags(run.name, BACKEND, "static", i, WINDOWS, block, binding["qpy_sha256"])
        entry: dict[str, Any] = {"epoch": i, "tags": tags, "state": "checking", "names": [r["pub_name"] for r in block]}
        submission["jobs"].append(entry)
        if i:
            require_current(target["calibration"], WINDOWS - i, binding["shot_loop_seconds"])
            time.sleep(POLICY["minimum_idle_seconds"])
        snapshot, current = fresh(service, plan, bank, WINDOWS - i, binding["shot_loop_seconds"])
        require(
            current == target and current["health"]["lower"] <= current["health"]["upper"] <= 0.05,
            "calibration or readout changed",
        )
        sampler, circuits = prepare_block(bank.templates, block, snapshot.backend, tags)
        entry["snapshot_at"] = snapshot.fetched_at
        require(held_lock() == lock_dir and source_hashes() == binding["source"], "lost lock or changed implementation")
        entry["budget"] = quota(service, target["instance_sha256_12"], charges)
        check_balance(balance, entry["budget"])
        require_current(target["calibration"], WINDOWS - i, binding["shot_loop_seconds"])
        checkpoint()
        live.pre_send_check(args, record, run, f"window-{i}", None, checkpoint)
        require(held_lock() == lock_dir and source_hashes() == binding["source"], "lock or implementation changed")
        require_current(target["calibration"], WINDOWS - i, binding["shot_loop_seconds"])
        entry["budget"] = quota(service, target["instance_sha256_12"], charges)
        check_balance(balance, entry["budget"])
        require_current(target["calibration"], WINDOWS - i, binding["shot_loop_seconds"])
        if i == 0:
            verify_approval(owner, args.reviewed_sha256, binding)
            verify_approval(dry, args.approved_record_sha256, binding)
            require_current(target["calibration"], WINDOWS, binding["shot_loop_seconds"])
            record["approval_consumed"] = live.consume_approval(dry, run.name)
            live.consume_approval(owner, run.name)
            live.consume_approval(lock_dir, run.name, f"kingston-{args.reviewed_sha256}.json")
            reservation = live.consume_approval(
                lock_dir,
                run.name,
                marker.name,
                {"reserved": CAP, "reviewed": args.reviewed_sha256, "instance": target["instance_sha256_12"]},
            )
        check_reservation()
        entry["state"] = "attempted"
        checkpoint()
        require_current(target["calibration"], WINDOWS - i, binding["shot_loop_seconds"])
        job_id = sampler.run(circuits).job_id()
        require(
            isinstance(job_id, str)
            and re.fullmatch("[a-z0-9]{20}", job_id)
            and all(e.get("job_id") != job_id for e in submission["jobs"]),
            "invalid job identity",
        )
        entry.update(job_id=job_id, state="accepted")
        record["state"] = "partially_submitted"
        checkpoint()
        evidence = receipt(
            service, run, entry, circuits, block, plan["sources"], target, windows[-1]["finished"] if windows else None
        )
        check_reservation()
        windows.append(evidence)
        charges.append(evidence["charge"])
        entry.update(receipt=evidence, state="settled")
        checkpoint()
        entry["after"] = quota(service, target["instance_sha256_12"], charges)
        check_balance(entry["budget"], entry["after"], evidence["charge"])
        balance = entry["after"]
        checkpoint()
    check_reservation()
    submission["billing_settled"] = True
    submission["timing"] = timing(windows)
    submission["charge_seconds"] = sum(charges)
    submission["complete"] = True
    record["state"] = "submitted"
    checkpoint()
    live.consume_approval(
        lock_dir,
        run.name,
        f"kingston-complete-{args.reviewed_sha256}.json",
        {"record_sha256": sha((run / "record.json").read_bytes())},
    )


def timing(windows: list[dict[str, Any]]) -> dict[str, Any]:
    require(len(windows) == WINDOWS, "partial series")
    try:
        return {"eligible": True, "span_seconds": kw.span(windows)}
    except Refusal as error:
        return {"eligible": False, "reason": str(error)}


def release(run: Path) -> None:
    lock_dir = held_lock()
    check_record(run)
    record = json.loads((run / "record.json").read_bytes())
    require(record["state"] == "submitted", "incomplete release")
    marker = lock_dir / "ibm-kingston-reserved.json"
    require(not marker.is_symlink(), "invalid reservation path")
    held = json.loads(marker.read_bytes())
    digest = record["submission"]["reviewed_sha256"]
    require(
        re.fullmatch("[a-f0-9]{64}", digest)
        and held["reviewed"] == digest
        and held["run"] == run.name
        and held["reserved"] == CAP
        and held["instance"] == record["binding"]["target"]["instance_sha256_12"],
        "reservation mismatch",
    )
    saved = json.loads((lock_dir / f"kingston-complete-{digest}.json").read_bytes())
    require(
        saved["run"] == run.name and saved["record_sha256"] == sha((run / "record.json").read_bytes()),
        "changed completion",
    )
    settled = lock_dir / f"kingston-settled-{digest}.json"
    require(not settled.exists() and not settled.is_symlink(), "existing settlement")
    marker.rename(settled)


def audit_archive(task: tuple[Path, dict[str, Any], str, str | None]) -> bool:
    run, entry, calibration, previous = task
    ident = entry["job_id"]
    require(re.fullmatch("[a-z0-9]{20}", ident), "archive identity")
    directory = run / "raw" / ident
    require(not (run / "raw").is_symlink() and not directory.is_symlink(), "archive path")

    def read(name: str) -> bytes:
        file = directory / name
        require(not file.is_symlink() and file.is_file(), "missing archive")
        return file.read_bytes()

    index = json.loads(read("index.json"))
    acquisition = json.loads(read("acquisition-index.json"))
    raw = entry["raw"]
    files = raw["files"]
    require(
        index["job_id"] == ident
        and raw["directory"] == f"raw/{ident}"
        and files == index["files"]
        and acquisition == {"job_id": ident, "files": files},
        "archive index",
    )
    names = {f"pub_{i:02d}.json" for i in range(WIDTH)}
    payload = read("result_metadata.json")
    require(
        files.keys() == names | {"result_metadata.json"}
        and sha(payload) == files["result_metadata.json"]
        and all(sha(read(name)) == files[name] for name in names),
        "raw digest",
    )
    metadata = json.loads(payload)
    require(
        metadata["shots"] == SHOTS
        and sha(json.dumps(metadata["options"], sort_keys=True).encode()) == entry["options_sha256"],
        "archived settings",
    )
    latest = entry["metrics"]
    require(
        latest == index["metrics_latest"] and re.fullmatch(r"job_metrics(?:[.][0-9]+)?[.]json", latest), "metrics name"
    )
    hashes = dict(zip(index["metrics"], index["metrics_sha256"], strict=True))
    data = read(latest)
    require(sha(data) == hashes[latest] == entry["metrics_sha256"], "metrics digest")
    receipt = entry["receipt"]
    charge = receipt["charge"]
    require(charge == Decimal(entry["final_charge"]), "charge evidence")
    window = kw.window(json.loads(data), metadata, calibration, previous, charge)
    require(all(receipt[key] == value for key, value in window.items()), "archived timing")
    return True


def audit_controls(receipt: dict[str, Any]) -> None:
    require(
        461 <= receipt["minimum_correct"] <= SHOTS
        and receipt["physical_sign"] == "withheld pending readout bias qualification",
        "control evidence",
    )
    axes = receipt["conditional_axes"]
    retained = receipt["kept"]
    for bit in (0, 1):
        for depth in (0, 1, 4, 16):
            key = f"b{bit}-n{depth}"
            require(
                all(384 <= retained[key][a] <= SHOTS and -1 <= axes[key][a] <= 1 for a in "xy")
                and math.hypot(axes[key]["x"], axes[key]["y"]) >= 0.65,
                "axis evidence",
            )
    require(receipt["conditional_phase"] == [kw.phase_diagnostic(axes, retained, b) for b in (0, 1)], "phase evidence")


def check_record(run: Path) -> None:
    """Audit the dry record, each prefix before dispatch, and the final settlement."""
    record = json.loads((run / "record.json").read_bytes())
    binding = record["binding"]
    require(binding["policy"] == POLICY and binding["source"] == source_hashes(), "policy or source")
    require(sha((run / "plan.json").read_bytes()) == binding["plan_sha256"] == PLAN, "manifest")
    require(archive_digest(run) == binding["qpy_sha256"], "archive")
    require(binding["target"]["health"]["lower"] <= binding["target"]["health"]["upper"] <= 0.05, "readout")
    kw.reserve([], record["budget"]["remaining"])
    calibration = binding["target"]["calibration"]
    require(binding["dependencies"] == client_versions(), "changed dependencies")
    if record["state"] == "planned":
        require_current(calibration, WINDOWS, binding["shot_loop_seconds"])
        require("submission" not in record, "spent plan")
        return
    sub = record["submission"]
    jobs = sub["jobs"]
    complete = record["state"] == "submitted"
    require(1 <= len(jobs) <= WINDOWS and sub["complete"] is complete, "series size")
    if not complete:
        require(
            record["state"] in {"submitting", "partially_submitted"} and jobs[-1]["state"] == "checking",
            "unexpected state",
        )
    settled = jobs if complete else jobs[:-1]
    charges: list[int] = []
    balance = record["budget"]
    require(len({j["job_id"] for j in settled}) == len(settled), "duplicate job")
    for i, entry in enumerate(settled):
        check_balance(balance, entry["budget"])
        require(entry["epoch"] == i and entry["state"] == "settled", "order")
        require(kw.reserve(charges, entry["budget"]["remaining"]) == entry["budget"]["reserved"], "reservation")
        charges.append(entry["receipt"]["charge"])
        check_balance(entry["budget"], entry["after"], charges[-1])
        balance = entry["after"]
        audit_controls(entry["receipt"])
        require(kw.reserve(charges, entry["after"]["remaining"]) == entry["after"]["reserved"], "settlement")
    if not complete:
        require_current(calibration, WINDOWS - len(charges), binding["shot_loop_seconds"])
        current = jobs[-1]
        check_balance(balance, current["budget"])
        require(
            current["epoch"] == len(charges)
            and kw.reserve(charges, current["budget"]["remaining"]) == current["budget"]["reserved"]
            and kw.instant(current["snapshot_at"]) >= kw.instant(binding["target"]["calibration"]),
            "current admission",
        )
    if complete:
        require(
            all(
                parallel.ordered_map(
                    audit_archive,
                    [
                        (run, j, calibration, jobs[i - 1]["receipt"]["finished"] if i else None)
                        for i, j in enumerate(jobs)
                    ],
                )
            ),
            "receipt archive",
        )
        require(
            sub["billing_settled"] is True
            and sum(charges) == sub["charge_seconds"]
            and timing([j["receipt"] for j in jobs]) == sub["timing"],
            "final totals",
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--kingston-series", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reviewed-record", type=Path)
    parser.add_argument("--reviewed-sha256")
    parser.add_argument("--submit", action="store_true")
    parser.add_argument("--approved-record", type=Path)
    parser.add_argument("--approved-record-sha256")
    parser.add_argument("--pre-send-check")
    for name, value in (
        ("max-execution-seconds", LIMIT),
        ("max-total-execution-seconds", CAP),
        ("reserve-seconds", RESERVE),
    ):
        parser.add_argument("--" + name, type=int, choices=[value], required=True)
    args = parser.parse_args(argv)
    if bool(args.reviewed_record) != bool(args.reviewed_sha256):
        parser.error("the reviewed record and digest travel together")
    if args.submit:
        if not all((args.reviewed_record, args.approved_record, args.approved_record_sha256, args.pre_send_check)):
            parser.error("submission requires reviewed and binding records, digests and a pre-send check")
    elif args.approved_record or args.approved_record_sha256 or args.pre_send_check:
        parser.error("submission-only flags on dry run")
    logging.disable(logging.CRITICAL)
    try:
        require(not ibm_account.account_name(), "default account only")
        if args.submit:
            held_lock()
        import live_run as live

        plan, bank, data = reference(args.kingston_series)
        service = ibm_account.open_service()
        snap, binding = make_plan(service, plan, bank)
        target = binding["target"]
        budget = quota(service, target["instance_sha256_12"], [])
        run = args.out / datetime.now(UTC).strftime("%Y-%m-%dT%H%M%S.%fZ")
        run.mkdir(parents=True, exist_ok=False, mode=0o700)
        record = {
            "started": run.name,
            "state": "checking",
            "binding": binding,
            "budget": budget,
            "snapshot_at": snap.fetched_at,
        }
        live._replace_atomically(run / "reference.qpy", lambda handle: handle.write(data), "wb")
        data = b""  # Release the QPY buffer before preparing the first window.
        live._write_once_atomically(run / "plan.json", (args.kingston_series / "plan.json").read_text())
        require(sha((run / "plan.json").read_bytes()) == PLAN, "changed plan")
        live.write_json(run, record)
        require(target["health"]["lower"] <= target["health"]["upper"] <= 0.05, "readout risk exceeds five percent")
        if args.reviewed_record:
            verify_approval(args.reviewed_record, args.reviewed_sha256, binding)
        if args.submit:
            try:
                execute(service, bank, plan, record, run, args)
            except Exception as error:
                record["failure"] = str(error) if isinstance(error, Refusal) else type(error).__name__
                record["state"] = (
                    "interrupted"
                    if (args.approved_record / live.APPROVAL_CONSUMED_FILE).exists()
                    else "approval_required"
                )
                live.write_json(run, record)
                raise
        else:
            for i, block in enumerate(blocks(plan)):
                prepare_block(
                    bank.templates,
                    block,
                    snap.backend,
                    live._recovery_tags(run.name, BACKEND, "static", i, WINDOWS, block, binding["qpy_sha256"]),
                )
            require_current(target["calibration"], WINDOWS, binding["shot_loop_seconds"])
            record["state"] = "planned"
            live.write_json(run, record)
        return 0
    except Refusal as error:
        print(f"Kingston withheld: {error}", file=sys.stderr)
    except Exception as error:
        print(f"Kingston stopped: {type(error).__name__}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--check-case"]:
        check_record(Path(os.environ["RUN"]))
    elif sys.argv[1:] == ["--release-settled"]:
        release(Path(os.environ["RUN"]))
    else:
        sys.exit(main())
