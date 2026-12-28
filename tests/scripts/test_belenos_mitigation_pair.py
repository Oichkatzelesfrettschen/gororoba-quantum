"""The Belenos mitigation pair: its frozen requests and the reading of k."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import belenos_input_override as base
import belenos_mitigation_pair as case
import numpy as np
import pytest

import qrng_seeds

SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#7"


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
        (1.0, 0.06, "divides"),
        (0.05, 0.06, "does not divide"),
        (0.5, 0.06, "another processing"),
        (2.0, 0.06, "another processing"),
        (1.0, 0.11, "not read"),
    ],
)
def test_readings(k: float, error: float, wanted: str) -> None:
    if case.reading(k, error) != wanted:
        raise AssertionError((k, error, case.reading(k, error)))


def of_november(order: tuple[int, int, int], **change: Any) -> dict[str, Any]:
    """The reading of the retained jobs of 2026-11-28, of which job 1 sent [] and jobs 0 and 2 the default."""
    retained = case.retained_module()
    rows = [retained.entries(retained.QD / retained.OFFCONE.format(n)) for n in order]
    heads = [{"verdicts": ["pass"] * 6, "first_judged": 0, "mesh_sha256": {"1": ["a"]}, "void": []} for _ in order]
    job = change.get("job", 2)
    plans = [np.array(retained.t_out(retained.OFFCONE.format(0))) for _ in order]
    if "mesh" in change:
        heads[job]["mesh_sha256"] = {"1": change["mesh"]}
    if "verdict" in change:
        heads[job]["verdicts"] = change["verdict"]
        heads[job]["first_judged"] = change.get("first", 0)
    if "void" in change:
        heads[job]["void"] = change["void"]
    mode, factor = change.get("t_out", (21, 1.0))
    plans[job][mode] *= factor
    return case.judge(heads, rows, plans, ["500c4fab"])


def test_the_three_jobs_of_november_read_as_the_division_they_hold() -> None:
    found = of_november((0, 1, 2))
    if found["reading"] != "divides" or abs(float(found["drift"])) > 0.2:
        raise AssertionError(found)


def test_a_jump_between_the_outer_jobs_is_not_read() -> None:
    # The [] job in the place of an outer job stands for a drift as large as the division, one way and the other.
    for order in ((1, 0, 2), (0, 2, 1)):
        found = of_november(order)
        if found["reading"] != "not read":
            raise AssertionError((order, found))


PASS = ["pass"] * 6


@pytest.mark.parametrize("job", [0, 1, 2])
@pytest.mark.parametrize(
    "change",
    [
        {"mesh": ["b"]},
        {"mesh": ["a", "b"]},
        *({"t_out": (mode, factor)} for mode in case.MODES_FITTED for factor in (0.985, 1.015)),
        {"verdict": ["void", *PASS[1:]]},
        {"verdict": ["pass", "fail", *PASS[2:]]},
        {"verdict": ["fail", "fail", "intermediate", *PASS[3:]], "first": 2},
        {"void": ["the job ended error"]},
    ],
)
def test_each_job_can_void_the_reading(job: int, change: dict[str, Any]) -> None:
    found = of_november((0, 1, 2), job=job, **change)
    if found["reading"] != "void" or len(found["void"]) != 1:
        raise AssertionError(found)


def test_a_bad_opening_leaves_every_job_and_voids_nothing() -> None:
    found = of_november((0, 1, 2), job=2, verdict=["fail", "fail", *PASS[2:]], first=2)
    if found["reading"] != "divides":
        raise AssertionError(found)


def test_a_drift_one_way_never_gives_the_wrong_band() -> None:
    rng = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    for truth, band in ((1.0, "divides"), (0.0, "does not divide")):
        for size in (0.0, 0.2, 0.35, 0.5, 0.8, 1.2):
            for share in (0.0, 0.5, 1.0):  # of the drift that has passed when the [] job runs
                # log default 1 - log [] and log [] - log default 2, in units of k
                moved = truth + size * (0.5 - share)
                k = moved + rng.normal(0, case.SUBMIT_ABOVE, 2000)
                drift = size + rng.normal(0, 2 / math.sqrt(3) * case.SUBMIT_ABOVE, 2000)
                read = [case.reading(a, 0.08, d) for a, d in zip(k, drift, strict=True)]
                wrong = np.mean([found not in (band, "not read") for found in read])
                if wrong > 0.02:
                    raise AssertionError((truth, size, share, wrong))


def test_a_retained_job_of_the_same_shape_reads_without_a_void() -> None:
    run = case.SCATTER_RUNS[-1][0]
    head = case.head_of(run)
    if head["void"] or len(head["verdicts"]) != 6 or sorted(map(len, head["mesh_sha256"].values())) != [1, 1]:
        raise AssertionError(head)


def test_a_failed_job_stops_the_series(tmp_path: Path) -> None:
    (tmp_path / "results.json").write_text(json.dumps({"status": {"status": "error"}}), encoding="utf-8")
    head = case.head_of(tmp_path)
    plan = np.ones(24)
    if case.problems([head], [plan, plan]) != ["the job ended error"]:
        raise AssertionError(head)
