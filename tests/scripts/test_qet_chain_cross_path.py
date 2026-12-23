"""The comparison of a chain record across numeric paths: what it accepts, and one mutant for each rule."""

from __future__ import annotations

import copy
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import qet_chain_cross_path as cross_path
import qet_chain_reference as chain_reference

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/qet-chain-reference/record.json"
Record = dict[str, Any]


@pytest.fixture(scope="module")
def stored() -> Record:
    record: Record = json.loads(RECORD.read_text(encoding="utf-8"))
    return record


def body(record: Record) -> Record:
    return {key: value for key, value in copy.deepcopy(record).items() if key != "environment"}


def recorded_margin(record: Record) -> cross_path.MarginAt:
    """The margin each recorded pair has when this path agrees with the record exactly."""
    margins = {
        (n, k, tuple(summary["passivity_margin_min_pair"])): summary["passivity_margin_min"]
        for _, n, k, summary in cross_path.minimum_pairs(record)
    }
    ordered = record["phases"]["ordered"]
    margins[(record["model"]["n_long"], ordered["k"], (29, 30))] = ordered["all_pairs"]["passivity_margin_min"]
    return lambda n, k, pair: margins.get((n, k, pair), 0.0)


def compare(stored: Record, edit: Callable[[Record], None]) -> dict[str, int]:
    left, right = body(stored), body(stored)
    edit(right)
    return cross_path.compare(left, right, recorded_margin(stored))


def shift(*path: str | int, by: float = 0.0, factor: float = 1.0) -> Callable[[Record], None]:
    def edit(record: Record) -> None:
        node: Any = record
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = node[path[-1]] * factor + by

    return edit


def put(*path: str | int, value: Any) -> Callable[[Record], None]:
    def edit(record: Record) -> None:
        node: Any = record
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value

    return edit


ORDERED = ("phases", "ordered")
INSIDE = {
    "a correlator in its last bits": shift(*ORDERED, "curve", 0, "A_ab", by=5e-15),
    "an energy at the rounding floor": shift(*ORDERED, "curve", 20, "E_B", by=2e-14),
    "a residual's digits": shift("two_qubit", 0, "max_abs_difference_E_A", factor=3.0),
    "an exponential fit": shift("phases", "paramagnet", "fit", "kappa", by=1.1e-8),
    "another pair that attains the minimum": put(*ORDERED, "all_pairs", "passivity_margin_min_pair", value=[29, 30]),
    "the orientation of an unresolved mode": put("dense_agreement", 0, "ground_state_flipped_orientation", value=True),
}
OUTSIDE = {
    "a correlator just past its bound": shift(*ORDERED, "curve", 9, "YY", by=3e-14),
    "an energy just past its bound": shift(*ORDERED, "curve", 20, "E_B", by=3e-12),
    "an angle just past its limit": put("dense_agreement", 0, "max_abs_difference", "angle", value=2e-6),
    "an input of the model": shift("model", "noise_floor", by=5e-13),
    "the product state": shift("product_state", "max_abs_E_B", by=9e-11),
    "a coupling": shift(*ORDERED, "k", factor=1 + 1e-10),
    "a band edge": shift("prediction_check", "ordered_kappa", "band", 0, by=1e-12),
    "a pair that misses the minimum": put(*ORDERED, "all_pairs", "passivity_margin_min_pair", value=[3, 9]),
    "a value that is no number": put(*ORDERED, "curve", 0, "A_ab", value=float("nan")),
    "a pair outside the chain": put(*ORDERED, "all_pairs", "passivity_margin_min_pair", value=[-999, 999]),
    "a correlator": shift(*ORDERED, "curve", 0, "A_ab", by=1e-10),
    "a small closed form": shift(*ORDERED, "curve", 9, "E_B_closed", factor=1.001),
    "a power fit": shift("critical_scaling", 4, "fit_E_B", "exponent", by=2e-8),
    "a value read from a fit": shift("prediction_check", "ordered_kappa", "value", by=1e-3),
    "a dense wrong-sign minimum": shift("dense_agreement", 0, "dense_wrong_sign_rise_minus_E_B_min", by=5e-9),
    "a residual above its limit": put("two_qubit", 0, "max_abs_difference_E_A", value=2e-10),
    "a negative residual": put("two_qubit", 0, "max_abs_difference_E_A", value=-1e-16),
    "a decision": put("prediction_check", "ordered_kappa", "within", value=False),
    "a count": put(*ORDERED, "fit", "points", value=8),
    "a string": put("schema", value="qet-chain-reference/3"),
    "a script digest": put("sources", "qet_chain_reference.py", value="0" * 64),
    "a missing row": lambda record: record["phases"]["ordered"]["curve"].pop(),
    "an extra key": put("phases", "ordered", "extra", value=1),
    "an integer in place of a float": put(*ORDERED, "curve", 0, "A_ab", value=0),
}


@pytest.mark.parametrize("edit", INSIDE.values(), ids=INSIDE.keys())
def test_rounding_between_paths_is_accepted(stored: Record, edit: Callable[[Record], None]) -> None:
    counts = compare(stored, edit)
    if counts["bounded"] < 1000 or counts["exact"] < 500 or counts["tied pairs"] != 16 or counts["decisions"] < 30:
        raise AssertionError(f"a rule lost its fields: {counts}")


