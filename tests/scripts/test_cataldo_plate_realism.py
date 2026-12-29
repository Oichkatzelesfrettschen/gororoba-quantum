"""Contracts for scripts/cataldo_plate_realism.py: the amplitudes, the rules, the exact algebra and each refusal.

The replay of the 66 double integrals is the record check of tests/test_cli_record_checks.py; these tests run one
double integral under the coarse rule, an independent float integrator that shares no code with the script, and
otherwise read the retained record.
"""

from __future__ import annotations

import copy
import functools
import json
import math
from fractions import Fraction
from typing import Any

import cataldo_plate_realism as cpr
import flint
import pytest
import scipy.constants as sc

import parallel

RECORD = "docs/evidence/cataldo-plate-realism/factors.json"


def retained() -> dict[str, Any]:
    record: dict[str, Any] = json.loads((cpr.ROOT / RECORD).read_text(encoding="utf-8"))
    return record


def mid(interval: cpr.Interval) -> float:
    return float((interval[0] + interval[1]) / 2)


def test_declared_constants_equal_the_codata_table() -> None:
    declared = {
        cpr.PLANCK_H: sc.h,
        cpr.SPEED_OF_LIGHT: sc.c,
        cpr.ELEMENTARY_CHARGE: sc.e,
        cpr.FINE_STRUCTURE: sc.fine_structure,
        cpr.ATOMIC_MASS_CONSTANT: sc.physical_constants["atomic mass constant"][0],
    }
    for written, value in declared.items():
        if float(written) != value:
            raise AssertionError(f"{written} against {value!r}")


def test_gold_plasma_wavelength_is_the_one_of_nine_electronvolts() -> None:
    ratio = cpr.gap_over_wavelength("100", cpr.GOLD_PLASMA_EV)
    wavelength_nm = 100 / float(ratio)
    if not math.isclose(wavelength_nm, sc.h * sc.c / (9.0 * sc.e) * 1e9, rel_tol=1e-12):
        raise AssertionError(f"plasma wavelength {wavelength_nm} nm")
    if not 137.7 < wavelength_nm < 137.8:
        raise AssertionError(f"plasma wavelength {wavelength_nm} nm leaves (137.7, 137.8)")
    if cpr.gap_times_frequency("300", cpr.SILICON_RESONANCE_RAD_S) != Fraction(66 * 10**14 * 300, 299792458 * 10**9):
        raise AssertionError("omega_0 a / c of silicon at 300 nm moved")


def test_record_holds_no_float_and_passes_validate() -> None:
    def floats(value: Any) -> bool:
        if isinstance(value, dict):
            return any(floats(item) for item in value.values())
        if isinstance(value, list):
            return any(floats(item) for item in value)
        return isinstance(value, float)

    record = retained()
    if floats(record):
        raise AssertionError("the record holds a float")
    cpr.validate(record)
    if record["rule"] != {"precision_bits": 128, "nodes": [12, 16], "k_panels": 37, "s_panels": 21, "digits": 4}:
        raise AssertionError("the rule of the record moved")


def test_strings_of_the_record() -> None:
    record = retained()
    rows = {(row["plate"], row["gap_nm"]): (row["eta_E"], row["eta_F"]) for row in record["half_space"]["rows"]}
    expected = {
        ("gold_plasma", "10"): ("1.099e-01", "7.918e-02"),
        ("gold_drude", "10"): ("1.093e-01", "7.886e-02"),
        ("silicon", "10"): ("1.128e-01", "8.701e-02"),
        ("gold_plasma", "300"): ("7.702e-01", "7.104e-01"),
        ("silicon", "300"): ("3.011e-01", "2.990e-01"),
    }
    for key, strings in expected.items():
        if rows[key] != strings:
            raise AssertionError(f"{key}: {rows[key]} against {strings}")
    sheet = record["sheet"]
    if sheet["graphene"]["eta_E"] != "5.383e-03" or sheet["graphene"]["gains"]["1/2"] != "6.700e-01":
        raise AssertionError("a graphene string moved")
    if sheet["plasma_sheet"]["10"]["gains"]["1/10"] != "3.452e+00":
        raise AssertionError("the largest plasma-sheet gain moved")
    cell = sheet["plasma_sheet"]["1e-1"]
    if (cell["gains"]["9/10"], cell["above_one"]["9/10"], cell["mean_exponent"]["9/10"]) != (
        "1.000e+00",
        False,
        "5.251e-01",
    ):
        raise AssertionError("the break-even cell moved")


