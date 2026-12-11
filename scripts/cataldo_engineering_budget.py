"""Engineering budget of the omega = 3 Casimir-like wormhole: exact closed forms and decimal strings.

Claim. docs/evidence/cataldo-engineering-budget/budget.json holds the throat requirements, the ideal plate-cavity
figures, the general-omega tension-budget product and the proper-volume and affine factors at seven values of omega
of docs/notes/topics/casimir-wormhole-engineering-materials.md.
Each value is a closed form in pi, c, G, hbar, a throat radius r0 or a plate gap a. The throat forms take their
coefficients from the exact stress components of scripts/cataldo_wormhole_bounds.py (Cataldo, arXiv:2611.20168v1,
eqs. 40 and 42-44) and from the coordinate-volume integral of rho + p_r, computed here for symbolic omega.

Arithmetic. A closed form is a SymPy expression over positive symbols. An identity between two monomials is settled
on their exponent maps (primes, pi and symbols with rational exponents) with no tolerance, before any number exists.
The symbols then take exact rationals: c and h by SI definition, the CODATA G, the IAU 2015 nominal G M_sun, and each
input as the decimal it is quoted to. python-flint evaluates the expression as a ball at 256 bits, and a decimal
string is written once both ends of the ball round to it, half to even. The record holds strings and integers and no
float, so its bytes do not depend on the CPU, the C library or the thread count.

Inputs. Retained: the atomic stress scale (cataldo_wormhole_bounds.VISSER_BULK_ATOMIC_TENSION_J_M3); the growth
multipliers of the omega = 3 slope and isotropic closures, read from the table of
docs/notes/topics/casimir-wormhole-zpe-reconciliation.md and from the replayed record
docs/evidence/cataldo-wormhole/growth-times.json, the isotropic one also as 1/Re(s) of
docs/evidence/cataldo-stability-shooting/shooting.json; the one-side integral coefficients, ADM mass coefficient and
r_max of docs/evidence/cataldo-wormhole/ledger.json; the proper-volume and affine factors of
docs/evidence/cataldo-wormhole/bounds.json. Unverified, quoted from memory and not opened: the graphene sheet areal
mass, the graphene strength and the graphite interlayer spacing.

Controls. --self-test rejects four mutants, each by the requirement that names its defect: a one-side integral in
place of the two-sided one, a radial stress of flipped sign, one sheet's mass set against the pair allowance, and an
affine integrand whose exponent stays at 3/2, which agrees at omega = 3 and fails at every other sample.
Prediction records: docs/evidence/cataldo-engineering-budget/prediction.md, committed before this script existed, and
prediction-omega-factors.md beside it, committed before the factors ran away from omega = 3.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Callable
from fractions import Fraction
from functools import partial
from pathlib import Path
from typing import Any

import flint
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_wormhole_bounds as cwb  # noqa: E402

from parallel import ordered_map  # noqa: E402

LEDGER = "docs/evidence/cataldo-wormhole/ledger.json"
BOUNDS = "docs/evidence/cataldo-wormhole/bounds.json"
SHOOTING = "docs/evidence/cataldo-stability-shooting/shooting.json"
GROWTH_TABLE = "docs/notes/topics/casimir-wormhole-zpe-reconciliation.md"
GROWTH_TIMES = "docs/evidence/cataldo-wormhole/growth-times.json"

PRECISION_BITS = 256
DIGITS = 6
GROWTH_DIGITS = 4  # the retained growth multipliers carry four and five digits

Stress = Callable[[Any, Any], tuple[Any, Any, Any]]
"""Exact (kappa rho r0^2, kappa p_r r0^2, kappa p_t r0^2) at (omega, x = r/r0), on Fractions or SymPy expressions."""

C, G, HBAR, R0, GAP = sp.symbols("c G hbar r0 a", positive=True)
TENSION, DENSITY, STRESS, AREAL_MASS = sp.symbols("T rho P sigma", positive=True)
OMEGA = sp.Symbol("omega", real=True, nonzero=True)
X, CUT = sp.symbols("x X", positive=True)
TVAR = sp.Symbol("t", positive=True)  # u = r0/r = 1 - t^2
BRANCH = sp.Symbol("s", positive=True)  # omega = s on omega > 0 and omega = -(1 + s) on omega < -1
KAPPA = 8 * sp.pi * G / C**4
FORCE = C**4 / G

SPEED_OF_LIGHT = "299792458"
PLANCK_H = "6.62607015e-34"
NEWTON_G = "6.67430e-11"
G_M_SUN = "1.3271244e20"
JULIAN_YEAR_S = "31557600"

THROAT_OMEGA = Fraction(3)
REGRESSION_OMEGAS = (Fraction(-3, 2), Fraction(1, 2), Fraction(1), Fraction(3))
CUT_OMEGA = Fraction(1, 2)
FACTOR_OMEGAS = (Fraction(-2), Fraction(-3, 2), Fraction(1, 2), Fraction(1), Fraction(2), Fraction(3), Fraction(5))
LAPSE_RADII = (Fraction(5, 4), Fraction(2), Fraction(7))  # r/r0 where the lapse is set against the float exp_2phi
GROWTH_SLOPE = "0.6712"
GROWTH_ISOTROPIC = "1.0731"
ATOMIC_STRESS = "1.6e11"
GRAPHENE_STRENGTH = "1.3e11"
GRAPHENE_SHEET_AREAL_MASS = "7.63e-7"
GRAPHITE_SPACING = "3.35e-10"
PLATES = 2
THROAT_RADII = ("1", "1e3", "1e6", "1e8")
REFERENCE_RADIUS = "1e8"
GAPS = ("1e-6", "1e-7", "1e-8", "1e-9", GRAPHITE_SPACING)
POSITIVE_FORMS = (
    "density",
    "tension",
    "tangential",
    "budget",
    "adm_mass",
    "proper_factor",
    "affine_factor",
    "radius_for_tension",
    "radius_for_density",
    "equal_density_gap",
    "per_area",
    "cavity_density",
    "cavity_stress",
    "allowance",
    "pair_mass",
    "pair_over_allowance",
    "pair_mass_gap",
    "stress_gap",
    "mass_gap",
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def exact(text: str) -> Any:
    """The rational a decimal literal names."""
    value = Fraction(text)
    return sp.Rational(value.numerator, value.denominator)


def fraction(value: Any) -> Fraction:
    number = sp.cancel(value)
    require(bool(number.is_Rational), f"{value} is not a rational number")
    return Fraction(int(number.p), int(number.q))


EXACT: dict[Any, Any] = {
    C: exact(SPEED_OF_LIGHT),
    G: exact(NEWTON_G),
    HBAR: exact(PLANCK_H) / (2 * sp.pi),
}
SOLAR_MASS = exact(G_M_SUN) / G
LIGHT_YEAR = C * exact(JULIAN_YEAR_S)


def exponents(expr: Any) -> dict[Any, Any]:
    """Exponent of each prime, of -1, of pi and of each symbol in a monomial.

    A monomial is a nonzero rational times rational powers of positive rationals, of pi and of positive symbols. Two
    monomials are equal exactly when their maps are. Every other expression raises: a sum, a zero, a symbolic
    exponent, a symbol without the positive assumption, a root of a negative number.
    """
    flat = sp.powdenest(sp.expand_power_base(sp.sympify(expr), force=True), force=True)
    require(flat != 0, f"{expr} is not a monomial: it is zero")
    found: dict[Any, Any] = {}
    for base, power in flat.as_powers_dict().items():
        require(bool(power.is_Rational), f"{expr} is not a monomial: exponent {power}")
        if base.is_Rational:
            require(bool(base > 0) or power == 1, f"{expr} is not a monomial: power {power} of {base}")
            parts = [(prime, count) for prime, count in sp.factorint(base.p).items()]
            parts += [(prime, -count) for prime, count in sp.factorint(base.q).items()]
        else:
            positive_symbol = bool(base.is_Symbol and base.is_positive)
            require(base is sp.pi or positive_symbol, f"{expr} is not a monomial: factor {base}")
            parts = [(base, 1)]
        for key, count in parts:
            found[key] = found.get(key, 0) + count * power
    return {key: power for key, power in found.items() if power != 0}


def same(left: Any, right: Any) -> bool:
    """Whether two monomials are identical; an operand that is no monomial raises."""
    return exponents(left) == exponents(right)


def ball(number: Any) -> Any:
    """Ball enclosure of a number built from rationals and pi by sums, products, rational powers of positive
    bases, asin inside the open unit interval, asinh, and log of a positive number.

    Any other node raises, so a form outside that grammar never reaches a decimal string.
    """
    if number.is_Rational:
        return flint.arb(flint.fmpq(int(number.p), int(number.q)))
    if number is sp.pi:
        return flint.arb.pi()
    if number.is_Mul or number.is_Add:
        total = ball(number.args[0])
        for term in number.args[1:]:
            total = total * ball(term) if number.is_Mul else total + ball(term)
        return total
    if number.is_Pow and number.exp.is_Rational:
        base = ball(number.base)
        require(bool(base > 0), f"rational power of a base that is not positive: {number.base}")
        root = base if number.exp.q == 1 else base.root(int(number.exp.q))
        return root ** int(number.exp.p)
    if number.func in (sp.asin, sp.asinh, sp.log) and len(number.args) == 1:
        inner = ball(number.args[0])
        if number.func is sp.asinh:
            return inner.asinh()
        if number.func is sp.asin:
            require(bool(abs(inner) < 1), f"asin of a number outside the open unit interval: {number.args[0]}")
            return inner.asin()
        require(bool(inner > 0), f"log of a number that is not positive: {number.args[0]}")
        return inner.log()
    raise RuntimeError(f"no ball rule for {sp.srepr(number)}")


def end_fraction(end: Any) -> Fraction:
    """An end or midpoint of a ball, which is a dyadic rational."""
    value = end.fmpq()
    return Fraction(int(value.p), int(value.q))


def round_significant(value: Fraction, digits: int) -> str:
    """The decimal of a nonzero rational at digits significant digits, half to even, written d.ddde+XX."""
    require(value != 0 and digits >= 2, f"no leading digit or too few digits: {value}, {digits}")
    magnitude = abs(value)
    exponent = (magnitude.numerator.bit_length() - magnitude.denominator.bit_length()) * 3 // 10
    while magnitude >= Fraction(10) ** (exponent + 1):
        exponent += 1
    while magnitude < Fraction(10) ** exponent:
        exponent -= 1
    mantissa = round(magnitude / Fraction(10) ** (exponent - digits + 1))
    if mantissa == 10**digits:
        mantissa //= 10
        exponent += 1
    text = str(mantissa)
    return f"{'-' if value < 0 else ''}{text[0]}.{text[1:]}e{exponent:+03d}"


def enclosure(expr: Any) -> tuple[Fraction, Fraction]:
    """Lower and upper end of a closed form once the symbols take their exact values."""
    number = sp.sympify(expr).subs(EXACT)
    if number.is_Rational:
        value = Fraction(int(number.p), int(number.q))
        return value, value
    with flint.ctx.workprec(PRECISION_BITS):
        found = ball(number)
        return end_fraction(found.lower()), end_fraction(found.upper())


def decimal(expr: Any, digits: int = DIGITS) -> str:
    """Decimal string of a closed form; refuses a ball that straddles a rounding boundary."""
    low, high = enclosure(expr)
    text = round_significant(low, digits)
    require(text == round_significant(high, digits), f"the ball of {expr} straddles a rounding boundary")
    return text


def rational(value: Fraction) -> Any:
    return flint.fmpq(value.numerator, value.denominator)


def _bracket(omega: Any, t: Any) -> Any:
    # 1 + u/omega at u = r0/r = 1 - t^2, on python-flint numbers and on SymPy expressions alike.
    return 1 + (1 - t * t) / omega


def _proper_integrand(omega: Fraction, t: Any, analytic: bool) -> Any:
    # du/sqrt((1 - u)(1 + u/omega)) becomes 2 dt/sqrt(1 + (1 - t^2)/omega).
    return 2 / _bracket(rational(omega), t).sqrt(analytic=analytic)


def _affine_integrand(exponent: Fraction, omega: Fraction, t: Any, analytic: bool) -> Any:
    # sqrt(1 - u) (1 + u/omega)^(omega/2) du becomes 2 t^2 (1 + (1 - t^2)/omega)^(omega/2) dt.
    return 2 * t * t * _bracket(rational(omega), t).pow(flint.acb(rational(exponent)), analytic=analytic)


def _lapse_integrand(exponent: Fraction, omega: Fraction, t: Any, analytic: bool) -> Any:
    # u^2 (1 + u/omega)^((omega - 1)/2) du/sqrt((1 - u)(1 + u/omega)) becomes
    # 2 (1 - t^2)^2 (1 + (1 - t^2)/omega)^(omega/2 - 1) dt.
    u = 1 - t * t
    return 2 * u * u * _bracket(rational(omega), t).pow(flint.acb(rational(exponent)), analytic=analytic)


def agrees(found: Any, expected: Any) -> bool:
    """Whether two enclosures of real numbers differ by less than 1e-60.

    Both numbers lie in the hull of the two real enclosures, so the width of that hull bounds their difference.
    Each enclosure must be finite with an imaginary part that holds zero, and the hull of the two imaginary parts
    must be as narrow.
    """
    pair = (flint.acb(found), flint.acb(expected))
    if not all(value.is_finite() and value.imag.contains(flint.arb(0)) for value in pair):
        return False
    for parts in ([value.real for value in pair], [value.imag for value in pair]):
        low = min(end_fraction(part.lower()) for part in parts)
        high = max(end_fraction(part.upper()) for part in parts)
        if high - low >= Fraction(1, 10**60):
            return False
    return True


def integral_agrees(integrand: Callable[[Any, bool], Any], closed: Any) -> bool:
    """Whether the integral over [0, 1] and a closed form differ by less than 1e-60."""
    with flint.ctx.workprec(PRECISION_BITS):
        return agrees(flint.acb.integral(integrand, 0, 1), ball(sp.sympify(closed)))


def ball_decimal(found: Any, digits: int = DIGITS) -> str:
    """Decimal string of a real ball; refuses a ball that straddles a rounding boundary."""
    text = round_significant(end_fraction(found.lower()), digits)
    require(text == round_significant(end_fraction(found.upper()), digits), "the ball straddles a rounding boundary")
    return text


def branch_omega(positive: bool) -> Any:
    """omega in the branch parameter s > 0: s on omega > 0 and -(1 + s) on omega < -1."""
    return BRANCH if positive else -(1 + BRANCH)


def proper_primitive(positive: bool) -> Any:
    """Antiderivative in t of 2/sqrt(1 + (1 - t^2)/omega) on one branch: 2 sqrt(omega) asin(t/sqrt(omega + 1)) on
    omega > 0 and 2 sqrt(-omega) asinh(t/sqrt(-omega - 1)) on omega < -1, in the branch parameter."""
    if positive:
        return 2 * sp.sqrt(BRANCH) * sp.asin(TVAR / sp.sqrt(BRANCH + 1))
    return 2 * sp.sqrt(1 + BRANCH) * sp.asinh(TVAR / sp.sqrt(BRANCH))


def product_floor(omega: Any) -> Any:
    """1/2 + 1/(2 omega), which the proper-volume product (F (1 + omega)/omega)^2/8 exceeds on omega > 0."""
    return (1 + 1 / omega) / 2


def proper_closed(omega: Fraction) -> Any:
    """F(omega) as a ball: the antiderivative that factor_certificates differentiates, at t = 1 less at t = 0."""
    require(omega > 0 or omega < -1, f"omega = {omega} lies outside omega > 0 and omega < -1")
    parameter = omega if omega > 0 else -omega - 1
    primitive = proper_primitive(omega > 0).subs(BRANCH, sp.Rational(parameter.numerator, parameter.denominator))
    return ball(primitive.subs(TVAR, 1) - primitive.subs(TVAR, 0))


def affine_closed(omega: Fraction) -> Any:
    """A(omega) as a ball: (2/3) 2F1(-omega/2, 1; 5/2; -1/omega), Euler's integral with b = 1 and c = 5/2."""
    require(omega > 0 or omega < -1, f"omega = {omega} lies outside omega > 0 and omega < -1")
    argument = flint.arb(rational(-1 / omega))
    value = argument.hypgeom_2f1(flint.arb(rational(-omega / 2)), flint.arb(1), flint.arb(flint.fmpq(5, 2)))
    return flint.arb(flint.fmpq(2, 3)) * value


