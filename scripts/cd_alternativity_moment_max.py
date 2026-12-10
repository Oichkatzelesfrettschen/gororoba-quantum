"""Maximum of tr M_a^2 on the unit sphere of the Cayley-Dickson algebras: a local-search test of the zero-divisor bound.

For the 2^n-dimensional algebra A_n (cd_core.cd_sign), L_a is left multiplication by a and M_a = L_a^T L_a. The form
R(a) = tr M_a^2 / |a|^4 is homogeneous of degree zero. A top-dimensional zero divisor gives R = 8 + (4^(n-1) - 16)/3
(BCDI Theorem 8.2): 24 at d = 16, 88 at d = 32 and 344 at d = 64. PREDICTIONS.md beside the record states the
hypothesis that this value is the maximum, the controls and the falsifiers; this script tests them.

1. Local search. L-BFGS on -R with the analytic gradient grad tr M_a^2 = 4 <L_a M_a, L_k>_F from Gaussian starts,
   equal-weight sign vectors on random supports and perturbed two-blades.
2. Second order. The analytic Riemannian Hessian at the best point, B^T (H - 4 f I) B on the tangent space.
3. Exact certificate. The best point, rounded to a rational vector, evaluated in integers: a value above the
   hypothesis bound refutes it, a value at or below it is consistent with it.
4. Exact witnesses (exploratory). R over every vector with entries +-1 on four basis units, in integers, and at
   d = 32 whether the supports that reach 88 are the Theorem 8.2 lifts of the 42 sedenion assessors.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))
from cd_left_gram_spectrum import left_matrix, sign_map_item, table_for  # noqa: E402

import parallel  # noqa: E402

# ANU QRNG value at index 27 of docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json, allocated in
# docs/evidence/qrng_seeds/allocations.json.
SEED = 5887
RECORD = ROOT / "docs" / "evidence" / "cd-alternativity-moment-max" / "record.json"
DIMS = (4, 8, 16, 32, 64)
GAUSSIAN = {4: 16, 8: 16, 16: 256, 32: 1024, 64: 256}
MIXED_PER_SUPPORT = 32
BLADE_SAMPLE = 256
# Every two-blade start through this dimension, a seeded BLADE_SAMPLE above it.
BLADE_ALL_MAX = 32
PERTURB = 1e-3
WITNESS_DIMS = (16, 32)
# --check recomputes the search at or below GATE_DIM, the witnesses at 16 and every certificate in integers.
GATE_DIM = 16
CONTROL_TOL = 1e-9
REACH_TOL = 1e-6
RATIONAL_DENOMINATOR = 10**9
# Certificate fields that follow the last bits of the platform's end point; recheck_certificates() verifies the stored
# ones exactly, and a replay compares the rest.
PLATFORM_KEYS = frozenset({"numerators", "value"})


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def bound(dim: int) -> Fraction:
    """R at a top-dimensional zero divisor (BCDI Theorem 8.2); the Hurwitz value d below 16."""
    if dim <= 8:
        return Fraction(dim)
    n = dim.bit_length() - 1
    return Fraction(8) + Fraction(4 ** (n - 1) - 16, 3)


def zero_divisor_spectrum(dim: int) -> list[float]:
    """Predicted sorted M_a spectrum of a unit top-dimensional zero divisor."""
    n = dim.bit_length() - 1
    values = [0.0] * (dim - 8 - 4 * (n - 3)) + [1.0] * 8
    for k in range(1, n - 2):
        values += [float(2**k)] * 4
    require(len(values) == dim and sum(values) == dim, f"zero-divisor spectrum at {dim}")
    return sorted(values)


@cache
def gather_index(dim: int) -> tuple[np.ndarray, np.ndarray]:
    k = np.arange(dim)[:, None]
    q = np.arange(dim)[None, :]
    return k ^ q, np.broadcast_to(q, (dim, dim))


def value_and_gradient(a: np.ndarray, table: np.ndarray) -> tuple[float, np.ndarray]:
    """R(a) and its gradient. <X, L_k>_F = sum_q X[k ^ q, q] table[k, q], since L_k[m, q] = table[k, q] at m = k ^ q."""
    dim = a.shape[0]
    lm = left_matrix(table, a)
    m = lm.T @ lm
    f = float(np.sum(m * m))
    rows, cols = gather_index(dim)
    grad_f = 4.0 * np.sum((lm @ m)[rows, cols] * table[:dim, :], axis=1)
    norm2 = float(a @ a)
    return f / norm2**2, grad_f / norm2**2 - 4.0 * f * a / norm2**3


def gradient_f(a: np.ndarray, table: np.ndarray) -> np.ndarray:
    """The gradient of tr M_a^2 itself, 4 <L_a M_a, L_k>_F, for the self-test of the Hessian."""
    lm = left_matrix(table, a)
    out: np.ndarray = 4.0 * gather(lm @ (lm.T @ lm), table)
    return out


def search_item(item: tuple[int, np.ndarray]) -> tuple[float, list[float], float]:
    """One L-BFGS run: the end value, the unit end point and, from d = 16, its spectrum distance to the zero-divisor
    spectrum (nan below 16)."""
    dim, start = item
    table = table_for(dim).astype(np.float64)

    def objective(x: np.ndarray) -> tuple[float, np.ndarray]:
        value, grad = value_and_gradient(x, table)
        return -value, -grad

    result = minimize(
        objective, start, jac=True, method="L-BFGS-B", options={"maxiter": 20000, "gtol": 1e-13, "ftol": 1e-16}
    )
    point = result.x / np.linalg.norm(result.x)
    value = -float(result.fun)
    require(math.isfinite(value) and bool(np.all(np.isfinite(point))), f"a nonfinite end point at {dim}")
    distance = spectrum_distance(point.tolist(), table, dim) if dim >= 16 else math.nan
    return value, point.tolist(), distance


def perturbed(rng: np.random.Generator, centre: np.ndarray) -> np.ndarray:
    """A start PERTURB away from centre, so a start on a stationary point leaves it by the seed, not by rounding."""
    out: np.ndarray = centre + PERTURB * rng.standard_normal(centre.shape[0])
    return out


def starts(dim: int) -> dict[str, list[np.ndarray]]:
    root = np.random.SeedSequence(SEED, spawn_key=(dim,))
    gauss_ss, mixed_ss, blade_ss = root.spawn(3)
    rng = np.random.default_rng(gauss_ss)
    out: dict[str, list[np.ndarray]] = {"gaussian": [rng.standard_normal(dim) for _ in range(GAUSSIAN[dim])]}
    rng = np.random.default_rng(mixed_ss)
    mixed = []
    size = 2
    while size <= dim:
        for _ in range(MIXED_PER_SUPPORT):
            v = np.zeros(dim)
            support = rng.choice(dim, size=size, replace=False)
            v[support] = rng.choice((-1.0, 1.0), size=size)
            mixed.append(perturbed(rng, v / math.sqrt(size)))
        size *= 2
    out["mixed"] = mixed
    rng = np.random.default_rng(blade_ss)
    pairs = [(i, j, s) for i in range(1, dim) for j in range(i + 1, dim) for s in (1.0, -1.0)]
    if dim > BLADE_ALL_MAX:
        pairs = [pairs[int(p)] for p in sorted(rng.choice(len(pairs), size=BLADE_SAMPLE, replace=False))]
    blades = []
    for i, j, s in pairs:
        v = np.zeros(dim)
        v[i] = 1.0 / math.sqrt(2)
        v[j] = s / math.sqrt(2)
        blades.append(perturbed(rng, v))
    out["two_blade"] = blades
    return out


def gather(x: np.ndarray, table: np.ndarray) -> np.ndarray:
    """<X, L_k>_F for every k: sum_q X[k ^ q, q] table[k, q]."""
    rows, cols = gather_index(x.shape[0])
    out: np.ndarray = np.sum(x[rows, cols] * table, axis=1)
    return out


def tangent_hessian(point: np.ndarray, table: np.ndarray) -> np.ndarray:
    """Eigenvalues of the Riemannian Hessian of tr M_a^2 on the unit sphere at a unit point: B^T (H - 4 f I) B for an
    orthonormal basis B of the tangent space, with H[k, l] = 4 <L_k M + L (L_k^T L + L^T L_k), L_l>_F analytic."""
    dim = point.shape[0]
    eye = np.eye(dim)
    lm = left_matrix(table, point)
    m = lm.T @ lm
    f = float(np.sum(m * m))
    hessian = np.empty((dim, dim))
    for k in range(dim):
        lk = left_matrix(table, eye[k])
        hessian[k] = 4.0 * gather(lk @ m + lm @ (lk.T @ lm + lm.T @ lk), table)
    hessian = (hessian + hessian.T) / 2
    basis = np.linalg.svd(point[None, :])[2][1:].T
    eigen: np.ndarray = np.linalg.eigvalsh(basis.T @ (hessian - 4.0 * f * eye) @ basis)
    return eigen


def exact_value(numerators: list[int], dim: int) -> Fraction:
    """R of an integer vector, in integers."""
    table = table_for(dim)
    lm = [[numerators[m ^ q] * int(table[m ^ q, q]) for q in range(dim)] for m in range(dim)]
    gram = [[sum(lm[r][p] * lm[r][q] for r in range(dim)) for q in range(dim)] for p in range(dim)]
    norm2 = sum(x * x for x in numerators)
    return Fraction(sum(x * x for row in gram for x in row), norm2 * norm2)


def certificate(point: list[float], dim: int) -> dict[str, Any]:
    """The point rounded to a rational vector and evaluated in integers. The numerators follow the platform's last
    bits, so a replay checks the stored numerators exactly and compares only the verdict and the floats."""
    fractions = [Fraction(x).limit_denominator(RATIONAL_DENOMINATOR) for x in point]
    common = math.lcm(*(f.denominator for f in fractions))
    numerators = [int(f * common) for f in fractions]
    divisor = math.gcd(*numerators)
    numerators = [x // divisor for x in numerators]
    value = exact_value(numerators, dim)
    return {
        "numerators": [str(x) for x in numerators],
        "value": f"{value.numerator}/{value.denominator}",
        "value_float": float(value),
        "above_bound": value > bound(dim),
        "deficit_float": float(bound(dim) - value),
    }


def witness_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    """Counts of R over the eight sign patterns (first sign +1) on one support of four basis units, in integers, and
    the first pattern that reaches the largest value on the support."""
    dim, support = item
    basis = np.stack([left_matrix(table_for(dim).astype(np.int64), np.eye(dim, dtype=np.int64)[i]) for i in support])
    signs = np.array([(1, *rest) for rest in itertools.product((1, -1), repeat=3)], dtype=np.int64)
    lms = np.einsum("st,tmq->smq", signs, basis)
    grams = np.einsum("smp,smq->spq", lms, lms)
    counts: dict[str, int] = {}
    values = [Fraction(int(f), 16) for f in np.sum(grams * grams, axis=(1, 2)).tolist()]
    for value in values:
        counts[str(value)] = counts.get(str(value), 0) + 1
    top = max(range(len(values)), key=lambda i: values[i])
    return {"counts": counts, "top": str(values[top]), "example": [list(support), signs[top].tolist()]}


def lift_supports(dim: int) -> set[tuple[int, ...]]:
    """Supports of the Theorem 8.2 lifts (a, +-i_4 a) of the sedenion assessors a = e_i +- e_j (1 <= i <= 7,
    9 <= j <= 15, j != i + 8): e_8 e_i = +-e_(i+8) and e_8 e_j = +-e_(j-8), placed in the upper half at 16 + index."""
    require(dim == 32, "lift supports are defined at d = 32")
    return {tuple(sorted((i, j, 16 + (j - 8), 16 + (i + 8)))) for i in range(1, 8) for j in range(9, 16) if j != i + 8}


def witnesses(dim: int) -> dict[str, Any]:
    items = [(dim, support) for support in itertools.combinations(range(dim), 4)]
    histogram: dict[str, int] = {}
    example: list[Any] = []
    best = Fraction(-1)
    reaching: set[tuple[int, ...]] = set()
    for (_, support), result in zip(items, parallel.ordered_map(witness_item, items), strict=True):
        for key, count in result["counts"].items():
            histogram[key] = histogram.get(key, 0) + count
        if Fraction(result["top"]) > best:
            best, example = Fraction(result["top"]), result["example"]
        if Fraction(result["top"]) == bound(dim):
            reaching.add(tuple(support))
    top = max(histogram, key=Fraction)
    row: dict[str, Any] = {
        "dim": dim,
        "vectors": 8 * len(items),
        "histogram": dict(sorted(histogram.items(), key=lambda kv: Fraction(kv[0]))),
        "max": top,
        "max_count": histogram[top],
        "reaches_bound": Fraction(top) == bound(dim),
        "supports_reaching_bound": len(reaching),
        "example": example,
    }
    if dim == 32:
        row["supports_are_assessor_lifts"] = reaching == lift_supports(dim)
    return row


def spectrum_distance(point: list[float], table: np.ndarray, dim: int) -> float:
    lm = left_matrix(table, np.array(point))
    spectrum = np.linalg.eigvalsh(lm.T @ lm)
    return float(np.max(np.abs(spectrum - np.array(zero_divisor_spectrum(dim)))))


def search(dim: int) -> dict[str, Any]:
    groups = starts(dim)
    items = [(dim, v) for kind in groups for v in groups[kind]]
    results = parallel.ordered_map(search_item, items)
    target = float(bound(dim))
    table = table_for(dim).astype(np.float64)
    by_kind: dict[str, Any] = {}
    offset = 0
    best_value = -math.inf
    best: list[float] = []
    for kind, vectors in groups.items():
        part = results[offset : offset + len(vectors)]
        offset += len(vectors)
        values = [r[0] for r in part]
        summary: dict[str, Any] = {
            "starts": len(vectors),
            "max_excess": max(v - target for v in values),
            "max_deficit": max(target - v for v in values),
            "reach_bound": sum(abs(v - target) <= REACH_TOL for v in values),
            "above_bound": sum(v > target + CONTROL_TOL for v in values),
        }
        if dim >= 16:
            summary["max_spectrum_distance_at_bound"] = max(
                (dist for v, _, dist in part if abs(v - target) <= REACH_TOL), default=0.0
            )
        by_kind[kind] = summary
        for value, point, _ in part:
            if value > best_value:
                best_value, best = value, point
    require(bool(best), f"no start at {dim}")
    lm = left_matrix(table, np.array(best))
    row: dict[str, Any] = {
        "dim": dim,
        "bound": str(bound(dim)),
        "starts": by_kind,
        "best_gap": target - best_value,
        "best_spectrum": np.linalg.eigvalsh(lm.T @ lm).tolist(),
        "certificate": certificate(best, dim),
    }
    if dim >= 16:
        row["spectrum_distance"] = spectrum_distance(best, table, dim)
        eigen = tangent_hessian(np.array(best), table)
        row["hessian_top"] = float(eigen[-1])
        row["hessian_null"] = int(np.sum(np.abs(eigen) <= 1e-6 * target))
        row["hessian_bottom"] = float(eigen[0])
        row["hessian_top_nonnull"] = float(np.max(eigen[eigen < -1e-6 * target]))
    return row


def finite(*values: Any) -> bool:
    return all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in values)


def stored_distance(row: dict[str, Any]) -> float:
    """The spectrum distance recomputed from the stored best spectrum."""
    spectrum = sorted(row["best_spectrum"])
    target = zero_divisor_spectrum(row["dim"])
    if len(spectrum) != len(target) or not finite(*spectrum):
        return math.inf
    return float(max(abs(x - y) for x, y in zip(spectrum, target, strict=True)))


def bounded(row: dict[str, Any]) -> bool:
    """No start above the bound: every kind has starts, a finite excess at most CONTROL_TOL and no count above, and
    the integer certificate is not above."""
    kinds = row["starts"].values()
    return (
        row["bound"] == str(bound(row["dim"]))
        and bool(kinds)
        and all(part["starts"] > 0 and finite(part["max_excess"]) for part in kinds)
        and all(part["max_excess"] <= CONTROL_TOL and part["above_bound"] == 0 for part in kinds)
        and row["certificate"]["above_bound"] is False
    )


def reached(row: dict[str, Any]) -> bool:
    """A start ends at the bound with the zero-divisor spectrum; the stored distance must agree with the stored
    spectrum, and some kind must count a start at the bound."""
    return (
        finite(row["best_gap"], row["spectrum_distance"])
        and -CONTROL_TOL <= row["best_gap"] <= REACH_TOL
        and row["spectrum_distance"] <= REACH_TOL
        and stored_distance(row) <= REACH_TOL
        and sum(part["reach_bound"] for part in row["starts"].values()) >= 1
    )


def verdicts(record: dict[str, Any]) -> dict[str, Any]:
    rows = {row["dim"]: row for row in record["search"]}
    out: dict[str, Any] = {}
    out["C1"] = all(
        bounded(rows[d])
        and all(finite(p["max_deficit"]) and p["max_deficit"] <= CONTROL_TOL for p in rows[d]["starts"].values())
        for d in (4, 8)
    )
    out["C2"] = bounded(rows[16]) and finite(rows[16]["best_gap"]) and abs(rows[16]["best_gap"]) <= 1e-7
    out["P1"] = bounded(rows[32])
    out["P2"] = reached(rows[32])
    out["P3_bound"] = bounded(rows[64])
    out["P3_reach"] = reached(rows[64])
    out["P4"] = all(
        finite(rows[d]["hessian_top"], rows[d]["hessian_bottom"])
        and rows[d]["hessian_bottom"] <= rows[d]["hessian_top"] <= 1e-6 * float(bound(d))
        for d in (16, 32, 64)
    )
    out["witness_reaches_bound"] = {str(w["dim"]): w["reaches_bound"] for w in record["witnesses"]}
    out["witness_supports_are_lifts"] = {
        str(w["dim"]): w["supports_are_assessor_lifts"]
        for w in record["witnesses"]
        if "supports_are_assessor_lifts" in w
    }
    return out


def build(full: bool = True) -> dict[str, Any]:
    dims = DIMS if full else tuple(d for d in DIMS if d <= GATE_DIM)
    wdims = WITNESS_DIMS if full else tuple(d for d in WITNESS_DIMS if d <= GATE_DIM)
    record: dict[str, Any] = {
        "schema": "cd-alternativity-moment-max/1",
        "seed": SEED,
        "sign_map": [sign_map_item(d) for d in dims],
        "search": [search(d) for d in dims],
        "witnesses": [witnesses(d) for d in wdims],
    }
    if full:
        record["verdicts"] = verdicts(record)
    return record


def gate_view(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": record["schema"],
        "seed": record["seed"],
        "sign_map": [r for r in record["sign_map"] if r["dim"] <= GATE_DIM],
        "search": [r for r in record["search"] if r["dim"] <= GATE_DIM],
        "witnesses": [w for w in record["witnesses"] if w["dim"] <= GATE_DIM],
    }


def recheck_certificates(record: dict[str, Any]) -> None:
    """Each stored certificate: its value from its numerators in integers, its verdict, and its tie to the search,
    through R at the rounded point against the best end value and its spectrum against the stored best spectrum."""
    for row in record["search"]:
        dim = row["dim"]
        cert = row["certificate"]
        numerators = [int(x) for x in cert["numerators"]]
        value = exact_value(numerators, dim)
        require(f"{value.numerator}/{value.denominator}" == cert["value"], f"certificate value at {dim}")
        require((value > bound(dim)) == cert["above_bound"], f"certificate verdict at {dim}")
        best = float(bound(dim)) - row["best_gap"]
        require(abs(float(value) - best) <= 1e-6 * max(1.0, best), f"certificate far from the best end at {dim}")
        largest = max(abs(x) for x in numerators)
        point = np.array([float(Fraction(x, largest)) for x in numerators])
        point /= np.linalg.norm(point)
        lm = left_matrix(table_for(dim).astype(np.float64), point)
        spectrum = np.linalg.eigvalsh(lm.T @ lm)
        require(
            float(np.max(np.abs(spectrum - np.array(row["best_spectrum"])))) <= 1e-6,
            f"certificate spectrum differs from the best spectrum at {dim}",
        )


def self_test() -> None:
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(999,)))
    table = table_for(16).astype(np.float64)
    a = rng.standard_normal(16)
    value, grad = value_and_gradient(a, table)
    for j in range(16):
        step = np.zeros(16)
        step[j] = 1e-6
        numeric = (value_and_gradient(a + step, table)[0] - value_and_gradient(a - step, table)[0]) / 2e-6
        require(abs(numeric - grad[j]) <= 1e-5 * max(1.0, abs(grad[j])), f"gradient component {j}")
    unit = a / np.linalg.norm(a)
    analytic = tangent_hessian(unit, table)
    basis = np.linalg.svd(unit[None, :])[2][1:].T
    columns = []
    for j in range(16):
        step = np.zeros(16)
        step[j] = 1e-4
        columns.append((gradient_f(unit + step, table) - gradient_f(unit - step, table)) / 2e-4)
    numeric_h = np.array(columns)
    f_unit = float(value_and_gradient(unit, table)[0])
    numeric_eigen = np.linalg.eigvalsh(basis.T @ ((numeric_h + numeric_h.T) / 2 - 4 * f_unit * np.eye(16)) @ basis)
    scale = max(1.0, float(np.max(np.abs(analytic))))
    require(float(np.max(np.abs(numeric_eigen - analytic))) <= 1e-4 * scale, "tangent Hessian against differences")
    require(
        abs(value_and_gradient(rng.standard_normal(8), table_for(8).astype(np.float64))[0] - 8) < 1e-12,
        "Hurwitz value at 8",
    )
    blade = [0] * 16
    blade[1], blade[10] = 1, 1
    require(exact_value(blade, 16) == 24, "the sedenion zero divisor e_1 + e_10 reaches 24")
    bad = table_for(8).astype(np.float64).copy()
    bad[3, 5] = -bad[3, 5]
    require(abs(value_and_gradient(np.ones(8), bad)[0] - 8) > 1e-6, "a flipped sign at 8 went undetected")
    require(bound(16) == 24 and bound(32) == 88 and bound(64) == 344, "zero-divisor values")
    require(sum(x * x for x in zero_divisor_spectrum(32)) == 88, "zero-divisor spectrum at 32")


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
            if path.endswith(".certificate") and key in PLATFORM_KEYS:
                continue
            compare(new[key], old[key], f"{path}.{key}")
    elif isinstance(new, list):
        require(isinstance(old, list) and len(new) == len(old), f"length differs at {path}")
        for i, (x, y) in enumerate(zip(new, old, strict=True)):
            compare(x, y, f"{path}[{i}]")
    elif isinstance(new, bool) or isinstance(old, bool):
        require(type(new) is type(old) and new == old, f"value differs at {path}: {new!r} vs {old!r}")
    elif isinstance(new, float) and isinstance(old, (int, float)):
        require(abs(new - old) <= 1e-6 * max(1.0, abs(old)), f"value differs at {path}: {new} vs {old}")
    else:
        require(new == old, f"value differs at {path}: {new!r} vs {old!r}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, nargs="?", const=RECORD, help="recompute the gate parts and compare")
    mode.add_argument("--replay-full", type=Path, nargs="?", const=RECORD, help="recompute everything and compare")
    mode.add_argument(
        "--self-test", action="store_true", help="gradient, Hurwitz value, a known zero divisor, a bad table"
    )
    args = parser.parse_args(argv)
    self_test()
    if args.self_test:
        print("self-test passed")
        return 0
    if args.check:
        stored = json.loads(args.check.read_text(encoding="utf-8"))
        require(verdicts(stored) == stored["verdicts"], "the stored verdicts differ from the stored values")
        recheck_certificates(stored)
        compare(json.loads(dump(build(full=False))), gate_view(stored))
        print(f"{args.check} replays at or below the gate dimension")
        return 0
    record = json.loads(dump(build()))
    if args.out:
        args.out.write_text(dump(record), encoding="utf-8")
        print(f"wrote {args.out}")
        return 0
    stored = json.loads(args.replay_full.read_text(encoding="utf-8"))
    require(verdicts(stored) == stored["verdicts"], "the stored verdicts differ from the stored values")
    recheck_certificates(stored)
    compare(record, stored)
    print(f"{args.replay_full} replays in full")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
