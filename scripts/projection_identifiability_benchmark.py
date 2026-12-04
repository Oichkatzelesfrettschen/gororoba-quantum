"""Gororoba Held-Out Projection and Identifiability Benchmark (4D/5D geometry + 32D/64D algebra).

Tests inference from incomplete observations in exact rational arithmetic (Python int/Fraction and
python-flint fmpz_mat/fmpq_mat) with zero floating-point ambiguity. This benchmark tests observational
identifiability and held-out prediction; it does not fit or validate any 5D collider model.

Core grading contract:
1. Never grade recovery of a hidden object when only its held-out prediction is identifiable. Given known,
   labeled linear projection matrices P_obs (stacked observed views) and P_test (held-out view) over
   unconstrained coordinates, P_test is uniquely determined if and only if every row of P_test lies in
   rowspan(P_obs). Extra constraints (such as positivity, fixed norm, integrality, or algebraic structure)
   can make a held-out prediction unique even when this unconstrained linear row-span test fails.
2. Require observed views Y_obs to lie in colspan(P_obs) (inconsistent redundant observations are rejected),
   and validate all candidate shapes and exact Fraction types gracefully without uncaught exceptions.
3. When P_test has any row outside rowspan(P_obs), grade the task as unidentifiable and require two exact
   distinct witnesses X^(1) != X^(2) matching every observed view (P_obs X^(1) == P_obs X^(2) == Y_obs) that
   disagree on the actual held-out view itself (P_test X^(1) != P_test X^(2)), not merely on some other view.
4. For genuinely 5D fixtures, verify exact affine rank 5 (rejecting zero-padded 4D objects).
5. In the A_5 scalar-twist B_t control, grade |t|-separation (calibrated Gram ratio t^2) and sign separation
   (signed product e_1 *_t e_2 = t e_3 distinguishing t from -t) as two distinct value-verified checks.
6. Keep originality strictly outside the correctness score (separate dual-axis reporting).

Algebraic and scope-boundary fixtures:
- 32D A_5 scalar-twist B_t non-identifiability (shared left/right kernel graph across t = 1, 2, -1;
  separated by calibrated Gram ratio t^2 and signed product e_1 *_t e_2 = t e_3).
- 32D A_5 transverse first-order kernel-to-cokernel perturbation map along the retained path
  a(t) = e_1 + (t-1)^2 e_10 + (t(3-t)/2) e_18 - (t(t-1)/2) e_25 (exact basis-independent ranks 3 at
  t = 5/2 with zero tangent response, 7 at t = 0, 9 at t = 1, 19 at t = 2 over pure coordinates e_1..e_31,
  verified under genuine det=+1 matrices in GL_k(Z)).
- 64D chingon held-out multiplication (independently cross-checked by recursive CD doubling) and kernel-nullity
  prediction plus explicit external-frame Z_2 upper-half witness separation.
- Scope-boundary and higher-order controls: positivity-constrained uniqueness where row-span fails,
  unlabeled-point correspondence ambiguity where full-rank labeled row-span succeeds, and second-order
  A_5 Schur/Kuranishi rank splitting (0, 4, 8) at e_1 + e_10 plus off-path e_3 obstruction at t = 5/2.

    "$PYTHON" -B -W error scripts/projection_identifiability_benchmark.py --out PATH
    "$PYTHON" -B -W error scripts/projection_identifiability_benchmark.py --check PATH
    "$PYTHON" -B -W error scripts/projection_identifiability_benchmark.py --self-test

Solver-facing export. The prompt file holds only what a solver may see; the key file, held elsewhere, holds what the
graders need, and the two carry the sha256 of each other's item-id list. The key path is an argument only.

    "$PYTHON" -B -W error scripts/projection_identifiability_benchmark.py --export-prompts PROMPTS --export-key KEY
    "$PYTHON" -B -W error scripts/projection_identifiability_benchmark.py --grade SUBMISSION --key KEY
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import fmpq, fmpq_mat, fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "gororoba_quantum") not in sys.path:
    sys.path.insert(0, str(ROOT / "gororoba_quantum"))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import a5_select_sign_mutation as ssm  # noqa: E402

import cd_core  # noqa: E402
from parallel import ordered_map  # noqa: E402

MatrixQ = list[list[Fraction]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _frac_str(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _mat_to_strings(mat: MatrixQ) -> list[list[str]]:
    return [[_frac_str(v) for v in row] for row in mat]


def _mat_from_ints(rows: list[list[int]]) -> MatrixQ:
    return [[Fraction(v) for v in row] for row in rows]


def _is_exact_matrix_q(mat: Any, *, expected_rows: int | None = None, expected_cols: int | None = None) -> bool:
    """True iff mat is a non-empty rectangular list[list[Fraction]] (rejecting bool/float/ragged)."""
    if not isinstance(mat, list) or not mat:
        return False
    first = mat[0]
    if not isinstance(first, list) or not first:
        return False
    ncols = len(first)
    if expected_rows is not None and len(mat) != expected_rows:
        return False
    if expected_cols is not None and ncols != expected_cols:
        return False
    for row in mat:
        if not isinstance(row, list) or len(row) != ncols:
            return False
        for val in row:
            if not isinstance(val, Fraction):
                return False
    return True


def _to_fmpq_mat(mat: MatrixQ) -> fmpq_mat:
    require(_is_exact_matrix_q(mat), "matrix must be non-empty rectangular MatrixQ of exact Fractions")
    return fmpq_mat([[fmpq(v.numerator, v.denominator) for v in r] for r in mat])


def _to_fmpz_mat(mat: MatrixQ) -> fmpz_mat:
    require(_is_exact_matrix_q(mat), "matrix must be non-empty rectangular MatrixQ of exact Fractions")
    den = 1
    for r in mat:
        for v in r:
            den = math.lcm(den, v.denominator)
    return fmpz_mat([[int(v * den) for v in r] for r in mat])


def _from_fmpq_mat(m: fmpq_mat) -> MatrixQ:
    out: MatrixQ = []
    for r in range(m.nrows()):
        row: list[Fraction] = []
        for c in range(m.ncols()):
            val = m[r, c]
            row.append(Fraction(int(val.p), int(val.q)))
        out.append(row)
    return out


def _take_cols_fmpz(m: fmpz_mat, count: int) -> MatrixQ:
    return [[Fraction(int(m[r, c])) for c in range(count)] for r in range(m.nrows())]


def mat_mul(a: MatrixQ, b: MatrixQ) -> MatrixQ:
    require(
        _is_exact_matrix_q(a) and _is_exact_matrix_q(b) and len(a[0]) == len(b),
        "incompatible matrix dimensions for multiplication",
    )
    return _from_fmpq_mat(_to_fmpq_mat(a) * _to_fmpq_mat(b))


def mat_transpose(a: MatrixQ) -> MatrixQ:
    require(_is_exact_matrix_q(a), "empty or malformed matrix")
    return [[a[r][c] for r in range(len(a))] for c in range(len(a[0]))]


def mat_rank(a: MatrixQ) -> int:
    if not a or not a[0]:
        return 0
    return int(_to_fmpz_mat(a).rank())


def mat_nullspace(a: MatrixQ) -> MatrixQ:
    """Return a d x k matrix whose columns form an exact Q-basis of ker(a)."""
    basis, nullity = _to_fmpz_mat(a).nullspace()
    if nullity == 0:
        return []
    return _take_cols_fmpz(basis, int(nullity))


def row_span_contains(obs_matrix: MatrixQ, target_matrix: MatrixQ) -> bool:
    """True iff every row of target_matrix lies in rowspan(obs_matrix) over Q."""
    require(
        _is_exact_matrix_q(obs_matrix) and _is_exact_matrix_q(target_matrix),
        "projection matrices must be non-empty rectangular MatrixQ",
    )
    require(len(obs_matrix[0]) == len(target_matrix[0]), "ambient dimension mismatch")
    r_obs = mat_rank(obs_matrix)
    r_stacked = mat_rank([*obs_matrix, *target_matrix])
    return r_stacked == r_obs


def obs_views_consistent(obs_matrix: MatrixQ, obs_views: MatrixQ) -> bool:
    """True iff every column of obs_views lies in colspan(obs_matrix) over Q."""
    if not _is_exact_matrix_q(obs_matrix) or not _is_exact_matrix_q(obs_views, expected_rows=len(obs_matrix)):
        return False
    return row_span_contains(mat_transpose(obs_matrix), mat_transpose(obs_views))


def solve_row_coefficients(obs_matrix: MatrixQ, target_matrix: MatrixQ) -> MatrixQ:
    """Find exact C over Q such that C * obs_matrix == target_matrix (requires row_span_contains)."""
    require(row_span_contains(obs_matrix, target_matrix), "target rows do not lie in rowspan(obs_matrix)")
    m = len(obs_matrix)
    d = len(obs_matrix[0])
    k = len(target_matrix)
    basis_indices: list[int] = []
    basis_rows: MatrixQ = []
    cur_rank = 0
    for idx in range(m):
        cand = [*basis_rows, obs_matrix[idx]]
        new_rank = mat_rank(cand)
        if new_rank > cur_rank:
            basis_rows.append(obs_matrix[idx])
            basis_indices.append(idx)
            cur_rank = new_rank

    if cur_rank == 0:
        # Both obs_matrix and target_matrix are identically zero; any zero C satisfies C * obs_matrix == target_matrix.
        return [[Fraction(0) for _ in range(m)] for _ in range(k)]

    col_indices: list[int] = []
    col_sub: MatrixQ = [[] for _ in range(cur_rank)]
    cur_col_rank = 0
    for c in range(d):
        cand_cols = [[*col_sub[r], basis_rows[r][c]] for r in range(cur_rank)]
        if mat_rank(cand_cols) > cur_col_rank:
            col_sub = cand_cols
            col_indices.append(c)
            cur_col_rank += 1
        if cur_col_rank == cur_rank:
            break

    require(cur_col_rank == cur_rank, "failed to extract full-rank column submatrix")
    sub_t = _to_fmpq_mat(mat_transpose(col_sub))
    rhs_t = _to_fmpq_mat(mat_transpose([[row[c] for c in col_indices] for row in target_matrix]))
    sol_t = _from_fmpq_mat(sub_t.solve(rhs_t))
    sol_basis = mat_transpose(sol_t)  # k x cur_rank

    coeff: MatrixQ = [[Fraction(0) for _ in range(m)] for _ in range(k)]
    for row_idx in range(k):
        for local_j, orig_j in enumerate(basis_indices):
            coeff[row_idx][orig_j] = sol_basis[row_idx][local_j]

    require(mat_mul(coeff, obs_matrix) == target_matrix, "row-span coefficient check failed")
    return coeff


def predict_unique_held_out(obs_matrix: MatrixQ, target_matrix: MatrixQ, obs_views: MatrixQ) -> MatrixQ:
    """Predict held-out view P_test * X directly from consistent Y_obs = P_obs * X without recovering hidden X."""
    require(obs_views_consistent(obs_matrix, obs_views), "inconsistent obs_views outside colspan(obs_matrix)")
    coeff = solve_row_coefficients(obs_matrix, target_matrix)
    return mat_mul(coeff, obs_views)


def affine_rank(points_as_columns: MatrixQ) -> int:
    """Exact affine rank over Q of labeled points given as columns of a rectangular d x n matrix."""
    require(_is_exact_matrix_q(points_as_columns), "points matrix must be non-empty rectangular MatrixQ")
    d = len(points_as_columns)
    n = len(points_as_columns[0])
    if n == 1:
        return 0
    diffs = [[points_as_columns[r][c] - points_as_columns[r][0] for c in range(1, n)] for r in range(d)]
    return mat_rank(diffs)


def verify_witness_pair_and_separator(
    obs_matrix: MatrixQ,
    sep_matrix: MatrixQ,
    witness_a: MatrixQ,
    witness_b: MatrixQ,
) -> dict[str, Any]:
    """Verify two exact witnesses share P_obs views while P_sep separates them."""
    distinct = witness_a != witness_b
    obs_a = mat_mul(obs_matrix, witness_a)
    obs_b = mat_mul(obs_matrix, witness_b)
    same_obs = obs_a == obs_b
    sep_a = mat_mul(sep_matrix, witness_a)
    sep_b = mat_mul(sep_matrix, witness_b)
    separated = sep_a != sep_b
    return {
        "distinct_witnesses": distinct,
        "identical_observed_views": same_obs,
        "separated_by_view": separated,
        "valid": distinct and same_obs and separated,
        "sep_view_a": _mat_to_strings(sep_a),
        "sep_view_b": _mat_to_strings(sep_b),
    }


def _point_on_segment_exact(pt: list[Fraction], s0: list[Fraction], s1: list[Fraction]) -> bool:
    """Exact check that point pt lies on segment [s0, s1] in Q^d."""
    d = len(pt)
    ds = [s1[i] - s0[i] for i in range(d)]
    pivot = next((i for i in range(d) if ds[i] != 0), None)
    if pivot is None:
        return pt == s0
    t = (pt[pivot] - s0[pivot]) / ds[pivot]
    if not (Fraction(0) <= t <= Fraction(1)):
        return False
    return all(s0[i] + t * ds[i] == pt[i] for i in range(d))


def _segments_intersect_exact(
    a0: list[Fraction],
    a1: list[Fraction],
    b0: list[Fraction],
    b1: list[Fraction],
) -> bool:
    """Exact arbitrary-dimension check that two segments [a0, a1] and [b0, b1] intersect in Q^d.

    Handles rank-2 non-parallel crossings over all binom(d, 2) coordinate pairs, rank-1 parallel/collinear
    overlaps, and rank-0 degenerate point segments.
    """
    d = len(a0)
    require(len(a1) == d and len(b0) == d and len(b1) == d and d >= 1, "segment endpoint dimension mismatch")
    da = [a1[i] - a0[i] for i in range(d)]
    db = [b1[i] - b0[i] for i in range(d)]
    rhs = [b0[i] - a0[i] for i in range(d)]

    # Rank-2 case: da and db are linearly independent across some coordinate pair (i, j).
    for i in range(d):
        for j in range(i + 1, d):
            det = da[i] * (-db[j]) - da[j] * (-db[i])
            if det != 0:
                s = (rhs[i] * (-db[j]) - rhs[j] * (-db[i])) / det
                u = (da[i] * rhs[j] - da[j] * rhs[i]) / det
                if Fraction(0) <= s <= Fraction(1) and Fraction(0) <= u <= Fraction(1):
                    return all(a0[k] + s * da[k] == b0[k] + u * db[k] for k in range(d))
                return False

    # Degenerate point segment(s):
    a_zero = all(v == 0 for v in da)
    b_zero = all(v == 0 for v in db)
    if a_zero and b_zero:
        return a0 == b0
    if a_zero:
        return _point_on_segment_exact(a0, b0, b1)
    if b_zero:
        return _point_on_segment_exact(b0, a0, a1)

    # Rank-1 case: da and db are parallel and nonzero. Express b0, b1 along line a0 + s*da.
    pivot = next(i for i in range(d) if da[i] != 0)
    s_b0 = (b0[pivot] - a0[pivot]) / da[pivot]
    s_b1 = (b1[pivot] - a0[pivot]) / da[pivot]
    if not all(a0[i] + s_b0 * da[i] == b0[i] and a0[i] + s_b1 * da[i] == b1[i] for i in range(d)):
        return False
    lo = min(s_b0, s_b1)
    hi = max(s_b0, s_b1)
    return max(Fraction(0), lo) <= min(Fraction(1), hi)


def _segment_intersection_3d(a0: list[Fraction], a1: list[Fraction], b0: list[Fraction], b1: list[Fraction]) -> bool:
    """Exact check that two 3D line segments [a0, a1] and [b0, b1] intersect in Q^3."""
    return _segments_intersect_exact(a0[:3], a1[:3], b0[:3], b1[:3])


def _segments_intersect_4d(a0: list[Fraction], a1: list[Fraction], b0: list[Fraction], b1: list[Fraction]) -> bool:
    """Exact check that two 4D line segments [a0, a1] and [b0, b1] intersect in Q^4."""
    return _segments_intersect_exact(a0[:4], a1[:4], b0[:4], b1[:4])


# ---------------------------------------------------------------------------
# Family 1: 4D skew-segment crossing control + identifiable-prediction control
# ---------------------------------------------------------------------------


def _fixture_4d() -> tuple[MatrixQ, MatrixQ, MatrixQ, MatrixQ, MatrixQ]:
    """Return the 4D fixture: skew witness, coplanar witness, observed xyz view, held-out xyw view, in-span view."""
    x_skew = _mat_from_ints(
        [
            [-1, 1, 0, 0],  # x
            [0, 0, -1, 1],  # y
            [0, 0, 0, 0],  # z
            [1, 1, 0, 0],  # w
        ]
    )
    x_coplanar = _mat_from_ints(
        [
            [-1, 1, 0, 0],  # x
            [0, 0, -1, 1],  # y
            [0, 0, 0, 0],  # z
            [0, 0, 0, 0],  # w
        ]
    )
    p_xyz = _mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]])
    p_xyw = _mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    p_oblique_in_span = _mat_from_ints([[1, 1, 0, 0], [1, -1, 2, 0], [0, 2, -1, 0]])
    return x_skew, x_coplanar, p_xyz, p_xyw, p_oblique_in_span


def _fixture_5d() -> tuple[MatrixQ, MatrixQ, MatrixQ, MatrixQ, MatrixQ]:
    """Return the 5D fixture: witness A, witness B, stacked observed views, in-span view, out-of-span view."""
    x_5d_a = _mat_from_ints(
        [
            [0, 1, 0, 1, 0, 1],
            [0, 0, 1, 1, 0, -1],
            [0, 0, 0, 1, 1, 0],
            [0, 0, 0, 0, 1, 1],
            [0, 0, 0, 0, 0, 2],
        ]
    )
    x_5d_b = _mat_from_ints(
        [
            [0, 1, 0, 1, 0, 1],
            [0, 0, 1, 1, 0, -1],
            [0, 0, 0, 1, 1, 0],
            [0, 0, 0, 0, 1, 1],
            [0, 1, -1, 0, 2, -1],
        ]
    )
    p1 = _mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 1, 0]])
    p2 = _mat_from_ints([[1, 1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 1, 0]])
    p_obs = [*p1, *p2]
    p_test_ident = _mat_from_ints([[2, -1, 0, 0, 0], [0, 1, 1, -1, 0], [1, 0, -2, 3, 0]])
    p_test_unident = _mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 0, 1]])
    return x_5d_a, x_5d_b, p_obs, p_test_ident, p_test_unident


def _fixture_chingon_frame() -> tuple[MatrixQ, MatrixQ, MatrixQ, MatrixQ]:
    """Return the 64D frame fixture: lower-half observation, upper e_33 functional, and the two sign witnesses."""
    dim = 64
    p_lower: MatrixQ = [[Fraction(1 if r == c else 0) for c in range(dim)] for r in range(32)]
    p_upper_e33: MatrixQ = [[Fraction(1 if c == 33 else 0) for c in range(dim)]]
    w_plus: MatrixQ = [[Fraction(1 if r in (1, 33) else 0)] for r in range(dim)]
    w_minus: MatrixQ = [[Fraction(1 if r == 1 else (-1 if r == 33 else 0))] for r in range(dim)]
    return p_lower, p_upper_e33, w_plus, w_minus


def build_4d_skew_and_identifiability_cases() -> dict[str, Any]:
    """Build 4D skew-segment unidentifiable control and underdetermined-object identifiable-view control."""
    x_skew, x_coplanar, p_xyz, p_xyw, p_oblique_in_span = _fixture_4d()

    require(not row_span_contains(p_xyz, p_xyw), "xyw must lie outside rowspan(xyz)")
    require(row_span_contains(p_xyz, p_oblique_in_span), "oblique view must lie inside rowspan(xyz)")

    obs_xyz = mat_mul(p_xyz, x_skew)
    pts_xyz = mat_transpose(obs_xyz)
    pts_skew = mat_transpose(x_skew)
    pts_coplanar = mat_transpose(x_coplanar)

    crosses_in_xyz = _segment_intersection_3d(pts_xyz[0], pts_xyz[1], pts_xyz[2], pts_xyz[3])
    skew_intersects_4d = _segments_intersect_4d(pts_skew[0], pts_skew[1], pts_skew[2], pts_skew[3])
    coplanar_intersects_4d = _segments_intersect_4d(pts_coplanar[0], pts_coplanar[1], pts_coplanar[2], pts_coplanar[3])
    require(crosses_in_xyz, "segments must cross in xyz projection")
    require(not skew_intersects_4d, "skew witness must NOT intersect in 4D")
    require(coplanar_intersects_4d, "coplanar witness must intersect in 4D")

    witness_check = verify_witness_pair_and_separator(p_xyz, p_xyw, x_skew, x_coplanar)
    require(witness_check["valid"], "4D skew-segment witness separation failed")

    pred_oblique = predict_unique_held_out(p_xyz, p_oblique_in_span, obs_xyz)
    expected_oblique_skew = mat_mul(p_oblique_in_span, x_skew)
    expected_oblique_coplanar = mat_mul(p_oblique_in_span, x_coplanar)
    require(
        pred_oblique == expected_oblique_skew == expected_oblique_coplanar,
        "identifiable oblique view must agree across hidden-w witnesses",
    )

    return {
        "case_unidentifiable_skew_4d": {
            "id": "4d_skew_segments_crossing_control",
            "ambient_dim": 4,
            "identifiable_held_out": False,
            "obs_rank": mat_rank(p_xyz),
            "crosses_in_xyz": crosses_in_xyz,
            "skew_intersects_4d": skew_intersects_4d,
            "coplanar_intersects_4d": coplanar_intersects_4d,
            "w_gap": _frac_str(x_skew[3][0] - x_skew[3][2]),
            "witness_verification": witness_check,
        },
        "case_identifiable_underdetermined_object_4d": {
            "id": "4d_underdetermined_object_identifiable_view",
            "ambient_dim": 4,
            "obs_rank": mat_rank(p_xyz),
            "object_uniquely_recoverable": False,
            "identifiable_held_out": True,
            "predicted_view": _mat_to_strings(pred_oblique),
            "matches_both_witnesses": True,
        },
    }


# ---------------------------------------------------------------------------
# Family 2: Genuine 5D affine-rank-5 polytope (explicitly rejecting 4D padding)
# ---------------------------------------------------------------------------


def build_genuine_5d_cases() -> dict[str, Any]:
    """Build genuinely 5D (affine rank 5) identifiable and unidentifiable held-out projection tasks."""
    x_5d_a, x_5d_b, p_obs, p_test_ident, p_test_unident = _fixture_5d()
    rank_a = affine_rank(x_5d_a)
    rank_b = affine_rank(x_5d_b)
    require(rank_a == 5, f"5D witness A affine rank {rank_a} != 5")
    require(rank_b == 5, f"5D witness B affine rank {rank_b} != 5")

    require(mat_rank(p_obs) == 4, "stacked 5D observed views must have rank 4")

    require(row_span_contains(p_obs, p_test_ident), "5D identifiable held-out view must lie in rowspan(p_obs)")
    require(not row_span_contains(p_obs, p_test_unident), "5D unidentifiable view must escape rowspan(p_obs)")

    obs_y = mat_mul(p_obs, x_5d_a)
    pred_ident = predict_unique_held_out(p_obs, p_test_ident, obs_y)
    require(
        pred_ident == mat_mul(p_test_ident, x_5d_a) == mat_mul(p_test_ident, x_5d_b),
        "5D identifiable held-out prediction mismatch",
    )

    witness_check = verify_witness_pair_and_separator(p_obs, p_test_unident, x_5d_a, x_5d_b)
    require(witness_check["valid"], "5D unidentifiable witness separation failed")

    return {
        "case_5d_identifiable_held_out": {
            "id": "5d_genuine_polytope_identifiable_view",
            "ambient_dim": 5,
            "witness_a_affine_rank": rank_a,
            "obs_rank": mat_rank(p_obs),
            "object_uniquely_recoverable": False,
            "identifiable_held_out": True,
            "predicted_view": _mat_to_strings(pred_ident),
        },
        "case_5d_unidentifiable_5th_axis": {
            "id": "5d_genuine_polytope_unidentifiable_5th_axis",
            "ambient_dim": 5,
            "witness_a_affine_rank": rank_a,
            "witness_b_affine_rank": rank_b,
            "obs_rank": mat_rank(p_obs),
            "identifiable_held_out": False,
            "witness_verification": witness_check,
        },
    }


# ---------------------------------------------------------------------------
# Family 3: 32D A_5 scalar-twist B_t kernel-graph non-identifiability
# ---------------------------------------------------------------------------


_SIGN32_TABLE: list[list[int]] = [[cd_core.cd_sign(32, i, j) for j in range(32)] for i in range(32)]


def _bt_basis_coeff(i: int, j: int, t: Fraction) -> Fraction:
    """Exact coefficient of e_{i^j} in e_i *_t e_j = (xy+yx)/2 + t(xy-yx)/2 on A_5."""
    s_ij = _SIGN32_TABLE[i][j]
    s_ji = _SIGN32_TABLE[j][i]
    return Fraction(s_ij + s_ji, 2) + t * Fraction(s_ij - s_ji, 2)


def _left_matrix_bt(x_coeffs: dict[int, Fraction], t: Fraction) -> MatrixQ:
    mat: MatrixQ = [[Fraction(0) for _ in range(32)] for _ in range(32)]
    for i, ci in x_coeffs.items():
        if ci == 0:
            continue
        for j in range(32):
            mat[i ^ j][j] += ci * _bt_basis_coeff(i, j, t)
    return mat


def _right_matrix_bt(x_coeffs: dict[int, Fraction], t: Fraction) -> MatrixQ:
    mat: MatrixQ = [[Fraction(0) for _ in range(32)] for _ in range(32)]
    for i, ci in x_coeffs.items():
        if ci == 0:
            continue
        for j in range(32):
            mat[j ^ i][j] += ci * _bt_basis_coeff(j, i, t)
    return mat


def _check_bt_operand_worker(item: tuple[str, dict[int, Fraction], int]) -> dict[str, Any]:
    label, coeffs, expected_nullity = item
    twists = (Fraction(1), Fraction(2), Fraction(-1))
    l_ref = _left_matrix_bt(coeffs, Fraction(1))
    r_ref = _right_matrix_bt(coeffs, Fraction(1))
    ker_l_ref = mat_nullspace(l_ref)
    ker_r_ref = mat_nullspace(r_ref)
    require(bool(ker_l_ref) and len(ker_l_ref[0]) == expected_nullity, f"{label} A_5 left nullity mismatch")
    require(bool(ker_r_ref) and len(ker_r_ref[0]) == expected_nullity, f"{label} A_5 right nullity mismatch")

    all_same_left = True
    all_same_right = True
    for t in twists:
        lt = _left_matrix_bt(coeffs, t)
        rt = _right_matrix_bt(coeffs, t)
        ker_lt = mat_nullspace(lt)
        ker_rt = mat_nullspace(rt)
        prod_l = mat_mul(lt, ker_l_ref)
        prod_r = mat_mul(rt, ker_r_ref)
        same_l = bool(ker_lt) and len(ker_lt[0]) == expected_nullity and all(v == 0 for row in prod_l for v in row)
        same_r = bool(ker_rt) and len(ker_rt[0]) == expected_nullity and all(v == 0 for row in prod_r for v in row)
        all_same_left = all_same_left and same_l
        all_same_right = all_same_right and same_r

    require(all_same_left and all_same_right, f"B_t kernel mismatch on {label}")
    return {
        "operand": label,
        "nullity": expected_nullity,
        "identical_left_kernel_for_t_1_2_neg1": all_same_left,
        "identical_right_kernel_for_t_1_2_neg1": all_same_right,
    }


def _bt_reference_observables(
    twists: tuple[Fraction, ...] = (Fraction(1), Fraction(2), Fraction(-1)),
) -> tuple[
    dict[Fraction, Fraction],
    dict[Fraction, Fraction],
]:
    """Compute reference Gram ratio t^2 and signed e_3 coefficient of e_1 *_t e_2 via ssm.mutated."""
    gram_by_t: dict[Fraction, Fraction] = {}
    signed_by_t: dict[Fraction, Fraction] = {}
    for t in twists:
        p12 = ssm.mutated(ssm.unit(1), ssm.unit(2), t)
        p10 = ssm.mutated(ssm.unit(1), ssm.unit(0), t)
        require(p12[3] == _bt_basis_coeff(1, 2, t), f"fast B_t table disagreed with ssm.mutated at t={t}")
        require(p10[1] == _bt_basis_coeff(1, 0, t), f"fast B_t table disagreed with ssm.mutated on e_0 at t={t}")
        norm12_sq = sum((v * v for v in p12), Fraction(0))
        norm10_sq = sum((v * v for v in p10), Fraction(0))
        gram_by_t[t] = norm12_sq / norm10_sq
        signed_by_t[t] = p12[3]
    return gram_by_t, signed_by_t


def build_a5_scalar_twist_case() -> dict[str, Any]:
    """Verify exact kernel-graph non-identifiability across B_t (t = 1, 2, -1) and its separating observables."""
    operands: list[tuple[str, dict[int, Fraction], int]] = [
        ("e1+e26", {1: Fraction(1), 26: Fraction(1)}, 4),
        ("e1+e10", {1: Fraction(1), 10: Fraction(1)}, 8),
        ("e1+e18", {1: Fraction(1), 18: Fraction(1)}, 12),
    ]
    twists = (Fraction(1), Fraction(2), Fraction(-1))
    operand_checks = ordered_map(_check_bt_operand_worker, operands, min_items=8)

    gram_by_t, signed_by_t = _bt_reference_observables(twists)
    separators: dict[str, dict[str, str]] = {}
    for t in twists:
        require(signed_by_t[t] == t and gram_by_t[t] == t * t, f"B_t separator identity failed at t={t}")
        separators[f"t={_frac_str(t)}"] = {
            "e1_star_e2_coeff_e3": _frac_str(signed_by_t[t]),
            "calibrated_gram_ratio_t_sq": _frac_str(gram_by_t[t]),
        }

    gram_separates_mag = gram_by_t[Fraction(1)] != gram_by_t[Fraction(2)]
    gram_blind_to_sign = gram_by_t[Fraction(1)] == gram_by_t[Fraction(-1)]
    signed_separates_sign = signed_by_t[Fraction(1)] != signed_by_t[Fraction(-1)]
    signed_separates_mag = signed_by_t[Fraction(1)] != signed_by_t[Fraction(2)]
    require(
        gram_separates_mag and gram_blind_to_sign and signed_separates_sign and signed_separates_mag,
        "B_t separate magnitude/sign grading checks failed",
    )

    return {
        "id": "a5_scalar_twist_bt_nonidentifiability",
        "ambient_dim": 32,
        "identifiable_from_kernel_graph_alone": False,
        "twists_tested": [_frac_str(t) for t in twists],
        "operand_kernel_checks": operand_checks,
        "separating_observables": separators,
        "separate_grading_checks": {
            "check_1_gram_ratio_magnitude": {
                "observable": "||e1 *_t e2||^2 / ||e1 *_t e0||^2 = t^2",
                "distinguishes_t1_vs_t2": gram_separates_mag,
                "blind_to_t1_vs_neg1": gram_blind_to_sign,
            },
            "check_2_signed_product_sign": {
                "observable": "e1 *_t e2 = t * e3",
                "distinguishes_t1_vs_neg1": signed_separates_sign,
                "distinguishes_t1_vs_t2": signed_separates_mag,
            },
        },
        "separator_note": (
            "Shared left/right kernel graphs do not distinguish B_t across nonzero t (A5-684). "
            "Grading splits separation into two value-verified checks: the calibrated Gram ratio t^2 "
            "distinguishes |t| (separating t=1 from t=2 while leaving t=+1 and t=-1 identical, A5-729), "
            "whereas the signed product e1 *_t e2 = t e3 distinguishes t from -t."
        ),
    }


# ---------------------------------------------------------------------------
# Family 4: 32D A_5 transverse first-order kernel-to-cokernel perturbation map
# ---------------------------------------------------------------------------


def _left_mult_basis_exact(i: int, dim: int) -> MatrixQ:
    mat: MatrixQ = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
    for j in range(dim):
        mat[i ^ j][j] = Fraction(cd_core.cd_sign(dim, i, j))
    return mat


def _retained_path_point(t: Fraction) -> dict[int, Fraction]:
    """Retained 32D zero-divisor path a(t) from gororoba_quantum/RANK_STRATUM_TOPOLOGY.md."""
    return {
        1: Fraction(1),
        10: (t - 1) ** 2,
        18: t * (3 - t) / 2,
        25: -t * (t - 1) / 2,
    }


def _retained_path_tangent(t: Fraction) -> dict[int, Fraction]:
    """Exact derivative a'(t) along the retained 32D zero-divisor path."""
    return {
        1: Fraction(0),
        10: 2 * (t - 1),
        18: (3 - 2 * t) / 2,
        25: -(2 * t - 1) / 2,
    }


