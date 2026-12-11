"""Engineering budget of the omega = 3 Casimir-like wormhole family.

Exploratory arithmetic on CODATA constants and the closed forms of the
reconciliation note; prints byte-stable JSON at six significant digits,
and at four for the growth times, whose retained multipliers carry four.
A key that begins `abs_` holds the magnitude of a negative quantity. The
entries of `unverified_inputs` are literature values quoted from memory.
"""

from __future__ import annotations

import json
import math

C = 299792458.0
G = 6.67430e-11
HBAR = 1.054571817e-34
PLANCK_LENGTH = math.sqrt(HBAR * G / C**3)
SOLAR_MASS = 1.3271244e20 / G
LIGHT_YEAR = 9.4607304725808e15
JULIAN_YEAR = 31557600.0
FORCE = C**4 / G
GROWTH_SLOPE = 0.6712
GROWTH_ISOTROPIC = 1.0731
ATOMIC_STRESS = 1.6e11
GRAPHENE_STRENGTH = 1.3e11
GRAPHENE_PAIR_AREAL_MASS = 1.526e-6
GRAPHITE_SPACING = 3.35e-10
CASIMIR_K = math.pi**2 * HBAR * C / 720


def sig(x: float, digits: int = 6) -> float:
    return float(f"{x:.{digits}g}")


def rounded(row: dict[str, float]) -> dict[str, float]:
    return {k: sig(v, 4 if k.startswith("growth_time") else 6) for k, v in row.items()}


def throat(r0: float) -> dict[str, float]:
    rho = FORCE / (24 * math.pi * r0**2)
    tension = 3 * rho
    budget = (4 / 3) * FORCE * r0
    return rounded(
        {
            "r0_m": r0,
            "r0_ly": r0 / LIGHT_YEAR,
            "abs_rho_J_m3": rho,
            "abs_rho_mass_equivalent_kg_m3": rho / C**2,
            "radial_tension_Pa": tension,
            "tangential_pressure_Pa": 2.5 * rho,
            "nec_mass_equivalent_density_floor_kg_m3": tension / C**2,
            "adm_mass_Msun": C**2 * r0 / (3 * G) / SOLAR_MASS,
            "abs_null_energy_2side_coord_Msun": budget / C**2 / SOLAR_MASS,
            "abs_null_energy_2side_proper_Msun": budget * math.pi / math.sqrt(3) / C**2 / SOLAR_MASS,
            "abs_null_energy_affine_J_m2": 2 * FORCE / (9 * math.sqrt(3) * r0),
            "light_time_r0_s": r0 / C,
            "growth_time_slope_s": GROWTH_SLOPE * r0 / C,
            "growth_time_isotropic_s": GROWTH_ISOTROPIC * r0 / C,
            "casimir_equal_density_gap_m": (math.pi**3 / 30) ** 0.25 * math.sqrt(PLANCK_LENGTH * r0),
            "tension_times_budget_squared_N3": tension * budget**2,
        }
    )


def r0_for_tension(tension: float) -> float:
    return C**2 / math.sqrt(8 * math.pi * G * tension)


def casimir(gap: float) -> dict[str, float]:
    rho = CASIMIR_K / gap**4
    per_area = rho * gap
    r0 = C**2 / math.sqrt(24 * math.pi * G * rho)
    allowance = per_area / C**2
    return rounded(
        {
            "gap_m": gap,
            "abs_rho_J_m3": rho,
            "abs_normal_stress_Pa": 3 * rho,
            "abs_energy_per_area_J_m2": per_area,
            "pair_areal_mass_allowance_kg_m2": allowance,
            "graphene_pair_over_allowance": GRAPHENE_PAIR_AREAL_MASS / allowance,
            "over_required_rho_at_1e8m": rho / (FORCE / (24 * math.pi * 1e16)),
            "r0_equal_density_m": r0,
            "r0_equal_density_ly": r0 / LIGHT_YEAR,
            "abs_null_energy_2side_coord_Msun": (4 / 3) * (C**2 / G) * r0 / SOLAR_MASS,
            "growth_time_slope_yr": GROWTH_SLOPE * r0 / C / JULIAN_YEAR,
        }
    )


def net_negative_gap(pair_areal_mass: float) -> float:
    return (CASIMIR_K / (C**2 * pair_areal_mass)) ** (1 / 3)


def gap_for_stress(stress: float) -> float:
    return (3 * CASIMIR_K / stress) ** 0.25


def build() -> dict[str, object]:
    stress_gap = gap_for_stress(ATOMIC_STRESS)
    mass_gap = net_negative_gap(GRAPHENE_PAIR_AREAL_MASS)
    return {
        "retained_inputs": {
            "atomic_stress_scale_Pa": ATOMIC_STRESS,
            "growth_isotropic_r0_over_c": GROWTH_ISOTROPIC,
            "growth_slope_r0_over_c": GROWTH_SLOPE,
        },
        "unverified_inputs": {
            "graphene_pair_areal_mass_kg_m2": GRAPHENE_PAIR_AREAL_MASS,
            "graphene_strength_Pa": GRAPHENE_STRENGTH,
            "graphite_interlayer_spacing_m": GRAPHITE_SPACING,
        },
        "throats": [throat(r) for r in (1.0, 1e3, 1e6, 1e8)],
        "throat_at_bulk_tension_limit_1.6e11_Pa": throat(r0_for_tension(ATOMIC_STRESS)),
        "throat_at_tension_1.3e11_Pa": throat(r0_for_tension(GRAPHENE_STRENGTH)),
        "throat_tension_force_c4_over_2G_N": sig(FORCE / 2),
        "casimir_gaps": [casimir(a) for a in (1e-6, 1e-7, 1e-8, 1e-9, GRAPHITE_SPACING)],
        "cavity_gap_at_stress_1.6e11_Pa_m": sig(stress_gap),
        "net_negative_gap_for_pair_areal_mass_1.526e-6_kg_m2_m": sig(mass_gap),
        "gap_window_stress_gap_over_mass_gap": sig(stress_gap / mass_gap),
        "pair_mass_over_allowance_at_stress_gap": sig((stress_gap / mass_gap) ** 3),
        "family_invariant_2_over_9pi_c4_over_G_cubed_N3": sig(2 / (9 * math.pi) * FORCE**3),
        "positive_omega_floor_1_over_8pi_c4_over_G_cubed_N3": sig(FORCE**3 / (8 * math.pi)),
    }


if __name__ == "__main__":
    print(json.dumps(build(), indent=1, sort_keys=True))