def factor_row(affine_exponent: Any, lapse_exponent: Any, omega: Fraction) -> dict[str, str]:
    """F and A at one omega as decimal strings of their closed forms.

    Each closed form lies within 1e-60 of the ball quadrature of its integrand. (1 + omega)/(2 omega) times the
    quadrature of the affine integrand of the source metric lies within 1e-60 of the closed form of A and of the
    quadrature of the A integrand. On omega > 0 the proper-volume product exceeds product_floor.
    """
    at = {OMEGA: sp.Rational(omega.numerator, omega.denominator)}
    exponent = fraction(sp.sympify(affine_exponent).subs(at))
    source_exponent = fraction(sp.sympify(lapse_exponent).subs(at)) / 2 - Fraction(1, 2)
    with flint.ctx.workprec(PRECISION_BITS):
        proper, affine = proper_closed(omega), affine_closed(omega)
        found = flint.acb.integral(partial(_proper_integrand, omega), 0, 1)
        require(agrees(found, proper), f"proper factor at omega = {omega}: the integral misses the closed form")
        direct = flint.acb.integral(partial(_affine_integrand, exponent, omega), 0, 1)
        require(agrees(direct, affine), f"affine factor at omega = {omega}: the integral misses the Euler form")
        source = flint.acb.integral(partial(_lapse_integrand, source_exponent, omega), 0, 1)
        scaled = source * flint.arb(rational((1 + omega) / (2 * omega)))
        require(agrees(scaled, affine), f"affine factor at omega = {omega}: the source integral misses the Euler form")
        require(agrees(scaled, direct), f"affine factor at omega = {omega}: the source integral misses the integral")
        product = (proper * flint.arb(rational((1 + omega) / omega))) ** 2 / 8
        above = omega < 0 or bool(product > flint.arb(rational(product_floor(omega))))
        require(above, f"proper-volume product at omega = {omega}: at or below 1/2 + 1/(2 omega)")
        return {
            "omega": str(omega),
            "proper_over_coordinate_factor": ball_decimal(proper),
            "affine_factor": ball_decimal(affine),
            "proper_product_times_pi": ball_decimal(product),
        }


