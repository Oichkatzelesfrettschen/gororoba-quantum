"""The type rule of the A_5 compression pencils in the normal form of Biss, Dugger and Isaksen, uniformly in alpha.

Claim. Write t = e_4 and k = e_3 in A_3, alpha = a0 + a1 i + a2 j + a3 k in H and y(alpha) = (t, kt, alpha t,
(alpha k) t) in A_5, the normal form a = (t, kt), b = (alpha t, (alpha k) t) of the proof of Theorem 14.6 of Biss,
Dugger and Isaksen (arXiv:math/0511691). (1) Over Q[a0, a1, a2, a3] the syzygy module of L_y has 8 generators F of
rank 8 at a rational point, L_y F = 0, L_y J_k F = 0 and F^T L_w J_k F + (J_k F)^T L_w F = 0 for every imaginary
unit w of A_5, where J_k is +L_k on the H part of each octonion slot and -L_k on its complement; with the mutant
+L_k on the complement the last identity fails. (2) The commutant of the pencil, written as the syzygies Z of the
polynomial system N_w P Z = Z P N_w with N_w = F^T L_w F and P the adjugate of F^T F, has 2 generators of rank 2 over
Q[a0, a1, a2, a3] and 4 generators of rank 4 over Q[a0, a3] on the plane alpha = a0 + a3 k. (3) The common kernel
ker L_a n ker L_b, as syzygies of the stacked halves, has rank 2 generically and rank 4 on that plane, and a1 a2 = k,
b1 b2 = |alpha|^2 k, b1 and b2 are orthogonal imaginary octonions of equal norm. (4) At nine rational alpha the exact
kernel, dim A, commutant and the J_k identities agree with (1) to (3); alpha = i (alpha^2 = -1) is the control with
kernel 12.

Arithmetic. Singular 4 over Q (syz in dp) for the polynomial statements, python-flint fmpz_mat and fmpq_mat at the
rational points, sympy polynomial expansion for the octonion products. No random draw enters. The argument that carries
(1) and (2) from polynomial identities to every alpha with alpha^2 != -1 is in docs/evidence/a5-nullity-transitions/
README.md (statement 24).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import sympy as sp
from flint import fmpq, fmpq_mat, fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "a5-exceptional-fibers" / "hardware-orbits"))

import a5_pencil_certificates as certificates  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

A = sp.symbols("a0:4")
TABLE32 = certificates.sign_table(32)
TABLE16 = certificates.sign_table(16)
POINTS: dict[str, tuple[int, int, int, int]] = {
    "1+2i+3j+5k": (1, 2, 3, 5),
    "2-i+j+3k": (2, -1, 1, 3),
    "i+k": (0, 1, 0, 1),
    "2+3k": (2, 0, 0, 3),
    "1": (1, 0, 0, 0),
    "2k": (0, 0, 0, 2),
    "3-k": (3, 0, 0, -1),
    "0": (0, 0, 0, 0),
    "i": (0, 1, 0, 0),
}
"""Rational alpha: four off the plane <1, k> (i is the alpha^2 = -1 control), five on it."""
PLANE = ("2+3k", "1", "2k", "3-k", "0")
ZERO_FIRST_HALF = "(0, a)"
"""The point (0, a) with a = (t, kt): the other zero-half case; alpha = 0 is the point (a, 0)."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"requirement failed: {message}")


def unit8(index: int) -> list[int]:
    return [int(i == index) for i in range(8)]


def octonion(x: list[Any], y: list[Any]) -> list[Any]:
    out: list[Any] = [0] * 8
    for i in range(8):
        for j in range(8):
            if x[i] != 0 and y[j] != 0:
                product = cd_core.cd_multiply_exact(8, unit8(i), unit8(j))
                for r in range(8):
                    if product[r]:
                        out[r] += int(product[r]) * x[i] * y[j]
    return [sp.expand(v) for v in out]


def point_y(alpha: list[Any]) -> list[Any]:
    t, k = unit8(4), unit8(3)
    return [*t, *octonion(k, t), *octonion(alpha, t), *octonion(octonion(alpha, k), t)]


def operator(function: Any) -> np.ndarray:
    return np.array([[int(function(unit8(c))[r]) for c in range(8)] for r in range(8)], dtype=np.int64)


