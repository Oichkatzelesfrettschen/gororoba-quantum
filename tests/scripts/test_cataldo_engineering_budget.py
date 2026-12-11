"""Contracts for scripts/cataldo_engineering_budget.py: the rounding rule, the monomial identity test, the ball
evaluation, the retained-value comparisons, the antiderivatives of F(3) and A(3), the growth-table reader, the
omega = 3 throat and plate-cavity strings, the general-omega product, the proper-volume and affine factors at seven
values of omega with a float recomputation from the source metric, the four mutants and forms changed after they are
built. The literal strings hold on every CPU, since no float enters a value."""

from __future__ import annotations

import math
from collections.abc import Callable
from fractions import Fraction
from functools import partial
from typing import Any

import cataldo_engineering_budget as ceb
import pytest
import sympy as sp
from scipy import integrate, special

from parallel import ordered_map

THROAT_1E8 = {
    "abs_rho_J_m3": "1.60515e+26",
    "radial_tension_Pa": "4.81545e+26",
    "tangential_pressure_Pa": "4.01288e+26",
    "adm_mass_Msun": "2.25740e+04",
    "abs_null_energy_2side_coord_Msun": "9.02960e+04",
    "abs_null_energy_2side_proper_Msun": "1.63779e+05",
    "abs_null_energy_affine_J_m2": "1.55276e+35",
    "casimir_equal_density_gap_m": "4.05356e-14",
    "growth_time_slope_s": "2.239e-01",
    "growth_time_isotropic_s": "3.579e-01",
    "tension_times_budget_squared_N3": "1.25392e+131",
}
GAP_100_NM = {
    "abs_normal_stress_Pa": "1.30013e+01",
    "pair_areal_mass_allowance_kg_m2": "4.82195e-24",
    "graphene_pair_over_allowance": "3.16469e+17",
    "r0_equal_density_ly": "6.43282e+04",
    "growth_time_slope_yr": "4.318e+04",
}
SOURCE_TOLERANCE = 1e-8  # relative, on the float quadrature of the source metric against SciPy's hyp2f1
FACTOR_KEYS = ("omega", "proper_over_coordinate_factor", "affine_factor", "proper_product_times_pi")
FACTOR_SAMPLES = [
    ("-2", "2.49290e+00", "8.58407e-01", "1.94205e-01"),
    ("-3/2", "2.80764e+00", "8.79287e-01", "1.09484e-01"),
    ("1/2", "1.35102e+00", "7.66020e-01", "2.05342e+00"),
    ("1", "1.57080e+00", "7.85398e-01", "1.23370e+00"),
    ("2", "1.74084e+00", "8.00000e-01", "8.52334e-01"),
    ("3", "1.81380e+00", "8.06133e-01", "7.31082e-01"),
    ("5", "1.88069e+00", "8.11678e-01", "6.36657e-01"),
]
TOP_LEVEL = {
    "throat_tension_force_c4_over_2G_N": "6.05128e+43",
    "cavity_gap_at_stress_1.6e11_Pa_m": "3.00238e-10",
    "net_negative_gap_for_pair_areal_mass_1.526e-6_kg_m2_m": "1.46743e-13",
    "gap_window_stress_gap_over_mass_gap": "2.04602e+03",
    "pair_mass_over_allowance_at_stress_gap": "8.56507e+09",
    "family_invariant_2_over_9pi_c4_over_G_cubed_N3": "1.25392e+131",
    "positive_omega_floor_1_over_8pi_c4_over_G_cubed_N3": "7.05328e+130",
}


@pytest.fixture(scope="module")
def record() -> dict[str, Any]:
    return ceb.build_result()


def test_rounding_is_half_to_even_with_carry_and_sign() -> None:
    cases = {
        (Fraction(1234565, 10), 6): "1.23456e+05",
        (Fraction(1234575, 10), 6): "1.23458e+05",
        (Fraction(-9999996, 10**10), 6): "-1.00000e-03",
        (Fraction(1, 3), 4): "3.333e-01",
        (Fraction(10**131), 6): "1.00000e+131",
    }
    for (value, digits), expected in cases.items():
        if ceb.round_significant(value, digits) != expected:
            raise AssertionError(f"{value} at {digits} digits: {ceb.round_significant(value, digits)}")
    with pytest.raises(RuntimeError, match="no leading digit"):
        ceb.round_significant(Fraction(0), 6)


