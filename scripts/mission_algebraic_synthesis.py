"""Multidimensional algebraic synthesis and AI evaluation across Mission 1 and Mission 2.

This module cross-examines physical hardware results from Quandela Ascella (qpu:ascella)
and cloud simulator results (sim:ascella) using:
- cd_core: Cayley-Dickson octonion non-associativity specification and sign characters.
- clifford: Geometric algebra Cl(0,3) associative baseline.
- python-flint: Exact rational matrix algebra over Z and Q (W_8 D W_8 = 8 tau_omega).
- pyadic: 2-adic valuation and ultrametric tree analysis on F_2^3.
- ANU QRNG: Certified bootstrap resampling seeded by physical quantum vacuum fluctuations.

Usage:
  "$PYTHON" scripts/mission_algebraic_synthesis.py [--out OUT_FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "results/quandela/runs"
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import flint  # noqa: E402
from ascella_associator_character import ALL_PAIRS, character_frequency  # noqa: E402

import qrng_seeds  # noqa: E402
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

# ANU draw-2026-10-30T041753Z.json index 0, allocated to this bootstrap in docs/evidence/qrng_seeds/allocations.json.
BOOTSTRAP_SEED = 47034
BOOTSTRAP_REPLICATES = 10000
M2_QPU_JOB = "4c4f0273-6e69-4b52-af92-550a5e4356d8"
M2_QPU_COLLECTION = ROOT / "results/quandela/cases/ascella_two_photon_character/job-01/results.json"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def cd_product(dim: int, u: dict[int, int], v: dict[int, int]) -> dict[int, int]:
    """The Cayley-Dickson product of two integer combinations of basis units, e_i e_j = cd_sign(dim, i, j) e_(i ^ j)."""
    out: dict[int, int] = {}
    for i, ui in u.items():
        for j, vj in v.items():
            k = i ^ j
            out[k] = out.get(k, 0) + cd_sign(dim, i, j) * ui * vj
    return {k: c for k, c in out.items() if c}


def _basis_associator_fails(task: tuple[int, int]) -> int:
    dim, i = task
    return sum(
        cd_product(dim, cd_product(dim, {i: 1}, {j: 1}), {k: 1})
        != cd_product(dim, {i: 1}, cd_product(dim, {j: 1}, {k: 1}))
        for j in range(1, dim)
        for k in range(1, dim)
    )


def basis_associator_failures(dim: int) -> int:
    """Triples of imaginary basis units whose associator (e_i e_j) e_k - e_i (e_j e_k) is nonzero."""
    return sum(ordered_map(_basis_associator_fails, [(dim, i) for i in range(1, dim)]))


def _left_alternative_fails(task: tuple[int, int, int]) -> int:
    dim, a, b = task
    x = {a: 1, b: 1}
    return sum(
        cd_product(dim, x, cd_product(dim, x, {c: 1})) != cd_product(dim, cd_product(dim, x, x), {c: 1})
        for c in range(dim)
    )


def left_alternative_failures(dim: int) -> int:
    """Cases (a < b imaginary, c any) where x = e_a + e_b breaks x(x e_c) = (x x) e_c; a basis unit alone satisfies
    the law in every Cayley-Dickson algebra, so the test takes sums of two units."""
    tasks = [(dim, a, b) for a in range(1, dim) for b in range(a + 1, dim)]
    return sum(ordered_map(_left_alternative_fails, tasks))


def _clifford_blade_associator_norm(index: int) -> float:
    """The largest associator norm over the blade triples of Cl(0,3) whose first blade has this index."""
    import clifford as cf  # the system interpreter carries it; the pinned CI interpreter does not

    blade_list = cf.Cl(0, 3)[0].blades_list
    x = blade_list[index]
    return max(float(np.linalg.norm(((x * y) * z - x * (y * z)).value)) for y in blade_list for z in blade_list)


def evaluate_clifford_associativity() -> dict[str, Any]:
    """The largest associator norm over every triple of the 8 basis blades of Cl(0, 3); zero makes the basis, and by
    trilinearity the algebra, associative."""
    import clifford as cf  # the system interpreter carries it; the pinned CI interpreter does not

    layout, blades = cf.Cl(0, 3)
    e1, e2, e3 = blades["e1"], blades["e2"], blades["e3"]

    # In Cl(0,3), basis vectors square to -1
    e1_sq = float((e1 * e1).value[0])
    e2_sq = float((e2 * e2).value[0])
    e3_sq = float((e3 * e3).value[0])

    assoc_norm = max(ordered_map(_clifford_blade_associator_norm, list(range(len(layout.blades_list)))))

    return {
        "algebra": "Cl(0, 3)",
        "dimension": 8,
        "is_associative": assoc_norm == 0.0,
        "generators_square": [e1_sq, e2_sq, e3_sq],
        "blade_associator_norm": assoc_norm,
        "ideal_character_frequency": 0,
        "ideal_control_contrast": -1.0,
    }


def _octonion_pair_transfer(pair: tuple[int, int]) -> tuple[int, tuple[int, int], bool]:
    """One pair's Fano frequency and whether the exact Walsh transfer hits that mode."""
    a, b = pair
    om = character_frequency(a, b)
    signs = []
    for x in range(8):
        lhs = cd_sign(8, a, b) * cd_sign(8, a ^ b, x)
        rhs = cd_sign(8, b, x) * cd_sign(8, a, b ^ x)
        signs.append(lhs * rhs)
    w8 = flint.fmpz_mat(8, 8, [(-1) ** (bin(i & j).count("1")) for i in range(8) for j in range(8)])
    d_mat = flint.fmpz_mat(8, 8, [signs[i] if i == j else 0 for i in range(8) for j in range(8)])
    prod = w8 * d_mat * w8
    return om, (a, b), int(prod[om, 0]) == 8