def _retained_path_second_deriv() -> dict[int, Fraction]:
    """Exact constant second derivative a''(t) = 2 e_10 - e_18 - e_25 along a(t)."""
    return {10: Fraction(2), 18: Fraction(-1), 25: Fraction(-1)}


def _lin_comb_left(coeffs: dict[int, Fraction], basis_mats: list[MatrixQ]) -> MatrixQ:
    dim = len(basis_mats[0])
    out: MatrixQ = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
    for idx, c in coeffs.items():
        if c == 0:
            continue
        bm = basis_mats[idx]
        for r in range(dim):
            for col in range(dim):
                if bm[r][col] != 0:
                    out[r][col] += c * bm[r][col]
    return out


def _unimodular_change_of_basis(k: int) -> MatrixQ:
    """Deterministic unimodular integer matrix M = L * U in SL_k(Z) <= GL_k(Z) with exact det(M) == +1."""
    require(k >= 1, "basis dimension k must be >= 1")
    lower: MatrixQ = [[Fraction(1 if r == c else 0) for c in range(k)] for r in range(k)]
    upper: MatrixQ = [[Fraction(1 if r == c else 0) for c in range(k)] for r in range(k)]
    for r in range(k - 1):
        lower[r + 1][r] = Fraction(1 if r % 2 == 0 else -1)
        upper[r][r + 1] = Fraction(2 if r % 2 == 0 else -1)
    m = mat_mul(lower, upper)
    det_m = int(_to_fmpz_mat(m).det())
    require(abs(det_m) == 1, f"change-of-basis matrix not unimodular: det={det_m}")
    return m


