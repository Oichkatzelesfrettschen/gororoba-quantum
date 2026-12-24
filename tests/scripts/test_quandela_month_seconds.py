"""The QPU seconds left of the month: the stored December reports reproduce the balance page, and plan refuses more."""

import datetime
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import qd_platform as qd  # noqa: E402

RESULTS = ROOT / "results/quandela"
LAST_RUN = RESULTS / "runs/2026-12-22T205956Z-qpu_belenos-belenos_input_override-override"
CASE = RESULTS / "cases/belenos_offcone_mechanisms/job-00"


def at(text: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(text)


def usage(qpu: int, simulator: int = 0) -> list[dict[str, Any]]:
    return [
        {
            "usage": [
                {"platform_name": "qpu:belenos", "duration_seconds": qpu},
                {"platform_name": "sim:belenos", "duration_seconds": simulator},
            ]
        }
    ]


def retained(root: Path, name: str, when: str, seconds: int) -> None:
    (root / name).mkdir(parents=True)
    (root / name / "submission.json").write_text(json.dumps({"submitted_utc": when, "usage_before": usage(seconds)}))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_the_stored_reports_reproduce_the_balance_page(tmp_path: Path) -> None:
    """The portal showed 309 s on 2026-12-23, after the three December jobs of 109, 139 and 43 s."""
    report = json.loads((LAST_RUN / "results.json").read_text())["usage_after"]
    month = qd.month_seconds(report, tmp_path / "absent.json", at("2026-12-23T20:00:00+00:00"), RESULTS)
    require(month["left"] == 309, f"{month}")
    require(month["reference_utc"] < "2026-12", f"{month}")


def test_the_first_job_of_a_month_has_the_whole_allotment(tmp_path: Path) -> None:
    retained(tmp_path, "a", "2026-12-20T00:00:00+00:00", 900)
    retained(tmp_path, "b", "2026-12-30T00:00:00+00:00", 1000)
    month = qd.month_seconds(usage(1000, 77), tmp_path / "absent.json", at("2027-01-01T00:30:00+00:00"), tmp_path)
    require((month["left"], month["reference_qpu_seconds"]) == (600, 1000), f"{month}")


def test_a_report_between_the_two_midnights_is_no_reference(tmp_path: Path) -> None:
    """23:30 UTC on 31 December lies past midnight in Paris, so its reading may hold seconds of the new month."""
    retained(tmp_path, "a", "2026-12-30T00:00:00+00:00", 1000)
    retained(tmp_path, "b", "2026-12-31T23:30:00+00:00", 1100)
    month = qd.month_seconds(usage(1100), tmp_path / "absent.json", at("2027-01-01T00:30:00+00:00"), tmp_path)
    require(month["left"] == 500, f"{month}")


def test_the_balance_page_replaces_the_retained_reference_for_its_month(tmp_path: Path) -> None:
    retained(tmp_path, "a", "2026-11-28T00:00:00+00:00", 1000)
    balance = tmp_path / "balance.json"
    balance.write_text(json.dumps({"read_utc": "2026-12-23T20:00:00+00:00", "left": 200, "qpu_seconds": 1100}))
    inside = qd.month_seconds(usage(1150), balance, at("2026-12-24T00:00:00+00:00"), tmp_path)
    after = qd.month_seconds(usage(1150), balance, at("2027-01-02T00:00:00+00:00"), tmp_path)
    require((inside["left"], inside["basis"]) == (150, "balance page"), f"{inside}")
    require((after["left"], after["reference_qpu_seconds"]) == (450, 1000), f"{after}")


@pytest.mark.parametrize(
    ("report", "message"),
    [
        (usage(999), "below"),
        ([], "below"),
        ({}, "not a list"),
        ([{}], "without usage rows"),
        ([{"usage": [{"platform_name": "qpu:belenos", "duration_seconds": None}]}], "whole seconds"),
    ],
)
def test_an_unusable_counter_is_refused(tmp_path: Path, report: Any, message: str) -> None:
    retained(tmp_path, "a", "2026-11-28T00:00:00+00:00", 1000)
    with pytest.raises(qd.PlatformError, match=message):
        qd.month_seconds(report, tmp_path / "absent.json", at("2026-12-24T00:00:00+00:00"), tmp_path)


def test_a_month_without_any_reference_is_refused(tmp_path: Path) -> None:
    with pytest.raises(qd.PlatformError, match="month --left"):
        qd.month_seconds(usage(5), tmp_path / "absent.json", at("2026-12-24T00:00:00+00:00"), tmp_path)


def stub(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, left: int, kind: str = "qpu") -> Path:
    case = tmp_path / "job-00"
    case.mkdir()
    for name in ("cases.json", "circuit.json"):
        shutil.copy(CASE / name, case / name)
    row = {"status": "available", "max_duration": 300, "price_per_shot": 1e-6, "type": kind}
    counters = {"max_concurrent_jobs": 1, "max_jobs_in_queue": 1, "num_concurrent_jobs": 0, "num_jobs_in_queue": 0}
    built = {"estimated_shots": 1, "body": {}, "versions": {}, "payload_version_basis": "declared"}
    processor = {"status": "available", "perfs": {"HOM (%)": 95.0}}

    def get(route: str, auth: bool = True) -> Any:
        return usage(1600 - left) if route == "/api/tokens/usage/report" else processor

    (tmp_path / "month-balance.json").write_text(json.dumps({"read_utc": qd.now(), "left": 600, "qpu_seconds": 1000}))
    monkeypatch.setenv(qd.TOKEN_ENV, str(tmp_path / "token"))
    monkeypatch.setattr(qd, "explorer_row", lambda platform: row)
    monkeypatch.setattr(qd, "get", get)
    monkeypatch.setattr(qd, "availability", lambda: counters)
    monkeypatch.setattr(qd, "live_architecture", lambda *args: None)
    monkeypatch.setattr(qd, "payload", lambda *args: built)
    return case


def test_plan_admits_a_job_that_fits_and_records_the_month(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    case = stub(tmp_path, monkeypatch, 228)
    planned = qd.plan(case, "qpu:belenos", 1.12, 227.16, 1.0)
    require(planned["month_at_plan"]["left"] == 228, f"{planned['month_at_plan']}")
    require("the cap of 300 s exceeds the 228" in capsys.readouterr().err, "the cap draws a warning")


@pytest.mark.parametrize("expected", [227.16, 0.0])
def test_plan_and_submit_refuse_a_job_longer_than_what_is_left(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, expected: float
) -> None:
    """An expected duration of 0 states none, so the cap of 300 s counts."""
    case = stub(tmp_path, monkeypatch, 227 if expected else 299)
    for action in (
        lambda: qd.plan(case, "qpu:belenos", 1.12, expected, 1.0),
        lambda: qd.submit(case, "qpu:belenos", "synthetic approval; provider access stubbed", 1.12, expected, 1.0),
    ):
        with pytest.raises(qd.PlatformError, match="QPU seconds left of the month"):
            action()
    require(not (case / "job-body.json").exists(), "a refused submission wrote a body")


def test_store_balance_keeps_the_counter_of_the_same_moment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub(tmp_path, monkeypatch, 400)
    qd.store_balance(309)
    require(qd.month_now()["left"] == 309, "the stored figure is what is left at the moment of the read")
    with pytest.raises(qd.PlatformError, match="outside 0 to 600"):
        qd.store_balance(601)