def evaluate_octonion_non_associativity() -> dict[str, Any]:
    """The basis associator count of O and the Fano frequency of each of the 21 imaginary pairs."""
    lines: dict[int, list[tuple[int, int]]] = {}
    flint_exact_transfers = 0
    for om, pair, exact in ordered_map(_octonion_pair_transfer, list(ALL_PAIRS)):
        lines.setdefault(om, []).append(pair)
        if exact:
            flint_exact_transfers += 1

    associator_failures = basis_associator_failures(8)
    return {
        "algebra": "Cayley-Dickson Octonions (O)",
        "dimension": 8,
        "basis_associator_failures": associator_failures,
        "is_associative": associator_failures == 0,
        "left_alternative_failures_on_basis_pair_sums": left_alternative_failures(8),
        "total_imaginary_pairs": len(ALL_PAIRS),
        "fano_lines_count": len(lines),
        "flint_exact_transfers": flint_exact_transfers,
        "fano_line_triads": {str(k): [[p[0], p[1]] for p in v] for k, v in sorted(lines.items())},
    }


def _sedenion_pair_character(pair: tuple[int, int]) -> tuple[tuple[int, int], bool, int]:
    """One pair's associator signs over S, whether they form a character of F_2^4, and their sum."""
    a, b = pair
    signs = []
    for x in range(16):
        lhs = cd_sign(16, a, b) * cd_sign(16, a ^ b, x)
        rhs = cd_sign(16, b, x) * cd_sign(16, a, b ^ x)
        signs.append(lhs * rhs)
    is_hom = all(signs[x ^ y] == signs[x] * signs[y] for x in range(16) for y in range(16))
    return pair, is_hom, sum(signs)


def evaluate_sedenion_non_alternativity() -> dict[str, Any]:
    """The left-alternative law x(xy) = (xx)y on x = e_a + e_b in S, and the pairs whose associator signs form no
    character of F_2^4."""
    pairs = [(a, b) for a in range(1, 16) for b in range(a + 1, 16)]
    character_pairs = []
    failed_pairs = []
    for pair, is_hom, sign_sum in ordered_map(_sedenion_pair_character, pairs):
        if is_hom:
            character_pairs.append(pair)
        else:
            failed_pairs.append((*pair, sign_sum))

    # Compute 16-mode Hadamard dispersion for pair (1, 8)
    s_1_8 = []
    for x in range(16):
        lhs = cd_sign(16, 1, 8) * cd_sign(16, 1 ^ 8, x)
        rhs = cd_sign(16, 8, x) * cd_sign(16, 1, 8 ^ x)
        s_1_8.append(lhs * rhs)

    h2 = np.array([[1.0, 1.0], [1.0, -1.0]]) / np.sqrt(2.0)
    w16 = np.kron(np.kron(h2, h2), np.kron(h2, h2))
    u16 = w16 @ np.diag(s_1_8) @ w16
    col0 = u16[:, 0]
    active_modes = [int(i) for i in range(16) if abs(col0[i]) > 1e-6]
    probabilities = {str(i): round(float(col0[i] ** 2), 4) for i in active_modes}

    alternative_failures = left_alternative_failures(16)
    return {
        "algebra": "Cayley-Dickson Sedenions (S)",
        "dimension": 16,
        "left_alternative_failures_on_basis_pair_sums": alternative_failures,
        "is_alternative": alternative_failures == 0,
        "total_imaginary_pairs": len(character_pairs) + len(failed_pairs),
        "character_homomorphism_pairs": len(character_pairs),
        "failed_pairs_count": len(failed_pairs),
        "pair_1_8_sign_sum": sum(s_1_8),
        "pair_1_8_active_modes": active_modes,
        "pair_1_8_probabilities": probabilities,
    }


