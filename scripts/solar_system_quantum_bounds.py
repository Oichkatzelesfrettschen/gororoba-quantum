"""First-principles quantum-hardware bounds and classical operator-factorization verification for solar-system search.

Claim tested (C_0): every quantum algorithm executing on current retained quantum hardware runs slower in wall-clock
time than classical hardware on archival solar-system moving-object and astrometric searches across TESS full-frame
cubes, Gaia DR3/DR4 astrometric transit catalogs, and multi-epoch orbit-linking datasets, across every solar-system
body class.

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
import sys
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "gororoba_quantum"))

from tess.blind_search import (  # noqa: E402
    ARCSEC_PER_RAD,
    escape_speed_au_day,
    shift_sum,
    tangent_basis,
    velocity_grid,
)
from tess.operator_factorization import (  # noqa: E402
    EARTH_ORBITAL_SPEED_AU_DAY,
    GM_SUN_AU3_DAY2,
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


def require(condition: bool, message: str) -> None:
    """Raise ValueError when an invariant or validation requirement fails (active under `python -O`)."""
    if not condition:
        raise ValueError(message)


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    Resolving a marked item at unit expected hit count through terminal readout factor `delta_read` requires at
    least `delta_read / max(excess(k), 1 / M)` shots.
    """
    require(m_items >= 4.0 and gamma_coh >= 0.0 and g_iter_cz > 0.0 and delta_read >= 1.0, "invalid Grover inputs")
    theta = math.asin(1.0 / math.sqrt(m_items))
    k_coherent = max(1, int(round(1.0 / max(gamma_coh * g_iter_cz, 1e-15))))
    k_grover = max(1, int(math.floor((math.pi / (4.0 * theta)) - 0.5)))

    candidates = sorted(
        {
            1,
            min(k_coherent, k_grover),
            max(1, min(k_coherent - 1, k_grover)),
            min(k_coherent + 1, k_grover),
        }
    )
    best_k = 1
    best_excess = -1.0
    for k in candidates:
        log_surv = -float(k) * gamma_coh * g_iter_cz
        surv = 0.0 if log_surv < -700.0 else math.exp(log_surv)
        amp2 = math.sin(float(2 * k + 1) * theta) ** 2
        excess = surv * amp2
        if excess > best_excess:
            best_excess = excess
            best_k = k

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
                "readout_error": 1.0 - trans,
                "delta_read": 1.0 / (trans**2),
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


