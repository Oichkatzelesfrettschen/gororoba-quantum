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
- transmission: the transmission probability of a massless scalar s-wave and an electromagnetic l = 1 wave through
  the omega = 1 throat (Phi = 0, b = r0^2/r, the Ellis metric, r(l)^2 = l^2 + r0^2).

Measured and documented inputs:
- cavitation pressure intervals at low temperature, -10.4 < P_cav < -8.0 bar in 4He and -3.0 < P_cav < -2.4 bar in
  3He, and the calculated spinodal limits -9.5 and -3.1 bar (Caupin and Balibar, Phys. Rev. B 64, 064507 (2001),
  arXiv:cond-mat/0109349v1, abstract);
- the minimum of the thermodynamic Casimir scaling function of 4He films, theta_min = -1.31(3), with
  F/A = k_B T theta/L^3 (Hasenbusch, arXiv:0905.2096v1, Eq. 19);
- CMS excludes semiclassical black holes with minimum masses up to 10.1 TeV (JHEP 11 (2018) 042,
  arXiv:1805.06013v2, abstract);
- reference values used for scale only, not page-checked here: liquid densities 145 kg/m^3 (4He) and 81 kg/m^3 (3He),
  the lambda temperature 2.1768 K, the 4He first-sound speed 238 m/s, nuclear saturation density 0.16 fm^-3 and the
  13.6 TeV LHC collision energy. Every helium verdict also holds for any density above the threshold the record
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
HE4_SPINODAL_PA: float = -9.5 * BAR_PA
HE3_SPINODAL_PA: float = -3.1 * BAR_PA
THETA_MIN: float = -1.31
REF_HE4_DENSITY: float = 145.0
REF_HE3_DENSITY: float = 81.0
REF_T_LAMBDA_K: float = 2.1768
REF_HE4_SOUND_M_S: float = 238.0
REF_NUCLEAR_DENSITY_M3: float = 0.16e45
REF_LHC_GEV: float = 13.6e3
CMS_BH_TEV: float = 10.1
FINE_STRUCTURE: float = float(sc.fine_structure)

R0_FEMTO: float = 1.0e-15
R0_CATALDO: float = 1.0e8
FILM_THICKNESSES_M: tuple[float, ...] = (1.0e-8, 5.75e-8)
K_GRID: tuple[float, ...] = (0.001, 0.002, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0)
MATCH_RADIUS: float = 2000.0  # r0 units; the residual potential beyond it is below 2/MATCH_RADIUS^4