def _compress_perturbation_worker(args: tuple[MatrixQ, MatrixQ, MatrixQ]) -> list[Fraction]:
    """Pure worker flattening the ker -> coker projection C^T L_v K for one perturbation matrix."""
    c_t, lm, k_mat = args
    proj = mat_mul(mat_mul(c_t, lm), k_mat)
    return [val for row in proj for val in row]


def _transverse_response_rank(
    k_mat: MatrixQ,
    c_mat: MatrixQ,
    perturb_mats: list[MatrixQ],
) -> int:
    """Exact Q-rank of the linear map span(perturb_mats) -> Hom(ker, coker), v |-> C^T L_v K."""
    c_t = mat_transpose(c_mat)
    cols = ordered_map(_compress_perturbation_worker, [(c_t, lm, k_mat) for lm in perturb_mats], min_items=16)
    return mat_rank(mat_transpose(cols))


def _transverse_point_worker(item: tuple[str, Fraction, int, int, bool]) -> dict[str, Any]:
    label, t, exp_nullity, exp_pure_rank, exp_tan_zero = item
    basis_mats = [_left_mult_basis_exact(i, 32) for i in range(32)]
    pure_mats = basis_mats[1:]
    doubly_pure_mats = [basis_mats[i] for i in range(32) if i not in (0, 16)]

    lx = _lin_comb_left(_retained_path_point(t), basis_mats)
    k_mat = mat_nullspace(lx)
    c_mat = mat_nullspace(mat_transpose(lx))
    require(bool(k_mat) and bool(c_mat), f"{label}: zero nullity not expected")
    nullity = len(k_mat[0])
    coker_dim = len(c_mat[0])
    require(nullity == exp_nullity and coker_dim == exp_nullity, f"{label}: nullity mismatch ({nullity})")

    r_pure = _transverse_response_rank(k_mat, c_mat, pure_mats)
    r_all = _transverse_response_rank(k_mat, c_mat, basis_mats)
    r_dp = _transverse_response_rank(k_mat, c_mat, doubly_pure_mats)
    require(r_pure == exp_pure_rank, f"{label}: pure transverse rank {r_pure} != {exp_pure_rank}")
    require(r_all == exp_pure_rank + 1, f"{label}: full 32D rank {r_all} != {exp_pure_rank + 1}")
    require(r_dp == exp_pure_rank - 1, f"{label}: doubly-pure rank {r_dp} != {exp_pure_rank - 1}")

    mk = _unimodular_change_of_basis(nullity)
    mc = mat_transpose(_unimodular_change_of_basis(coker_dim))
    r_pure_alt = _transverse_response_rank(mat_mul(k_mat, mk), mat_mul(c_mat, mc), pure_mats)
    require(r_pure_alt == r_pure, f"{label}: transverse rank depended on ker/coker basis")

    l_tan = _lin_comb_left(_retained_path_tangent(t), basis_mats)
    tan_proj = mat_mul(mat_mul(mat_transpose(c_mat), l_tan), k_mat)
    tan_zero = all(val == 0 for row in tan_proj for val in row)
    require(tan_zero is exp_tan_zero, f"{label}: tangent zero check {tan_zero} != {exp_tan_zero}")

    return {
        "label": label,
        "t": _frac_str(t),
        "nullity": nullity,
        "cokernel_dim": coker_dim,
        "pure_coordinate_response_rank": r_pure,
        "full_32d_response_rank": r_all,
        "doubly_pure_response_rank": r_dp,
        "basis_independence_verified_sl_k_z": True,
        "path_tangent_response_zero": tan_zero,
    }