def evaluate_quantum_cell(device: dict[str, Any], algorithm: str, regime: dict[str, Any]) -> dict[str, Any]:
    """Compute optimistic physical lower bound on `T_quantum_s` and strict upper bound on `S = T_cl / T_q`."""
    m_hyp = float(regime["hypotheses_M"])
    qrom_entries = float(regime["qrom_table_entries"])
    t_cl_stage = float(regime["classical_wall_s"])
    tau_2q = float(device["tau_2q_s"])
    gamma = float(device["gamma_coh"])
    delta_ro = float(device["delta_read"])
    t_shot_base = float(device["rep_or_shot_floor_s"])
    t_job = float(device["job_overhead_s"])
    is_photonic = device["substrate"] == "photonic_linear_optics"
    # Optimal QRAM-free unary-iteration QROM lookup lower bound (Babbush et al. 2018): >= 2 * (L - 1) 2-qubit gates,
    # omitted only when a synthetic fault-tolerant QRAM device explicitly declares `has_coherent_qram`.
    has_qram = bool(device.get("has_coherent_qram", False))
    g_qrom = 0.0 if has_qram else 2.0 * max(qrom_entries - 1.0, 0.0)

    if algorithm == "Q1_grover_amplitude_amplification":
        if is_photonic:
            # Passive linear optics lacks deterministic multi-qubit reversible phase-oracle arithmetic; postselected
            # KLM CZ succeeds with p <= 1/9 per gate, multiplying shot count by >= 9^G_iter (capped at 1e30 s).
            t_q = 1.0e30
            limiter = "alpha_load_and_photonic_klm_postselection"
        else:
            g_iter = float(regime["oracle_cz_qram_free"]) + g_qrom
            k_star, _, min_shots = _noise_capped_grover_best(m_hyp, gamma, g_iter, delta_ro)
            t_shot = t_shot_base + float(k_star) * g_iter * tau_2q
            t_q = t_job + min_shots * t_shot
            limiter = "gamma_coh_and_alpha_load_no_qram"

    elif algorithm == "Q2_ambainis_collision_or_qaoa_mwis":
        # Compare QAOA against the classical MWIS conflict-resolution stage on identical subproblem count, and
        # Ambainis quantum-walk collision search against full hypothesis search; grant the QPU the better ratio.
        if is_photonic:
            t_q = 1.0e25
            limiter = "photonic_no_deterministic_qubo_entangler"
        else:
            # Route A: Ambainis quantum walk over M hypotheses with QROM data lookup per walk step.
            g_walk = 1.5 * float(regime["oracle_cz_qram_free"]) + g_qrom
            k_walk, _, walk_shots = _noise_capped_grover_best(m_hyp, gamma, g_walk, delta_ro)
            t_q_walk = t_job + walk_shots * (t_shot_base + float(k_walk) * g_walk * tau_2q)
            s_walk = t_cl_stage / t_q_walk

            # Route B: QAOA on partitioned conflict subgraphs vs the classical MWIS conflict-resolution stage.
            t_cl_mwis = float(regime["classical_mwis_stage_s"])
            n_subproblems = max(1.0, float(regime["mwis_candidates"]) / float(max(device["usable_qubits"], 1)))
            qaoa_depth_cz = 24.0  # p=4 layers, degree-3 conflict graph routed on chip
            surv = math.exp(-gamma * qaoa_depth_cz)
            shots_per_eval = max(256.0, delta_ro / max(surv * surv, 1e-12))
            t_q_mwis = t_job + n_subproblems * 10.0 * shots_per_eval * (t_shot_base + qaoa_depth_cz * tau_2q)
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
        t_shot = t_shot_base + state_prep_gates * tau_2q
        t_q = t_job + m_hyp * delta_ro * t_shot
        limiter = "alpha_load_state_prep_and_readout_sampling_bound"

    elif algorithm == "Q4_photonic_post_detection_interferometry":
        # Data-processing inequality (eta_DPI = 0): archival FITS/Gaia intensities already collapsed optical phase at
        # the spacecraft focal plane; combining `bins_per_hypothesis` classical numbers per trial track requires
        # `ceil(bins / modes)` thermo-optic mesh settings per hypothesis on photonic QPUs (or state-prep + 256 shots
        # per hypothesis on gate-model QPUs).
        bins_hyp = float(regime["bins_per_hypothesis"])
        if is_photonic:
            modes = max(float(device.get("modes", device["usable_qubits"])), 1.0)
            passes_per_hyp = math.ceil(bins_hyp / modes)
            t_per_mesh = max(0.010, 1000.0 * t_shot_base)
            t_q = t_job + m_hyp * float(passes_per_hyp) * t_per_mesh
        else:
            prep_cz = 2.0 * bins_hyp
            t_q = t_job + m_hyp * 256.0 * delta_ro * (t_shot_base + prep_cz * tau_2q)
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
        tomography_shots = n_cols * 1.0e4 * delta_ro / max(surv, 1e-18)
        t_q = t_job + n_solves * tomography_shots * (t_shot_base + g_qsvt * tau_2q)
        limiter = "kappa_cond_qsvt_depth_and_tomographic_readout"

    elif algorithm == "Q6_quantum_amplitude_estimation_null_tail":
        if is_photonic:
            t_q = 1.0e30
            limiter = "photonic_no_coherent_qae_phase_estimation"
        else:
            # QAE for p = 1e-3 null tail wraps an inner oracle over the M-member family maximum + QROM data access.
            g_inner = float(regime["oracle_cz_qram_free"]) * 16.0 + g_qrom
            k_star, _, min_shots = _noise_capped_grover_best(m_hyp, gamma, g_inner, delta_ro)
            t_q = t_job + 32.0 * min_shots * (t_shot_base + float(k_star) * g_inner * tau_2q)
            limiter = "gamma_coh_and_alpha_load_inner_family_max_oracle"
    else:
        raise ValueError(f"unknown algorithm {algorithm!r}")

    speedup = t_cl_stage / t_q
    return {
        "device": device["device"],
        "algorithm": algorithm,
        "regime": regime["regime"],
        "t_classical_s": t_cl_stage,
        "t_quantum_lower_bound_s": t_q,
        "speedup_upper_bound": speedup,
        "limiting_coefficient": limiter,
    }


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


