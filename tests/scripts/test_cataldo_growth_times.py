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


def test_a_time_inside_the_values_that_round_to_zero_is_written() -> None:
    # 2**-15 = 0.0000305 lies inside the values that round to 0.0000, whose low end is below zero.
    if cgt.growth_string(2.0**30) != "0.0000" or cgt.period_string(2.0**15) != "0.0000":
        raise AssertionError("a time that rounds to zero moved")
    # 1/sqrt(4e8) and 1/2e4 are 0.00005, the end between 0.0000 and 0.0001.
    with pytest.raises(RuntimeError, match="^growth time on a rounding end"):
        cgt.growth_string(4e8)
    with pytest.raises(RuntimeError, match="^growth time on a rounding end"):
        cgt.period_string(2e4)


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


def test_an_isotropic_string_that_moved_is_refused_beside_a_correct_slope_row() -> None:
    slope, isotropic = found()
    with pytest.raises(RuntimeError, match="^the isotropic growth time left its predicted string: 0.6712"):
        cgt.validate(cgt.build_rows([slope, {**slope, "closure": "isotropic"}]))
    moved = {**isotropic, "s2": [0.86850] * 4}  # 1/sqrt(0.86850) = 1.073038
    with pytest.raises(RuntimeError, match="^the isotropic growth time left its predicted string: 1.0730"):
        cgt.validate(cgt.build_rows([slope, moved]))


@pytest.mark.parametrize("index", [0, 1], ids=["slope", "isotropic"])
def test_each_closure_is_refused_at_seven_decimals(index: int) -> None:
    item = found()[index]
    with pytest.raises(RuntimeError, match=f"^the discretizations of the {item['closure']} closure disagree at 7"):
        cgt.growth_row(7, item)


@pytest.mark.parametrize(
    "position", [0, 1, 2, 3], ids=["scale-2-coarse", "scale-2-fine", "scale-4-coarse", "scale-4-fine"]
)
def test_one_discretization_that_moved_is_refused(position: int) -> None:
    moved = found()
    moved[1]["s2"][position] = 1 / 1.07304**2  # one value past the lower end of 1.0731
    with pytest.raises(RuntimeError, match="^the discretizations of the isotropic closure disagree at 4 decimals"):
        cgt.build_rows(moved)


def test_validate_refuses_another_verdict_and_a_missing_closure() -> None:
    rows = cgt.build_rows(found())
    with pytest.raises(RuntimeError, match="^the search verdict of the slope closure reads: unresolved"):
        cgt.validate([{**rows[0], "verdict": "unresolved: grids disagree"}, rows[1]])
    with pytest.raises(RuntimeError, match="^the closures of the record moved"):
        cgt.validate(rows[:1])


def shooting_roots(values: list[float]) -> list[dict[str, Any]]:
    settings = [(bc, l_out, y0) for bc in ("robin", "dirichlet") for l_out in (30.0, 60.0) for y0 in (1e-5, 1e-6)]
    return [
        {"closure": "isotropic", "bc": bc, "l_out": l_out, "y0": y0, "re_s": value}
        for (bc, l_out, y0), value in zip(settings, values, strict=False)
    ]


def repeated_setting() -> list[dict[str, Any]]:
    roots = shooting_roots([0.9319] * 8)
    return [*roots[:7], dict(roots[0])]


@pytest.mark.parametrize(
    ("roots", "message"),
    [
        (shooting_roots([*[0.9319] * 7, 0.9318]), "^the shooting root 0.9318 gives 1.0732"),
        (shooting_roots([0.9319] * 7), "^7 isotropic shooting roots under 7 settings"),
        (repeated_setting(), "^8 isotropic shooting roots under 7 settings"),
        ([*shooting_roots([0.9319] * 8), {"closure": "stiff:10", "re_s": 0.5}], None),
    ],
    ids=["last-root-moved", "missing-root", "repeated-setting", "another-closure-ignored"],
)
def test_validate_reads_eight_distinct_isotropic_shooting_roots(
    roots: list[dict[str, Any]], message: str | None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shooting = tmp_path / "shooting.json"
    shooting.write_text(json.dumps({"roots": roots}))
    monkeypatch.setattr(cgt, "SHOOTING", str(shooting))
    if message is None:
        cgt.validate(cgt.build_rows(found()))
        return
    with pytest.raises(RuntimeError, match=message):
        cgt.validate(cgt.build_rows(found()))


Spectra = dict[str, tuple[list[complex], list[complex]]]


def stub_search_row(spectra: Spectra) -> Any:
    return lambda item: ({"verdict": cgt.VERDICT}, spectra)


def test_growth_values_reads_the_growing_eigenvalue_of_each_spectrum(monkeypatch: pytest.MonkeyPatch) -> None:
    floor = cgt.cws.GROWTH_FLOOR
    spectra: Spectra = {"2.0": ([-1.0, 2.5, floor], [2.25, -0.5]), "4.0": ([2.75, 0.0], [-3.0, 0.5 * floor, 2.125])}
    monkeypatch.setattr(cgt.cws, "_search_row", stub_search_row(spectra))
    if cgt.growth_values("slope") != {"closure": "slope", "verdict": cgt.VERDICT, "s2": [2.5, 2.25, 2.75, 2.125]}:
        raise AssertionError(f"the four values moved: {cgt.growth_values('slope')}")


@pytest.mark.parametrize(
    ("spectrum", "message"),
    [
        ([2.25, 1e-3, -1.0], "^2 growing eigenvalues on the grid of 1200 points at map scale 4.0 of the slope closure"),
        ([-1.0, 0.0], "^0 growing eigenvalues on the grid of 1200 points at map scale 4.0"),
        (
            [2.22004 * (1 + 1e-3j), -1.0],
            "^the growing eigenvalue on the grid of 1200 points at map scale 4.0 of the slope",
        ),
        ([complex(2.25, 5e-324)], "^the growing eigenvalue on the grid of 1200 points at map scale 4.0 of the slope"),
    ],
    ids=["second-growing", "none-growing", "off-the-real-axis", "smallest-imaginary-part"],
)
def test_growth_values_refuses_a_spectrum_without_one_real_growing_eigenvalue(
    spectrum: list[complex], message: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    spectra: Spectra = {"2.0": ([2.5], [2.25]), "4.0": ([2.75], spectrum)}
    monkeypatch.setattr(cgt.cws, "_search_row", stub_search_row(spectra))
    with pytest.raises(RuntimeError, match=message):
        cgt.growth_values("slope")


def test_the_real_part_of_a_complex_eigenvalue_can_round_apart_from_its_growth_time() -> None:
    # s^2 = a (1 + 0.001i) with a = 2.220040: 1/sqrt(a) rounds to 0.6712 and 1/Re(s) to 0.6711, so the real part
    # alone would write a wrong string; growing_eigenvalue refuses such a value before any rounding.
    a = 2.220040
    rate = (complex(a, 1e-3 * a) ** 0.5).real
    if cgt.growth_string(a) != "0.6712" or cgt.period_string(rate) != "0.6711":
        raise AssertionError(f"the constructed case moved: {cgt.growth_string(a)}, {cgt.period_string(rate)}")
