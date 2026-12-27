"""The Belenos mitigation pair: its frozen requests and the reading of k."""

from __future__ import annotations

import json
import math

import belenos_input_override as base
import belenos_mitigation_pair as case
import pytest


def test_the_arms_differ_by_the_mitigations_key_and_match_the_override_settings() -> None:
    empty, default = (json.loads(case.documents(job)["cases.json"]) for job in case.JOBS)
    if empty["mitigations"] != [] or "mitigations" in default:
        raise AssertionError("the arms carry the wrong mitigation policy")
    if not empty["settings"] == default["settings"] == base.rows("override"):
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
