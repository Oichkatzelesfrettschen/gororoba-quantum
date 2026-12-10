"""Exotic-source bounds for Casimir-like wormholes: helium, species counts, Planck and femtometer throats, transmission.

Companion of scripts/cataldo_wormhole_bounds.py and scripts/cataldo_wormhole_ledger.py (Cataldo, arXiv:2611.20168v1;
Garattini, arXiv:1907.03623v1). Prediction record: docs/evidence/cataldo-exotic-sources/prediction.md, committed
before this script existed. Sections:

- helium: the null energy condition rho c^2 + p of liquid 4He and 3He at their most negative (cavitation) pressures,
  the thermodynamic Casimir pressure of a 4He film near the lambda point, and the phonon Casimir scale, each against
  the negative energy density the omega = 3 throat needs;
- species: the Garattini count Lambda(r0) read as a number of light species, the species cutoff length
  sqrt(N) l_P (Dvali, arXiv:0706.2050; Dvali and Redi, arXiv:0710.4344), and the cap a collider black-hole search
  sets on N when the species cutoff produces black holes as in large-extra-dimension models;
- throats: Lambda, |rho(r0)|, the conditional Ford-Roman ratios (imported), the ratio of a resolving quantum hbar c/r0
  to the throat energy scales, the probe energy against the LHC, and the Bekenstein-Hawking count of the throat area,
  at the Garattini, femtometer and Cataldo radii;
- mmp: the Maldacena-Milekhin-Popov throat (arXiv:1807.04726, Eqs. 2.3 and 5.31) at the femtometer radius and at
  the electroweak length its Standard-Model embedding requires the throat to lie well below (Sec. 8, p. 25);
- other_mechanisms: the QCD vacuum (rho + p = 0) and a squeezed-mode scale at the femtometer;
- transmission: the transmission probability of a massless scalar s-wave and an electromagnetic l = 1 wave through
  the omega = 1 throat (Phi = 0, b = r0^2/r, the Ellis metric, r(l)^2 = l^2 + r0^2).

Measured and documented inputs:
- cavitation pressure intervals at low temperature, -10.4 < P_cav < -8.0 bar in 4He and -3.0 < P_cav < -2.4 bar in
  3He, and the calculated spinodal limits -9.5 and -3.1 bar (Caupin and Balibar, Phys. Rev. B 64, 064507 (2001),
  arXiv:cond-mat/0109349v1, abstract), with the spinodal limits as corrected in its appendix (p. 10), -3.1534 and
  -9.6435 bar;
- the thermodynamic Casimir force per area of a film, F/A = k_B T theta/L^3 (Hasenbusch, arXiv:0905.2096v1, Eqs. 3
  and 13), and the minimum of its scaling function, theta_min = -1.31(3) (Eq. 19, Monte Carlo of the 3D XY
  universality class);
- CMS excludes semiclassical black holes with minimum masses up to 10.1 TeV in large-extra-dimension benchmarks
  (JHEP 11 (2018) 042, arXiv:1805.06013v2, abstract); the species cap below is illustrative, conditional on a species
  cutoff at or above that energy, since the limit bounds a minimum black-hole mass in those benchmarks, not a cutoff;
- reference values used for scale only, not page-checked here: liquid densities 145 kg/m^3 (4He) and 81 kg/m^3 (3He),
  the lambda temperature 2.1768 K, the 4He first-sound speed 238 m/s, nuclear saturation density 0.16 fm^-3 and the
  13.6 TeV LHC collision energy, and the bag constants (145 MeV)^4 and (200 MeV)^4 of the QCD vacuum. Every helium
  verdict also holds for any density above the threshold the record
  states, so no verdict rests on these values.

Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from scipy import constants as sc
from scipy import integrate, special

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_wormhole_bounds as cwb  # noqa: E402

from parallel import ordered_map  # noqa: E402

C: float = cwb.C
G: float = cwb.G
HBAR: float = cwb.HBAR
K_B: float = float(sc.k)
L_P: float = cwb.PLANCK_LENGTH_M
GEV_J: float = float(sc.giga * sc.electron_volt)
BAR_PA: float = float(sc.bar)
OMEGA: float = 3.0

HE4_CAVITATION_PA: tuple[float, float] = (-10.4 * BAR_PA, -8.0 * BAR_PA)
HE3_CAVITATION_PA: tuple[float, float] = (-3.0 * BAR_PA, -2.4 * BAR_PA)
HE4_SPINODAL_PA: float = -9.6435 * BAR_PA
HE3_SPINODAL_PA: float = -3.1534 * BAR_PA
THETA_MIN: float = -1.31
REF_HE4_DENSITY: float = 145.0
REF_HE3_DENSITY: float = 81.0
REF_T_LAMBDA_K: float = 2.1768
REF_HE4_SOUND_M_S: float = 238.0
REF_NUCLEAR_DENSITY_M3: float = 0.16e45
REF_LHC_GEV: float = 13.6e3
REF_BAG_MEV: tuple[float, ...] = (145.0, 200.0)
SQUEEZE_WAVELENGTH_M: float = 1.0e-15
CMS_BH_TEV: float = 10.1
FINE_STRUCTURE: float = float(sc.fine_structure)

R0_FEMTO: float = 1.0e-15
R0_CATALDO: float = 1.0e8
FILM_THICKNESSES_M: tuple[float, ...] = (1.0e-8, 5.75e-8)
K_GRID: tuple[float, ...] = (0.001, 0.002, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0)
FLUX_CHECK_MIN_K: float = 0.1  # below it 1 - R is under float resolution and the flux sum certifies nothing
MATCH_RADIUS: float = 2000.0  # r0 units; the residual potential beyond it is below 2/MATCH_RADIUS^4

SOURCES: dict[str, str] = {
    "caupin_balibar_2001": "arXiv:cond-mat/0109349v1, Phys. Rev. B 64, 064507, abstract and appendix p. 10",
    "hasenbusch_2009": "arXiv:0905.2096v1, Eqs. 3, 13 and 19",
    "cms_2018": "arXiv:1805.06013v2, JHEP 11 (2018) 042, abstract, Secs. 1.1 and 5",
    "dvali_2007": "arXiv:0706.2050v1, Eq. 1.1",
    "dvali_redi_2008": "arXiv:0710.4344v1, Eq. 1.2",
    "mmp_2018": "arXiv:1807.04726v3, Eqs. 2.3, 5.20, 5.31 and 7.58; Sec. 8, pp. 25-27",
    "ford_roman_1996": "arXiv:gr-qc/9510071v1, via cataldo_wormhole_bounds.conditional_ford_roman_qi_w3",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sig(value: float, digits: int = 6) -> float:
    """Round to significant digits, so the record replays byte-equal across platforms."""
    return float(f"{value:.{digits - 1}e}")


def planck_energy_j() -> float:
    return math.sqrt(HBAR * C**5 / G)


def planck_density_j_m3() -> float:
    return C**7 / (HBAR * G**2)


def required_abs_rho(r0: float) -> float:
    """|rho(r0)| of the omega = 3 throat, |A|/(kappa r0^4) with A = -r0^2/3: c^4/(24 pi G r0^2)."""
    value = C**4 / (24.0 * math.pi * G * r0**2)
    check = abs(cwb.stress_energy_si(r0, r0, OMEGA)["rho_J_m3"])
    require(abs(value / check - 1.0) < 1e-12, f"throat density mismatch {value} against {check}")
    return value


def lambda_count(r0: float, omega: float = OMEGA) -> float:
    return 90.0 * r0**2 / (omega * math.pi**3 * L_P**2)


def nec_holds(density_kg_m3: float, pressure_pa: float) -> bool:
    return density_kg_m3 * C**2 + pressure_pa >= 0.0


def helium() -> dict[str, Any]:
    need = required_abs_rho(R0_CATALDO)
    isotopes: dict[str, Any] = {}
    for name, cav, spin, dens in (
        ("helium_4", HE4_CAVITATION_PA, HE4_SPINODAL_PA, REF_HE4_DENSITY),
        ("helium_3", HE3_CAVITATION_PA, HE3_SPINODAL_PA, REF_HE3_DENSITY),
    ):
        most_negative = min(cav[0], spin)
        threshold = -most_negative / C**2
        require(nec_holds(dens, most_negative), f"{name} violates the NEC at its reference density")
        isotopes[name] = {
            "cavitation_interval_Pa": [cav[0], cav[1]],
            "spinodal_Pa": spin,
            "most_negative_pressure_Pa": most_negative,
            "nec_density_threshold_kg_m3": sig(threshold),
            "reference_density_kg_m3": dens,
            "reference_rest_energy_density_J_m3": sig(dens * C**2),
            "pressure_over_rest_energy": sig(most_negative / (dens * C**2)),
            "tension_over_required_rho_at_1e8m": sig(-most_negative / need),
        }
    films = {}
    for thickness in FILM_THICKNESSES_M:
        pressure = abs(THETA_MIN) * K_B * REF_T_LAMBDA_K / thickness**3
        films[f"{thickness:.3e}"] = {
            "casimir_force_per_area_magnitude_Pa": sig(pressure),
            "over_required_rho_at_1e8m": sig(pressure / need),
            "over_he4_rest_energy": sig(pressure / (REF_HE4_DENSITY * C**2)),
        }
    rest = REF_HE4_DENSITY * C**2
    return {
        "required_abs_rho_at_1e8m_J_m3": sig(need),
        "isotopes": isotopes,
        "critical_casimir_4he_film": films,
        "phonon_over_photon_casimir_speed_ratio": sig(REF_HE4_SOUND_M_S / C),
        "he4_rest_energy_over_required_rho_at_1e8m": sig(rest / need),
        "r0_where_required_rho_equals_he4_rest_energy_m": sig(R0_CATALDO * math.sqrt(need / rest)),
    }


def species() -> dict[str, Any]:
    """The count Lambda read as N light species, and an illustrative cap at a 10.1 TeV species cutoff.

    The cap holds only for a species cutoff at or above 10.1 TeV. CMS bounds the minimum mass of semiclassical black
    holes in large-extra-dimension benchmarks, scanned apart from the fundamental scale, so reading it as a species
    cutoff is an assumption of this record.
    """
    ratio = math.sqrt(90.0 / (OMEGA * math.pi**3))
    cutoff_gev = CMS_BH_TEV * 1e3
    n_max = (planck_energy_j() / (cutoff_gev * GEV_J)) ** 2
    length_max = HBAR * C / (cutoff_gev * GEV_J)
    rows = {}
    for label, r0 in (
        ("garattini", cwb.garattini_planck_limit()["r0_omega3_m"]),
        ("femto", R0_FEMTO),
        ("cataldo", R0_CATALDO),
    ):
        n = lambda_count(r0)
        cutoff_over_r0 = math.sqrt(n) * L_P / r0
        require(abs(cutoff_over_r0 / ratio - 1.0) < 1e-12, f"species cutoff ratio moved at r0 = {r0}")
        rows[label] = {"r0_m": sig(r0), "species_count": sig(n), "count_over_illustrative_cap": sig(n / n_max)}
    return {
        "cutoff_length_over_r0": sig(ratio, 9),
        "cutoff_length_over_r0_omega1": sig(math.sqrt(90.0 / math.pi**3), 9),
        "illustrative_cutoff_GeV": cutoff_gev,
        "illustrative_species_cap": sig(n_max),
        "illustrative_species_cap_reduced_planck_mass": sig(n_max / (8.0 * math.pi)),
        "illustrative_cutoff_length_m": sig(length_max),
        "illustrative_largest_species_supported_r0_m": sig(length_max / ratio),
        "radii": rows,
    }


def throat_row(r0: float) -> dict[str, Any]:
    rho = required_abs_rho(r0)
    qi = cwb.conditional_ford_roman_qi_w3(r0, 0.01)
    quantum = HBAR * C / r0
    scale = C**4 * r0 / G
    adm = r0 * C**2 / (3.0 * G) * C**2
    require(abs(quantum / scale / (L_P / r0) ** 2 - 1.0) < 1e-12, "signal ratio is not (l_P/r0)^2")
    return {
        "r0_m": sig(r0),
        "r0_over_planck_length": sig(r0 / L_P),
        "lambda": sig(lambda_count(r0)),
        "abs_rho_J_m3": sig(rho),
        "abs_rho_over_nuclear": sig(rho / (REF_NUCLEAR_DENSITY_M3 * sc.m_n * C**2)),
        "abs_rho_over_planck_density": sig(rho / planck_density_j_m3()),
        "ford_roman_static_ratio": sig(qi["static_throat_observer"]["abs_rho_over_abs_qi_bound"]),
        "ford_roman_freefall_ratio": sig(qi["radial_freefall_throat_observer"]["abs_rho_over_abs_qi_bound"]),
        "resolving_quantum_over_c4r0_over_G": sig(quantum / scale),
        "resolving_quantum_over_adm_energy": sig(quantum / adm),
        "resolving_quantum_GeV": sig(quantum / GEV_J),
        "resolving_quantum_over_lhc": sig(quantum / GEV_J / REF_LHC_GEV),
        "throat_area_in_entropy_units_bits": sig(4.0 * math.pi * r0**2 / (4.0 * L_P**2 * math.log(2.0))),
        "helium_4_tension_over_abs_rho": sig(-HE4_CAVITATION_PA[0] / rho),
    }


def throats() -> dict[str, Any]:
    return {
        "garattini": throat_row(cwb.garattini_planck_limit()["r0_omega3_m"]),
        "femto": throat_row(R0_FEMTO),
        "cataldo": throat_row(R0_CATALDO),
    }


def mmp() -> dict[str, Any]:
    """MMP Eq. 2.3 (q) and Eq. 5.31 (one flavor, ell), with g = sqrt(4 pi alpha_EM).

    These are one-flavor Einstein-Maxwell inputs. The Standard-Model embedding of Sec. 8 takes the running
    hypercharge coupling and N_f = 54 (Eq. 7.58 divides ell by N_f), so the lengths here are scale markers, not the
    Standard-Model throat. By Eq. 5.20, pi ell is the effective length a two-dimensional massless field sees and the
    crossing time in the asymptotic time coordinate (times c here), not the proper length.
    """
    g = math.sqrt(4.0 * math.pi * FINE_STRUCTURE)
    ew_length = HBAR * C / (1.0e3 * GEV_J)
    rows = {}
    for label, r_e in (("femto", R0_FEMTO), ("electroweak_length", ew_length)):
        q = r_e * g / (math.sqrt(math.pi) * L_P)
        ell = 16.0 * math.pi**1.5 * q**2 * L_P / g**3
        rows[label] = {
            "r_e_m": sig(r_e),
            "r_e_over_electroweak_length": sig(r_e / ew_length),
            "q_one_flavor_alpha_em": sig(q),
            "ell_one_flavor_alpha_em_m": sig(ell),
            "pi_ell_crossing_c_t_one_flavor_alpha_em_m": sig(math.pi * ell),
            "pi_ell_crossing_c_t_over_54_flavors_m": sig(math.pi * ell / 54.0),
        }
    return {"coupling_g_alpha_em": sig(g), "electroweak_length_m": sig(ew_length), "radii": rows}


def other_mechanisms() -> dict[str, Any]:
    """Two negative-energy scales from other domains, at the femtometer, for comparison only.

    A Lorentz-invariant vacuum energy has T_mn = -rho g_mn, so rho + p = 0: the QCD vacuum, whatever its sign,
    saturates the null energy condition and violates none. A squeezed single mode of wavelength lambda in a cube of
    side lambda reaches a transient density near -(hbar omega)/(2 V) = -pi hbar c/lambda^4, a model scale whose
    period average is positive.
    """
    mev = sc.mega * sc.electron_volt
    bag = {f"{b:g}_MeV": sig((b * mev) ** 4 / (HBAR * C) ** 3) for b in REF_BAG_MEV}
    squeezed = math.pi * HBAR * C / SQUEEZE_WAVELENGTH_M**4
    need = required_abs_rho(R0_FEMTO)
    return {
        "qcd_bag_energy_density_J_m3": bag,
        "qcd_vacuum_rho_plus_p": 0.0,
        "squeezed_mode_scale_at_1fm_J_m3": sig(squeezed),
        "squeezed_mode_scale_over_femto_need": sig(squeezed / need),
    }


def _potential(x: float, ell: int, kind: str) -> float:
    r2 = x * x + 1.0
    if kind == "free":
        return 0.0
    return ell * (ell + 1) / r2 + (1.0 / (r2 * r2) if kind == "scalar" else 0.0)


def _riccati(ell: int, x: float, kind: int) -> tuple[complex, complex]:
    """x h_ell^(kind)(x) and its x-derivative; |value| -> 1 as x grows."""
    j, dj = special.spherical_jn(ell, x), special.spherical_jn(ell, x, derivative=True)
    y, dy = special.spherical_yn(ell, x), special.spherical_yn(ell, x, derivative=True)
    sign = 1.0 if kind == 1 else -1.0
    h, dh = complex(j, sign * y), complex(dj, sign * dy)
    return x * h, h + x * dh


def transmission_item(item: tuple[float, int, str, float, float]) -> dict[str, float]:
    """Transmission through r(x)^2 = x^2 + 1 (x = l/r0) at s = k r0, integrated from x = +L to x = -L.

    kind is "scalar" (minimally coupled massless scalar), "em" (source-free Maxwell) or "free" (no potential, l = 0).
    On the left, z = -s x and d/dx = -s d/dz; left_sign = -1 is that chain rule, and a self-test mutant flips it.
    """
    s_, ell, kind, big, left_sign = item
    u0, du0 = _riccati(ell, s_ * big, 1)

    def rhs(x: float, y: list[float]) -> list[float]:
        coeff = _potential(x, ell, kind) - s_ * s_
        return [y[2], y[3], coeff * y[0], coeff * y[1]]

    start = [u0.real, u0.imag, s_ * du0.real, s_ * du0.imag]
    sol = integrate.solve_ivp(rhs, (big, -big), start, method="DOP853", rtol=1e-11, atol=1e-13)
    require(sol.success, f"integration failed at s = {s_}: {sol.message}")
    u = complex(sol.y[0, -1], sol.y[1, -1])
    du = complex(sol.y[2, -1], sol.y[3, -1])
    in_v, in_d = _riccati(ell, s_ * big, 2)
    out_v, out_d = _riccati(ell, s_ * big, 1)
    d_in, d_out = left_sign * s_ * in_d, left_sign * s_ * out_d
    det = in_v * d_out - out_v * d_in
    a = (u * d_out - out_v * du) / det
    b = (in_v * du - u * d_in) / det
    trans = 1.0 / abs(a) ** 2
    return {"k_r0": s_, "transmission": trans, "flux_residual": abs(trans + abs(b) ** 2 / abs(a) ** 2 - 1.0)}


def scalar_law(s_: float) -> float:
    """Zero-energy matching of r and r arctan(x) to e^(i s x): T = 4 s^2/(4 s^2 + pi^2), leading order in s."""
    return 4.0 * s_**2 / (4.0 * s_**2 + math.pi**2)


def em_law(s_: float) -> float:
    """Zero-energy matching of 1 + x^2 and the decaying l = 1 solution: T = 16 s^6/(16 s^6 + 81 pi^2), leading order."""
    return 16.0 * s_**6 / (16.0 * s_**6 + 81.0 * math.pi**2)


def transmission() -> dict[str, Any]:
    items = [(k, 0, "scalar", MATCH_RADIUS, -1.0) for k in K_GRID] + [(k, 1, "em", MATCH_RADIUS, -1.0) for k in K_GRID]
    items += [(0.01, 0, "scalar", MATCH_RADIUS / 2, -1.0), (0.01, 1, "em", MATCH_RADIUS / 2, -1.0)]
    items += [(0.3, 0, "free", MATCH_RADIUS, -1.0)]
    rows = ordered_map(transmission_item, items, min_items=4)
    n = len(K_GRID)
    scalar_rows, em_rows = rows[:n], rows[n : 2 * n]
    half_scalar, half_em, free = rows[2 * n], rows[2 * n + 1], rows[2 * n + 2]
    worst = max(row["flux_residual"] for row in scalar_rows + em_rows if row["k_r0"] >= FLUX_CHECK_MIN_K)
    require(worst < 1e-7, f"flux conservation residual {worst}")
    require(abs(free["transmission"] - 1.0) < 1e-9, f"free control transmission {free['transmission']}")
    scalar_ratio = scalar_rows[0]["transmission"] / scalar_law(K_GRID[0])
    em_ratio = em_rows[0]["transmission"] / em_law(K_GRID[0])
    require(abs(scalar_ratio - 1.0) < 1e-3 and abs(em_ratio - 1.0) < 1e-3, f"laws {scalar_ratio}, {em_ratio}")
    convergence = max(
        abs(half_scalar["transmission"] / scalar_rows[2]["transmission"] - 1.0),
        abs(half_em["transmission"] / em_rows[2]["transmission"] - 1.0),
    )
    require(convergence < 1e-6, f"match-radius dependence {convergence}")
    out: dict[str, Any] = {
        "match_radius_r0": MATCH_RADIUS,
        "match_radius_halved_max_relative_change_below": 1e-6,
        "flux_residual_checked_from_k_r0": FLUX_CHECK_MIN_K,
        "free_control_transmission_minus_1_below": 1e-9,
    }
    for label, power, chunk, ratio in (("scalar_l0", 2, scalar_rows, scalar_ratio), ("em_l1", 6, em_rows, em_ratio)):
        slope = math.log(chunk[1]["transmission"] / chunk[0]["transmission"]) / math.log(
            chunk[1]["k_r0"] / chunk[0]["k_r0"]
        )
        out[label] = {
            "transmission_by_k_r0": {f"{row['k_r0']:g}": sig(row["transmission"]) for row in chunk},
            "low_frequency_loglog_slope": sig(slope, 4),
            "low_frequency_power": power,
            "t_over_k_power_at_lowest_k": sig(chunk[0]["transmission"] / chunk[0]["k_r0"] ** power, 6),
            "t_over_matched_law_at_lowest_k": sig(ratio, 7),
        }
    signals = {}
    for label, r0, energy_gev in (
        ("ellis_planck_throat_1_GeV", cwb.garattini_planck_limit()["r0_omega1_m"], 1.0),
        ("ellis_femto_throat_1_MeV", R0_FEMTO, 1e-3),
    ):
        s_ = energy_gev * GEV_J / (HBAR * C / r0)
        require(s_ < 0.01, f"{label} lies outside the low-frequency regime (k r0 = {s_})")
        signals[label] = {"r0_m": sig(r0), "k_r0": sig(s_), "scalar_l0": sig(scalar_law(s_)), "em_l1": sig(em_law(s_))}
    out["signals_leading_order"] = signals
    return out


def build_result() -> dict[str, Any]:
    return {
        "sources": SOURCES,
        "constants": {"planck_length_m": sig(L_P), "planck_energy_GeV": sig(planck_energy_j() / GEV_J)},
        "helium": helium(),
        "species": species(),
        "throats": throats(),
        "mmp": mmp(),
        "other_mechanisms": other_mechanisms(),
        "transmission": transmission(),
    }


def run_self_test() -> None:
    result = build_result()
    require(result["helium"]["isotopes"]["helium_4"]["pressure_over_rest_energy"] < 0, "helium tension sign")
    # Mutant 1: a medium whose tension exceeds its rest energy fails the NEC check; equality passes.
    require(not nec_holds(1.0, -2.0 * C**2), "NEC check accepted tension above rest energy")
    require(nec_holds(1.0, -(C**2)), "NEC check rejected rho c^2 + p = 0")
    # Mutant 2: the production matching with the left-side chain-rule sign flipped no longer passes a free wave.
    flipped = transmission_item((0.3, 0, "free", MATCH_RADIUS, 1.0))["transmission"]
    require(abs(flipped - 1.0) > 1e-3, f"sign-flipped matching still passes the free wave: {flipped}")
    # Mutant 3: the omega = 1 species ratio differs from the omega = 3 one.
    require(abs(result["species"]["cutoff_length_over_r0_omega1"] - 1.703713) < 1e-5, "omega = 1 ratio moved")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the mutant controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_exotic_source_bounds self-test: PASS")
        return 0
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        return 0
    if args.check is not None:
        require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
        print(f"cataldo_exotic_source_bounds check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