def j_operator(perp_sign: int) -> np.ndarray:
    """J_k: +L_k on the H part of each octonion slot and perp_sign * L_k on its complement."""
    lk = operator(lambda x: octonion(unit8(3), x))
    h = np.diag([1, 1, 1, 1, 0, 0, 0, 0]).astype(np.int64)
    return np.kron(np.eye(4, dtype=np.int64), lk @ h + perp_sign * lk @ (np.eye(8, dtype=np.int64) - h))


def left_symbolic(vector: list[Any], size: int) -> list[list[Any]]:
    table = TABLE32 if size == 32 else TABLE16
    matrix: list[list[Any]] = [[0] * size for _ in range(size)]
    for w, value in enumerate(vector):
        if value != 0:
            for column in range(size):
                matrix[w ^ column][column] = sp.expand(matrix[w ^ column][column] + value * table[w][column])
    return matrix


def text(value: Any) -> str:
    return str(value).replace("**", "^")


def matrix_line(name: str, rows: list[list[Any]]) -> str:
    return f"matrix {name}[{len(rows)}][{len(rows[0])}] = " + ",".join(text(v) for row in rows for v in row) + ";"


def substitution(name: str, point: tuple[int, ...], variables: tuple[str, ...]) -> str:
    expression = name
    for variable, value in zip(variables, point, strict=True):
        expression = f"subst({expression}, {variable}, {value})"
    return expression


def run_singular(script: str) -> dict[str, int]:
    with tempfile.NamedTemporaryFile("w", suffix=".sing", delete=False) as handle:
        handle.write(script + "\nquit;\n")
        path = handle.name
    try:
        completed = subprocess.run(
            ["Singular", "-q", path], stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True
        )
    finally:
        Path(path).unlink()
    values = {}
    for line in completed.stdout.splitlines():
        if line.startswith("out "):
            _, key, value = line.split()
            values[key] = int(value)
    return values


SETUPS: dict[str, tuple[tuple[str, ...], tuple[tuple[int, ...], ...]]] = {
    "generic": (("a0", "a1", "a2", "a3"), ((1, 2, 3, 5), (2, -1, 1, 3))),
    "plane": (("a0", "a3"), ((2, 3), (1, 0))),
}


def ring_lines(setup: str) -> tuple[list[str], list[Any], tuple[str, ...], tuple[tuple[int, ...], ...]]:
    variables, points = SETUPS[setup]
    alpha: list[Any] = [A[0], A[1], A[2], A[3], 0, 0, 0, 0] if setup == "generic" else [A[0], 0, 0, A[3], 0, 0, 0, 0]
    lines = [f"ring R = 0, ({','.join(variables)}), dp;", 'LIB "linalg.lib";', 'LIB "matrix.lib";']
    return lines, alpha, variables, points


def kernel_item(job: tuple[str, int]) -> dict[str, Any]:
    """Syzygy frame of L_y and the J_k identities; job = (setup, sign of J_k on the H^perp part)."""
    setup, perp_sign = job
    lines, alpha, variables, points = ring_lines(setup)
    j = j_operator(perp_sign)
    lines += [
        matrix_line("L", left_symbolic(point_y(alpha), 32)),
        matrix_line("J", j.tolist()),
        "module Sy = syz(L); matrix F = Sy; matrix JF = J*F;",
        'print("out generators " + string(ncols(F)));',
        f'print("out rank_at_point " + string(rank({substitution("F", points[0], variables)})));',
        'print("out ly_f_nonzero " + string(size(ideal(L*F))));',
        'print("out ly_jf_nonzero " + string(size(ideal(L*JF))));',
        "int failures = 0; matrix Lw[32][32]; matrix E;",
    ]
    for w in range(1, 32):
        lines.append(
            matrix_line("Lw", certificates.left(32, TABLE32, {w: 1}).tolist()).replace("matrix Lw[32][32]", "Lw")
        )
        lines.append("E = transpose(F)*Lw*JF + transpose(JF)*Lw*F; if (size(ideal(E)) != 0) { failures++; }")
    lines.append('print("out units_failing " + string(failures));')
    return {"setup": setup, "perp_sign": perp_sign, **run_singular("\n".join(lines))}


