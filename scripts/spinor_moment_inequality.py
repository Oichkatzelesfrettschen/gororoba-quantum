"""The sharp spinor-moment inequality of openai/math family 381, checked on its finite-dimensional statement.

Each of U_0, ..., U_3 is C^2 with the quaternionic structure J(z_1, z_2) = (-conj z_2, conj z_1), and D = C^r
has ordinary conjugation. V_r is the real subspace of U_0 (x) U_1 (x) U_2 (x) U_3 (x) D fixed by the tensor product
Theta of the five antilinear maps. The moment mu_r pairs a self-dual form u and a gauge generator xi as
<mu_r(psi), u (x) xi> = (1/4) Re <c(u) xi psi, psi>, with c(u_h) = sqrt 2 i sigma_h on U_0, xi = i sigma_k on U_1, U_2
and U_3, and xi = 2(E_ab - E_ba) on D. The source states min |mu_r|^2 = (1/8) max(4/r - 1, 0) on the unit sphere of
V_r and proves it through a purity identity. PREDICTIONS.md beside the record states each check and its falsifier:

P1. Theta^2 = I and V_r has real dimension 16r (exact).
P2. t_01 + t_02 + t_03 + d_0 = 4 tr(rho_D^2) - |psi|^4 + (3 d_0 + d_1 + d_2 + d_3)/4 at Gaussian-integer points
    of V_r, in exact integer arithmetic (a Schwartz-Zippel check of a quartic identity).
P3. Least-squares minimization from 64 random starts reaches (1/8) max(4/r - 1, 0) and never goes below it.
P4. At r = 3 the minimizers have reduced density operator I_6/6 on each U_i (x) D.
C1. The identity fails for generic complex psi outside V_r.
C2. 8 |mu_r|^2 computed from the pairing equals t_01 + t_02 + t_03 + d_0 (the normalization of equation (3.2)).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np  # noqa: E402
from scipy.optimize import least_squares  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "evidence" / "spinor-moment-inequality" / "record.json"
# QRNG allocation: docs/evidence/qrng_seeds/allocations.json,
# draw-2026-11-30T214535Z index 26.
SEED = 43240
RANKS = (1, 2, 3, 4, 5, 6)
POINTS = 32
STARTS = 64
TOLERANCE = 1e-9
DENSITY_TOLERANCE = 1e-6
EXACT_LIMIT = 2**50

SIGMA = (
    np.array([[0, 1], [1, 0]], dtype=complex),
    np.array([[0, -1j], [1j, 0]], dtype=complex),
    np.array([[1, 0], [0, -1]], dtype=complex),
)
EPSILON = np.array([[0, -1], [1, 0]], dtype=complex)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def apply(matrix: np.ndarray, axis: int, psi: np.ndarray) -> np.ndarray:
    return np.moveaxis(np.tensordot(matrix, psi, axes=([1], [axis])), 0, axis)


def theta(psi: np.ndarray) -> np.ndarray:
    out = np.conj(psi)
    for axis in range(4):
        out = apply(EPSILON, axis, out)
    return out


def generators(rank: int) -> list[np.ndarray]:
    out = []
    for a in range(rank):
        for b in range(a + 1, rank):
            z = np.zeros((rank, rank), dtype=complex)
            z[a, b], z[b, a] = 2j, -2j
            out.append(z)
    return out


def expectation(psi: np.ndarray, factors: dict[int, np.ndarray]) -> complex:
    image = psi
    for axis, matrix in factors.items():
        image = apply(matrix, axis, image)
    return complex(np.vdot(psi, image))


def operators(rank: int) -> dict[str, list[dict[int, np.ndarray]]]:
    """The Hermitian operators whose squared expectations make up t_0j and d_i."""
    z = generators(rank)
    ops: dict[str, list[dict[int, np.ndarray]]] = {}
    for j in (1, 2, 3):
        ops[f"t0{j}"] = [{0: SIGMA[h], j: SIGMA[k]} for h in range(3) for k in range(3)]
    for i in range(4):
        ops[f"d{i}"] = [{i: SIGMA[h], 4: m} for h in range(3) for m in z]
    return ops


def exact(value: complex) -> int:
    require(value.imag == 0 and value.real == round(value.real), f"non-integral value {value}")
    require(abs(value.real) < EXACT_LIMIT, f"value {value} outside exact float range")
    return round(value.real)


def identity_sides(psi: np.ndarray, rank: int) -> tuple[int, int]:
    """Four times each side of t_01 + t_02 + t_03 + d_0 = 4p|psi|^4 - |psi|^4 + (3d_0 + d_1 + d_2 + d_3)/4."""
    sums = {name: sum(exact(expectation(psi, op)) ** 2 for op in ops) for name, ops in operators(rank).items()}
    matrix = psi.reshape(16, rank)
    rho = matrix.T @ np.conj(matrix)
    purity = sum(exact(complex(x * np.conj(x))) for x in rho.ravel())
    norm = exact(complex(np.vdot(psi, psi)))
    left = 4 * (sums["t01"] + sums["t02"] + sums["t03"] + sums["d0"])
    right = 16 * purity - 4 * norm**2 + 3 * sums["d0"] + sums["d1"] + sums["d2"] + sums["d3"]
    return left, right


def gaussian_integer(rng: np.random.Generator, rank: int) -> np.ndarray:
    shape = (2, 2, 2, 2, rank)
    return rng.integers(-3, 4, size=shape) + 1j * rng.integers(-3, 4, size=shape)


def moment_squared(psi: np.ndarray, rank: int) -> float:
    """|mu_r(psi)|^2 from the pairing, with orthonormal bases of the self-dual forms and of the gauge algebra."""
    gauge = [(j, 1j * SIGMA[k]) for j in (1, 2, 3) for k in range(3)]
    gauge += [(4, -1j * m) for m in generators(rank)]
    total = 0.0
    for h in range(3):
        for axis, xi in gauge:
            value = 0.25 * expectation(psi, {0: np.sqrt(2) * 1j * SIGMA[h], axis: xi}).real
            total += value * value
    return total


def real_basis(rank: int) -> np.ndarray:
    """Columns: a real-orthonormal basis of V_r as complex vectors."""
    e = EPSILON.real
    big = np.kron(np.kron(np.kron(np.kron(e, e), e), e), np.eye(rank))
    require(np.array_equal(big @ big, np.eye(16 * rank)), "Theta is not an involution")
    values, vectors = np.linalg.eigh(big)
    plus = vectors[:, values > 0]
    minus = vectors[:, values < 0]
    return np.hstack([plus, 1j * minus])


def quadratic_forms(rank: int, basis: np.ndarray) -> np.ndarray:
    forms = []
    for name, ops in operators(rank).items():
        if name in ("t01", "t02", "t03", "d0"):
            for op in ops:
                full = np.eye(1, dtype=complex)
                for axis in range(5):
                    full = np.kron(full, op.get(axis, np.eye(2 if axis < 4 else rank)))
                forms.append((basis.conj().T @ full @ basis).real)
    return np.array(forms)


def minimize(rank: int, rng: np.random.Generator) -> dict[str, Any]:
    basis = real_basis(rank)
    forms = quadratic_forms(rank, basis)
    scale = 1 / np.sqrt(8)

    def residual(x: np.ndarray) -> np.ndarray:
        return scale * np.einsum("i,kij,j->k", x, forms, x) / (x @ x)

    def jacobian(x: np.ndarray) -> np.ndarray:
        norm = x @ x
        q = np.einsum("i,kij,j->k", x, forms, x)
        grad = 2 * np.einsum("kij,j->ki", forms, x)
        return scale * (grad / norm - np.outer(q, 2 * x) / norm**2)

    predicted = Fraction(1, 8) * max(Fraction(4, rank) - 1, Fraction(0))
    values, deviations = [], []
    for _ in range(STARTS):
        start = rng.standard_normal(16 * rank)
        fit = least_squares(residual, start, jac=jacobian, method="trf", xtol=1e-15, ftol=1e-15, gtol=1e-15)
        x = fit.x / np.linalg.norm(fit.x)
        value = float(np.sum(residual(x) ** 2))
        values.append(value)
        if rank == 3 and abs(value - float(predicted)) <= TOLERANCE:
            psi = (basis @ x).reshape(2, 2, 2, 2, rank)
            deviations.append(max(density_deviation(psi, i, rank) for i in range(4)))
    row: dict[str, Any] = {
        "rank": rank,
        "predicted_minimum": str(predicted),
        "minimum": min(values),
        "starts": STARTS,
        "starts_at_predicted": sum(abs(v - float(predicted)) <= TOLERANCE for v in values),
        "starts_below_predicted": sum(v < float(predicted) - TOLERANCE for v in values),
    }
    if rank == 3:
        row["largest_density_deviation"] = max(deviations) if deviations else None
    psi = (basis @ (rng.standard_normal(16 * rank))).reshape(2, 2, 2, 2, rank)
    row["normalization_error"] = normalization_error(psi, rank)
    return row


def density_deviation(psi: np.ndarray, factor: int, rank: int) -> float:
    psi = psi / np.linalg.norm(psi)
    moved = np.moveaxis(psi, factor, 3).reshape(8, 2 * rank)
    rho = moved.T @ np.conj(moved)
    return float(np.max(np.abs(rho - np.eye(2 * rank) / (2 * rank))))


def normalization_error(psi: np.ndarray, rank: int) -> float:
    psi = psi / np.linalg.norm(psi)
    sums = {name: sum(expectation(psi, op).real ** 2 for op in ops) for name, ops in operators(rank).items()}
    expected = sums["t01"] + sums["t02"] + sums["t03"] + sums["d0"]
    return abs(8 * moment_squared(psi, rank) - expected)


def identity_row(rank: int, rng: np.random.Generator) -> dict[str, Any]:
    held = 0
    for _ in range(POINTS):
        v = gaussian_integer(rng, rank)
        psi = v + theta(v)
        require(np.array_equal(theta(psi), psi), "point outside V_r")
        left, right = identity_sides(psi, rank)
        held += left == right
    control_failures = 0
    for _ in range(POINTS):
        left, right = identity_sides(gaussian_integer(rng, rank), rank)
        control_failures += left != right
    e = EPSILON.real
    big = np.kron(np.kron(np.kron(np.kron(e, e), e), e), np.eye(rank))
    return {
        "rank": rank,
        "real_dimension": int(np.sum(np.linalg.eigvalsh(big) > 0) + np.sum(np.linalg.eigvalsh(big) < 0)),
        "points": POINTS,
        "identity_holds": held,
        "control_points": POINTS,
        "control_failures": control_failures,
    }


def build() -> dict[str, Any]:
    identity, minima = [], []
    for rank in RANKS:
        rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(rank,)))
        identity.append(identity_row(rank, rng))
        minima.append(minimize(rank, rng))
    record: dict[str, Any] = {
        "source": {
            "repository": "openai/math",
            "commit": "231fff3d84657fd4e36282e32c099d048bbe6b68",
            "paper": "Polynomial monopole degrees and infinitely many exotic four-spheres, Theorem 3.1",
            "sha256": "849f57b6c0224f7ef8532260edb41f5473f7e36f34e6e74edcfe1d9b01cadebc",
        },
        "seed": SEED,
        "identity": identity,
        "minima": minima,
    }
    record["verdicts"] = verdicts(record)
    return record


def verdicts(record: dict[str, Any]) -> dict[str, bool]:
    identity, minima = record["identity"], record["minima"]
    third = next(row for row in minima if row["rank"] == 3)
    return {
        "P1_dimension_16r": all(row["real_dimension"] == 16 * row["rank"] for row in identity),
        "P2_identity_at_every_point": all(row["identity_holds"] == row["points"] for row in identity),
        "P3_minimum_reached": all(row["starts_at_predicted"] > 0 for row in minima),
        "P3_nothing_below": all(row["starts_below_predicted"] == 0 for row in minima),
        "P4_density_at_rank_3": third["largest_density_deviation"] is not None
        and third["largest_density_deviation"] <= DENSITY_TOLERANCE,
        "C1_control_fails_off_V": all(row["control_failures"] > 0 for row in identity),
        "C2_normalization": all(row["normalization_error"] <= 1e-12 for row in minima),
    }


def self_test() -> None:
    require(np.array_equal(EPSILON @ EPSILON, -np.eye(2)), "J is not quaternionic")
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(0,)))
    v = gaussian_integer(rng, 2)
    require(np.array_equal(theta(theta(v)), v), "Theta^2 != I")
    left, right = identity_sides(v + theta(v), 2)
    require(left == right, "purity identity fails at a real point for r = 2")
    flipped = v + theta(v)
    flipped[0, 0, 0, 0, 0] += 1
    require(identity_sides(flipped, 2)[0] != identity_sides(flipped, 2)[1], "a perturbed point passes the identity")


def rounded(value: Any) -> Any:
    if isinstance(value, float):
        return float(f"{value:.9g}")
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return value


def dump(record: dict[str, Any]) -> str:
    return json.dumps(rounded(record), indent=1, sort_keys=True) + "\n"


def compare(new: Any, old: Any, path: str = "") -> None:
    if isinstance(new, dict):
        require(isinstance(old, dict) and new.keys() == old.keys(), f"keys differ at {path}")
        for key in new:
            compare(new[key], old[key], f"{path}.{key}")
    elif isinstance(new, list):
        require(isinstance(old, list) and len(new) == len(old), f"length differs at {path}")
        for i, (x, y) in enumerate(zip(new, old, strict=True)):
            compare(x, y, f"{path}[{i}]")
    elif isinstance(new, float) and isinstance(old, (int, float)):
        require(abs(new - old) <= 1e-6 * max(1.0, abs(old)), f"value differs at {path}: {new} vs {old}")
    else:
        require(new == old, f"value differs at {path}: {new!r} vs {old!r}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, nargs="?", const=RECORD, help="recompute and compare")
    mode.add_argument("--self-test", action="store_true", help="involution, one identity point, one perturbed point")
    args = parser.parse_args(argv)
    self_test()
    if args.self_test:
        print("self-test passed")
        return 0
    record = json.loads(dump(build()))
    if args.out:
        args.out.write_text(dump(record), encoding="utf-8")
        print(f"wrote {args.out}")
        return 0
    compare(record, json.loads(args.check.read_text(encoding="utf-8")))
    print(f"{args.check} replays")
    return 0


if __name__ == "__main__":
    sys.exit(main())