SOURCES: dict[str, str] = {
    "caupin_balibar_2001": "arXiv:cond-mat/0109349v1, Phys. Rev. B 64, 064507, abstract",
    "hasenbusch_2009": "arXiv:0905.2096v1, Eq. 19",
    "cms_2018": "arXiv:1805.06013v2, JHEP 11 (2018) 042, abstract",
    "dvali_2007": "arXiv:0706.2050v1, Eq. 1.1",
    "dvali_redi_2008": "arXiv:0710.4344v1, Eq. 1.2",
    "mmp_2018": "arXiv:1807.04726v3, Eqs. 2.3 and 5.31; Sec. 8, pp. 25-26",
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
    return density_kg_m3 * C**2 + pressure_pa > 0.0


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
            "casimir_pressure_magnitude_J_m3": sig(pressure),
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
        rows[label] = {"r0_m": sig(r0), "species_count": sig(n), "count_over_collider_cap": sig(n / n_max)}
    return {
        "cutoff_length_over_r0": sig(ratio, 9),
        "cutoff_length_over_r0_omega1": sig(math.sqrt(90.0 / math.pi**3), 9),
        "collider_cutoff_GeV": cutoff_gev,
        "collider_species_cap": sig(n_max),
        "collider_cutoff_length_m": sig(length_max),
        "largest_species_supported_r0_m": sig(length_max / ratio),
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
        "throat_area_bits": sig(4.0 * math.pi * r0**2 / (4.0 * L_P**2 * math.log(2.0))),
    }


def throats() -> dict[str, Any]:
    return {
        "garattini": throat_row(cwb.garattini_planck_limit()["r0_omega3_m"]),
        "femto": throat_row(R0_FEMTO),
        "cataldo": throat_row(R0_CATALDO),
    }


def mmp() -> dict[str, Any]:
    g = math.sqrt(4.0 * math.pi * FINE_STRUCTURE)
    ew_length = HBAR * C / (1.0e3 * GEV_J)
    rows = {}
    for label, r_e in (("femto", R0_FEMTO), ("electroweak_length", ew_length)):
        q = r_e * g / (math.sqrt(math.pi) * L_P)
        length = 16.0 * math.pi**1.5 * q**2 * L_P / g**3
        rows[label] = {
            "r_e_m": sig(r_e),
            "r_e_over_electroweak_length": sig(r_e / ew_length),
            "q": sig(q),
            "throat_length_m": sig(length),
            "length_over_r_e": sig(length / r_e),
        }
    return {"coupling_g": sig(g), "electroweak_length_m": sig(ew_length), "radii": rows}


def _potential(x: float, ell: int, scalar: bool) -> float:
    r2 = x * x + 1.0
    return ell * (ell + 1) / r2 + (1.0 / (r2 * r2) if scalar else 0.0)


def _riccati(ell: int, x: float, kind: int) -> tuple[complex, complex]:
    """x h_ell^(kind)(x) and its x-derivative; |value| -> 1 as x grows."""
    j, dj = special.spherical_jn(ell, x), special.spherical_jn(ell, x, derivative=True)
    y, dy = special.spherical_yn(ell, x), special.spherical_yn(ell, x, derivative=True)
    sign = 1.0 if kind == 1 else -1.0
    h, dh = complex(j, sign * y), complex(dj, sign * dy)
    return x * h, h + x * dh


def transmission_item(item: tuple[float, int, bool]) -> dict[str, float]:
    """Transmission through r(l)^2 = l^2 + 1 for wave number k (in 1/r0), integrated from +L to -L."""
    k, ell, scalar = item
    big = MATCH_RADIUS
    u0, du0 = _riccati(ell, k * big, 1)

    def rhs(x: float, y: list[float]) -> list[float]:
        coeff = _potential(x, ell, scalar) - k * k
        return [y[2], y[3], coeff * y[0], coeff * y[1]]

    start = [u0.real, u0.imag, k * du0.real, k * du0.imag]
    sol = integrate.solve_ivp(rhs, (big, -big), start, method="DOP853", rtol=1e-11, atol=1e-13)
    require(sol.success, f"integration failed at k = {k}: {sol.message}")
    u = complex(sol.y[0, -1], sol.y[1, -1])
    du = complex(sol.y[2, -1], sol.y[3, -1])
    in_v, in_d = _riccati(ell, k * big, 2)
    out_v, out_d = _riccati(ell, k * big, 1)
    # Left side: u = a in + b out with d/dl = -k d/dx.
    det = in_v * (-k * out_d) - out_v * (-k * in_d)
    a = (u * (-k * out_d) - out_v * du) / det
    b = (in_v * du - u * (-k * in_d)) / det
    trans = 1.0 / abs(a) ** 2
    refl = abs(b) ** 2 / abs(a) ** 2
    return {"k_r0": k, "transmission": trans, "flux_residual": abs(trans + refl - 1.0)}


def transmission() -> dict[str, Any]:
    items = [(k, 0, True) for k in K_GRID] + [(k, 1, False) for k in K_GRID]
    rows = ordered_map(transmission_item, items, min_items=4)
    worst = max(row["flux_residual"] for row in rows)
    require(worst < 1e-7, f"flux conservation residual {worst}")
    out: dict[str, Any] = {"match_radius_r0": MATCH_RADIUS, "max_flux_residual_below": 1e-7}
    for label, power, chunk in (("scalar_l0", 2, rows[: len(K_GRID)]), ("em_l1", 6, rows[len(K_GRID) :])):
        slope = math.log(chunk[1]["transmission"] / chunk[0]["transmission"]) / math.log(
            chunk[1]["k_r0"] / chunk[0]["k_r0"]
        )
        out[label] = {
            "transmission_by_k_r0": {f"{row['k_r0']:g}": sig(row["transmission"]) for row in chunk},
            "low_frequency_loglog_slope": sig(slope, 4),
            "low_frequency_power": power,
            "t_over_k_power_at_lowest_k": sig(chunk[0]["transmission"] / chunk[0]["k_r0"] ** power, 6),
        }
    k0 = K_GRID[0]
    analytic = 4.0 * k0**2 / (4.0 * k0**2 + math.pi**2)
    out["scalar_l0"]["t_over_matched_law_at_lowest_k"] = sig(rows[0]["transmission"] / analytic, 7)
    em_coeff = rows[len(K_GRID)]["transmission"] / k0**6
    signals = {}
    for label, k in (
        ("planck_throat_1_GeV", GEV_J / (HBAR * C / cwb.garattini_planck_limit()["r0_omega3_m"])),
        ("femto_throat_1_MeV", 1e-3 * GEV_J / (HBAR * C / R0_FEMTO)),
    ):
        require(k < 0.01, f"{label} lies outside the low-frequency regime (k r0 = {k})")
        signals[label] = {
            "k_r0": sig(k),
            "scalar_l0_matched_law": sig(4.0 * k**2 / (4.0 * k**2 + math.pi**2)),
            "em_l1_low_frequency_law": sig(em_coeff * k**6),
        }
    out["signals"] = signals
    return out


def build_result() -> dict[str, Any]:
    return {
        "sources": SOURCES,
        "constants": {"planck_length_m": sig(L_P), "planck_energy_GeV": sig(planck_energy_j() / GEV_J)},
        "helium": helium(),
        "species": species(),
        "throats": throats(),
        "mmp": mmp(),
        "transmission": transmission(),
    }


def run_self_test() -> None:
    result = build_result()
    require(result["helium"]["isotopes"]["helium_4"]["pressure_over_rest_energy"] < 0, "helium tension sign")
    # Mutant 1: a medium whose tension exceeds its rest energy must fail the NEC check.
    require(not nec_holds(1.0, -2.0 * C**2), "NEC check accepted tension above rest energy")
    # Mutant 2: with no potential the wave passes unreflected.
    flat = _free_transmission(0.3)
    require(abs(flat - 1.0) < 1e-8, f"free transmission {flat}")
    # Mutant 3: the omega = 1 species ratio differs from the omega = 3 one.
    require(abs(result["species"]["cutoff_length_over_r0_omega1"] - 1.703713) < 1e-5, "omega = 1 ratio moved")


def _free_transmission(k: float) -> float:
    big = 50.0
    u0 = complex(math.cos(k * big), math.sin(k * big))
    sol = integrate.solve_ivp(
        lambda x, y: [y[2], y[3], -k * k * y[0], -k * k * y[1]],
        (big, -big),
        [u0.real, u0.imag, -k * u0.imag, k * u0.real],
        method="DOP853",
        rtol=1e-11,
        atol=1e-13,
    )
    u = complex(sol.y[0, -1], sol.y[1, -1])
    du = complex(sol.y[2, -1], sol.y[3, -1])
    incoming = (u + du / (1j * k)) / 2.0 / complex(math.cos(-k * big), math.sin(-k * big))
    return 1.0 / abs(incoming) ** 2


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
    text = json.dumps(build_result(), indent=1, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check is not None:
        require(args.check.read_text(encoding="utf-8") == text, f"byte mismatch against {args.check}")
        print(f"cataldo_exotic_source_bounds check: PASS ({args.check})")
        return 0
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