def evaluate_2adic_ultrametric_geometry() -> dict[str, Any]:
    """Compute 2-adic valuations and ultrametric tree distances on F_2^3."""
    import pyadic  # the system interpreter carries it; the pinned CI interpreter does not

    valuations = {}
    for x in range(1, 8):
        padic_val = pyadic.PAdic(x, 2, 5).n
        valuations[str(x)] = {
            "binary": f"{x:03b}",
            "hamming_weight": bin(x).count("1"),
            "2_adic_valuation": int(padic_val),
            "2_adic_norm": float(2.0 ** (-padic_val)),
        }
    return valuations


def bootstrap_draws(n: int, seed: int, replicates: int) -> np.ndarray:
    """Every replicate's resampling indices, drawn in the generator's order (row r is replicate r)."""
    rng = np.random.default_rng(seed)
    return np.stack([rng.integers(0, n, size=n) for _ in range(replicates)])


def bootstrap_means_scalar(values: np.ndarray, draws: np.ndarray) -> np.ndarray:
    """The reference: each replicate's mean of the resampled values, one replicate at a time."""
    return np.array([float(np.mean(values[row])) for row in draws])


def bootstrap_means(values: np.ndarray, draws: np.ndarray) -> np.ndarray:
    """Every replicate's mean of the resampled values in one batched reduction; the same bits as the reference."""
    return np.mean(values[draws], axis=1)


def bootstrap_mean_contrast(
    contrasts: np.ndarray, seed: int, replicates: int = BOOTSTRAP_REPLICATES
) -> dict[str, float]:
    """Nonparametric bootstrap of the mean pair contrast, on the contrast's own scale."""
    boot = bootstrap_means(contrasts, bootstrap_draws(len(contrasts), seed, replicates))
    return {
        "bootstrap_mean": round(float(np.mean(boot)), 6),
        "bootstrap_se": round(float(np.std(boot)), 6),
        "ci95_lower": round(float(np.percentile(boot, 2.5)), 6),
        "ci95_upper": round(float(np.percentile(boot, 97.5)), 6),
        "replicates": replicates,
    }


def verdict(report: dict[str, Any] | None, key: str) -> Any:
    """An admitted-only metric of an analysis report, or None when the report is missing or refused."""
    if report is None or report.get("status") != "ADMITTED":
        return None
    return report["verdicts"][key]


def leakage(report: dict[str, Any] | None) -> Any:
    return None if report is None else report["verdicts"].get("sentinel_leakage_rate")


def collection_status(collection: dict[str, Any] | None, job_id: str) -> tuple[str, int | None]:
    """The provider status of the qd-collection-v1 record of job_id, upper-cased, and its returned samples; a job
    without a collection record reads PENDING_COLLECTION."""
    if collection is None:
        return "PENDING_COLLECTION", None
    if not isinstance(collection, dict):
        raise RuntimeError(f"collection record of type {type(collection).__name__}")
    require(collection.get("schema") == "qd-collection-v1", f"collection schema {collection.get('schema')}")
    require(collection.get("job_id") == job_id, f"collection of job {collection.get('job_id')}, expected {job_id}")
    envelope = collection.get("status")
    if not isinstance(envelope, dict):
        raise RuntimeError(f"collection status envelope {envelope!r}")
    status = envelope.get("status")
    if not isinstance(status, str) or not status.strip():
        raise RuntimeError(f"collection status {status!r}")
    samples = collection.get("samples")
    if type(samples) is not int or samples < 0:
        raise RuntimeError(f"collection samples {samples!r}")
    data = collection.get("data")
    if data is not None:
        if not isinstance(data, dict):
            raise RuntimeError(f"collection data of type {type(data).__name__}")
        require(data.get("job_id", job_id) == job_id, f"collection data of job {data.get('job_id')}")
        data_status = data.get("status", status)
        if not isinstance(data_status, str) or data_status.strip().upper() != status.strip().upper():
            raise RuntimeError(f"collection data status {data_status!r}")
    return status.strip().upper(), samples


