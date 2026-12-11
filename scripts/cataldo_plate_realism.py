"""Plate realism of the Casimir-like wormhole budget: Lifshitz factors of gold and silicon, and a perforated sheet.

Claim. docs/evidence/cataldo-plate-realism/factors.json holds, at zero temperature and for two identical plates:
(a) the force and energy reduction factors eta_F and eta_E of half-spaces of plasma-model gold, Drude-model gold and
intrinsic silicon at gaps of 10, 30, 100 and 300 nm, with gold at 0.5 and 3.0 um beside the measured-data factors of
Lambrecht and Reynaud; (b) the energy-to-mass gain of a thin conducting sheet perforated in the coated-disk
arrangement, on two sheet models, the constant conductance e^2/(4 hbar) of graphene and a lossless plasma sheet, at
fill fractions 0.9, 0.7, 0.5, 0.3 and 0.1; (c) the graphene areal mass, the graphite spacing and the graphene strength
that the budget record takes as inputs, set against the values of opened pages. Every factor is the ratio to ideal
mirrors, whose energy per area is -pi^2 hbar c/(720 a^3). The models are local, carry no interband term for gold, no
spatial dispersion and no temperature; the gain is a ratio inside one sheet model with rim and support mass set to
zero.

Definitions. With K = kappa a and Omega = xi a/c (Lambrecht and Reynaud, arXiv:quant-ph/9907105v2, eqs. 9 to 11),
eta_F = (120/pi^4) int dK K^2 int_0^K dOmega sum_p r_p^2/(e^(2K) - r_p^2) and
eta_E = -(180/pi^4) int dK K int_0^K dOmega sum_p log(1 - r_p^2 e^(-2K)). A half-space has
r_TE = (1 - k)/(1 + k) and r_TM = (eps - k)/(eps + k) with k = sqrt(1 + (eps - 1) s^2), s = Omega/K and eps at the
imaginary frequency. A sheet of conductance sigma has, with S = sigma/(2 eps_0 c), r_TM = S/(S + s) and
r_TE = -S s/(1 + S s). The coated-disk arrangement of holes of area fraction 1 - f conducts statically as g sigma
with g = f/(2 - f); the model takes g sigma at every imaginary frequency, and the gain at fill fraction f is
eta_E(g S)/(f eta_E(S)).

Inputs. Gold: hbar omega_P = 9.0 eV and hbar gamma = 35 meV (Lambrecht and Reynaud pp. 5 and 6). Silicon:
eps_0 = 11.87, eps_inf = 1.035 and omega_0 = 6.6e15 rad/s (Pirozhenko and Lambrecht, arXiv:0801.3392v2, p. 3, eq. 6).
Graphene: sigma_0 = e^2/(4 hbar), so S_0 = pi alpha/2 (Drosdoff and Woods, arXiv:1007.1231v1, p. 12). Carbon-carbon
distance 1.42 A and graphite spacing 3.4 A (Castro Neto et al., arXiv:0709.1163v2, pp. 2 and 12). Breaking strength
42 N/m and intrinsic stress 130 GPa of a graphene sheet at the effective thickness 0.335 nm (Lee, Wei, Kysar and
Hone, Science 321, 385 (2008), pp. 386 and 388). h, c and e are the exact SI values; alpha and the atomic mass
constant are the CODATA 2022 decimals of scipy.constants. The stress-matched cavity gap is read from the retained
budget record.

Arithmetic. Each double integral is a fixed tensor Gauss-Legendre rule on dyadic panels of K and s, with panels of
length 2 in K above 1, evaluated in python-flint ball arithmetic at 128 bits. The balls bound rounding alone. Two
rules, of 12 and 16 nodes a panel, estimate the truncation without bounding it: the controls run on the 16-node rule,
and a record value is written at four significant digits once both rules give that string and their enclosures lie
within one part in 1e10 of each other. Beyond K = 33 every |r_p| is at most 1, so the omitted parts of eta_E and
eta_F lie below 5e-26 and 1.1e-24. The record holds strings, integers and booleans and no float.

Controls. Perfect mirrors give 1; a constant permittivity of 6.3 and of 7.1 reproduces the one-variable
polylogarithm form and the retained 0.204 and 0.223; the plasma model reaches the short-gap law with the
coefficient 1.193 and the long-gap law 1 - (8/(3 pi)) lambda_P/a of Lambrecht and Reynaud; eta_F equals
eta_E - (a/3) d eta_E/da on every plate at 100 nm; the graphene factor rounds to the 0.00538 of Drosdoff and Woods;
a weak plasma sheet, whose energy grows as the square root of its strength, gives eta_F/eta_E within 1e-3 of 5/6; the
coated-disk conductance follows from the field of one disk by exact algebra. --self-test refuses eight mutants, each
by the control that names its defect: the TE polarization dropped, on perfect mirrors and on a constant permittivity;
the permittivity on the wrong term of r_TM; the permittivity at the real frequency; the force weight K^3 in the
energy integral; the force factor written as the energy factor; K and Omega exchanged in the sheet's r_TM; the
plasma sheet's conductance without its 1/s; and the fill fraction in place of the coated-disk conductance.
Prediction record: docs/evidence/cataldo-plate-realism/prediction.md, committed before the script existed.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import functools
import itertools
import json
import sys
from collections.abc import Callable, Sequence
from fractions import Fraction
from pathlib import Path
from typing import Any

import flint
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_engineering_budget as ceb  # noqa: E402

from parallel import ordered_map  # noqa: E402

PRECISION_BITS = 128
DIGITS = 4
RULES = (12, 16)  # Gauss-Legendre nodes a panel: the coarse rule and the fine rule, which the controls run on
RULE_AGREEMENT = Fraction(1, 10**10)
K_DEPTH = 20  # dyadic panels of K from 2^-20 to 1, and one panel from 0 to 2^-20
K_TAIL_PANELS = 16  # panels of length 2 from K = 1 to K = 33, where e^(-2K) is below 1e-28
S_DEPTH = 20  # dyadic panels of s = Omega/K from 2^-20 to 1, and one panel from 0 to 2^-20
K_EDGES = (
    Fraction(0),
    *(Fraction(1, 2**j) for j in range(K_DEPTH, -1, -1)),
    *(Fraction(1 + 2 * i) for i in range(1, K_TAIL_PANELS + 1)),
)
S_EDGES = (Fraction(0), *(Fraction(1, 2**j) for j in range(S_DEPTH, -1, -1)))

PLANCK_H = "6.62607015e-34"
SPEED_OF_LIGHT = "299792458"
ELEMENTARY_CHARGE = "1.602176634e-19"
FINE_STRUCTURE = "7.2973525643e-3"
ATOMIC_MASS_CONSTANT = "1.66053906892e-27"

GOLD_PLASMA_EV = "9.0"
GOLD_RELAXATION_EV = "0.035"
SILICON_STATIC = "11.87"
SILICON_HIGH = "1.035"
SILICON_RESONANCE_RAD_S = "6.6e15"
CARBON_BOND_M = "1.42e-10"
GRAPHITE_SPACING_PAGE_M = "3.4e-10"
CARBON_12_DALTONS = 12
GRAPHENE_BREAKING_STRENGTH_N_M = "42"
GRAPHENE_INTRINSIC_STRENGTH_PA = "1.3e11"
BUDGET_RECORD = ROOT / "docs" / "evidence" / "cataldo-engineering-budget" / "budget.json"
STRESS_GAP_KEY = "cavity_gap_at_stress_1.6e11_Pa_m"

PLATES = ("gold_plasma", "gold_drude", "silicon")
GAPS_NM = ("10", "30", "100", "300")
COMPARISON_GAPS_NM = ("500", "3000")
IDENTITY_GAP_NM = "100"
IDENTITY_STEP = Fraction(1, 1000)
MEASURED_GOLD = {"100": ("0.48", "0.55"), "500": ("0.81", "0.85"), "3000": ("0.96", "0.97")}  # eta_F, eta_E
CONSTANT_PERMITTIVITIES = {"6.3": "2.04e-01", "7.1": "2.23e-01"}  # the retained energy ratios at three digits
SHORT_GAPS = (Fraction(1, 10**3), Fraction(1, 10**4))  # a / lambda_P
LONG_GAP = Fraction(10**3)
SHORT_GAP_COEFFICIENT = "1.193e+00"
GRAPHENE_FACTOR = "5.38e-03"
STRONG_SHEET = Fraction(10**6)
WEAK_SHEET_RATIO = Fraction(5, 6)  # 1 - p/3 at p = 1/2, since W grows as a: eta_F = eta_E - (a/3) d eta_E/da
FILLS = (Fraction(9, 10), Fraction(7, 10), Fraction(1, 2), Fraction(3, 10), Fraction(1, 10))
PLASMA_SHEETS = ("1e-3", "1e-2", "1e-1", "1", "10")

Spec = tuple[str, tuple[Fraction, ...], str]
"""A plate model, its exact parameters and a variant: empty for the record, a mutant name in the self-test."""
Interval = tuple[Fraction, Fraction]
Pair = tuple[Interval, Interval]
"""The enclosures of eta_E and eta_F under one rule."""

require = ceb.require


def _ball(value: Fraction) -> Any:
    return flint.arb(flint.fmpq(value.numerator, value.denominator))


def _interval(ball: Any) -> Interval:
    require(bool(ball.is_finite()), "a factor is not finite")
    return ceb.end_fraction(ball.lower()), ceb.end_fraction(ball.upper())


@functools.cache
def _rule(nodes: int) -> tuple[tuple[Any, Any], ...]:
    """Gauss-Legendre nodes and weights on (-1, 1) as balls at the working precision."""
    with flint.ctx.workprec(PRECISION_BITS):
        return tuple(flint.arb.legendre_p_root(nodes, k, weight=True) for k in range(nodes))


def _panel_nodes(edges: Sequence[Fraction], nodes: int) -> list[tuple[Any, Any]]:
    out: list[tuple[Any, Any]] = []
    for low, high in itertools.pairwise(edges):
        mid, half = _ball((low + high) / 2), _ball((high - low) / 2)
        out.extend((mid + half * x, half * w) for x, w in _rule(nodes))
    return out


def gap_over_wavelength(gap_nm: str, energy_ev: str) -> Fraction:
    """a / lambda for the wavelength h c / E of a photon energy E, an exact rational of the SI constants."""
    gap = Fraction(gap_nm) / 10**9
    return gap * Fraction(energy_ev) * Fraction(ELEMENTARY_CHARGE) / (Fraction(PLANCK_H) * Fraction(SPEED_OF_LIGHT))


def gap_times_frequency(gap_nm: str, rad_s: str) -> Fraction:
    """omega a / c for an angular frequency in rad/s."""
    return Fraction(rad_s) * Fraction(gap_nm) / 10**9 / Fraction(SPEED_OF_LIGHT)


def plate_spec(plate: str, gap_nm: str, variant: str = "") -> Spec:
    if plate == "gold_plasma":
        return ("plasma", (gap_over_wavelength(gap_nm, GOLD_PLASMA_EV),), variant)
    if plate == "gold_drude":
        ratios = (gap_over_wavelength(gap_nm, GOLD_PLASMA_EV), gap_over_wavelength(gap_nm, GOLD_RELAXATION_EV))
        return ("drude", ratios, variant)
    require(plate == "silicon", f"unknown plate {plate}")
    resonance = gap_times_frequency(gap_nm, SILICON_RESONANCE_RAD_S)
    return ("lorentz", (Fraction(SILICON_STATIC), Fraction(SILICON_HIGH), resonance), variant)


def _permittivity(kind: str, params: tuple[Fraction, ...], variant: str) -> Callable[[Any], Any]:
    """eps at the imaginary frequency Omega = xi a / c, as a function on balls."""
    two_pi = 2 * flint.arb.pi()
    if kind == "constant":
        eps = _ball(params[0])
        return lambda omega: eps
    if kind == "plasma":
        w2 = (two_pi * _ball(params[0])) ** 2
        if variant == "real_frequency":
            return lambda omega: 1 - w2 / (omega * omega)
        return lambda omega: 1 + w2 / (omega * omega)
    if kind == "drude":
        w2, rate = (two_pi * _ball(params[0])) ** 2, two_pi * _ball(params[1])
        return lambda omega: 1 + w2 / (omega * (omega + rate))
    require(kind == "lorentz", f"unknown half-space {kind}")
    high, span, u2 = _ball(params[1]), _ball(params[0] - params[1]), _ball(params[2]) ** 2
    return lambda omega: high + span * u2 / (omega * omega + u2)


def _amplitudes(spec: Spec) -> Callable[[Any, Any], tuple[Any, Any]]:
    """(K, s) -> (r_TE^2, r_TM^2) of one plate, on balls."""
    kind, params, variant = spec
    one = flint.arb(1)
    if kind == "perfect":
        if variant == "no_te":
            return lambda k, s: (flint.arb(0), one)
        return lambda k, s: (one, one)
    if kind in ("sheet", "sheet_pi", "sheet_plasma"):
        strength = _ball(params[0]) * (flint.arb.pi() if kind == "sheet_pi" else 1)

        def sheet(k: Any, s: Any) -> tuple[Any, Any]:
            if kind == "sheet_plasma":
                conductance = strength / (k if variant == "conductance_without_s" else s * k)
            else:
                conductance = strength
            te, tm = conductance * s / (1 + conductance * s), conductance / (conductance + s)
            if variant == "tm_inverted":
                tm = te
            return te * te, tm * tm

        return sheet
    eps_at = _permittivity(kind, params, variant)

    def half_space(k: Any, s: Any) -> tuple[Any, Any]:
        eps = eps_at(s * k)
        root = (1 + (eps - 1) * s * s).sqrt()
        te = (1 - root) / (1 + root)
        tm = (1 - eps * root) / (1 + eps * root) if variant == "wrong_tm" else (eps - root) / (eps + root)
        return (flint.arb(0) if variant == "no_te" else te * te), tm * tm

    return half_space


def factors(spec: Spec, nodes: int) -> tuple[Any, Any]:
    """(eta_E, eta_F) of two identical plates as balls, by the tensor rule of the given node count."""
    amplitude = _amplitudes(spec)
    s_nodes = _panel_nodes(S_EDGES, nodes)
    energy, force = flint.arb(0), flint.arb(0)
    for k, k_weight in _panel_nodes(K_EDGES, nodes):
        grow = (2 * k).exp()
        decay = 1 / grow
        inner_energy, inner_force = flint.arb(0), flint.arb(0)
        for s, s_weight in s_nodes:
            te2, tm2 = amplitude(k, s)
            inner_energy += s_weight * ((1 - te2 * decay).log() + (1 - tm2 * decay).log())
            inner_force += s_weight * (te2 / (grow - te2) + tm2 / (grow - tm2))
        energy += k_weight * k * k * (k if spec[2] == "energy_weight" else 1) * inner_energy
        force += k_weight * k * k * k * inner_force
    pi4 = flint.arb.pi() ** 4
    eta_energy, eta_force = -180 * energy / pi4, 120 * force / pi4
    if spec[2] == "energy_from_force":
        eta_energy = eta_force
    return eta_energy, eta_force


def evaluate(item: tuple[Spec, int]) -> Pair:
    """One plate model under one rule: the enclosures of eta_E and eta_F, as exact rationals."""
    with flint.ctx.workprec(PRECISION_BITS):
        eta_energy, eta_force = factors(*item)
        return _interval(eta_energy), _interval(eta_force)


def polylog_form(eps: Fraction, nodes: int) -> Interval:
    """(45/pi^4) sum_p int_0^1 Li_4(r_p^2) ds for a constant permittivity: both factors, in one variable."""
    with flint.ctx.workprec(PRECISION_BITS):
        amplitude = _amplitudes(("constant", (eps,), ""))
        total = flint.arb(0)
        for s, weight in _panel_nodes(S_EDGES, nodes):
            te2, tm2 = amplitude(flint.arb(1), s)
            total += weight * (te2.polylog(4) + tm2.polylog(4))
        return _interval(45 * total / flint.arb.pi() ** 4)


def short_gap_coefficient(nodes: int) -> Interval:
    """alpha = (30/pi^2) int_0^inf dK K^2 e^(-3K/4) (sinh(K/2)^(-1/2) - cosh(K/2)^(-1/2)), eq. 14 of the source."""
    with flint.ctx.workprec(PRECISION_BITS):
        total = flint.arb(0)
        for k, weight in _panel_nodes(K_EDGES, nodes):
            half = k / 2
            total += weight * k * k * (-3 * k / 4).exp() * (1 / half.sinh().sqrt() - 1 / half.cosh().sqrt())
        return _interval(30 * total / flint.arb.pi() ** 2)


@functools.cache
def coated_disk_conductance() -> Any:
    """The conductance factor of the coated-disk arrangement, from the field of one disk, as a function of phi.

    A hole of radius b sits in a disk of the sheet of radius c, phi = b^2/c^2, inside a medium of conductance
    g sigma that carries a uniform field. The potential is C r cos(theta) in the hole, (A r + B/r) cos(theta) in the
    annulus and r cos(theta) outside. No current enters the hole, and the potential and the radial current are
    continuous at r = c; the outside field then stays uniform, so disks of every size fill the plane unseen.
    """
    a, b_coefficient, g, phi, radius = sp.symbols("A B g phi c", positive=True)
    hole = sp.sqrt(phi) * radius
    equations = [
        a - b_coefficient / hole**2,
        a * radius + b_coefficient / radius - radius,
        a - b_coefficient / radius**2 - g,
    ]
    solution = sp.solve(equations, [a, b_coefficient, g], dict=True)
    require(len(solution) == 1, "the coated disk has no unique field")
    found = sp.simplify(solution[0][g])
    require(sp.simplify(found - (1 - phi) / (1 + phi)) == 0, "the coated-disk conductance is not (1 - phi)/(1 + phi)")
    return sp.Lambda(phi, found)


def conductance_factor(fill: Fraction, variant: str = "") -> Fraction:
    if variant == "fill_for_conductance":
        return fill
    value = coated_disk_conductance()(sp.Rational(1) - sp.Rational(fill.numerator, fill.denominator))
    return Fraction(int(value.p), int(value.q))


def half_space_specs(variant: str = "") -> dict[str, Spec]:
    specs: dict[str, Spec] = {"perfect": ("perfect", (), variant)}
    for text in CONSTANT_PERMITTIVITIES:
        specs[f"constant/{text}"] = ("constant", (Fraction(text),), variant)
    specs["constant/silicon_static"] = ("constant", (Fraction(SILICON_STATIC),), variant)
    for ratio in (*SHORT_GAPS, LONG_GAP):
        specs[f"plasma_ratio/{ratio}"] = ("plasma", (ratio,), variant)
    for plate in PLATES:
        for gap in (*GAPS_NM, *(COMPARISON_GAPS_NM if plate != "silicon" else ())):
            specs[f"{plate}/{gap}"] = plate_spec(plate, gap, variant)
        for sign in (-1, 1):
            shifted = str(Fraction(IDENTITY_GAP_NM) * (1 + sign * IDENTITY_STEP))
            specs[f"{plate}/identity/{sign}"] = plate_spec(plate, shifted, variant)
    return specs


def sheet_specs(variant: str = "") -> dict[str, Spec]:
    amplitude_variant = variant if variant in ("tm_inverted", "conductance_without_s") else ""
    graphene = Fraction(FINE_STRUCTURE) / 2
    specs: dict[str, Spec] = {"sheet/strong": ("sheet", (STRONG_SHEET,), amplitude_variant)}
    for fill in (Fraction(1), *FILLS):
        factor = conductance_factor(fill, variant)
        specs[f"graphene/{fill}"] = ("sheet_pi", (graphene * factor,), amplitude_variant)
        for strength in PLASMA_SHEETS:
            specs[f"plasma_sheet/{strength}/{fill}"] = (
                "sheet_plasma",
                (Fraction(strength) * factor,),
                amplitude_variant,
            )
    return specs


def evaluate_all(specs: dict[str, Spec], nodes: int) -> dict[str, Pair]:
    return dict(zip(specs, ordered_map(evaluate, [(spec, nodes) for spec in specs.values()], min_items=1), strict=True))


def width(interval: Interval) -> Fraction:
    return interval[1] - interval[0]


def below(left: Interval, right: Interval) -> bool:
    return left[1] < right[0]


def inside(interval: Interval, low: Fraction | int, high: Fraction | int) -> bool:
    return low < interval[0] and interval[1] < high


def near(left: Interval, right: Interval, tolerance: Fraction) -> bool:
    """Whether every pair of points of the two enclosures differs by less than the tolerance."""
    return max(left[1], right[1]) - min(left[0], right[0]) < tolerance


def scaled(interval: Interval, factor: Fraction) -> Interval:
    require(factor > 0, "an enclosure is scaled by a positive rational")
    return interval[0] * factor, interval[1] * factor


def quotient(numerator: Interval, denominator: Interval) -> Interval:
    require(numerator[0] > 0 and denominator[0] > 0, "a quotient of enclosures needs positive ends")
    return numerator[0] / denominator[1], numerator[1] / denominator[0]


def text(interval: Interval, digits: int = DIGITS) -> str:
    """The decimal of an enclosure at the given significant digits; an enclosure across a rounding end is refused."""
    found = ceb.round_significant(interval[0], digits)
    require(found == ceb.round_significant(interval[1], digits), "an enclosure straddles a rounding end")
    return found


def pi_interval() -> Interval:
    with flint.ctx.workprec(PRECISION_BITS):
        return _interval(flint.arb.pi())


def _perfect(values: dict[str, Pair]) -> None:
    for factor in values["perfect"]:
        require(near(factor, (Fraction(1), Fraction(1)), Fraction(1, 10**20)), "perfect mirrors: a factor is not 1")


def check_constant(values: dict[str, Pair], nodes: int) -> None:
    for name, retained in CONSTANT_PERMITTIVITIES.items():
        energy, force = values[f"constant/{name}"]
        form = polylog_form(Fraction(name), nodes)
        require(
            near(energy, form, Fraction(1, 10**12)) and near(force, form, Fraction(1, 10**12)),
            f"constant permittivity {name}: the double integral misses the polylogarithm form",
        )
        require(text(energy, 3) == retained, f"constant permittivity {name}: the retained ratio is not reproduced")


def check_short_gap(values: dict[str, Pair], nodes: int) -> None:
    alpha = short_gap_coefficient(nodes)
    require(text(alpha) == SHORT_GAP_COEFFICIENT, "the short-gap coefficient does not round to the printed 1.193")
    misses = []
    for ratio in SHORT_GAPS:
        energy, force = (scaled(factor, 1 / ratio) for factor in values[f"plasma_ratio/{ratio}"])
        misses.append((quotient(force, alpha), quotient(energy, scaled(alpha, Fraction(3, 2)))))
    force_miss, energy_miss = misses[-1]
    require(inside(force_miss, Fraction(99, 100), Fraction(101, 100)), "short gap: eta_F misses alpha a/lambda_P")
    require(
        inside(energy_miss, Fraction(99, 100), Fraction(101, 100)), "short gap: eta_E misses (3/2) alpha a/lambda_P"
    )
    for index in (0, 1):
        require(below(misses[0][index], misses[1][index]), "short gap: a factor does not approach its law from below")


def check_long_gap(values: dict[str, Pair]) -> None:
    low, high = values[f"plasma_ratio/{LONG_GAP}"][1]
    deficit = scaled((1 - high, 1 - low), LONG_GAP)
    pi_low, pi_high = pi_interval()
    law = (Fraction(8, 3) / pi_high, Fraction(8, 3) / pi_low)
    require(inside(quotient(deficit, law), Fraction(99, 100), Fraction(101, 100)), "long gap: 1 - eta_F misses its law")


def check_identity(values: dict[str, Pair]) -> None:
    for plate in PLATES:
        energy, force = values[f"{plate}/{IDENTITY_GAP_NM}"]
        lower, upper = values[f"{plate}/identity/-1"][0], values[f"{plate}/identity/1"][0]
        slope = ((upper[0] - lower[1]) / (2 * IDENTITY_STEP), (upper[1] - lower[0]) / (2 * IDENTITY_STEP))
        derived = (energy[0] - slope[1] / 3, energy[1] - slope[0] / 3)
        require(near(force, derived, Fraction(1, 10**6)), f"{plate}: eta_F is not eta_E - (a/3) d eta_E/da")


def check_half_space(values: dict[str, Pair], nodes: int) -> None:
    """The controls of the half-space integral under one rule; each message names the defect it catches."""
    _perfect(values)
    check_constant(values, nodes)
    check_short_gap(values, nodes)
    check_long_gap(values)
    check_identity(values)


def check_sheet(values: dict[str, Pair]) -> None:
    energy, force = values["graphene/1"]
    require(text(force, 3) == GRAPHENE_FACTOR, "graphene: the force factor does not round to the printed 0.00538")
    require(near(energy, force, Fraction(1, 10**12)), "graphene: a constant conductance gives two different factors")
    for factor in values["sheet/strong"]:
        require(inside(factor, Fraction(9999, 10000), 1), "a strongly conducting sheet does not approach ideal mirrors")
    weak_energy, weak_force = values["plasma_sheet/1e-3/1"]
    require(
        near(quotient(weak_force, weak_energy), (WEAK_SHEET_RATIO, WEAK_SHEET_RATIO), Fraction(1, 1000)),
        "weak plasma sheet: eta_F/eta_E misses 5/6",
    )


def gain(values: dict[str, Pair], family: str, fill: Fraction) -> Interval:
    """Energy-to-mass gain of the perforated sheet over the whole sheet of the same model."""
    return scaled(quotient(values[f"{family}/{fill}"][0], values[f"{family}/1"][0]), 1 / fill)


def check_gains(values: dict[str, Pair], families: Sequence[str] = ("graphene", "plasma_sheet")) -> None:
    for fill in FILLS:
        if "graphene" in families:
            found = gain(values, "graphene", fill)
            linear = 1 / (2 - fill)
            require(
                inside(found, linear, linear * Fraction(102, 100)),
                f"graphene at fill {fill}: the gain leaves the 2 percent above 1/(2 - f)",
            )
        for strength in PLASMA_SHEETS if "plasma_sheet" in families else ():
            found = gain(values, f"plasma_sheet/{strength}", fill)
            require(
                inside(found, 1 / (2 - fill), 1 / fill),
                f"plasma sheet {strength} at fill {fill}: the gain leaves (1/(2 - f), 1/f)",
            )


def shared(coarse: Interval, fine: Interval, digits: int = DIGITS) -> str:
    """The string both rules give, refused when they differ or when the two enclosures lie apart."""
    written = text(fine, digits)
    require(written == text(coarse, digits), "the two rules give different digits")
    scale = max(abs(fine[0]), abs(fine[1]))
    require(near(coarse, fine, RULE_AGREEMENT * scale), "the two rules disagree beyond one part in 1e10")
    return written


def compute(specs: dict[str, Spec]) -> dict[int, dict[str, Pair]]:
    """Every named plate model under both rules, through one pooled map."""
    items = [(spec, nodes) for nodes in RULES for spec in specs.values()]
    found = ordered_map(evaluate, items, min_items=1)
    count = len(specs)
    return {
        nodes: dict(zip(specs, found[index * count : (index + 1) * count], strict=True))
        for index, nodes in enumerate(RULES)
    }


def small_strength_law(fill: Fraction) -> Interval:
    """1/sqrt(f (2 - f)): the gain of a plasma sheet whose energy scales as the square root of its strength."""
    with flint.ctx.workprec(PRECISION_BITS):
        return _interval(1 / _ball(fill * (2 - fill)).sqrt())


def break_even_exponent(fill: Fraction) -> Interval:
    """log f / log(f/(2 - f)): a sheet whose energy scales as strength^p gains at fill f exactly when p is below it."""
    with flint.ctx.workprec(PRECISION_BITS):
        return _interval(_ball(fill).log() / _ball(fill / (2 - fill)).log())


def mean_exponent(values: dict[str, Pair], family: str, fill: Fraction) -> Interval:
    """d log eta_E / d log strength, averaged over the strengths g W to W that the perforation at fill f spans."""
    low, high = quotient(values[f"{family}/{fill}"][0], values[f"{family}/1"][0])
    require(high < 1, "a perforated sheet holds no less energy than the whole sheet")
    with flint.ctx.workprec(PRECISION_BITS):
        span = _ball(conductance_factor(fill)).log()
        return _interval(_ball(high).log() / span)[0], _interval(_ball(low).log() / span)[1]


def side_of_one(coarse: Interval, fine: Interval) -> bool:
    """Whether a gain exceeds 1, refused when an enclosure holds 1 or the two rules disagree."""
    require(not any(found[0] <= 1 <= found[1] for found in (coarse, fine)), "a gain enclosure holds 1")
    require((coarse[0] > 1) == (fine[0] > 1), "the two rules put a gain on different sides of 1")
    return fine[0] > 1


def carbon_pair_areal_mass() -> Interval:
    """Areal mass of two carbon-12 honeycomb sheets: two atoms a cell of area (3 sqrt(3)/2) d^2, d the bond length."""
    with flint.ctx.workprec(PRECISION_BITS):
        bond = _ball(Fraction(CARBON_BOND_M))
        cell = 3 * flint.arb(3).sqrt() / 2 * bond * bond
        atom = CARBON_12_DALTONS * _ball(Fraction(ATOMIC_MASS_CONSTANT))
        return _interval(ceb.PLATES * 2 * atom / cell)


def lattice_constant() -> Interval:
    """The in-plane lattice constant sqrt(3) d of the honeycomb lattice."""
    with flint.ctx.workprec(PRECISION_BITS):
        return _interval(flint.arb(3).sqrt() * _ball(Fraction(CARBON_BOND_M)))


def both(values: dict[int, dict[str, Pair]], name: str, index: int, digits: int = DIGITS) -> str:
    coarse, fine = (values[nodes][name][index] for nodes in RULES)
    return shared(coarse, fine, digits)


def both_derived(values: dict[int, dict[str, Pair]], derive: Callable[[dict[str, Pair]], Interval]) -> str:
    coarse, fine = (derive(values[nodes]) for nodes in RULES)
    return shared(coarse, fine)


def fraction_text(value: Fraction) -> str:
    return str(value)


ONE: Interval = (Fraction(1), Fraction(1))


def _ratio(top: str, bottom: str, index: int, values: dict[str, Pair]) -> Interval:
    return quotient(values[top][index], values[bottom][index])


def _over_law(name: str, index: int, scale: Fraction, law: Interval, values: dict[str, Pair]) -> Interval:
    return quotient(scaled(values[name][index], scale), law)


def _long_gap_over_law(law: Interval, values: dict[str, Pair]) -> Interval:
    low, high = values[f"plasma_ratio/{LONG_GAP}"][1]
    return quotient(scaled((1 - high, 1 - low), LONG_GAP), law)


def _inverse(name: str, values: dict[str, Pair]) -> Interval:
    return quotient(ONE, values[name][0])


def _family_gain(family: str, fill: Fraction, values: dict[str, Pair]) -> Interval:
    return gain(values, family, fill)


def _family_exponent(family: str, fill: Fraction, values: dict[str, Pair]) -> Interval:
    return mean_exponent(values, family, fill)


def sheet_family(values: dict[int, dict[str, Pair]], family: str) -> dict[str, Any]:
    """Factors of the whole sheet of one model, and per fill fraction the gain, its side of 1 and the exponent."""
    coarse, fine = (values[nodes] for nodes in RULES)
    return {
        "eta_E": both(values, f"{family}/1", 0),
        "eta_F": both(values, f"{family}/1", 1),
        "gains": {
            fraction_text(fill): both_derived(values, functools.partial(_family_gain, family, fill)) for fill in FILLS
        },
        "above_one": {
            fraction_text(fill): side_of_one(gain(coarse, family, fill), gain(fine, family, fill)) for fill in FILLS
        },
        "mean_exponent": {
            fraction_text(fill): both_derived(values, functools.partial(_family_exponent, family, fill))
            for fill in FILLS
        },
    }


def source_values() -> dict[str, str]:
    """The budget record's literature inputs beside the values of the opened pages."""
    derived_mass = carbon_pair_areal_mass()
    budget_mass = ceb.PLATES * Fraction(ceb.GRAPHENE_SHEET_AREAL_MASS)
    spacing, strength = Fraction(ceb.GRAPHITE_SPACING), Fraction(ceb.GRAPHENE_STRENGTH)
    sheet_strength = Fraction(GRAPHENE_BREAKING_STRENGTH_N_M) / spacing
    stress_gap = Fraction(json.loads(BUDGET_RECORD.read_text(encoding="utf-8"))[STRESS_GAP_KEY])
    lattice = lattice_constant()
    return {
        "pair_areal_mass_carbon_12_kg_m2": text(derived_mass),
        "pair_areal_mass_budget_kg_m2": ceb.round_significant(budget_mass, DIGITS),
        "pair_areal_mass_budget_over_carbon_12": text(quotient((budget_mass, budget_mass), derived_mass)),
        "graphite_spacing_budget_over_page": ceb.round_significant(spacing / Fraction(GRAPHITE_SPACING_PAGE_M), DIGITS),
        "breaking_strength_over_budget_spacing_Pa": ceb.round_significant(sheet_strength, DIGITS),
        "strength_budget_over_breaking_strength_per_spacing": ceb.round_significant(strength / sheet_strength, DIGITS),
        "strength_budget_over_abstract": ceb.round_significant(
            strength / Fraction(GRAPHENE_INTRINSIC_STRENGTH_PA), DIGITS
        ),
        "lattice_constant_m": text(lattice),
        "stress_gap_m": ceb.round_significant(stress_gap, DIGITS),
        "stress_gap_over_lattice_constant": text(quotient((stress_gap, stress_gap), lattice)),
        "stress_gap_over_graphite_spacing_page": ceb.round_significant(
            stress_gap / Fraction(GRAPHITE_SPACING_PAGE_M), DIGITS
        ),
    }


