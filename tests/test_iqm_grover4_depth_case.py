"""Garnet arm of the four-qubit Grover depth law: native compilation, price model and the committed case's ceiling."""

import json
from pathlib import Path
from typing import Any

import iqm_garnet_followup as followup
import iqm_grover4_depth_case as case
import pytest
from iqm_jobs import JOB_SECONDS, cancel_threshold_seconds

import garnet_followup_analysis as job_reader
import grover4_depth as design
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
    cases = json.loads((case.CASE_DIR / "cases.json").read_text(encoding="utf-8"))
    names = [Path(c["file"]).stem for c in cases["jobs"][0]["circuits"]]
    require(names == [m.name for m in design.members()], "the Kingston member order")


def moved(distribution: dict[str, float], source: str, share: float) -> dict[str, float]:
    """The distribution with share of its total moved from outcome source evenly onto the other outcomes."""
    out = dict(distribution)
    take = min(share, out[source])
    out[source] -= take
    others = [k for k in out if k != source]
    for k in others:
        out[k] += take / len(others)
    return out


def bend_plant(name: str, distribution: dict[str, float]) -> dict[str, float]:
    return moved(distribution, "1011", 0.05) if name.startswith("m1011_k3_") else distribution


def readout_plant(name: str, distribution: dict[str, float]) -> dict[str, float]:
    if not name.startswith("ro0000_"):
        return distribution
    out = dict(distribution)
    out["1000"] += 0.15 * out["0000"]
    out["0000"] *= 0.85
    return out


def run_of(tmp_path: Path, label: str, **options: Any) -> Path:
    return followup.synthetic_run(case.CASE_DIR, tmp_path / label, "grover", **options)


def test_the_model_device_reads_no_bend_and_a_planted_drop_reads_one(tmp_path: Path) -> None:
    model = case.analyze(run_of(tmp_path, "model"))
    require(not model["void"], "model readout passes")
    require(all(v == "no bend beyond the model" for m, v in model["verdicts"].items() if m != "marks"), str(model))
    require(model["verdicts"]["marks"] == "mark-independent", str(model))
    for v in model["marks"].values():
        require(abs(v["z_geometric"] - v["f"] / v["se"]) < 1e-12, "z_geometric reads f against zero")
    bent = case.analyze(run_of(tmp_path, "bend", plant=bend_plant))
    require(bent["verdicts"]["1011"] == "bend beyond the model", bent["marks"]["1011"])
    require(bent["verdicts"]["0100"] == "no bend beyond the model", bent["marks"]["0100"])
    require(bent["verdicts"]["marks"] == "mark-dependent", bent["mark_difference_z"])


def test_a_readout_wire_below_the_floor_voids_the_job(tmp_path: Path) -> None:
    read = case.analyze(run_of(tmp_path, "readout", plant=readout_plant))
    require(read["void"] and read["verdicts"] is None, read["readout_assignment"])
    require(min(read["readout_assignment"]["0000"]) < case.READOUT_FLOOR, read["readout_assignment"])


def test_a_mock_run_is_refused(tmp_path: Path) -> None:
    with pytest.raises(job_reader.AnalysisError, match="not a"):
        case.analyze(run_of(tmp_path, "mock", qc="garnet:mock"))


def test_the_marked_outcome_index_matches_the_prediction_keys() -> None:
    for mark in design.MARKS:
        require(job_reader.outcome_index(mark) == design.outcome(mark), mark)