def test_decimal_refuses_a_ball_on_a_rounding_boundary(monkeypatch: pytest.MonkeyPatch) -> None:
    # pi itself rounds the same at both ends; a ball whose ends straddle 1.2345650 has no six-digit string.
    if ceb.decimal(sp.pi) != "3.14159e+00":
        raise AssertionError(ceb.decimal(sp.pi))
    ends = (Fraction(1234564999, 10**9), Fraction(1234565001, 10**9))
    monkeypatch.setattr(ceb, "enclosure", lambda expr: ends)
    with pytest.raises(RuntimeError, match="straddles a rounding boundary"):
        ceb.decimal(sp.pi)


def test_exponent_maps_separate_factors_and_powers() -> None:
    c, g = ceb.C, ceb.G
    if not ceb.same(sp.sqrt(c**4 / g) * sp.sqrt(g) / sp.sqrt(3), c**2 * sp.sqrt(3) / 3):
        raise AssertionError("equal monomials read as different")
    for other in (2 * c**2, c**3, sp.pi * c**2, -(c**2), c**2 * g ** sp.Rational(1, 3)):
        if ceb.same(c**2, other):
            raise AssertionError(f"c^2 read as equal to {other}")
    for outside in (c + g, sp.Integer(0), c**g, ceb.OMEGA, sp.sqrt(-c)):
        with pytest.raises(RuntimeError, match="not a monomial"):
            ceb.exponents(outside)
    # Equal sums are equal and still no monomials: the identity test refuses them before any cancellation.
    with pytest.raises(RuntimeError, match="not a monomial"):
        ceb.same(c + g, c + g)


def test_ball_refuses_a_negative_base_and_a_node_outside_its_grammar() -> None:
    with pytest.raises(RuntimeError, match="not positive"):
        ceb.ball(sp.Pow(sp.Integer(-2), sp.Rational(1, 3), evaluate=False))
    with pytest.raises(RuntimeError, match="no ball rule"):
        ceb.ball(sp.I)
    with pytest.raises(RuntimeError, match="outside the open unit interval"):
        ceb.ball(sp.asin(sp.Integer(2)))
    with pytest.raises(RuntimeError, match="log of a number that is not positive"):
        ceb.ball(sp.log(sp.Integer(-2), evaluate=False))
    for outside in (sp.acos(sp.Rational(1, 3)), sp.log(sp.Integer(8), sp.Integer(2), evaluate=False)):
        with pytest.raises(RuntimeError, match="no ball rule"):
            ceb.ball(outside)
    # asin(1/2) = pi/6 and asinh(3/4) = log(2), by sqrt(1 + 9/16) = 5/4.
    for left, right in (
        (sp.asin(sp.Rational(1, 2), evaluate=False), sp.pi / 6),
        (sp.asinh(sp.Rational(3, 4)), sp.log(2)),
    ):
        with ceb.flint.ctx.workprec(ceb.PRECISION_BITS):
            if not ceb.agrees(ceb.ball(left), ceb.ball(right)):
                raise AssertionError(f"{left} misses {right}")
    low, high = ceb.enclosure(sp.sqrt(2) * sp.pi)
    near = abs(low - Fraction(4442882938158366247, 10**18)) < Fraction(1, 10**17)
    if not (near and low < high and high - low < Fraction(1, 10**60)):
        raise AssertionError(f"sqrt(2) pi enclosure: {float(low)}, {float(high)}")


def test_retained_comparisons_reject_a_shifted_value() -> None:
    forms = ceb.build_forms()
    proper = float(sp.pi / sp.sqrt(3))
    if not ceb.within_ulps(proper, forms["proper_factor"]):
        raise AssertionError("pi/sqrt(3) lies outside two units of its own float")
    if ceb.within_ulps(proper + 4 * math.ulp(proper), forms["proper_factor"]):
        raise AssertionError("a float four units away passed the two-unit comparison")
    proper_integrand = partial(ceb._proper_integrand, ceb.THROAT_OMEGA)
    affine_integrand = partial(ceb._affine_integrand, Fraction(3, 2), ceb.THROAT_OMEGA)
    for integrand, name in ((proper_integrand, "proper_factor"), (affine_integrand, "affine_factor")):
        if not ceb.integral_agrees(integrand, forms[name]):
            raise AssertionError(f"the {name} integral misses its closed form")
        if ceb.integral_agrees(integrand, forms[name] * (1 + sp.Rational(1, 10**50))):
            raise AssertionError(f"the {name} integral met a closed form that is 1e-50 away")