def test_perfect_mirrors_give_one_under_the_coarse_rule() -> None:
    energy, force = cpr.evaluate((("perfect", (), ""), cpr.RULES[0]))
    for factor in (energy, force):
        if abs(mid(factor) - 1) > 1e-12 or factor[1] - factor[0] > Fraction(1, 10**30):
            raise AssertionError(f"perfect mirrors give {mid(factor)}")


def test_one_variable_forms() -> None:
    for name, digits in (("6.3", "2.04e-01"), ("7.1", "2.23e-01")):
        if cpr.text(cpr.polylog_form(Fraction(name), cpr.RULES[0]), 3) != digits:
            raise AssertionError(f"the polylogarithm form at {name} moved")
    if cpr.text(cpr.short_gap_coefficient(cpr.RULES[0])) != cpr.SHORT_GAP_COEFFICIENT:
        raise AssertionError("the short-gap coefficient moved")
    # The same integral through SciPy's adaptive rule, an implementation that shares no code with the panels.
    from scipy.integrate import quad

    def integrand(k: float) -> float:
        return float(k * k * math.exp(-0.75 * k) * (math.sinh(k / 2) ** -0.5 - math.cosh(k / 2) ** -0.5))

    alpha = 30 / math.pi**2 * (quad(integrand, 0, 1, limit=200)[0] + quad(integrand, 1, 200, limit=200)[0])
    if not math.isclose(alpha, mid(cpr.short_gap_coefficient(cpr.RULES[0])), rel_tol=1e-8):
        raise AssertionError(f"alpha {alpha}")


def test_sheet_and_half_space_amplitudes_at_one_point() -> None:
    with flint.ctx.workprec(cpr.PRECISION_BITS):
        k, s = flint.arb(2), flint.arb(1) / 4
        te2, tm2 = cpr._amplitudes(("sheet", (Fraction(1, 2),), ""))(k, s)
        # r_TE = -S s/(1 + S s) = -1/9 and r_TM = S/(S + s) = 2/3 at S = 1/2, s = 1/4.
        if not (te2 - flint.arb(1) / 81).contains(0) or not (tm2 - flint.arb(4) / 9).contains(0):
            raise AssertionError("a sheet amplitude moved")
        te2, tm2 = cpr._amplitudes(("sheet_plasma", (Fraction(1),), ""))(k, s)
        # S = W/Omega = 2 at W = 1, K = 2, s = 1/4: r_TE = -1/3, r_TM = 8/9.
        if not (te2 - flint.arb(1) / 9).contains(0) or not (tm2 - flint.arb(64) / 81).contains(0):
            raise AssertionError("a plasma-sheet amplitude moved")
        te2, tm2 = cpr._amplitudes(("constant", (Fraction(13),), ""))(k, flint.arb(1) / 2)
        # eps = 13 at s = 1/2: sqrt(1 + 12/4) = 2, r_TE = -1/3, r_TM = 11/15; both channels differ and s enters squared.
        if not (te2 - flint.arb(1) / 9).contains(0) or not (tm2 - flint.arb(121) / 225).contains(0):
            raise AssertionError("a half-space amplitude moved")
        if max(te2.rad(), tm2.rad()) > 1e-30:
            raise AssertionError("a half-space amplitude enclosure is wide")


def test_coated_disk_conductance_and_exponents() -> None:
    if [cpr.conductance_factor(fill) for fill in cpr.FILLS] != [
        Fraction(9, 11),
        Fraction(7, 13),
        Fraction(1, 3),
        Fraction(3, 17),
        Fraction(1, 19),
    ]:
        raise AssertionError("the coated-disk conductance moved")
    if cpr.conductance_factor(Fraction(1, 2), "fill_for_conductance") != Fraction(1, 2):
        raise AssertionError("the mutant conductance moved")
    for fill in cpr.FILLS:
        even = mid(cpr.break_even_exponent(fill))
        factor = float(cpr.conductance_factor(fill))
        # A sheet whose energy is strength^p gains factor^p / fill, which is 1 at the break-even exponent.
        if not math.isclose(factor**even / float(fill), 1.0, rel_tol=1e-12) or not 0.5 < even < 1:
            raise AssertionError(f"break-even exponent at fill {fill}: {even}")
        if not math.isclose(mid(cpr.small_strength_law(fill)), factor**0.5 / float(fill), rel_tol=1e-12):
            raise AssertionError(f"small-strength law at fill {fill}")