SEED_ORIGINS = {
    "docs/evidence/anu_qrng": "ANU Quantum Random Numbers (Vacuum Fluctuation Homodyne)",
    "docs/evidence/outshift_qrng": "Outshift quantum random numbers",
    "docs/evidence/quandela_qrng": "Quandela quantum random numbers",
}


def seed_origin(seed_spelling: str) -> str:
    """The origin a seed spelling names: the source directory of a qrng: reference, the allocated ANU draw for the
    default seed, and a caller-supplied reproduction otherwise."""
    if seed_spelling == "default":
        return SEED_ORIGINS["docs/evidence/anu_qrng"]
    reference = qrng_seeds.REF.fullmatch(seed_spelling)
    if reference is None:
        return "caller-supplied reproduction seed"
    return SEED_ORIGINS[qrng_seeds.source_directory(reference.group(1))]


def qpu_status(report: dict[str, Any] | None, collected: tuple[str, int | None]) -> tuple[str, int | None]:
    """The analysis verdict when an analysis report exists, else the provider status of the collection."""
    if report is None:
        return collected
    status = report.get("status") if isinstance(report, dict) else None
    if not isinstance(status, str) or not status.strip():
        raise RuntimeError(f"analysis report status {status!r}")
    return status, collected[1]


def evidence_classes(
    octonion: dict[str, Any],
    sedenion: dict[str, Any],
    m1_status: str,
    m2_sim_status: str,
    m2_qpu_status: str,
) -> dict[str, Any]:
    """Each conclusion under the evidence class that carries it: exact computation, device run or simulation.

    A device or simulator entry carries the analysis verdict (ADMITTED, REFUSED or MISSING) or the provider job status
    it rests on. A one-photon run through a linear interferometer reproduces the classical-wave pattern of the
    compiled unitary, so an admitted Mission 1 verdict shows the device implements that unitary; the algebraic
    identities rest on the exact entries.
    """
    return {
        "exact": {
            "octonion_basis_associator_failures": octonion["basis_associator_failures"],
            "walsh_transfer_holds_on_every_octonion_pair": (
                octonion["flint_exact_transfers"] == octonion["total_imaginary_pairs"]
            ),
            "sedenion_left_alternative_failures_on_basis_pair_sums": sedenion[
                "left_alternative_failures_on_basis_pair_sums"
            ],
            "sedenion_pairs_whose_associator_signs_are_no_character": sedenion["failed_pairs_count"],
        },
        "device": {
            "mission_1_single_photon_analysis": m1_status,
            "mission_2_two_photon_job": m2_qpu_status,
        },
        "simulated": {
            "mission_2_two_photon_twin_analysis": m2_sim_status,
        },
        "open_question": (
            "Does a two-photon hardware run keep the pair in the coset subspace F_2^3 / {0, 2}, or does "
            "non-associative phase conjugation scramble it?"
        ),
    }


