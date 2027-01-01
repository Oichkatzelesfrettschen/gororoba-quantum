"""Write a read-only completed-job inventory of the IBM Quantum account.

The observation calls service.jobs(limit=None), decodes each job's
QuantumProgram input for its PUB count and shots, and reads its finalized
metrics for the settled charge and execution timestamps, then records the
account's usage window. It submits nothing. Every job must have finished,
DONE or failed (ERROR or CANCELLED, which bill the lock time they consumed
and return no result), with complete usage and a positive charge, so a run
with any job still queued, running or settling refuses and is repeated later. scripts/reconcile_qpu_inventory.py --check
binds the written snapshot to every retained raw archive offline.

GOROROBA_IBM_ACCOUNT selects a saved account; an instance other than the one
--out records writes qpu-job-inventory.<instance_crn_hash>.json beside it.

Usage:
    --ru --out PRIVATE/ibm-usage-ru.json writes a separate instance audit from settled resource_units.
    It never converts legacy seconds or adds session totals. Keep this file outside retained v1 evidence.
    "$PYTHON" scripts/observe_qpu_job_inventory.py --out results/live/qpu-job-inventory.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import ibm_account  # noqa: E402

SCHEMA = "completed-qpu-job-inventory-v1"
FINISHED_STATUSES = frozenset({"DONE", "ERROR", "CANCELLED"})
BOUNDARY = (
    "Read-only service.jobs(limit=None), decoded QuantumProgram inputs and finalized metrics. Physical jobs "
    "require a finished status (DONE, ERROR or CANCELLED) and positive settled charge; local simulations and "
    "mock results are separate evidence."
)


def ibm_amount(value: Any) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise RuntimeError("invalid or unavailable IBM usage")
    return float(value)


def ibm_balance(usage: dict[str, Any], suffix: str) -> tuple[float, float, float]:
    limit = ibm_amount(usage.get(f"usage_limit_{suffix}"))
    used = ibm_amount(usage.get(f"usage_consumed_{suffix}"))
    left = max(0.0, limit - used)
    key = f"usage_remaining_{suffix}"
    if key in usage and not math.isclose(ibm_amount(usage[key]), left, rel_tol=0, abs_tol=1e-8):
        raise RuntimeError("inconsistent IBM remaining balance")
    return limit, used, left


def job_row(job: Any, *, ru: bool = False) -> dict[str, Any]:
    inputs = job.inputs() if callable(job.inputs) else job.inputs
    program = inputs["quantum_program"]
    metrics = job.metrics()
    usage = metrics.get("usage") or {}
    extra = {}
    if ru:
        if usage.get("status") != "complete" or usage.get("unit") != "resource_units":
            raise RuntimeError("missing or unsettled IBM RU charge")
        extra["final_charge_ru"] = ibm_amount(usage.get("value"))
    elif usage.get("status") == "pending" or (
        usage.get("unit") == "resource_units" and usage.get("qpu_charge_time_seconds") is None
    ):
        raise RuntimeError("pending or missing legacy charge, retry after settlement or use --ru")
    return {
        **extra,
        "backend": job.backend().name,
        "created_at": job.creation_date.astimezone(UTC).isoformat(),
        "final_qpu_charge_seconds": usage.get("qpu_charge_time_seconds"),
        "input_schema_version": inputs.get("schema_version"),
        "job_id": job.job_id(),
        "pub_count": len(program.items),
        "shots_per_pub": program.shots,
        "status": str(job.status()),
        "timestamps": metrics["timestamps"],
        "usage_status": usage.get("status"),
    }


def unexecuted_cancellation(row: dict[str, Any]) -> bool:
    """A job cancelled before it ran: no running timestamp and no charge, so it holds no QPU time."""
    charge = row["final_qpu_charge_seconds"]
    return (
        row["status"] == "CANCELLED"
        and not (row["timestamps"] or {}).get("running")
        and (charge is None or charge == 0)
    )


def zero_unexecuted_charges(rows: list[dict[str, Any]]) -> None:
    """Record an absent charge of a cancellation that never ran as 0, so every consumer sums it as a number."""
    for row in rows:
        if unexecuted_cancellation(row) and row["final_qpu_charge_seconds"] is None:
            row["final_qpu_charge_seconds"] = 0


def observe_ru(service: Any, instance_hash: str) -> dict[str, Any]:
    instance = service.active_instance()
    if not instance:
        raise RuntimeError("select one IBM instance")
    jobs = service.jobs(limit=None, instance=instance)
    if any(job.instance != instance for job in jobs):
        raise RuntimeError("unexpected IBM instance")
    rows = sorted((job_row(job, ru=True) for job in jobs), key=lambda r: r["created_at"])
    ids = {r["job_id"] for r in rows}
    if not all(ids) or len(ids) != len(rows) or any(r["status"] not in FINISHED_STATUSES for r in rows):
        raise RuntimeError("missing, duplicate or unfinished IBM job")
    if service.active_instance() != instance:
        raise RuntimeError("IBM instance changed")
    usage = service.usage()
    limit, used, left = ibm_balance(usage, "ru")
    return {
        "schema": "ibm-instance-usage-audit-v1",
        "instance_crn_hash": instance_hash,
        "observed_at": datetime.now(UTC).isoformat(),
        "new_qpu_submissions": 0,
        "account_usage": {
            "usage_period": usage.get("usage_period"),
            "usage_limit_ru": limit,
            "usage_consumed_ru": used,
            "usage_remaining_ru": left,
        },
        "jobs": rows,
        "retrieval_boundary": "Job metrics only. No session or batch totals. Instance balance stands separately.",
    }


def observe(service: Any, *, ru: bool = False) -> dict[str, Any]:
    sys.path.insert(0, str(ROOT / "gororoba_quantum"))
    from live_run import _instance_hash

    if ru:
        return observe_ru(service, _instance_hash(service))
    rows = sorted((job_row(job) for job in service.jobs(limit=None)), key=lambda row: row["created_at"])
    zero_unexecuted_charges(rows)
    unsettled = [
        row["job_id"]
        for row in rows
        if not unexecuted_cancellation(row)
        and (
            row["status"] not in FINISHED_STATUSES
            or row["usage_status"] != "complete"
            or not isinstance(row["final_qpu_charge_seconds"], int | float)
            or row["final_qpu_charge_seconds"] < 0
            or (row["final_qpu_charge_seconds"] == 0 and row["status"] != "ERROR")
        )
    ]
    if unsettled:
        raise RuntimeError(f"jobs without a settled charge: {unsettled}; observe again after they settle")
    usage = service.usage()
    if not all(k in usage for k in ("usage_limit_seconds", "usage_consumed_seconds", "usage_remaining_seconds")):
        raise RuntimeError("missing v1 account seconds, use --ru for the separate audit")
    return {
        "account_usage": {
            key: usage[key]
            for key in ("usage_consumed_seconds", "usage_limit_seconds", "usage_period", "usage_remaining_seconds")
        },
        "complete_service_inventory": True,
        "instance_crn_hash": _instance_hash(service),
        "jobs": rows,
        "new_qpu_submissions": 0,
        "observed_at": datetime.now(UTC).isoformat(),
        "retrieval_boundary": BOUNDARY,
        "schema": SCHEMA,
    }


def inventory_target(out: Path, instance: str) -> Path:
    """The file an instance's observation belongs in.

    --out names the default instance's inventory. An observation of another
    instance, or of a named account when --out does not exist yet, writes
    <stem>.<instance_crn_hash>.json beside it, and no file is overwritten
    when its recorded instance_crn_hash differs.
    """
    default_instance = json.loads(out.read_text())["instance_crn_hash"] if out.is_file() else None
    if default_instance == instance or (default_instance is None and not ibm_account.account_name()):
        target = out
    else:
        target = out.with_name(f"{out.stem}.{instance}{out.suffix}")
    if target.is_file():
        recorded = json.loads(target.read_text()).get("instance_crn_hash")
        if recorded != instance:
            raise RuntimeError(f"{target} records instance {recorded}, not {instance}; refusing to overwrite it")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--out", type=Path, required=True, help="default instance's inventory JSON; other instances write beside it"
    )
    parser.add_argument("--ru", action="store_true", help="separate instance audit, outside v1 replay")
    arguments = parser.parse_args()
    if arguments.ru and arguments.out.name != "ibm-usage-ru.json":
        parser.error("--ru requires --out PATH/ibm-usage-ru.json")
    from qiskit_ibm_runtime import QiskitRuntimeService

    snapshot = observe(ibm_account.open_service(QiskitRuntimeService), ru=arguments.ru)
    target = inventory_target(arguments.out, snapshot["instance_crn_hash"])
    target.write_text(json.dumps(snapshot, indent=2, sort_keys=True) + "\n")
    if arguments.ru:
        print(f"{len(snapshot['jobs'])} settled jobs, instance usage in RU, wrote {target}")
        return 0
    charge = sum(row["final_qpu_charge_seconds"] for row in snapshot["jobs"])
    print(f"{len(snapshot['jobs'])} settled jobs, {charge} s charged; wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