def test_omega_3_factors_follow_from_their_antiderivatives() -> None:
    proper, affine = ceb.omega_3_factors()
    if not (ceb.same(proper, sp.pi / sp.sqrt(3)) and ceb.same(affine, 4 * sp.pi / (9 * sp.sqrt(3)))):
        raise AssertionError(f"antiderivatives give {proper} and {affine}")


def test_growth_multiplier_reads_exactly_one_table_row() -> None:
    row = "| 3 | slope | growing mode found | 0.6712 r0/c |"
    if ceb.growth_multiplier(f"| omega | closure |\n{row}\n| 1 | slope | found | 0.8460 r0/c |\n", "slope") != "0.6712":
        raise AssertionError("the slope row was not read")
    for table in (f"{row}\n{row}\n", "| 3 | slope | growing\nmode found | 0.6712 r0/c |\n", ""):
        with pytest.raises(RuntimeError, match="^slope growth multiplier"):
            ceb.growth_multiplier(table, "slope")


def test_growth_multipliers_equal_their_replayed_record(monkeypatch: pytest.MonkeyPatch) -> None:
    if ceb.replayed_multipliers() != {"slope": ceb.GROWTH_SLOPE, "isotropic": ceb.GROWTH_ISOTROPIC}:
        raise AssertionError(f"the replayed record reads {ceb.replayed_multipliers()}")
    monkeypatch.setattr(ceb, "replayed_multipliers", lambda: {"slope": "0.6713", "isotropic": ceb.GROWTH_ISOTROPIC})
    with pytest.raises(RuntimeError, match="^a growth multiplier left its replayed record"):
        ceb.validate(ceb.build_forms())


def test_omega_3_throat_strings(record: dict[str, Any]) -> None:
    row = record["throats"][3]
    if row["r0_m"] != "1.00000e+08":
        raise AssertionError(row["r0_m"])
    found = {key: row[key] for key in THROAT_1E8}
    if found != THROAT_1E8:
        raise AssertionError(f"throat row at 1e8 m moved: {found}")
    limited = record["throat_at_bulk_tension_limit_1.6e11_Pa"]
    if (limited["radial_tension_Pa"], limited["r0_m"], limited["r0_ly"]) != (
        "1.60000e+11",
        "5.48604e+15",
        "5.79874e-01",
    ):
        raise AssertionError(f"tension-limited throat moved: {limited}")


def test_plate_cavity_and_gap_strings(record: dict[str, Any]) -> None:
    row = record["casimir_gaps"][1]
    if row["gap_m"] != "1.00000e-07" or {key: row[key] for key in GAP_100_NM} != GAP_100_NM:
        raise AssertionError(f"cavity row at 100 nm moved: {row}")
    found = {key: record[key] for key in TOP_LEVEL}
    if found != TOP_LEVEL:
        raise AssertionError(f"top-level values moved: {found}")
    # The cavity whose stress equals a throat's tension is that throat's equal-density cavity.
    limited = record["throat_at_bulk_tension_limit_1.6e11_Pa"]["casimir_equal_density_gap_m"]
    if limited != record["cavity_gap_at_stress_1.6e11_Pa_m"]:
        raise AssertionError(f"stress gap {record['cavity_gap_at_stress_1.6e11_Pa_m']} against {limited}")


