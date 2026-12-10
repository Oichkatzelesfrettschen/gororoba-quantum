"""Tests of scripts/cd_alternativity_moment_max.py: the gradient, exact values, witnesses and the verdicts."""

from __future__ import annotations

import copy
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_alternativity_moment_max as amax  # noqa: E402


def stored() -> dict[str, Any]:
    record: dict[str, Any] = json.loads(amax.RECORD.read_text(encoding="utf-8"))
    return record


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


def test_float_value_matches_exact() -> None:
    rng = np.random.default_rng(amax.SEED)
    vector = [int(x) for x in rng.integers(-3, 4, size=32)]
    table = amax.table_for(32).astype(np.float64)
    value = amax.value_and_gradient(np.array(vector, dtype=np.float64), table)[0]
    if abs(value - float(amax.exact_value(vector, 32))) > 1e-9:
        raise AssertionError(value)


def test_verdicts_on_a_constructed_record() -> None:
    record = stored()
    if amax.verdicts(record) != record["verdicts"]:
        raise AssertionError("stored verdicts")
    above = copy.deepcopy(record)
    above["search"][3]["starts"]["gaussian"]["above_bound"] = 1
    if amax.verdicts(above)["P1"]:
        raise AssertionError("a start above 88 left P1 standing")
    short = copy.deepcopy(record)
    short["search"][3]["best"] = 87.9
    if amax.verdicts(short)["P2"]:
        raise AssertionError("a best value below 88 left P2 standing")
    saddle = copy.deepcopy(record)
    saddle["search"][4]["hessian_top"] = 1.0
    if amax.verdicts(saddle)["P4"]:
        raise AssertionError("a positive tangent curvature left P4 standing")
    control = copy.deepcopy(record)
    control["search"][1]["end_values"] = {"7.9000": 1}
    if amax.verdicts(control)["C1"]:
        raise AssertionError("a Hurwitz value off 8 left C1 standing")
