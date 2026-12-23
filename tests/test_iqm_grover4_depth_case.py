"""Garnet arm of the four-qubit Grover depth law: native compilation, price model and the committed case's ceiling."""

import json
from pathlib import Path

import iqm_grover4_depth_case as case
from iqm_jobs import JOB_SECONDS, cancel_threshold_seconds

from gram_decoder import require

ROOT = Path(__file__).resolve().parent.parent
RETAINED_RUN = ROOT / "results" / "iqm" / "runs" / "2026-11-21T220358Z-garnet-grover-depth-sedenion-walsh-grover"
# Largest leave-one-out residual of the Garnet v3 fit without its anchor job (docs/evidence/iqm-billing-v4/README.md).
PRICE_BAND_SECONDS = 0.26


def test_self_test_passes() -> None:
    case.self_test()


def test_price_model_reproduces_the_retained_garnet_grover_job() -> None:
    cases = json.loads((RETAINED_RUN / "cases.json").read_text(encoding="utf-8"))
    row = next(j for j in cases["jobs"] if j["job"] == "grover")
    summed = sum(
        case.duration(json.loads((RETAINED_RUN / c["file"]).read_text(encoding="utf-8"))) for c in row["circuits"]
    )
    predicted = case.execution_seconds(len(row["circuits"]) * row["shots"], row["shots"] * summed)
    executed = json.loads((RETAINED_RUN / "results.json").read_text(encoding="utf-8"))["metrics"]["execution_seconds"]
    require(abs(predicted - executed) < PRICE_BAND_SECONDS, f"predicted {predicted} s against executed {executed} s")


def test_committed_ceiling_covers_the_compile_and_the_expected_execution() -> None:
    cases = json.loads((case.CASE_DIR / "cases.json").read_text(encoding="utf-8"))
    job = cases["jobs"][0]
    require(cases["qcs"] == case.QCS and job["max_credits"]["garnet:mock"] == 0.0, "mock twin first at zero credits")
    threshold = cancel_threshold_seconds(job["max_credits"]["garnet"], case.PRICE["garnet"])
    require(threshold >= JOB_SECONDS + job["expected_seconds"] + 1.0, "cancel threshold above the expected runtime")
    require(job["max_credits"]["garnet"] <= 10.0, "within the planned 5 to 10 credits")


def test_committed_circuits_are_the_kingston_members_in_order() -> None:
    import grover4_depth as design

    cases = json.loads((case.CASE_DIR / "cases.json").read_text(encoding="utf-8"))
    names = [Path(c["file"]).stem for c in cases["jobs"][0]["circuits"]]
    require(names == [m.name for m in design.members()], "the Kingston member order")