def closed_matches(item: tuple[str, Fraction, Any]) -> bool:
    """Whether the closed form of F ("proper") or A ("affine") at one omega lies within 1e-60 of an exact value."""
    kind, omega, value = item
    with flint.ctx.workprec(PRECISION_BITS):
        closed = proper_closed(omega) if kind == "proper" else affine_closed(omega)
        return agrees(flint.acb(closed), ball(sp.sympify(value)))


def lapse_matches(base: Any, exponent: Any, item: tuple[Fraction, Fraction]) -> bool:
    """Whether e^(2 phi) at one omega and one r/r0 lies within four units in the last place of
    cataldo_wormhole_bounds.exp_2phi. Each sample omega and each radius of LAPSE_RADII is a binary fraction, so the
    float inputs are exact."""
    omega, x = item
    at = {OMEGA: sp.Rational(omega.numerator, omega.denominator), X: sp.Rational(x.numerator, x.denominator)}
    closed = sp.Pow(sp.sympify(base).subs(at), sp.sympify(exponent).subs(at))
    return within_ulps(cwb.exp_2phi(float(x), 1.0, float(omega)), closed, 4)


def factor_certificates(forms: dict[str, Any]) -> None:
    """The identities that carry F and A from the source metric to their closed forms, on omega > 0 and omega < -1.

    With u = r0/r = 1 - t^2: 1 - b/r = (1 - u)(1 + u/omega), kappa (rho + p_r) r0^2 = -((1 + omega)/omega) u^4 and
    e^(2 phi) = (1 + u/omega)^(1 - omega), Cataldo eq. (41). F integrates 2 dt/sqrt(1 + (1 - t^2)/omega); on each
    branch the antiderivative of proper_primitive vanishes at t = 0 and has that integrand as its derivative, and
    proper_closed evaluates the same expression at t = 1. Its continuity on 0 <= t <= 1 is read from its form, asin
    of an argument below 1 and asinh, and is tested by the quadratures alone. The two-sided affine integral is
    -(2 (1 + omega)/(omega kappa r0)) J, with J the integral of u^2 (1 + u/omega)^(omega/2 - 1)/sqrt(1 - u) over
    0 < u < 1, and A = ((1 + omega)/(2 omega)) J: the derivative of u sqrt(1 - u) (1 + u/omega)^(omega/2) leaves a
    polynomial identity, and the boundary term vanishes at u = 0 by its factor u and at u = 1 where the bracket
    1 + u/omega stays positive, which the two branches give and -1 <= omega < 0 does not. On omega > 0 the bracket
    of F is 1 + 1/omega - t^2/omega, below 1 + 1/omega, so F exceeds 2/sqrt(1 + 1/omega) and the proper-volume
    product (F (1 + omega)/omega)^2/8 exceeds product_floor; the script settles the two identities, and the
    comparison of the integrals follows from them.
    """
    u = sp.Symbol("u", positive=True)
    bracket = 1 + u / OMEGA
    radial = 1 - forms["shape"].subs(X, 1 / u) * u
    require(sp.cancel(radial - (1 - u) * bracket) == 0, "1 - b/r differs from (1 - u)(1 + u/omega)")
    null = forms["k_null"].subs(X, 1 / u)
    require(
        sp.cancel(null + (1 + OMEGA) / OMEGA * u**4) == 0, "kappa (rho + p_r) differs from -((1 + omega)/omega) u^4"
    )
    require(
        sp.cancel(forms["lapse_base"].subs(X, 1 / u) * bracket - 1) == 0, "the lapse base differs from 1/(1 + u/omega)"
    )
    for positive, name in ((True, "omega > 0"), (False, "omega < -1")):
        omega = branch_omega(positive)
        primitive = proper_primitive(positive)
        # The positive root of the bracket fixes the sign of the rate at every omega of the branch.
        rate = sp.simplify(sp.diff(primitive, TVAR) * sp.sqrt(_bracket(omega, TVAR)))
        require(rate == 2, f"the antiderivative of F fails on {name}")
        require(primitive.subs(TVAR, 0) == 0, f"the antiderivative of F starts off zero on {name}")
        # The bracket is linear in u and equals 1 at u = 0, so a positive value at u = 1 keeps it positive between.
        end = sp.cancel(bracket.subs({u: 1, OMEGA: omega}))
        require(end.is_positive is True, f"the bracket 1 + u/omega is not positive at u = 1 on {name}")
    half = (forms["lapse_exponent"] + 1) / 2
    primitive = u * sp.sqrt(1 - u) * bracket**half
    # d(primitive)/du equals this polynomial times (1 + u/omega)^(half - 1)/sqrt(1 - u), the weight of J.
    slope = sp.simplify(sp.diff(primitive, u) * sp.sqrt(1 - u) * bracket ** (1 - half))
    remainder = sp.expand((1 - u) * bracket - slope - (1 + OMEGA) / (2 * OMEGA) * u**2)
    require(remainder == 0, "the reduction of the affine integral leaves a remainder")
    shortfall = sp.cancel(1 + 1 / BRANCH - TVAR**2 / BRANCH - _bracket(BRANCH, TVAR))
    require(shortfall == 0, "the bracket of F differs from 1 + 1/omega - t^2/omega on omega > 0")
    floor = (2 / sp.sqrt(1 + 1 / BRANCH) * (1 + BRANCH) / BRANCH) ** 2 / 8
    require(sp.cancel(floor - product_floor(BRANCH)) == 0, "the floor of the proper-volume product moved")


