"""Replay the normalized Gram quartic search and its exact witness Hessian."""

from __future__ import annotations

import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import sympy
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import cd_left_gram_spectrum as spectrum  # noqa: E402

import parallel  # noqa: E402
from cd_core import left_mult_matrix, left_mult_matrix_exact  # noqa: E402

DIM = 32
Q = np.arange(DIM)
PRODUCT_INDEX = Q[:, None] ^ Q
SIGNS = spectrum.table_for(DIM)
WITNESS = np.zeros(DIM, dtype=np.int64)
WITNESS[[1, 10, 18, 25]] = [1, -1, 1, 1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def signs_contract(matrix: np.ndarray) -> np.ndarray:
    """The adjoint of x -> L_x in the Euclidean and Frobenius metrics."""
    return (SIGNS * matrix[PRODUCT_INDEX, Q]).sum(axis=1)


def quartic(vector: np.ndarray) -> tuple[float, np.ndarray]:
    """The scale-invariant quartic and its Euclidean gradient off the origin."""
    length = np.linalg.norm(vector)
    unit = vector / length
    left = spectrum.left_matrix(SIGNS, unit)
    gram = left.T @ left
    value = float(np.sum(gram * gram))
    gradient = 4 * (signs_contract(left @ gram) - value * unit) / length
    return value, gradient


def minimize_negative(vector: np.ndarray) -> tuple[float, np.ndarray]:
    value, gradient = quartic(vector)
    return -value, -gradient


def direct_value(vector: np.ndarray) -> float:
    unit = vector / np.linalg.norm(vector)
    left = np.array(left_mult_matrix(DIM, unit.tolist()))
    gram = left.T @ left
    return float(np.trace(gram @ gram))


def exact_value(vector: list[int]) -> Fraction:
    """tr((L^T L)^2)/|v|^4 with rational entries from the scalar specification."""
    left = sympy.Matrix(left_mult_matrix_exact(len(vector), vector))
    gram = left.T * left
    return Fraction(int((gram * gram).trace()), sum(x * x for x in vector) ** 2)


def mixed(vector: np.ndarray) -> np.ndarray:
    """Four orthogonal imaginary octonion halves, each of norm one half."""
    blocks = vector.reshape(4, 8)
    frame = np.linalg.qr(blocks[:, 1:].T)[0].T / 2
    require(bool(np.max(np.abs(frame @ frame.T - np.eye(4) / 4)) < 1e-14), "mixed Gram")
    return np.column_stack((np.zeros(4), frame)).ravel()


def optimize(item: tuple[str, int, np.ndarray]) -> dict[str, Any]:
    family, index, initial = item
    result = minimize(
        minimize_negative, initial, method="L-BFGS-B", jac=True, options={"ftol": 1e-15, "gtol": 1e-9, "maxiter": 400}
    )
    endpoint = result.x / np.linalg.norm(result.x)
    value = direct_value(endpoint)
    require(abs(value + result.fun) < 1e-9, "objective disagreement")
    output: dict[str, Any] = {
        "family": family,
        "index": index,
        "initial": direct_value(initial),
        "final": value,
        "success": bool(result.success),
        "status": int(result.status),
        "message": str(result.message),
        "gradient": float(np.linalg.norm(quartic(endpoint)[1])),
        "iterations": int(result.nit),
    }
    if value > 88 + 1e-7:
        numerator = np.rint(endpoint * 10**9).astype(np.int64).tolist()
        output["exact_direction"] = numerator
        output["exact_value"] = str(exact_value(numerator))
    return output


def controls(unit: np.ndarray) -> dict[str, Any]:
    direction = np.roll(unit, 1)
    derivative = float(quartic(unit)[1] @ direction)
    step = 1e-5
    difference = (direct_value(unit + step * direction) - direct_value(unit - step * direction)) / (2 * step)
    relative = abs(derivative - difference) / max(abs(derivative), 1e-15)
    require(relative < 1e-6, "differential disagreement")
    spectrum.sign_map_item(DIM)
    basis = [1] + [0] * (DIM - 1)
    sedenion = [0] * 16
    sedenion[1], sedenion[10] = 1, -1
    values = [exact_value(vector) for vector in (basis, sedenion, WITNESS.tolist())]
    require(values == [32, 24, 88], "exact controls")
    untwisted = spectrum.left_matrix(np.ones((DIM, DIM), dtype=np.int64), np.ones(DIM, dtype=np.int64))
    gram = untwisted.T @ untwisted
    untwisted_value = Fraction(int((gram @ gram).trace()), DIM**2)
    require(untwisted_value == 1024, "sign mutant")
    return {
        "gradient_relative_error": relative,
        "exact_basis_sedenion_witness": [str(v) for v in values],
        "untwisted_uniform": str(untwisted_value),
    }


def exact_hessian() -> dict[str, Any]:
    """Compute the characteristic polynomial on the unit sphere over the rationals."""
    vector = WITNESS
    left = spectrum.left_matrix(SIGNS, vector)
    gram = left.T @ left
    require(bool(np.array_equal(signs_contract(left @ gram), 352 * vector)), "witness gradient")
    eye = np.eye(DIM, dtype=np.int64)

    def hessian_column(tangent: np.ndarray) -> np.ndarray:
        variation = spectrum.left_matrix(SIGNS, tangent)
        return 4 * signs_contract(variation @ gram + left @ (variation.T @ left + left.T @ variation))

    ambient = np.array([hessian_column(e) for e in eye]).T
    # L_(v/2) = L_v/2. Constrained Hessian at v/2 subtracts 4 F(v/2) = 352 from its diagonal.
    projection_times_four = 4 * eye - np.outer(vector, vector)
    scaled = projection_times_four @ (ambient - 1408 * eye) @ projection_times_four
    require(bool(np.array_equal(scaled.T, scaled)), "asymmetric Hessian")
    roots = sympy.Matrix(scaled).eigenvals()
    require(sum(roots.values()) == DIM and 0 in roots, "incomplete projected spectrum")
    multiplicities = {str(Fraction(int(root), 64)): int(count) for root, count in roots.items() if root.is_Integer}
    require(sum(multiplicities.values()) == DIM, "nonintegral scaled root")
    multiplicities["0"] -= 1  # The projection also kills the radial direction.
    # At (u,v,w,y)=(e1,-e2,e2,e1)/2 the two-frame tangent obeys
    # du[1] = dv[2] = 0 and dv[1] = du[2], with dy=du and dw=-dv.
    tangent_pairs = [(eye[2, :8], eye[1, :8])]
    for j in range(3, 8):
        tangent_pairs.extend([(eye[j, :8], np.zeros(8, dtype=np.int64)), (np.zeros(8, dtype=np.int64), eye[j, :8])])
    tangent_frame = np.column_stack([np.concatenate((du, dv, -dv, du)) for du, dv in tangent_pairs])
    rank = int(sympy.Matrix(tangent_frame).rank())
    require(rank == 11 == multiplicities["0"] and bool(np.all(scaled @ tangent_frame == 0)), "frame tangent kernel")
    return {"unit_tangent_hessian": multiplicities, "exact_frame_tangent_dimension": rank}


def main() -> None:
    families = [(d, twist) for d in spectrum.SAMPLE_DIMS for twist in (True, False)]
    branches = np.random.SeedSequence(spectrum.SEED).spawn(len(families))
    sequences = branches[families.index((DIM, True))].spawn(spectrum.SAMPLES[DIM])
    starts = [spectrum.unit(np.random.default_rng(sequence), DIM) for sequence in sequences]
    report: dict[str, Any] = {"controls": controls(starts[0]), **exact_hessian()}
    items = [
        (family, i, start if family == "sphere" else mixed(start))
        for family in ("sphere", "mixed")
        for i, start in enumerate(starts)
    ]
    rows = parallel.ordered_map(optimize, items)
    existing = json.loads(spectrum.RECORD.read_text())
    recorded_mean = next(
        row["m2"]["mean"] for row in existing["sampled"] if row["dim"] == DIM and row["algebra"] == "cayley-dickson"
    )
    mean = np.mean([row["initial"] / DIM for row in rows if row["family"] == "sphere"])
    require(abs(mean - recorded_mean) < 1e-8, "prior random vectors differ")
    report["sphere_initial_mean_m2"] = float(mean)
    for family in ("sphere", "mixed"):
        subset = [row for row in rows if row["family"] == family]
        values = [row["final"] for row in subset]
        report[family] = {
            "count": len(subset),
            "minimum": min(values),
            "maximum": max(values),
            "basins_rounded_to_six_digits": dict(Counter(round(v, 6) for v in values)),
            "gradient_max": max(row["gradient"] for row in subset),
            "iteration_range": [min(row["iterations"] for row in subset), max(row["iterations"] for row in subset)],
            "failures": [row for row in subset if not row["success"]],
            "nonstationary_gradient_above_1e-5": [row for row in subset if row["gradient"] > 1e-5],
            "above_threshold": [row for row in subset if row["final"] > 88 + 1e-7],
        }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