def inputs_block() -> dict[str, str]:
    return {
        "planck_h_J_s": PLANCK_H,
        "speed_of_light_m_s": SPEED_OF_LIGHT,
        "elementary_charge_C": ELEMENTARY_CHARGE,
        "fine_structure": FINE_STRUCTURE,
        "atomic_mass_constant_kg": ATOMIC_MASS_CONSTANT,
        "gold_plasma_eV": GOLD_PLASMA_EV,
        "gold_relaxation_eV": GOLD_RELAXATION_EV,
        "silicon_static_permittivity": SILICON_STATIC,
        "silicon_high_permittivity": SILICON_HIGH,
        "silicon_resonance_rad_s": SILICON_RESONANCE_RAD_S,
        "carbon_bond_m": CARBON_BOND_M,
        "graphite_spacing_page_m": GRAPHITE_SPACING_PAGE_M,
        "graphene_breaking_strength_N_m": GRAPHENE_BREAKING_STRENGTH_N_M,
        "graphene_intrinsic_strength_Pa": GRAPHENE_INTRINSIC_STRENGTH_PA,
    }


def rule_block() -> dict[str, Any]:
    return {
        "precision_bits": PRECISION_BITS,
        "nodes": list(RULES),
        "k_panels": len(K_EDGES) - 1,
        "s_panels": len(S_EDGES) - 1,
        "digits": DIGITS,
    }


