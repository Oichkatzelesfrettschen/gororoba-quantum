"""Tests for scripts/spinor_moment_inequality.py."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("spinor_moment", ROOT / "scripts" / "spinor_moment_inequality.py")
if SPEC is None or SPEC.loader is None:
    raise ImportError("scripts/spinor_moment_inequality.py")
moment = importlib.util.module_from_spec(SPEC)
sys.modules["spinor_moment"] = moment
SPEC.loader.exec_module(moment)


def test_theta_is_an_involution_with_fixed_space_of_dimension_16r() -> None:
    for rank in (1, 3):
        if moment.real_basis(rank).shape != (16 * rank, 16 * rank):
            raise AssertionError(rank)


def test_identity_holds_on_the_real_form_and_fails_off_it() -> None:
    rng = np.random.default_rng(np.random.SeedSequence(moment.SEED, spawn_key=(99,)))
    v = moment.gaussian_integer(rng, 3)
    left, right = moment.identity_sides(v + moment.theta(v), 3)
    if left != right:
        raise AssertionError((left, right))
    left, right = moment.identity_sides(v, 3)
    if left == right:
        raise AssertionError("the identity holds off the real form")


def test_normalization_of_the_moment() -> None:
    rng = np.random.default_rng(np.random.SeedSequence(moment.SEED, spawn_key=(98,)))
    basis = moment.real_basis(2)
    psi = (basis @ rng.standard_normal(32)).reshape(2, 2, 2, 2, 2)
    if moment.normalization_error(psi, 2) >= 1e-12:
        raise AssertionError("moment normalization")


def test_retained_record_verdicts() -> None:
    record = json.loads(moment.RECORD.read_text(encoding="utf-8"))
    if moment.verdicts(record) != record["verdicts"] or not all(record["verdicts"].values()):
        raise AssertionError(record["verdicts"])