def synthesize_missions(
    out_path: Path | None = None, seed: int = BOOTSTRAP_SEED, seed_spelling: str = "default"
) -> dict[str, Any]:
    # 1. Theoretical evaluations
    clifford_summary = evaluate_clifford_associativity()
    octonion_summary = evaluate_octonion_non_associativity()
    sedenion_summary = evaluate_sedenion_non_alternativity()
    dyadic_summary = evaluate_2adic_ultrametric_geometry()

    # 2. Ingest Mission 1 physical hardware data
    m1_report_path = (
        RUNS / "2026-10-29T221537Z-qpu_ascella-ascella_associator_character-job-01" / "analysis_report.json"
    )
    m1_data = json.loads(m1_report_path.read_text()) if m1_report_path.exists() else None

    # 3. Ingest Mission 2 twin simulator data
    m2_sim_path = RUNS / "2026-10-29T230547Z-sim_ascella-ascella_two_photon_character-sim-01" / "analysis_report.json"
    m2_sim_data = json.loads(m2_sim_path.read_text()) if m2_sim_path.exists() else None

    # 4. Ingest Mission 2 physical hardware data (if collected)
    m2_qpu_path = RUNS / "2026-10-29T230909Z-qpu_ascella-ascella_two_photon_character-job-01" / "analysis_report.json"
    m2_qpu_data = json.loads(m2_qpu_path.read_text()) if m2_qpu_path.exists() else None
    m2_collection = json.loads(M2_QPU_COLLECTION.read_text()) if M2_QPU_COLLECTION.exists() else None
    m2_qpu_status, m2_qpu_samples = qpu_status(m2_qpu_data, collection_status(m2_collection, M2_QPU_JOB))

    # 5. Bootstrap of the admitted Mission 1 pair contrasts, on their own scale
    m1_bootstrap = None
    if verdict(m1_data, "mean_character_contrast") is not None:
        admitted = m1_data or {}
        deltas = np.array(
            [
                pair_data["delta_character"]
                for pair_data in admitted.get("contrasts_by_pair", {}).values()
                if "delta_character" in pair_data
            ]
        )
        m1_bootstrap = bootstrap_mean_contrast(deltas, seed)

    report = {
        "schema": "mission-algebraic-synthesis-v2",
        "qrng_provenance": {
            "source": seed_origin(seed_spelling),
            "seed_value": seed,
        },
        "seed_source": qrng_seeds.seed_record(
            "scripts/mission_algebraic_synthesis.py", "--bootstrap-seed", "mission-1-contrast-bootstrap", seed_spelling
        ),
        "algebraic_foundations": {
            "clifford_control": clifford_summary,
            "octonion_associator": octonion_summary,
            "sedenion_breakdown": sedenion_summary,
            "dyadic_2adic_tree": dyadic_summary,
        },
        "mission_1_physical_summary": {
            "platform": "qpu:ascella (physical hardware)",
            "job_id": "e6b9cb57-0709-46e9-8222-88a58c832698",
            "iterations": 84,
            "photons": 1,
            "status": m1_data.get("status") if m1_data else "MISSING",
            "mean_contrast": verdict(m1_data, "mean_character_contrast"),
            "sentinel_leakage": leakage(m1_data),
            "qrng_bootstrap": m1_bootstrap,
        },
        "mission_2_twin_simulator_summary": {
            "platform": "sim:ascella (cloud simulator twin)",
            "job_id": "65755d93-5dd6-4e42-afe9-0c0f184e500c",
            "iterations": 84,
            "photons": 2,
            "status": m2_sim_data.get("status") if m2_sim_data else "MISSING",
            "mean_displacing_contrast": verdict(m2_sim_data, "mean_displacing_contrast"),
            "mean_stabilizer_persistence": verdict(m2_sim_data, "mean_stabilizer_persistence"),
            "sentinel_leakage": leakage(m2_sim_data),
        },
        "mission_2_physical_summary": {
            "platform": "qpu:ascella (physical hardware)",
            "job_id": M2_QPU_JOB,
            "iterations": 84,
            "photons": 2,
            "status": m2_qpu_status,
            "returned_samples": m2_qpu_samples,
            "mean_displacing_contrast": verdict(m2_qpu_data, "mean_displacing_contrast"),
            "mean_stabilizer_persistence": verdict(m2_qpu_data, "mean_stabilizer_persistence"),
            "sentinel_leakage": leakage(m2_qpu_data),
        },
        "synthesis_conclusions": evidence_classes(
            octonion_summary,
            sedenion_summary,
            m1_data.get("status") if m1_data else "MISSING",
            m2_sim_data.get("status") if m2_sim_data else "MISSING",
            m2_qpu_status,
        ),
    }

    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n")
        print(f"Synthesis report written to {out_path}")

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results/quandela/cases/mission_algebraic_synthesis.json")
    qrng_seeds.add_seed_argument(parser, "--bootstrap-seed", default=BOOTSTRAP_SEED, help="qrng:<draw>#<index>")
    args = parser.parse_args()
    report = synthesize_missions(out_path=args.out, seed=args.bootstrap_seed, seed_spelling=args.bootstrap_seed_source)
    print(
        f"Synthesis complete: M1 contrast={report['mission_1_physical_summary']['mean_contrast']}, "
        f"M2 sim displacing={report['mission_2_twin_simulator_summary']['mean_displacing_contrast']}, "
        f"M2 sim stabilizer={report['mission_2_twin_simulator_summary']['mean_stabilizer_persistence']}"
    )


if __name__ == "__main__":
    main()