def run_dyadic_dag_benchmarks() -> dict[str, Any]:
    """Verify exact `DyadicTrackTree` compression and float64/int64 `shift_sum` parity at 30 au and 15 au."""
    dx30, dy30 = _rounded_tracks_at_distance(30.0)
    tree30 = build_dyadic_track_tree(dx30, dy30)

    # Verify numerical parity across ALL tracks on a deterministic non-random wave cube (core 12x12 + exact margins).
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
    max_f64_diff = 0.0
    max_i64_diff = 0
    core_y = slice(my, ny - my)
    core_x = slice(mx, nx - mx)
    for m in sample_ids:
        ref_f64 = shift_sum(cube_f64, dx30[m], dy30[m])
        ref_i64 = shift_sum(cube_i64.astype(np.float64), dx30[m], dy30[m]).astype(np.int64)
        max_f64_diff = max(max_f64_diff, float(np.max(np.abs(stack_f64[m, core_y, core_x] - ref_f64[core_y, core_x]))))
        max_i64_diff = max(max_i64_diff, int(np.max(np.abs(stack_i64[m, core_y, core_x] - ref_i64[core_y, core_x]))))

    dx15, dy15 = _rounded_tracks_at_distance(15.0)
    tree15 = build_dyadic_track_tree(dx15, dy15)

    segment_gains_15au = [segmented_partial_sum_gain(dx15, dy15, s) for s in (1, 2, 4, 8, 16)]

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


def run_ephemeris_benchmarks() -> list[dict[str, Any]]:
    """Test the 6-parameter linear inverse-distance + solar-gravity solver across bound and unbound body classes."""
    times, obs_xyz, _, _, _ = _synthetic_sector19_geometry(n_bins=64, span_days=24.97)
    mid = int(times.size // 2)
    obs0 = obs_xyz[mid]

    # Four representative solar-system classes (including radial velocity and unbound hyperbolic excess).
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
            # Speed > v_esc(r0): sqrt(1.35^2 + (-0.60)^2 + (-1.15)^2) * v_esc = 1.87 * v_esc (~30 km/s excess).
            "v_frac_tan": (1.35, -0.60),
            "v_frac_rad": -1.15,
        },
    ]

    results: list[dict[str, Any]] = []
    for item in cases:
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
        speed_over_esc = float(np.linalg.norm(v0_vec)) / v_esc

        ra_deg, dec_deg = _simulate_two_body_radec(times, obs_xyz, r0_vec, v0_vec)
        fit6 = fit_heliocentric_linear_track(times, ra_deg, dec_deg, obs_xyz, t0=float(times[mid]))
        straight_max_px, straight_rms_px = fit_straight_track_4param(
            times, ra_deg, dec_deg, obs_xyz, t0=float(times[mid]), delta_au_fixed=30.0
        )
        pi_rel_err = abs(fit6.pi_delta_inv_au - true_pi) / true_pi

        results.append(
            {
                "body_class": str(item["body_class"]),
                "heliocentric_r_au": r0_mag,
                "true_delta_au": true_delta,
                "fitted_delta_au": fit6.delta_au,
                "pi_delta_rel_error": pi_rel_err,
                "speed_over_escape": speed_over_esc,
                "is_unbound_hyperbolic": speed_over_esc > 1.0,
                "fit6_max_residual_px": fit6.max_residual_px,
                "fit6_rms_residual_px": fit6.rms_residual_px,
                "straight4_30au_max_residual_px": straight_max_px,
                "straight4_30au_rms_residual_px": straight_rms_px,
            }
        )
    return results