def commutant_item(setup: str) -> dict[str, Any]:
    """Syzygies Z of N_w P Z = Z P N_w over the polynomial ring, P the adjugate of the Gram matrix of the frame."""
    lines, alpha, variables, points = ring_lines(setup)
    lines += [
        matrix_line("L", left_symbolic(point_y(alpha), 32)),
        "module Sy = syz(L); matrix F = Sy; matrix G = transpose(F)*F;",
        'print("out gram_det_zero " + string(det(G) == 0));',
        "matrix P = adjoint(G); matrix I8 = unitmat(8); matrix Lw[32][32]; matrix N; matrix S; matrix B;",
    ]
    for w in range(1, 32):
        lines.append(
            matrix_line("Lw", certificates.left(32, TABLE32, {w: 1}).tolist()).replace("matrix Lw[32][32]", "Lw")
        )
        lines.append("N = transpose(F)*Lw*F; B = tensor(I8, N*P) - tensor(transpose(P*N), I8);")
        lines.append("S = B;" if w == 1 else "S = transpose(concat(transpose(S), transpose(B)));")
    lines += [
        "module Z = syz(S); matrix ZM = Z;",
        'print("out system_times_syzygies_nonzero " + string(size(ideal(S*ZM))));',
        'print("out generators " + string(ncols(ZM)));',
        *[
            f'print("out rank_at_point_{n} " + string(rank({substitution("ZM", p, variables)})));'
            for n, p in enumerate(points)
        ],
    ]
    return {"setup": setup, **run_singular("\n".join(lines))}


def common_kernel_item(setup: str) -> dict[str, Any]:
    """Syzygies of the stacked halves [L_a; L_b]: the common kernel ker L_a n ker L_b over the polynomial ring."""
    lines, alpha, variables, points = ring_lines(setup)
    y = point_y(alpha)
    lines += [
        matrix_line("AB", left_symbolic(y[:16], 16) + left_symbolic(y[16:], 16)),
        "module Sy = syz(AB); matrix C = Sy;",
        'print("out halves_times_syzygies_nonzero " + string(size(ideal(AB*C))));',
        'print("out generators " + string(ncols(C)));',
        *[
            f'print("out rank_at_point_{n} " + string(rank({substitution("C", p, variables)})));'
            for n, p in enumerate(points)
        ],
    ]
    return {"setup": setup, **run_singular("\n".join(lines))}


def product_item(_: int) -> dict[str, Any]:
    t, k = unit8(4), unit8(3)
    alpha: list[Any] = [*A, 0, 0, 0, 0]
    a1, a2 = t, octonion(k, t)
    b1, b2 = octonion(alpha, t), octonion(octonion(alpha, k), t)
    norm = sum(v**2 for v in A)
    a_product = octonion(a1, a2)
    return {
        "a1_a2_is_k": [int(v) for v in a_product] == unit8(3),
        "b1_b2_is_norm_times_k": all(
            sp.expand(x - norm * y) == 0 for x, y in zip(octonion(b1, b2), a_product, strict=True)
        ),
        "b_halves_orthogonal": sp.expand(sum(x * y for x, y in zip(b1, b2, strict=True))) == 0,
        "b_halves_equal_norm": sp.expand(sum(x * x for x in b1) - sum(x * x for x in b2)) == 0,
        "b_halves_imaginary": b1[0] == 0 and b2[0] == 0,
    }


def integer_frame(y: list[int]) -> np.ndarray:
    space, size = fmpz_mat(certificates.left(32, TABLE32, {i: v for i, v in enumerate(y) if v}).tolist()).nullspace()
    return np.array([[int(space[i, j]) for j in range(size)] for i in range(32)], dtype=object)


def point_item(job: tuple[str, int]) -> dict[str, Any]:
    """Exact kernel, dim A, J_k identities and commutant dimension at a rational alpha; job = (alpha, J_k perp sign)."""
    name, perp_sign = job
    if name == ZERO_FIRST_HALF:
        y = [0] * 16 + [int(v) for v in point_y([0] * 8)[:16]]
    else:
        y = [int(v) for v in point_y([*POINTS[name], 0, 0, 0, 0])]
    frame = integer_frame(y)
    size = frame.shape[1]
    j = j_operator(perp_sign).astype(object)
    jf = j @ frame
    preserves = int(fmpz_mat(np.hstack([frame, jf]).tolist()).rank()) == size
    units = [certificates.left(32, TABLE32, {w: 1}).astype(object) for w in range(1, 32)]
    commutes = preserves and all(not np.any(frame.T @ u @ jf + jf.T @ u @ frame) for u in units)
    halves = [
        certificates.left(16, TABLE16, {i: v for i, v in enumerate(y[16 * h : 16 * h + 16]) if v}) for h in (0, 1)
    ]
    kq = fmpq_mat(frame.tolist())
    inverse = (kq.transpose() * kq).inv()
    forms = [inverse * kq.transpose() * fmpq_mat(u.tolist()) * kq for u in units]
    rows = []
    for m in forms:
        for i in range(size):
            for c in range(size):
                row = [fmpq(0)] * (size * size)
                for col in range(size):
                    row[col * size + c] += m[i, col]
                    row[i * size + col] -= m[col, c]
                rows.append(row)
    return {
        "alpha": name,
        "perp_sign": perp_sign,
        "kernel": int(size),
        "dim_a": 16 - int(fmpz_mat(np.vstack(halves).tolist()).rank()),
        "j_preserves_kernel": bool(preserves),
        "j_commutes_with_all_31": bool(commutes),
        "commutant": size * size - int(fmpq_mat(rows).rank()),
    }