def test_enclosure_helpers_refuse() -> None:
    whole = (Fraction(12344, 10000), Fraction(12346, 10000))
    with pytest.raises(RuntimeError, match="straddles a rounding end"):
        cpr.text((Fraction(123449, 100000), Fraction(123451, 100000)))
    if cpr.text(whole, 3) != "1.23e+00":
        raise AssertionError("a rounding moved")
    with pytest.raises(RuntimeError, match="different digits"):
        cpr.shared((Fraction(1234, 1000), Fraction(1234, 1000)), (Fraction(1236, 1000), Fraction(1236, 1000)))
    with pytest.raises(RuntimeError, match="beyond one part in 1e10"):
        cpr.shared((Fraction(12340, 10000), Fraction(12340, 10000)), (Fraction(12341, 10000), Fraction(12341, 10000)))
    with pytest.raises(RuntimeError, match="holds 1"):
        cpr.side_of_one((Fraction(99, 100), Fraction(101, 100)), (Fraction(99, 100), Fraction(995, 1000)))
    with pytest.raises(RuntimeError, match="different sides"):
        cpr.side_of_one((Fraction(99, 100), Fraction(995, 1000)), (Fraction(1001, 1000), Fraction(1002, 1000)))
    if cpr.side_of_one((Fraction(98, 100), Fraction(99, 100)), (Fraction(98, 100), Fraction(99, 100))):
        raise AssertionError("a gain below 1 reads above 1")


@pytest.mark.parametrize(
    ("path", "value", "message"),
    [
        (("half_space", "rows", 0, "eta_E"), "1.100e+00", "0 < eta_F < eta_E < 1"),
        (("half_space", "rows", 3, "eta_F"), "4.000e-01", "does not rise with the gap"),
        (("half_space", "gold_drude_over_plasma", 0, "eta_E"), "1.001e+00", "2 percent below the plasma value"),
        (("half_space", "silicon_static_limit"), "2.900e-01", "exceeds its static limit"),
        (("half_space", "gold_at_measured_gaps", 0, "eta_F"), "4.900e-01", "leaves its band"),
        (("sheet", "graphene", "gains", "1/2"), "1.100e+00", "reaches 1"),
        (("sheet", "graphene", "above_one", "1/2"), True, "marked above 1"),
        (("sheet", "plasma_sheet", "1e-1", "above_one", "9/10"), True, "disagrees with the break-even exponent"),
        (("sheet", "plasma_sheet", "1", "gains", "1/10"), "1.200e+01", "leaves (0.9999, 3.5)"),
        (("sheet", "small_strength_law", "1/2"), "1.300e+00", "small-strength law is not"),
        (("source_values", "pair_areal_mass_budget_over_carbon_12"), "1.020e+00", "leaves 1 percent"),
        (("source_values", "graphite_spacing_budget_over_page"), "9.400e-01", "leaves 5 percent"),
        (("source_values", "stress_gap_over_lattice_constant"), "9.000e-01", "leaves the interval"),
        (("half_space", "gold_drude_over_plasma"), [], "Drude-over-plasma ratios"),
        (("half_space", "gold_at_measured_gaps"), [], "measured-data comparison row"),
        (("controls", "short_gap_coefficient"), "1.200e+00", "short-gap coefficient"),
        (("controls", "strong_sheet"), "9.000e-01", "strong-sheet control"),
        (("sheet", "graphene", "ideal_over_sheet"), "1.000e+02", "ideal over sheet"),
        (("sheet", "plasma_sheet", "1e-1", "gains", "9/10"), "1.010e+00", "does not read 1.000"),
        (("sheet", "plasma_sheet", "1e-1", "mean_exponent", "9/10"), "5.250e-01", "ties the break-even exponent"),
        (("sheet", "plasma_sheet", "10", "gains", "1/2"), "2.000e+00", "is not g^p / f"),
        (("sheet", "plasma_sheet", "1e-3", "eta_F"), "1.000e-02", "misses 5/6"),
        (("rule", "digits"), 5, "rule block"),
        (("inputs", "gold_plasma_eV"), "9.1", "inputs block"),
    ],
)
def test_validate_refuses_a_moved_value(path: tuple[Any, ...], value: Any, message: str) -> None:
    record = copy.deepcopy(retained())
    target = record
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    with pytest.raises(RuntimeError) as raised:
        cpr.validate(record)
    if message not in str(raised.value):
        raise AssertionError(f"refused for another reason: {raised.value}")