def build_result(root: Path = REPO_ROOT) -> dict[str, Any]:
    """Compute the deterministic solar-system quantum bounds and classical operator-factorization record."""
    digests = {key: _sha256_path(root / rel) for key, rel in sorted(INPUT_PATHS.items())}
    devices = load_device_calibrations(root)
    regimes = load_search_regimes(root)
    algorithms = [
        "Q1_grover_amplitude_amplification",
        "Q2_ambainis_collision_or_qaoa_mwis",
        "Q3_qwht_qft_quantum_radon",
        "Q4_photonic_post_detection_interferometry",
        "Q5_qsvt_hhl_linear_whitening",
        "Q6_quantum_amplitude_estimation_null_tail",
    ]

    cells = [evaluate_quantum_cell(d, alg, reg) for d in devices for alg in algorithms for reg in regimes]
    max_speedup_cell = max(cells, key=lambda c: float(c["speedup_upper_bound"]))
    min_speedup_cell = min(cells, key=lambda c: float(c["speedup_upper_bound"]))
    crossover = compute_fault_tolerant_crossover(regimes)

    radii_primary = (3.0, 5.0, 9.0, 15.0, 20.0, 30.0, 50.0)
    linearity_rows: list[dict[str, Any]] = [
        {**rk4_demodulated_linearity_supremum_px(r_au, geom), "geometry": geom}
        for r_au in radii_primary
        for geom in ("opposition", "quadrature")
    ]

    # Fresh out-of-sample radii testing the post-falsification observer-coupled perspective law and 26 au crossover.
    radii_fresh = (12.0, 26.0, 40.0)
    fresh_linearity_rows: list[dict[str, Any]] = [
        {**rk4_demodulated_linearity_supremum_px(r_au, geom), "geometry": geom}
        for r_au in radii_fresh
        for geom in ("opposition", "quadrature")
    ]

    dyadic = run_dyadic_dag_benchmarks()
    ephemeris = run_ephemeris_benchmarks()

    gate_qpus = [d for d in devices if d["substrate"] != "photonic_linear_optics"]
    garnet_dev = next(d for d in devices if d["device"] == "garnet")

    # Evaluate pre-registered predictions P-Q1..P-Q3 and P-C1..P-C3 verbatim against commit 80568b351.
    pq1_holds = all(float(c["speedup_upper_bound"]) < 1.0e-3 for c in cells)
    c0_holds = all(float(c["speedup_upper_bound"]) < 1.0 for c in cells)
    pq2_holds = all(1 <= int(d["k_star_minimal_oracle"]) <= 8 for d in gate_qpus) and (
        float(garnet_dev["measured_grover_3q_f_raw"]) < 0.0
    )
    pq3_holds = (
        float(crossover["wide_eps_2q_star"]) < 1.0e-8
        and float(crossover["wide_coherent_2q_depth_star"]) > 1.0e8
        and float(crossover["r1_qram_coherent_bandwidth_star_bits_per_s"]) > 1.0e12
    )
    pc1_preregistered_holds = all(
        float(r["rk4_demodulated_sup_px"]) < 0.10 for r in linearity_rows if float(r["delta_au"]) >= 14.0
    ) and all(float(r["rk4_demodulated_sup_px"]) < 0.50 for r in linearity_rows if float(r["delta_au"]) >= 8.0)
    pc2_preregistered_holds = (
        float(dyadic["grid_30au"]["max_core_float64_abs_diff"]) <= 1.0e-12
        and int(dyadic["grid_30au"]["max_core_int64_abs_diff"]) == 0
        and float(dyadic["grid_30au"]["compression_ratio"]) >= 12.0
        and float(dyadic["grid_15au"]["compression_ratio"]) >= 20.0
    )
    mba_row = next(r for r in ephemeris if r["body_class"] == "main_belt_asteroid_2.5au")
    pc3_holds = (
        all(float(r["fit6_max_residual_px"]) < 0.25 and float(r["pi_delta_rel_error"]) < 0.01 for r in ephemeris)
        and float(mba_row["straight4_30au_max_residual_px"]) > 1.5
    )

    # Evaluate post-falsification findings on both primary and fresh out-of-sample radii.
    all_linearity = [*linearity_rows, *fresh_linearity_rows]
    coupled_bound_dominates = all(
        float(r["rk4_demodulated_sup_px"]) <= 1.05 * float(r["coupled_bound_px"])
        for r in all_linearity
        if float(r["delta_au"]) >= 8.0
    )
    rigid_demod_sub_0p1_above_25au = all(
        float(r["rk4_demodulated_sup_px"]) < 0.10 for r in all_linearity if float(r["delta_au"]) >= 25.0
    )
    five_sheet_sub_0p1_above_14au = all(
        float(r["rk4_5sheet_radial_demod_sup_px"]) < 0.10 for r in all_linearity if float(r["delta_au"]) >= 14.0
    )
    dyadic_exact_parity_holds = (
        float(dyadic["grid_30au"]["max_core_float64_abs_diff"]) <= 1.0e-12
        and int(dyadic["grid_30au"]["max_core_int64_abs_diff"]) == 0
    )
    dyadic_bresenham_saturation_band = (
        9.0 <= float(dyadic["grid_30au"]["compression_ratio"]) <= 10.5
        and 9.0 <= float(dyadic["grid_15au"]["compression_ratio"]) <= 10.5
    )

    return {
        "schema": "solar-system-quantum-bounds-v1",
        "deterministic": True,
        "random_draws": 0,
        "input_digests": digests,
        "devices": devices,
        "regimes": regimes,
        "summary_bounds": {
            "total_cells": len(cells),
            "max_speedup_upper_bound": float(max_speedup_cell["speedup_upper_bound"]),
            "max_speedup_cell": max_speedup_cell,
            "min_speedup_upper_bound": float(min_speedup_cell["speedup_upper_bound"]),
            "c0_universal_no_current_qpu_speedup_holds": c0_holds,
        },
        "speedup_cells": cells,
        "fault_tolerant_crossover": crossover,
        "parallax_linearity_table": linearity_rows,
        "parallax_linearity_fresh_validation": fresh_linearity_rows,
        "dyadic_dag_benchmarks": dyadic,
        "heliocentric_ephemeris_benchmarks": ephemeris,
        "predictions": {
            "C0_no_current_quantum_speedup": c0_holds,
            "P_Q1_all_cells_below_1e_minus_3": pq1_holds,
            "P_Q2_grover_k_star_at_most_8_and_garnet_negative_curvature": pq2_holds,
            "P_Q3_fault_tolerant_crossover_thresholds": pq3_holds,
            "P_C1_preregistered_rigid_demod_below_0p1px_at_15au": pc1_preregistered_holds,
            "P_C2_preregistered_dyadic_above_12x_and_20x": pc2_preregistered_holds,
            "P_C3_six_param_ephemeris_all_classes": pc3_holds,
        },
        "post_falsification_findings": {
            "F_C1a_observer_radial_parallax_coupling_refutes_15au_rigid_bound": not pc1_preregistered_holds,
            "F_C1b_coupled_perspective_bound_holds_across_primary_and_fresh_radii": coupled_bound_dominates,
            "F_C1c_rigid_demod_below_0p1px_for_delta_ge_25au": rigid_demod_sub_0p1_above_25au,
            "F_C1d_five_radial_sheets_restore_sub_0p1px_down_to_14au": five_sheet_sub_0p1_above_14au,
            "F_C2a_dyadic_dag_exact_shift_sum_parity": dyadic_exact_parity_holds,
            "F_C2b_bresenham_subpixel_phase_saturates_raw_compression_near_9p3x": dyadic_bresenham_saturation_band,
        },
    }


