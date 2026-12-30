"""One fixed Kingston phase-versus-wait acquisition under approved_run.sh."""

from __future__ import annotations

import argparse
import io
import json
import logging
import math
import os
import re
import sys
from datetime import UTC, datetime
from decimal import Decimal
from functools import partial
from pathlib import Path
from typing import Any

import kingston_contrast as kc
import kingston_series as ks
import live_run as live
import parallel
import qpu_planning
from kingston_windows import BACKEND, DELAY, RESERVE, Refusal, instant, require

LIMIT = 25
CHECK = '"$PYTHON" -B -W error kingston_focus.py --check-case'
MARKER = "ibm-kingston-reserved.json"
POLICY = dict(
    backend=BACKEND,
    shots=kc.SHOTS,
    width=kc.WIDTH,
    maximum=LIMIT,
    reserve=RESERVE,
    rep_delay=DELAY,
    qpy=kc.DIGEST,
    paths=[list(path) for path in kc.PATHS],
    primary=kc.REGS[0],
    order=kc.ORDER,
)


def sources() -> dict[str, str]:
    return ks.source_hashes() | {
        p.name: ks.sha(p.read_bytes()) for p in (Path(__file__), Path(ks.__file__), Path(kc.__file__))
    }


def current(calibration: str) -> None:
    age = (datetime.now(UTC) - instant(calibration)).total_seconds()
    require(0 <= age < 7200 - LIMIT, "expired calibration")


def quota(service: Any, instance: str, minimum: int) -> float:
    require(service.jobs(limit=1, pending=True, instance=service.active_instance()) == [], "pending job")
    u = service.usage()
    plans = [i["plan"] for i in service.instances() if i["crn"] == service.active_instance()]
    require(plans == ["open"], "Open Plan entitlement")
    require(
        live._instance_hash(service) == instance
        and u["instance_id"] == service.active_instance()
        and u["usage_limit_seconds"] == 600
        and u["usage_limit_reached"] is False,
        "Open Plan instance",
    )
    r = u["usage_remaining_seconds"]
    require(type(r) in (int, float) and math.isfinite(r) and minimum <= r <= 600, "quota")
    return float(r)


def health(props: Any) -> dict[str, Any]:
    from scipy.stats import binom

    cells: list[tuple[int, int, float]] = [
        (wire, b, props.qubit_property(wire, key)[0])
        for path in kc.PATHS
        for wire in path
        for b, key in enumerate(("prob_meas1_prep0", "prob_meas0_prep1"))
    ]
    rates = [v for _, _, v in cells]
    require(all(type(v) in (float, int) and 0 <= v <= 1 for v in rates), "readout rates")
    risk = float(2 * binom.sf(kc.SHOTS - kc.MINIMUM, kc.SHOTS, rates).sum())
    require(risk <= 0.05, "assignment risk")
    return dict(cells=[list(c) for c in cells], risk=risk, worst=list(cells[rates.index(max(rates))]))


def paired(durations: dict[str, float]) -> None:
    require(set(durations) == set(kc.ORDER) and all(math.isfinite(t) and t > 0 for t in durations.values()), "duration")
    for name, t in durations.items():
        parts = name.split("-")
        if parts[4] == "1":
            parts[4] = "0"
            require(abs(t - durations["-".join(parts)]) < 1e-15, "unmatched CZ and wait durations")


def snapshot(service: Any, circuits: list[Any]) -> tuple[Any, dict[str, Any]]:
    snap = live.take_snapshot(service, BACKEND, (0, 1, 2, 3, 4, 16))
    current(snap.calibration)
    backend = snap.backend
    target = backend.target
    require(snap.operational and snap.status_msg == "active" and backend.name == BACKEND, "unavailable")
    require(
        math.isclose(target.dt, 4e-9)
        and 17 % target.granularity == 0
        and 17 >= target.min_length
        and all(
            math.isclose(target["cz"][path[:2]].duration, 68e-9)
            and math.isclose(target["sx"][(path[0],)].duration, 32e-9)
            for path in kc.PATHS
        ),
        "gate clock",
    )
    ceiling = getattr(backend.configuration(), "max_experiments", None)
    require(
        (ceiling is None or ceiling >= kc.WIDTH)
        and kc.WIDTH * kc.SHOTS <= live.MAX_JOB_EXECUTIONS
        and not qpu_planning.shot_ceiling_violations(backend, kc.SHOTS)
        and qpu_planning.repetition_delay(backend, DELAY) == DELAY,
        "capacity or delay",
    )
    report = health(snap.properties)
    probe = ks.support({q.name: q for q in circuits})
    require(not live.compiled_violations(probe, snap), "excluded wire or operation")
    live.check_target_matches_properties([probe], target, snap.properties, "Kingston")
    return backend, dict(
        instance=live._instance_hash(service),
        calibration=snap.calibration,
        values=live.calibration_values(circuits, target, snap.properties),
        health=report,
    )