def family_item(job: tuple[str, int]) -> dict[str, Any]:
    """Prediction P36's family at a plane alpha: diag(s) x (M on H, sign * M on H^perp), M = L_q or R_q, q = i, j;
    job = (alpha, index of the family member). Returns whether the member commutes with the pencil."""
    name, index = job
    kind, q, sign, signs = FAMILY[index]
    function = (lambda x: octonion(unit8(q), x)) if kind == "L" else (lambda x: octonion(x, unit8(q)))
    m = operator(function)
    h = np.diag([1, 1, 1, 1, 0, 0, 0, 0]).astype(np.int64)
    member = np.kron(np.diag(signs).astype(np.int64), m @ h + sign * m @ (np.eye(8, dtype=np.int64) - h))
    y = [int(v) for v in point_y([*POINTS[name], 0, 0, 0, 0])]
    frame = integer_frame(y)
    jf = member.astype(object) @ frame
    if int(fmpz_mat(np.hstack([frame, jf]).tolist()).rank()) != frame.shape[1]:
        return {"commutes": False}
    units = [certificates.left(32, TABLE32, {w: 1}).astype(object) for w in range(1, 32)]
    return {"commutes": all(not np.any(frame.T @ u @ jf + jf.T @ u @ frame) for u in units)}


FAMILY = [
    (kind, q, sign, (1, s2, s3, s4))
    for kind in ("L", "R")
    for q in (1, 2)
    for sign in (1, -1)
    for s2 in (1, -1)
    for s3 in (1, -1)
    for s4 in (1, -1)
]
"""The 64 members of P36's family up to an overall sign."""


FRAME_ENTRIES: tuple[tuple[int, int, int, tuple[int, int, int, int]], ...] = (
    (1, 1, -1, (0, 0, 0, 0)),
    (2, 0, 1, (0, 0, 0, 0)),
    (4, 4, 1, (0, 0, 1, 0)),
    (4, 5, -1, (0, 1, 0, 0)),
    (5, 4, 1, (0, 0, 0, 1)),
    (5, 5, 1, (1, 0, 0, 0)),
    (5, 7, 1, (0, 0, 0, 0)),
    (6, 4, -1, (1, 0, 0, 0)),
    (6, 5, 1, (0, 0, 0, 1)),
    (6, 6, -1, (0, 0, 0, 0)),
    (7, 4, -1, (0, 1, 0, 0)),
    (7, 5, -1, (0, 0, 1, 0)),
    (9, 0, 1, (0, 0, 0, 0)),
    (10, 1, 1, (0, 0, 0, 0)),
    (12, 4, -1, (0, 1, 0, 0)),
    (12, 5, -1, (0, 0, 1, 0)),
    (13, 4, 1, (1, 0, 0, 0)),
    (13, 5, -1, (0, 0, 0, 1)),
    (13, 6, 1, (0, 0, 0, 0)),
    (14, 4, 1, (0, 0, 0, 1)),
    (14, 5, 1, (1, 0, 0, 0)),
    (14, 7, 1, (0, 0, 0, 0)),
    (15, 4, -1, (0, 0, 1, 0)),
    (15, 5, 1, (0, 1, 0, 0)),
    (17, 3, -1, (0, 0, 0, 0)),
    (18, 2, 1, (0, 0, 0, 0)),
    (20, 6, 1, (0, 0, 1, 0)),
    (20, 7, -1, (0, 1, 0, 0)),
    (21, 5, -1, (0, 0, 0, 0)),
    (21, 6, 1, (0, 0, 0, 1)),
    (21, 7, 1, (1, 0, 0, 0)),
    (22, 4, 1, (0, 0, 0, 0)),
    (22, 6, -1, (1, 0, 0, 0)),
    (22, 7, 1, (0, 0, 0, 1)),
    (23, 6, -1, (0, 1, 0, 0)),
    (23, 7, -1, (0, 0, 1, 0)),
    (25, 2, 1, (0, 0, 0, 0)),
    (26, 3, 1, (0, 0, 0, 0)),
    (28, 6, -1, (0, 1, 0, 0)),
    (28, 7, -1, (0, 0, 1, 0)),
    (29, 4, -1, (0, 0, 0, 0)),
    (29, 6, 1, (1, 0, 0, 0)),
    (29, 7, -1, (0, 0, 0, 1)),
    (30, 5, -1, (0, 0, 0, 0)),
    (30, 6, 1, (0, 0, 0, 1)),
    (30, 7, 1, (1, 0, 0, 0)),
    (31, 6, -1, (0, 0, 1, 0)),
    (31, 7, 1, (0, 1, 0, 0)),
)
"""A 32 x 8 frame of ker L_y over Q[a0, a1, a2, a3]: (row, column, sign, exponent of a0..a3) per entry. Its first four
columns are constant (the Omega x Omega part) and its last four linear in alpha. The record checks it rather than
trusting its origin."""
PLANE_FRAME_ENTRIES: tuple[tuple[int, int, int], ...] = (
    (1, 1, -1),
    (2, 0, 1),
    (5, 3, 1),
    (6, 2, -1),
    (9, 0, 1),
    (10, 1, 1),
    (13, 2, 1),
    (14, 3, 1),
    (17, 5, -1),
    (18, 4, 1),
    (21, 7, 1),
    (22, 6, -1),
    (25, 4, 1),
    (26, 5, 1),
    (29, 6, 1),
    (30, 7, 1),
)
"""A constant 32 x 8 frame of ker L_y on alpha = a0 + a3 k."""


