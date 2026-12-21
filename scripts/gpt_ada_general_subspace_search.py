"""Numerical search for norm-multiplicative subspaces of A_n beyond the basis spans.

The search looks for k orthonormal imaginary elements a_1..a_k of A_n whose left multiplications pairwise anticommute,
L(a_i) L(a_j) + L(a_j) L(a_i) = -2 delta_ij I, so that e_0 and the a_i span a (k + 1)-dimensional norm-multiplicative
subspace. It minimizes the defect

    F(A) = mu |A A^T - I|^2 + sum_(i <= j) |L_i L_j + L_j L_i + 2 g_ij I|^2,   L_i = sum_m A_im L(e_m),  g = A A^T,

with L-BFGS-B and an analytic gradient. F = 0 exactly on such a family. A start whose generator count exceeds what
A_n admits settles at F = mu, the cost of one generator collapsing to zero (g_kk = 0 and every term with that generator
vanishes). Start s draws its initial point from numpy's default generator seeded with the entropy list
[seed, dim, k, s], where --seed is a QRNG value taken through qrng_seeds.add_seed_argument. RECORD_SEED is the
value the runs of docs/evidence/gpt-ada-crosswalk/results.md took.

Usage:
    "$PYTHON" scripts/gpt_ada_general_subspace_search.py --dim 64 --k 11 --seed qrng:<draw>#<index> \\
        [--starts 12] [--maxiter 20000] [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TypeAlias

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402
from cd_core import cd_sign  # noqa: E402

Array: TypeAlias = NDArray[np.float64]
# The value the runs of docs/evidence/gpt-ada-crosswalk/results.md took as
# qrng:docs/evidence/anu_qrng/draw-2026-12-16T055945Z.json#732.
RECORD_SEED = 5755


def basis_left_multiplications(dim: int) -> Array:
    """L(e_m) for m = 1..dim-1 as dense matrices: L(e_m) e_q = s(m, q) e_(m^q)."""
    ops = np.zeros((dim - 1, dim, dim))
    for m in range(1, dim):
        for q in range(dim):
            ops[m - 1, m ^ q, q] = cd_sign(dim, m, q)
    return ops


def defect(dim: int, k: int, mu: float = 1.0) -> Callable[[Array], tuple[float, Array]]:
    ops = basis_left_multiplications(dim)
    identity = np.eye(dim)
    n = dim - 1

    def value_and_gradient(flat: Array) -> tuple[float, Array]:
        coeffs = flat.reshape(k, n)
        lefts = np.einsum("km,mpq->kpq", coeffs, ops)
        gram = coeffs @ coeffs.T
        value = mu * float(np.sum((gram - np.eye(k)) ** 2))
        grad = 4 * mu * (gram - np.eye(k)) @ coeffs
        grad_lefts = np.zeros_like(lefts)
        for i in range(k):
            for j in range(i, k):
                g_ij = lefts[i] @ lefts[j] + lefts[j] @ lefts[i] + 2 * gram[i, j] * identity
                value += float(np.sum(g_ij * g_ij))
                trace = float(np.trace(g_ij))
                if i == j:
                    grad_lefts[i] += 4 * (g_ij @ lefts[i].T + lefts[i].T @ g_ij)
                    grad[i] += 8 * trace * coeffs[i]
                else:
                    grad_lefts[i] += 2 * (g_ij @ lefts[j].T + lefts[j].T @ g_ij)
                    grad_lefts[j] += 2 * (g_ij @ lefts[i].T + lefts[i].T @ g_ij)
                    grad[i] += 4 * trace * coeffs[j]
                    grad[j] += 4 * trace * coeffs[i]
        grad += np.einsum("kpq,mpq->km", grad_lefts, ops)
        return value, grad.ravel()

    return value_and_gradient


def gradient_check(dim: int, k: int) -> tuple[float, float]:
    """Central difference against the analytic directional derivative at a fixed point and direction."""
    function = defect(dim, k)
    index = np.arange(1, k * (dim - 1) + 1, dtype=np.float64)
    point = np.sin(index)
    direction = np.cos(3 * index)
    step = 1e-6
    numeric = (function(point + step * direction)[0] - function(point - step * direction)[0]) / (2 * step)
    return numeric, float(function(point)[1] @ direction)


def run_start(item: tuple[int, int, int, int, int]) -> float:
    """Final defect of one start; its generator is seeded by [seed, dim, k, start], so starts share no state."""
    dim, k, maxiter, seed, start = item
    rng = np.random.default_rng([seed, dim, k, start])
    result = minimize(
        defect(dim, k),
        rng.standard_normal(k * (dim - 1)),
        jac=True,
        method="L-BFGS-B",
        options={"maxiter": maxiter, "gtol": 1e-14, "ftol": 1e-30},
    )
    return float(result.fun)


def search(dim: int, k: int, starts: int, maxiter: int, seed: int) -> list[float]:
    items = [(dim, k, maxiter, seed, start) for start in range(starts)]
    return [float(value) for value in parallel.ordered_map(run_start, items)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dim", type=int, required=True)
    parser.add_argument("--k", type=int, required=True)
    parser.add_argument("--starts", type=int, default=12)
    parser.add_argument("--maxiter", type=int, default=20000)
    parser.add_argument("--out", type=Path)
    qrng_seeds.add_seed_argument(parser, "--seed", required=True, help="qrng:<draw>#<index> or repro:<integer>")
    args = parser.parse_args(argv)
    numeric, analytic = gradient_check(16, 3)
    if abs(numeric - analytic) > 1e-6 * max(1.0, abs(analytic)):
        raise AssertionError(f"gradient check {numeric} against {analytic}")
    values = search(args.dim, args.k, args.starts, args.maxiter, args.seed)
    seed_source = qrng_seeds.seed_record(
        "scripts/gpt_ada_general_subspace_search.py", "--seed", f"dim{args.dim}-k{args.k}", args.seed_source
    )
    record = {
        "dim": args.dim,
        "k": args.k,
        "starts": args.starts,
        "seed_source": seed_source,
        "gradient_check": [numeric, analytic],
        "defects": values,
    }
    text = json.dumps(record, indent=1)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