def check_program(program: Any, circuits: list[Any], tags: list[str]) -> None:
    ks.check_program(program, circuits, tags, width=kc.WIDTH, shots=kc.SHOTS, limit=LIMIT)


def prepare(backend: Any, circuits: list[Any], tags: list[str]) -> Any:
    from qiskit_ibm_runtime.executor_sampler.prepare import prepare as encode

    sampler = ks.sampler_for(backend, tags, shots=kc.SHOTS, limit=LIMIT)
    program, options = encode(circuits, sampler.options, backend=backend)
    require(
        options.max_execution_time == LIMIT
        and options.execution.scheduler_timing is True
        and options.execution.rep_delay == DELAY
        and options.environment.job_tags == tags,
        "executor options",
    )
    check_program(program, circuits, tags)
    return sampler


def approved(folder: Path, digest: str, binding: dict[str, Any]) -> None:
    require(re.fullmatch("[0-9a-f]{64}", digest), "review digest")
    prior, errors = live._read_approved(folder, digest)
    require(not errors and prior is not None and prior["binding"] == binding, "approval mismatch")
    require(
        ks.sha((folder / "reference.qpy").read_bytes()) == kc.DIGEST
        and not (folder / live.APPROVAL_CONSUMED_FILE).exists(),
        "changed bank or spent approval",
    )


def read_raw(folder: Path, name: str, digest: str) -> Any:
    path = folder / name
    require(not path.is_symlink(), "archive file")
    raw = path.read_bytes()
    require(ks.sha(raw) == digest, "raw digest")
    return json.loads(raw)


def decode(item_pair: tuple[int, str], *, folder: Path, hashes: dict[str, str]) -> tuple[str, int, dict[str, kc.Bits]]:
    import numpy as np

    i, name = item_pair
    file = f"pub_{i:02d}.json"
    row = read_raw(folder, file, hashes[file])
    require(row["pub_index"] == i and row["pub_name"] == name and set(row["registers"]) == set(kc.REGS), "raw order")
    duration = row["metadata"]["compilation"]["scheduler_timing"]["circuit_duration"]
    require(type(duration) is int and duration > 0, "scheduler timing")
    timing = row["metadata"]["compilation"]["scheduler_timing"]
    if "-read-" not in name:
        depth = int(name.split("-")[2])
        idle = name.split("-")[4] == "1"
        plays = [
            fields
            for line in timing["timing"].splitlines()
            if len(fields := line.split(",")) == 6 and fields[5] == "play"
        ]
        for wire, partner, *_ in kc.PATHS:
            pulses = sorted(
                int(fields[3])
                for fields in plays
                if fields[1:3] == [f"sx_{wire}", f"Qubit {wire}"] and fields[4] == "8"
            )
            require(len(pulses) == 2 and pulses[1] - pulses[0] == 8 + 17 * depth, "local pulse spacing")
            pair = {f"cz_{wire}_{partner}", f"cz_{partner}_{wire}"}
            expected = [] if idle else list(range(pulses[0] + 8, pulses[1], 17))
            for bit in (wire, partner):
                train = [v for v in plays if v[2] == f"Qubit {bit}" and v[1].startswith("cz_")]
                require(
                    all(v[1] in pair and v[4] == "17" for v in train) and sorted(int(v[3]) for v in train) == expected,
                    "CZ pulse train",
                )
    require(row["metadata"]["circuit_metadata"] == {"occurrence": name}, "occurrence")
    values: dict[str, kc.Bits] = {}
    for reg, item in row["registers"].items():
        bits = item["bitstrings"]
        require(
            item["num_bits"] == 6
            and item["num_shots"] == len(bits) == kc.SHOTS
            and all(isinstance(b, str) and len(b) == 6 for b in bits),
            "readout exposure",
        )
        digits = np.frombuffer("".join(bits).encode("ascii"), dtype=np.uint8).reshape(kc.SHOTS, 6)
        require(np.all((digits == 48) | (digits == 49)), "binary outcomes")
        values[reg] = np.packbits(digits - 48, axis=1)[:, 0] >> np.uint8(2)
    return name, duration, values