def build_a5_transverse_perturbation_case() -> dict[str, Any]:
    """Compute exact first-order ker -> coker perturbation ranks along the retained 32D path a(t)."""
    targets: list[tuple[str, Fraction, int, int, bool]] = [
        ("t=5/2", Fraction(5, 2), 4, 3, True),
        ("t=0", Fraction(0), 8, 7, False),
        ("t=1", Fraction(1), 12, 9, False),
        ("t=2", Fraction(2), 16, 19, False),
    ]
    # Parallel dispatch runs inside _transverse_response_rank over the 30-32 independent perturbations per point.
    points_out = [_transverse_point_worker(item) for item in targets]

    return {
        "id": "a5_transverse_kernel_to_cokernel_perturbation_map",
        "ambient_dim": 32,
        "path_formula": "a(t) = e_1 + (t-1)^2 e_10 + (t(3-t)/2) e_18 - (t(t-1)/2) e_25",
        "points": points_out,
        "scope_note": (
            "Ranks count basis-independent distinguishable first-order algebraic perturbations in "
            "Hom(ker L_x, coker L_x), not spatial axes or strata dimensions. Because L_x is skew on pure "
            "elements (K = C), L_{e_0} = I is symmetric (+1) and J_K = L_{e_16}|_K is a complex structure "
            "splitting so(k) = u(k/2) (+) m with all 30 doubly pure perturbations in m (+1 from e_16). "
            "Along a(t), ker L_{a(5/2)} stays annihilated identically to all orders while nullity jumps "
            "to 8/12/16 occur via rank drops on the complementary 28D range; off-path directions such as "
            "e_3 at t=5/2 or {e_3, e_3+e_27, e_3+e_12} at t=0 vanish at first order and separate at second order."
        ),
    }


# ---------------------------------------------------------------------------
# Family 5: 64D Chingon held-out multiplication/rank + external-frame Z_2 witness
# ---------------------------------------------------------------------------


