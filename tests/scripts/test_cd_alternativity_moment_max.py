"""Tests of scripts/cd_alternativity_moment_max.py: the gradient, exact values, witnesses and the verdicts."""

from __future__ import annotations

import copy
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_alternativity_moment_max as amax  # noqa: E402


def stored() -> dict[str, Any]:
    record: dict[str, Any] = json.loads(amax.RECORD.read_text(encoding="utf-8"))
    return record


STORED_STARTS_64: dict[str, Any] = stored()["search"][4]["starts"]


def test_self_test() -> None:
    amax.self_test()


def test_bounds_and_spectra() -> None:
    if [amax.bound(d) for d in (4, 8, 16, 32, 64)] != [4, 8, 24, 88, 344]:
        raise AssertionError("bounds")
    for dim in (16, 32, 64):
        spectrum = amax.zero_divisor_spectrum(dim)
        if Fraction(sum(x * x for x in spectrum)).limit_denominator() != amax.bound(dim):
            raise AssertionError(dim)


def test_witness_reaches_eighty_eight() -> None:
    witness = stored()["witnesses"][1]
    support, signs = witness["example"]
    vector = [0] * 32
    for i, s in zip(support, signs, strict=True):
        vector[i] = s
    if amax.exact_value(vector, 32) != 88:
        raise AssertionError(witness["example"])
    if tuple(sorted(support)) not in amax.lift_supports(32) or len(amax.lift_supports(32)) != 42:
        raise AssertionError("the witness support is not an assessor lift")


def test_float_value_matches_exact() -> None:
    rng = np.random.default_rng(amax.SEED)
    vector = [int(x) for x in rng.integers(-3, 4, size=32)]
    table = amax.table_for(32).astype(np.float64)
    value = amax.value_and_gradient(np.array(vector, dtype=np.float64), table)[0]
    if abs(value - float(amax.exact_value(vector, 32))) > 1e-9:
        raise AssertionError(value)


def test_stored_certificates_are_exact() -> None:
    amax.recheck_certificates(stored())


@pytest.mark.parametrize(
    ("field", "value"),
    [("value", "89/1"), ("above_bound", True), ("numerators", ["1", "1"] + ["0"] * 30)],
)
def test_certificate_recheck_rejects_a_changed_certificate(field: str, value: Any) -> None:
    record = mutated(("search", 3, "certificate", field), value)
    with pytest.raises((RuntimeError, ValueError)):
        amax.recheck_certificates(record)


def mutated(path: tuple[Any, ...], value: Any) -> dict[str, Any]:
    record = copy.deepcopy(stored())
    node: Any = record
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    return record


@pytest.mark.parametrize(
    ("verdict", "path", "value"),
    [
        ("C1", ("search", 1, "starts", "gaussian", "max_deficit"), 4e-5),
        ("C1", ("search", 0, "starts", "mixed", "max_excess"), 2e-9),
        ("C1", ("search", 1, "starts"), {}),
        ("C2", ("search", 2, "certificate", "above_bound"), True),
        ("C2", ("search", 2, "best_gap"), 0.1),
        ("P1", ("search", 3, "starts", "gaussian", "max_excess"), 1e-8),
        ("P1", ("search", 3, "starts", "two_blade", "above_bound"), 1),
        ("P1", ("search", 3, "starts", "mixed", "max_excess"), math.nan),
        ("P1", ("search", 3, "certificate", "above_bound"), True),
        ("P2", ("search", 3, "best_gap"), 0.1),
        ("P2", ("search", 3, "spectrum_distance"), 1e-3),
        ("P3_bound", ("search", 4, "starts", "gaussian", "max_excess"), 1.0),
        ("P3_reach", ("search", 4, "best_gap"), math.nan),
        ("P4", ("search", 4, "hessian_top"), 1.0),
        ("P4", ("search", 3, "hessian_bottom"), 1.0),
        ("P4", ("search", 3, "hessian_top"), True),
        ("P1", ("search", 3, "bound"), "89"),
        ("P2", ("search", 3, "best_spectrum"), [88.0] + [0.0] * 31),
        ("P3_reach", ("search", 4, "starts"), {k: {**v, "reach_bound": 0} for k, v in STORED_STARTS_64.items()}),
    ],
)
def test_verdicts_reject_a_failing_record(verdict: str, path: tuple[Any, ...], value: Any) -> None:
    if not amax.verdicts(stored())[verdict]:
        raise AssertionError(f"{verdict} fails on the stored record")
    if amax.verdicts(mutated(path, value))[verdict]:
        raise AssertionError(f"{verdict} stood after {path} = {value!r}")


def test_stored_verdicts_match() -> None:
    record = stored()
    if amax.verdicts(record) != record["verdicts"]:
        raise AssertionError("stored verdicts")


def test_compare_skips_only_platform_certificate_fields() -> None:
    record = stored()
    other = copy.deepcopy(record)
    other["search"][1]["certificate"]["numerators"] = ["1"] * 8
    amax.compare(other, record)
    other["search"][1]["certificate"]["above_bound"] = True
    with pytest.raises(RuntimeError):
        amax.compare(other, record)