def test_source_values_follow_from_the_opened_pages() -> None:
    source = cpr.source_values()
    if source != retained()["source_values"]:
        raise AssertionError("the source values moved")
    bond = float(cpr.CARBON_BOND_M)
    pair = 2 * 2 * 12 * sc.physical_constants["atomic mass constant"][0] / (1.5 * math.sqrt(3) * bond**2)
    if not math.isclose(pair, float(source["pair_areal_mass_carbon_12_kg_m2"]), rel_tol=1e-3):
        raise AssertionError(f"pair areal mass {pair}")
    if not math.isclose(42 / 3.35e-10, float(source["breaking_strength_over_budget_spacing_Pa"]), rel_tol=1e-3):
        raise AssertionError("the sheet strength over the spacing moved")


def _float_factors(te: Any, tm: Any, grid: dict[str, Any]) -> tuple[Any, Any]:
    """eta_E and eta_F per polarization on one float grid, from r_TE and r_TM on that grid."""
    import numpy as np

    z = np.stack(np.broadcast_arrays(te**2 * grid["decay"], tm**2 * grid["decay"]))
    energy = np.sum(-180 / np.pi**4 * grid["measure"] * grid["k"] ** 2 * np.log1p(-z), axis=(1, 2))
    force = np.sum(120 / np.pi**4 * grid["measure"] * grid["k"] ** 3 * z / (1 - z), axis=(1, 2))
    return energy, force


def _float_sheet(strength: Any, grid: dict[str, Any]) -> tuple[Any, Any]:
    s = grid["s"]
    return _float_factors(strength * s / (1 + strength * s), strength / (strength + s), grid)


@functools.cache
def _float_grid(order: int) -> dict[str, Any]:
    """One global Gauss-Legendre order in K = t^2/(1 - t) and s = u^3, floats throughout."""
    import numpy as np
    from scipy.special import roots_legendre

    nodes, weights = roots_legendre(order)
    t = (nodes[:, None] + 1) / 2
    u = t.T
    k, s = t**2 / (1 - t), u**3
    return {
        "k": k,
        "s": s,
        "decay": np.exp(-2 * k),
        "measure": np.outer(weights, weights) * t * (2 - t) * 3 * u**2 / (4 * (1 - t) ** 2),
    }


def _float_half_space(item: tuple[int, str, str]) -> tuple[float, float]:
    """eta_E and eta_F of one plate model at one gap on the grid of one order."""
    import numpy as np

    order, plate, gap = item
    grid = _float_grid(order)
    omega = grid["k"] * grid["s"]
    a = float(gap)
    photon = 197.3269804 * omega / a  # hbar c = 197.3269804 eV nm
    if plate == "silicon":
        eps = 1.035 + (11.87 - 1.035) / (1 + (omega * 299792458e9 / (6.6e15 * a)) ** 2)
    else:
        gamma = 0.035 if plate == "gold_drude" else 0.0
        eps = 1 + 81 / (photon * (photon + gamma))
    root = np.sqrt(1 + (eps - 1) * grid["s"] ** 2)
    energy, force = _float_factors((1 - root) / (1 + root), (eps - root) / (eps + root), grid)
    return float(energy.sum()), float(force.sum())


