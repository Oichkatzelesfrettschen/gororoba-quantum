"""Random-element defects of the Cayley-Dickson algebras as exact spectral and census quantities.

For a, b, c independent and uniform on the unit sphere of the 2^n-dimensional
algebra (cd_core.cd_sign), with L_a left multiplication and M_a = L_a^T L_a:

1. Alternativity. The algebra is quadratic, a^2 = 2 Re(a) a - |a|^2, and
   L_conj(a) = L_a^T, so a(ab) - (aa)b = |a|^2 b - conj(a)(ab) = (|a|^2 I - M_a) b.
   The sphere's fourth moment E[a_i a_j a_k a_l] = (d_ij d_kl + d_ik d_jl +
   d_il d_jk) / (D (D + 2)) and tr((L_i^T L_j)^2) = 2 |S+(i, j)| - D give
   E |alt|^2 = 4 S(D) / (D^2 (D + 2)), where S(D) sums |S+(i, j)| over the pairs
   0 < i < j < D of the diagonal sign (L_i L_j)^2. With
   S(D) = (D - 2)(D - 4)(D - 8) / 4 (singular_sector_dynamics.py, item 2):
   E |alt|^2 = (D - 2)(D - 4)(D - 8) / (D^2 (D + 2)).
2. Associator. Each basis associator is 0 or +-2 e_(i^j^k), so
   E |assoc|^2 = 4 N(D) / D^3 with N(D) = (D - 2)(D - 4)(D + 6) / 2 ordered
   non-associating triples (cd_associator_defect_census.py).
3. Norm. |ab|^2 - |a|^2 |b|^2 = b^T (M_a - |a|^2 I) b, so for unit a and
   uniform unit b, E (|ab|^2 - 1)^2 = 2 E |alt|^2 / (D + 2).

The script enumerates S(D) and N(D) from the sign table, compares them with
the closed forms, samples the three defects at D = 2 to 256 and compares the
sample mean squares with the exact values at four standard errors. It also
probes the largest |ab| over unit pairs by alternating singular vectors
(exploratory). Predictions were recorded first in
docs/evidence/cd-random-defect-spectral/PREDICTIONS.md.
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))
from cd_associator_defect_census import sign_array  # noqa: E402

from cd_core import cd_multiply, cd_sign  # noqa: E402

SEED = 20261209
DIMS = (1, 2, 4, 8, 16, 32, 64, 128, 256)
ENUM_MAX_DIM = 256
SAMPLES = {1: 20000, 2: 20000, 4: 20000, 8: 20000, 16: 20000, 32: 20000, 64: 8000, 128: 4000, 256: 2000}
CHUNK = 200
Z_LIMIT = 4.0
TOL = 1e-11
PROBE_STARTS = {16: 64, 32: 64, 64: 256}
PROBE_STEPS = 200
RECORD = ROOT / "docs" / "evidence" / "cd-random-defect-spectral" / "record.json"
# Means the external audit reports as its Run C (filed audit, 2026-12-08); unasserted inputs to the comparison.
AUDIT = {
    "norm_max": {16: 0.44, 32: 0.29, 64: 0.26, 128: 0.13, 256: 0.10},
    "assoc_mean": {8: 1.06, 16: 1.31, 32: 1.37, 64: 1.37, 128: 1.45, 256: 1.42},
    "alt_mean": {16: 0.52, 32: 0.74, 64: 0.87, 128: 0.94, 256: 0.97},
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def closed_alt(dim: int) -> Fraction:
    if dim < 8:
        return Fraction(0)
    return Fraction((dim - 2) * (dim - 4) * (dim - 8), dim * dim * (dim + 2))


def closed_assoc(dim: int) -> Fraction:
    if dim < 8:
        return Fraction(0)
    return Fraction(2 * (dim - 2) * (dim - 4) * (dim + 6), dim**3)


def closed_norm(dim: int) -> Fraction:
    return 2 * closed_alt(dim) / (dim + 2)


def sign_table(dim: int) -> np.ndarray:
    """table[p, q] = cd_sign(dim, p, q), checked entry by entry against cd_core at dim <= 64."""
    idx = np.arange(dim)
    table = sign_array(dim, idx[:, None], idx[None, :]).astype(np.int8)
    if dim <= 64:
        for p in range(dim):
            for q in range(dim):
                require(int(table[p, q]) == cd_sign(dim, p, q), f"sign_array differs from cd_sign at {dim}, {p}, {q}")
    return table


def sector_sum(table: np.ndarray) -> int:
    """S(D): the +1 coordinates of the diagonal sign (L_i L_j)^2, summed over pairs 0 < i < j."""
    dim = table.shape[0]
    k = np.arange(dim)
    total = 0
    for i in range(1, dim):
        for j in range(i + 1, dim):
            m = i ^ j
            s = table[j, k].astype(np.int64) * table[i, j ^ k]
            total += int(np.count_nonzero(s * s[k ^ m] == 1))
    return total


def nonassociating_count(table: np.ndarray) -> int:
    """N(D): ordered basis triples with (e_i e_j) e_k != e_i (e_j e_k)."""
    dim = table.shape[0]
    k = np.arange(dim)
    total = 0
    for i in range(dim):
        j = np.arange(dim)[:, None]
        left = table[i, j].astype(np.int64) * table[i ^ j, k[None, :]]
        right = table[j, k[None, :]].astype(np.int64) * table[i, j ^ k[None, :]]
        total += int(np.count_nonzero(left != right))
    return total


class Product:
    """Batched product (ab)_m = sum_p a_p b_(p^m) cd_sign(p, p^m)."""

    def __init__(self, table: np.ndarray) -> None:
        dim = table.shape[0]
        p = np.arange(dim)[:, None]
        m = np.arange(dim)[None, :]
        self.partner = p ^ m
        self.sign = table[p, self.partner].astype(np.float64)

    def __call__(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        return np.einsum("np,npm,pm->nm", a, b[:, self.partner], self.sign, optimize=True)


def unit_rows(rng: np.random.Generator, count: int, dim: int) -> np.ndarray:
    x = rng.standard_normal((count, dim))
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def conj(a: np.ndarray) -> np.ndarray:
    out = -a
    out[:, 0] = a[:, 0]
    return out


def moments(values: np.ndarray) -> dict[str, float]:
    return {"mean": float(values.mean()), "se": float(values.std(ddof=1) / np.sqrt(values.size))}


def sample_dimension(dim: int, rng: np.random.Generator) -> dict[str, Any]:
    table = sign_table(dim)
    mul = Product(table)
    if dim <= 64:
        probe = unit_rows(rng, 3, dim)
        for row_a in probe:
            for row_b in probe:
                ref = np.array(cd_multiply(dim, row_a.tolist(), row_b.tolist()))
                got = mul(row_a[None, :], row_b[None, :])[0]
                require(float(np.max(np.abs(ref - got))) < TOL, f"batched product differs from cd_multiply at {dim}")
    assoc2, alt2, norm2, assoc1, alt1, normdev = [], [], [], [], [], []
    identity_gap = 0.0
    remaining = SAMPLES[dim]
    while remaining:
        n = min(CHUNK, remaining)
        remaining -= n
        a, b, c = unit_rows(rng, n, dim), unit_rows(rng, n, dim), unit_rows(rng, n, dim)
        ab = mul(a, b)
        assoc = mul(ab, c) - mul(a, mul(b, c))
        alt = mul(a, ab) - mul(mul(a, a), b)
        reduced = b - mul(conj(a), ab)
        identity_gap = max(identity_gap, float(np.max(np.abs(alt - reduced))))
        sq_ab = np.einsum("nm,nm->n", ab, ab)
        assoc_sq = np.einsum("nm,nm->n", assoc, assoc)
        alt_sq = np.einsum("nm,nm->n", alt, alt)
        assoc2.append(assoc_sq)
        alt2.append(alt_sq)
        norm2.append((sq_ab - 1.0) ** 2)
        assoc1.append(np.sqrt(assoc_sq))
        alt1.append(np.sqrt(alt_sq))
        normdev.append(np.abs(np.sqrt(sq_ab) - 1.0))
    require(identity_gap < TOL * dim, f"a(ab) - (aa)b != b - conj(a)(ab) at {dim}: gap {identity_gap}")
    basis = np.eye(dim)
    for a in unit_rows(rng, 4, dim):
        cols = mul(np.repeat(a[None, :], dim, axis=0), basis)
        trace = float(np.einsum("nm,nm->", cols, cols))
        require(abs(trace - dim) < TOL * dim, f"tr M_a = {trace} != {dim}")
    stats: dict[str, Any] = {
        "assoc_sq": moments(np.concatenate(assoc2)),
        "alt_sq": moments(np.concatenate(alt2)),
        "norm_sq": moments(np.concatenate(norm2)),
        "assoc_mean": moments(np.concatenate(assoc1)),
        "alt_mean": moments(np.concatenate(alt1)),
        "norm_dev_max": float(np.concatenate(normdev).max()),
        "identity_gap": identity_gap,
    }
    exact = {"assoc_sq": closed_assoc(dim), "alt_sq": closed_alt(dim), "norm_sq": closed_norm(dim)}
    verdict = {}
    for key, value in exact.items():
        mean, se = stats[key]["mean"], stats[key]["se"]
        if value == 0:
            require(mean < TOL, f"{key} control at {dim}: mean {mean}")
            verdict[key] = {"exact": "0", "z": 0.0}
            continue
        z = (mean - float(value)) / se
        require(abs(z) <= Z_LIMIT, f"{key} at {dim}: mean {mean} exact {float(value)} z {z}")
        verdict[key] = {"exact": str(value), "z": z}
    return {"dim": dim, "samples": SAMPLES[dim], "stats": stats, "verdict": verdict}


def left_matrix(table: np.ndarray, a: np.ndarray) -> np.ndarray:
    """L_a[m, q] = a_(m^q) cd_sign(m^q, q)."""
    dim = table.shape[0]
    m = np.arange(dim)[:, None]
    q = np.arange(dim)[None, :]
    return a[m ^ q] * table[m ^ q, q]


def right_matrix(table: np.ndarray, b: np.ndarray) -> np.ndarray:
    """R_b[m, p] = b_(p^m) cd_sign(p, p^m)."""
    dim = table.shape[0]
    m = np.arange(dim)[:, None]
    p = np.arange(dim)[None, :]
    return b[p ^ m] * table[p, p ^ m]


def top_singular(matrix: np.ndarray) -> tuple[float, np.ndarray]:
    """Largest singular value and its right singular vector, from the eigendecomposition of the Gram matrix.

    Near a maximizer of abs(ab) the top singular value of L_a is highly degenerate, and LAPACK gesdd (the driver of
    np.linalg.svd) stops with "SVD did not converge" on such a 64 x 64 L_a under scipy-openblas 0.3.34 on x86-64
    (measured); the symmetric eigensolver of matrix^T matrix converges on the same input.
    """
    values, vectors = np.linalg.eigh(matrix.T @ matrix)
    return float(np.sqrt(max(float(values[-1]), 0.0))), vectors[:, -1]


def largest_product(dim: int, rng: np.random.Generator) -> dict[str, Any]:
    """Exploratory: alternate top singular vectors of L_a and R_b to climb |ab| over unit pairs."""
    table = sign_table(dim)
    best = 0.0
    for _ in range(PROBE_STARTS[dim]):
        a = unit_rows(rng, 1, dim)[0]
        value = 0.0
        for _ in range(PROBE_STEPS):
            _, b = top_singular(left_matrix(table, a))
            value, a = top_singular(right_matrix(table, b))
        best = max(best, value)
    return {"dim": dim, "starts": PROBE_STARTS[dim], "steps": PROBE_STEPS, "largest_abs_ab": best}


def audit_comparison(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_dim = {row["dim"]: row for row in rows}
    out = []
    for key, table in AUDIT.items():
        for dim, quoted in table.items():
            stats = by_dim[dim]["stats"]
            entry: dict[str, Any] = {"quantity": key, "dim": dim, "audit": quoted}
            if key == "norm_max":
                # Eigenvalues of M_a fill [0, d/8] for d >= 16 (Biss, Christensen, Dugger, Isaksen, arXiv 0905.2987,
                # Corollary 4.8 and Theorem 8.3), so sup | |ab| - 1 | over unit pairs is max(1, sqrt(d/8) - 1).
                entry.update({"replay": stats["norm_dev_max"], "exact_sup": max(1.0, (dim / 8) ** 0.5 - 1.0)})
            else:
                exact = closed_assoc(dim) if key == "assoc_mean" else closed_alt(dim)
                rms = float(exact) ** 0.5
                entry.update(
                    {
                        "replay": stats[key]["mean"],
                        "replay_se": stats[key]["se"],
                        "exact_rms": rms,
                        "audit_above_rms": quoted > rms,
                    }
                )
            out.append(entry)
    return out


def exact_counts() -> list[dict[str, Any]]:
    rows = []
    for dim in DIMS:
        if dim > ENUM_MAX_DIM:
            continue
        table = sign_table(dim)
        s_sum = sector_sum(table) if dim >= 2 else 0
        n_count = nonassociating_count(table)
        s_closed = (dim - 2) * (dim - 4) * (dim - 8) // 4 if dim >= 8 else 0
        n_closed = (dim - 2) * (dim - 4) * (dim + 6) // 2 if dim >= 8 else 0
        require(s_sum == s_closed, f"S({dim}) = {s_sum} != {s_closed}")
        require(n_count == n_closed, f"N({dim}) = {n_count} != {n_closed}")
        rows.append(
            {
                "dim": dim,
                "sector_sum": s_sum,
                "nonassociating_triples": n_count,
                "alt_sq": str(closed_alt(dim)),
                "assoc_sq": str(closed_assoc(dim)),
                "norm_sq": str(closed_norm(dim)),
            }
        )
    return rows


def self_test() -> None:
    table = sign_table(16)
    require(sector_sum(table) == 336 and nonassociating_count(table) == 1848, "sedenion counts")
    bad = table.copy()
    bad[3, 5] = -bad[3, 5]
    require(sector_sum(bad) != 336 or nonassociating_count(bad) != 1848, "a flipped sign entry went undetected")
    require(closed_alt(16) == Fraction(7, 24) and closed_assoc(16) == Fraction(231, 128), "closed forms at 16")
    mul = Product(table)
    e = np.eye(16)
    zero = mul((e[1] + e[10])[None, :], (e[4] - e[15])[None, :])[0]
    flipped = mul((e[1] + e[10])[None, :], (e[4] + e[15])[None, :])[0]
    require(float(np.abs(zero).max()) == 0.0, "(e1 + e10)(e4 - e15) is not zero")
    require(float(np.abs(flipped).max()) > 0.0, "the sign-flipped control is zero")


def build() -> dict[str, Any]:
    rng = np.random.default_rng(SEED)
    rows = [sample_dimension(dim, rng) for dim in DIMS]
    return {
        "schema": "cd-random-defect-spectral/1",
        "seed": SEED,
        "z_limit": Z_LIMIT,
        "exact": exact_counts(),
        "samples": rows,
        "audit_comparison": audit_comparison(rows),
        "exploratory_largest_product": [largest_product(dim, rng) for dim in PROBE_STARTS],
    }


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
    mode.add_argument("--check", type=Path, nargs="?", const=RECORD, help="recompute and compare with a record")
    mode.add_argument("--self-test", action="store_true", help="exact counts, closed forms and a known-bad table")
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
    raise SystemExit(main())