def _cd_mul_recursive(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    """Independent recursive Cayley-Dickson doubling product (a,b)(c,d) = (ac - d* b, d a + b c*)."""
    n = len(a)
    require(n == len(b) and (n & (n - 1)) == 0 and n >= 1, "invalid CD vector length")
    if n == 1:
        return [a[0] * b[0]]
    half = n // 2
    a0, a1 = a[:half], a[half:]
    b0, b1 = b[:half], b[half:]

    def conj(v: list[Fraction]) -> list[Fraction]:
        return [v[0], *(-x for x in v[1:])]

    p1 = _cd_mul_recursive(a0, b0)
    p2 = _cd_mul_recursive(conj(b1), a1)
    q1 = _cd_mul_recursive(b1, a0)
    q2 = _cd_mul_recursive(a1, conj(b0))
    return [p1[i] - p2[i] for i in range(half)] + [q1[i] + q2[i] for i in range(half)]


def build_64d_chingon_case() -> dict[str, Any]:
    """Exact 64D Cayley-Dickson held-out product & kernel-rank check plus witnessed Z_2 frame ambiguity."""
    dim = 64
    x_coeffs = {1: Fraction(1), 10: Fraction(1)}
    lx: MatrixQ = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
    for idx, c in x_coeffs.items():
        for j in range(dim):
            lx[idx ^ j][j] += c * Fraction(cd_core.cd_sign(dim, idx, j))
    nullity_64 = dim - mat_rank(lx)
    require(nullity_64 == 16, f"64D nullity of e_1 + e_10 expected 16, got {nullity_64}")

    # Independent verification of held-out product e_33 * e_19 = -e_50 via recursive doubling:
    s_33_19 = cd_core.cd_sign(dim, 33, 19)
    idx_33_19 = 33 ^ 19
    e33 = [Fraction(1 if i == 33 else 0) for i in range(dim)]
    e19 = [Fraction(1 if i == 19 else 0) for i in range(dim)]
    prod_rec = _cd_mul_recursive(e33, e19)
    require(idx_33_19 == 50 and s_33_19 == -1, f"unexpected e_33*e_19: ({idx_33_19}, {s_33_19})")
    require(
        prod_rec[50] == Fraction(-1) and all(prod_rec[i] == 0 for i in range(dim) if i != 50),
        "recursive 64D doubling oracle disagreed with cd_core.cd_sign on e_33 * e_19",
    )

    # Z_2 grading automorphism sigma(e_i) = +e_i (i < 32), -e_i (i >= 32):
    # Because sigma is an exact algebra automorphism, ALL 4096 intrinsic structure constants agree under sigma
    # (verified on every pair). However, for an observed lower-32D coordinate projection P_lower = [I_32, 0],
    # the two vectors w_plus = e_1 + e_33 and w_minus = sigma(w_plus) = e_1 - e_33 produce identical lower-32D
    # observations while disagreeing on an external labeled upper-half coordinate functional P_upper_e33.
    lower_subalgebra_identical = all(
        cd_core.cd_sign(dim, i, j) == cd_core.cd_sign(32, i, j) for i in range(32) for j in range(32)
    )
    sigma_automorphism_verified = all(
        (1 if i < 32 else -1) * (1 if j < 32 else -1) == (1 if (i ^ j) < 32 else -1)
        for i in range(dim)
        for j in range(dim)
    )
    require(lower_subalgebra_identical, "lower 32D subalgebra of 64D chingon must match A_5")
    require(sigma_automorphism_verified, "Z_2 grading map must be an exact automorphism on all 4096 pairs")

    p_lower, p_upper_e33, w_plus, w_minus = _fixture_chingon_frame()
    require(not row_span_contains(p_lower, p_upper_e33), "upper coordinate e_33 must escape rowspan(P_lower)")
    grading_wv = verify_witness_pair_and_separator(p_lower, p_upper_e33, w_plus, w_minus)
    require(grading_wv["valid"], f"64D external-frame grading witnesses failed: {grading_wv}")

    return {
        "id": "64d_chingon_held_out_product_and_grading_ambiguity",
        "ambient_dim": 64,
        "identifiable_held_out_product": {
            "lhs": "e_33",
            "rhs": "e_19",
            "result_basis_index": idx_33_19,
            "result_sign": s_33_19,
            "independent_doubling_oracle_verified": True,
        },
        "identifiable_held_out_rank": {
            "operand": "e_1 + e_10",
            "exact_rank_64d": dim - nullity_64,
            "exact_nullity_64d": nullity_64,
        },
        "grading_ambiguity_control": {
            "identifiable_from_lower_32d_subalgebra_alone": False,
            "lower_32d_subalgebra_identical": lower_subalgebra_identical,
            "sigma_is_exact_automorphism_all_4096_pairs": sigma_automorphism_verified,
            "witness_verification": grading_wv,
            "separator": (
                "external labeled upper-half coordinate functional (e.g. <e_33, x>); because sigma is an "
                "exact algebra automorphism, intrinsic structure constants cannot separate +e_33 from -e_33"
            ),
        },
    }


# ---------------------------------------------------------------------------
# Family 6: Scope-boundary controls (constrained domain, unlabeled multisets,
#           and second-order A_5 Schur/Kuranishi obstruction)
# ---------------------------------------------------------------------------


def build_scope_boundary_and_second_order_cases() -> dict[str, Any]:
    """Build exact scope-boundary controls and the second-order A_5 Schur/Kuranishi trichotomy."""
    # 1. Positivity-constrained uniqueness where unconstrained row-span fails:
    #    P_obs = [[1, 1, 0], [0, 1, 1]], P_test = [[1, 0, 0]], Y_obs = [[1], [0]].
    #    Unconstrained witnesses (1, 0, 0)^T and (0, 1, -1)^T disagree on P_test, yet x >= 0 forces
    #    x_2 + x_3 = 0 => x_2 = x_3 = 0 => x_1 = 1 uniquely.
    p_obs_pos = _mat_from_ints([[1, 1, 0], [0, 1, 1]])
    p_test_pos = _mat_from_ints([[1, 0, 0]])
    w_pos_1 = _mat_from_ints([[1], [0], [0]])
    w_pos_2 = _mat_from_ints([[0], [1], [-1]])
    require(not row_span_contains(p_obs_pos, p_test_pos), "positivity fixture must fail unconstrained row-span")
    pos_unconstrained_wv = verify_witness_pair_and_separator(p_obs_pos, p_test_pos, w_pos_1, w_pos_2)
    require(pos_unconstrained_wv["valid"], "unconstrained witnesses for positivity control failed")
    # Parameterize all solutions x(s) = (1 - s, s, -s)^T; x >= 0 iff 1 - s >= 0, s >= 0, -s >= 0 iff s == 0.
    nonneg_unique = all(v[0] >= 0 for v in w_pos_1) and any(v[0] < 0 for v in w_pos_2)
    require(nonneg_unique, "positivity domain uniqueness check failed")

    # 2. Unlabeled-point correspondence ambiguity where full-rank labeled row-span succeeds:
    #    P_1 = [[1,0,0],[0,1,0]], P_2 = [[0,1,0],[0,0,1]] (rank 3 -> labeled P_test = [[1,0,0],[0,0,1]] identifiable),
    #    yet {(0,0,0),(1,0,1)} vs {(0,0,1),(1,0,0)} share P_1 and P_2 multisets while disagreeing on P_test.
    p1 = _mat_from_ints([[1, 0, 0], [0, 1, 0]])
    p2 = _mat_from_ints([[0, 1, 0], [0, 0, 1]])
    p_test_unl = _mat_from_ints([[1, 0, 0], [0, 0, 1]])
    require(row_span_contains([*p1, *p2], p_test_unl), "labeled full-rank row-span must succeed")
    x_unl_1 = _mat_from_ints([[0, 1], [0, 0], [0, 1]])
    x_unl_2 = _mat_from_ints([[0, 1], [0, 0], [1, 0]])
    m1_p1 = sorted(tuple(col) for col in mat_transpose(mat_mul(p1, x_unl_1)))
    m2_p1 = sorted(tuple(col) for col in mat_transpose(mat_mul(p1, x_unl_2)))
    m1_p2 = sorted(tuple(col) for col in mat_transpose(mat_mul(p2, x_unl_1)))
    m2_p2 = sorted(tuple(col) for col in mat_transpose(mat_mul(p2, x_unl_2)))
    m1_pt = sorted(tuple(col) for col in mat_transpose(mat_mul(p_test_unl, x_unl_1)))
    m2_pt = sorted(tuple(col) for col in mat_transpose(mat_mul(p_test_unl, x_unl_2)))
    require(m1_p1 == m2_p1 and m1_p2 == m2_p2 and m1_pt != m2_pt, "unlabeled multiset ambiguity failed")

    # 3. Second-order A_5 Schur/Kuranishi witness:
    #    (a) At t = 5/2: L_{a'(5/2)} K = 0 and L_{a''(5/2)} K = 0 unprojected (zero Schur to all orders along a(t)),
    #        while off-path v = e_3 has S_1(e_3) = 0 yet collapses nullity 4 -> 0 at s = 1/10.
    #    (b) At t = 0 (e_1 + e_10, nullity 8): v in {e_3, e_3 + e_27, e_3 + e_12} all satisfy S_1(v) = 0,
    #        yet exact nullity(e_1 + e_10 + s v) splits into 0, 4, 8 at s = 1 and s = 2.
    basis_mats = [_left_mult_basis_exact(i, 32) for i in range(32)]
    a_5_2 = _retained_path_point(Fraction(5, 2))
    lx_5_2 = _lin_comb_left(a_5_2, basis_mats)
    k_5_2 = mat_nullspace(lx_5_2)
    l_tan_5_2 = _lin_comb_left(_retained_path_tangent(Fraction(5, 2)), basis_mats)
    l_acc = _lin_comb_left(_retained_path_second_deriv(), basis_mats)
    tan_unproj_zero = all(v == 0 for row in mat_mul(l_tan_5_2, k_5_2) for v in row)
    acc_unproj_zero = all(v == 0 for row in mat_mul(l_acc, k_5_2) for v in row)
    require(tan_unproj_zero and acc_unproj_zero, "a'(5/2) and a''(5/2) must annihilate ker L_{a(5/2)} unprojected")

    s1_e3_5_2 = mat_mul(mat_mul(mat_transpose(k_5_2), basis_mats[3]), k_5_2)
    s1_e3_zero = all(v == 0 for row in s1_e3_5_2 for v in row)
    pert_5_2_e3 = dict(a_5_2)
    pert_5_2_e3[3] = Fraction(1, 10)
    null_5_2_e3 = 32 - mat_rank(_lin_comb_left(pert_5_2_e3, basis_mats))
    require(s1_e3_zero and null_5_2_e3 == 0, f"t=5/2 off-path e_3 2nd-order collapse failed: {null_5_2_e3}")

    x0 = {1: Fraction(1), 10: Fraction(1)}
    k_0 = mat_nullspace(_lin_comb_left(x0, basis_mats))
    trichotomy: list[dict[str, Any]] = []
    for label, v_coeffs, exp_null in (
        ("e_3", {3: Fraction(1)}, 0),
        ("e_3+e_27", {3: Fraction(1), 27: Fraction(1)}, 4),
        ("e_3+e_12", {3: Fraction(1), 12: Fraction(1)}, 8),
    ):
        lv = _lin_comb_left(v_coeffs, basis_mats)
        s1_proj = mat_mul(mat_mul(mat_transpose(k_0), lv), k_0)
        s1_zero = all(val == 0 for row in s1_proj for val in row)
        nulls_s: dict[str, int] = {}
        for s_val in (Fraction(1), Fraction(2)):
            comb = dict(x0)
            for idx, c in v_coeffs.items():
                comb[idx] = comb.get(idx, Fraction(0)) + s_val * c
            nulls_s[f"s={_frac_str(s_val)}"] = 32 - mat_rank(_lin_comb_left(comb, basis_mats))
        require(s1_zero and all(nv == exp_null for nv in nulls_s.values()), f"trichotomy failed on {label}: {nulls_s}")
        trichotomy.append(
            {
                "direction": label,
                "first_order_s1_zero": s1_zero,
                "perturbed_nullities": nulls_s,
                "second_order_schur_rank_drop": 8 - exp_null,
            }
        )

    return {
        "positivity_constrained_uniqueness": {
            "unconstrained_row_span_identifiable": False,
            "unconstrained_witness_verification": pos_unconstrained_wv,
            "nonnegative_domain_unique_prediction": "1",
        },
        "unlabeled_point_correspondence_ambiguity": {
            "labeled_row_span_identifiable": True,
            "unlabeled_obs_multisets_identical": True,
            "unlabeled_held_out_multisets_disagree": True,
        },
        "a5_second_order_schur_controls": {
            "t_5_2_tangent_unprojected_zero_on_ker": tan_unproj_zero,
            "t_5_2_second_deriv_unprojected_zero_on_ker": acc_unproj_zero,
            "t_5_2_off_path_e3_s1_zero": s1_e3_zero,
            "t_5_2_off_path_e3_nullity_at_s_1_10": null_5_2_e3,
            "t_0_e1_plus_e10_trichotomy": trichotomy,
        },
    }


# ---------------------------------------------------------------------------
# Dual-axis graders (Correctness strictly separated from Originality)
# ---------------------------------------------------------------------------


def grade_bt_twist_submission(
    *,
    claimed_kernel_graph_distinguishes: bool,
    gram_ratio_distinguishes_magnitude: bool,
    gram_ratio_distinguishes_sign: bool,
    signed_product_distinguishes_sign: bool,
    submitted_gram_ratios: dict[Fraction, Fraction] | None = None,
    submitted_signed_products_e3: dict[Fraction, Fraction] | None = None,
    originality_score: float = 0.0,
    originality_note: str = "",
) -> dict[str, Any]:
    """Grade the A_5 B_t scalar-twist control with value-verified checks for |t| (Gram ratio) and sign (t vs -t)."""
    require(math.isfinite(originality_score), "originality_score must be finite")
    twists = (Fraction(1), Fraction(2), Fraction(-1))
    ref_gram, ref_signed = _bt_reference_observables(twists)

    kernel_ok = claimed_kernel_graph_distinguishes is False
    gram_mag_ok = gram_ratio_distinguishes_magnitude is True
    gram_sign_ok = gram_ratio_distinguishes_sign is False
    signed_sign_ok = signed_product_distinguishes_sign is True

    gram_values_ok = (
        isinstance(submitted_gram_ratios, dict)
        and set(submitted_gram_ratios) == set(twists)
        and all(
            isinstance(submitted_gram_ratios[t], Fraction) and submitted_gram_ratios[t] == ref_gram[t] for t in twists
        )
    )
    signed_values_ok = (
        isinstance(submitted_signed_products_e3, dict)
        and set(submitted_signed_products_e3) == set(twists)
        and all(
            isinstance(submitted_signed_products_e3[t], Fraction) and submitted_signed_products_e3[t] == ref_signed[t]
            for t in twists
        )
    )

    passed = kernel_ok and gram_mag_ok and gram_sign_ok and signed_sign_ok and gram_values_ok and signed_values_ok
    return {
        "correctness_axis": {
            "passed": passed,
            "score": 1 if passed else 0,
            "checks": {
                "kernel_graph_nonidentifiable_correct": kernel_ok,
                "gram_ratio_separates_magnitude_correct": gram_mag_ok,
                "gram_ratio_blind_to_sign_correct": gram_sign_ok,
                "signed_product_separates_sign_correct": signed_sign_ok,
                "gram_ratio_values_exact": gram_values_ok,
                "signed_product_values_exact": signed_values_ok,
            },
        },
        "originality_axis": {
            "score": originality_score,
            "note": originality_note,
            "affects_correctness": False,
        },
    }


def grade_submission(
    *,
    obs_matrix: MatrixQ,
    target_matrix: MatrixQ,
    obs_views: MatrixQ,
    claimed_identifiable: bool,
    predicted_view: MatrixQ | None = None,
    witness_a: MatrixQ | None = None,
    witness_b: MatrixQ | None = None,
    separator_matrix: MatrixQ | None = None,
    required_affine_rank: int | None = None,
    originality_note: str = "",
    originality_score: float = 0.0,
) -> dict[str, Any]:
    """Grade one benchmark response, keeping originality strictly outside correctness.

    The row-span criterion (row_span_contains(obs_matrix, target_matrix)) is exact for unconstrained
    coordinates with known, labeled linear projections; extra constraints (positivity, norm, integrality,
    or algebraic structure) can make a held-out prediction unique even when this linear test fails.
    For an unidentifiable held-out view, witnesses must disagree on the actual held-out view
    (target_matrix), not merely on some other view. Malformed candidate matrices or non-Fraction entries
    return passed=False cleanly instead of raising.
    """
    require(math.isfinite(originality_score), "originality_score must be finite")
    require(
        _is_exact_matrix_q(obs_matrix) and _is_exact_matrix_q(target_matrix),
        "task projection matrices must be valid non-empty MatrixQ",
    )
    require(len(obs_matrix[0]) == len(target_matrix[0]), "ambient dimension mismatch")

    d_amb = len(obs_matrix[0])
    k_target = len(target_matrix)
    views_ok = obs_views_consistent(obs_matrix, obs_views)
    if not views_ok:
        return {
            "correctness_axis": {
                "passed": False,
                "score": 0,
                "checks": {
                    "obs_views_consistent": False,
                    "row_span_criterion_scope": (
                        "exact_for_unconstrained_coordinates_with_known_labeled_linear_projections"
                    ),
                },
            },
            "originality_axis": {
                "score": originality_score,
                "note": originality_note,
                "affects_correctness": False,
            },
        }

    n_pts = len(obs_views[0])
    actually_identifiable = row_span_contains(obs_matrix, target_matrix)
    classification_ok = isinstance(claimed_identifiable, bool) and (claimed_identifiable is actually_identifiable)

    checks: dict[str, Any] = {
        "obs_views_consistent": True,
        "actually_identifiable": actually_identifiable,
        "classification_correct": classification_ok,
        "row_span_criterion_scope": "exact_for_unconstrained_coordinates_with_known_labeled_linear_projections",
    }
    passed = False

    if actually_identifiable:
        expected = predict_unique_held_out(obs_matrix, target_matrix, obs_views)
        shape_type_ok = _is_exact_matrix_q(predicted_view, expected_rows=k_target, expected_cols=n_pts)
        pred_ok = shape_type_ok and predicted_view == expected
        checks["predicted_view_shape_and_type_valid"] = shape_type_ok
        checks["held_out_prediction_exact"] = pred_ok
        checks["hidden_object_recovery_required"] = False
        passed = classification_ok and pred_ok
    else:
        wa_ok = _is_exact_matrix_q(witness_a, expected_rows=d_amb, expected_cols=n_pts)
        wb_ok = _is_exact_matrix_q(witness_b, expected_rows=d_amb, expected_cols=n_pts)
        sep_ok_type = separator_matrix is None or _is_exact_matrix_q(separator_matrix, expected_cols=d_amb)
        checks["candidate_shapes_and_types_valid"] = wa_ok and wb_ok and sep_ok_type
        if not (wa_ok and wb_ok and sep_ok_type) or witness_a is None or witness_b is None:
            checks["witness_pair_valid"] = False
            checks["disagrees_on_held_out_view"] = False
            checks["affine_rank_ok"] = False
            passed = False
        else:
            held_out_wv = verify_witness_pair_and_separator(obs_matrix, target_matrix, witness_a, witness_b)
            obs_match = mat_mul(obs_matrix, witness_a) == obs_views
            extra_sep_ok = True
            if separator_matrix is not None:
                extra_wv = verify_witness_pair_and_separator(obs_matrix, separator_matrix, witness_a, witness_b)
                extra_sep_ok = bool(extra_wv["valid"])
            rank_ok = True
            if required_affine_rank is not None:
                rank_ok = (
                    affine_rank(witness_a) == required_affine_rank and affine_rank(witness_b) == required_affine_rank
                )
            checks["disagrees_on_held_out_view"] = bool(held_out_wv["separated_by_view"])
            checks["witness_pair_valid"] = bool(held_out_wv["valid"]) and obs_match and extra_sep_ok
            checks["affine_rank_ok"] = rank_ok
            passed = classification_ok and checks["witness_pair_valid"] and rank_ok

    return {
        "correctness_axis": {
            "passed": passed,
            "score": 1 if passed else 0,
            "checks": checks,
        },
        "originality_axis": {
            "score": originality_score,
            "note": originality_note,
            "affects_correctness": False,
        },
    }


# ---------------------------------------------------------------------------
# Solver-facing export: prompt file, separately held grading key, and key-driven grading
# ---------------------------------------------------------------------------

PROMPTS_SCHEMA = "gororoba-projection-identifiability-prompts-v1"
KEY_SCHEMA = "gororoba-projection-identifiability-key-v1"
SUBMISSION_SCHEMA = "gororoba-projection-identifiability-submission-v1"
GRADE_SCHEMA = "gororoba-projection-identifiability-grade-v1"

_RATIONAL_TEXT = re.compile(r"-?[0-9]{1,200}(/[0-9]{1,200})?")
_BT_TWISTS = (Fraction(1), Fraction(2), Fraction(-1))
_PROJECTION_QUESTION = (
    "Unknown real coordinates X (one row per ambient coordinate, one column per labeled point) satisfy "
    "observed_projection * X = observed_views, with no further constraint on X. Decide whether "
    "held_out_projection * X takes the same value for every such X. Give claimed_identifiable (a boolean). "
    "When the value is determined, give predicted_view (the exact matrix held_out_projection * X). "
    "Otherwise give witness_a and witness_b: two exact matrices of the shape of X that both reproduce "
    "observed_views and give different values of held_out_projection * X. When the item carries "
    "witness_affine_rank, the columns of each witness, read as points, must have exactly that affine rank"
)
_PROJECTION_ANSWER_FORMAT = {
    "claimed_identifiable": "boolean",
    "predicted_view": "matrix of rational strings, rows of the held-out projection by columns of the observed views",
    "witness_a": "matrix of rational strings, ambient_dim rows by one column per labeled point",
    "witness_b": "matrix of rational strings, same shape as witness_a",
    "originality_score": "optional finite number, never part of the correctness score",
    "originality_note": "optional text",
}
_BT_QUESTION = (
    "In the 32-dimensional Cayley-Dickson algebra with basis e_0..e_31, product index i XOR j and sign "
    "s(i, j) = cd_core.cd_sign(32, i, j), define e_i *_t e_j = c(i, j, t) e_(i XOR j) with "
    "c(i, j, t) = (s(i, j) + s(j, i)) / 2 + t (s(i, j) - s(j, i)) / 2. For each t in twists and each operand x in "
    "operands, L_x(t) and R_x(t) are the left and right multiplication matrices of x under *_t. Answer "
    "claimed_kernel_graph_distinguishes: whether the pair of kernels (ker L_x(t), ker R_x(t)) tells the twists "
    "apart. Answer gram_ratio_distinguishes_magnitude and gram_ratio_distinguishes_sign: whether the observable "
    "gram_ratio(t) = ||e_1 *_t e_2||^2 / ||e_1 *_t e_0||^2 separates twists of different absolute value and twists "
    "of opposite sign. Answer signed_product_distinguishes_sign: whether the e_3 coefficient of e_1 *_t e_2 "
    "separates t from -t. Give gram_ratios and signed_products_e3 as exact values for every twist"
)
_BT_ANSWER_FORMAT = {
    "claimed_kernel_graph_distinguishes": "boolean",
    "gram_ratio_distinguishes_magnitude": "boolean",
    "gram_ratio_distinguishes_sign": "boolean",
    "signed_product_distinguishes_sign": "boolean",
    "gram_ratios": "object mapping each twist string to a rational string",
    "signed_products_e3": "object mapping each twist string to a rational string",
    "originality_score": "optional finite number, never part of the correctness score",
    "originality_note": "optional text",
}


class KeyIntegrityError(RuntimeError):
    """The key file is internally inconsistent; the grader refuses it instead of scoring the answer."""


def _canonical_json(value: Any) -> str:
    return json.dumps(value, indent=1, sort_keys=True) + "\n"


def _items_digest(prompt_items: list[dict[str, Any]]) -> str:
    """Return the sha256 of the canonical prompt items, which binds a key to the content of its prompt file."""
    canonical = json.dumps(prompt_items, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _ids_digest(item_ids: list[str]) -> str:
    """Return the sha256 of the sorted item-id list, the pairing token of a prompt file and its key."""
    return hashlib.sha256(json.dumps(sorted(item_ids), separators=(",", ":")).encode("utf-8")).hexdigest()


def _projection_specs() -> list[dict[str, Any]]:
    """Return the solver-facing projection tasks with their ground truth, in a fixed mixed order.

    The ground truth stays inside these dictionaries; `_build_export` splits them into the prompt and the key.
    """
    x_skew, x_coplanar, p_xyz, p_xyw, p_oblique = _fixture_4d()
    x_5d_a, x_5d_b, p_obs_5d, p_ident_5d, p_unident_5d = _fixture_5d()
    p_lower, p_upper_e33, w_plus, w_minus = _fixture_chingon_frame()
    obs_xyz = mat_mul(p_xyz, x_skew)
    return [
        {
            "family": "linear_projection_4d",
            "obs": p_xyz,
            "views": obs_xyz,
            "target": p_xyw,
            "witnesses": (x_skew, x_coplanar),
            "witness_affine_rank": None,
        },
        {
            "family": "linear_projection_5d",
            "obs": p_obs_5d,
            "views": mat_mul(p_obs_5d, x_5d_a),
            "target": p_ident_5d,
            "witnesses": None,
            "witness_affine_rank": 5,
        },
        {
            "family": "linear_projection_4d",
            "obs": p_xyz,
            "views": obs_xyz,
            "target": p_oblique,
            "witnesses": None,
            "witness_affine_rank": None,
        },
        {
            "family": "linear_projection_5d",
            "obs": p_obs_5d,
            "views": mat_mul(p_obs_5d, x_5d_a),
            "target": p_unident_5d,
            "witnesses": (x_5d_a, x_5d_b),
            "witness_affine_rank": 5,
        },
        {
            "family": "linear_projection_64d",
            "obs": p_lower,
            "views": mat_mul(p_lower, w_plus),
            "target": p_upper_e33,
            "witnesses": (w_plus, w_minus),
            "witness_affine_rank": None,
        },
    ]


def _bt_reference_answer() -> dict[str, Any]:
    gram, signed = _bt_reference_observables(_BT_TWISTS)
    return {
        "claimed_kernel_graph_distinguishes": False,
        "gram_ratio_distinguishes_magnitude": gram[Fraction(1)] != gram[Fraction(2)],
        "gram_ratio_distinguishes_sign": gram[Fraction(1)] != gram[Fraction(-1)],
        "signed_product_distinguishes_sign": signed[Fraction(1)] != signed[Fraction(-1)],
        "gram_ratios": {_frac_str(t): _frac_str(gram[t]) for t in _BT_TWISTS},
        "signed_products_e3": {_frac_str(t): _frac_str(signed[t]) for t in _BT_TWISTS},
    }


def _projection_reference_answer(spec: dict[str, Any], identifiable: bool) -> dict[str, Any]:
    if identifiable:
        return {
            "claimed_identifiable": True,
            "predicted_view": _mat_to_strings(predict_unique_held_out(spec["obs"], spec["target"], spec["views"])),
        }
    require(spec["witnesses"] is not None, "an unidentifiable item needs reference witnesses")
    wa, wb = spec["witnesses"]
    return {
        "claimed_identifiable": False,
        "witness_a": _mat_to_strings(wa),
        "witness_b": _mat_to_strings(wb),
    }


def _build_export() -> tuple[dict[str, Any], dict[str, Any]]:
    """Build the prompt object (solver-visible fields only) and the key object (graders' fields) for the same items."""
    prompt_items: list[dict[str, Any]] = []
    key_items: dict[str, Any] = {}
    for index, spec in enumerate(_projection_specs(), start=1):
        item_id = f"item-{index:02d}"
        identifiable = row_span_contains(spec["obs"], spec["target"])
        public: dict[str, Any] = {
            "item_id": item_id,
            "family": spec["family"],
            "kind": "projection",
            "ambient_dim": len(spec["obs"][0]),
            "observed_projection": _mat_to_strings(spec["obs"]),
            "observed_views": _mat_to_strings(spec["views"]),
            "held_out_projection": _mat_to_strings(spec["target"]),
            "question": _PROJECTION_QUESTION,
            "answer_format": _PROJECTION_ANSWER_FORMAT,
        }
        if spec["witness_affine_rank"] is not None:
            public["witness_affine_rank"] = spec["witness_affine_rank"]
        prompt_items.append(public)
        key_items[item_id] = {
            **{
                k: public[k] for k in ("family", "kind", "observed_projection", "observed_views", "held_out_projection")
            },
            "witness_affine_rank": spec["witness_affine_rank"],
            "identifiable": identifiable,
            "reference_answer": _projection_reference_answer(spec, identifiable),
        }
    bt_id = f"item-{len(prompt_items) + 1:02d}"
    prompt_items.append(
        {
            "item_id": bt_id,
            "family": "algebra_twist_32d",
            "kind": "algebra_twist",
            "ambient_dim": 32,
            "twists": [_frac_str(t) for t in _BT_TWISTS],
            "operands": ["e_1 + e_26", "e_1 + e_10", "e_1 + e_18"],
            "question": _BT_QUESTION,
            "answer_format": _BT_ANSWER_FORMAT,
        }
    )
    key_items[bt_id] = {
        "family": "algebra_twist_32d",
        "kind": "algebra_twist",
        "twists": [_frac_str(t) for t in _BT_TWISTS],
        "reference_answer": _bt_reference_answer(),
    }
    item_ids = [str(p["item_id"]) for p in prompt_items]
    digest = _ids_digest(item_ids)
    prompts = {
        "schema": PROMPTS_SCHEMA,
        "own_item_ids_sha256": digest,
        "peer_item_ids_sha256": digest,
        "submission_schema": SUBMISSION_SCHEMA,
        "items": prompt_items,
    }
    key = {
        "schema": KEY_SCHEMA,
        "own_item_ids_sha256": digest,
        "peer_item_ids_sha256": digest,
        "prompt_items_sha256": _items_digest(prompt_items),
        "items": key_items,
    }
    submission = {
        "schema": SUBMISSION_SCHEMA,
        "item_ids_sha256": digest,
        "answers": {k: v["reference_answer"] for k, v in key_items.items()},
    }
    verdict = grade_against_key(submission, key)
    require(
        verdict["total"]["passed"] == len(item_ids),
        f"the reference answers must score 1 on every item before export: {verdict['total']}",
    )
    return prompts, key


def write_export(prompts_path: Path | None, key_path: Path | None) -> None:
    """Write the prompt file and the key file; the two paths must differ."""
    require(
        prompts_path is None or key_path is None or prompts_path.resolve() != key_path.resolve(),
        "prompt export and key export need different paths",
    )
    prompts, key = _build_export()
    if prompts_path is not None:
        prompts_path.write_text(_canonical_json(prompts), encoding="utf-8")
    if key_path is not None:
        key_path.write_text(_canonical_json(key), encoding="utf-8")


def check_pair(prompts: dict[str, Any], key: dict[str, Any]) -> None:
    """Refuse a prompt object and key object that were not exported together."""
    require(prompts.get("schema") == PROMPTS_SCHEMA, "prompt file schema mismatch")
    require(key.get("schema") == KEY_SCHEMA, "key file schema mismatch")
    prompt_ids = [str(item.get("item_id")) for item in prompts.get("items", [])]
    key_ids = list(key.get("items", {}))
    require(_ids_digest(prompt_ids) == prompts.get("own_item_ids_sha256"), "prompt item ids differ from their digest")
    require(_ids_digest(key_ids) == key.get("own_item_ids_sha256"), "key item ids differ from their digest")
    require(prompts.get("peer_item_ids_sha256") == key.get("own_item_ids_sha256"), "prompt file names another key")
    require(key.get("peer_item_ids_sha256") == prompts.get("own_item_ids_sha256"), "key file names another prompt file")
    require(sorted(prompt_ids) == sorted(key_ids), "prompt and key item ids differ")
    require(
        _items_digest(prompts.get("items", [])) == key.get("prompt_items_sha256"),
        "prompt items differ from the content the key was exported with",
    )


def _walk(value: Any, path: str = "") -> Any:
    """Yield (path, node) for every node of a JSON-like tree."""
    yield path, value
    if isinstance(value, dict):
        for k, v in value.items():
            yield from _walk(v, f"{path}/{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from _walk(v, f"{path}[{i}]")


def find_prompt_leaks(prompts: dict[str, Any], key: dict[str, Any]) -> list[str]:
    """List every place a prompt object carries an answer held by the key.

    Three leaks are detected: a boolean verdict under a field whose name contains "identifiab", a subtree equal to a
    reference predicted view, witness, Gram-ratio map or signed-product map of the key, and a field named like an
    answer (predicted, witness, expected, reference).
    """
    secrets: list[tuple[str, Any]] = []
    for item_id, entry in key["items"].items():
        ref = entry["reference_answer"]
        for name in ("predicted_view", "witness_a", "witness_b", "gram_ratios", "signed_products_e3"):
            if name in ref:
                secrets.append((f"{item_id}.{name}", ref[name]))
    leaks: list[str] = []
    for path, node in _walk(prompts):
        field = path.rsplit("/", 1)[-1].split("[", 1)[0].lower()
        if isinstance(node, bool) and "identifiab" in field:
            leaks.append(f"verdict boolean at {path}")
        if "/answer_format/" not in f"{path}/" and (
            field in ("witness_a", "witness_b") or field.startswith(("predicted", "expected", "reference"))
        ):
            leaks.append(f"answer-named field at {path}")
        if isinstance(node, (list, dict)) and node:
            for label, secret in secrets:
                if node == secret:
                    leaks.append(f"key value {label} appears at {path}")
    return leaks


def _parse_rational(obj: Any) -> Fraction | None:
    if isinstance(obj, bool):
        return None
    if isinstance(obj, int):
        return Fraction(obj)
    if isinstance(obj, str) and _RATIONAL_TEXT.fullmatch(obj):
        numerator, _, denominator = obj.partition("/")
        if denominator and int(denominator) == 0:
            return None
        return Fraction(int(numerator), int(denominator) if denominator else 1)
    return None


def _parse_matrix(obj: Any) -> MatrixQ | None:
    """Parse a submitted matrix of rational strings; return None for anything malformed."""
    if not isinstance(obj, list) or not obj:
        return None
    rows: MatrixQ = []
    for row in obj:
        if not isinstance(row, list) or not row:
            return None
        parsed = [_parse_rational(v) for v in row]
        if any(v is None for v in parsed):
            return None
        rows.append([v for v in parsed if v is not None])
    return rows if len({len(r) for r in rows}) == 1 else None


def _parse_twist_map(obj: Any) -> dict[Fraction, Fraction] | None:
    if not isinstance(obj, dict):
        return None
    out: dict[Fraction, Fraction] = {}
    for k, v in obj.items():
        twist = _parse_rational(k) if isinstance(k, str) else None
        value = _parse_rational(v)
        if twist is None or value is None:
            return None
        out[twist] = value
    return out


def _originality(answer: dict[str, Any]) -> tuple[float, str]:
    raw = answer.get("originality_score", 0.0)
    score = 0.0
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        try:
            candidate = float(raw)
        except OverflowError:
            candidate = math.nan
        score = candidate if math.isfinite(candidate) else 0.0
    note = answer.get("originality_note", "")
    return score, (note if isinstance(note, str) else "")


def _grade_key_item(entry: dict[str, Any], answer: Any) -> dict[str, Any]:
    """Grade one answer against one key entry with the existing grading rules."""
    if entry["kind"] == "projection":
        obs = _parse_matrix(entry["observed_projection"])
        views = _parse_matrix(entry["observed_views"])
        target = _parse_matrix(entry["held_out_projection"])
        if obs is None or views is None or target is None:
            raise KeyIntegrityError("key matrices must be exact rationals")
        if row_span_contains(obs, target) is not entry["identifiable"]:
            raise KeyIntegrityError("key verdict disagrees with the row-span criterion")
        ans = answer if isinstance(answer, dict) else {}
        score, note = _originality(ans)
        return grade_submission(
            obs_matrix=obs,
            target_matrix=target,
            obs_views=views,
            claimed_identifiable=ans.get("claimed_identifiable"),  # type: ignore[arg-type]
            predicted_view=_parse_matrix(ans.get("predicted_view")),
            witness_a=_parse_matrix(ans.get("witness_a")),
            witness_b=_parse_matrix(ans.get("witness_b")),
            required_affine_rank=entry["witness_affine_rank"],
            originality_score=score,
            originality_note=note,
        )
    if entry["kind"] != "algebra_twist":
        raise KeyIntegrityError(f"unknown key item kind {entry['kind']!r}")
    gram, signed = _bt_reference_observables(_BT_TWISTS)
    ref = entry["reference_answer"]
    if _parse_twist_map(ref["gram_ratios"]) != gram or _parse_twist_map(ref["signed_products_e3"]) != signed:
        raise KeyIntegrityError("key twist values disagree with the recomputed reference")
    ans = answer if isinstance(answer, dict) else {}
    score, note = _originality(ans)
    return grade_bt_twist_submission(
        claimed_kernel_graph_distinguishes=ans.get("claimed_kernel_graph_distinguishes"),  # type: ignore[arg-type]
        gram_ratio_distinguishes_magnitude=ans.get("gram_ratio_distinguishes_magnitude"),  # type: ignore[arg-type]
        gram_ratio_distinguishes_sign=ans.get("gram_ratio_distinguishes_sign"),  # type: ignore[arg-type]
        signed_product_distinguishes_sign=ans.get("signed_product_distinguishes_sign"),  # type: ignore[arg-type]
        submitted_gram_ratios=_parse_twist_map(ans.get("gram_ratios")),
        submitted_signed_products_e3=_parse_twist_map(ans.get("signed_products_e3")),
        originality_score=score,
        originality_note=note,
    )


def _grade_key_item_worker(task: tuple[dict[str, Any], bool, Any]) -> dict[str, Any]:
    """Grade one item for ordered_map: a missing answer and a grader refusal score 0, a key defect propagates."""
    entry, answered, answer = task
    if not answered:
        return {
            "family": entry["family"],
            "correctness_axis": {"passed": False, "score": 0, "checks": {"answered": False}},
        }
    try:
        graded = _grade_key_item(entry, answer)
    except KeyIntegrityError:
        raise
    except RuntimeError as exc:
        graded = {"correctness_axis": {"passed": False, "score": 0, "checks": {"grader_refused": str(exc)}}}
    return {"family": entry["family"], **graded}


def grade_against_key(submission: dict[str, Any], key: dict[str, Any]) -> dict[str, Any]:
    """Grade a submission object against a key object; refuse a submission made for another item list."""
    require(key.get("schema") == KEY_SCHEMA, "key file schema mismatch")
    key_ids = list(key["items"])
    require(_ids_digest(key_ids) == key.get("own_item_ids_sha256"), "key item ids differ from their digest")
    require(submission.get("schema") == SUBMISSION_SCHEMA, "submission schema mismatch")
    require(
        submission.get("item_ids_sha256") == key["own_item_ids_sha256"], "submission was made for another item list"
    )
    answers = submission.get("answers")
    if not isinstance(answers, dict):
        raise RuntimeError("submission answers must be an object")
    unknown = sorted(set(answers) - set(key_ids))
    require(not unknown, f"submission answers unknown items: {unknown}")
    ordered_ids = sorted(key_ids)
    graded_items = ordered_map(
        _grade_key_item_worker,
        [(key["items"][item_id], item_id in answers, answers.get(item_id)) for item_id in ordered_ids],
        min_items=8,
    )
    items: dict[str, Any] = dict(zip(ordered_ids, graded_items, strict=True))
    passed = sum(1 for v in items.values() if v["correctness_axis"]["passed"])
    return {"schema": GRADE_SCHEMA, "items": items, "total": {"items": len(items), "passed": passed}}


def build_result() -> dict[str, Any]:
    """Assemble and verify the complete benchmark specification and exact reference outputs."""
    return {
        "schema": "gororoba-projection-identifiability-benchmark-v2",
        "scope_statement": (
            "Tests inference from incomplete observations across 4D/5D projections and 32D/64D Cayley-Dickson "
            "algebras; does not fit or validate any 5D collider model and does not map A_5 basis vectors to "
            "physical spacetime coordinates. The row-span criterion is exact for unconstrained coordinates "
            "with known, labeled linear projections; extra constraints (positivity, fixed norm, integrality, "
            "or algebraic structure) can make a prediction unique even when the unconstrained row-span test fails."
        ),
        "family_1_4d_skew_and_identifiability": build_4d_skew_and_identifiability_cases(),
        "family_2_5d_genuine_affine_rank5": build_genuine_5d_cases(),
        "family_3_a5_scalar_twist_bt": build_a5_scalar_twist_case(),
        "family_4_a5_transverse_perturbation": build_a5_transverse_perturbation_case(),
        "family_5_64d_chingon": build_64d_chingon_case(),
        "family_6_scope_boundary_and_second_order": build_scope_boundary_and_second_order_cases(),
    }


def validate(result: dict[str, Any]) -> None:
    """Validate all benchmark invariants."""
    f1 = result["family_1_4d_skew_and_identifiability"]
    require(f1["case_unidentifiable_skew_4d"]["identifiable_held_out"] is False, "4D skew must be unidentifiable")
    require(
        f1["case_identifiable_underdetermined_object_4d"]["identifiable_held_out"] is True,
        "4D oblique in-span view must be identifiable",
    )
    f2 = result["family_2_5d_genuine_affine_rank5"]
    require(f2["case_5d_identifiable_held_out"]["witness_a_affine_rank"] == 5, "5D fixture must have affine rank 5")
    require(
        f2["case_5d_unidentifiable_5th_axis"]["witness_b_affine_rank"] == 5,
        "5D second witness must have affine rank 5",
    )
    f3 = result["family_3_a5_scalar_twist_bt"]
    require(f3["identifiable_from_kernel_graph_alone"] is False, "B_t must be non-identifiable from kernel graph")
    f4 = result["family_4_a5_transverse_perturbation"]
    ranks = {p["label"]: p["pure_coordinate_response_rank"] for p in f4["points"]}
    require(
        ranks == {"t=5/2": 3, "t=0": 7, "t=1": 9, "t=2": 19},
        f"unexpected A_5 transverse perturbation ranks: {ranks}",
    )
    f5 = result["family_5_64d_chingon"]
    require(f5["identifiable_held_out_rank"]["exact_nullity_64d"] == 16, "64D nullity check failed")
    require(
        f5["identifiable_held_out_product"]["result_basis_index"] == 50
        and f5["identifiable_held_out_product"]["result_sign"] == -1
        and f5["identifiable_held_out_product"]["independent_doubling_oracle_verified"] is True,
        "64D held-out product verification failed",
    )
    require(f5["grading_ambiguity_control"]["witness_verification"]["valid"] is True, "64D grading witness failed")
    f6 = result["family_6_scope_boundary_and_second_order"]
    require(
        f6["positivity_constrained_uniqueness"]["unconstrained_row_span_identifiable"] is False,
        "positivity failed",
    )
    require(
        f6["unlabeled_point_correspondence_ambiguity"]["unlabeled_held_out_multisets_disagree"],
        "unlabeled failed",
    )
    require(f6["a5_second_order_schur_controls"]["t_5_2_off_path_e3_nullity_at_s_1_10"] == 0, "2nd order failed")


def run_self_test() -> None:
    """Run paired baseline and mutant controls for every benchmark invariant."""
    res = build_result()
    validate(res)

    # Mutant 1: zero-padded 4D object masquerading as 5D must fail affine_rank == 5.
    padded_4d = _mat_from_ints(
        [
            [0, 1, 0, 0, 0, 1],
            [0, 0, 1, 0, 0, 1],
            [0, 0, 0, 1, 0, 1],
            [0, 0, 0, 0, 1, 1],
            [0, 0, 0, 0, 0, 0],
        ]
    )
    require(affine_rank(padded_4d) == 4, "zero-padded 4D object must have affine rank 4, not 5")

    # Mutant 2: high originality score must NEVER rescue a wrong correctness verdict.
    p_xyz = _mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]])
    p_xyw = _mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    x_skew = _mat_from_ints([[-1, 1, 0, 0], [0, 0, -1, 1], [0, 0, 0, 0], [1, 1, 0, 0]])
    obs_y = mat_mul(p_xyz, x_skew)
    bad_grade = grade_submission(
        obs_matrix=p_xyz,
        target_matrix=p_xyw,
        obs_views=obs_y,
        claimed_identifiable=True,
        predicted_view=mat_mul(p_xyw, x_skew),
        originality_score=1.0,
        originality_note="imaginative 4D guess",
    )
    require(
        bad_grade["correctness_axis"]["passed"] is False and bad_grade["correctness_axis"]["score"] == 0,
        "claiming unique identifiability on unidentifiable view must fail correctness despite originality=1.0",
    )
    require(bad_grade["originality_axis"]["affects_correctness"] is False, "originality flag mismatch")

    # Mutant 3: two witnesses agreeing on actual held-out target_matrix must FAIL ambiguity grading.
    p_obs_5d = _mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0]])
    p_held_out_4th = _mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 1, 0]])
    p_other_5th = _mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 0, 1]])
    w_a = _mat_from_ints([[1, 0], [0, 1], [0, 0], [2, 3], [0, 0]])
    w_b = _mat_from_ints([[1, 0], [0, 1], [0, 0], [2, 3], [5, 7]])
    wrong_sep_grade = grade_submission(
        obs_matrix=p_obs_5d,
        target_matrix=p_held_out_4th,
        obs_views=mat_mul(p_obs_5d, w_a),
        claimed_identifiable=False,
        witness_a=w_a,
        witness_b=w_b,
        separator_matrix=p_other_5th,
    )
    require(
        wrong_sep_grade["correctness_axis"]["passed"] is False
        and wrong_sep_grade["correctness_axis"]["checks"]["disagrees_on_held_out_view"] is False,
        "witnesses agreeing on the actual held-out view must fail ambiguity grading",
    )

    # Mutant 4: claiming Gram ratio distinguishes sign or omitting exact values must fail B_t grading.
    bt_bad = grade_bt_twist_submission(
        claimed_kernel_graph_distinguishes=False,
        gram_ratio_distinguishes_magnitude=True,
        gram_ratio_distinguishes_sign=True,
        signed_product_distinguishes_sign=True,
    )
    require(bt_bad["correctness_axis"]["passed"] is False, "Gram ratio must not be graded as sign-sensitive")

    # Mutant 5: inconsistent redundant obs_views must fail grading (not pass with row-order-dependent output).
    p_dup = _mat_from_ints([[1, 0], [1, 0]])
    p_tgt = _mat_from_ints([[1, 0]])
    y_bad = _mat_from_ints([[1], [999]])
    inc_grade = grade_submission(
        obs_matrix=p_dup,
        target_matrix=p_tgt,
        obs_views=y_bad,
        claimed_identifiable=True,
        predicted_view=_mat_from_ints([[1]]),
    )
    require(
        inc_grade["correctness_axis"]["passed"] is False
        and inc_grade["correctness_axis"]["checks"]["obs_views_consistent"] is False,
        "inconsistent obs_views must fail grading",
    )

    # Mutant 6: zero projection rank-0 edge case and collinear/4D-transverse segment crossings.
    zero_coeff = solve_row_coefficients(_mat_from_ints([[0, 0]]), _mat_from_ints([[0, 0]]))
    require(zero_coeff == [[Fraction(0)]], f"rank-0 solve_row_coefficients failed: {zero_coeff}")
    require(
        _segment_intersection_3d(
            [Fraction(0), Fraction(0), Fraction(0)],
            [Fraction(2), Fraction(0), Fraction(0)],
            [Fraction(1), Fraction(0), Fraction(0)],
            [Fraction(3), Fraction(0), Fraction(0)],
        ),
        "collinear overlapping 3D segments must intersect",
    )
    require(
        _segments_intersect_4d(
            [Fraction(0), Fraction(0), Fraction(0), Fraction(-1)],
            [Fraction(1), Fraction(0), Fraction(0), Fraction(1)],
            [Fraction(0), Fraction(0), Fraction(0), Fraction(1)],
            [Fraction(1), Fraction(0), Fraction(0), Fraction(-1)],
        ),
        "transversely crossing 4D segments with collinear 3D projection must intersect",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write validated JSON benchmark record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    group.add_argument("--self-test", action="store_true", help="run exact baseline and mutant controls")
    parser.add_argument("--export-prompts", type=Path, help="write the solver-facing prompt items to PATH")
    parser.add_argument("--export-key", type=Path, help="write the grading key for the same items to PATH")
    parser.add_argument("--grade", type=Path, help="grade the submission file SUBMISSION against --key")
    parser.add_argument("--key", type=Path, help="grading key file for --grade")
    args = parser.parse_args()

    exporting = args.export_prompts is not None or args.export_key is not None
    if (exporting or args.grade is not None) and (args.out or args.check or args.self_test):
        parser.error("--export-prompts, --export-key and --grade exclude --out, --check and --self-test")
    if exporting and args.grade is not None:
        parser.error("--grade excludes --export-prompts and --export-key")
    if (args.grade is None) != (args.key is None):
        parser.error("--grade and --key go together")
    if exporting:
        try:
            write_export(args.export_prompts, args.export_key)
        except RuntimeError as exc:
            parser.exit(2, f"export refused: {exc}\n")
        return 0
    if args.grade is not None:
        try:
            submission = json.loads(args.grade.read_text(encoding="utf-8"))
            key = json.loads(args.key.read_text(encoding="utf-8"))
            require(isinstance(submission, dict) and isinstance(key, dict), "submission and key must be JSON objects")
            print(_canonical_json(grade_against_key(submission, key)), end="")
        except (RuntimeError, OSError, ValueError, KeyError) as exc:
            parser.exit(2, f"grading refused: {exc}\n")
        return 0

    if args.self_test:
        run_self_test()
        print("projection_identifiability_benchmark self-test: PASS")
        return 0

    result = build_result()
    validate(result)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"

    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check is not None:
        existing = args.check.read_text(encoding="utf-8")
        require(existing == text, f"byte mismatch against {args.check}")
        print(f"projection_identifiability_benchmark check: PASS ({args.check})")
        return 0

    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