def affine_exact_values() -> tuple[Any, Any, Any, Any]:
    """A(1), A(2), A(-2) and the value at omega = -1 from antiderivatives of
    2 t^2 (1 + (1 - t^2)/omega)^(omega/2) on [0, 1].

    At omega = 1 the integrand is 2 t^2 sqrt(2 - t^2), which is sqrt(1 - u^2) du at u = 1 - t^2, with antiderivative
    -(u sqrt(1 - u^2) + asin(u))/2 in t. At omega = 2 it is 3 t^2 - t^4, with antiderivative t^3 - t^5/5. At
    omega = -2 it is 4 t^2/(1 + t^2), with antiderivative 4 t - 4 atan(t). At omega = -1, the edge of the branch
    omega < -1, it is 2 t, with antiderivative t^2.
    """
    t = sp.Symbol("t", positive=True)
    u = 1 - t**2
    at_one = -(u * sp.sqrt(1 - u**2) + sp.asin(u)) / 2
    require(
        sp.simplify(sp.diff(at_one, t) - 2 * t**2 * sp.sqrt(1 + (1 - t**2))) == 0, "the antiderivative of A(1) fails"
    )
    at_two = t**3 - t**5 / 5
    require(sp.expand(sp.diff(at_two, t) - 2 * t**2 * (1 + (1 - t**2) / 2)) == 0, "the antiderivative of A(2) fails")
    at_minus_two = 4 * t - 4 * sp.atan(t)
    require(
        sp.cancel(sp.diff(at_minus_two, t) - 2 * t**2 / (1 - (1 - t**2) / 2)) == 0, "the antiderivative of A(-2) fails"
    )
    at_edge = t**2
    edge_integrand = 2 * t**2 * (1 - (1 - t**2)) ** sp.Rational(-1, 2)
    require(sp.simplify(sp.diff(at_edge, t) - edge_integrand) == 0, "the integrand at omega = -1 differs from 2 t")
    return (
        at_one.subs(t, 1) - at_one.subs(t, 0),
        at_two.subs(t, 1) - at_two.subs(t, 0),
        at_minus_two.subs(t, 1) - at_minus_two.subs(t, 0),
        at_edge.subs(t, 1) - at_edge.subs(t, 0),
    )


def omega_3_factors() -> tuple[Any, Any]:
    """F(3) and A(3) from the antiderivatives of their integrands on t in [0, 1], where u = r0/r = 1 - t^2.

    The bracket 1 + u/3 is (4 - t^2)/3. F(3) integrates 2 sqrt(3)/sqrt(4 - t^2), with antiderivative
    2 sqrt(3) asin(t/2). A(3) integrates (2/sqrt(27)) t^2 (4 - t^2)^(3/2), with antiderivative
    (2/sqrt(27)) (p(t) sqrt(4 - t^2) + 4 asin(t/2)) for the polynomial p that satisfies
    p'(t) (4 - t^2) - t p(t) + 4 = t^2 (4 - t^2)^2.
    """
    t = sp.Symbol("t")
    bracket = 4 - t**2
    require(sp.expand(3 * (1 + (1 - t**2) / 3) - bracket) == 0, "1 + u/3 differs from (4 - t^2)/3")
    slope = sp.diff(sp.asin(t / 2), t)
    require(sp.cancel(slope**2 * bracket - 1) == 0, "the derivative of asin(t/2) differs from 1/sqrt(4 - t^2)")
    p = -(t**5) / 6 + 7 * t**3 / 6 - t
    require(
        sp.expand(sp.diff(p, t) * bracket - t * p + 4 - t**2 * bracket**2) == 0,
        "the antiderivative of the A(3) integrand fails its polynomial identity",
    )
    turn = sp.asin(sp.Rational(1, 2)) - sp.asin(0)
    proper = 2 * sp.sqrt(3) * turn
    affine = (
        2
        / sp.sqrt(27)
        * (p.subs(t, 1) * sp.sqrt(bracket.subs(t, 1)) - p.subs(t, 0) * sp.sqrt(bracket.subs(t, 0)) + 4 * turn)
    )
    return proper, affine


def within_ulps(retained: float, closed: Any, ulps: int = 2) -> bool:
    """Whether a retained float lies within ulps units in its last place of a closed form."""
    low, high = enclosure(closed)
    return max(abs(Fraction(retained) - low), abs(Fraction(retained) - high)) <= ulps * Fraction(math.ulp(retained))


def flipped_radial_stress(omega: Any, x: Any) -> tuple[Any, Any, Any]:
    """Mutant stress: the radial component with its sign reversed."""
    k_rho, k_pr, k_pt = cwb._kappa_stress_exact(omega, x)
    return k_rho, -k_pr, k_pt