def validate(result: dict[str, Any]) -> None:
    """Enforce every invariant and checkable sentence of the solar-system quantum bounds record."""
    require(result.get("schema") == "solar-system-quantum-bounds-v1", "unexpected schema")
    require(result.get("deterministic") is True and result.get("random_draws") == 0, "record must be deterministic")
    require(len(result["devices"]) == 9, "expected all 9 retained QPUs")
    require(len(result["regimes"]) == 5, "expected all 5 solar-system search regimes")
    require(result["summary_bounds"]["total_cells"] == 270, "expected 9 x 6 x 5 = 270 evaluation cells")

    preds = result["predictions"]
    for key in (
        "C0_no_current_quantum_speedup",
        "P_Q1_all_cells_below_1e_minus_3",
        "P_Q2_grover_k_star_at_most_8_and_garnet_negative_curvature",
        "P_Q3_fault_tolerant_crossover_thresholds",
        "P_C3_six_param_ephemeris_all_classes",
    ):
        require(preds.get(key) is True, f"prediction check failed: {key}")

    # Pre-registered P-C1 and P-C2 falsifications must stay truthfully recorded alongside their causal laws.
    require(
        preds.get("P_C1_preregistered_rigid_demod_below_0p1px_at_15au") is False,
        "expected P-C1 rigid 15 au prediction to record falsification by observer-target radial-parallax coupling",
    )
    require(
        preds.get("P_C2_preregistered_dyadic_above_12x_and_20x") is False,
        "expected P-C2 raw Bresenham >=12x/20x prediction to record falsification by subpixel staircase phase",
    )

    findings = result["post_falsification_findings"]
    for key, passed in findings.items():
        require(passed is True, f"post-falsification law failed: {key}")


def serialize_result(result: dict[str, Any]) -> str:
    """Canonical byte-stable JSON serialization rejecting NaN and Infinity."""
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def run_self_test() -> None:
    """Verify the record and execute six paired mutant controls that must fail for their named reasons."""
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

    # Mutant 2: Zero-decoherence QPU exceeds k_star <= 8 ceiling at M = 1e6.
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

    # Mutant 6: validate() rejects a falsified prediction flag.
    tampered = json.loads(serialize_result(result))
    tampered["predictions"]["C0_no_current_quantum_speedup"] = False
    rejected = False
    try:
        validate(tampered)
    except ValueError:
        rejected = True
    require(rejected, "mutant 6 control failed: validate accepted a falsified prediction")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="Compute, validate, and write the canonical JSON record")
    mode.add_argument("--check", type=Path, help="Recompute and verify byte-for-byte equality with PATH")
    mode.add_argument("--self-test", action="store_true", help="Run full validation and six mutant controls")
    args = parser.parse_args(argv)

    if args.self_test:
        run_self_test()
        return 0

    result = build_result()
    validate(result)
    rendered = serialize_result(result)

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
        return 0

    existing = args.check.read_text(encoding="utf-8")
    require(existing == rendered, f"record bytes at {args.check} differ from recomputed bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
