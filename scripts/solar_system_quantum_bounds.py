"""First-principles quantum-hardware bounds and classical operator-factorization verification for solar-system search.

Claim tested (C_0): every quantum algorithm executing on current retained quantum hardware runs slower in wall-clock
time than classical hardware on archival solar-system moving-object and astrometric searches across TESS full-frame
cubes, Gaia DR3/DR4 astrometric transit catalogs, and multi-epoch orbit-linking datasets, across every solar-system
body class. The computation covers 9 retained devices, 6 modeled algorithm families and 5 search regimes under the cost
model of `evaluate_quantum_cell`; it bounds no algorithm outside them.

Arithmetic: deterministic float64 bounds and exact int64/int32 shift-tree counts derived from tracked repository
calibrations (`targets-v2.json`, `hardware.json`, `catalogue.json`, `box_kite_tuna_17_pre_t0_analysis.json`,
`garnet_grover_depth_sedenion_walsh_analysis.json`) and retained TESS/Gaia measurements (`grid-cost.tsv`,
`blind-s19-ccd3-wide-pattern-census-wide.json`, `blind-s19-ccd3-narrow-census-shift.json`). Zero random draws enter.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import resource
import subprocess
import sys
import time
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "gororoba_quantum"))

import parallel  # noqa: E402
from tess.blind_search import (  # noqa: E402
    ARCSEC_PER_RAD,
    KM_S_TO_AU_DAY,
    escape_speed_au_day,
    shift_sum,
    tangent_basis,
    velocity_grid,
)
from tess.operator_factorization import (  # noqa: E402
    EARTH_ORBITAL_SPEED_AU_DAY,
    GM_SUN_AU3_DAY2,
    _lagrange_fg_fifth_order,
    build_dyadic_track_tree,
    evaluate_dyadic_track_tree,
    fit_heliocentric_linear_track,
    fit_straight_track_4param,
    rk4_demodulated_linearity_supremum_px,
    segmented_partial_sum_gain,
)

INPUT_PATHS: dict[str, str] = {
    "heron_targets_v2": "docs/evidence/heron_platform/targets-v2.json",
    "iqm_hardware": "docs/evidence/iqm/hardware.json",
    "quandela_catalogue": "docs/evidence/quandela/catalogue.json",
    "tuna17_box_kite_t0": "results/quantum_inspire/box_kite_tuna_17_pre_t0_analysis.json",
    "garnet_grover_depth": "results/iqm/garnet_grover_depth_sedenion_walsh_analysis.json",
    "tess_grid_cost": "docs/evidence/tess-tglc-star-model/search-limits/grid-cost.tsv",
    "tess_wide_census": "docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-pattern-census-wide.json",
    "tess_narrow_shift_census": "docs/evidence/tess-tglc-star-model/blind-s19-ccd3-narrow-census-shift.json",
    "tess_known_body_counts": "docs/evidence/tess-tglc-star-model/search-limits/known-bodies-by-limit-counts.tsv",
}

# Minimal reversible 2-qubit gate count for one QRAM-free 32-bit coordinate/ephemeris phase-oracle iteration.
MINIMAL_ORACLE_CZ_PER_ITER: int = 128

ALGORITHMS: tuple[str, ...] = (
    "Q1_grover_amplitude_amplification",
    "Q2_ambainis_collision_or_qaoa_mwis",
    "Q3_qwht_qft_quantum_radon",
    "Q4_photonic_post_detection_interferometry",
    "Q5_qsvt_hhl_linear_whitening",
    "Q6_quantum_amplitude_estimation_null_tail",
)

# Below this coherent survival the tomography shot count is reported as unbounded.
QSVT_SURVIVAL_FLOOR: float = 1.0e-18

_COMBINED = frozenset({"zero_job_overhead", "one_shot_per_hypothesis", "parallel_copies", "unit_readout_multiplier"})
SENSITIVITY_ROWS: tuple[tuple[str, frozenset[str]], ...] = (
    ("model", frozenset()),
    ("zero_job_overhead", frozenset({"zero_job_overhead"})),
    ("one_shot_per_hypothesis", frozenset({"one_shot_per_hypothesis"})),
    ("parallel_copies", frozenset({"parallel_copies"})),
    ("free_coherent_qram", frozenset({"free_coherent_qram"})),
    ("noiseless", frozenset({"noiseless"})),
    ("combined", _COMBINED),
    ("combined_parallel_gates_free_qram", _COMBINED | {"half_chip_parallel_gates", "free_coherent_qram"}),
)
RELAXATIONS: frozenset[str] = frozenset().union(*(relax for _, relax in SENSITIVITY_ROWS))


def require(condition: bool, message: str) -> None:
    """Raise ValueError when an invariant or validation requirement fails (active under `python -O`)."""
    if not condition:
        raise ValueError(message)


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _log_grover_excess(k: int, theta: float, rate: float) -> float:
    """Log of the marked-state excess `exp(-k * rate) * sin^2((2k + 1) theta)` on the first Grover lobe."""
    return -float(k) * rate + 2.0 * math.log(math.sin(float(2 * k + 1) * theta))


def _noise_capped_grover_best(
    m_items: float,
    gamma_coh: float,
    g_iter_cz: float,
    delta_read: float,
) -> tuple[int, float, float]:
    """Return `(k_star, effective_contrast, min_shots_required)` under per-gate exponential contraction `gamma_coh`.

    After `k >= 1` Grover iterations on `M` hypotheses with per-iteration survival `exp(-gamma_coh * g_iter_cz)`,
    the marked-state signal excess above the maximally mixed background `1 / M` is bounded above by
    `excess(k) = exp(-k * gamma_coh * g_iter_cz) * sin^2((2k + 1) * arcsin(1 / sqrt(M)))`.
    `k_star` is the argmax over every integer `k` from 1 to the bound past which the excess is below `1e-12`,
    capped one step past the first amplitude peak: the excess is log-concave on that lobe, and every later lobe
    carries less survival. The shot count is `delta_read / max(excess(k_star) + 1 / M, 1 / M)`.
    """
    require(m_items >= 4.0 and gamma_coh >= 0.0 and g_iter_cz > 0.0 and delta_read >= 1.0, "invalid Grover inputs")
    theta = math.asin(1.0 / math.sqrt(m_items))
    rate = gamma_coh * g_iter_cz
    high = max(1, int(math.floor((math.pi / (4.0 * theta)) - 0.5)) + 1)
    if rate > 0.0:
        high = min(high, max(1, int(math.ceil(12.0 * math.log(10.0) / rate))))
    low = 1
    while low < high:
        mid = (low + high) // 2
        if _log_grover_excess(mid + 1, theta, rate) > _log_grover_excess(mid, theta, rate):
            low = mid + 1
        else:
            high = mid
    best_k = low
    log_surv = -float(best_k) * rate
    surv = 0.0 if log_surv < -700.0 else math.exp(log_surv)
    best_excess = surv * math.sin(float(2 * best_k + 1) * theta) ** 2

    # Total detection probability includes the incoherent background floor 1/M; expected shots >= delta_read / P_det.
    p_detect = min(1.0, max(best_excess + (1.0 / m_items), 1.0 / m_items))
    min_shots = delta_read / p_detect
    return best_k, best_excess, min_shots


def load_device_calibrations(root: Path) -> list[dict[str, Any]]:
    """Extract calibrated physical parameters and derived six-coefficient metrics for all 9 retained QPUs."""
    heron = json.loads((root / INPUT_PATHS["heron_targets_v2"]).read_text(encoding="utf-8"))
    iqm = json.loads((root / INPUT_PATHS["iqm_hardware"]).read_text(encoding="utf-8"))
    qd = json.loads((root / INPUT_PATHS["quandela_catalogue"]).read_text(encoding="utf-8"))
    qi = json.loads((root / INPUT_PATHS["tuna17_box_kite_t0"]).read_text(encoding="utf-8"))
    garnet_grover = json.loads((root / INPUT_PATHS["garnet_grover_depth"]).read_text(encoding="utf-8"))

    devices: list[dict[str, Any]] = []

    # 1. IBM Heron r2 devices (documented 20 us rep_delay floor, 2.0 s sub-job lock overhead).
    for name in ("ibm_fez", "ibm_kingston", "ibm_marrakesh"):
        b = heron["backends"][name]
        s = b["summary"]
        eps_2q = float(s["cz_error"]["median"])
        e_ro = min(float(s["readout_error"]["median"]), float(s["measure_2_error"]["median"]))
        t_meas_s = min(float(s["measure_duration_ns"]["median"]), float(s["measure_2_duration_ns"]["median"])) * 1e-9
        tau_2q_s = float(s["cz_duration_ns"]["median"]) * 1e-9
        gamma = -math.log(1.0 - eps_2q)
        delta_ro = 1.0 / ((1.0 - 2.0 * e_ro) ** 2)
        k_star, _, _ = _noise_capped_grover_best(1e6, gamma, float(MINIMAL_ORACLE_CZ_PER_ITER), delta_ro)
        devices.append(
            {
                "device": name,
                "provider": "ibm",
                "substrate": "superconducting_heavy_hex",
                "usable_qubits": int(max(b["health"]["component_sizes"])),
                "tau_2q_s": tau_2q_s,
                "eps_2q": eps_2q,
                "gamma_coh": gamma,
                "readout_error": e_ro,
                "delta_read": delta_ro,
                "t2_s": float(s["t2_us"]["median"]) * 1e-6,
                "rep_or_shot_floor_s": 20.0e-6 + t_meas_s,
                "job_overhead_s": 2.0,
                "k_star_minimal_oracle": k_star,
            }
        )

    # 2. IQM Resonance QPUs (measured 7.62 us/shot active-reset billing floor + 0.135 s fixed runtime).
    for qc in iqm["quantum_computers"]:
        alias = qc["alias"]
        if alias not in ("emerald", "garnet", "sirius"):
            continue
        med = qc["medians"]
        eps_2q = 1.0 - float(med["cz_irb_fidelity"])
        e_ro = 1.0 - float(med["readout_fidelity"])
        tau_2q_s = float(med["cz_duration_s"])
        # Sirius Star topology routes qubit-qubit CZ via MOVE-CZ-MOVE (3 operations).
        if alias == "sirius":
            eps_2q = min(0.5, 3.0 * eps_2q)
            tau_2q_s = 3.0 * tau_2q_s
        gamma = -math.log(1.0 - eps_2q)
        delta_ro = 1.0 / ((1.0 - 2.0 * e_ro) ** 2)
        k_star, _, _ = _noise_capped_grover_best(1e6, gamma, float(MINIMAL_ORACLE_CZ_PER_ITER), delta_ro)
        entry: dict[str, Any] = {
            "device": alias,
            "provider": "iqm",
            "substrate": "superconducting_star" if alias == "sirius" else "superconducting_square",
            "usable_qubits": int(qc["qubits"]),
            "tau_2q_s": tau_2q_s,
            "eps_2q": eps_2q,
            "gamma_coh": gamma,
            "readout_error": e_ro,
            "delta_read": delta_ro,
            "t2_s": float(med["t2_s"]),
            "rep_or_shot_floor_s": 7.62e-6,
            "job_overhead_s": 0.135,
            "k_star_minimal_oracle": k_star,
        }
        if alias == "garnet":
            d101 = garnet_grover["decisions"]["depth_law_101"]
            entry["measured_grover_3q_f_raw"] = float(d101["f_raw"])
            entry["measured_grover_3q_lambdas_raw"] = [
                float(d101["lambda_raw"]["1"]),
                float(d101["lambda_raw"]["2"]),
                float(d101["lambda_raw"]["3"]),
            ]
        devices.append(entry)

    # 3. Quantum Inspire Tuna-17 (measured r = 0.965358 per CZ, 2.6 s + 0.53 ms/shot).
    r_tuna = float(qi["stages"]["tuna_t0"]["r"])
    eps_tuna = 1.0 - r_tuna
    gamma_tuna = -math.log(r_tuna)
    e_ro_tuna = 0.034  # mean of P(1|0)=0.027 and P(0|1)=0.041 from 2026-11-16 characterization
    delta_tuna = 1.0 / ((1.0 - 2.0 * e_ro_tuna) ** 2)
    k_tuna, _, _ = _noise_capped_grover_best(1e6, gamma_tuna, float(MINIMAL_ORACLE_CZ_PER_ITER), delta_tuna)
    devices.append(
        {
            "device": "tuna_17",
            "provider": "quantum_inspire",
            "substrate": "superconducting_ninja_star",
            "usable_qubits": 17,
            "tau_2q_s": 60.0e-9,
            "eps_2q": eps_tuna,
            "gamma_coh": gamma_tuna,
            "readout_error": e_ro_tuna,
            "delta_read": delta_tuna,
            "t2_s": 22.9e-6,
            "rep_or_shot_floor_s": 5.3e-4,
            "job_overhead_s": 2.6,
            "k_star_minimal_oracle": k_tuna,
        }
    )

    # 4. Quandela Photonic Linear-Optical QPUs (Belenos 24m/12p, Ascella 12m/6p).
    for qd_name, modes, max_photons in (("qpu:belenos", 24, 12), ("qpu:ascella", 12, 6)):
        perfs = qd["processors"][qd_name]["perfs"]
        clk_hz = float(perfs["Clock (MHz)"]) * 1.0e6
        trans = float(perfs["Transmittance (%)"]) / 100.0
        hom = float(perfs["HOM (%)"]) / 100.0
        two_photon_rate_hz = clk_hz * (trans**2)
        devices.append(
            {
                "device": qd_name,
                "provider": "quandela",
                "substrate": "photonic_linear_optics",
                "usable_qubits": max_photons,
                "modes": modes,
                "tau_2q_s": 1.0 / two_photon_rate_hz,
                "eps_2q": 1.0 - hom,
                "gamma_coh": -math.log(hom),
                # Photon loss, not assignment error: the shot multiplier is the two-photon coincidence factor.
                "readout_error": None,
                "transmission_loss_per_photon": 1.0 - trans,
                "delta_read": 1.0 / (trans**2),
                "delta_read_model": "two_photon_coincidence_1_over_T_squared",
                "t2_s": 1.0 / clk_hz,
                "rep_or_shot_floor_s": 1.0 / two_photon_rate_hz,
                "job_overhead_s": 1.0,
                "k_star_minimal_oracle": 0,
            }
        )

    return devices


def load_search_regimes(root: Path) -> list[dict[str, Any]]:
    """Load the five archival solar-system search regimes from retained TESS and Gaia measurements."""
    wide = json.loads((root / INPUT_PATHS["tess_wide_census"]).read_text(encoding="utf-8"))
    grid_rows: list[dict[str, str]] = []
    with (root / INPUT_PATHS["tess_grid_cost"]).open(encoding="utf-8") as handle:
        grid_rows = list(csv.DictReader(handle, delimiter="\t"))

    points_30au = int(next(r["lattice_points"] for r in grid_rows if r["floor_au"] == "30" and r["disk_factor"] == "1"))
    points_2au = int(next(r["lattice_points"] for r in grid_rows if r["floor_au"] == "2" and r["disk_factor"] == "1"))
    wide_members = float(wide["strips"]["59-1-4"]["both"]["n_hat"] + wide["strips"]["59-1-3"]["both"]["n_hat"])

    return [
        {
            "regime": "R1_tess_slow_30_104au_ccd",
            "description": "Single-sector TESS 3-hour shift-and-stack (30 to 103.6 au, 64 cores x 65,536 pixels)",
            "hypotheses_M": float(points_30au) * 64.0 * 65536.0,
            "data_records_N": 190.0 * 2048.0 * 2048.0,
            "qrom_table_entries": 190.0 * 65536.0,
            "bins_per_hypothesis": 190.0,
            "mwis_candidates": 1.0e4,
            "classical_wall_s": 64.0 * 1.0,
            "classical_linear_stage_s": 190.0 * 0.012,
            "classical_mwis_stage_s": 1.0e-4,  # 1e4 thresholded core peaks x 10 ns classical NMS/branch-and-cut
            "n_linear_solves": 190.0,
            "oracle_cz_qram_free": 256,
            "condition_kappa": 4.6318e4,
            "n_linear_cols": 532,
        },
        {
            "regime": "R2_tess_fast_2_30au_30min_ccd",
            "description": "Single-sector TESS 30-minute fast-mover search (2 to 109.5 au, 1,198 cadences)",
            "hypotheses_M": float(points_2au) * 64.0 * 65536.0,
            "data_records_N": 1198.0 * 2048.0 * 2048.0,
            "qrom_table_entries": 1198.0 * 65536.0,
            "bins_per_hypothesis": 1198.0,
            "mwis_candidates": 2.5e4,
            "classical_wall_s": 64.0 * 1.0 * (float(points_2au) / float(points_30au)) * (1198.0 / 190.0) / 32.0,
            "classical_linear_stage_s": 1198.0 * 0.012,
            "classical_mwis_stage_s": 2.5e-4,
            "n_linear_solves": 1198.0,
            "oracle_cz_qram_free": 512,
            "condition_kappa": 4.6318e4,
            "n_linear_cols": 532,
        },
        {
            "regime": "R3_tess_cross_sector_wide_family",
            "description": "Two-sector (59 and 73) wide Keplerian orbit family linking (single realization)",
            "hypotheses_M": wide_members,
            "data_records_N": 4.0 * 600000.0 * 189.0,
            "qrom_table_entries": 2.0 * 280466.0,
            "bins_per_hypothesis": 378.0,
            "mwis_candidates": 5.0e4,
            "classical_wall_s": wide_members * 1.7086e-6,
            "classical_linear_stage_s": 4.0 * 0.35,
            "classical_mwis_stage_s": 5.0e-4,
            "n_linear_solves": 4.0,
            "oracle_cz_qram_free": 512,
            "condition_kappa": 1.0e2,
            "n_linear_cols": 6,
        },
        {
            "regime": "R4_gaia_unassociated_transit_linking",
            "description": "Gaia DR3/DR4 unassociated transit tracklet linking and MWIS conflict resolution",
            "hypotheses_M": 1.0e8,
            "data_records_N": 1.0e5,
            "qrom_table_entries": 1.0e5,
            "bins_per_hypothesis": 16.0,
            "mwis_candidates": 1.0e5,
            "classical_wall_s": 0.45,
            "classical_linear_stage_s": 0.020,
            "classical_mwis_stage_s": 1.0e-3,
            "n_linear_solves": 1.0e4,
            "oracle_cz_qram_free": 384,
            "condition_kappa": 2.5e2,
            "n_linear_cols": 6,
        },
        {
            "regime": "R5_gaia_reflex_and_tess_occultation",
            "description": "Gaia barycentric reflex / microlensing and TESS 20-second Fresnel occultation scan",
            "hypotheses_M": 2.5e7,
            "data_records_N": 5.0e6,
            "qrom_table_entries": 5.0e6,
            "bins_per_hypothesis": 256.0,
            "mwis_candidates": 5.0e3,
            "classical_wall_s": 0.80,
            "classical_linear_stage_s": 0.050,
            "classical_mwis_stage_s": 5.0e-5,
            "n_linear_solves": 1.0e3,
            "oracle_cz_qram_free": 256,
            "condition_kappa": 1.2e3,
            "n_linear_cols": 8,
        },
    ]


def _qrom_gates(entries: float) -> float:
    """Two-qubit gates that load and unload a lookup table by unary iteration, at one gate an entry each way."""
    return 2.0 * max(entries - 1.0, 0.0)


def evaluate_quantum_cell(
    device: dict[str, Any],
    algorithm: str,
    regime: dict[str, Any],
    relaxations: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Compute the modeled lower bound on `T_quantum_s` and upper bound on `S = T_cl / T_q` under the cost model.

    `relaxations` names optimistic departures from the model (`RELAXATIONS`). A cell the model cannot bound
    (no deterministic photonic entangler, or QSVT survival below `QSVT_SURVIVAL_FLOOR`) reads `bounded: False`
    with `None` time and speedup.
    """
    require(relaxations <= RELAXATIONS, "unknown relaxation")
    m_hyp = float(regime["hypotheses_M"])
    qrom_entries = float(regime["qrom_table_entries"])
    t_cl_stage = float(regime["classical_wall_s"])
    tau_2q = float(device["tau_2q_s"])
    gamma = 0.0 if "noiseless" in relaxations else float(device["gamma_coh"])
    delta_ro = 1.0 if "unit_readout_multiplier" in relaxations else float(device["delta_read"])
    t_shot_base = float(device["rep_or_shot_floor_s"])
    t_job = 0.0 if "zero_job_overhead" in relaxations else float(device["job_overhead_s"])
    usable = int(device["usable_qubits"])
    index_qubits = math.ceil(math.log2(m_hyp))
    # Independent circuit copies side by side, and two-qubit layers executed on disjoint pairs.
    copies = float(max(1, usable // index_qubits)) if "parallel_copies" in relaxations else 1.0
    gate_parallel = float(max(1, usable // 2)) if "half_chip_parallel_gates" in relaxations else 1.0
    gate_s = tau_2q / gate_parallel
    bounded = True
    unbounded_reason = None
    is_photonic = device["substrate"] == "photonic_linear_optics"
    # Cost of unary-iteration QROM (Babbush et al. 2018), 2 * (L - 1) two-qubit gates: one construction's cost, not a
    # lower bound over all lookups (select-swap trades extra qubits for fewer gates).
    has_qram = bool(device.get("has_coherent_qram", False)) or "free_coherent_qram" in relaxations
    g_qrom = 0.0 if has_qram else _qrom_gates(qrom_entries)

    if algorithm == "Q1_grover_amplitude_amplification":
        if is_photonic:
            # Passive linear optics lacks deterministic multi-qubit reversible phase-oracle arithmetic; postselected
            # KLM CZ succeeds with p <= 1/9 per gate, multiplying shot count by >= 9^G_iter (capped at 1e30 s).
            bounded, unbounded_reason = False, "no_deterministic_photonic_entangler"
            t_q = math.inf
            limiter = "alpha_load_and_photonic_klm_postselection"
        else:
            g_iter = float(regime["oracle_cz_qram_free"]) + g_qrom
            k_star, _, min_shots = _noise_capped_grover_best(m_hyp, gamma, g_iter, delta_ro)
            t_shot = t_shot_base + float(k_star) * g_iter * gate_s
            t_q = t_job + min_shots * t_shot / copies
            limiter = "gamma_coh_and_alpha_load_no_qram"

    elif algorithm == "Q2_ambainis_collision_or_qaoa_mwis":
        # Compare QAOA against the classical MWIS conflict-resolution stage on identical subproblem count, and
        # Ambainis quantum-walk collision search against full hypothesis search; grant the QPU the better ratio.
        if is_photonic:
            bounded, unbounded_reason = False, "no_deterministic_photonic_entangler"
            t_q = math.inf
            limiter = "photonic_no_deterministic_qubo_entangler"
        else:
            # Route A: Ambainis quantum walk over M hypotheses with QROM data lookup per walk step.
            g_walk = 1.5 * float(regime["oracle_cz_qram_free"]) + g_qrom
            k_walk, _, walk_shots = _noise_capped_grover_best(m_hyp, gamma, g_walk, delta_ro)
            t_q_walk = t_job + walk_shots * (t_shot_base + float(k_walk) * g_walk * gate_s) / copies
            s_walk = t_cl_stage / t_q_walk

            # Route B: QAOA on partitioned conflict subgraphs vs the classical MWIS conflict-resolution stage.
            t_cl_mwis = float(regime["classical_mwis_stage_s"])
            n_subproblems = max(1.0, float(regime["mwis_candidates"]) / float(max(device["usable_qubits"], 1)))
            qaoa_depth_cz = 24.0  # p=4 layers, degree-3 conflict graph routed on chip
            surv = math.exp(-gamma * qaoa_depth_cz)
            shots_per_eval = max(256.0, delta_ro / max(surv * surv, 1e-12))
            t_q_mwis = t_job + n_subproblems * 10.0 * shots_per_eval * (t_shot_base + qaoa_depth_cz * gate_s) / copies
            s_mwis = t_cl_mwis / t_q_mwis

            if s_mwis >= s_walk:
                t_cl_stage = t_cl_mwis
                t_q = t_q_mwis
                limiter = "beta_clock_and_subjob_latency_vs_subms_branch_and_cut"
            else:
                t_q = t_q_walk
                limiter = "alpha_load_qrom_and_gamma_coh_quantum_walk"

    elif algorithm == "Q3_qwht_qft_quantum_radon":
        # Encoding qrom_entries classical amplitudes requires >= 2 * qrom_entries 2-qubit gates, and reading out
        # unknown sparse peaks of energy fraction ~ 1/M requires >= M * delta_read shots.
        state_prep_gates = max(g_qrom, 2.0 * qrom_entries)
        t_shot = t_shot_base + state_prep_gates * gate_s
        t_q = t_job + m_hyp * delta_ro * t_shot / copies
        limiter = "alpha_load_state_prep_and_readout_sampling_bound"

    elif algorithm == "Q4_photonic_post_detection_interferometry":
        # Data-processing inequality (eta_DPI = 0): archival FITS/Gaia intensities already collapsed optical phase at
        # the spacecraft focal plane; combining `bins_per_hypothesis` classical numbers per trial track requires
        # `ceil(bins / modes)` thermo-optic mesh settings per hypothesis on photonic QPUs (or state-prep + 256 shots
        # per hypothesis on gate-model QPUs).
        bins_hyp = float(regime["bins_per_hypothesis"])
        assumption = None
        if is_photonic:
            modes = max(float(device.get("modes", device["usable_qubits"])), 1.0)
            passes_per_hyp = math.ceil(bins_hyp / modes)
            t_per_mesh = max(0.010, 1000.0 * t_shot_base)
            t_q = t_job + m_hyp * float(passes_per_hyp) * t_per_mesh
        else:
            # A gate-model chip has no interferometer mesh: the cell prepares the trial phases as a circuit and samples
            # it, at an assumed shot count per hypothesis.
            one_shot = "one_shot_per_hypothesis" in relaxations
            shots_hyp = 1.0 if one_shot else 256.0
            prep_cz = 0.0 if one_shot else 2.0 * bins_hyp
            t_q = t_job + m_hyp * shots_hyp * delta_ro * (t_shot_base + prep_cz * gate_s) / copies
            assumption = "gate_model_state_preparation_with_assumed_256_shots_per_hypothesis"
        limiter = "eta_dpi_focal_plane_phase_collapse_and_reconfig_rate"

    elif algorithm == "Q5_qsvt_hhl_linear_whitening":
        # Like-for-like comparison against the regime's linear whitening / GLS stage (`n_linear_solves` systems).
        # QSVT/HHL scales as kappa * block-encoding depth per shot and n_cols / eps^2 shots for full vector readout.
        t_cl_stage = float(regime["classical_linear_stage_s"])
        n_solves = float(regime["n_linear_solves"])
        kappa = float(regime["condition_kappa"])
        n_cols = float(regime["n_linear_cols"])
        g_qsvt = kappa * 32.0
        surv = 0.0 if gamma * g_qsvt > 700.0 else math.exp(-gamma * g_qsvt)
        if surv < QSVT_SURVIVAL_FLOOR:
            bounded, unbounded_reason = False, "qsvt_survival_below_floor"
            t_q = math.inf
        else:
            tomography_shots = n_cols * 1.0e4 * delta_ro / surv
            t_q = t_job + n_solves * tomography_shots * (t_shot_base + g_qsvt * gate_s) / copies
        limiter = "kappa_cond_qsvt_depth_and_tomographic_readout"

    elif algorithm == "Q6_quantum_amplitude_estimation_null_tail":
        if is_photonic:
            bounded, unbounded_reason = False, "no_deterministic_photonic_entangler"
            t_q = math.inf
            limiter = "photonic_no_coherent_qae_phase_estimation"
        else:
            # QAE for p = 1e-3 null tail wraps an inner oracle over the M-member family maximum + QROM data access.
            g_inner = float(regime["oracle_cz_qram_free"]) * 16.0 + g_qrom
            k_star, _, min_shots = _noise_capped_grover_best(m_hyp, gamma, g_inner, delta_ro)
            t_q = t_job + 32.0 * min_shots * (t_shot_base + float(k_star) * g_inner * gate_s) / copies
            limiter = "gamma_coh_and_alpha_load_inner_family_max_oracle"
    else:
        raise ValueError(f"unknown algorithm {algorithm!r}")

    result = {
        "device": device["device"],
        "algorithm": algorithm,
        "regime": regime["regime"],
        "t_classical_s": t_cl_stage,
        "bounded": bounded,
        "t_quantum_lower_bound_s": t_q if bounded else None,
        "speedup_upper_bound": t_cl_stage / t_q if bounded else None,
        "limiting_coefficient": limiter,
        "required_qubits": index_qubits,
        "executable": index_qubits <= usable,
    }
    if not bounded:
        result["unbounded_reason"] = unbounded_reason
    if unbounded_reason == "qsvt_survival_below_floor":
        # Survival held at the floor understates the shot count, so this is an upper bound on the speedup.
        floor_time = t_job + float(regime["n_linear_solves"]) * (
            float(regime["n_linear_cols"]) * 1.0e4 * delta_ro / QSVT_SURVIVAL_FLOOR
        ) * (t_shot_base + float(regime["condition_kappa"]) * 32.0 * gate_s)
        result["speedup_below"] = t_cl_stage / floor_time
    if algorithm == "Q4_photonic_post_detection_interferometry" and assumption is not None:
        result["assumption"] = assumption
    return result


def _summarize_cells(cells: list[dict[str, Any]]) -> dict[str, Any]:
    """Maximum over bounded cells, over executable bounded cells, and the count of cells at or above unit speedup."""
    bounded = [c for c in cells if c["bounded"]]
    runnable = [c for c in bounded if c["executable"]]
    top = max(bounded, key=lambda c: float(c["speedup_upper_bound"]))
    return {
        "max_speedup_upper_bound": float(top["speedup_upper_bound"]),
        "max_cell": f"{top['device']}/{top['algorithm'][:2]}/{top['regime'][:2]}",
        "max_executable_speedup_upper_bound": max(float(c["speedup_upper_bound"]) for c in runnable),
        "cells_at_or_above_unit_speedup": sum(float(c["speedup_upper_bound"]) >= 1.0 for c in bounded),
    }


def compute_sensitivity(devices: list[dict[str, Any]], regimes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Recompute the whole matrix under each optimistic relaxation of the cost model."""
    return [
        {
            "row": name,
            "relaxations": sorted(relax),
            **_summarize_cells(
                [evaluate_quantum_cell(d, alg, reg, relax) for d in devices for alg in ALGORITHMS for reg in regimes]
            ),
        }
        for name, relax in SENSITIVITY_ROWS
    ]


def compute_fault_tolerant_crossover(regimes: list[dict[str, Any]]) -> dict[str, Any]:
    """Solve analytically for the minimum fault-tolerant quantum hardware parameters where `S = T_cl / T_q = 1`."""
    wide = next(r for r in regimes if r["regime"] == "R3_tess_cross_sector_wide_family")
    m_wide = float(wide["hypotheses_M"])
    t_cl_wide = float(wide["classical_wall_s"])
    g_iter_wide = float(wide["oracle_cz_qram_free"])

    # Ideal Grover iterations k_ideal = (pi / 4) * sqrt(M); coherent survival >= 1/e requires
    # k_ideal * G_iter * eps_2q <= 1 => eps_2q_star = 1 / (k_ideal * G_iter).
    k_ideal = (math.pi / 4.0) * math.sqrt(m_wide)
    d_2q_star = k_ideal * g_iter_wide
    # Without coherent memory each iteration also loads the ephemeris table twice, as evaluate_quantum_cell charges it.
    g_iter_free = g_iter_wide + _qrom_gates(float(wide["qrom_table_entries"]))
    d_2q_free = k_ideal * g_iter_free
    eps_2q_star_coherence = 1.0 / d_2q_star

    # Wall-clock parity T_q = k_ideal * G_iter * tau_logical <= T_cl_wide bounds logical gate time by T_cl / D_2q_star.
    tau_logical_max_s = t_cl_wide / d_2q_star

    # For R1 pixel shift-and-stack (N_bits = 190 * 2048^2 * 32 bits, T_cl = 64 s), k_ideal coherent QRAM queries must
    # address the cube inside 64 s => B_QRAM_star = N_bits * k_ideal_R1 / T_cl_R1.
    r1 = next(r for r in regimes if r["regime"] == "R1_tess_slow_30_104au_ccd")
    n_bits_r1 = float(r1["data_records_N"]) * 32.0
    k_ideal_r1 = (math.pi / 4.0) * math.sqrt(float(r1["hypotheses_M"]))
    b_qram_star_bits_per_s = (n_bits_r1 * k_ideal_r1) / float(r1["classical_wall_s"])

    return {
        "wide_orbit_hypotheses_M": m_wide,
        "wide_grover_iterations_ideal": k_ideal,
        "wide_coherent_2q_depth_star": d_2q_star,
        "wide_eps_2q_star": eps_2q_star_coherence,
        "wide_max_logical_2q_gate_time_s": tau_logical_max_s,
        "wide_min_logical_qubits": 160,  # 6x32-bit state/ephemeris registers + reversible Kepler workspace
        # eps* = 1 / D is the gate error at which the circuit survives with probability 1/e.
        "survival_convention": "1/e",
        "wide_eps_2q_star_at_survival_0p9": -math.log(0.9) / d_2q_star,
        "wide_qram_free_gates_per_iteration": g_iter_free,
        "wide_qram_free_coherent_2q_depth_star": d_2q_free,
        "wide_qram_free_eps_2q_star": 1.0 / d_2q_free,
        "wide_qram_free_max_logical_2q_gate_time_s": t_cl_wide / d_2q_free,
        "r1_grover_iterations_ideal": k_ideal_r1,
        "r1_qram_coherent_bandwidth_star_bits_per_s": b_qram_star_bits_per_s,
    }


def _synthetic_sector19_geometry(
    n_bins: int = 190,
    span_days: float = 24.97,
) -> tuple[np.ndarray, np.ndarray, float, np.ndarray, np.ndarray]:
    """Deterministic TESS-like 24.97-day sector epochs (with 1.2-day mid-sector perigee gap) and observer path."""
    half = n_bins // 2
    t_left = np.linspace(-span_days / 2.0, -0.6, half)
    t_right = np.linspace(0.6, span_days / 2.0, n_bins - half)
    times = np.concatenate((t_left, t_right))
    w = EARTH_ORBITAL_SPEED_AU_DAY * times
    # Include Earth heliocentric motion plus TESS 13.7-day lunar-resonant geocentric ellipse (~0.0025 au semi-major).
    w_tess = (2.0 * math.pi / 13.7) * times
    obs_xyz = np.stack(
        (
            np.cos(w) + 0.0025 * np.cos(w_tess),
            np.sin(w) + 0.0020 * np.sin(w_tess),
            0.0010 * np.sin(w_tess),
        ),
        axis=-1,
    )
    t0 = 0.0
    obs0 = np.array([1.0025, 0.0, 0.0], dtype=np.float64)
    # Typical high-latitude / ecliptic-offset sector 19 pointing direction.
    n0 = np.array([0.82, 0.35, 0.45265881], dtype=np.float64)
    n0 /= np.linalg.norm(n0)
    return times, obs_xyz, t0, obs0, n0


def _rounded_tracks_at_distance(
    delta_au: float,
    n_bins: int = 190,
    span_days: float = 24.97,
) -> tuple[np.ndarray, np.ndarray]:
    """Build distinct integer shift tracks `(dx, dy)` for `velocity_grid` at `delta_au`."""
    times, obs_xyz, t0, obs0, n0 = _synthetic_sector19_geometry(n_bins=n_bins, span_days=span_days)
    vels = velocity_grid(n0, delta_au, span_days, pixel_arcsec=21.0)
    east, north = tangent_basis(n0)
    tau = times - t0
    # Vectorized gnomonic projection for all M velocities x N_t bins: p = delta*n0 + tau*v - (obs - obs0).
    d_obs = obs_xyz - obs0[None, :]
    p_x = delta_au * n0[0] + np.outer(vels[:, 0], tau) - d_obs[None, :, 0]
    p_y = delta_au * n0[1] + np.outer(vels[:, 1], tau) - d_obs[None, :, 1]
    p_z = delta_au * n0[2] + np.outer(vels[:, 2], tau) - d_obs[None, :, 2]

    depth = p_x * n0[0] + p_y * n0[1] + p_z * n0[2]
    scale = ARCSEC_PER_RAD / 21.0
    xi_px = ((p_x * east[0] + p_y * east[1] + p_z * east[2]) / depth) * scale
    eta_px = ((p_x * north[0] + p_y * north[1] + p_z * north[2]) / depth) * scale
    dx = np.rint(xi_px).astype(np.int32)
    dy = np.rint(eta_px).astype(np.int32)

    # Deduplicate identical rounded tracks as Stage 1/2/3 blind_search does.
    packed = np.ascontiguousarray(np.hstack((dx, dy)), dtype=np.int32)
    row_dtype = np.dtype((np.void, packed.dtype.itemsize * packed.shape[1]))
    _, first_idx = np.unique(packed.view(row_dtype).ravel(), return_index=True)
    keep = np.sort(first_idx)
    return dx[keep], dy[keep]


def _compression_row(case: tuple[float, int]) -> dict[str, Any]:
    """Addition counts of the track tree for one distance floor and bin count."""
    delta_au, n_bins = case
    dx, dy = _rounded_tracks_at_distance(delta_au, n_bins=n_bins)
    tree = build_dyadic_track_tree(dx, dy)
    return {
        "delta_au": delta_au,
        "n_bins": n_bins,
        "distinct_tracks": tree.n_tracks,
        "tree_additions": tree.tree_additions,
        "brute_additions": tree.brute_additions,
        "compression_ratio": tree.compression_ratio,
    }


def run_compression_sweep() -> dict[str, list[dict[str, Any]]]:
    """Compression against the track count (distance floor) and against the bin count at 30 au."""
    by_tracks = [(d, 190) for d in (100.0, 60.0, 45.0, 30.0, 22.0, 15.0, 12.0, 10.0, 8.0)]
    by_bins = [(30.0, n) for n in (48, 96, 190, 380)]
    rows = parallel.ordered_map(_compression_row, [*by_tracks, *by_bins], min_items=2)
    return {"by_track_count": rows[: len(by_tracks)], "by_bin_count": rows[len(by_tracks) :]}


def measure_cost_worker(mode: str) -> dict[str, Any]:
    """Wall time and peak resident memory of one evaluator on 1000 tracks of the 30 au bank, 74 x 178 frame."""
    dx, dy = _rounded_tracks_at_distance(30.0)
    keep = np.linspace(0, len(dx) - 1, 1000).astype(int)
    dx, dy = dx[keep], dy[keep]
    frame, row, col = np.indices((190, 74, 178), dtype=np.float64)
    cube = np.sin(0.17 * frame + 0.31 * row - 0.23 * col)
    del frame, row, col
    start = time.perf_counter()
    if mode == "tree":
        out = evaluate_dyadic_track_tree(cube, build_dyadic_track_tree(dx, dy))
    else:
        out = np.empty((len(dx), 74, 178))
        for track in range(len(dx)):
            out[track] = shift_sum(cube, dx[track], dy[track])
    wall = time.perf_counter() - start
    require(out.shape == (1000, 74, 178), "cost run shape")
    return {
        "mode": mode,
        "wall_s": round(wall, 2),
        "peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024,
    }


def measure_costs() -> dict[str, Any]:
    """Run each evaluator five times, alternating, each in its own process.

    Timings vary with the host and its load, so they stay outside the byte-compared record.
    """
    samples: dict[str, list[dict[str, Any]]] = {"shift_sum": [], "tree": []}
    for _ in range(5):
        for mode, runs in samples.items():
            done = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve()), "--cost-worker", mode],
                capture_output=True,
                text=True,
                check=True,
            )
            runs.append(json.loads(done.stdout))
    summary = {
        mode: {
            "wall_s": sorted(run["wall_s"] for run in runs),
            "peak_rss_mib": max(run["peak_rss_mib"] for run in runs),
        }
        for mode, runs in samples.items()
    }
    return {"tracks": 1000, "bins": 190, "frame": [74, 178], "evaluators": summary}


def _shift_sum_parity_chunk(
    item: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, tuple[slice, slice]],
) -> tuple[float, int]:
    """Largest core difference between tree stacks and `shift_sum` over one chunk of tracks, float64 then int64."""
    cube_f64, cube_i64, stacks_f64, stacks_i64, dxs, dys, (core_y, core_x) = item
    f64_diff, i64_diff = 0.0, 0
    for stack_f64, stack_i64, dx, dy in zip(stacks_f64, stacks_i64, dxs, dys, strict=True):
        ref_f64 = shift_sum(cube_f64, dx, dy)
        ref_i64 = shift_sum(cube_i64.astype(np.float64), dx, dy).astype(np.int64)
        f64_diff = max(f64_diff, float(np.max(np.abs(stack_f64[core_y, core_x] - ref_f64[core_y, core_x]))))
        i64_diff = max(i64_diff, int(np.max(np.abs(stack_i64[core_y, core_x] - ref_i64[core_y, core_x]))))
    return f64_diff, i64_diff


def run_dyadic_dag_benchmarks() -> dict[str, Any]:
    """Verify `DyadicTrackTree` parity with `shift_sum` at 30 au and count additions at 30 au and 15 au."""
    dx30, dy30 = _rounded_tracks_at_distance(30.0)
    tree30 = build_dyadic_track_tree(dx30, dy30)

    # Parity runs on a strided cover of the 30 au bank over a deterministic wave cube (12x12 core plus shift margins).
    mx, my = tree30.max_abs_dx, tree30.max_abs_dy
    ny, nx = 12 + 2 * my, 12 + 2 * mx
    t_idx = np.arange(tree30.n_bins, dtype=np.float64)[:, None, None]
    y_idx = np.arange(ny, dtype=np.float64)[None, :, None]
    x_idx = np.arange(nx, dtype=np.float64)[None, None, :]
    cube_f64 = np.sin(0.17 * t_idx + 0.31 * y_idx - 0.23 * x_idx) + 0.5 * np.cos(0.11 * t_idx * x_idx * 0.01)
    cube_i64 = np.rint(cube_f64 * 10000.0).astype(np.int64)

    stack_f64 = evaluate_dyadic_track_tree(cube_f64, tree30)
    stack_i64 = evaluate_dyadic_track_tree(cube_i64, tree30)

    # Compare against exact `blind_search.shift_sum` across a deterministic strided cover of 128 tracks + extrema.
    sample_ids = sorted(set(np.linspace(0, tree30.n_tracks - 1, min(128, tree30.n_tracks), dtype=int).tolist()))
    core = (slice(my, ny - my), slice(mx, nx - mx))
    chunks = [sample_ids[k : k + 16] for k in range(0, len(sample_ids), 16)]
    diffs = parallel.ordered_map(
        _shift_sum_parity_chunk,
        [(cube_f64, cube_i64, stack_f64[ids], stack_i64[ids], dx30[ids], dy30[ids], core) for ids in chunks],
        min_items=2,
    )
    max_f64_diff = max(d[0] for d in diffs)
    max_i64_diff = max(d[1] for d in diffs)

    dx15, dy15 = _rounded_tracks_at_distance(15.0)
    tree15 = build_dyadic_track_tree(dx15, dy15)

    segment_gains_15au = parallel.ordered_map(
        partial(segmented_partial_sum_gain, dx15, dy15), [1, 2, 4, 8, 16], min_items=2
    )

    return {
        "grid_30au": {
            "distinct_tracks": tree30.n_tracks,
            "n_bins": tree30.n_bins,
            "brute_additions": tree30.brute_additions,
            "tree_additions": tree30.tree_additions,
            "compression_ratio": tree30.compression_ratio,
            "max_core_float64_abs_diff": max_f64_diff,
            "max_core_int64_abs_diff": max_i64_diff,
        },
        "grid_15au": {
            "distinct_tracks": tree15.n_tracks,
            "n_bins": tree15.n_bins,
            "brute_additions": tree15.brute_additions,
            "tree_additions": tree15.tree_additions,
            "compression_ratio": tree15.compression_ratio,
            "segmented_partial_sum_gains": segment_gains_15au,
        },
    }


def _simulate_two_body_radec(
    times: np.ndarray,
    obs_xyz: np.ndarray,
    r0_vec: np.ndarray,
    v0_vec: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Fourth-order RK4 two-body truth trajectory projected to apparent ICRF `(ra_deg, dec_deg)`."""
    mid = int(times.size // 2)
    t0 = float(times[mid])

    def accel(pos: np.ndarray) -> np.ndarray:
        return -GM_SUN_AU3_DAY2 * pos / (float(np.linalg.norm(pos)) ** 3)

    positions = np.empty((times.size, 3), dtype=np.float64)
    for idx, t_target in enumerate(times):
        dt_total = float(t_target) - t0
        n_sub = max(1, int(math.ceil(abs(dt_total) / 0.05)))
        h = dt_total / float(n_sub)
        x = r0_vec.copy()
        v = v0_vec.copy()
        for _ in range(n_sub):
            k1x, k1v = v, accel(x)
            k2x, k2v = v + 0.5 * h * k1v, accel(x + 0.5 * h * k1x)
            k3x, k3v = v + 0.5 * h * k2v, accel(x + 0.5 * h * k2x)
            k4x, k4v = v + h * k3v, accel(x + h * k3x)
            x = x + (h / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
            v = v + (h / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        positions[idx] = x

    rel = positions - obs_xyz
    ra = np.degrees(np.arctan2(rel[:, 1], rel[:, 0])) % 360.0
    dec = np.degrees(np.arcsin(rel[:, 2] / np.linalg.norm(rel, axis=-1)))
    return ra, dec


def _ephemeris_case(job: tuple[dict[str, Any], np.ndarray, np.ndarray]) -> dict[str, Any]:
    """Fit one body class of the ephemeris benchmark: the 6-parameter solver and the 4-parameter straight track."""
    item, times, obs_xyz = job
    mid = int(times.size // 2)
    obs0 = obs_xyz[mid]
    r0_vec = np.asarray(item["r0_vec"], dtype=np.float64)
    r0_mag = float(np.linalg.norm(r0_vec))
    v_esc = escape_speed_au_day(r0_mag)
    p0 = r0_vec - obs0
    true_delta = float(np.linalg.norm(p0))
    true_pi = 1.0 / true_delta
    n0 = p0 / true_delta
    east, north = tangent_basis(n0)
    ft_e, ft_n = item["v_frac_tan"]
    fr = float(item["v_frac_rad"])
    v0_vec = v_esc * (ft_e * east + ft_n * north + fr * n0)
    if "v_inf_km_s" in item:
        speed = math.hypot(float(item["v_inf_km_s"]) * KM_S_TO_AU_DAY, v_esc)
        v0_vec = v0_vec * (speed / float(np.linalg.norm(v0_vec)))
    speed_over_esc = float(np.linalg.norm(v0_vec)) / v_esc

    ra_deg, dec_deg = _simulate_two_body_radec(times, obs_xyz, r0_vec, v0_vec)
    fit6 = fit_heliocentric_linear_track(times, ra_deg, dec_deg, obs_xyz, t0=float(times[mid]))
    straight_max_px, straight_rms_px = fit_straight_track_4param(
        times, ra_deg, dec_deg, obs_xyz, t0=float(times[mid]), delta_au_fixed=30.0
    )
    pi_rel_err = abs(fit6.pi_delta_inv_au - true_pi) / true_pi

    return {
        "body_class": str(item["body_class"]),
        "heliocentric_r_au": r0_mag,
        "true_delta_au": true_delta,
        "fitted_delta_au": fit6.delta_au,
        "pi_delta_rel_error": pi_rel_err,
        "speed_over_escape": speed_over_esc,
        "v_inf_km_s": (v_esc / KM_S_TO_AU_DAY) * math.sqrt(max(0.0, speed_over_esc**2 - 1.0)),
        "is_unbound_hyperbolic": speed_over_esc > 1.0,
        "fit6_max_residual_px": fit6.max_residual_px,
        "fit6_rms_residual_px": fit6.rms_residual_px,
        "straight4_30au_max_residual_px": straight_max_px,
        "straight4_30au_rms_residual_px": straight_rms_px,
    }


def run_ephemeris_benchmarks() -> list[dict[str, Any]]:
    """Test the 6-parameter linear inverse-distance + solar-gravity solver across bound and unbound body classes."""
    times, obs_xyz, _, _, _ = _synthetic_sector19_geometry(n_bins=64, span_days=24.97)

    # Representative solar-system classes, including radial velocity and unbound hyperbolic excess.
    cases: list[dict[str, Any]] = [
        {
            "body_class": "main_belt_asteroid_2.5au",
            "r0_vec": np.array([2.25, 0.95, 0.35], dtype=np.float64),
            "v_frac_tan": (0.62, 0.21),
            "v_frac_rad": 0.28,
        },
        {
            "body_class": "centaur_12au",
            "r0_vec": np.array([10.5, 5.2, 2.4], dtype=np.float64),
            "v_frac_tan": (0.55, -0.30),
            "v_frac_rad": -0.25,
        },
        {
            "body_class": "kuiper_belt_40au",
            "r0_vec": np.array([34.0, 18.0, 11.0], dtype=np.float64),
            "v_frac_tan": (-0.65, 0.25),
            "v_frac_rad": 0.12,
        },
        {
            "body_class": "hyperbolic_interstellar_25au_e_gt_1",
            "r0_vec": np.array([20.0, 12.0, 9.0], dtype=np.float64),
            # |v| = 1.87 v_esc(r0), an excess speed of 13.3 km/s.
            "v_frac_tan": (1.35, -0.60),
            "v_frac_rad": -1.15,
        },
        {
            "body_class": "hyperbolic_interstellar_25au_v_inf_30km_s",
            "r0_vec": np.array([20.0, 12.0, 9.0], dtype=np.float64),
            "v_frac_tan": (1.35, -0.60),
            "v_frac_rad": -1.15,
            "v_inf_km_s": 30.0,
        },
    ]

    return parallel.ordered_map(_ephemeris_case, [(item, times, obs_xyz) for item in cases], min_items=2)


def _linearity_row(case: tuple[float, str]) -> dict[str, Any]:
    r_au, geometry = case
    return {**rk4_demodulated_linearity_supremum_px(r_au, geometry), "geometry": geometry}


def _phase_row(case: tuple[float, float]) -> dict[str, float]:
    r_au, phase_deg = case
    row = rk4_demodulated_linearity_supremum_px(r_au, "phase", phase_rad=math.radians(phase_deg))
    return {
        "r_au": r_au,
        "phase_deg": phase_deg,
        "sup_over_coupled": row["rk4_demodulated_sup_px"] / row["coupled_bound_px"],
    }


def _crossing_at_elongation(case: tuple[str, float, float, float]) -> float:
    """Observer-target distance at which the sampled residual equals 0.10 px along one angle from opposition."""
    key, from_opposition_deg, low, high = case
    angle = math.radians(from_opposition_deg)

    def excess(delta_au: float) -> float:
        x, y = 1.0 + delta_au * math.cos(angle), delta_au * math.sin(angle)
        row = rk4_demodulated_linearity_supremum_px(math.hypot(x, y), "phase", phase_rad=math.atan2(y, x))
        return row[key] - 0.10

    require(excess(low) > 0.0 > excess(high), "0.10 px crossing not bracketed")
    while high - low > 0.02:
        mid = 0.5 * (low + high)
        low, high = (mid, high) if excess(mid) > 0.0 else (low, mid)
    return high


def compute_phase_scan() -> dict[str, Any]:
    """Scan the observer-target phase: coupled-estimate ratios and the 0.10 px crossing distances."""
    phases = [10.0 * k for k in range(19)]
    radii = (5.0, 9.0, 12.0, 15.0, 26.0, 40.0)
    rows = parallel.ordered_map(_phase_row, [(r, p) for r in radii for p in phases], min_items=2)
    worst = [max((row for row in rows if row["r_au"] == r), key=lambda row: row["sup_over_coupled"]) for r in radii]
    crossings: dict[str, Any] = {}
    for name, key, low, high in (
        ("rigid", "rk4_demodulated_sup_px", 18.0, 40.0),
        ("five_sheet", "rk4_5sheet_radial_demod_sup_px", 8.0, 30.0),
    ):
        found = parallel.ordered_map(_crossing_at_elongation, [(key, p, low, high) for p in phases], min_items=2)
        at = max(range(len(phases)), key=lambda i: found[i])
        crossings[name] = {"delta0_au": round(found[at], 1), "solar_elongation_deg": 180.0 - phases[at]}
    return {"sup_over_coupled_worst_phase": worst, "crossing_0p10px": crossings, "phase_step_deg": 10.0}


def check_lagrange_series(series: Any = _lagrange_fg_fifth_order) -> dict[str, float]:
    """Truncation order of `f` against the circular closed form `cos(n tau)` at 40 and 20 days, 1 au."""
    mean_motion = math.sqrt(GM_SUN_AU3_DAY2)
    tau = np.array([40.0, 20.0])
    f, _ = series(tau, np.array([1.0, 0.0, 0.0]), np.array([0.0, mean_motion, 0.0]))
    error = np.abs(f - np.cos(mean_motion * tau))
    return {"f_error_40d": float(error[0]), "observed_order": round(float(np.log2(error[0] / error[1])), 3)}


def _pq2_table(devices: list[dict[str, Any]], regimes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Quantum shots over classical trial evaluations `M` for the minimal oracle on each gate-model QPU."""
    sizes = [1.0e4, 1.0e6, *(float(r["hypotheses_M"]) for r in regimes)]
    table = []
    for d in devices:
        if d["substrate"] == "photonic_linear_optics":
            continue
        ratios = [
            _noise_capped_grover_best(m, d["gamma_coh"], float(MINIMAL_ORACLE_CZ_PER_ITER), d["delta_read"])[2] / m
            for m in sizes
        ]
        table.append(
            {
                "device": d["device"],
                "k_star": d["k_star_minimal_oracle"],
                "min_shots_over_M": min(ratios),
                "max_shots_over_M": max(ratios),
            }
        )
    return table


def derive_predictions(result: dict[str, Any]) -> dict[str, Any]:
    """Judge each committed prediction of PREDICTIONS-solar-system-quantum-bounds.md from the record's numbers."""
    cells = result["speedup_cells"]
    values = [float(c["speedup_upper_bound"]) for c in cells if c["bounded"]]
    below = [float(c["speedup_below"]) for c in cells if "speedup_below" in c]
    pq2 = result["grover_minimal_oracle"]
    garnet = next(d for d in result["devices"] if d["device"] == "garnet")
    cross = result["fault_tolerant_crossover"]
    dyadic = result["dyadic_dag_benchmarks"]
    linearity = [*result["parallax_linearity_table"], *result["parallax_linearity_fresh_validation"]]
    far = [r for r in linearity if float(r["delta_au"]) >= 15.0 - 1.0e-9]
    near = [r for r in linearity if float(r["delta_au"]) >= 9.0 - 1.0e-9]
    ephemeris = result["heliocentric_ephemeris_benchmarks"]
    registered = [r for r in ephemeris if r["body_class"] != "hyperbolic_interstellar_25au_e_gt_1"]
    mba = next(r for r in ephemeris if r["body_class"] == "main_belt_asteroid_2.5au")

    def status(holds: bool, falsified: bool) -> str:
        return "holds" if holds else "falsified" if falsified else "missed"

    pq1_falsified = max(values) >= 1.0e-3
    k_ok = all(1 <= int(row["k_star"]) <= 8 for row in pq2)
    garnet_ok = float(garnet["measured_grover_3q_f_raw"]) < 0.0
    shots_ok = all(float(row["min_shots_over_M"]) > 1.0 for row in pq2)
    pq3_holds = (
        float(cross["wide_qram_free_eps_2q_star"]) < 1.0e-9
        and float(cross["wide_qram_free_coherent_2q_depth_star"]) > 1.0e8
        and float(cross["r1_qram_coherent_bandwidth_star_bits_per_s"]) > 1.0e12
    )
    pc1_far = all(float(r["rk4_demodulated_sup_px"]) < 0.10 for r in far)
    pc1_near = all(float(r["rk4_demodulated_sup_px"]) < 0.50 for r in near)
    # The committed clause reads "bounds or matches within 15%".
    pc1_amgm = all(float(r["am_gm_self_bound_px"]) / float(r["rk4_demodulated_sup_px"]) >= 0.85 for r in far)
    pc2_holds = (
        float(dyadic["grid_30au"]["max_core_float64_abs_diff"]) <= 1.0e-12
        and int(dyadic["grid_30au"]["max_core_int64_abs_diff"]) == 0
        and float(dyadic["grid_30au"]["compression_ratio"]) >= 12.0
        and float(dyadic["grid_15au"]["compression_ratio"]) >= 20.0
    )
    pc3_holds = (
        all(float(r["fit6_max_residual_px"]) < 0.25 and float(r["pi_delta_rel_error"]) < 0.01 for r in registered)
        and float(mba["straight4_30au_max_residual_px"]) > 1.5
    )
    return {
        "C0": {"status": "falsified" if max(values) >= 1.0 else "no_computed_cell_reaches_unit_speedup"},
        "P_Q1": {
            "status": status(not pq1_falsified, pq1_falsified),
            "expected_band_upper_1e_minus_4_missed": max(values) > 1.0e-4,
            "expected_band_lower_1e_minus_18_missed": min([*values, *below]) < 1.0e-18,
        },
        "P_Q2": {
            "status": status(k_ok and garnet_ok and shots_ok, not (k_ok and shots_ok)),
            "k_star_within_1_to_8": k_ok,
            "shots_exceed_classical_trials": shots_ok,
            "devices_with_fewer_shots_than_M": [r["device"] for r in pq2 if float(r["min_shots_over_M"]) <= 1.0],
        },
        "P_Q3": {"status": status(pq3_holds, float(cross["wide_qram_free_eps_2q_star"]) >= 1.0e-6)},
        "P_C1": {
            "status": status(pc1_far and pc1_near and pc1_amgm, not (pc1_far and pc1_near)),
            "below_0p10px_from_15au": pc1_far,
            "below_0p50px_from_9au": pc1_near,
            "am_gm_bounds_or_matches_within_15_percent": pc1_amgm,
        },
        "P_C2": {"status": status(pc2_holds, not pc2_holds)},
        "P_C3": {"status": status(pc3_holds, not pc3_holds)},
    }


def derive_findings(result: dict[str, Any]) -> dict[str, bool]:
    """Sentences the results note states about the measurements made after the committed predictions missed."""
    scan = result["parallax_phase_scan"]
    ratios = {row["r_au"]: row["sup_over_coupled"] for row in scan["sup_over_coupled_worst_phase"]}
    sweep = result["dyadic_dag_benchmarks"]["compression_sweep"]
    large = [r["compression_ratio"] for r in sweep["by_track_count"] if r["distinct_tracks"] >= 10_000]
    by_bins = [r["compression_ratio"] for r in sweep["by_bin_count"]]
    dyadic = result["dyadic_dag_benchmarks"]["grid_30au"]
    return {
        "coupled_estimate_within_0p6_percent_from_9au": all(
            abs(v - 1.0) <= 0.006 for r, v in ratios.items() if r >= 9.0
        ),
        "coupled_estimate_exceeded_at_5au": ratios[5.0] > 1.0,
        "rigid_crossing_beyond_25au": scan["crossing_0p10px"]["rigid"]["delta0_au"] > 25.0,
        "five_sheet_crossing_between_14au_and_17au": 14.0 < scan["crossing_0p10px"]["five_sheet"]["delta0_au"] < 17.0,
        "dyadic_30au_exact_shift_sum_parity": float(dyadic["max_core_float64_abs_diff"]) <= 1.0e-12
        and int(dyadic["max_core_int64_abs_diff"]) == 0,
        "compression_plateau_between_9_and_10_from_1e4_tracks": bool(large) and all(9.0 <= v <= 10.0 for v in large),
        "compression_grows_with_bin_count": all(a < b for a, b in zip(by_bins, by_bins[1:], strict=False)),
    }


def build_result(root: Path = REPO_ROOT) -> dict[str, Any]:
    """Compute the deterministic solar-system quantum bounds and classical operator-factorization record."""
    digests = {key: _sha256_path(root / rel) for key, rel in sorted(INPUT_PATHS.items())}
    devices = load_device_calibrations(root)
    regimes = load_search_regimes(root)

    cells = [evaluate_quantum_cell(d, alg, reg) for d in devices for alg in ALGORITHMS for reg in regimes]
    bounded = [c for c in cells if c["bounded"]]
    max_speedup_cell = max(bounded, key=lambda c: float(c["speedup_upper_bound"]))
    crossover = compute_fault_tolerant_crossover(regimes)

    geometries = ("opposition", "quadrature")
    radii_primary = (3.0, 5.0, 9.0, 15.0, 20.0, 30.0, 50.0)
    radii_fresh = (12.0, 26.0, 40.0)
    # The committed thresholds name observer-target distances of 9 au and 15 au.
    at_delta = [(d + 1.0, "opposition") for d in (9.0, 15.0)] + [
        (math.sqrt(d * d + 1.0), "quadrature") for d in (9.0, 15.0)
    ]
    primary = [*((r, g) for r in radii_primary for g in geometries), *at_delta]
    fresh = [(r, g) for r in radii_fresh for g in geometries]
    rows = parallel.ordered_map(_linearity_row, [*primary, *fresh], min_items=2)

    dyadic = run_dyadic_dag_benchmarks()
    dyadic["compression_sweep"] = run_compression_sweep()

    result: dict[str, Any] = {
        "schema": "solar-system-quantum-bounds-v1",
        "deterministic": True,
        "random_draws": 0,
        "input_digests": digests,
        "devices": devices,
        "regimes": regimes,
        "summary_bounds": {
            "total_cells": len(cells),
            "bounded_cells": len(bounded),
            "executable_cells": sum(c["executable"] for c in cells),
            "index_register_exceeds_device_cells": sum(
                math.ceil(math.log2(reg["hypotheses_M"])) > d["usable_qubits"]
                for d in devices
                for _ in ALGORITHMS
                for reg in regimes
            ),
            "max_speedup_upper_bound": float(max_speedup_cell["speedup_upper_bound"]),
            "max_speedup_cell": max_speedup_cell,
            "min_bounded_speedup_upper_bound": min(float(c["speedup_upper_bound"]) for c in bounded),
        },
        "sensitivity": compute_sensitivity(devices, regimes),
        "speedup_cells": cells,
        "grover_minimal_oracle": _pq2_table(devices, regimes),
        "fault_tolerant_crossover": crossover,
        "parallax_linearity_table": rows[: len(primary)],
        "parallax_linearity_fresh_validation": rows[len(primary) :],
        "parallax_phase_scan": compute_phase_scan(),
        "dyadic_dag_benchmarks": dyadic,
        "heliocentric_ephemeris_benchmarks": run_ephemeris_benchmarks(),
        "lagrange_series_check": check_lagrange_series(),
    }
    result["predictions"] = derive_predictions(result)
    result["post_falsification_findings"] = derive_findings(result)
    return result


# The Verdict section's headline counts; a recomputation that moves one of them must change the note with it.
EXPECTED_CELL_COUNTS: dict[str, int] = {
    "bounded": 204,
    "executable": 120,
    "unbounded:no_deterministic_photonic_entangler": 30,
    "unbounded:qsvt_survival_below_floor": 36,
}

# Cells at or above unit speedup in the two sensitivity rows that cross it, as the Verdict's table states.
EXPECTED_UNIT_CROSSINGS: dict[str, int] = {"noiseless": 14, "combined_parallel_gates_free_qram": 2}

EXPECTED_STATUS: dict[str, str] = {
    "C0": "no_computed_cell_reaches_unit_speedup",
    "P_Q1": "holds",
    "P_Q2": "falsified",
    "P_Q3": "holds",
    "P_C1": "falsified",
    "P_C2": "falsified",
    "P_C3": "holds",
}


def validate(result: dict[str, Any]) -> None:
    """Enforce every invariant and checkable sentence of the solar-system quantum bounds record."""
    require(result.get("schema") == "solar-system-quantum-bounds-v1", "unexpected schema")
    require(result.get("deterministic") is True and result.get("random_draws") == 0, "record must be deterministic")
    require(len(result["devices"]) == 9, "expected all 9 retained QPUs")
    require(len(result["regimes"]) == 5, "expected all 5 solar-system search regimes")
    require(result["summary_bounds"]["total_cells"] == 270, "expected 9 x 6 x 5 = 270 evaluation cells")

    cells = result["speedup_cells"]
    unbounded = [c for c in cells if not c["bounded"]]
    require(
        all(c["speedup_upper_bound"] is None and c["t_quantum_lower_bound_s"] is None for c in unbounded),
        "an unbounded cell carries a number",
    )
    require(
        result["summary_bounds"]["min_bounded_speedup_upper_bound"]
        == min(float(c["speedup_upper_bound"]) for c in cells if c["bounded"]),
        "minimum includes an unbounded cell",
    )
    counts = {
        "bounded": sum(1 for c in cells if c["bounded"]),
        "executable": sum(1 for c in cells if c["executable"]),
        **{f"unbounded:{c['unbounded_reason']}": 0 for c in unbounded},
    }
    for c in unbounded:
        counts[f"unbounded:{c['unbounded_reason']}"] += 1
    require(counts == EXPECTED_CELL_COUNTS, f"headline cell counts moved: {counts}")
    summary = result["summary_bounds"]
    require(
        (summary["bounded_cells"], summary["executable_cells"], summary["index_register_exceeds_device_cells"])
        == (counts["bounded"], counts["executable"], len(cells) - counts["executable"]),
        "summary counts disagree with the cells",
    )
    require(
        result["summary_bounds"]["max_speedup_upper_bound"]
        == max(float(c["speedup_upper_bound"]) for c in cells if c["bounded"]),
        "maximum disagrees with the bounded cells",
    )
    cross = result["fault_tolerant_crossover"]
    require(float(cross["wide_coherent_2q_depth_star"]) > 1.0e8, "coherent depth threshold D* no longer exceeds 1e8")
    require(
        float(cross["r1_qram_coherent_bandwidth_star_bits_per_s"]) > 1.0e12,
        "QRAM bandwidth threshold B* no longer exceeds 1e12 bit/s",
    )
    require(
        all(
            c["executable"] == (c["required_qubits"] <= d["usable_qubits"])
            for d in result["devices"]
            for c in cells
            if c["device"] == d["device"]
        ),
        "executable flag disagrees with the register width",
    )

    sensitivity = {row["row"]: row for row in result["sensitivity"]}
    require(list(sensitivity) == [name for name, _ in SENSITIVITY_ROWS], "sensitivity rows incomplete")
    require(
        sensitivity["model"]["max_speedup_upper_bound"] == result["summary_bounds"]["max_speedup_upper_bound"],
        "sensitivity baseline disagrees with the matrix",
    )
    for name in ("zero_job_overhead", "one_shot_per_hypothesis", "parallel_copies", "free_coherent_qram", "combined"):
        require(
            sensitivity[name]["cells_at_or_above_unit_speedup"] == 0, f"sensitivity row crosses unit speedup: {name}"
        )
    for name, crossings in EXPECTED_UNIT_CROSSINGS.items():
        require(
            sensitivity[name]["cells_at_or_above_unit_speedup"] == crossings
            and sensitivity[name]["max_speedup_upper_bound"] >= 1.0,
            f"sensitivity row moved its unit-speedup crossings: {name}",
        )

    require(result["lagrange_series_check"]["observed_order"] >= 5.7, "Lagrange series is below fifth order")
    require(result["predictions"] == derive_predictions(result), "prediction verdicts disagree with the numbers")
    for key, expected in EXPECTED_STATUS.items():
        require(result["predictions"][key]["status"] == expected, f"prediction verdict moved: {key}")
    require(result["post_falsification_findings"] == derive_findings(result), "findings disagree with the numbers")
    for key, passed in result["post_falsification_findings"].items():
        require(passed is True, f"measured finding failed: {key}")


def serialize_result(result: dict[str, Any]) -> str:
    """Canonical byte-stable JSON serialization rejecting NaN and Infinity."""
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


# Sections whose floats pass through least-squares or optimizer iterations, which move in the last digits with the
# NumPy and BLAS builds. Every other value in the record is compared byte for byte.
TOLERANT_SECTIONS: tuple[str, ...] = (
    "heliocentric_ephemeris_benchmarks",
    "parallax_linearity_table",
    "parallax_linearity_fresh_validation",
    "parallax_phase_scan",
)
RELATIVE_TOLERANCE: float = 1.0e-9
# Solver and integrator outputs whose last bits moved between numpy 2.5.4 and 2.5.5 builds (measured 2026-12-23); every
# other float, including the inputs and closed-form values of the same sections, stays byte-compared.
TOLERANT_KEYS: frozenset[str] = frozenset(
    {
        "fit6_max_residual_px",
        "fit6_rms_residual_px",
        "fitted_delta_au",
        "pi_delta_rel_error",
        "straight4_30au_max_residual_px",
        "straight4_30au_rms_residual_px",
        "rk4_5sheet_radial_demod_sup_px",
        "rk4_demodulated_sup_px",
        "rk4_parallax_only_sup_px",
        "rk4_raw_apparent_sup_px",
        "sup_over_coupled",
    }
)
# Residuals of a noiseless fit sit at rounding level, so they carry an absolute tolerance: pixels for the residuals,
# dimensionless for the relative inverse-distance error.
ABSOLUTE_TOLERANCE: dict[str, float] = {
    "fit6_max_residual_px": 1.0e-9,
    "fit6_rms_residual_px": 1.0e-9,
    "pi_delta_rel_error": 1.0e-10,
}


def _adopt_recorded(computed: Any, recorded: Any, key: str = "") -> Any:
    """Return `computed` with each TOLERANT_KEYS float replaced by the recorded float it matches within tolerance."""
    if isinstance(computed, dict) and isinstance(recorded, dict):
        return {k: _adopt_recorded(v, recorded.get(k), k) for k, v in computed.items()}
    if isinstance(computed, list) and isinstance(recorded, list) and len(computed) == len(recorded):
        return [_adopt_recorded(c, r, key) for c, r in zip(computed, recorded, strict=True)]
    if isinstance(computed, float) and isinstance(recorded, float) and key in TOLERANT_KEYS:
        close = math.isclose(computed, recorded, rel_tol=RELATIVE_TOLERANCE, abs_tol=ABSOLUTE_TOLERANCE.get(key, 0.0))
        return recorded if close else computed
    return computed


def check_record(result: dict[str, Any], existing: str) -> bool:
    """True when `existing` equals the recomputed record, under the tolerances of `TOLERANT_SECTIONS` alone."""
    recorded = json.loads(existing)
    adopted = {
        key: _adopt_recorded(value, recorded.get(key), key) if key in TOLERANT_SECTIONS else value
        for key, value in result.items()
    }
    return serialize_result(adopted) == existing


def _rejected(result: dict[str, Any]) -> bool:
    try:
        validate(result)
    except ValueError:
        return True
    return False


def run_self_test() -> None:
    """Verify the record and execute paired mutant controls that must fail for their named reasons."""
    result = build_result()
    validate(result)

    # Mutant 1: Hypothetical fault-tolerant attosecond noiseless QPU with coherent QRAM must flip speedup > 1.
    ft_device = {
        "device": "hypothetical_ft_qpu",
        "provider": "synthetic",
        "substrate": "fault_tolerant",
        "has_coherent_qram": True,
        "usable_qubits": 4096,
        "tau_2q_s": 1.0e-15,
        "eps_2q": 1.0e-15,
        "gamma_coh": 1.0e-15,
        "readout_error": 0.0,
        "delta_read": 1.0,
        "t2_s": 1.0e3,
        "rep_or_shot_floor_s": 1.0e-12,
        "job_overhead_s": 0.0,
        "k_star_minimal_oracle": 1000000,
    }
    wide_reg = next(r for r in result["regimes"] if r["regime"] == "R3_tess_cross_sector_wide_family")
    ft_cell = evaluate_quantum_cell(ft_device, "Q1_grover_amplitude_amplification", wide_reg)
    require(float(ft_cell["speedup_upper_bound"]) > 1.0, "mutant 1 control failed: ideal FT QPU did not exceed S=1")

    # Mutant 2: the argmax matches an exhaustive scan on every device, and a low-noise QPU exceeds k_star <= 8.
    for device in result["devices"]:
        rate = float(device["gamma_coh"]) * MINIMAL_ORACLE_CZ_PER_ITER
        theta = math.asin(1.0 / math.sqrt(1.0e6))
        scan = max(range(1, 790), key=lambda k: math.exp(-k * rate) * math.sin((2 * k + 1) * theta) ** 2)
        found, _, _ = _noise_capped_grover_best(1.0e6, device["gamma_coh"], float(MINIMAL_ORACLE_CZ_PER_ITER), 1.0)
        require(found == scan, f"Grover argmax differs from the exhaustive scan: {device['device']}")
    k_mut, _, _ = _noise_capped_grover_best(1.0e6, 1.0e-9, float(MINIMAL_ORACLE_CZ_PER_ITER), 1.0)
    require(k_mut > 8, "mutant 2 control failed: low-noise Grover ceiling stayed <= 8")

    # Mutant 3: Corrupting one dyadic merge step breaks shift_sum integer equivalence.
    dx_s, dy_s = _rounded_tracks_at_distance(50.0, n_bins=32)
    tree_s = build_dyadic_track_tree(dx_s, dy_s)
    bad_node = tree_s.levels[-1][0]
    mutated_steps = bad_node.step_dx.copy()
    mutated_steps[0] += 1
    bad_merge = type(bad_node)(
        start_bin=bad_node.start_bin,
        mid_bin=bad_node.mid_bin,
        end_bin=bad_node.end_bin,
        n_patterns=bad_node.n_patterns,
        left_ids=bad_node.left_ids,
        right_ids=bad_node.right_ids,
        step_dx=mutated_steps,
        step_dy=bad_node.step_dy,
    )
    bad_tree = type(tree_s)(
        n_tracks=tree_s.n_tracks,
        n_bins=tree_s.n_bins,
        max_abs_dx=tree_s.max_abs_dx + 1,
        max_abs_dy=tree_s.max_abs_dy,
        root_pattern_ids=tree_s.root_pattern_ids,
        origin_dx=tree_s.origin_dx,
        origin_dy=tree_s.origin_dy,
        levels=(*tree_s.levels[:-1], (bad_merge,)),
        tree_additions=tree_s.tree_additions,
        brute_additions=tree_s.brute_additions,
    )
    mx, my = bad_tree.max_abs_dx, bad_tree.max_abs_dy
    cube_test = (np.arange(32 * (8 + 2 * my) * (8 + 2 * mx), dtype=np.int64) % 97).reshape(32, 8 + 2 * my, 8 + 2 * mx)
    good_out = evaluate_dyadic_track_tree(cube_test, tree_s)
    bad_out = evaluate_dyadic_track_tree(cube_test, bad_tree)
    require(not np.array_equal(good_out, bad_out), "mutant 3 control failed: corrupted dyadic step went undetected")

    # Mutant 4: Raw undemodulated track at 15 au quadrature violates the 0.10 px linearity gate.
    quad15 = next(r for r in result["parallax_linearity_table"] if r["r_au"] == 15.0 and r["geometry"] == "quadrature")
    require(
        float(quad15["rk4_raw_apparent_sup_px"]) > 1.0,
        "mutant 4 control failed: raw undemodulated 15 au quadrature track stayed linear",
    )

    # Mutant 5: 4-parameter straight-track fit fails on 2.5 au main-belt asteroid (> 1.5 px).
    mba = next(r for r in result["heliocentric_ephemeris_benchmarks"] if r["body_class"] == "main_belt_asteroid_2.5au")
    require(
        float(mba["straight4_30au_max_residual_px"]) > 1.5,
        "mutant 5 control failed: 30 au straight track fit main-belt orbit within 1.5 px",
    )

    # Mutant 10: the record comparison tolerates rounding-level drift in optimizer floats and nothing else.
    rendered = serialize_result(result)
    drifted = json.loads(rendered)
    drifted["heliocentric_ephemeris_benchmarks"][0]["fitted_delta_au"] *= 1.0 + 1.0e-12
    require(check_record(result, serialize_result(drifted)), "mutant 10 control failed: rounding drift rejected")
    drifted["heliocentric_ephemeris_benchmarks"][0]["fitted_delta_au"] *= 1.0 + 1.0e-6
    require(not check_record(result, serialize_result(drifted)), "mutant 10 control failed: a real change accepted")
    exact = json.loads(rendered)
    exact["summary_bounds"]["max_speedup_upper_bound"] *= 1.0 + 1.0e-12
    require(not check_record(result, serialize_result(exact)), "mutant 10 control failed: an exact key drifted")
    exact = json.loads(rendered)
    exact["heliocentric_ephemeris_benchmarks"][0]["heliocentric_r_au"] *= 1.0 + 1.0e-12
    require(not check_record(result, serialize_result(exact)), "mutant 10 control failed: an input float was tolerated")

    # Mutant 6: validate() rejects a tampered verdict.
    tampered = json.loads(serialize_result(result))
    tampered["predictions"]["P_Q3"]["status"] = "missed"
    require(_rejected(tampered), "mutant 6 control failed: validate accepted a tampered verdict")

    # Mutant 7: the t^4 coefficient 3u in place of u drops the series to fourth order.
    def with_wrong_t4(tau: np.ndarray, r0: np.ndarray, v0: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        f, g = _lagrange_fg_fifth_order(tau, r0, v0)
        u = GM_SUN_AU3_DAY2 / float(np.linalg.norm(r0)) ** 3
        return f + (u / 24.0) * (2.0 * u) * tau**4, g

    mutant = json.loads(serialize_result(result))
    mutant["lagrange_series_check"] = check_lagrange_series(with_wrong_t4)
    require(mutant["lagrange_series_check"]["observed_order"] < 4.5, "mutant 7 control failed: order unchanged")
    require(_rejected(mutant), "mutant 7 control failed: validate accepted a fourth-order series")

    # Mutant 8: the P-Q2 shot clause decides its verdict.
    mutant = json.loads(serialize_result(result))
    for row in mutant["grover_minimal_oracle"]:
        row["min_shots_over_M"] = 2.0
    require(derive_predictions(mutant)["P_Q2"]["status"] == "holds", "mutant 8 control failed: shot clause ignored")
    require(_rejected(mutant), "mutant 8 control failed: validate accepted shot ratios above one")

    # Mutant 9: a missing sensitivity row and a noiseless row below unit speedup are both rejected.
    mutant = json.loads(serialize_result(result))
    del mutant["sensitivity"][2]
    require(_rejected(mutant), "mutant 9 control failed: validate accepted a missing sensitivity row")
    mutant = json.loads(serialize_result(result))
    next(r for r in mutant["sensitivity"] if r["row"] == "noiseless")["cells_at_or_above_unit_speedup"] = 0
    require(_rejected(mutant), "mutant 9 control failed: validate accepted a noiseless row below unit speedup")

    # Mutant 11: an interior bounded cell turned unbounded moves the headline counts, and one noiseless crossing fewer
    # moves the sensitivity table.
    mutant = json.loads(serialize_result(result))
    bounds = [float(c["speedup_upper_bound"]) for c in mutant["speedup_cells"] if c["bounded"]]
    cell = next(
        c
        for c in mutant["speedup_cells"]
        if c["bounded"] and min(bounds) < float(c["speedup_upper_bound"]) < max(bounds)
    )
    cell.update(
        bounded=False,
        speedup_upper_bound=None,
        t_quantum_lower_bound_s=None,
        unbounded_reason="qsvt_survival_below_floor",
    )
    require(_rejected(mutant), "mutant 11 control failed: validate accepted a moved bounded count")
    mutant = json.loads(serialize_result(result))
    next(r for r in mutant["sensitivity"] if r["row"] == "noiseless")["cells_at_or_above_unit_speedup"] = 13
    require(_rejected(mutant), "mutant 11 control failed: validate accepted 13 noiseless crossings")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="Compute, validate, and write the canonical JSON record")
    mode.add_argument("--check", type=Path, help="Recompute and compare with PATH (see TOLERANT_SECTIONS)")
    mode.add_argument("--self-test", action="store_true", help="Run full validation and the mutant controls")
    mode.add_argument("--cost-out", type=Path, help="Time the two stack evaluators and write PATH (not byte-checked)")
    mode.add_argument("--cost-worker", choices=("shift_sum", "tree"), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    if args.self_test:
        run_self_test()
        return 0
    if args.cost_worker is not None:
        print(json.dumps(measure_cost_worker(args.cost_worker)))
        return 0
    if args.cost_out is not None:
        args.cost_out.write_text(serialize_result(measure_costs()), encoding="utf-8")
        return 0

    result = build_result()
    validate(result)

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(serialize_result(result), encoding="utf-8")
        return 0

    existing = args.check.read_text(encoding="utf-8")
    require(check_record(result, existing), f"record at {args.check} differs from the recomputed record")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