def build_forms(
    stress: Stress = cwb._kappa_stress_exact, sides: int = 2, plates: int = PLATES, affine_exponent: Any = OMEGA / 2
) -> dict[str, Any]:
    """Every closed form of the record as a SymPy expression, before any number is formed.

    With x = r/r0 and kappa = 8 pi G/c^4, the coordinate-volume integral of rho + p_r over one side is
    (c^4 r0/(2 G)) times the integral of kappa (rho + p_r) r0^2 x^2 from 1 to X, and tau = -p_r(r0).
    """
    k_rho, k_pr, k_pt = stress(OMEGA, X)
    shape = 1 - (X - 1) / (OMEGA * X)  # b(r)/r0, Cataldo eq. (40)
    one_side_cut = sp.integrate(sp.cancel((k_rho + k_pr) * X**2), (X, 1, CUT)) / 2
    one_side = sp.limit(one_side_cut, CUT, sp.oo)
    throat_tension = -k_pr.subs(X, 1)
    r_max = 1 / (1 - OMEGA)
    at_throat = {OMEGA: exact(str(THROAT_OMEGA)), X: 1}
    scale = 1 / (KAPPA * R0**2)
    density = -k_rho.subs(at_throat) * scale
    tension = -k_pr.subs(at_throat) * scale
    budget = -sides * one_side.subs(OMEGA, at_throat[OMEGA]) * FORCE * R0
    per_area = sp.pi**2 * HBAR * C / (720 * GAP**3)
    cavity_density = per_area / GAP
    allowance = per_area / C**2
    radius_for_density = sp.sqrt(-k_rho.subs(at_throat) / (KAPPA * DENSITY))
    stress_gap = (sp.pi**2 * HBAR * C / (240 * STRESS)) ** sp.Rational(1, 4)
    mass_gap = (sp.pi**2 * HBAR / (720 * C * AREAL_MASS)) ** sp.Rational(1, 3)
    pair_mass = plates * exact(GRAPHENE_SHEET_AREAL_MASS)
    return {
        "shape": shape,
        "k_rho": k_rho,
        "k_null": sp.cancel(k_rho + k_pr),
        "lapse_base": OMEGA * X / (OMEGA * X + 1),  # e^(2 phi) is this base to the power omega - 1, Cataldo eq. (41)
        "lapse_exponent": OMEGA - 1,
        "affine_exponent": affine_exponent,
        "one_side": one_side,
        "two_sided": sides * one_side,
        "product_times_pi": sp.cancel(throat_tension * (sides * one_side) ** 2 / 8),
        "r_max": r_max,
        "two_sided_cut": sp.cancel(sides * one_side_cut.subs(CUT, r_max)),
        "product_cut_times_pi": sp.cancel(throat_tension * (sides * one_side_cut.subs(CUT, r_max)) ** 2 / 8),
        "density": density,
        "tension": tension,
        "tangential": k_pt.subs(at_throat) * scale,
        "budget": budget,
        "adm_mass": sp.limit(shape, X, sp.oo).subs(OMEGA, at_throat[OMEGA]) * C**2 * R0 / (2 * G),
        "proper_factor": sp.pi / sp.sqrt(3),
        "affine_factor": 4 * sp.pi / (9 * sp.sqrt(3)),
        "radius_for_tension": sp.sqrt(-k_pr.subs(at_throat) / (KAPPA * TENSION)),
        "radius_for_density": radius_for_density,
        "equal_density_gap": (sp.pi**2 * HBAR * C / (720 * density)) ** sp.Rational(1, 4),
        "per_area": per_area,
        "cavity_density": cavity_density,
        "cavity_stress": -sp.diff(per_area, GAP),
        "allowance": allowance,
        "sheet_mass": exact(GRAPHENE_SHEET_AREAL_MASS),
        "pair_mass": pair_mass,
        "pair_over_allowance": pair_mass / allowance,
        "pair_mass_gap": mass_gap.subs(AREAL_MASS, pair_mass),
        "stress_gap": stress_gap,
        "mass_gap": mass_gap,
    }


def _retained(path: str) -> Any:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def _ledger_rows() -> dict[Fraction, dict[str, Any]]:
    return {Fraction(row["omega"]): row for row in _retained(LEDGER)["n2_n4_signed_mass"]["sign_table"]}


def regression_row(forms: dict[str, Any], omega: Fraction) -> dict[str, str]:
    """The two-sided integral coefficient and pi times the tension-budget product at one omega, as rationals."""
    at = {OMEGA: exact(str(omega))}
    return {
        "omega": str(omega),
        "two_sided_G_I_over_c4_r0": str(fraction(forms["two_sided"].subs(at))),
        "product_times_pi": str(fraction(forms["product_times_pi"].subs(at))),
    }


def is_positive(expr: Any) -> bool:
    """Whether a monomial carries a positive sign."""
    return -1 not in exponents(expr)


def growth_time(re_s: float) -> str:
    """The e-folding time 1/Re(s) of a retained root at five significant digits."""
    return round_significant(1 / Fraction(re_s), 5)


def tension_limited_radius(forms: dict[str, Any], tension: Any) -> Any:
    """The throat radius whose radial tension equals a given stress."""
    return forms["radius_for_tension"].subs(TENSION, tension)


def growth_multiplier(table: str, closure: str) -> str:
    """The growth-time cell of the one table row that begins with the throat omega and a closure."""
    rows = [line for line in table.splitlines() if line.startswith(f"| {THROAT_OMEGA} | {closure} |")]
    require(len(rows) == 1, f"{closure} growth multiplier: {len(rows)} table rows")
    cells = [cell.strip() for cell in rows[0].strip().strip("|").split("|")]
    require(len(cells) == 4 and cells[3].endswith(" r0/c"), f"{closure} growth multiplier: row shape {rows[0]}")
    return cells[3].removesuffix(" r0/c")


def replayed_multipliers() -> dict[str, str]:
    """The growth time of each closure in the record that scripts/cataldo_growth_times.py replays from the search."""
    return {row["closure"]: row["growth_time_r0_over_c"] for row in _retained(GROWTH_TIMES)["closures"]}