def frame_matrix(entries: tuple[tuple[int, int, int, tuple[int, int, int, int]], ...]) -> sp.Matrix:
    frame = sp.zeros(32, 8)
    for row, column, sign, exponents in entries:
        frame[row, column] += sign * sp.prod([v**e for v, e in zip(A, exponents, strict=True)])
    return frame


def zero(matrix: sp.Matrix) -> bool:
    return all(sp.cancel(v) == 0 for v in matrix)


def commutant_basis(matrices: list[Any], size: int) -> list[Any]:
    """Rational basis of the matrices commuting with every member of a list of rational size x size matrices."""
    rows = []
    for m in matrices:
        for i in range(size):
            for c in range(size):
                row = [sp.Rational(0)] * (size * size)
                for col in range(size):
                    row[col * size + c] += sp.Rational(m[i, col])
                    row[i * size + col] -= sp.Rational(m[col, c])
                scale = sp.ilcm(*[v.q for v in row]) if any(row) else 1
                rows.append([int(v * scale) for v in row])
    space, nullity = fmpz_mat(rows).nullspace()
    return [sp.Matrix(size, size, [int(space[r, n]) for r in range(size * size)]) for n in range(nullity)]


def is_quaternion(forms: list[Any]) -> dict[str, Any]:
    """Commutant dimension of a list of 8 x 8 forms and whether the trace form on its traceless part is negative
    definite of rank 3, which makes a 4-dimensional commutant H."""
    basis = commutant_basis(forms, 8)
    pure: list[Any] = []
    for m in basis:
        candidate = m - (m.trace() / 8) * sp.eye(8)
        if sp.Matrix([list(x) for x in [*pure, candidate]]).rank() > len(pure):
            pure.append(candidate)
    gram_trace = sp.Matrix(len(pure), len(pure), lambda i, j: (pure[i] * pure[j]).trace())
    return {
        "commutant": len(basis),
        "traceless_rank": len(pure),
        "negative_definite": all((-1) ** (n + 1) * gram_trace[: n + 1, : n + 1].det() > 0 for n in range(len(pure))),
    }


def zero_half_quaternion(_: int) -> dict[str, Any]:
    """The commutant at the point (0, a), a = (t, kt), from its integer kernel frame."""
    y = [0] * 16 + [int(v) for v in point_y([0] * 8)[:16]]
    frame = sp.Matrix(integer_frame(y).tolist())
    inverse = (frame.T * frame).inv()
    forms = [
        inverse * frame.T * sp.Matrix(certificates.left(32, TABLE32, {w: 1}).tolist()) * frame for w in range(1, 32)
    ]
    return is_quaternion(forms)