def build_result() -> dict[str, Any]:
    specs = {**half_space_specs(), **sheet_specs()}
    values = compute(specs)
    fine = values[RULES[1]]
    check_half_space(fine, RULES[1])
    check_sheet(fine)
    check_gains(fine)

    rows = [
        {
            "plate": plate,
            "gap_nm": gap,
            "eta_E": both(values, f"{plate}/{gap}", 0),
            "eta_F": both(values, f"{plate}/{gap}", 1),
        }
        for plate in PLATES
        for gap in GAPS_NM
    ]
    measured = [
        {
            "plate": plate,
            "gap_nm": gap,
            "eta_E": both(values, f"{plate}/{gap}", 0),
            "eta_F": both(values, f"{plate}/{gap}", 1),
            "measured_eta_E": MEASURED_GOLD[gap][1],
            "measured_eta_F": MEASURED_GOLD[gap][0],
        }
        for plate in ("gold_plasma", "gold_drude")
        for gap in MEASURED_GOLD
    ]
    relaxation = [
        {
            "gap_nm": gap,
            "eta_E": both_derived(values, functools.partial(_ratio, f"gold_drude/{gap}", f"gold_plasma/{gap}", 0)),
            "eta_F": both_derived(values, functools.partial(_ratio, f"gold_drude/{gap}", f"gold_plasma/{gap}", 1)),
        }
        for gap in (*GAPS_NM, *COMPARISON_GAPS_NM)
    ]
    alpha = short_gap_coefficient(RULES[1])
    pi_low, pi_high = pi_interval()
    long_law = (Fraction(8, 3) / pi_high, Fraction(8, 3) / pi_low)
    controls = {
        "constant_permittivity": {name: both(values, f"constant/{name}", 0) for name in CONSTANT_PERMITTIVITIES},
        "short_gap_coefficient": shared(short_gap_coefficient(RULES[0]), alpha),
        "short_gap_force_over_law": {
            fraction_text(ratio): both_derived(
                values, functools.partial(_over_law, f"plasma_ratio/{ratio}", 1, 1 / ratio, alpha)
            )
            for ratio in SHORT_GAPS
        },
        "short_gap_energy_over_law": {
            fraction_text(ratio): both_derived(
                values,
                functools.partial(_over_law, f"plasma_ratio/{ratio}", 0, 1 / ratio, scaled(alpha, Fraction(3, 2))),
            )
            for ratio in SHORT_GAPS
        },
        "long_gap_deficit_over_law": both_derived(values, functools.partial(_long_gap_over_law, long_law)),
        "strong_sheet": both(values, "sheet/strong", 0),
    }
    result: dict[str, Any] = {
        "schema": "cataldo-plate-realism/1",
        "inputs": inputs_block(),
        "rule": rule_block(),
        "half_space": {
            "rows": rows,
            "gold_at_measured_gaps": measured,
            "gold_drude_over_plasma": relaxation,
            "silicon_static_limit": both(values, "constant/silicon_static", 0),
        },
        "controls": controls,
        "sheet": {
            "conductance_factor": {fraction_text(fill): fraction_text(conductance_factor(fill)) for fill in FILLS},
            "break_even_exponent": {fraction_text(fill): text(break_even_exponent(fill)) for fill in FILLS},
            "small_strength_law": {fraction_text(fill): text(small_strength_law(fill)) for fill in FILLS},
            "graphene": {
                **sheet_family(values, "graphene"),
                "ideal_over_sheet": both_derived(values, functools.partial(_inverse, "graphene/1")),
            },
            "plasma_sheet": {strength: sheet_family(values, f"plasma_sheet/{strength}") for strength in PLASMA_SHEETS},
        },
        "source_values": source_values(),
    }
    validate(result)
    return result


