"""Engineering budget of the omega = 3 Casimir-like wormhole family.

Exploratory arithmetic on CODATA constants and the closed forms of the
reconciliation note; prints byte-stable JSON (six significant digits).
"""

from __future__ import annotations

import json
import math

C = 299792458.0
G = 6.67430e-11
HBAR = 1.054571817e-34
PLANCK_LENGTH = 1.616255e-35
SOLAR_MASS = 1.3271244e20 / G
LIGHT_YEAR = 9.4607304725808e15
GROWTH_SLOPE = 0.6712
GROWTH_ISOTROPIC = 1.0731


def sig(x: float) -> float:
    return float(f"{x:.6g}")


def throat(r0: float) -> dict[str, float]:
    rho = C**4 / (24 * math.pi * G * r0**2)
    tension = 3 * rho
    budget = (4 / 3) * (C**4 / G) * r0
    row = {
        "r0_m": r0,
        "r0_ly": r0 / LIGHT_YEAR,
        "abs_rho_J_m3": rho,
        "radial_tension_Pa": tension,
        "tangential_pressure_Pa": 2.5 * rho,
        "dec_rest_density_floor_kg_m3": tension / C**2,
        "adm_mass_Msun": C**2 * r0 / (3 * G) / SOLAR_MASS,
        "null_energy_2side_coord_Msun": budget / C**2 / SOLAR_MASS,
        "null_energy_2side_proper_Msun": budget * math.pi / math.sqrt(3) / C**2 / SOLAR_MASS,
        "light_time_r0_s": r0 / C,
        "growth_time_slope_s": GROWTH_SLOPE * r0 / C,
        "growth_time_isotropic_s": GROWTH_ISOTROPIC * r0 / C,
        "casimir_equal_density_gap_m": (math.pi**3 / 30) ** 0.25 * math.sqrt(PLANCK_LENGTH * r0),
        "tension_times_budget_squared_N3": tension * budget**2,
    }
    return {k: sig(v) for k, v in row.items()}


def r0_for_tension(tension: float) -> float:
    return C**2 / math.sqrt(8 * math.pi * G * tension)


def casimir(gap: float) -> dict[str, float]:
    rho = math.pi**2 * HBAR * C / (720 * gap**4)
    per_area = rho * gap
    r0 = C**2 / math.sqrt(24 * math.pi * G * rho)
    row = {
        "gap_m": gap,
        "abs_rho_J_m3": rho,
        "pressure_Pa": 3 * rho,
        "energy_per_area_J_m2": per_area,
        "net_negative_plate_pair_areal_mass_kg_m2": per_area / C**2,
        "over_required_rho_at_1e8m": rho / (C**4 / (24 * math.pi * G * 1e16)),
        "r0_equal_density_m": r0,
        "r0_equal_density_ly": r0 / LIGHT_YEAR,
        "null_energy_2side_coord_Msun": (4 / 3) * (C**2 / G) * r0 / SOLAR_MASS,
    }
    return {k: sig(v) for k, v in row.items()}


def net_negative_gap(pair_areal_mass: float) -> float:
    return (math.pi**2 * HBAR / (720 * C * pair_areal_mass)) ** (1 / 3)


def build() -> dict[str, object]:
    return {
        "throats": [throat(r) for r in (1.0, 1e3, 1e6, 1e8)],
        "throat_at_bulk_tension_limit_1.6e11_Pa": throat(r0_for_tension(1.6e11)),
        "throat_at_tension_1.3e11_Pa": throat(r0_for_tension(1.3e11)),
        "casimir_gaps": [casimir(a) for a in (1e-6, 1e-7, 1e-8, 1e-9, 3.35e-10)],
        "net_negative_gap_for_pair_areal_mass_1.526e-6_kg_m2_m": sig(net_negative_gap(1.526e-6)),
        "family_invariant_2_over_9pi_c4_over_G_cubed_N3": sig(2 / (9 * math.pi) * (C**4 / G) ** 3),
    }


if __name__ == "__main__":
    print(json.dumps(build(), indent=1, sort_keys=True))