def receipt_data(run: Path, entry: dict[str, Any], calibration: str, loop: float) -> dict[str, Any]:
    ident = entry["job_id"]
    require(re.fullmatch("[a-z0-9]{20}", ident), "job identity")
    folder = run / "raw" / ident
    require(not folder.is_symlink() and not folder.parent.is_symlink(), "archive path")

    hashes = entry["raw"]["files"]
    require(entry["raw"]["directory"] == f"raw/{ident}", "raw directory")
    require(all(not (folder / file).is_symlink() for file in ("index.json", "acquisition-index.json")), "index path")
    require(
        set(hashes) == {"result_metadata.json", *(f"pub_{i:02d}.json" for i in range(kc.WIDTH))}, "archive coverage"
    )
    require(json.loads((folder / "acquisition-index.json").read_bytes()) == dict(job_id=ident, files=hashes), "index")
    latest = entry["metrics"]
    require(re.fullmatch(r"job_metrics(?:[.][0-9]+)?[.]json", latest), "metrics filename")
    index = json.loads((folder / "index.json").read_bytes())
    require(
        index["job_id"] == ident
        and index["files"] == hashes
        and index["metrics_latest"] == latest
        and dict(zip(index["metrics"], index["metrics_sha256"], strict=True))[latest] == entry["metrics_sha256"],
        "latest metrics",
    )
    metrics = read_raw(folder, latest, entry["metrics_sha256"])
    meta = read_raw(folder, "result_metadata.json", hashes["result_metadata.json"])
    require(
        meta["shots"] == kc.SHOTS
        and ks.sha(json.dumps(meta["options"], sort_keys=True).encode()) == entry["options_sha256"],
        "settings",
    )
    opts = meta["options"]
    ex = opts["execution"]
    require(
        opts["default_shots"] == kc.SHOTS
        and opts["max_execution_time"] == LIMIT
        and opts["environment"]["job_tags"] == tags(run.name)
        and ex["rep_delay"] == DELAY
        and ex["scheduler_timing"] is True
        and ex["init_qubits"] is True
        and ex["stretch_values"] is False
        and ex["meas_type"] == "classified"
        and opts["twirling"]["enable_gates"] is False
        and opts["twirling"]["enable_measure"] is False
        and opts["dynamical_decoupling"]["enable"] is False
        and not opts["experimental"],
        "archived execution policy",
    )
    verify_times(metrics, meta, calibration, entry["charge"], loop)
    rows = parallel.ordered_map(partial(decode, folder=folder, hashes=hashes), list(enumerate(kc.ORDER)))
    data = {name: values for name, _, values in rows}
    times = {name: duration for name, duration, _ in rows}
    paired(times)
    for name, duration in times.items():
        parts = name.split("-")
        if parts[6] != "read":
            depth = int(parts[2])
            parts[2] = parts[4] = "0"
            require(duration - times["-".join(parts)] == depth * 17, "scheduled depth")
    return kc.analyze(data)


def verify_times(metrics: dict[str, Any], meta: dict[str, Any], calibration: str, charge: int, loop: float) -> None:
    usage = metrics["usage"]
    require(
        usage["status"] == "complete"
        and type(usage["qpu_charge_time_seconds"]) in (int, float)
        and usage["qpu_charge_time_seconds"] == charge
        and 1 <= math.floor(loop) <= charge <= LIMIT,
        "settlement",
    )
    created, running, finished = (instant(metrics["timestamps"][k]) for k in ("created", "running", "finished"))
    chunks = meta["executor"]["chunk_timing"]
    require(len(chunks) == 1, "split job")
    chunk = chunks[0]
    start, stop = instant(chunk["start"]), instant(chunk["stop"])
    origin = instant(calibration)
    require(
        origin <= created <= running <= start < stop <= finished
        and (finished - origin).total_seconds() <= 7200
        and (kc.WIDTH * DELAY + 68e-9 * sum(int(n.split("-")[2]) for n in kc.ORDER)) * kc.SHOTS
        <= (stop - start).total_seconds()
        and charge <= math.ceil((finished - running).total_seconds()),
        "execution clock",
    )
    parts = chunk["parts"]
    require(
        len(parts) == kc.WIDTH
        and all(type(p["idx_item"]) is int and type(p["size"]) is int and p["size"] == 1 for p in parts)
        and {p["idx_item"] for p in parts} == set(range(kc.WIDTH)),
        "chunk coverage",
    )