def _value(written: str) -> Fraction:
    return Fraction(written)


def validate_half_space(half: dict[str, Any]) -> None:
    rows = {(row["plate"], row["gap_nm"]): row for row in half["rows"]}
    require(set(rows) == {(plate, gap) for plate in PLATES for gap in GAPS_NM}, "a plate or a gap is missing")
    require(len(half["rows"]) == len(rows), "a plate and gap repeat")
    drude_gaps = [ratios["gap_nm"] for ratios in half["gold_drude_over_plasma"]]
    require(
        sorted(drude_gaps) == sorted((*GAPS_NM, *COMPARISON_GAPS_NM)),
        "a gap of the Drude-over-plasma ratios is missing or repeated",
    )
    measured = [(row["plate"], row["gap_nm"]) for row in half["gold_at_measured_gaps"]]
    expected = [(plate, gap) for plate in ("gold_plasma", "gold_drude") for gap in MEASURED_GOLD]
    require(sorted(measured) == sorted(expected), "a measured-data comparison row is missing or repeated")
    for row in half["gold_at_measured_gaps"]:
        require(
            (row["measured_eta_F"], row["measured_eta_E"]) == MEASURED_GOLD[row["gap_nm"]],
            f"{row['plate']} at {row['gap_nm']} nm: the measured-data factors are not those of table 20",
        )
    for (plate, gap), row in rows.items():
        require(
            0 < _value(row["eta_F"]) < _value(row["eta_E"]) < 1,
            f"{plate} at {gap} nm: the factors leave 0 < eta_F < eta_E < 1",
        )
    for plate in PLATES:
        for key in ("eta_E", "eta_F"):
            series = [_value(rows[plate, gap][key]) for gap in GAPS_NM]
            require(all(a < b for a, b in itertools.pairwise(series)), f"{plate}: {key} does not rise with the gap")
    for ratios in half["gold_drude_over_plasma"]:
        for key in ("eta_E", "eta_F"):
            require(
                Fraction(98, 100) < _value(ratios[key]) < 1,
                f"gold at {ratios['gap_nm']} nm: the Drude {key} leaves the 2 percent below the plasma value",
            )
    limit = _value(half["silicon_static_limit"])
    for gap in GAPS_NM:
        require(_value(rows["silicon", gap]["eta_E"]) < limit, f"silicon at {gap} nm exceeds its static limit")
    require(
        _value(rows["silicon", GAPS_NM[-1]]["eta_E"]) > Fraction(98, 100) * limit,
        "silicon at the widest gap leaves the 2 percent below its static limit",
    )
    for row in half["gold_at_measured_gaps"]:
        if row["gap_nm"] == "100":
            band = (Fraction(-45, 1000), Fraction(-20, 1000))
        elif row["plate"] == "gold_plasma":
            band = (Fraction(-5, 1000), Fraction(5, 1000))
        else:
            band = (Fraction(-20, 1000), Fraction(-10, 1000))
        for key in ("eta_E", "eta_F"):
            excess = _value(row[key]) - _value(row[f"measured_{key}"])
            require(
                band[0] < excess < band[1],
                f"{row['plate']} at {row['gap_nm']} nm: {key} minus the measured-data factor leaves its band",
            )


