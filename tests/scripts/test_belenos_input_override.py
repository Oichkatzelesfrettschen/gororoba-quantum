"""Belenos input-override case: its bytes, the one field that differs, the request it sends and its reading."""

from __future__ import annotations

import json
from pathlib import Path

import belenos_input_override as case
import pytest

import qd_records

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "results/quandela/cases/belenos_input_override"


def manifest(job: str) -> dict[str, object]:
    found: dict[str, object] = json.loads((CASES / job / "cases.json").read_text(encoding="utf-8"))
    return found


def test_the_retained_case_equals_the_builders_bytes() -> None:
    for job in case.JOBS:
        for name, data in case.documents(job).items():
            if (CASES / job / name).read_bytes() != data:
                raise AssertionError((job, name))


def test_the_jobs_differ_in_the_input_mode_alone() -> None:
    override, control = manifest("override"), manifest("control")
    stripped = [{k: v for k, v in row.items() if k != "input_mode"} for row in override["settings"]]  # type: ignore[attr-defined]
    if stripped != control["settings"] or {**override, "settings": 0, "job": 0} != {**control, "settings": 0, "job": 0}:
        raise AssertionError("the jobs differ beyond the input mode")
    if {row["input_mode"] for row in override["settings"]} != {20}:  # type: ignore[attr-defined]
        raise AssertionError("another input mode")


def test_both_jobs_send_their_seeds() -> None:
    for job in case.JOBS:
        if qd_records.iteration_form(manifest(job)) != "seeded":
            raise AssertionError(job)


@pytest.mark.parametrize(
    ("loads", "target", "wanted"),
    [
        (["pass"] * 3, ["pass"] * 3, "right"),
        (["pass"] * 3, ["fail"] * 3, "wrong"),
        (["fail"] * 3, ["fail"] * 3, "wrong"),
        (["fail"] * 3, ["pass"] * 3, "mixed"),
        (["void"] * 3, ["fail"] * 3, "mixed"),
        (["pass", "intermediate", "pass"], ["fail"] * 3, "mixed"),
        (["pass"] * 3, ["fail", "fail", "pass"], "mixed"),
        (["fail", "pass", "pass"], ["pass"] * 3, "right"),
        (["fail", "pass", "pass"], ["fail", "pass", "pass"], "right"),
        (["void", "pass", "pass"], ["pass", "fail", "fail"], "wrong"),
    ],
)
def test_the_reading_of_one_job(loads: list[str], target: list[str], wanted: str) -> None:
    marks = [(case.SEEDS[i], (loads, target)[i][k]) for k in range(3) for i in range(2)]
    if case.job_reading(marks) != wanted:
        raise AssertionError(case.job_reading(marks))


@pytest.mark.parametrize(
    ("override", "control", "reading", "send"),
    [
        ("right", None, "override works", False),
        ("right", "right", "override works", False),
        ("right", "wrong", "undecided", False),
        ("wrong", None, "undecided", True),
        ("wrong", "right", "override breaks the routing", False),
        ("wrong", "wrong", "chip or service", False),
        ("wrong", "mixed", "undecided", False),
        ("mixed", None, "undecided", False),
    ],
)
def test_the_reading_of_the_series(override: str, control: str | None, reading: str, send: bool) -> None:
    if case.series_reading(override, control) != {"reading": reading, "send_control": send}:
        raise AssertionError(case.series_reading(override, control))


@pytest.mark.audit
def test_the_limits_separate_the_retained_runs() -> None:
    import qd_belenos_cone as cone

    found = {}
    for name in ("belenos_job16_replay/job-00", "belenos_offcone_mechanisms/job-00"):
        cells = cone.run_cells(ROOT / "results/quandela/cases" / name)[1:]
        found[name] = {
            case.verdict(c["tvd_cone_from_ideal"], c["mesh_sha256"], 20)
            for c in cells
            if c["mesh_sha256"].startswith("29dc6ef8")
        }
    if found != {"belenos_job16_replay/job-00": {"pass"}, "belenos_offcone_mechanisms/job-00": {"fail"}}:
        raise AssertionError(found)


@pytest.mark.audit
def test_the_reader_reads_the_control_pattern_of_the_retained_replay() -> None:
    import qd_belenos_cone as cone

    cells = cone.run_cells(ROOT / "results/quandela/cases/belenos_job16_replay/job-00")[1:7]
    found = case.cells_reading(cells)
    if found["reading"] != "right" or found["verdicts"] != ["pass"] * 6:
        raise AssertionError(found)


@pytest.mark.audit
def test_the_reader_refuses_a_run_of_another_case() -> None:
    with pytest.raises(SystemExit, match="not the override job"):
        case.read(ROOT / "results/quandela/cases/belenos_job16_replay/job-00", "override")