def collect(service: Any, run: Path, record: dict[str, Any], circuits: list[Any]) -> None:
    entry = record["submission"]
    ident = entry["job_id"]
    job = service.job(ident)
    require(
        job.job_id() == ident and job.backend().name == BACKEND and sorted(job.tags) == sorted(record["tags"]), "job"
    )
    result = job.result(timeout=600)
    require(str(job.status()) == "DONE", "job status")
    entry["raw"] = live.write_raw_result(run, ident, job, result, kc.ORDER)
    live.write_json(run, record)
    usage = live.wait_for_usage(job, kc.WIDTH, kc.SHOTS)
    require(usage["usage_status"] == "final" and usage["job_status"] == "DONE", "usage")
    seconds = Decimal(usage["qpu_charge_time_seconds"])
    require(seconds.is_finite() and seconds == seconds.to_integral_value() and 1 <= seconds <= LIMIT, "charge")
    latest = live.snapshot_metrics(run, ident, job)
    entry.update(
        charge=int(seconds), metrics=latest, metrics_sha256=ks.sha((run / "raw" / ident / latest).read_bytes())
    )
    live.write_json(run, record)
    params = ks.executor_inputs(job)
    options_received = params["options"]
    actual = options_received.execution
    require(
        actual.init_qubits is True
        and actual.rep_delay == DELAY
        and not actual.stretch_values
        and not options_received.experimental,
        "executor settings",
    )
    program = params["quantum_program"]
    check_program(program, circuits, record["tags"])
    options = program.passthrough_data["post_processor"]["options"]
    metadata = live._jsonable(result.metadata)
    require(metadata["options"] == live._jsonable(options) and len(result) == kc.WIDTH, "result options")
    require(
        all(item.metadata["circuit_metadata"] == q.metadata for item, q in zip(result, circuits, strict=True)),
        "metadata",
    )
    entry["options_sha256"] = ks.sha(json.dumps(metadata["options"], sort_keys=True).encode())
    target = record["binding"]["target"]
    entry["remaining"] = quota(service, target["instance"], RESERVE)
    verify_debit(record)
    (chunk,) = metadata["executor"]["chunk_timing"]
    for props in [
        job.properties(),
        *(job.backend().properties(refresh=True, datetime=instant(chunk[k])) for k in ("start", "stop")),
    ]:
        require(
            props is not None
            and live.same_calibration_instant(props.last_update_date.isoformat(), target["calibration"]),
            "calibration",
        )
    record["science"] = receipt_data(run, entry, target["calibration"], record["binding"]["loop"])


def verify_debit(record: dict[str, Any]) -> None:
    sub = record["submission"]
    require(
        Decimal(str(record["remaining"])) - sub["charge"] == Decimal(str(sub["remaining"])) >= RESERVE, "quota debit"
    )


def tags(started: str) -> list[str]:
    return live._recovery_tags(
        started, BACKEND, "static", 0, 1, [dict(name=k, shots=kc.SHOTS) for k in kc.ORDER], kc.DIGEST
    )


def check(run: Path) -> None:
    r = json.loads((run / "record.json").read_bytes())
    b = r["binding"]
    target = b["target"]
    require(
        r["started"] == run.name
        and r["tags"] == tags(run.name)
        and b["policy"] == POLICY
        and b["source"] == sources()
        and b["versions"] == ks.client_versions()
        and ks.sha((run / "reference.qpy").read_bytes()) == kc.DIGEST,
        "binding",
    )
    paired(b["durations"])
    require(round((sum(b["durations"].values()) + kc.WIDTH * DELAY) * kc.SHOTS, 9) == b["loop"], "loop duration")
    require(
        RESERVE + LIMIT <= r["remaining"] <= 600 and 0 <= target["health"]["risk"] <= 0.05 and 0 < b["loop"] < LIMIT,
        "admission",
    )
    if r["state"] in ("planned", "checking"):
        require("submission" not in r, "spent")
        current(target["calibration"])
        return
    sub = r["submission"]
    require(r["state"] == "submitted" and sub["complete"] is True, "incomplete")
    verify_debit(r)
    require(receipt_data(run, sub, target["calibration"], b["loop"]) == r["science"], "receipt replay")