def implied_gain(exponent: str, fill: Fraction) -> Interval:
    """g^p/f for a written exponent p: the gain that exponent implies at fill fraction f."""
    with flint.ctx.workprec(PRECISION_BITS):
        return _interval((_ball(_value(exponent)) * _ball(conductance_factor(fill)).log()).exp() / _ball(fill))


def consistent(written_gain: str, exponent: str, fill: Fraction) -> bool:
    """Whether a written gain lies within 1e-3 of the gain its written exponent implies; the roundings move it 7e-4."""
    found = _value(written_gain)
    return near(implied_gain(exponent, fill), (found, found), found / 1000)


def validate_sheet(sheet: dict[str, Any]) -> None:
    graphene, plasma = sheet["graphene"], sheet["plasma_sheet"]
    require(plasma["1e-1"]["gains"]["9/10"] == "1.000e+00", "the break-even cell W = 0.1, f = 9/10 does not read 1.000")
    require(
        sheet["conductance_factor"] == {fraction_text(fill): fraction_text(conductance_factor(fill)) for fill in FILLS},
        "a conductance factor is not f/(2 - f)",
    )
    require(
        sheet["break_even_exponent"] == {fraction_text(fill): text(break_even_exponent(fill)) for fill in FILLS},
        "a break-even exponent is not log f / log(f/(2 - f))",
    )
    require(
        sheet["small_strength_law"] == {fraction_text(fill): text(small_strength_law(fill)) for fill in FILLS},
        "a small-strength law is not 1/sqrt(f (2 - f))",
    )
    require(graphene["eta_E"] == graphene["eta_F"], "graphene: the constant conductance gives two different factors")
    require(
        abs(_value(graphene["ideal_over_sheet"]) * _value(graphene["eta_E"]) - 1) < Fraction(1, 1000),
        "graphene: ideal over sheet is not the inverse of eta_E",
    )
    weak = plasma["1e-3"]
    require(
        abs(_value(weak["eta_F"]) / _value(weak["eta_E"]) - WEAK_SHEET_RATIO) < Fraction(1, 1000),
        "weak plasma sheet: eta_F/eta_E misses 5/6",
    )
    for fill in FILLS:
        key = fraction_text(fill)
        linear = 1 / (2 - fill)
        require(
            linear < _value(graphene["gains"][key]) < min(Fraction(1), linear * Fraction(101, 100)),
            f"graphene at fill {key}: the gain leaves the 1 percent above 1/(2 - f) or reaches 1",
        )
        require(not graphene["above_one"][key], f"graphene at fill {key}: the gain is marked above 1")
        require(
            Fraction(99, 100) < _value(graphene["mean_exponent"][key]) < 1,
            f"graphene at fill {key}: the exponent leaves (0.99, 1)",
        )
        require(
            consistent(graphene["gains"][key], graphene["mean_exponent"][key], fill),
            f"graphene at fill {key}: the gain is not g^p / f",
        )
    break_even = []
    for strength in PLASMA_SHEETS:
        family = plasma[strength]
        for fill in FILLS:
            key = fraction_text(fill)
            found, exponent = _value(family["gains"][key]), _value(family["mean_exponent"][key])
            require(
                Fraction(9999, 10000) < found < Fraction(35, 10),
                f"plasma sheet {strength} at fill {key}: the gain leaves (0.9999, 3.5)",
            )
            require(
                Fraction(15, 100) < exponent < Fraction(54, 100),
                f"plasma sheet {strength} at fill {key}: the exponent leaves (0.15, 0.54)",
            )
            require(
                family["mean_exponent"][key] != sheet["break_even_exponent"][key],
                f"plasma sheet {strength} at fill {key}: the exponent ties the break-even exponent at four digits",
            )
            require(
                family["above_one"][key] == (exponent < _value(sheet["break_even_exponent"][key])),
                f"plasma sheet {strength} at fill {key}: the side of 1 disagrees with the break-even exponent",
            )
            require(
                consistent(family["gains"][key], family["mean_exponent"][key], fill),
                f"plasma sheet {strength} at fill {key}: the gain is not g^p / f",
            )
            if not family["above_one"][key]:
                break_even.append((strength, key))
    require(break_even == [("1e-1", "9/10")], "the cells at or below 1 are not the one cell W = 0.1, f = 9/10")
    half = Fraction(1, 2)
    for fill in FILLS:
        key = fraction_text(fill)
        exponents = {strength: _value(plasma[strength]["mean_exponent"][key]) for strength in PLASMA_SHEETS}
        require(abs(exponents["1e-3"] - half) < Fraction(1, 1000), f"fill {key}: the exponent at W = 0.001 is not 1/2")
        require(
            exponents["1e-2"] > half and exponents["1e-1"] > half,
            f"fill {key}: the exponent at W = 0.01 or 0.1 is not above 1/2",
        )
        require(
            (exponents["1"] > half) == (fill != FILLS[0]),
            f"fill {key}: the exponent at W = 1 is on the wrong side of 1/2",
        )
        require(
            Fraction(15, 100) < exponents["10"] < Fraction(4, 10),
            f"fill {key}: the exponent at W = 10 leaves (0.15, 0.4)",
        )
    gains = {
        (strength, fraction_text(fill)): _value(plasma[strength]["gains"][fraction_text(fill)])
        for strength in PLASMA_SHEETS
        for fill in FILLS
    }
    require(max(gains, key=lambda cell: gains[cell]) == ("10", "1/10"), "the largest gain is not at W = 10, f = 1/10")
    for fill in FILLS:
        key = fraction_text(fill)
        series = [gains[strength, key] for strength in PLASMA_SHEETS]
        require(
            series[2] < series[0] < series[4],
            f"fill {key}: the gain at W = 0.1 is not below the one at W = 0.001, or the one at W = 10 not above it",
        )
        law = _value(sheet["small_strength_law"][key])
        require(abs(series[0] - law) < law / 1000, f"fill {key}: the gain at W = 0.001 misses 1/sqrt(f (2 - f))")