def frame_unit_item(w: int) -> bool:
    """F^T L_w J_k F + (J_k F)^T L_w F = 0 on the explicit frame, for the imaginary unit w."""
    frame = frame_matrix(FRAME_ENTRIES)
    jf = sp.Matrix(j_operator(-1).tolist()) * frame
    unit = sp.Matrix(certificates.left(32, TABLE32, {w: 1}).tolist())
    return zero(frame.T * unit * jf + jf.T * unit * frame)


def upper_bound_item(perturb: int) -> dict[str, Any]:
    """The exact commutant at every Case-1 alpha from an explicit frame; perturb != 0 is the self-test mutant, which
    adds perturb * a1 to one frame entry."""
    a0, a1, a2, a3 = A
    frame = frame_matrix(FRAME_ENTRIES)
    frame[4, 4] += perturb * a1
    ly = sp.Matrix(left_symbolic(point_y([a0, a1, a2, a3, 0, 0, 0, 0]), 32))
    gram = (frame.T * frame).applyfunc(sp.expand)
    d = sp.expand((a0**2 + a1**2 + a2**2 + (a3 - 1) ** 2) * (a0**2 + a1**2 + a2**2 + (a3 + 1) ** 2))
    out: dict[str, Any] = {
        "frame_in_kernel": zero(ly * frame),
        "gram_det_is_256_d_squared": sp.expand(gram.det() - 256 * d**2) == 0,
    }
    if not (out["frame_in_kernel"] and out["gram_det_is_256_d_squared"]):
        return out
    inverse = gram.inv().applyfunc(sp.cancel)

    def compression(m: Any) -> sp.Matrix:
        return (inverse * frame.T * sp.Matrix(m) * frame).applyfunc(sp.cancel)

    units = {w: compression(certificates.left(32, TABLE32, {w: 1}).tolist()) for w in (5, 6, 8, 16)}
    jk = compression(j_operator(-1).tolist())
    j_full = sp.Matrix(j_operator(-1).tolist())
    jf = j_full * frame
    out["frame_j_in_kernel"] = zero(ly * jf)
    c5, c6, c8, c16 = units[5], units[6], units[8], units[16]
    j0, a8, jk1 = c16[:4, :4], c8[:4, :4], jk[:4, :4]
    u5, u6 = c5[:4, 4:], c6[:4, 4:]
    block = 4 * (a1**2 + a2**2) / d
    eye4 = sp.eye(4)
    quaternion = commutant_basis([j0, a8], 4)
    centralizer = commutant_basis([j0, a8, jk1], 4)
    out["centralizer_with_identity_control"] = len(commutant_basis([j0, a8, eye4], 4))
    out.update(
        {
            "c8_c16_block_diagonal": all(zero(m[:4, 4:]) and zero(m[4:, :4]) for m in (c8, c16)),
            "c5_c6_block_off_diagonal": all(zero(m[:4, :4]) and zero(m[4:, 4:]) for m in (c5, c6)),
            "c8_square_plus_one": zero(c8 * c8 + sp.eye(8) - sp.diag(0, 0, 0, 0, block, block, block, block)),
            "k1_blocks_constant": all(not v.free_symbols for v in [*j0, *a8, *jk1]),
            "det_u5_is_norm_squared": sp.expand(sp.cancel(u5.det()) - (a1**2 + a2**2) ** 2) == 0,
            "u6_is_jk_u5": zero(u6 - jk1 * u5),
            "jk_block_diagonal": zero(jk[:4, 4:]) and zero(jk[4:, :4]),
            "commutant_of_j0_a8": len(quaternion),
            "centralizer_of_jk_in_it": len(centralizer),
            "jk1_squares_to_minus_one": jk1 * jk1 == -eye4,
        }
    )
    plane = frame_matrix(tuple((r, c, s, (0, 0, 0, 0)) for r, c, s in PLANE_FRAME_ENTRIES))
    ly_plane = ly.subs({a1: 0, a2: 0})
    out["plane_frame_in_kernel"] = zero(ly_plane * plane)
    out["plane_gram_is_2i"] = plane.T * plane == 2 * sp.eye(8)
    forms = [(plane.T * sp.Matrix(certificates.left(32, TABLE32, {w: 1}).tolist()) * plane) / 2 for w in range(1, 32)]
    plane_type = is_quaternion(forms)
    out["plane_commutant"] = plane_type["commutant"]
    out["plane_traceless_rank"] = plane_type["traceless_rank"]
    out["plane_trace_form_negative_definite"] = plane_type["negative_definite"]
    return out