def test_the_count_of_moved_fields_separates_an_equal_record_from_a_moved_one(stored: Record) -> None:
    equal = compare(stored, lambda record: None)
    moved = compare(stored, shift(*ORDERED, "curve", 0, "A_ab", by=5e-15))
    if (equal["moved"], moved["moved"]) != (0, 1):
        raise AssertionError(f"moved fields {equal['moved']} and {moved['moved']}")


@pytest.mark.parametrize("edit", OUTSIDE.values(), ids=OUTSIDE.keys())
def test_a_change_beyond_its_rule_is_refused(stored: Record, edit: Callable[[Record], None]) -> None:
    with pytest.raises(ValueError):
        compare(stored, edit)


def test_a_recorded_pair_that_misses_the_minimum_here_is_refused(stored: Record) -> None:
    with pytest.raises(ValueError, match="has margin"):
        cross_path.compare(body(stored), body(stored), lambda n, k, pair: recorded_margin(stored)(n, k, pair) + 1e-6)


def test_the_pairs_that_tie_with_the_minimum_and_one_that_does_not(stored: Record) -> None:
    summary, k = stored["phases"]["ordered"]["all_pairs"], stored["phases"]["ordered"]["k"]
    a, b = summary["passivity_margin_min_pair"]
    n, least = chain_reference.CHAIN_LENGTH, summary["passivity_margin_min"]
    tied = ((a, b), (a - 1, b - 1), (n - 1 - a, n - 1 - b))
    with chain_reference.single_blas_thread():
        margins = [chain_reference.margin_at(n, k, pair) for pair in tied]
        apart = chain_reference.margin_at(n, k, (a, b + 1))
    if max(abs(margin - least) for margin in margins) > cross_path.ENERGY + cross_path.RELATIVE * least:
        raise AssertionError(f"the recorded pair, its neighbor or its mirror leaves the minimum: {margins}")
    if abs(apart - least) < 1e-9:
        raise AssertionError("a pair two sites apart ties with the minimum, so the rule separates nothing")


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("prediction_check", "ordered_kappa", "value"), 2.36 + 5e-5),
        (("prediction_check", "addendum_exponent_sequence", "values", 1), 4.046273835),
        (("dense_agreement", 0, "dense_wrong_sign_rise_minus_E_B_min"), 5e-10),
        (("phases", "ordered", "all_pairs", "no_communication_max"), -5e-13),
        (("prediction_check", "ordered_E_B_fall_d4_to_d12", "value"), 1000.0),
    ],
)
def test_a_value_within_its_bound_of_an_edge_fails_closed(
    stored: Record, path: tuple[str | int, ...], value: float
) -> None:
    record = body(stored)
    put(*path, value=value)(record)
    with pytest.raises(ValueError, match="within its bound"):
        cross_path.decisions(record, cross_path.derived_bounds(record))


def test_one_path_admits_bytes_alone_and_another_path_the_bounds(stored: Record) -> None:
    here = copy.deepcopy(stored["environment"])
    other = here | {"numpy_dispatch": ["X86_V3"]}
    moved = body(stored)
    shift(*ORDERED, "curve", 0, "A_ab", by=5e-15)(moved)
    moved["phases"]["ordered"]["curve"][20]["E_B"] += 2e-14
    if "byte for byte" not in chain_reference.check_record(stored, body(stored), here):
        raise AssertionError("an equal record on its own path is not reported as a byte match")
    with pytest.raises(ValueError, match="numeric path that wrote it"):
        chain_reference.check_record(stored, moved, here)
    flipped = copy.deepcopy(stored)
    put("environment", "orientation_corrected_at_n64", "ordered", value=True)(flipped)
    with pytest.raises(ValueError, match="orientation flags"):
        chain_reference.check_record(flipped, body(stored), here)
    with chain_reference.single_blas_thread():
        if "another numeric path" not in chain_reference.check_record(stored, moved, other):
            raise AssertionError("the bounds did not apply on another path")


@pytest.mark.parametrize(
    "path",
    [(*ORDERED, "all_pairs", "max_abs_E_B_minus_closed"), ("two_qubit", 0, "max_abs_difference_E_B")],
)
def test_a_stored_residual_above_the_threshold_of_its_producer_is_refused(
    stored: Record, path: tuple[str | int, ...]
) -> None:
    other = stored["environment"] | {"numpy_dispatch": ["X86_V3"]}
    faulty = copy.deepcopy(stored)
    put(*path, value=5e-11)(faulty)
    compare(stored, put(*path, value=5e-11))
    with pytest.raises(ValueError, match="closed form"):
        chain_reference.check_record(faulty, body(stored), other)


def test_a_record_without_its_environment_is_refused(stored: Record) -> None:
    with pytest.raises(ValueError, match="environment"):
        chain_reference.check_record(body(stored), body(stored), stored["environment"])


@pytest.mark.parametrize("key", ["python", "numpy", "scipy", "machine", "numpy_dispatch", "blas"])
def test_each_environment_key_separates_two_paths(stored: Record, key: str) -> None:
    written = stored["environment"]
    if not cross_path.same_path(written, copy.deepcopy(written)):
        raise AssertionError("a path differs from itself")
    if cross_path.same_path(written, written | {key: "other"}) or cross_path.same_path(
        written, {name: value for name, value in written.items() if name != key}
    ):
        raise AssertionError(f"{key} does not separate two paths")
