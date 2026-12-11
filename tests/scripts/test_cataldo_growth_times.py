"""Contracts for scripts/cataldo_growth_times.py: the rounding rule, the row rule and each refusal, on fixed values.

The values are Re s^2 of the four discretizations as one run printed them at eight digits. The replay of the search
itself is the record check of tests/test_cli_record_checks.py.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import cataldo_growth_times as cgt
import pytest

SLOPE = [2.2197053, 2.2196907, 2.2197520, 2.2197025]
ISOTROPIC = [0.8684475, 0.8684483, 0.8684673, 0.8684531]
RECORD = "docs/evidence/cataldo-wormhole/growth-times.json"
SLOPE_ENDS = (1 / 0.67125**2, 1 / 0.67115**2)  # Re s^2 at the two ends of the growth times that round to 0.6712


def found() -> list[dict[str, Any]]:
    return [
        {"closure": "slope", "verdict": cgt.VERDICT, "s2": list(SLOPE)},
        {"closure": "isotropic", "verdict": cgt.VERDICT, "s2": list(ISOTROPIC)},
    ]


def retained() -> dict[str, Any]:
    record: dict[str, Any] = json.loads((cgt.ROOT / RECORD).read_text(encoding="utf-8"))
    return record


def test_rows_of_the_printed_values_equal_the_record() -> None:
    rows = cgt.validate(cgt.build_rows(found()))
    record = retained()
    if rows != record["closures"]:
        raise AssertionError(f"rows {rows} against the record {record['closures']}")
    if [row["growth_time_r0_over_c"] for row in rows] != ["0.6712", "1.0731"]:
        raise AssertionError(f"strings moved: {rows}")
    if (record["grid_points"], record["map_scales"], record["decimals"]) != ([600, 1200], ["2", "4"], 4):
        raise AssertionError("the discretization of the record moved")


def test_record_holds_no_float() -> None:
    def floats(value: Any) -> bool:
        if isinstance(value, dict):
            return any(floats(item) for item in value.values())
        if isinstance(value, list):
            return any(floats(item) for item in value)
        return isinstance(value, float)

    if floats(retained()):
        raise AssertionError("the record holds a float")


def test_exact_values_are_written() -> None:
    if cgt.growth_string(4.0, 1) != "0.5" or cgt.period_string(0.5, 0) != "2":
        raise AssertionError("an exact value moved")


@pytest.mark.parametrize(
    ("s2", "expected"),
    [
        (SLOPE_ENDS[0] * (1 + 1e-9), "0.6712"),
        (SLOPE_ENDS[1] * (1 - 1e-9), "0.6712"),
        (SLOPE_ENDS[0] * (1 - 1e-9), "0.6713"),
        (SLOPE_ENDS[1] * (1 + 1e-9), "0.6711"),
    ],
    ids=["inside-upper-end", "inside-lower-end", "past-upper-end", "past-lower-end"],
)
def test_growth_string_turns_at_the_rounding_ends(s2: float, expected: str) -> None:
    if cgt.growth_string(s2) != expected:
        raise AssertionError(f"{s2!r} is written {cgt.growth_string(s2)}")


def test_a_value_on_a_rounding_end_is_refused() -> None:
    # 1/sqrt(16) and 1/4 are 0.25, the end between 0.2 and 0.3.
    with pytest.raises(RuntimeError, match="^growth time on a rounding end"):
        cgt.growth_string(16.0, 1)
    with pytest.raises(RuntimeError, match="^growth time on a rounding end"):
        cgt.period_string(4.0, 1)


@pytest.mark.parametrize("value", [0.0, -1.0, float("inf"), float("nan")], ids=["zero", "negative", "inf", "nan"])
def test_a_value_without_growth_is_refused(value: float) -> None:
    with pytest.raises(RuntimeError, match="^no growing eigenvalue"):
        cgt.growth_string(value)
    with pytest.raises(RuntimeError, match="^no growing root"):
        cgt.period_string(value)


def test_exchanged_labels_are_refused_by_the_predicted_string() -> None:
    slope, isotropic = found()
    exchanged = [{**isotropic, "closure": "slope"}, {**slope, "closure": "isotropic"}]
    with pytest.raises(RuntimeError, match="^the slope growth time left its predicted string: 1.0731"):
        cgt.validate(cgt.build_rows(exchanged))


def test_discretizations_that_disagree_are_refused() -> None:
    with pytest.raises(RuntimeError, match="^the discretizations of the slope closure disagree at 7 decimals"):
        cgt.build_rows(found(), decimals=7)
    moved = found()
    moved[1]["s2"][2] = 1 / 1.07304**2  # one coarse-grid value past the lower end of 1.0731
    with pytest.raises(RuntimeError, match="^the discretizations of the isotropic closure disagree at 4 decimals"):
        cgt.build_rows(moved)


def test_validate_refuses_another_verdict_and_a_missing_closure() -> None:
    rows = cgt.build_rows(found())
    with pytest.raises(RuntimeError, match="^the search verdict of the slope closure reads: unresolved"):
        cgt.validate([{**rows[0], "verdict": "unresolved: grids disagree"}, rows[1]])
    with pytest.raises(RuntimeError, match="^the closures of the record moved"):
        cgt.validate(rows[:1])


@pytest.mark.parametrize(
    ("roots", "message"),
    [([0.9318] * 8, "^the shooting root 0.9318 gives 1.0732"), ([0.9319] * 7, "^7 isotropic shooting roots")],
    ids=["moved-root", "missing-root"],
)
def test_validate_refuses_shooting_roots_that_moved(
    roots: list[float], message: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shooting = tmp_path / "shooting.json"
    shooting.write_text(json.dumps({"roots": [{"closure": "isotropic", "re_s": root} for root in roots]}))
    monkeypatch.setattr(cgt, "SHOOTING", str(shooting))
    with pytest.raises(RuntimeError, match=message):
        cgt.validate(cgt.build_rows(found()))


def test_growth_values_reads_both_grids_and_refuses_an_unconverged_top(monkeypatch: pytest.MonkeyPatch) -> None:
    def search_row(top: float) -> Any:
        grid = {"converged_growing_s2": [[2.25, 0.0]], "max_re_s2_n_hi": top, "max_re_s2_n_lo": 2.5}
        return lambda item: {"verdict": cgt.VERDICT, "grids": {str(scale): dict(grid) for scale in cgt.cws.GRID_SCALES}}

    monkeypatch.setattr(cgt.cws, "_search_item", search_row(2.25))
    if cgt.growth_values("slope") != {"closure": "slope", "verdict": cgt.VERDICT, "s2": [2.5, 2.25, 2.5, 2.25]}:
        raise AssertionError(f"the four values moved: {cgt.growth_values('slope')}")
    monkeypatch.setattr(cgt.cws, "_search_item", search_row(2.75))
    with pytest.raises(RuntimeError, match="^the top fine-grid eigenvalue of the slope closure at map scale 2.0"):
        cgt.growth_values("slope")