def build_result() -> dict[str, Any]:
    kernels = parallel.ordered_map(kernel_item, [("generic", -1), ("generic", 1), ("plane", -1)], 1)
    commutants = parallel.ordered_map(commutant_item, ["generic", "plane"], 1)
    common = parallel.ordered_map(common_kernel_item, ["generic", "plane"], 1)
    points = parallel.ordered_map(point_item, [(name, -1) for name in [*POINTS, ZERO_FIRST_HALF]], 1)
    upper = upper_bound_item(0)
    upper["frame_j_commutes_with_all_31"] = all(parallel.ordered_map(frame_unit_item, list(range(1, 32)), 1))
    family = parallel.ordered_map(family_item, [("2+3k", n) for n in range(len(FAMILY))], 1)
    kernel = {f"{row['setup']} perp {row['perp_sign']:+d}": row for row in kernels}
    commutant = {row["setup"]: row for row in commutants}
    common_kernel = {row["setup"]: row for row in common}
    predictions = {
        "P34": kernel["generic perp -1"]["units_failing"] == 0 and kernel["generic perp -1"]["ly_jf_nonzero"] == 0,
        "P35": common_kernel["generic"]["rank_at_point_0"] == 2 and common_kernel["plane"]["rank_at_point_0"] == 4,
        "P36": any(row["commutes"] for row in family),
        "P37": commutant["generic"]["rank_at_point_0"] == 2 and commutant["plane"]["rank_at_point_0"] == 4,
    }
    return {
        "p36_family_commuting_at_2+3k": sum(row["commutes"] for row in family),
        "p36_family_size": len(FAMILY),
        "upper_bound": upper,
        "zero_half_type": zero_half_quaternion(0),
        "prediction_held": predictions,
        "kernel": kernel,
        "commutant": commutant,
        "common_kernel": common_kernel,
        "products": product_item(0),
        "points": {row["alpha"]: row for row in points},
    }