def validate(forms: dict[str, Any]) -> dict[str, Any]:
    """Every identity the record and its README state, on the exact forms; returns the forms it accepted."""
    density, tension, budget = forms["density"], forms["tension"], forms["budget"]
    throat_omega = exact(str(THROAT_OMEGA))
    rows = _ledger_rows()

    # Stress components at the throat: p_r = omega rho with rho < 0, so the tension -p_r is omega |rho| > 0.
    require(same(tension, throat_omega * density), "radial stress: the tension over |rho| differs from omega")
    require(same(forms["tangential"], (3 * throat_omega + 1) / 4 * density), "tangential pressure over |rho| moved")
    require(same(4 * sp.pi * R0**2 * tension, FORCE / 2), "throat force differs from c^4/(2 G)")
    require(sp.cancel(sp.diff(forms["shape"], X) / X**2 - forms["k_rho"]) == 0, "kappa rho = b'/r^2 fails")
    require(sp.cancel(forms["shape"].subs(X, 1) - 1) == 0, "b(r0) = r0 fails")
    signs = ordered_map(is_positive, [forms[name] for name in POSITIVE_FORMS])
    for name, positive in zip(POSITIVE_FORMS, signs, strict=True):
        require(positive, f"{name} is not positive")
    flare = sp.diff(forms["shape"], X).subs(X, 1)
    require(sp.cancel(flare + 1 / OMEGA) == 0, "b'(r0) differs from -1/omega")
    outward = sp.Union(sp.Interval.open(-sp.oo, -1), sp.Interval.open(0, sp.oo))
    require(sp.solveset(flare < 1, OMEGA, sp.S.Reals) == outward, "flare-out domain differs from omega > 0 or < -1")

    # Coordinate-volume integral: both sides of the throat, against the retained one-side coefficients.
    require(
        sp.cancel(forms["two_sided"] + (1 + OMEGA) / OMEGA) == 0, "two-sided integral differs from -(1 + omega)/omega"
    )
    regressions = ordered_map(partial(regression_row, forms), REGRESSION_OMEGAS)
    for omega, row in zip(REGRESSION_OMEGAS, regressions, strict=True):
        retained = Fraction(rows[omega]["G_IV_over_c4_r0_coord_one_side"])
        require(
            Fraction(row["two_sided_G_I_over_c4_r0"]) == 2 * retained,
            f"two-sided integral at omega = {omega} differs from twice the retained one side",
        )
        expected_product = ((1 + omega) / omega) ** 2 / 8
        require(
            Fraction(row["product_times_pi"]) == expected_product, f"tension-budget product at omega = {omega} moved"
        )
    excess = sp.cancel(forms["product_times_pi"] - sp.Rational(1, 8) - (2 * OMEGA + 1) / (8 * OMEGA**2))
    require(excess == 0, "tension-budget product differs from 1/8 + (2 omega + 1)/(8 omega^2)")
    require(sp.limit(forms["product_times_pi"], OMEGA, sp.oo) == sp.Rational(1, 8), "large-omega limit moved")
    above = sp.cancel(forms["product_times_pi"].subs(OMEGA, sp.Symbol("w", positive=True)) - sp.Rational(1, 8))
    require(bool(above.is_positive), "tension-budget product does not exceed 1/8 at every positive omega")
    require(
        same(budget, -forms["two_sided"].subs(OMEGA, throat_omega) * FORCE * R0),
        "budget differs from minus the two-sided integral at the throat omega",
    )
    require(
        same(tension * budget**2, forms["product_times_pi"].subs(OMEGA, throat_omega) / sp.pi * FORCE**3),
        "tau I^2 moved",
    )

    # The cut at r_max, where b vanishes for 0 < omega < 1.
    require(sp.cancel(forms["shape"].subs(X, forms["r_max"])) == 0, "b(r_max) = 0 fails")
    require(
        fraction(forms["r_max"].subs(OMEGA, exact(str(CUT_OMEGA)))) == Fraction(rows[CUT_OMEGA]["r_max_over_r0"]),
        "r_max",
    )
    require(
        sp.solveset(forms["r_max"] > 1, OMEGA, sp.S.Reals) == sp.Interval.open(0, 1),
        "r_max lies outside the throat on a domain other than 0 < omega < 1",
    )
    require(sp.cancel(forms["two_sided_cut"] + 1 + OMEGA) == 0, "cut integral differs from -(1 + omega)")
    require(
        sp.cancel(forms["product_cut_times_pi"] - (1 + OMEGA) ** 2 / 8) == 0, "cut product differs from (1 + omega)^2/8"
    )

    # ADM mass, proper-volume and affine factors against their retained homes.
    retained_mass = exact(rows[THROAT_OMEGA]["two_G_M_over_c2_r0"]) * C**2 * R0 / (2 * G)
    require(same(forms["adm_mass"], retained_mass), "ADM mass differs from the retained coefficient")
    bounds = _retained(BOUNDS)
    proper = bounds["null_energy_integrals_w3_at_1e8m"]["proper_over_coord_exact_factor"]
    affine = bounds["visser_realizability_and_anec_w3_at_1e8m"]["visser_1d_anec_coeff_over_c4_div_2piGr0"]
    proper_certified, affine_certified = omega_3_factors()
    require(same(forms["proper_factor"], proper_certified), "F(3) differs from its antiderivative at the ends")
    require(same(forms["affine_factor"], affine_certified), "A(3) differs from its antiderivative at the ends")
    require(within_ulps(proper, forms["proper_factor"]), "F(3) differs from the retained proper-volume factor")
    require(within_ulps(affine, forms["affine_factor"]), "A(3) differs from the retained affine factor")
    exponent = fraction(sp.sympify(forms["affine_exponent"]).subs(OMEGA, throat_omega))
    proper_integrand = partial(_proper_integrand, THROAT_OMEGA)
    require(integral_agrees(proper_integrand, forms["proper_factor"]), "F(3) integral misses pi/sqrt(3)")
    affine_integrand = partial(_affine_integrand, exponent, THROAT_OMEGA)
    require(integral_agrees(affine_integrand, forms["affine_factor"]), "A(3) integral misses 4 pi/(9 sqrt(3))")

    # Inverse forms and the plate cavity.
    require(same(tension.subs(R0, forms["radius_for_tension"]), TENSION), "radius for a tension is no inverse")
    require(same(density.subs(R0, forms["radius_for_density"]), DENSITY), "radius for a density is no inverse")
    require(
        same(forms["cavity_density"] * GAP, forms["per_area"]),
        "cavity density differs from the energy per area over the gap",
    )
    require(
        same(forms["cavity_stress"], -sp.diff(forms["per_area"], GAP)),
        "cavity stress differs from minus the gap derivative of the energy per area",
    )
    require(
        same(forms["cavity_stress"], 3 * forms["cavity_density"]), "cavity stress differs from three times its density"
    )
    require(same(forms["allowance"] * C**2, forms["per_area"]), "allowance differs from the energy per area over c^2")
    require(
        same(forms["cavity_density"].subs(GAP, forms["equal_density_gap"]), density), "equal-density gap is no inverse"
    )
    planck_length = sp.sqrt(HBAR * G / C**3)
    closed_gap = (sp.pi**3 / 30) ** sp.Rational(1, 4) * sp.sqrt(planck_length * R0)
    require(same(forms["equal_density_gap"], closed_gap), "equal-density gap differs from its Planck-length form")
    require(same(forms["cavity_stress"].subs(GAP, forms["stress_gap"]), STRESS), "gap for a stress is no inverse")
    require(same(forms["allowance"].subs(GAP, forms["mass_gap"]), AREAL_MASS), "gap for an areal mass is no inverse")
    # Stress is three times density on both sides, so the cavity that matches a throat's tension matches its density.
    limited_gap = forms["equal_density_gap"].subs(R0, forms["radius_for_tension"])
    require(
        same(limited_gap, forms["stress_gap"].subs(STRESS, TENSION)), "stress gap differs from the equal-density gap"
    )
    require(
        same(forms["pair_mass"], 2 * forms["sheet_mass"]), "pair allowance: the plate mass counts other than two sheets"
    )
    require(
        same(forms["pair_over_allowance"] * forms["allowance"], forms["pair_mass"]),
        "pair allowance: the ratio sets another mass against the allowance",
    )
    require(
        same(forms["allowance"].subs(GAP, forms["pair_mass_gap"]), forms["pair_mass"]),
        "pair allowance: the net-negative gap is solved for another mass",
    )
    window = forms["stress_gap"] / forms["mass_gap"]
    excess_mass = AREAL_MASS / forms["allowance"].subs(GAP, forms["stress_gap"])
    require(same(excess_mass, window**3), "mass excess at the stress gap differs from the cubed gap window")

    # Constants and inputs against their retained homes.
    require(float(Fraction(SPEED_OF_LIGHT)) == cwb.C and float(Fraction(NEWTON_G)) == cwb.G, "c or G moved")
    require(within_ulps(cwb.HBAR, HBAR, 1), "hbar differs from h/(2 pi)")
    require(float(Fraction(G_M_SUN)) == cwb.GM_SUN_IAU_2015_M3_S2, "G M_sun moved")
    require(within_ulps(cwb.CASIMIR_UNIT_PREFACTOR_J_M, forms["per_area"] * GAP**3, 4), "Casimir prefactor moved")
    require(Fraction(ATOMIC_STRESS) == Fraction(cwb.VISSER_BULK_ATOMIC_TENSION_J_M3), "atomic stress scale moved")
    table = (ROOT / GROWTH_TABLE).read_text(encoding="utf-8")
    closures = {"slope": GROWTH_SLOPE, "isotropic": GROWTH_ISOTROPIC}
    multipliers = ordered_map(partial(growth_multiplier, table), list(closures))
    for (closure, value), found in zip(closures.items(), multipliers, strict=True):
        require(found == value, f"{closure} growth multiplier left its table")
    replayed = replayed_multipliers()
    require(replayed == closures, f"a growth multiplier left its replayed record: {closures} against {replayed}")
    roots = [row for row in _retained(SHOOTING)["roots"] if row["closure"] == "isotropic"]
    expected = round_significant(Fraction(GROWTH_ISOTROPIC), 5)
    require(bool(roots), "no isotropic root retained")
    times = ordered_map(growth_time, [row["re_s"] for row in roots])
    for row, time in zip(roots, times, strict=True):
        require(time == expected, f"isotropic growth time moved: {row}")
    return {**forms, "factor_samples": validate_factors(forms)}


