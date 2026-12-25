"""The surreal spine and the statements derived from it: every self-test identity and each derived check."""

from __future__ import annotations

import sys
from fractions import Fraction as F
from pathlib import Path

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


def test_derived_statements() -> None:
    for fn in (sd.d1, sd.d2, sd.d3, sd.d4, sd.d5):
        _req(fn().startswith("D"))


def test_zero_divisor_criterion_rejects_a_scaled_half() -> None:
    x = [F(0)] * 16
    x[1], x[10] = F(1), F(1)
    _req(sd.criterion(x) and sd.rank(sd.left_matrix(x)) == 12)
    x[10] = F(2)
    _req(not sd.criterion(x) and sd.rank(sd.left_matrix(x)) == 16)