def validate_sources(source: dict[str, str]) -> None:
    require(
        abs(_value(source["pair_areal_mass_budget_over_carbon_12"]) - 1) < Fraction(1, 100),
        "the budget areal mass leaves 1 percent of the carbon-12 honeycomb value",
    )
    for key in ("graphite_spacing_budget_over_page", "strength_budget_over_breaking_strength_per_spacing"):
        require(abs(_value(source[key]) - 1) < Fraction(5, 100), f"{key} leaves 5 percent of 1")
    require(_value(source["strength_budget_over_abstract"]) == 1, "the budget strength is not Lee et al.'s 130 GPa")
    require(
        _value(source["stress_gap_over_graphite_spacing_page"])
        < 1
        < _value(source["stress_gap_over_lattice_constant"]),
        "the stress-matched gap leaves the interval from the lattice constant to the graphite spacing",
    )


def validate_controls(controls: dict[str, Any]) -> None:
    constant = controls["constant_permittivity"]
    require(
        set(constant) == set(CONSTANT_PERMITTIVITIES)
        and all(
            ceb.round_significant(_value(constant[name]), 3) == ratio for name, ratio in CONSTANT_PERMITTIVITIES.items()
        ),
        "a constant-permittivity control misses its retained ratio",
    )
    require(controls["short_gap_coefficient"] == SHORT_GAP_COEFFICIENT, "the short-gap coefficient is not 1.193")
    for key in ("short_gap_force_over_law", "short_gap_energy_over_law"):
        require(set(controls[key]) == {fraction_text(ratio) for ratio in SHORT_GAPS}, f"{key}: a gap ratio is missing")
        found = [_value(controls[key][fraction_text(ratio)]) for ratio in SHORT_GAPS]
        require(
            found[0] <= found[1] and abs(found[1] - 1) < Fraction(1, 100),
            f"{key}: the short-gap law is not approached from below within 1 percent",
        )
    require(
        abs(_value(controls["long_gap_deficit_over_law"]) - 1) < Fraction(1, 100),
        "the long-gap deficit leaves 1 percent of its law",
    )
    require(
        Fraction(9999, 10000) < _value(controls["strong_sheet"]) <= 1, "the strong-sheet control leaves (0.9999, 1]"
    )


