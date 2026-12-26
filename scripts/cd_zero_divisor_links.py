"""The cofactor polynomial F_n of the Cayley-Dickson algebras A_4 to A_8, modulo the prime 2147483629.

y = (p, q) in A_n with p, q pure is a zero divisor exactly when F_n(p + i q) = 0, F_n the common factor of the signed
maximal Pfaffians of the skew matrix C_z of z -> Im(z x) on the imaginary part of A_(n-1) over C. For n = 4 to 8 the
record checks, at points drawn with a seed per level:

- C_z is skew, C_z z = 0, and the signed Pfaffians are F_n(z) z_j with one F_n, homogeneous of degree 2^(n-2) - 2;
- for n <= 6, det L_y = (F_n(z) F_n(conj z) N(y)^2)^2;
- F_n(t w, mu, w' / t) = F_n(w, mu, w') in the coordinates w = a + i b, w' = a - i b of z = (a, mu, b);
- for n >= 5, F_n(w, 0, w0') = 0 at four random w once F_(n-1)(w0') = 0, and not at a random w0' (the control);
- whether z.z divides F_n, by the value at a random zero of z.z;
- the degrees of the factors of F_n restricted to a random plane, each with a smooth point found or not.

Usage:
    "$PYTHON" scripts/cd_zero_divisor_links.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from flint import Ordering, nmod, nmod_mat, nmod_mpoly_ctx, nmod_poly

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / "scripts", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(folder))
from cd_null_operand_kernels import require, sign_table  # noqa: E402

from parallel import ordered_map  # noqa: E402

SCHEMA = "cd-zero-divisor-links-v1"
P = 2147483629
LEVELS = (4, 5, 6, 7, 8)
# ANU QRNG draw docs/evidence/anu_qrng/draw-2026-12-25T194849Z.json: indices 0 to 4 for the points of each
# level and 5 to 9 for its plane, in the order of LEVELS.
LEVEL_SEEDS = (33268, 4214, 47489, 58756, 43103)
PLANE_SEEDS = (5659, 4905, 47368, 35515, 18399)
ROOT_I = next(pow(g, (P - 1) // 4, P) for g in range(2, 50) if pow(g, (P - 1) // 2, P) == P - 1)
HALF = (P + 1) // 2
Array = np.ndarray[Any, np.dtype[np.int64]]


def inverse(a: Array) -> Array:
    result, base, e = np.ones_like(a), a.copy(), P - 2
    while e:
        if e & 1:
            result = result * base % P
        base = base * base % P
        e >>= 1
    return result


def c_matrix(n: int, z: Array) -> Array:
    """The batch of matrices C_z, z of shape (B, m) on the imaginary units of A_(n-1)."""
    size = 1 << (n - 1)
    signs = np.array(sign_table(n - 1), dtype=np.int64)
    m = np.zeros((z.shape[0], size, size), dtype=np.int64)
    columns = np.arange(size)
    for i in range(1, size):
        m[:, i ^ columns, columns] = (z[:, i - 1 : i] * signs[i][None, :]) % P
    return m[:, 1:, 1:]


def pfaffian(m: Array) -> Array:
    """Pfaffians of a batch of skew matrices of even size, by elimination with a pivot per item."""
    m = m.copy()
    count, size, _ = m.shape
    out = np.ones(count, dtype=np.int64)
    rows = np.arange(count)
    for s in range(0, size, 2):
        pivot = np.argmax(m[:, s, s + 1 :] != 0, axis=1) + s + 1
        dead = m[rows, s, pivot] == 0
        moved = pivot != s + 1
        if moved.any():
            idx, piv = rows[moved], pivot[moved]
            for axis in (1, 2):
                index = (idx, s + 1) if axis == 1 else (idx, slice(None), s + 1)
                other = (idx, piv) if axis == 1 else (idx, slice(None), piv)
                saved = m[index].copy()
                m[index] = m[other]
                m[other] = saved
            out[moved] = (P - out[moved]) % P
        a = m[:, s, s + 1]
        out = out * a % P
        out[dead] = 0
        if s + 2 < size:
            ia = inverse(np.where(a == 0, 1, a))
            u = m[:, s, s + 2 :] * ia[:, None] % P
            v = m[:, s + 1, s + 2 :]
            m[:, s + 2 :, s + 2 :] = (
                m[:, s + 2 :, s + 2 :] + v[:, :, None] * u[:, None, :] - u[:, :, None] * v[:, None, :]
            ) % P
    return out


def cofactor(n: int, z: Array, j: int = 0) -> Array:
    """F_n(z) from the Pfaffian of C_z without row and column j, for z with z_j != 0."""
    require(bool((z[:, j] != 0).all()), "a coordinate used as divisor is 0")
    m = c_matrix(n, z)
    keep = [i for i in range(m.shape[1]) if i != j]
    value = pfaffian(m[:, keep][:, :, keep])
    return value * (1 if j % 2 == 0 else P - 1) % P * inverse(z[:, j]) % P


def split(n: int, z: Array) -> tuple[Array, Array, Array]:
    k = (1 << (n - 2)) - 1
    a, mu, b = z[:, :k], z[:, k : k + 1], z[:, k + 1 :]
    return (a + ROOT_I * b) % P, mu, (a - ROOT_I * b) % P


def join(w: Array, mu: Array, w2: Array) -> Array:
    a = (w + w2) * HALF % P
    b = (w - w2) % P * HALF % P * pow(ROOT_I, P - 2, P) % P
    return np.concatenate([a, mu, b], axis=1)


def null_vector(rng: np.random.Generator, m: int) -> Array:
    while True:
        z = rng.integers(1, P, (1, m))
        c = -sum(int(x) ** 2 for x in z[0, :-1]) % P
        if c and pow(c, (P - 1) // 2, P) == 1:
            z[0, -1] = int(nmod(c, P).sqrt())
            return z


def zero_of(n: int, rng: np.random.Generator) -> Array:
    """A zero of F_n with nonzero coordinates, on a random line."""
    d, m = (1 << (n - 2)) - 2, (1 << (n - 1)) - 1
    nodes = np.arange(1, d + 2)
    vandermonde = nmod_mat(d + 1, d + 1, [pow(int(x), e, P) for x in nodes for e in range(d + 1)], P).inv()
    for _ in range(60):
        a, b = rng.integers(1, P, (1, m)), rng.integers(1, P, (1, m))
        values = cofactor(n, (a + b * nodes[:, None]) % P)
        coeffs = vandermonde * nmod_mat(d + 1, 1, [int(v) for v in values], P)
        for factor, _ in nmod_poly([int(coeffs[e, 0]) for e in range(d + 1)], P).factor()[1]:
            if factor.degree() == 1:
                z = (a + b * int(-factor[0] / factor[1])) % P
                if (z != 0).all():
                    return z
    raise AssertionError("no zero found")


CHUNK = 256


def plane(n: int) -> tuple[Array, Array, Array]:
    """The random plane a x + b y + c of level n, from its own seed."""
    m = (1 << (n - 1)) - 1
    rng = np.random.default_rng(PLANE_SEEDS[LEVELS.index(n)])
    a, b, c = (rng.integers(1, P, (1, m)) for _ in range(3))
    return a, b, c


def grid(n: int) -> tuple[Array, Array]:
    nodes = np.arange(1, (1 << (n - 2)))
    xs, ys = (t.ravel() for t in np.meshgrid(nodes, nodes, indexing="ij"))
    return xs, ys


def plane_chunk(item: tuple[int, int]) -> list[int]:
    """F_n at the grid points start .. start + CHUNK - 1 of the plane of level n."""
    n, start = item
    a, b, c = plane(n)
    xs, ys = grid(n)
    x, y = xs[start : start + CHUNK, None], ys[start : start + CHUNK, None]
    return [int(v) for v in cofactor(n, (a * x + b * y + c) % P)]


def factors(item: tuple[int, list[int]]) -> list[list[Any]]:
    """Degree, multiplicity and a found smooth point of each factor of F_n on its plane, from its values."""
    n, values = item
    d = (1 << (n - 2)) - 2
    nodes = np.arange(1, d + 2)
    inv = nmod_mat(d + 1, d + 1, [pow(int(x), e, P) for x in nodes for e in range(d + 1)], P).inv()
    coeffs = inv * nmod_mat(d + 1, d + 1, values, P) * inv.transpose()
    ctx = nmod_mpoly_ctx.get(("x", "y"), modulus=P, ordering=Ordering.lex)
    poly = ctx.from_dict({(i, j): int(coeffs[i, j]) for i in range(d + 1) for j in range(d + 1) if int(coeffs[i, j])})
    found = []
    for factor, multiplicity in poly.factor()[1]:
        dx, dy, smooth = factor.derivative(0), factor.derivative(1), False
        for x0 in range(1, 60):
            line = factor.compose(ctx.from_dict({(0, 0): x0}), ctx.gen(1))
            for root, _ in line.factor()[1]:
                if root.total_degree() == 1:
                    terms = root.to_dict()
                    y0 = int(-nmod(int(terms.get((0, 0), 0)), P) / nmod(int(terms[(0, 1)]), P))
                    smooth = smooth or bool(int(dx(x0, y0)) or int(dy(x0, y0)))
            if smooth:
                break
        found.append([int(factor.total_degree()), int(multiplicity), smooth])
    return sorted(found)


def plane_factors(levels: list[int]) -> list[list[list[Any]]]:
    items = [(n, s) for n in levels for s in range(0, len(grid(n)[0]), CHUNK)]
    values = ordered_map(plane_chunk, items, min_items=2)
    per_level = [(n, [v for (m, _), chunk in zip(items, values, strict=True) if m == n for v in chunk]) for n in levels]
    return ordered_map(factors, per_level, min_items=2)


def determinant_holds(n: int, rng: np.random.Generator) -> bool:
    m, size = (1 << (n - 1)) - 1, 1 << n
    a, b = rng.integers(1, P, (1, m)), rng.integers(1, P, (1, m))
    y = [0] * size
    y[1 : size // 2], y[size // 2 + 1 :] = [int(t) for t in a[0]], [int(t) for t in b[0]]
    signs = sign_table(n)
    rows = [[0] * size for _ in range(size)]
    for i in range(size):
        for j in range(size):
            rows[i ^ j][j] = int(signs[i][j]) * y[i] % P
    det = int(nmod_mat(size, size, sum(rows, []), P).det())
    norm = sum(t * t for t in y) % P
    value = int(cofactor(n, (a + ROOT_I * b) % P)[0]) * int(cofactor(n, (a - ROOT_I * b) % P)[0]) % P * norm * norm % P
    return det == value * value % P


def level(n: int) -> dict[str, Any]:
    rng = np.random.default_rng(LEVEL_SEEDS[LEVELS.index(n)])
    m = (1 << (n - 1)) - 1
    z = rng.integers(1, P, (4, m))
    c = c_matrix(n, z)
    f = cofactor(n, z)
    columns = range(m) if n < 7 else (1, 2, 5, m - 1)
    w, mu, w2 = split(n, z)
    row: dict[str, Any] = {
        "n": n,
        "skew": bool(((c + c.transpose(0, 2, 1)) % P == 0).all()),
        "kernel": all(sum(int(c[0, i, j]) * int(z[0, j]) for j in range(m)) % P == 0 for i in range(m)),
        "pfaffians": all(bool((cofactor(n, z, j) == f).all()) for j in columns),
        "degree": (1 << (n - 2)) - 2,
        "homogeneous": bool((cofactor(n, 3 * z % P) == f * pow(3, (1 << (n - 2)) - 2, P) % P).all()),
        "circle": bool((cofactor(n, join(5 * w % P, mu, w2 * pow(5, P - 2, P) % P)) == f).all()),
        "determinant": determinant_holds(n, rng) if n <= 6 else None,
    }
    if n >= 5:
        k = (1 << (n - 2)) - 1
        zero = zero_of(n - 1, rng)
        free, other = rng.integers(1, P, (4, k)), np.repeat(rng.integers(1, P, (1, k)), 4, axis=0)
        nought = np.zeros((4, 1), dtype=np.int64)
        row["plane"] = bool((cofactor(n, join(free, nought, np.repeat(zero, 4, axis=0))) == 0).all())
        row["plane_control_vanishes"] = bool((cofactor(n, join(free, nought, other)) == 0).any())
    row["norm_divides"] = int(cofactor(n, null_vector(rng, m))[0]) == 0
    return row


def record() -> dict[str, Any]:
    rows = ordered_map(level, list(LEVELS), min_items=2)
    for row, found in zip(rows, plane_factors(list(LEVELS)), strict=True):
        row["factors"] = found
    return {"schema": SCHEMA, "prime": P, "levels": rows}


EXPECTED_FACTORS = {
    4: [[2, 1, True]],
    5: [[2, 1, True], [4, 1, True]],
    6: [[14, 1, True]],
    7: [[30, 1, True]],
    8: [[62, 1, True]],
}


def verify(data: dict[str, Any]) -> None:
    require(data["schema"] == SCHEMA and data["prime"] == P, "schema")
    require([row["n"] for row in data["levels"]] == list(LEVELS), "levels")
    for row in data["levels"]:
        n = row["n"]
        for key in ("skew", "pfaffians", "homogeneous", "circle"):
            require(row[key] is True, f"{key} at {n}")
        require(row["kernel"] is True, f"kernel at {n}")
        require(row["determinant"] is (True if n <= 6 else None), f"determinant at {n}")
        require(row["degree"] == (1 << (n - 2)) - 2, f"degree at {n}")
        if n >= 5:
            require(row["plane"] is True and row["plane_control_vanishes"] is False, f"plane at {n}")
        require(row["norm_divides"] is (n <= 5), f"z.z divides F_n at {n}")
        require(row["factors"] == EXPECTED_FACTORS[n], f"factors at {n}")


def self_test() -> None:
    z = np.array([[1, 0, 0, 0, 0, 0, 0]], dtype=np.int64)
    require(int(cofactor(4, z)[0]) == 1, "F_4(e_1) = e_1.e_1")
    require(plane_factors([4]) == [EXPECTED_FACTORS[4]], "level 4")
    require(int(pfaffian(np.array([[[0, 2], [P - 2, 0]]], dtype=np.int64))[0]) == 2, "Pfaffian of a 2 x 2 block")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        print("self-test: pass")
        return 0
    data = record()
    verify(data)
    text = json.dumps(data, indent=1) + "\n"
    if args.out:
        args.out.write_text(text)
    if args.check:
        require(args.check.read_text() == text, f"{args.check} differs from the replay")
    print("record: pass")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