def test_float_recomputation_agrees_to_the_printed_digits(record: dict[str, Any]) -> None:
    # An independent float path: closed forms typed here, constants as floats, no import from the script.
    c, g, hbar, r0, gap = 299792458.0, 6.67430e-11, 6.62607015e-34 / (2 * math.pi), 1.0e8, 1.0e-7
    solar = 1.3271244e20 / g
    density = c**4 / (24 * math.pi * g * r0**2)
    per_area = math.pi**2 * hbar * c / (720 * gap**3)
    throat = {
        "abs_rho_J_m3": density,
        "radial_tension_Pa": c**4 / (8 * math.pi * g * r0**2),
        "adm_mass_Msun": c**2 * r0 / (3 * g) / solar,
        "abs_null_energy_2side_coord_Msun": (4 / 3) * c**2 * r0 / g / solar,
        "abs_null_energy_affine_J_m2": 2 * c**4 / (9 * math.sqrt(3) * g * r0),
        "casimir_equal_density_gap_m": (math.pi**2 * hbar * c / (720 * density)) ** 0.25,
    }
    cavity = {
        "abs_normal_stress_Pa": 3 * per_area / gap,
        "pair_areal_mass_allowance_kg_m2": per_area / c**2,
        "graphene_pair_over_allowance": 2 * 7.63e-7 * c**2 / per_area,
    }
    for row, expected in ((record["throats"][3], throat), (record["casimir_gaps"][1], cavity)):
        for key, value in expected.items():
            if abs(float(row[key]) / value - 1.0) > 6e-6:
                raise AssertionError(f"{key}: record {row[key]}, float path {value}")


def test_general_omega_product_and_cut(record: dict[str, Any]) -> None:
    block = record["general_omega"]
    rows = {row["omega"]: (row["two_sided_G_I_over_c4_r0"], row["product_times_pi"]) for row in block["regressions"]}
    expected = {"-3/2": ("-1/3", "1/72"), "1/2": ("-3", "9/8"), "1": ("-2", "1/2"), "3": ("-4/3", "2/9")}
    if rows != expected:
        raise AssertionError(f"regressions moved: {rows}")
    cut = block["cut_at_r_max"]
    if (cut["omega"], cut["r_max_over_r0"], cut["two_sided_G_I_over_c4_r0"], cut["product_times_pi"]) != (
        "1/2",
        "2",
        "-3/2",
        "9/32",
    ):
        raise AssertionError(f"cut at r_max moved: {cut}")
    if block["positive_omega_infimum_times_pi"] != "1/8":
        raise AssertionError(block["positive_omega_infimum_times_pi"])
    if set(block["scope"]) != {"identities", "flare_out", "cut"}:
        raise AssertionError(f"scope statements moved: {block['scope']}")
    # The product exceeds its infimum at every positive omega: the excess is (2 omega + 1)/(8 omega^2).
    product = ceb.build_forms()["product_times_pi"]
    for omega in (Fraction(1, 100), Fraction(3), Fraction(10**6)):
        value = ceb.fraction(product.subs(ceb.OMEGA, ceb.exact(str(omega))))
        if value - Fraction(1, 8) != (2 * omega + 1) / (8 * omega**2) or value <= Fraction(1, 8):
            raise AssertionError(f"product at omega = {omega}: {value}")


@pytest.mark.parametrize(
    ("mutant", "message"),
    [
        ({"sides": 1}, "two-sided integral"),
        ({"stress": ceb.flipped_radial_stress}, "radial stress"),
        ({"plates": 1}, "pair allowance"),
        ({"affine_exponent": sp.Rational(3, 2)}, "affine factor at omega = -2"),
    ],
    ids=["one-side-integral", "flipped-radial-stress", "one-plate-mass", "held-affine-exponent"],
)
def test_each_mutant_is_rejected_by_its_named_requirement(
    record: dict[str, Any], mutant: dict[str, Any], message: str
) -> None:
    # The record fixture holds the verdict of validate on the forms as built.
    with pytest.raises(RuntimeError, match=f"^{message}"):
        ceb.validate(ceb.build_forms(**mutant))


@pytest.mark.parametrize(
    ("factors", "message"),
    [
        ({"allowance": sp.Rational(1, 2), "mass_gap": 1 / sp.cbrt(2), "pair_mass_gap": 1 / sp.cbrt(2)}, "allowance"),
        ({"cavity_density": 2, "cavity_stress": 2}, "cavity density"),
        ({"two_sided_cut": -1}, "cut integral"),
        ({"budget": -1}, "budget is not positive"),
        ({"radius_for_tension": -1}, "radius_for_tension is not positive"),
        ({"pair_over_allowance": sp.Rational(1, 2)}, "pair allowance: the ratio"),
        ({"k_null": 2}, "kappa \\(rho \\+ p_r\\)"),
        ({"lapse_base": ceb.X}, "the lapse base"),
        ({"lapse_exponent": 2}, "the reduction of the affine integral"),
    ],
    ids=[
        "halved-allowance",
        "doubled-cavity",
        "cut-sign",
        "budget-sign",
        "radius-sign",
        "one-sheet-ratio",
        "doubled-null-stress",
        "lapse-base",
        "lapse-exponent",
    ],
)
def test_validate_rejects_a_form_changed_after_it_is_built(factors: dict[str, Any], message: str) -> None:
    # Each change keeps the inverse and square checks satisfied; only a direct tie to its definition rejects it.
    forms = ceb.build_forms()
    for name, factor in factors.items():
        forms[name] = forms[name] * factor
    with pytest.raises(RuntimeError, match=f"^{message}"):
        ceb.validate(forms)


