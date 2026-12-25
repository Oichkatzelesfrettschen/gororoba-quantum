"""The surreal spine and the statements derived from it: every self-test identity and each derived check."""

from __future__ import annotations

import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import surreal_core as sc  # noqa: E402
import surreal_derive as sd  # noqa: E402


def _req(ok: object, what: str = "check") -> None:
    if not ok:
        raise AssertionError(what)


def test_spine_self_test() -> None:
    _req("all identities hold" in sc.self_test())


def test_order_rule_and_the_form_that_is_no_number() -> None:
    one = sc.form([sc.ZERO])
    _req(sc.le(sc.ZERO, one) and not sc.le(one, sc.ZERO))
    _req(not sc.is_number(sc.form([one], [one])))


def test_third_is_not_born_on_a_finite_day() -> None:
    prefix = sc.real_sign_prefix(F(1, 3), 40)
    _req(len(prefix) == 40 and sc.from_sign_expansion(prefix) != F(1, 3))


@pytest.mark.parametrize("name", ["d1", "d2", "d3", "d4", "d5", "d6"])
def test_derived_statement(name: str) -> None:
    _req(getattr(sd, name)().startswith(name.upper()))


def test_zero_divisor_criterion_rejects_a_scaled_half() -> None:
    x = [F(0)] * 16
    x[1], x[10] = F(1), F(1)
    _req(sd.criterion(x) and sd.rank(sd.left_matrix(x)) == 12)
    x[10] = F(2)
    _req(not sd.criterion(x) and sd.rank(sd.left_matrix(x)) == 16)


def test_level_five_criterion_needs_both_components_and_both_real_parts() -> None:
    _req(sd.level_five_parts(sd.sparse({1: 1, 10: 1, 24: 2})) == (True, False, True))
    _req(sd.level_five_parts(sd.sparse({1: 1, 18: 1, 16: 1})) == (False, True, True))
    _req(sd.left_rank(sd.sparse({1: 1, 18: 1})) == 20 and sd.left_rank(sd.sparse({1: 1, 18: 1, 16: 1})) == 32)
