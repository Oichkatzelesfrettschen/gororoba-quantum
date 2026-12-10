"""Throat hypotheses (a) to (d) and the Maldacena-Milekhin-Popov wormhole with a dark U(1).

Companion of scripts/cataldo_exotic_source_bounds.py. Prediction record:
docs/evidence/cataldo-throat-hypotheses/prediction.md, committed before this script existed. Sections:

- omega3_scalar: transmission of a minimally coupled massless scalar s-wave through the omega = 3 throat of Cataldo
  eqs. 40 and 41, b(r) = r0 - r0 (r - r0)/(3 r) and e^{2 phi} = (3 r/(3 r + r0))^2, in the regular coordinate y with
  r = r0 (1 + y^2), against the zero-energy matching law T = 4 s^2/J^2, J = integral of r0 dr*/r^2;
- general_l: T_l for V = l(l+1)/(1 + x^2) (the Maxwell potential of the omega = 1 throat) against
  T_l = [1 + (C_l/s^(2l+1))^2]^-1 with C_l = pi l [(2l-1)!! (2l+1)!!]^2/(2 (l+1) (l!)^2);
- log_correction: D(s) = (T/(4 s^2/(4 s^2 + pi^2)) - 1)/s^2 for the omega = 1 scalar s-wave;
- supernova: emissivity of N light species that couple only through gravity, in the core of SN 1987A, against the
  bound 1e19 erg/g/s at 3e14 g/cm^3 and 30 MeV (Raffelt, arXiv:hep-ph/0611350v1, eq. 21, preprint p. 11);
- mmp_dark: the MMP wormhole (arXiv:1807.04726v3, Eqs. 2.3, 5.31, 6.50, 6.51, 7.58; Sec. 8) with a dark U(1) of
  coupling g_D and N_D charged flavors at a femtometer throat, and the Standard-Model window;
- antimatter: the measured inputs that fix the sign of antimatter's energy and weight.

s = k r0 throughout. Deterministic: zero random draws, zero network calls.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from scipy import constants as sc
from scipy import integrate, optimize

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "gororoba_quantum", ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import cataldo_exotic_source_bounds as ceb  # noqa: E402

from parallel import ordered_map  # noqa: E402

C: float = ceb.C
G: float = ceb.G
HBAR: float = ceb.HBAR
L_P: float = ceb.L_P
GEV_J: float = ceb.GEV_J
EV_J: float = float(sc.electron_volt)

S_OMEGA3: tuple[float, ...] = (1.0e-3, 1.0e-4, 1.0e-5, 1.0e-6)
S_GENERAL_L: tuple[float, ...] = (1.0e-3, 1.0e-2)
S_LOG: tuple[float, ...] = tuple(1.0e-4 * 2**k for k in range(7))
LOG_MATCH_RADIUS: float = 1.0e5
RTOL: float = 1.0e-12
J_CLOSED: float = 2.0 + 4.0 * math.pi / (3.0 * math.sqrt(3.0))

SN_T_GEV: float = 0.030
SN_RHO_G_CM3: float = 3.0e14
SN_BOUND_ERG_G_S: float = 1.0e19
SN_K_GENEROUS: float = 10.0

EW_LENGTH_M: float = HBAR * C / (1.0e3 * GEV_J)
HYPERCHARGE_G: tuple[float, ...] = (0.36, 0.5)
SM_FLAVORS: float = 54.0

SOURCES: dict[str, str] = {
    "cataldo_2026": "arXiv:2611.20168v1, eqs. 40 and 41, via cataldo_wormhole_bounds.shape_b and exp_2phi",
    "mmp_2018": "arXiv:1807.04726v3, Eqs. 2.3, 5.20, 5.31, 5.49, 6.50-6.54, 7.58; Secs. 6.1, 8 and 9.1, pp. 21-28",
    "raffelt_2006": "arXiv:hep-ph/0611350v1, eq. 21, preprint p. 11",
    "alpha_g_2023": "Nature 621, 716 (2023), doi:10.1038/s41586-023-06527-1, abstract and PDF p. 6",
    "base_2022": "Nature 601, 53 (2022), arXiv:2311.16006v1, abstract",
    "star_2011": "Nature 473, 353 (2011), arXiv:1103.3312v2, abstract",
    "khamehchi_2017": "Phys. Rev. Lett. 118, 155301, arXiv:1612.04055v2, abstract",
    "cline_jeon_moore_2004": "Phys. Rev. D 70, 043543, arXiv:hep-ph/0311312v3, abstract",
    "graham_olum_2007": "Phys. Rev. D 76, 064001, arXiv:0705.3193v3, Condition 1, preprint p. 2",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sig(value: float, digits: int = 6) -> float:
    return float(f"{value:.{digits - 1}e}")


# Geometries. Each gives the coordinate speed h = dr*/dz, the tortoise coordinate r*(z) and the s-wave potential V(z).


def _h(geometry: str, z: float) -> float:
    if geometry == "omega3":
        return 2.0 * math.sqrt((4.0 + 3.0 * z * z) / 3.0)
    return 1.0


def _rstar(geometry: str, z: float) -> float:
    if geometry == "omega3":
        return z * math.sqrt(4.0 + 3.0 * z * z) / math.sqrt(3.0) + (4.0 / 3.0) * math.asinh(math.sqrt(3.0) * z / 2.0)
    return z


def _v(geometry: str, z: float) -> float:
    if geometry == "omega3":
        r = 1.0 + z * z
        return 6.0 / (r * (3.0 * r + 1.0) ** 2)
    if geometry == "ellis":
        return 1.0 / (1.0 + z * z) ** 2
    return 0.0


def omega3_potential_check() -> float:
    """Largest relative gap between 6/(r (3r+1)^2) and (1/r) d^2 r/dr*^2 from the Cataldo metric, on a grid."""
    worst = 0.0
    for r in (1.0, 1.1, 1.5, 2.0, 5.0, 20.0, 300.0):
        b = 1.0 - (r - 1.0) / (3.0 * r)
        db = -1.0 / (3.0 * r * r)
        e2 = (3.0 * r / (3.0 * r + 1.0)) ** 2
        de2 = 2.0 * (3.0 * r / (3.0 * r + 1.0)) * 3.0 / (3.0 * r + 1.0) ** 2
        f2 = e2 * (1.0 - b / r)
        df2 = de2 * (1.0 - b / r) + e2 * (b / r**2 - db / r)
        v_metric = 0.5 * df2 / r
        worst = max(worst, abs(v_metric / _v("omega3", math.sqrt(r - 1.0)) - 1.0))
        require(abs(f2 - 3.0 * (r - 1.0) / (3.0 * r + 1.0)) < 1e-13, f"f^2 closed form at r = {r}")
    return worst


def two_sided_item(item: tuple[str, float, float, float]) -> dict[str, float]:
    """Transmission at s through a geometry, outgoing wave set at r* = +L, plane waves read at r* = -L."""
    geometry, s_, big, left_sign = item
    if geometry == "omega3":
        z_max = float(optimize.brentq(lambda z: _rstar(geometry, z) - big, 0.0, math.sqrt(big) + 2.0, xtol=1e-15))
    else:
        z_max = big

    def rhs(z: float, y: np.ndarray) -> list[float]:
        h = _h(geometry, z)
        coeff = h * (_v(geometry, z) - s_ * s_)
        return [h * y[2], h * y[3], coeff * y[0], coeff * y[1]]

    u0 = complex(math.cos(s_ * big), math.sin(s_ * big))
    w0 = 1j * s_ * u0
    sol = integrate.solve_ivp(
        rhs, (z_max, -z_max), [u0.real, u0.imag, w0.real, w0.imag], method="DOP853", rtol=RTOL, atol=1e-30
    )
    require(sol.success, f"{geometry} integration failed at s = {s_}: {sol.message}")
    u = complex(sol.y[0, -1], sol.y[1, -1])
    w = complex(sol.y[2, -1], sol.y[3, -1])
    phase = complex(math.cos(s_ * big), math.sin(s_ * big))  # e^{-i s r*} at r* = -L
    a = (u + left_sign * w / (1j * s_)) * phase / 2.0
    return {"s": s_, "transmission": 1.0 / abs(a) ** 2}


def double_factorial(n: int) -> int:
    return math.prod(range(n, 0, -2)) if n > 0 else 1


def c_ell_over_pi(ell: int) -> Fraction:
    df = double_factorial(2 * ell - 1) * double_factorial(2 * ell + 1)
    return Fraction(ell * df * df, 2 * (ell + 1) * math.factorial(ell) ** 2)


def j_quadrature() -> float:
    value, err = integrate.quad(
        lambda y: _h("omega3", y) / (1.0 + y * y) ** 2, -np.inf, np.inf, epsabs=1e-14, epsrel=1e-13
    )
    require(err < 1e-10, f"J quadrature error {err}")
    return float(value)


def transmissions() -> dict[str, Any]:
    items: list[tuple[Any, ...]] = [("omega3", s_, 1.0e3 / s_, 1.0) for s_ in S_OMEGA3]
    items += [("ellis", 1.0e-3, 1.0e3 / 1.0e-3, 1.0), ("free", 0.3, 1.0e3, 1.0)]
    items += [("ellis", s_, LOG_MATCH_RADIUS, 1.0) for s_ in S_LOG]
    two = ordered_map(two_sided_item, items, min_items=4)
    general = ordered_map(
        ceb.transmission_item,
        [(s_, ell, "em", ceb.MATCH_RADIUS, -1.0) for ell in (1, 2, 3) for s_ in S_GENERAL_L],
        min_items=4,
    )
    n3 = len(S_OMEGA3)
    omega3_rows, ellis_control, free_control = two[:n3], two[n3], two[n3 + 1]
    log_rows = two[n3 + 2 :]
    require(abs(free_control["transmission"] - 1.0) < 1e-9, f"free control {free_control['transmission']}")
    ellis_ratio = ellis_control["transmission"] / ceb.scalar_law(1.0e-3)
    require(abs(ellis_ratio - 1.0) < 1e-4, f"Ellis control through the two-sided integrator: {ellis_ratio}")

    j_quad = j_quadrature()
    require(abs(j_quad / J_CLOSED - 1.0) < 1e-9, f"J quadrature {j_quad} against {J_CLOSED}")
    limit = 4.0 / J_CLOSED**2
    omega3 = {
        "J_closed_form": sig(J_CLOSED, 9),
        "J_quadrature": sig(j_quad, 9),
        "potential_metric_max_relative_gap": sig(omega3_potential_check(), 3),
        "matched_coefficient_4_over_J2": sig(limit, 7),
        "match_radius_rstar": "1e3/s",
        "t_over_s2": {f"{row['s']:g}": sig(row["transmission"] / row["s"] ** 2, 7) for row in omega3_rows},
        "t_over_s2_minus_limit_over_s_ln_inv_s": {
            f"{row['s']:g}": sig(
                (row["transmission"] / row["s"] ** 2 / limit - 1.0) / (row["s"] * math.log(1 / row["s"])), 4
            )
            for row in omega3_rows
        },
        "ellis_control_ratio_to_law_at_1e-3": sig(ellis_ratio, 7),
    }

    general_rows: dict[str, Any] = {}
    for idx, ell in enumerate((1, 2, 3)):
        c_l = float(c_ell_over_pi(ell)) * math.pi
        entry: dict[str, Any] = {"C_l_over_pi": str(c_ell_over_pi(ell)), "C_l": sig(c_l, 7)}
        for jdx, s_ in enumerate(S_GENERAL_L):
            t = general[idx * len(S_GENERAL_L) + jdx]["transmission"]
            entry[f"T_times_law_inverse_at_{s_:g}"] = sig(t * (1.0 + (c_l / s_ ** (2 * ell + 1)) ** 2), 7)
            entry[f"T_at_{s_:g}"] = sig(t)
        general_rows[f"l{ell}"] = entry
    s_femto = 1.0e-3 * GEV_J * ceb.R0_FEMTO / (HBAR * C)
    general_rows["femto_throat_1_MeV_leading_order"] = {
        "k_r0": sig(s_femto),
        **{
            f"T_l{ell}": sig(1.0 / (1.0 + (float(c_ell_over_pi(ell)) * math.pi / s_femto ** (2 * ell + 1)) ** 2))
            for ell in (1, 2, 3)
        },
    }

    d_vals = [(row["s"], (row["transmission"] / ceb.scalar_law(row["s"]) - 1.0) / row["s"] ** 2) for row in log_rows]
    diffs = [d_vals[i][1] - d_vals[i + 1][1] for i in range(len(d_vals) - 1)]
    log_corr = {
        "match_radius_r0": LOG_MATCH_RADIUS,
        "D_by_s": {f"{s_:g}": sig(dv, 7) for s_, dv in d_vals},
        "D_differences_per_halving_of_s": [sig(dd, 5) for dd in diffs],
        "slope_c_from_differences_over_ln2": [sig(dd / math.log(2.0), 5) for dd in diffs],
    }
    return {"omega3_scalar": omega3, "general_l": general_rows, "log_correction": log_corr}


def supernova() -> dict[str, Any]:
    """Gravitational pair emission of N light species in the SN 1987A core, two bounding estimates."""
    e_p_gev = ceb.planck_energy_j() / GEV_J
    hbar_c_cm_gev = HBAR * C / GEV_J * 100.0
    gev_erg = GEV_J * 1.0e7
    m_n_gev = float(sc.m_n) * C**2 / GEV_J
    n_n_cm3 = SN_RHO_G_CM3 / (float(sc.m_n) * 1.0e3)
    sigma_cm2 = SN_K_GENEROUS * m_n_gev**2 / e_p_gev**4 * hbar_c_cm_gev**2
    per_species_generous = n_n_cm3**2 * sigma_cm2 * (C * 100.0 / 3.0) * SN_T_GEV * gev_erg / SN_RHO_G_CM3
    gev5_to_erg_cm3_s = gev_erg / hbar_c_cm_gev**3 * (GEV_J / HBAR)
    per_species_thermal = SN_T_GEV**9 / e_p_gev**4 * gev5_to_erg_cm3_s / SN_RHO_G_CM3
    n_femto = ceb.lambda_count(ceb.R0_FEMTO)
    n_eft = (e_p_gev / SN_T_GEV) ** 2
    return {
        "inputs": {"T_GeV": SN_T_GEV, "rho_g_cm3": SN_RHO_G_CM3, "bound_erg_g_s": SN_BOUND_ERG_G_S, "K": SN_K_GENEROUS},
        "per_species_generous_erg_g_s": sig(per_species_generous),
        "per_species_thermal_erg_g_s": sig(per_species_thermal),
        "femto_species_count": sig(n_femto),
        "femto_emissivity_generous_erg_g_s": sig(n_femto * per_species_generous),
        "femto_emissivity_over_bound": sig(n_femto * per_species_generous / SN_BOUND_ERG_G_S),
        "count_where_cutoff_equals_T": sig(n_eft),
        "emissivity_at_that_count_generous_erg_g_s": sig(n_eft * per_species_generous),
        "count_that_saturates_bound_generous": sig(SN_BOUND_ERG_G_S / per_species_generous),
    }


def _mmp(r_e: float, g: float, n_f: float) -> dict[str, float]:
    q = r_e * g / (math.sqrt(math.pi) * L_P)
    ell = 16.0 * math.pi**1.5 * q**2 * L_P / (g**3 * n_f)
    d_min = (4.0 * r_e * ell**2) ** (1.0 / 3.0)
    return {
        "q": q,
        "ell_m": ell,
        "pi_ell_m": math.pi * ell,
        "d_min_m": d_min,
        "d_upper_parametric_m": q**2.5 * L_P,
        "fermion_mass_ceiling_eV": HBAR * C / d_min / EV_J,
        "mouth_mass_kg": r_e * C**2 / G,
        "binding_energy_GeV": -(g**2) * n_f**2 * HBAR * C / (256.0 * math.pi * r_e) / GEV_J,
        "crossing_time_s": math.pi * ell / C,
        "outside_time_at_d_min_s": d_min / C,
    }


def mmp_dark() -> dict[str, Any]:
    base = _mmp(ceb.R0_FEMTO, 1.0, 1.0)
    rest_gev = 2.0 * base["mouth_mass_kg"] * C**2 / GEV_J
    # Scaling with g_D and N_D at fixed r_e, checked at g_D N_D = 10 (g_D = 2, N_D = 5).
    alt = _mmp(ceb.R0_FEMTO, 2.0, 5.0)
    require(abs(alt["d_min_m"] / base["d_min_m"] / 10.0 ** (-2.0 / 3.0) - 1.0) < 1e-12, "d_min scaling")
    require(abs(alt["pi_ell_m"] / base["pi_ell_m"] * 10.0 - 1.0) < 1e-12, "pi ell scaling")
    require(abs(alt["binding_energy_GeV"] / base["binding_energy_GeV"] / 100.0 - 1.0) < 1e-12, "binding scaling")
    sm = {}
    for g in HYPERCHARGE_G:
        q5 = EW_LENGTH_M**3 * g**7 * SM_FLAVORS**2 / (1024.0 * math.pi**3.5 * L_P**3)
        q = q5**0.2
        r_e = math.sqrt(math.pi) * q * L_P / g
        row = _mmp(r_e, g, SM_FLAVORS)
        require(abs(row["d_min_m"] / EW_LENGTH_M - 1.0) < 1e-9, "SM window solve")
        sm[f"g_{g:g}"] = {
            "q_max": sig(q),
            "r_e_max_m": sig(r_e),
            "mouth_mass_max_kg": sig(row["mouth_mass_kg"]),
            "pi_ell_at_q_max_m": sig(row["pi_ell_m"]),
            "r_e_over_femtometer": sig(r_e / ceb.R0_FEMTO),
        }
    return {
        "electroweak_length_m": sig(EW_LENGTH_M),
        "femto_at_gD_ND_1": {k: sig(v) for k, v in base.items()},
        "femto_binding_over_mouth_rest_energy": sig(-base["binding_energy_GeV"] / rest_gev),
        "scaling_in_gD_ND": {
            "q": "g_D",
            "pi_ell_m": "(g_D N_D)^-1",
            "d_min_m": "(g_D N_D)^(-2/3)",
            "fermion_mass_ceiling_eV": "(g_D N_D)^(2/3)",
            "binding_energy_GeV": "(g_D N_D)^2",
        },
        "standard_model_window": sm,
    }


def antimatter() -> dict[str, Any]:
    a_g, stat, sim = 0.75, 0.13, 0.16
    sigma = math.hypot(stat, sim)
    return {
        "alpha_g_a_over_g": a_g,
        "alpha_g_uncertainties": [stat, sim],
        "alpha_g_quadrature_sigmas_from_minus_1g": sig((a_g + 1.0) / sigma, 3),
        "alpha_g_repulsive_probability_below": 1e-15,
        "base_q_over_m_fractional_uncertainty": 16e-12,
        "star_antihelium4_counts": 18,
        "star_recorded_collisions": 1e9,
    }


def build_result() -> dict[str, Any]:
    result: dict[str, Any] = {"sources": SOURCES}
    result.update(transmissions())
    result["supernova"] = supernova()
    result["mmp_dark"] = mmp_dark()
    result["antimatter"] = antimatter()
    return result


def run_self_test() -> None:
    require(c_ell_over_pi(1) == Fraction(9, 4), "C_1/pi")
    require(c_ell_over_pi(2) == Fraction(675, 4), "C_2/pi")
    require(c_ell_over_pi(3) == Fraction(826875, 32), "C_3/pi")
    require(omega3_potential_check() < 1e-12, "omega = 3 potential against the metric")
    # Mutant: the left-side decomposition with its sign flipped no longer passes a free wave.
    flipped = two_sided_item(("free", 0.3, 1.0e3, -1.0))["transmission"]
    require(abs(flipped - 1.0) > 1e-3, f"sign-flipped decomposition still passes the free wave: {flipped}")
    # Mutant: the omega = 3 coordinate speed with the Phi = 0 metric changes J.
    j_phi0, _ = integrate.quad(
        lambda y: 2.0 * math.sqrt(3.0) * (1.0 + y * y) / math.sqrt(3.0 * (1.0 + y * y) + 1.0) / (1.0 + y * y) ** 2,
        -np.inf,
        np.inf,
    )
    require(abs(j_phi0 / J_CLOSED - 1.0) > 1e-3, "J is insensitive to the redshift factor")
    build_result()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write the JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and require byte equality with PATH")
    group.add_argument("--self-test", action="store_true", help="run the mutant controls")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        print("cataldo_throat_hypotheses self-test: PASS")
        return 0
    data = (json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if args.out is not None:
        args.out.write_bytes(data)
        return 0
    if args.check is not None:
        require(args.check.read_bytes() == data, f"byte mismatch against {args.check}")
        print(f"cataldo_throat_hypotheses check: PASS ({args.check})")
        return 0
    sys.stdout.write(data.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