def test_factor_samples_and_exact_values(record: dict[str, Any]) -> None:
    block = record["general_omega"]
    factors = block["factors"]
    # Equal lists fix the order, the count, the keys and every digit of the seven rows.
    if factors["samples"] != [dict(zip(FACTOR_KEYS, sample, strict=True)) for sample in FACTOR_SAMPLES]:
        raise AssertionError(f"factor samples moved: {factors['samples']}")
    if [Fraction(sample[0]) for sample in FACTOR_SAMPLES] != list(ceb.FACTOR_OMEGAS):
        raise AssertionError(f"sample set moved: {ceb.FACTOR_OMEGAS}")
    at_three = (block["proper_over_coordinate_factor_omega_3"], block["affine_factor_omega_3"])
    if FACTOR_SAMPLES[5][:3] != ("3", *at_three):
        raise AssertionError(f"the omega = 3 sample differs from the omega = 3 keys: {at_three}")
    expected = {
        "proper_at_1": "pi/2",
        "affine_at_1": "pi/4",
        "affine_at_2": "4/5",
        "affine_at_-2": "4 - pi",
        "affine_integral_at_-1": "1",
    }
    if factors["exact"] != expected or set(factors["scope"]) != {"range", "branches", "cut", "bound"}:
        raise AssertionError(f"exact values or scope moved: {factors['exact']}, {factors['scope']}")
    at_one, at_two, at_minus_two, at_edge = ceb.affine_exact_values()
    if (at_one, at_two, sp.simplify(at_minus_two - (4 - sp.pi)), at_edge) != (sp.pi / 4, sp.Rational(4, 5), 0, 1):
        raise AssertionError(f"antiderivatives give {at_one}, {at_two}, {at_minus_two}, {at_edge}")


def float_factors(omega: Fraction) -> tuple[float, float, float, float, float]:
    """F, its product, A by quadrature, A by SciPy's hyp2f1 and A from the float source metric at one omega, with
    no closed form of the script.

    The last is the two-sided integral of e^(-phi) (rho + p_r) dr/sqrt(1 - b/r) over r > r0 = 1 m from the lapse,
    stress and shape function of scripts/cataldo_wormhole_bounds.py, in units of -c^4/(2 pi G r0) = -4/(kappa r0),
    at r = r0/(1 - t^2).
    """
    w = float(omega)
    cwb = ceb.cwb

    def source(t: float) -> float:
        r = 1.0 / (1.0 - t * t)
        null = cwb.stress_energy_si(r, 1.0, w)["rho_plus_pr_J_m3"]
        radial = 1.0 - cwb.shape_b(r, 1.0, w) / r
        return float(null / math.sqrt(cwb.exp_2phi(r, 1.0, w) * radial) * 2.0 * t * r * r)

    proper = integrate.quad(lambda t: 2.0 / math.sqrt(1.0 + (1.0 - t * t) / w), 0.0, 1.0)[0]
    affine = integrate.quad(lambda u: math.sqrt(1.0 - u) * (1.0 + u / w) ** (w / 2), 0.0, 1.0)[0]
    euler = (2.0 / 3.0) * float(special.hyp2f1(-w / 2, 1.0, 2.5, -1.0 / w))
    two_sided = 2.0 * integrate.quad(source, 0.0, 1.0)[0]
    return proper, (proper * (1.0 + w) / w) ** 2 / 8.0, affine, euler, -two_sided * cwb.KAPPA / 4.0


