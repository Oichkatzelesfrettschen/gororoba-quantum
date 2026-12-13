"""Contracts for scripts/cataldo_throat_response.py: the exact shell budgets, the stiffness wiring and each verdict.

The E6 values are recomputed here from the closed forms of the prediction record in exact rationals and math.sqrt,
which import nothing from the script. The E5 search, and every comparison of a recomputed value with the retained
record, run only through the record's --check gate.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import cataldo_throat_response as ctr
import cataldo_wormhole_stability as cws
import numpy as np
import pytest
import sympy as sp

from parallel import ordered_map

ROOT = Path(__file__).resolve().parents[2]
RECORD = "docs/evidence/cataldo-throat-response/response.json"


def record() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads((ROOT / RECORD).read_text(encoding="utf-8"))
    return loaded


def check(condition: bool, message: object = "") -> None:
    if not condition:
        raise AssertionError(message)


def sci(value: float) -> str:
    return format(Decimal(repr(value)), ".5e")


@pytest.fixture(scope="module")
def e6() -> dict[str, Any]:
    return ctr.e6_record()


def test_e6_controls_and_closed_forms_hold(e6: dict[str, Any]) -> None:
    check(all(e6["checks"].values()), e6["checks"])
    check(e6["bare"]["M_r"] == "-1.33333e+0" and e6["bare"]["M_E"] == "-3.33333e-1")
    check(e6["bare"]["M_t"] == sci(2 * math.log(4 / 3)), e6["bare"])


def test_e6_rows_match_independent_closed_forms(e6: dict[str, Any]) -> None:
    for row in e6["rows"]:
        a = Fraction(row["a"])
        x = float(a)
        root = math.sqrt((3 * x + 1) * (x - 1) / 3)
        b = 2 / 3 + 1 / (3 * x)
        check(row["family_A"]["M_r"] == sci(-2 * root - 4 / (3 * x)), row)
        check(row["family_A"]["M_E"] == sci(-2 * root - 1 / (3 * x)), row)
        check(row["family_B"]["M_r"] == sci(float(-Fraction(4, 3) * (1 - 1 / a))), row)
        check(row["family_B"]["M_E"] == sci(float(-Fraction(1, 3) * (1 - 1 / a))), row)
        check(row["family_B_pressure"] == sci(1 / (16 * math.pi * x**3 * math.sqrt(1 - b / x))), row)
        check(row["family_A"]["M_t"] == sci(2 * math.log((3 * x + 1) / (3 * x)) - 3 * x * root / (3 * x + 1)), row)
        check(
            row["family_B"]["M_t"] == sci(2 * math.log(4 * x / (3 * x + 1)) + 1 / (2 * x * math.sqrt(1 - b / x))), row
        )
        check(row["family_B_sigma"] == "0")
        bare_t = 2 * math.log(4 / 3)
        b_t = 2 * math.log(4 * x / (3 * x + 1)) + 1 / (2 * x * math.sqrt(1 - b / x))
        check(row["B_t_against_bare"] == (1 if b_t > bare_t else -1), row)
        check(row["A_exceeds_bare"] == {"M_r": True, "M_E": True})
        check(row["B_below_bare"] == {"M_r": True, "M_E": True})


def poisson_visser_holds(sign: int) -> bool:
    """The Schwarzschild shell density equals the Poisson-Visser closed form with the inner normal along sign d/dr."""
    a, mass = sp.Symbol("A", positive=True), sp.Symbol("M", positive=True)
    s_phi, s_f = ctr.schwarzschild(mass)
    sigma, _ = ctr.shell(ctr.curvature(s_phi, s_f, a, sign=sign), ctr.curvature(s_phi, s_f, a))
    return bool(sp.simplify(sigma + sp.sqrt(1 - 2 * mass / a) / (2 * sp.pi * a)) == 0)


def conservation_holds(drop: str) -> bool:
    bulk = ctr.matter(ctr.CATALDO_PHI, ctr.CATALDO_F, drop)
    return bool(ctr.conservation_residual(ctr.CATALDO_PHI, ctr.CATALDO_F, bulk) == 0)


def family_a_meets_closed_form(weight: int) -> bool:
    """Family A's M_r at the first shell radius, with its shell terms scaled by weight, against T1's closed form."""
    radius = ctr.SHELL_RADII[0]
    at = sp.Rational(radius.numerator, radius.denominator)
    # Two sides of int_a^oo (8 pi)(rho + p_r) r^2 dr / 2 with (8 pi)(rho + p_r) = -4/(3 r^4); the integral itself is
    # checked by test_e6_rows_match_independent_closed_forms.
    exterior = {"M_r": -sp.Rational(4, 3) / at, "M_t": sp.Integer(0), "M_E": sp.Integer(0)}
    inner = ctr.curvature(ctr.CATALDO_PHI, ctr.CATALDO_F, at, sign=-1)
    sigma, pressure = ctr.shell(inner, ctr.curvature(ctr.CATALDO_PHI, ctr.CATALDO_F, at))
    budget = ctr.measures(exterior, sigma * weight, pressure * weight, at, 1)
    return ctr.close(budget["M_r"], -2 * sp.sqrt((3 * at + 1) * (at - 1) / 3) - sp.Rational(4, 3) / at)


def identity_holds(case: tuple[Callable[[Any], bool], Any]) -> bool:
    function, argument = case
    return function(argument)


IDENTITY_PAIRS = (
    (poisson_visser_holds, -1, 1),
    (conservation_holds, "", "phi_squared"),
    (family_a_meets_closed_form, 1, 0),
)


def test_e6_identities_fail_on_their_mutants() -> None:
    # The unmarked counterpart of the audit test below: a reversed shell normal, a dropped Phi'^2 term and shells left
    # out of the family A budget each fail their identity on the smallest input that carries it.
    cases = [(function, argument) for function, kept, mutant in IDENTITY_PAIRS for argument in (kept, mutant)]
    found = ordered_map(identity_holds, cases, min_items=1)
    named = [(function.__name__, argument, holds) for (function, argument), holds in zip(cases, found, strict=True)]
    check(found == [True, False] * len(IDENTITY_PAIRS), named)


@pytest.mark.audit
@pytest.mark.parametrize(
    ("mutation", "invariant"),
    [
        ({"flip": True}, "poisson_visser_sigma"),
        ({"drop": "phi_squared"}, "cataldo_conservation"),
        ({"shell_terms": False}, "T1_closed_form"),
    ],
)
def test_e6_mutants_fail_their_checks(
    mutation: dict[str, Any], invariant: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(ctr, "SHELL_RADII", (Fraction(2),))
    check(not ctr.e6_record(**mutation)["checks"][invariant])


def test_decimal_refuses_a_rounding_end() -> None:
    check(ctr.decimal(Fraction(1, 3)) == "3.33333e-1")
    with pytest.raises(RuntimeError, match="rounding end"):
        ctr.decimal(Fraction(1234565, 10**6))


@pytest.mark.audit
def test_stiffness_enters_linearly_apart_from_beta() -> None:
    coefficients = ctr.reduced_coefficients()
    check(ctr.couplings(coefficients) == [])
    *_, beta, px, _ = cws.generic_reduction()["symbols"]
    check(ctr.couplings([coefficients[0] + px * beta]) == [(1, 1)])


BETA, PX, REST = sp.symbols("beta p_x rest")


@pytest.mark.parametrize(
    ("expressions", "flagged"),
    [
        ([1 + PX + BETA**2 * REST], []),
        ([1 + PX * BETA], [(1, 1)]),
        ([PX**2 + BETA], [(2, 0)]),
        ([1 + PX * BETA, PX**2 + BETA, 1 + PX], [(1, 1), (2, 0)]),
        ([PX**3 + PX * BETA**2 * REST], [(1, 2), (3, 0)]),
    ],
    ids=["linear", "product", "square", "union-over-expressions", "higher-order"],
)
def test_couplings_flags_stiffness_products(
    expressions: list[sp.Expr], flagged: list[tuple[int, int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    # The unmarked counterpart of the audit test above, on stand-in expressions in stand-in symbols: the generic
    # reduction takes 3.8 s to 4.35 s cold (x86-64 compute workstation, CPython 3.14.7), and the self-test gate checks
    # couplings() on it.
    monkeypatch.setattr(cws, "generic_reduction", lambda: {"symbols": (REST, BETA, PX, REST)})
    found = ctr.couplings(expressions)
    check(found == flagged, found)


def stand_in_lambdas(closure: str) -> tuple[list[Any], Any, None]:
    """Cheap closures shaped as _background_lambdas returns them; stiff:C is affine in C, nonzero at C = 0, with its own
    weight."""
    if closure == "slope":
        coefficients = [lambda y: 1 + y**2, lambda y: -4 / y, lambda y: 2 + y]
    else:
        c = float(Fraction(closure.split(":")[1]))
        coefficients = [lambda y: 3 + c * y, lambda y: 0.5 + c + 0 * y, lambda y: 1 + c * y**2]
        return coefficients, lambda y: 2 + c * y, None
    return coefficients, lambda y: 1 + 0 * y, None


def test_stiffslope_adds_the_stiff_difference_to_the_slope_closure(monkeypatch: pytest.MonkeyPatch) -> None:
    # The unmarked counterpart of the audit test below, on stand-in closures: at C = 0 the stiff closures cancel and
    # the tables equal the slope closure's; at C = 2 the tables are rebuilt from the slope coefficients moved by the
    # stiff closures' difference, with the slope weight.
    monkeypatch.setattr(cws, "_background_lambdas", lambda omega, closure: stand_in_lambdas(closure))
    monkeypatch.setattr(ctr, "_lambdas", stand_in_lambdas)
    y0, l_out, match = cws.SHOOT_Y0[1], 4.0, 2.0
    plain = cws._Shooting("slope", l_out, y0, match=match)
    zero = ctr.StiffSlope(Fraction(0), l_out, y0, match)
    for ours, theirs in zip((*zero.at_nodes, *zero.at_mids), (*plain.at_nodes, *plain.at_mids), strict=True):
        check(np.array_equal(ours, theirs))
    two = ctr.StiffSlope(Fraction(2), l_out, y0, match)
    (f, w, _), (a, _, _), (b, _, _) = (stand_in_lambdas(name) for name in ("slope", "stiff:2", "stiff:0"))

    def moved(k: int) -> Callable[[Any], Any]:
        return lambda y: f[k](y) + (a[k](y) - b[k](y))

    expected = cws._Shooting("slope", l_out, y0, match=match)
    expected.coeffs = (moved(0), moved(1), moved(2), w)
    mids = 0.5 * (expected.nodes[1:] + expected.nodes[:-1])
    tables = (*expected._table(expected.nodes), *expected._table(mids))
    for ours, theirs in zip((*two.at_nodes, *two.at_mids), tables, strict=True):
        check(np.array_equal(ours, theirs))
    check(two.c0z == float(moved(2)(1e-7)), two.c0z)


@pytest.mark.audit
def test_stiffslope_at_zero_is_the_slope_closure() -> None:
    plain = cws._Shooting("slope", 30.0, cws.SHOOT_Y0[1], match=cws.SHOOT_MATCH_FAST)
    stiff = ctr.StiffSlope(Fraction(0), 30.0, cws.SHOOT_Y0[1], match=cws.SHOOT_MATCH_FAST)
    for ours, theirs in zip(stiff.at_nodes, plain.at_nodes, strict=True):
        check(np.array_equal(ours, theirs))
    for ours, theirs in zip(stiff.at_mids, plain.at_mids, strict=True):
        check(np.array_equal(ours, theirs))
    s2, _ = stiff.root(complex(ctr.SLOPE_S2, 0.0), "robin")
    check(abs(s2 - ctr.SLOPE_S2) < 1e-5)


def test_retained_verdicts() -> None:
    slope = record()["e5_slope"]
    check(slope["neutral_c"] is None)
    check(ctr.verdicts_e5(slope) == slope["verdicts"], slope["verdicts"])
    check(slope["verdicts"]["S1_neutral_c_in_range"] is False)
    check(slope["verdicts"]["S2_real_root_growing_below"] is True)
    check(str(slope["verdicts"]["S4_time_at_ten_in_range"]).startswith("untested"))
    check([row["c"] for row in slope["real_branch"]] == [str(c) for c in ctr.REAL_GRID])
    check(all(row["variants_agree"] and row["axis_sign_changes"] == 1 for row in slope["real_branch"]))
    # The robin start of W(0) is complex below C = 8 sqrt(5) - 16 = 1.8885 and real above it.
    signs = slope["w0_sign"]
    check([c for c, v in signs.items() if v == "complex"] == ["0", "1"], signs)
    control = record()["e5_isotropic_control"]
    check(control["neutral_c"] == "3.2770")


def test_shared_precision() -> None:
    check(ctr.shared([1.84122, 1.84131]) == "1.841")
    check(ctr.shared([0.67121, 0.67124]) == "0.6712")