def release(run: Path) -> None:
    locks = ks.held_lock()
    check(run)
    payload = (run / "record.json").read_bytes()
    r = json.loads(payload)
    require(r["state"] == "submitted", "unfinished")
    digest = r["reviewed"]
    require(re.fullmatch("[a-f0-9]{64}", digest), "invalid review digest")
    marker = locks / MARKER
    require(not marker.is_symlink(), "invalid marker")
    held = json.loads(marker.read_bytes())
    complete = json.loads((locks / f"kingston-complete-{digest}.json").read_bytes())
    require(
        held["run"] == complete["run"] == run.name
        and held["reviewed"] == digest
        and held["reserved"] == LIMIT
        and held["tags"] == r["tags"]
        and complete["record_sha256"] == ks.sha(payload),
        "reservation",
    )
    destination = locks / f"kingston-settled-{digest}.json"
    require(not destination.exists() and not destination.is_symlink(), "previous settlement")
    marker.rename(destination)


def execute(args: argparse.Namespace, service: Any, run: Path, r: dict[str, Any], circuits: list[Any]) -> None:
    locks = ks.held_lock()
    owner, dry = args.reviewed_record, args.approved_record
    require(
        args.pre_send_check == CHECK
        and owner.resolve() != dry.resolve()
        and args.reviewed_sha256 != args.approved_record_sha256,
        "approval pair",
    )
    r.update(state="checking", reviewed=args.reviewed_sha256, wrapper=args.approved_record_sha256)
    live.pre_send_check(args, r, run, "focus", None, lambda: live.write_json(run, r))
    backend, target = snapshot(service, circuits)
    require(target == r["binding"]["target"], "target changed")
    sampler = prepare(backend, circuits, r["tags"])
    require(quota(service, target["instance"], RESERVE + LIMIT) == r["remaining"], "balance changed")
    approved(owner, r["reviewed"], r["binding"])
    approved(dry, r["wrapper"], r["binding"])
    require(
        sources() == r["binding"]["source"] and ks.held_lock() == locks and not (locks / MARKER).exists(),
        "lock or implementation",
    )
    current(target["calibration"])
    live.consume_approval(dry, run.name)
    live.consume_approval(owner, run.name)
    live.consume_approval(locks, run.name, f"kingston-{r['reviewed']}.json")
    r.update(state="attempting", submission=dict(complete=False))
    live.write_json(run, r)
    reservation = live.consume_approval(
        locks, run.name, MARKER, dict(reviewed=r["reviewed"], tags=r["tags"], reserved=LIMIT)
    )
    require(json.loads((locks / MARKER).read_bytes()) == reservation, "lost reservation")
    current(target["calibration"])
    ident = sampler.run(circuits).job_id()
    require(re.fullmatch("[a-z0-9]{20}", ident), "job identity")
    r["submission"]["job_id"] = ident
    live.write_json(run, r)
    finish(service, run, r, circuits)


def finish(service: Any, run: Path, r: dict[str, Any], circuits: list[Any]) -> None:
    locks = ks.held_lock()
    try:
        collect(service, run, r, circuits)
    except Exception as exc:
        r.setdefault("collection_failures", []).append(type(exc).__name__)
        live.write_json(run, r)
        raise
    r["submission"]["complete"] = True
    r["state"] = "submitted"
    live.write_json(run, r)
    live.consume_approval(
        locks,
        run.name,
        f"kingston-complete-{r['reviewed']}.json",
        dict(record_sha256=ks.sha((run / "record.json").read_bytes())),
    )


