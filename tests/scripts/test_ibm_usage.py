"""Exercise both observer CLI modes using only synthetic instance data."""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import observe_qpu_job_inventory as observer
import pytest
from reconcile_qpu_inventory import window_charge

RU = {"usage_limit_ru": 10, "usage_consumed_ru": 0.350709}
METRIC = {"unit": "resource_units", "value": 0.350709, "status": "complete"}
SECONDS = {
    "usage_limit_seconds": 600,
    "usage_consumed_seconds": 22,
    "usage_remaining_seconds": 578,
    "usage_period": {"start_time": "2026-01-01T00:00:00Z", "end_time": "2026-01-03T00:00:00Z"},
}


def job(usage: dict[str, Any], state: str = "DONE", instance: str = "A") -> Any:
    stamps = {} if state == "CANCELLED" else {"running": "2026-01-02T00:00:00Z", "finished": "2026-01-02T00:00:22Z"}
    return SimpleNamespace(
        instance=instance,
        inputs={"quantum_program": SimpleNamespace(items=[1], shots=1)},
        creation_date=datetime(2026, 1, 1, tzinfo=UTC),
        job_id=lambda: "synthetic",
        backend=lambda: SimpleNamespace(name="fake"),
        metrics=lambda: {"usage": usage, "timestamps": stamps},
        status=lambda: state,
    )


def invoke(
    monkeypatch: pytest.MonkeyPatch, root: Path, jobs: list[Any], balance: dict[str, Any], ru: bool = True
) -> Any:
    service = SimpleNamespace(active_instance=lambda: "A", usage=lambda: balance, jobs=lambda **kw: jobs)
    monkeypatch.setitem(sys.modules, "qiskit_ibm_runtime", SimpleNamespace(QiskitRuntimeService=lambda: service))
    monkeypatch.setitem(sys.modules, "live_run", SimpleNamespace(_instance_hash=lambda s: "a" * 12))
    monkeypatch.delenv("GOROROBA_IBM_ACCOUNT", raising=False)
    path = root / ("ibm-usage-ru.json" if ru else "qpu-job-inventory.json")
    monkeypatch.setattr(sys, "argv", ["observer", "--out", str(path), *(["--ru"] if ru else [])])
    monkeypatch.setattr(sys, "path", sys.path.copy())
    observer.main()
    return json.loads(path.read_text())


@pytest.mark.parametrize("status", ["DONE", "CANCELLED", "ERROR"])
def test_charge(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, status: str) -> None:
    data = invoke(monkeypatch, tmp_path, [job(METRIC, status)], RU)
    if data["jobs"][0]["final_charge_ru"] != 0.350709 or data["account_usage"]["usage_remaining_ru"] != 9.649291:
        pytest.fail("settled job or instance usage lost")
    mixed = invoke(monkeypatch, tmp_path, [job(dict(METRIC, qpu_charge_time_seconds=999), status)], {**SECONDS, **RU})
    if mixed["jobs"][0]["final_charge_ru"] != 0.350709:
        pytest.fail("legacy seconds changed the RU measurement")


def test_zero_and_legacy(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    zero = invoke(monkeypatch, tmp_path, [job(dict(METRIC, value=0), "ERROR")], dict(RU, usage_consumed_ru=0))
    if zero["jobs"][0]["final_charge_ru"] != 0:
        pytest.fail("zero is a measured amount")
    legacy = invoke(monkeypatch, tmp_path, [job({"status": "complete", "qpu_charge_time_seconds": 22})], SECONDS, False)
    if window_charge(legacy["jobs"], legacy["account_usage"]) != 22 or "final_charge_ru" in legacy["jobs"][0]:
        pytest.fail("v1 window replay changed")
    cancelled = invoke(monkeypatch, tmp_path, [job({}, "CANCELLED")], SECONDS, False)
    if window_charge(cancelled["jobs"], SECONDS) != 0:
        pytest.fail("unexecuted legacy cancellation changed")
    with pytest.raises(RuntimeError):
        invoke(monkeypatch, tmp_path, [job(METRIC, "CANCELLED")], SECONDS, False)


@pytest.mark.parametrize(
    ("jobs", "balance"),
    [
        ([job(METRIC), job(METRIC)], RU),
        ([job(METRIC, instance="B")], RU),
        ([job({}, "CANCELLED")], RU),
        ([job(dict(METRIC, status="pending"))], RU),
        ([job(dict(METRIC, unit="seconds"))], RU),
        ([job(dict(METRIC, value=False))], RU),
        ([job(METRIC, "RUNNING")], RU),
        ([job(METRIC)], dict(SECONDS, usage_limit_ru=10)),
        ([job(METRIC)], dict(RU, usage_remaining_ru=10)),
    ],
)
def test_refusal(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, jobs: list[Any], balance: dict[str, Any]) -> None:
    with pytest.raises(RuntimeError):
        invoke(monkeypatch, tmp_path, jobs, balance)
    if list(tmp_path.iterdir()):
        pytest.fail("invalid observation wrote an audit")
