"""The Belenos mitigation pair: its frozen requests and the reading of k."""

from __future__ import annotations

import json
import math
from typing import Any

import belenos_input_override as base
import belenos_mitigation_pair as case
import numpy as np
import pytest


def test_the_arms_differ_by_the_mitigations_key_and_match_the_override_settings() -> None:
    before, empty, after = (json.loads(case.documents(job)["cases.json"]) for job in case.JOBS)
    if empty["mitigations"] != [] or "mitigations" in before or "mitigations" in after:
        raise AssertionError("the arms carry the wrong mitigation policy")
    if not empty["settings"] == before["settings"] == after["settings"] == base.rows("override"):
        raise AssertionError("the settings differ from the input-override job")
    if case.documents("empty")["circuit.json"] != base.documents("override")["circuit.json"]:
        raise AssertionError("the circuit differs")


@pytest.mark.parametrize("k", [0.0, 1.0])
def test_fit_returns_the_exponent_with_an_intercept_per_mesh(k: float) -> None:
    out = (100.0, 110.0, 120.0, 130.0)
    cells = [(m, m * 0.3 - k * math.log(t), 0.02, math.log(t)) for m in range(2) for t in out]
    found, error = case.fit(cells)
    if found != pytest.approx(k, abs=1e-9) or not 0 < error < 1:
        raise AssertionError((found, error))


@pytest.mark.parametrize(
    ("k", "error", "wanted"),
    [
        (1.0, 0.11, "divides"),
        (0.05, 0.11, "does not divide"),
        (0.5, 0.11, "another processing"),
        (2.0, 0.11, "another processing"),
        (1.0, 0.3, "not read"),
    ],
)
def test_readings(k: float, error: float, wanted: str) -> None:
    if case.reading(k, error) != wanted:
        raise AssertionError((k, error, case.reading(k, error)))


def of_november(order: tuple[int, int, int], **change: Any) -> dict[str, Any]:
    """The reading of the retained jobs of 2026-11-28, of which job 1 sent [] and jobs 0 and 2 the default."""
    retained = case.retained_module()
    rows = [retained.entries(retained.QD / retained.OFFCONE.format(n)) for n in order]
    heads = [{"verdicts": ["pass"] * 6, "first_judged": 0, "mesh_sha256": {"1": "a"}} for _ in order]
    plans = [np.array(retained.t_out(retained.OFFCONE.format(0))) for _ in order]
    if "mesh" in change:
        heads[2]["mesh_sha256"] = {"1": change["mesh"]}
    if "verdict" in change:
        heads[1]["verdicts"] = ["pass"] * 5 + [change["verdict"]]
    plans[2] = plans[2] * np.where(np.arange(len(plans[2])) == 21, change.get("t_out", 1.0), 1.0)
    return case.judge(heads, rows, plans, ["500c4fab"])


def test_the_three_jobs_of_november_read_as_the_division_they_hold() -> None:
    found = of_november((0, 1, 2))
    if found["reading"] != "divides" or abs(float(found["drift"])) > 0.2:
        raise AssertionError(found)


def test_a_jump_between_the_outer_jobs_is_not_read() -> None:
    # The [] job in the place of an outer job stands for a drift as large as the division.
    found = of_november((1, 0, 2))
    if found["reading"] != "not read":
        raise AssertionError(found)


@pytest.mark.parametrize("change", [{"mesh": "b"}, {"t_out": 1.02}, {"verdict": "fail"}])
def test_a_changed_mesh_or_calibration_voids_the_reading(change: dict[str, Any]) -> None:
    found = of_november((0, 1, 2), **change)
    if found["reading"] != "void" or len(found["void"]) != 1:
        raise AssertionError(found)