def recover(run: Path) -> None:
    """Recollect one identified attempt without constructing a sampler."""
    from qiskit import qpy

    locks = ks.held_lock()
    marker = locks / MARKER
    require(run.is_absolute() and not run.is_symlink() and not marker.is_symlink(), "recovery path")
    held = json.loads(marker.read_bytes())
    r = json.loads((run / "record.json").read_bytes())
    digest = r["reviewed"]
    require(
        re.fullmatch("[a-f0-9]{64}", digest)
        and held["reviewed"] == digest
        and held["tags"] == r["tags"] == tags(run.name)
        and held["reserved"] == LIMIT
        and held["run"] == r["started"] == run.name
        and json.loads((locks / f"kingston-{digest}.json").read_bytes())["run"] == run.name,
        "reservation mismatch",
    )
    if r["state"] == "submitted":
        completion = locks / f"kingston-complete-{digest}.json"
        if completion.exists() or completion.is_symlink():
            release(run)
            return
        check(run)
        r["state"] = "attempting"
        r["submission"]["complete"] = False
    require(
        r["state"] == "attempting"
        and r["submission"]["complete"] is False
        and r["binding"]["source"] == sources()
        and r["binding"]["policy"] == POLICY
        and r["binding"]["versions"] == ks.client_versions(),
        "recovery binding",
    )
    data = (run / "reference.qpy").read_bytes()
    require(ks.sha(data) == kc.DIGEST, "recovery bank")
    circuits = qpy.load(io.BytesIO(data))
    for q in circuits:
        q.metadata = {"occurrence": q.name}
    service = ks.ibm_account.open_service()
    service.backends()
    require(live._instance_hash(service) == r["binding"]["target"]["instance"], "recovery instance")
    matches = service.jobs(limit=2, job_tags=r["tags"], instance=service.active_instance())
    require(len(matches) == 1 and sorted(matches[0].tags) == sorted(r["tags"]), "ambiguous recovery")
    ident = matches[0].job_id()
    require(re.fullmatch("[a-z0-9]{20}", ident) and r["submission"].get("job_id", ident) == ident, "recovery identity")
    r["submission"]["job_id"] = ident
    live.write_json(run, r)
    finish(service, run, r, circuits)
    release(run)


def main() -> None:
    from qiskit import qpy

    for line in (ks.ROOT / "packaging/kingston-client.conf").read_text().splitlines():
        if line.startswith("export "):
            for setting in line.split()[1:]:
                key, value = setting.split("=", 1)
                require(os.environ.get(key) == value, "client thread configuration")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--kingston-focus", action="store_true", required=True)
    parser.add_argument("--out", type=Path, required=True)
    for kind in ("approved", "reviewed"):
        parser.add_argument(f"--{kind}-record", type=Path)
        parser.add_argument(f"--{kind}-{'record-' if kind == 'approved' else ''}sha256")
    parser.add_argument("--pre-send-check")
    parser.add_argument("--submit", action="store_true")
    args = parser.parse_args()
    require(not ks.ibm_account.account_name() and args.out.is_absolute(), "default account and absolute output")
    require(bool(args.reviewed_record) == bool(args.reviewed_sha256), "review pair")
    if args.submit:
        require(args.reviewed_record and args.approved_record and args.approved_record_sha256, "two approvals")
        ks.held_lock()
    else:
        require(not (args.approved_record or args.approved_record_sha256 or args.pre_send_check), "dry flags")
    data = kc.archive()
    circuits = qpy.load(io.BytesIO(data))
    require([q.name for q in circuits] == kc.ORDER, "bank order")
    for q in circuits:
        q.metadata = {"occurrence": q.name}
    service = ks.ibm_account.open_service()
    require(BACKEND in {b.name for b in service.backends()}, "Kingston access")
    backend, target = snapshot(service, circuits)
    durations = dict(
        zip(kc.ORDER, parallel.ordered_map(partial(ks.compile_one, target=backend.target), circuits), strict=True)
    )
    paired(durations)
    loop = round((sum(durations.values()) + kc.WIDTH * DELAY) * kc.SHOTS, 9)
    require(0 < loop < LIMIT, "shot loop")
    run = args.out / datetime.now(UTC).strftime("%Y-%m-%dT%H%M%S.%fZ")
    binding = dict(
        policy=POLICY, target=target, source=sources(), versions=ks.client_versions(), durations=durations, loop=loop
    )
    if args.reviewed_record:
        approved(args.reviewed_record, args.reviewed_sha256, binding)
    recover = tags(run.name)
    prepare(backend, circuits, recover)
    r = dict(
        state="planned",
        started=run.name,
        binding=binding,
        tags=recover,
        remaining=quota(service, target["instance"], RESERVE + LIMIT),
    )
    current(target["calibration"])
    run.mkdir(mode=0o700, parents=True, exist_ok=False)
    with (run / "reference.qpy").open("xb") as out:
        out.write(data)
    if args.submit:
        execute(args, service, run, r, circuits)
    else:
        live.write_json(run, r)
        check(run)


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    try:
        if sys.argv[1:] == ["--recover-focus"]:
            recover(Path(os.environ["RUN"]))
        elif sys.argv[1:] == ["--check-case"]:
            check(Path(os.environ["RUN"]))
        elif sys.argv[1:] == ["--release-settled"]:
            release(Path(os.environ["RUN"]))
        else:
            main()
    except Exception as exc:
        print("Kingston withheld", str(exc) if isinstance(exc, Refusal) else type(exc).__name__, file=sys.stderr)
        sys.exit(1)