def test_factor_samples_agree_with_an_independent_float_path(record: dict[str, Any]) -> None:
    samples = record["general_omega"]["factors"]["samples"]
    floats = ordered_map(float_factors, [Fraction(row["omega"]) for row in samples])
    for row, (proper, product, affine, euler, source) in zip(samples, floats, strict=True):
        found = {
            "proper_over_coordinate_factor": (proper,),
            "proper_product_times_pi": (product,),
            "affine_factor": (affine, euler),
        }
        # The nearest six-digit rounding boundary of the 21 values lies a relative 1.6e-7 away (the product at
        # omega = 2), against a float-path error near 1e-13.
        for key, values in found.items():
            for value in values:
                if format(value, ".5e") != row[key]:
                    raise AssertionError(f"{key} at omega = {row['omega']}: record {row[key]}, float path {value}")
        if not abs(source / euler - 1.0) < SOURCE_TOLERANCE:
            raise AssertionError(f"source metric at omega = {row['omega']}: {source} against A = {euler}")


def test_factor_row_rejects_a_shifted_closed_form_and_an_omega_outside_the_branches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    half, lapse = ceb.OMEGA / 2, ceb.OMEGA - 1
    for omega in (Fraction(-1), Fraction(-1, 2), Fraction(0)):
        for closed in (ceb.proper_closed, ceb.affine_closed):
            with pytest.raises(RuntimeError, match="lies outside"):
                closed(omega)
    closed = ceb.affine_closed
    monkeypatch.setattr(ceb, "affine_closed", lambda omega: closed(omega) * (1 + ceb.flint.arb(1) / 10**50))
    with pytest.raises(RuntimeError, match="^affine factor at omega = 5: the integral misses"):
        ceb.factor_row(half, lapse, Fraction(5))
    monkeypatch.setattr(ceb, "affine_closed", closed)
    proper = ceb.proper_closed
    monkeypatch.setattr(ceb, "proper_closed", lambda omega: proper(omega) * (1 + ceb.flint.arb(1) / 10**50))
    with pytest.raises(RuntimeError, match="^proper factor at omega = -3/2"):
        ceb.factor_row(half, lapse, Fraction(-3, 2))


def test_factor_row_rejects_a_source_exponent_off_the_lapse() -> None:
    # The lapse exponent omega in place of omega - 1 moves the source integrand and leaves the integrand of A alone.
    with pytest.raises(RuntimeError, match="^affine factor at omega = 2: the source integral misses the Euler form"):
        ceb.factor_row(ceb.OMEGA / 2, ceb.OMEGA, Fraction(2))


def test_validate_binds_the_affine_exponent_between_the_samples() -> None:
    # This exponent equals omega/2 at each of the seven samples, so the symbolic requirement alone rejects it.
    forms = ceb.build_forms()
    forms["affine_exponent"] += sp.prod([ceb.OMEGA - sp.Rational(str(omega)) for omega in ceb.FACTOR_OMEGAS])
    with pytest.raises(RuntimeError, match="^the affine exponent differs"):
        ceb.validate_factors(forms)


def acos_offset(form: Any) -> Any:
    # The derivative of the asin form with the value -pi sqrt(omega) at t = 0.
    return -2 * sp.sqrt(ceb.BRANCH) * sp.acos(ceb.TVAR / sp.sqrt(ceb.BRANCH + 1))


def sign_flip_past_six(form: Any) -> Any:
    # Equal to the asin form at every sample, all of which lie below 6, and to its negative beyond.
    return sp.sqrt((6 - ceb.BRANCH) ** 2) / (6 - ceb.BRANCH) * form


@pytest.mark.parametrize(
    ("change", "message"),
    [(acos_offset, "the antiderivative of F starts off zero"), (sign_flip_past_six, "the antiderivative of F fails")],
)
def test_factor_certificates_reject_a_wrong_antiderivative_of_f(
    monkeypatch: pytest.MonkeyPatch, change: Callable[[Any], Any], message: str
) -> None:
    primitive = ceb.proper_primitive
    monkeypatch.setattr(
        ceb, "proper_primitive", lambda positive: change(primitive(True)) if positive else primitive(False)
    )
    with pytest.raises(RuntimeError, match=f"^{message} on omega > 0"):
        ceb.factor_certificates(ceb.build_forms())


