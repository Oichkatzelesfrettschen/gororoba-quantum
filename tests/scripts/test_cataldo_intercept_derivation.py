"""Contracts for scripts/cataldo_intercept_derivation.py: the inner constants, the Born term and the integer
relation of the omega = 1 intercept."""

from __future__ import annotations

import cataldo_intercept_derivation as cid
import mpmath
import sympy as sp


def test_inner_constants_come_from_their_integrals() -> None:
    # I = (pi/6)(4 ln 2 - 1) and C = 8/9; a wrong antiderivative, a dropped boundary term or Euler's integral with the
    # wrong sign moves I, and a wrong large-x subtraction moves C.
    k = cid.inner_constants()
    if sp.simplify(k["I"] - sp.pi / 6 * (4 * sp.log(2) - 1)) != 0 or k["C"] != sp.Rational(8, 9):
        raise AssertionError(f"I = {k['I']}, C = {k['C']}")


def test_born_term_expansion_has_the_matching_logarithm() -> None:
    # The rho ln rho coefficient of f1 must be -2i/3, the value the inner -(2/3) x ln x term requires.
    rho, series = cid.born_term()
    coefficient = sp.expand(series).coeff(rho * sp.log(rho))
    if sp.simplify(coefficient + sp.Rational(2, 3) * sp.I) != 0:
        raise AssertionError(f"rho ln rho coefficient {coefficient}")


def test_born_term_real_linear_coefficient_is_minus_pi_over_three() -> None:
    # The real rho coefficient -pi/3 fixes Im a_2 and, through it, half of e = 8/3; a wrong branch of log(-2 i rho)
    # moves it.
    rho, series = cid.born_term()
    linear = sp.expand(series).coeff(rho, 1)
    if sp.simplify(sp.re(linear) + sp.pi / 3) != 0:
        raise AssertionError(f"rho coefficient {linear}")


def test_h_closed_form_value() -> None:
    # h = (8/3) d + 152/135 - 32/(3 pi^2) = 0.897243485737...; a sign slip in any term moves it by more than 1e-3.
    with mpmath.workdps(30):
        value = cid.h_closed_mp()
    if abs(value - mpmath.mpf("0.897243485737")) > mpmath.mpf("1e-11"):
        raise AssertionError(f"h closed form {value}")


def test_assembly_returns_the_closed_forms() -> None:
    sym = cid.symbolic_assembly()
    if sym["d_minus_closed"] != 0 or sym["e_minus_8_3"] != 0:
        raise AssertionError(f"d - d_closed = {sym['d_minus_closed']}, e - 8/3 = {sym['e_minus_8_3']}")


def test_assembly_is_sensitive_to_the_inner_constant() -> None:
    # C = 1 in place of 8/9 moves d by 4 (1 - 8/9) = 4/9; an assembly that ignores C would not move.
    mutant = cid.symbolic_assembly(c8_override=sp.Integer(1))
    if sp.simplify(mutant["d_minus_closed"] - sp.Rational(4, 9)) != 0:
        raise AssertionError(f"mutant d - d_closed = {mutant['d_minus_closed']}")


def test_relation_search_rejects_an_unrelated_number() -> None:
    with mpmath.workdps(cid.PSLQ_DIGITS + 10):
        closed, unrelated = cid.d_closed_mp(), mpmath.sqrt(2) + mpmath.e
    if cid.relation(closed, cid.relation_basis()) != list(cid.EXPECTED_RELATION):
        raise AssertionError("closed form does not return its relation")
    if cid.relation(unrelated, cid.relation_basis()) is not None:
        raise AssertionError("a relation for sqrt(2) + e")