def validate_factors(forms: dict[str, Any]) -> list[dict[str, str]]:
    """The checks behind F and A on omega > 0 and omega < -1; returns the sample rows they admit.

    The ball quadratures make this the costly part of validate, so it runs after every other requirement.
    """
    factor_certificates(forms)
    points = [(omega, x) for omega in FACTOR_OMEGAS for x in LAPSE_RADII]
    lapses = ordered_map(partial(lapse_matches, forms["lapse_base"], forms["lapse_exponent"]), points)
    for (omega, x), matches in zip(points, lapses, strict=True):
        require(matches, f"lapse at omega = {omega} and r = {x} r0 differs from the float exp_2phi")
    at_one, at_two, at_minus_two, at_edge = affine_exact_values()
    require(at_one == sp.pi / 4, f"A(1) reads {at_one}")
    require(at_two == sp.Rational(4, 5), f"A(2) reads {at_two}")
    require(sp.simplify(at_minus_two - (4 - sp.pi)) == 0, f"A(-2) reads {at_minus_two}")
    require(at_edge == 1, f"the affine integral at omega = -1 reads {at_edge}")
    exact_values = [
        ("proper", Fraction(1), sp.pi / 2),
        ("proper", THROAT_OMEGA, forms["proper_factor"]),
        ("affine", Fraction(1), at_one),
        ("affine", Fraction(2), at_two),
        ("affine", Fraction(-2), at_minus_two),
        ("affine", THROAT_OMEGA, forms["affine_factor"]),
    ]
    for (kind, omega, value), matches in zip(exact_values, ordered_map(closed_matches, exact_values), strict=True):
        require(matches, f"{kind} closed form at omega = {omega} misses {value}")
    rows: list[dict[str, str]] = ordered_map(
        partial(factor_row, forms["affine_exponent"], forms["lapse_exponent"]), FACTOR_OMEGAS
    )
    # After the samples, so an exponent that fails at one of them is rejected by the requirement naming that omega.
    bound = sp.simplify(sp.sympify(forms["affine_exponent"]) - (forms["lapse_exponent"] + 1) / 2)
    require(bound == 0, "the affine exponent differs from half the lapse exponent plus one half")
    return rows


def throat_row(forms: dict[str, Any], radius: Any) -> dict[str, str]:
    def at(name: str) -> Any:
        return forms[name].subs(R0, radius)

    budget_mass = at("budget") / C**2 / SOLAR_MASS
    return {
        "r0_m": decimal(radius),
        "r0_ly": decimal(radius / LIGHT_YEAR),
        "abs_rho_J_m3": decimal(at("density")),
        "abs_rho_mass_equivalent_kg_m3": decimal(at("density") / C**2),
        "radial_tension_Pa": decimal(at("tension")),
        "tangential_pressure_Pa": decimal(at("tangential")),
        "nec_mass_equivalent_density_floor_kg_m3": decimal(at("tension") / C**2),
        "adm_mass_Msun": decimal(at("adm_mass") / SOLAR_MASS),
        "abs_null_energy_2side_coord_Msun": decimal(budget_mass),
        "abs_null_energy_2side_proper_Msun": decimal(budget_mass * forms["proper_factor"]),
        "abs_null_energy_affine_J_m2": decimal(forms["affine_factor"] * FORCE / (2 * sp.pi * radius)),
        "light_time_r0_s": decimal(radius / C),
        "growth_time_slope_s": decimal(exact(GROWTH_SLOPE) * radius / C, GROWTH_DIGITS),
        "growth_time_isotropic_s": decimal(exact(GROWTH_ISOTROPIC) * radius / C, GROWTH_DIGITS),
        "casimir_equal_density_gap_m": decimal(at("equal_density_gap")),
        "tension_times_budget_squared_N3": decimal(at("tension") * at("budget") ** 2),
    }


def cavity_row(forms: dict[str, Any], gap: Any) -> dict[str, str]:
    def at(name: str) -> Any:
        return forms[name].subs(GAP, gap)

    radius = forms["radius_for_density"].subs(DENSITY, at("cavity_density"))
    return {
        "gap_m": decimal(gap),
        "abs_rho_J_m3": decimal(at("cavity_density")),
        "abs_normal_stress_Pa": decimal(at("cavity_stress")),
        "abs_energy_per_area_J_m2": decimal(at("per_area")),
        "pair_areal_mass_allowance_kg_m2": decimal(at("allowance")),
        "graphene_pair_over_allowance": decimal(at("pair_over_allowance")),
        "over_required_rho_at_1e8m": decimal(at("cavity_density") / forms["density"].subs(R0, exact(REFERENCE_RADIUS))),
        "r0_equal_density_m": decimal(radius),
        "r0_equal_density_ly": decimal(radius / LIGHT_YEAR),
        "abs_null_energy_2side_coord_Msun": decimal(forms["budget"].subs(R0, radius) / C**2 / SOLAR_MASS),
        "growth_time_slope_yr": decimal(exact(GROWTH_SLOPE) * radius / C / exact(JULIAN_YEAR_S), GROWTH_DIGITS),
    }


