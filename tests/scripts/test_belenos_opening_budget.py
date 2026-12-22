"""Belenos opening-budget case: its bytes, its budgets and its reading on known-good, known-bad and stopped series."""

from __future__ import annotations

import json
from pathlib import Path

import belenos_opening_budget as case
import pytest

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "results/quandela/cases/belenos_opening_budget"
GOOD, BAD = ["pass"] * 4, ["fail"]


def test_the_retained_case_equals_the_builders_bytes() -> None:
    for job in case.JOBS:
        for name, data in case.documents(job).items():
            if (CASES / job / name).read_bytes() != data:
                raise AssertionError((job, name))


def test_one_seed_and_two_budgets_and_no_input_override() -> None:
    for job in case.JOBS:
        rows = json.loads((CASES / job / "cases.json").read_text(encoding="utf-8"))["settings"]
        if [r["max_samples"] for r in rows] != ([1500, 10000, 10000, 10000] if job.startswith("small") else [10000]):
            raise AssertionError(rows)
        if {r["compilation_seed"] for r in rows} != {20} or any("input_mode" in r for r in rows):
            raise AssertionError(rows)


@pytest.mark.parametrize(
    ("verdicts", "wanted", "following"),
    [
        ([GOOD], "undecided", "large-0"),
        ([GOOD, BAD, BAD], "undecided", "small-1"),
        ([GOOD, BAD, BAD, GOOD], "budget", None),
        ([["fail", "pass", "pass", "pass"]], "not budget", None),
        ([GOOD, ["pass"]], "not budget", None),
        ([GOOD, ["intermediate"]], "undecided", None),
        ([GOOD, BAD, BAD, ["void", "pass", "pass", "pass"]], "undecided", None),
    ],
)
def test_the_reading_and_the_stopping_rule(verdicts: list[list[str]], wanted: str, following: str | None) -> None:
    found = case.reading(list(zip(case.JOBS, verdicts, strict=False)))
    if (found["reading"], found["send_next"]) != (wanted, following):
        raise AssertionError(found)


def test_a_later_failure_is_reported_and_leaves_the_reading() -> None:
    small = ["pass", "pass", "fail", "pass"]
    found = case.reading(list(zip(case.JOBS, [small, BAD, BAD, GOOD], strict=True)))
    if (found["reading"], found["later_settings_passing"]) != ("budget", "5 of 6"):
        raise AssertionError(found)


def test_runs_out_of_order_are_refused() -> None:
    with pytest.raises(SystemExit):
        case.reading([("large-0", BAD)])


def test_the_verdict_limits_and_the_served_mesh() -> None:
    mesh = "29dc6ef8" + "0" * 56
    found = [case.verdict(d, mesh) for d in (0.131, 0.2, 0.35, 0.5, 0.823, None)] + [case.verdict(0.1, "14a96ca6")]
    if found != ["pass", "pass", "intermediate", "fail", "fail", "void", "void"]:
        raise AssertionError(found)


@pytest.mark.audit
def test_the_reader_separates_retained_settings() -> None:
    import qd_belenos_cone as cone

    replay = cone.run_cells(ROOT / "results/quandela/cases/belenos_job16_replay/job-00")
    opened_large = cone.run_cells(ROOT / "results/quandela/runs/2026-10-18T190504Z-qpu_belenos-belenos_mesh-job-14")
    found = [case.verdict(c["tvd_cone_from_ideal"], c["mesh_sha256"]) for c in [replay[0], replay[2], opened_large[0]]]
    if found != ["fail", "pass", "fail"]:
        raise AssertionError(found)