def test_factor_row_holds_each_positive_sample_above_the_product_floor(monkeypatch: pytest.MonkeyPatch) -> None:
    # A floor of 1/2 + 1/omega is 7/10 at omega = 5, above the product 0.636657 there.
    monkeypatch.setattr(ceb, "product_floor", lambda omega: (1 + 2 / omega) / 2)
    with pytest.raises(RuntimeError, match="^proper-volume product at omega = 5"):
        ceb.factor_row(ceb.OMEGA / 2, ceb.OMEGA - 1, Fraction(5))
    with pytest.raises(RuntimeError, match="^the floor of the proper-volume product moved"):
        ceb.factor_certificates(ceb.build_forms())


def test_proper_closed_is_the_certified_antiderivative_at_its_ends(monkeypatch: pytest.MonkeyPatch) -> None:
    for omega, value in ((Fraction(1), sp.pi / 2), (Fraction(-2), 2 * sp.sqrt(2) * sp.asinh(1))):
        if not ceb.closed_matches(("proper", omega, value)):
            raise AssertionError(f"F({omega}) misses {value}")
    primitive = ceb.proper_primitive
    monkeypatch.setattr(ceb, "proper_primitive", lambda positive: 2 * primitive(positive))
    if ceb.closed_matches(("proper", Fraction(1), sp.pi / 2)):
        raise AssertionError("the closed form of F ignores the antiderivative")


def test_agrees_holds_the_window_and_refuses_wide_or_unbounded_enclosures() -> None:
    arb, acb = ceb.flint.arb, ceb.flint.acb
    with ceb.flint.ctx.workprec(ceb.PRECISION_BITS):
        one = arb(1)
        loose = acb(one, arb(0, 1))
        unbounded = one / arb(0)
        tilt = arb(1) / 10**61 * 4
        above, below = acb(one, arb(tilt, tilt)), acb(one, arb(-tilt, tilt))
        cases = [
            (one + one / 10**61, one),
            (above, one),
            (one + one / 10**59, one),
            (loose, one),
            (unbounded, one),
            (one, unbounded),
            (above, below),
        ]
        verdicts = [ceb.agrees(found, expected) for found, expected in cases]
    if verdicts != [True, True, False, False, False, False, False]:
        raise AssertionError(
            "1e-61 apart, imaginary part [0, 8e-61], 1e-59 apart, imaginary part [-1, 1], unbounded twice, "
            f"imaginary parts [0, 8e-61] and [-8e-61, 0]: {verdicts}"
        )


def test_ball_decimal_refuses_a_ball_on_a_rounding_boundary() -> None:
    with ceb.flint.ctx.workprec(ceb.PRECISION_BITS):
        middle = ceb.flint.arb(ceb.flint.fmpq(1234565, 10**6))
        if ceb.ball_decimal(2 * middle) != "2.46913e+00":
            raise AssertionError(ceb.ball_decimal(2 * middle))
        with pytest.raises(RuntimeError, match="straddles a rounding boundary"):
            ceb.ball_decimal(middle)


def test_lapse_tie_rejects_another_exponent() -> None:
    forms = ceb.build_forms()
    points = [(omega, x) for omega in ceb.FACTOR_OMEGAS for x in ceb.LAPSE_RADII]
    if not all(ordered_map(partial(ceb.lapse_matches, forms["lapse_base"], forms["lapse_exponent"]), points)):
        raise AssertionError("the lapse of the forms differs from the float exp_2phi")
    # The exponent omega multiplies the lapse by its base, which is 2/3 at omega = 1 and r = 2 r0.
    if ceb.lapse_matches(forms["lapse_base"], ceb.OMEGA, (Fraction(1), Fraction(2))):
        raise AssertionError("the exponent omega passes at omega = 1")
    if ceb.lapse_matches(forms["lapse_base"], ceb.OMEGA - 1 + sp.Rational(1, 10**12), (Fraction(5), Fraction(5, 4))):
        raise AssertionError("an exponent off by 1e-12 passes at omega = 5")


def test_record_holds_no_float(record: dict[str, Any]) -> None:
    def leaves(value: Any) -> list[Any]:
        if isinstance(value, dict):
            return [leaf for item in value.values() for leaf in leaves(item)]
        if isinstance(value, list):
            return [leaf for item in value for leaf in leaves(item)]
        return [value]

    kinds = {type(leaf) for leaf in leaves(record)}
    if kinds != {str, int}:
        raise AssertionError(f"leaf types: {kinds}")