def render(forms: dict[str, Any]) -> dict[str, Any]:
    """The JSON-ready record of the forms validate returns, which carry the factor samples it admitted."""
    throat_omega = exact(str(THROAT_OMEGA))
    stress_gap = forms["stress_gap"].subs(STRESS, exact(ATOMIC_STRESS))
    mass_gap = forms["pair_mass_gap"]
    stresses = [exact(value) for value in (ATOMIC_STRESS, GRAPHENE_STRENGTH)]
    limits = ordered_map(partial(tension_limited_radius, forms), stresses)
    throats = ordered_map(partial(throat_row, forms), [exact(radius) for radius in THROAT_RADII] + limits)
    regressions = ordered_map(partial(regression_row, forms), REGRESSION_OMEGAS)
    cut = exact(str(CUT_OMEGA))
    return {
        "schema": 2,
        "arithmetic": {
            "ball_precision_bits": PRECISION_BITS,
            "significant_digits": DIGITS,
            "growth_time_significant_digits": GROWTH_DIGITS,
            "rounding": "half to even, written once both ends of the ball agree",
        },
        "constants": {
            "c_m_s": SPEED_OF_LIGHT,
            "h_J_s": PLANCK_H,
            "G_m3_kg_s2": NEWTON_G,
            "G_M_sun_m3_s2": G_M_SUN,
            "julian_year_s": JULIAN_YEAR_S,
        },
        "retained_inputs": {
            "atomic_stress_scale_Pa": ATOMIC_STRESS,
            "growth_isotropic_r0_over_c": GROWTH_ISOTROPIC,
            "growth_slope_r0_over_c": GROWTH_SLOPE,
        },
        "unverified_inputs": {
            "graphene_sheet_areal_mass_kg_m2": GRAPHENE_SHEET_AREAL_MASS,
            "graphene_pair_areal_mass_kg_m2": decimal(forms["pair_mass"]),
            "graphene_strength_Pa": GRAPHENE_STRENGTH,
            "graphite_interlayer_spacing_m": GRAPHITE_SPACING,
        },
        "general_omega": {
            "two_sided_G_I_over_c4_r0": "-(1 + omega)/omega",
            "product_times_pi": "((1 + omega)/omega)^2/8, where the product is tau I^2/(c^4/G)^3",
            "scope": {
                "identities": "rational functions of omega, omega != 0",
                "flare_out": "b'(r0) = -1/omega < 1 for omega > 0 or omega < -1",
                "cut": "r_max > r0 for 0 < omega < 1; the cut integral stops at r_max, without junction or exterior",
            },
            "regressions": regressions,
            "cut_at_r_max": {
                "omega": str(CUT_OMEGA),
                "r_max_over_r0": str(fraction(forms["r_max"].subs(OMEGA, cut))),
                "two_sided_G_I_over_c4_r0": str(fraction(forms["two_sided_cut"].subs(OMEGA, cut))),
                "product_times_pi": str(fraction(forms["product_cut_times_pi"].subs(OMEGA, cut))),
            },
            "positive_omega_infimum_times_pi": str(fraction(sp.limit(forms["product_times_pi"], OMEGA, sp.oo))),
            "proper_over_coordinate_factor_omega_3": decimal(forms["proper_factor"]),
            "affine_factor_omega_3": decimal(forms["affine_factor"]),
            "factors": {
                "proper_over_coordinate": "2 sqrt(omega) asin(1/sqrt(1 + omega)) for omega > 0; "
                "2 sqrt(-omega) asinh(1/sqrt(-omega - 1)) for omega < -1",
                "affine": "(2/3) 2F1(-omega/2, 1; 5/2; -1/omega), "
                "the integral of sqrt(1 - u) (1 + u/omega)^(omega/2) over 0 < u < 1",
                "affine_from_source": "(1 + omega)/(2 omega) times the integral of "
                "u^2 (1 + u/omega)^(omega/2 - 1)/sqrt(1 - u) over 0 < u < 1",
                "exact": {
                    "proper_at_1": "pi/2",
                    "affine_at_1": "pi/4",
                    "affine_at_2": "4/5",
                    "affine_at_-2": "4 - pi",
                    "affine_integral_at_-1": "1",
                },
                "scope": {
                    "range": "u = r0/r over 0 < u < 1; the two-sided affine integral is -A c^4/(2 pi G r0)",
                    "branches": "omega > 0 and omega < -1, where 1 + u/omega stays positive",
                    "cut": "on 0 < omega < 1 the integrals run over the continuation past r_max",
                    "bound": "the proper-volume product times pi exceeds 1/2 + 1/(2 omega) at every omega > 0, "
                    "since 1 + u/omega < 1 + 1/omega on 0 < u < 1",
                },
                "samples": forms["factor_samples"],
            },
        },
        "throats": throats[: len(THROAT_RADII)],
        "throat_at_bulk_tension_limit_1.6e11_Pa": throats[len(THROAT_RADII)],
        "throat_at_tension_1.3e11_Pa": throats[len(THROAT_RADII) + 1],
        "throat_tension_force_c4_over_2G_N": decimal(4 * sp.pi * R0**2 * forms["tension"]),
        "casimir_gaps": ordered_map(partial(cavity_row, forms), [exact(gap) for gap in GAPS]),
        "cavity_gap_at_stress_1.6e11_Pa_m": decimal(stress_gap),
        "net_negative_gap_for_pair_areal_mass_1.526e-6_kg_m2_m": decimal(mass_gap),
        "gap_window_stress_gap_over_mass_gap": decimal(stress_gap / mass_gap),
        "pair_mass_over_allowance_at_stress_gap": decimal(forms["pair_over_allowance"].subs(GAP, stress_gap)),
        "family_invariant_2_over_9pi_c4_over_G_cubed_N3": decimal(
            forms["product_times_pi"].subs(OMEGA, throat_omega) / sp.pi * FORCE**3
        ),
        "positive_omega_floor_1_over_8pi_c4_over_G_cubed_N3": decimal(
            sp.limit(forms["product_times_pi"], OMEGA, sp.oo) / sp.pi * FORCE**3
        ),
    }


def build_result(stress: Stress = cwb._kappa_stress_exact, sides: int = 2, plates: int = PLATES) -> dict[str, Any]:
    return render(validate(build_forms(stress, sides, plates)))


def rejection(message: str, **mutant: Any) -> None:
    """Require validate to reject a mutant by the requirement whose message begins with message."""
    try:
        validate(build_forms(**mutant))
    except RuntimeError as error:
        require(str(error).startswith(message), f"mutant {sorted(mutant)} rejected for another reason: {error}")
        return
    raise RuntimeError(f"mutant {sorted(mutant)} accepted")


def run_self_test() -> None:
    forms = validate(build_forms())
    # Mutant 1: one side of the throat in place of both; the product at omega = 3 then reads 1/(18 pi).
    rejection("two-sided integral", sides=1)
    one_side = build_forms(sides=1)["product_times_pi"].subs(OMEGA, 3)
    require(fraction(one_side) == Fraction(1, 18), f"one-side product reads {one_side}")
    # Mutant 2: the radial stress with its sign reversed; the tension over |rho| then reads -3.
    rejection("radial stress", stress=flipped_radial_stress)
    flipped = build_forms(stress=flipped_radial_stress)
    require(exponents(flipped["tension"] / flipped["density"]) == {-1: 1, 3: 1}, "flipped stress ratio is not -3")
    # Mutant 3: one sheet's mass against the allowance of the pair; the ratio halves.
    rejection("pair allowance", plates=1)
    one_plate = build_forms(plates=1)
    require(same(2 * one_plate["pair_over_allowance"], forms["pair_over_allowance"]), "one-plate ratio is not half")
    require(same(one_plate["pair_mass_gap"] ** 3, 2 * forms["pair_mass_gap"] ** 3), "one-plate gap cube is not double")
    # Mutant 4: the affine integrand with its exponent held at 3/2; it agrees at omega = 3 and fails at omega = -2.
    rejection("affine factor at omega = -2", affine_exponent=sp.Rational(3, 2))
    held = partial(_affine_integrand, Fraction(3, 2), THROAT_OMEGA)
    require(integral_agrees(held, forms["affine_factor"]), "the held exponent differs at omega = 3")
    require(
        not same(forms["tension"], 2 * forms["density"]) and not same(forms["tension"], forms["density"] * R0), "same"
    )
    require(round_significant(Fraction(1234565, 10), 6) == "1.23456e+05", "half to even moved")
    require(round_significant(Fraction(-9999996, 10**10), 6) == "-1.00000e-03", "carry moved")
    low, high = Fraction(1234564999, 10**9), Fraction(1234565001, 10**9)
    require(round_significant(low, 6) != round_significant(high, 6), "a straddling ball went unnoticed")


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the mutant controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_engineering_budget self-test: PASS")
        return 0
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        return 0
    if args.check is not None:
        require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
        print(f"cataldo_engineering_budget check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