def validate(result: dict[str, Any]) -> None:
    """The README's statements about the record, on its strings, integers and booleans, and its declared blocks."""
    require(result["schema"] == "cataldo-plate-realism/1", "the schema is not cataldo-plate-realism/1")
    require(result["inputs"] == inputs_block(), "the inputs block differs from the declared inputs")
    require(result["rule"] == rule_block(), "the rule block differs from the declared rule")
    validate_controls(result["controls"])
    validate_half_space(result["half_space"])
    validate_sheet(result["sheet"])
    validate_sources(result["source_values"])


def refused(action: Callable[[], Any], defect: str) -> None:
    """Require that an action stops on the named defect."""
    try:
        action()
    except RuntimeError as error:
        require(defect in str(error), f"refused for another reason: {error}")
        return
    raise RuntimeError(f"accepted: {defect}")


def run_self_test() -> None:
    """Each control passes on the record's models and refuses its mutant, the pair under one rule.

    The perfect-mirror pairs run under the fine rule, whose error alone meets the tolerance of 1e-20; every other
    pair runs under the coarse rule.
    """
    coarse, fine = RULES

    def subset(specs: dict[str, Spec], names: Sequence[str]) -> dict[str, Spec]:
        return {name: spec for name, spec in specs.items() if any(name.startswith(prefix) for prefix in names)}

    def found(specs: dict[str, Spec], names: Sequence[str], nodes: int = coarse) -> dict[str, Pair]:
        return evaluate_all(subset(specs, names), nodes)

    constant = ("constant/6.3", "constant/7.1")
    short = tuple(f"plasma_ratio/{ratio}" for ratio in SHORT_GAPS)
    _perfect(found(half_space_specs(), ("perfect",), fine))
    good_half = found(half_space_specs(), (*constant, *short))
    check_constant(good_half, coarse)
    check_short_gap(good_half, coarse)
    weak = "plasma_sheet/1e-3/1"
    good_sheet = found(sheet_specs(), ("sheet/strong", "graphene/", weak))
    check_sheet(good_sheet)
    check_gains(good_sheet, families=("graphene",))

    refused(lambda: _perfect(found(half_space_specs("no_te"), ("perfect",), fine)), "perfect mirrors")
    refused(lambda: check_constant(found(half_space_specs("no_te"), constant), coarse), "misses the polylogarithm form")
    refused(lambda: _perfect(found(half_space_specs("energy_weight"), ("perfect",), fine)), "perfect mirrors")
    refused(
        lambda: check_constant(found(half_space_specs("wrong_tm"), constant), coarse),
        "misses the polylogarithm form",
    )
    refused(lambda: found(half_space_specs("real_frequency"), short[-1:]), "a factor is not finite")
    refused(
        lambda: check_short_gap(found(half_space_specs("energy_from_force"), short), coarse),
        "eta_E misses (3/2) alpha",
    )
    refused(lambda: check_sheet(found(sheet_specs("tm_inverted"), ("sheet/strong", "graphene/1", weak))), "0.00538")
    refused(
        lambda: check_sheet(found(sheet_specs("conductance_without_s"), ("sheet/strong", "graphene/1", weak))), "5/6"
    )
    patches = found(sheet_specs("fill_for_conductance"), ("graphene/",))
    require(
        all(gain(patches, "graphene", fill)[0] > Fraction(99, 100) for fill in FILLS),
        "a sheet that conducts as its fill fraction does not keep its energy per mass within 1 percent",
    )
    refused(lambda: check_gains(patches, families=("graphene",)), "the gain leaves the 2 percent above 1/(2 - f)")


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_plate_realism self-test: PASS")
        return 0
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        return 0
    if args.check is not None:
        require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
        print(f"cataldo_plate_realism check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