def _float_sheets(order: int) -> dict[str, Any]:
    """The plasma-sheet slopes and break-even gain, the graphene factors and the oscillator ratio of one order."""
    import numpy as np

    grid = _float_grid(order)
    k, s = grid["k"], grid["s"]
    whole, perforated = (_float_factors(w / (k + w), w / (k * s**2 + w), grid)[0] for w in (0.1, 0.1 * 9 / 11))
    omega = k * s
    weak = [_float_sheet(strength * omega / (1 + omega**2), grid)[0].sum() for strength in (1e-3, 5e-4)]
    return {
        "slopes": np.log(perforated / whole) / math.log(9 / 11),
        "gain": perforated.sum() / (0.9 * whole.sum()),
        "graphene": [value.sum() for value in _float_sheet(math.pi * 7.2973525643e-3 / 2, grid)],
        "oscillator": weak[0] / weak[1],
    }


@pytest.mark.audit
def test_independent_float_integrator_reproduces_the_record(forced_pool: Any) -> None:
    """NumPy floats on global rules in other coordinates, sharing no code with the script.

    Every half-space string, the graphene factor and the side of 1 of the break-even cell must follow; at W = 0.1
    against 9W/11 the TM slope lies below 1/2 and the TE slope between 1.5 and 2, and a weak oscillator sheet
    S = lambda Omega/(1 + Omega^2) has slope near 2.
    """
    record = retained()
    strings = {
        (row["plate"], row["gap_nm"]): (row["eta_E"], row["eta_F"])
        for row in record["half_space"]["rows"] + record["half_space"]["gold_at_measured_gaps"]
    }
    orders = (192, 384)
    items = [(order, plate, gap) for order in orders for plate, gap in strings]
    values = dict(zip(items, parallel.ordered_map(_float_half_space, items), strict=True))
    if forced_pool.maps != [("function", len(items))] or forced_pool.pools != [2]:
        raise AssertionError(f"the half-space cases ran {forced_pool.maps} on pools {forced_pool.pools}")
    coarse, fine = ({**_float_sheets(order), **{key: values[order, *key] for key in strings}} for order in orders)
    for key, written in strings.items():
        got = tuple(f"{value:.3e}" for value in fine[key])
        if got != written:
            raise AssertionError(f"{key}: {got} against the record's {written}")
        if any(abs(x - y) > 1e-9 * abs(y) for x, y in zip(coarse[key], fine[key], strict=True)):
            raise AssertionError(f"{key}: the two orders disagree")
    if [f"{value:.3e}" for value in fine["graphene"]] != [record["sheet"]["graphene"]["eta_E"]] * 2:
        raise AssertionError(f"graphene {fine['graphene']}")
    for out in (coarse, fine):
        if not 0.99999 < out["gain"] < 1:
            raise AssertionError(f"the break-even gain {out['gain']} leaves (0.99999, 1)")
        te_slope, tm_slope = out["slopes"]
        if not (tm_slope < 0.5 and 1.5 < te_slope < 2):
            raise AssertionError(f"polarization slopes {out['slopes']}")
        if not 3.9 < out["oscillator"] < 4:
            raise AssertionError(f"oscillator energy ratio {out['oscillator']}")


def test_permittivities_at_their_own_frequencies() -> None:
    """Drude gold at Omega = gamma a / c and silicon at omega_0 a / c, each frequency formed apart from plate_spec."""
    with flint.ctx.workprec(cpr.PRECISION_BITS):
        hbar_c = flint.arb("6.62607015e-34") * flint.arb("299792458") / (2 * flint.arb.pi())
        electron_volt = flint.arb("1.602176634e-19")
        gap = flint.arb("100e-9")
        drude = cpr._permittivity(*cpr.plate_spec("gold_drude", "100"))
        rate = gap * flint.arb("0.035") * electron_volt / hbar_c
        expected = 1 + (flint.arb(9) / flint.arb("0.035")) ** 2 / 2
        if not ((drude(rate) - expected) / expected).abs_upper() < 1e-30:
            raise AssertionError(f"Drude permittivity {drude(rate)} against {expected}")
        silicon = cpr._permittivity(*cpr.plate_spec("silicon", "300"))
        resonance = flint.arb("6.6e15") * flint.arb("300e-9") / flint.arb("299792458")
        expected = flint.arb("1.035") + (flint.arb("11.87") - flint.arb("1.035")) / 2
        if not ((silicon(resonance) - expected) / expected).abs_upper() < 1e-30:
            raise AssertionError(f"silicon permittivity {silicon(resonance)} against {expected}")