def validate(result: dict[str, Any]) -> None:
    for key in ("generic perp -1", "plane perp -1"):
        row = result["kernel"][key]
        require(row["generators"] == 8 and row["rank_at_point"] == 8, f"{key}: 8 syzygies of rank 8 span ker L_y")
        require(row["ly_f_nonzero"] == 0 and row["ly_jf_nonzero"] == 0, f"{key}: L_y F = 0 and L_y J_k F = 0")
        require(row["units_failing"] == 0, f"{key}: J_k commutes with all 31 compressions as polynomial identities")
    mutant = result["kernel"]["generic perp +1"]
    require(mutant["units_failing"] == 16, "the mutant +L_k on the complement fails at 16 of the 31 units")
    j = j_operator(-1)
    require(np.array_equal(j @ j, -np.eye(32, dtype=np.int64)), "J_k squares to -I")
    for name in ("commutant", "common_kernel"):
        for setup, row in result[name].items():
            key = "system_times_syzygies_nonzero" if name == "commutant" else "halves_times_syzygies_nonzero"
            require(row[key] == 0, f"{name} {setup}: the syzygies solve the system")
    require(
        result["p36_family_size"] == 64 and result["p36_family_commuting_at_2+3k"] == 0,
        "no member of P36's family commutes with the pencil at alpha = 2 + 3k",
    )
    upper = result["upper_bound"]
    for key in (
        "frame_in_kernel",
        "gram_det_is_256_d_squared",
        "c8_c16_block_diagonal",
        "c5_c6_block_off_diagonal",
        "c8_square_plus_one",
        "k1_blocks_constant",
        "det_u5_is_norm_squared",
        "u6_is_jk_u5",
        "jk_block_diagonal",
        "jk1_squares_to_minus_one",
        "plane_frame_in_kernel",
        "plane_gram_is_2i",
        "plane_trace_form_negative_definite",
    ):
        require(upper[key] is True, f"upper bound: {key}")
    require(upper["commutant_of_j0_a8"] == 4 and upper["centralizer_of_jk_in_it"] == 2, "upper bound: H, then C")
    require(upper["centralizer_with_identity_control"] == 4, "control: the identity in place of J_k leaves H")
    require(upper["frame_j_in_kernel"] is True, "explicit frame: L_y J_k F = 0")
    require(upper["frame_j_commutes_with_all_31"] is True, "explicit frame: J_k commutes with all 31 compressions")
    zero_half = result["zero_half_type"]
    require(zero_half == {"commutant": 4, "traceless_rank": 3, "negative_definite": True}, "(0, a): commutant H")
    require(upper["plane_commutant"] == 4 and upper["plane_traceless_rank"] == 3, "plane commutant: H, dimension 4")
    require(np.array_equal(j.T, -j), "J_k is skew")
    require(
        result["common_kernel"]["generic"]["generators"] == 2 and result["common_kernel"]["plane"]["generators"] == 4,
        "common kernel: 2 generic and 4 plane syzygies",
    )
    require(
        result["prediction_held"] == {"P34": True, "P35": True, "P36": False, "P37": True},
        "P34, P35 and P37 held and P36 failed",
    )
    generic, plane = result["commutant"]["generic"], result["commutant"]["plane"]
    require(
        generic["gram_det_zero"] == 0 and plane["gram_det_zero"] == 0, "the Gram determinant is a nonzero polynomial"
    )
    require(
        generic["generators"] == 2 and generic["rank_at_point_0"] == 2 and generic["rank_at_point_1"] == 2,
        "generic alpha: the commutant module has rank 2",
    )
    require(
        plane["generators"] == 4 and plane["rank_at_point_0"] == 4 and plane["rank_at_point_1"] == 4,
        "alpha in <1, k>: the commutant module has rank 4",
    )
    common = result["common_kernel"]
    require(common["generic"]["rank_at_point_0"] == 2 == common["generic"]["rank_at_point_1"], "generic dim A = 2")
    require(common["plane"]["rank_at_point_0"] == 4 == common["plane"]["rank_at_point_1"], "dim A = 4 on <1, k>")
    require(
        all(result["products"].values()), "a1 a2 = k, b1 b2 = |alpha|^2 k, b halves orthogonal, imaginary, equal norm"
    )
    for name, row in result["points"].items():
        if name == ZERO_FIRST_HALF:
            require(
                row["kernel"] == 8 and row["dim_a"] == 4 and row["commutant"] == 4,
                "(0, a): kernel 8, dim A 4, commutant 4",
            )
            require(row["j_preserves_kernel"] and row["j_commutes_with_all_31"], "(0, a): J_k commutes")
            continue
        if name == "i":
            require(row["kernel"] == 12, "alpha = i (alpha^2 = -1): kernel 12, outside W8")
            continue
        expected = 4 if name in PLANE else 2
        require(row["kernel"] == 8, f"alpha = {name}: kernel 8")
        require(
            row["dim_a"] == expected and row["commutant"] == expected, f"alpha = {name}: dim A = commutant = {expected}"
        )
        require(row["j_preserves_kernel"] and row["j_commutes_with_all_31"], f"alpha = {name}: J_k commutes")


def self_test() -> None:
    """Each control holds on the record's input and fails on a mutant input."""
    good = point_item(("1+2i+3j+5k", -1))
    bad = point_item(("1+2i+3j+5k", 1))
    require(good["j_commutes_with_all_31"] and not bad["j_commutes_with_all_31"], "J_k control: the +L_k mutant fails")
    off, on = point_item(("2-i+j+3k", -1)), point_item(("2+3k", -1))
    require(off["commutant"] == 2 and on["commutant"] == 4, "plane control: commutant 2 off <1, k> and 4 on it")
    require(off["dim_a"] == 2 and on["dim_a"] == 4, "plane control: dim A 2 off <1, k> and 4 on it")
    require(point_item(("i", -1))["kernel"] == 12, "case-2 control: alpha = i has kernel 12")
    good_poly = kernel_item(("plane", -1))
    bad_poly = kernel_item(("plane", 1))
    require(good_poly["units_failing"] == 0 and bad_poly["units_failing"] > 0, "polynomial control: the mutant fails")
    require(not upper_bound_item(1)["frame_in_kernel"], "frame control: a perturbed frame leaves the kernel")
    print("self-test: 5 controls pass")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = build_result()
    validate(result)
    text_out = serialize(result)
    if args.out:
        args.out.write_text(text_out)
        print(f"wrote {args.out}")
    else:
        require(args.check.read_text() == text_out, f"{args.check} matches its recomputation")
        print(f"{args.check} matches its recomputation")


if __name__ == "__main__":
    main()
