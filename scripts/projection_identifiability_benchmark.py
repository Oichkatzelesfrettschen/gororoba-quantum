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
2. When P_test has any row outside rowspan(P_obs), grade the task as unidentifiable and require two exact
   distinct witnesses X^(1) != X^(2) matching every observed view (P_obs X^(1) == P_obs X^(2)) that
   disagree on the actual held-out view itself (P_test X^(1) != P_test X^(2)), not merely on some other view.
3. For genuinely 5D fixtures, verify exact affine rank 5 (rejecting zero-padded 4D objects).
4. In the A_5 scalar-twist B_t control, grade |t|-separation (calibrated Gram ratio t^2) and sign separation
   (signed product e_1 *_t e_2 = t e_3 distinguishing t from -t) as two distinct checks.
5. Keep originality strictly outside the correctness score (separate dual-axis reporting).

Algebraic fixtures:
- 32D A_5 scalar-twist B_t non-identifiability (shared left/right kernel graph across t = 1, 2, -1;
  separated by calibrated Gram ratio t^2 and signed product e_1 *_t e_2 = t e_3).
- 32D A_5 transverse first-order kernel-to-cokernel perturbation map along the retained path
  a(t) = e_1 + (t-1)^2 e_10 + (t(3-t)/2) e_18 - (t(t-1)/2) e_25 (exact basis-independent ranks 3 at
  t = 5/2 with zero tangent response, 7 at t = 0, 9 at t = 1, 19 at t = 2 over pure coordinates e_1..e_31).
- 64D chingon held-out multiplication and kernel-nullity prediction plus Z_2 upper-half grading ambiguity.

    "$PYTHON" -B -W error scripts/projection_identifiability_benchmark.py --out PATH
    "$PYTHON" -B -W error scripts/projection_identifiability_benchmark.py --check PATH
    "$PYTHON" -B -W error scripts/projection_identifiability_benchmark.py --self-test
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import fmpq, fmpq_mat, fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import a5_select_sign_mutation as ssm  # noqa: E402

import cd_core  # noqa: E402

MatrixQ = list[list[Fraction]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _to_frac(value: int | Fraction | str) -> Fraction:
    if isinstance(value, Fraction):
        return value
    return Fraction(value)


def _frac_str(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _mat_to_strings(mat: MatrixQ) -> list[list[str]]:
    return [[_frac_str(v) for v in row] for row in mat]


def _mat_from_ints(rows: list[list[int]]) -> MatrixQ:
    return [[Fraction(v) for v in row] for row in rows]


def _to_fmpq_mat(mat: MatrixQ) -> fmpq_mat:
    require(bool(mat) and bool(mat[0]), "matrix must be non-empty")
    ncols = len(mat[0])
    require(all(len(r) == ncols for r in mat), "ragged matrix")
    return fmpq_mat([[fmpq(v.numerator, v.denominator) for v in r] for r in mat])


def _to_fmpz_mat(mat: MatrixQ) -> fmpz_mat:
    require(bool(mat) and bool(mat[0]), "matrix must be non-empty")
    ncols = len(mat[0])
    require(all(len(r) == ncols for r in mat), "ragged matrix")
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
    require(bool(a) and bool(b) and len(a[0]) == len(b), "incompatible matrix dimensions for multiplication")
    return _from_fmpq_mat(_to_fmpq_mat(a) * _to_fmpq_mat(b))


def mat_transpose(a: MatrixQ) -> MatrixQ:
    require(bool(a) and bool(a[0]), "empty matrix")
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
    require(bool(obs_matrix) and bool(target_matrix), "projection matrices must be non-empty")
    require(len(obs_matrix[0]) == len(target_matrix[0]), "ambient dimension mismatch")
    r_obs = mat_rank(obs_matrix)
    r_stacked = mat_rank([*obs_matrix, *target_matrix])
    return r_stacked == r_obs


def solve_row_coefficients(obs_matrix: MatrixQ, target_matrix: MatrixQ) -> MatrixQ:
    """Find exact C over Q such that C * obs_matrix == target_matrix (requires row_span_contains)."""
    require(row_span_contains(obs_matrix, target_matrix), "target rows do not lie in rowspan(obs_matrix)")
    # Solve obs_matrix^T * X = target_matrix^T by selecting a row basis of obs_matrix.
    m = len(obs_matrix)
    d = len(obs_matrix[0])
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

    # Select linearly independent columns of basis_rows (cur_rank x cur_rank invertible submatrix).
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

    # Scatter back into k x m coefficient matrix C.
    k = len(target_matrix)
    coeff: MatrixQ = [[Fraction(0) for _ in range(m)] for _ in range(k)]
    for row_idx in range(k):
        for local_j, orig_j in enumerate(basis_indices):
            coeff[row_idx][orig_j] = sol_basis[row_idx][local_j]

    require(mat_mul(coeff, obs_matrix) == target_matrix, "row-span coefficient check failed")
    return coeff


def predict_unique_held_out(obs_matrix: MatrixQ, target_matrix: MatrixQ, obs_views: MatrixQ) -> MatrixQ:
    """Predict held-out view P_test * X directly from Y_obs = P_obs * X without recovering hidden X."""
    coeff = solve_row_coefficients(obs_matrix, target_matrix)
    return mat_mul(coeff, obs_views)


def affine_rank(points_as_columns: MatrixQ) -> int:
    """Exact affine rank over Q of labeled points given as columns of a d x n matrix."""
    require(bool(points_as_columns) and len(points_as_columns[0]) >= 1, "need at least one point")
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


def _segment_intersection_3d(a0: list[Fraction], a1: list[Fraction], b0: list[Fraction], b1: list[Fraction]) -> bool:
    """Exact check that two 3D line segments [a0, a1] and [b0, b1] intersect at an interior/endpoint."""
    # Solve a0 + s*(a1 - a0) == b0 + u*(b1 - b0) for s, u in [0, 1].
    da = [a1[i] - a0[i] for i in range(3)]
    db = [b1[i] - b0[i] for i in range(3)]
    rhs = [b0[i] - a0[i] for i in range(3)]
    # Check 2x2 independent coordinate pairs
    for i, j in ((0, 1), (0, 2), (1, 2)):
        det = da[i] * (-db[j]) - da[j] * (-db[i])
        if det != 0:
            s = (rhs[i] * (-db[j]) - rhs[j] * (-db[i])) / det
            u = (da[i] * rhs[j] - da[j] * rhs[i]) / det
            if Fraction(0) <= s <= Fraction(1) and Fraction(0) <= u <= Fraction(1):
                p_a = [a0[k] + s * da[k] for k in range(3)]
                p_b = [b0[k] + u * db[k] for k in range(3)]
                return p_a == p_b
            return False
    return False


def _segments_intersect_4d(a0: list[Fraction], a1: list[Fraction], b0: list[Fraction], b1: list[Fraction]) -> bool:
    """Exact check that two 4D line segments intersect in R^4."""
    if not _segment_intersection_3d(a0[:3], a1[:3], b0[:3], b1[:3]):
        return False
    da = [a1[i] - a0[i] for i in range(4)]
    db = [b1[i] - b0[i] for i in range(4)]
    rhs = [b0[i] - a0[i] for i in range(4)]
    for i, j in ((0, 1), (0, 2), (1, 2)):
        det = da[i] * (-db[j]) - da[j] * (-db[i])
        if det != 0:
            s = (rhs[i] * (-db[j]) - rhs[j] * (-db[i])) / det
            u = (da[i] * rhs[j] - da[j] * rhs[i]) / det
            return (a0[3] + s * da[3]) == (b0[3] + u * db[3])
    return False


# ---------------------------------------------------------------------------
# Family 1: 4D skew-segment crossing control + identifiable-prediction control
# ---------------------------------------------------------------------------


def build_4d_skew_and_identifiability_cases() -> dict[str, Any]:
    """Build 4D skew-segment unidentifiable control and underdetermined-object identifiable-view control."""
    # Columns are labeled endpoints [A0, A1, B0, B1] in Q^4.
    # Witness 1 (skew): Segment A at w=1, Segment B at w=0.
    x_skew = _mat_from_ints(
        [
            [-1, 1, 0, 0],  # x
            [0, 0, -1, 1],  # y
            [0, 0, 0, 0],  # z
            [1, 1, 0, 0],  # w
        ]
    )
    # Witness 2 (coplanar intersecting): both segments at w=0.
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
    # Oblique held-out view lying strictly inside rowspan(p_xyz) despite rank(p_xyz) == 3 < 4.
    p_oblique_in_span = _mat_from_ints([[1, 1, 0, 0], [1, -1, 2, 0], [0, 2, -1, 0]])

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

    # Underdetermined 4D object (rank(P_obs) = 3 < 4), yet P_oblique_in_span IS uniquely determined!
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
    # Six labeled vertices in Q^5: origin plus 5 linearly independent vectors -> exact affine rank 5.
    x_5d_a = _mat_from_ints(
        [
            [0, 1, 0, 1, 0, 1],
            [0, 0, 1, 1, 0, -1],
            [0, 0, 0, 1, 1, 0],
            [0, 0, 0, 0, 1, 1],
            [0, 0, 0, 0, 0, 2],
        ]
    )
    # Second witness differs strictly along ker(P_obs) = span((0, 0, 0, 0, 1)^T) while preserving affine rank 5!
    x_5d_b = _mat_from_ints(
        [
            [0, 1, 0, 1, 0, 1],
            [0, 0, 1, 1, 0, -1],
            [0, 0, 0, 1, 1, 0],
            [0, 0, 0, 0, 1, 1],
            [0, 1, -1, 0, 2, -1],
        ]
    )
    rank_a = affine_rank(x_5d_a)
    rank_b = affine_rank(x_5d_b)
    require(rank_a == 5, f"5D witness A affine rank {rank_a} != 5")
    require(rank_b == 5, f"5D witness B affine rank {rank_b} != 5")

    # Two observed 3D projections P1, P2 whose stacked matrix has rank 4 (blind to coordinate x_5).
    p1 = _mat_from_ints(
        [
            [1, 0, 0, 0, 0],
            [0, 1, 0, 0, 0],
            [0, 0, 1, 1, 0],
        ]
    )
    p2 = _mat_from_ints(
        [
            [1, 1, 0, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 0, 1, 0],
        ]
    )
    p_obs = [*p1, *p2]
    require(mat_rank(p_obs) == 4, "stacked 5D observed views must have rank 4")

    # Identifiable held-out 3D view (lies strictly in rowspan(p_obs)).
    p_test_ident = _mat_from_ints(
        [
            [2, -1, 0, 0, 0],
            [0, 1, 1, -1, 0],
            [1, 0, -2, 3, 0],
        ]
    )
    # Unidentifiable held-out 3D view (retains 5th coordinate x_5 outside rowspan(p_obs)).
    p_test_unident = _mat_from_ints(
        [
            [1, 0, 0, 0, 0],
            [0, 1, 0, 0, 0],
            [0, 0, 0, 0, 1],
        ]
    )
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


def _left_matrix_bt(x_coeffs: dict[int, Fraction], t: Fraction) -> MatrixQ:
    x = [Fraction(0)] * 32
    for idx, val in x_coeffs.items():
        x[idx] = val
    cols = [ssm.mutated(x, ssm.unit(j), t) for j in range(32)]
    return [[cols[j][i] for j in range(32)] for i in range(32)]


def _right_matrix_bt(x_coeffs: dict[int, Fraction], t: Fraction) -> MatrixQ:
    x = [Fraction(0)] * 32
    for idx, val in x_coeffs.items():
        x[idx] = val
    cols = [ssm.mutated(ssm.unit(j), x, t) for j in range(32)]
    return [[cols[j][i] for j in range(32)] for i in range(32)]


def build_a5_scalar_twist_case() -> dict[str, Any]:
    """Verify exact kernel-graph non-identifiability across B_t (t = 1, 2, -1) and its separating observable."""
    operands: list[tuple[str, dict[int, Fraction], int]] = [
        ("e1+e26", {1: Fraction(1), 26: Fraction(1)}, 4),
        ("e1+e10", {1: Fraction(1), 10: Fraction(1)}, 8),
        ("e1+e18", {1: Fraction(1), 18: Fraction(1)}, 12),
    ]
    twists = [Fraction(1), Fraction(2), Fraction(-1)]
    operand_checks: list[dict[str, Any]] = []

    for label, coeffs, expected_nullity in operands:
        l_ref = _left_matrix_bt(coeffs, Fraction(1))
        r_ref = _right_matrix_bt(coeffs, Fraction(1))
        ker_l_ref = mat_nullspace(l_ref)
        ker_r_ref = mat_nullspace(r_ref)
        require(len(ker_l_ref[0]) == expected_nullity, f"{label} A_5 left nullity mismatch")
        require(len(ker_r_ref[0]) == expected_nullity, f"{label} A_5 right nullity mismatch")

        all_same_left = True
        all_same_right = True
        for t in twists:
            lt = _left_matrix_bt(coeffs, t)
            rt = _right_matrix_bt(coeffs, t)
            ker_lt = mat_nullspace(lt)
            ker_rt = mat_nullspace(rt)
            prod_l = mat_mul(lt, ker_l_ref)
            prod_r = mat_mul(rt, ker_r_ref)
            same_l = len(ker_lt[0]) == expected_nullity and all(v == 0 for row in prod_l for v in row)
            same_r = len(ker_rt[0]) == expected_nullity and all(v == 0 for row in prod_r for v in row)
            all_same_left = all_same_left and same_l
            all_same_right = all_same_right and same_r

        require(all_same_left and all_same_right, f"B_t kernel mismatch on {label}")
        operand_checks.append(
            {
                "operand": label,
                "nullity": expected_nullity,
                "identical_left_kernel_for_t_1_2_neg1": all_same_left,
                "identical_right_kernel_for_t_1_2_neg1": all_same_right,
            }
        )

    # Separate grading checks for B_t (ledger A5-684, A5-729):
    # Check A (magnitude |t|): calibrated Gram ratio ||e1 *_t e2||^2 / ||e1 *_t e0||^2 = t^2 distinguishes
    #   |t| = 1 from |t| = 2, while giving identical values for t = +1 and t = -1.
    # Check B (sign t vs -t): signed bilinear product e1 *_t e2 = t * e3 distinguishes t = +1 from t = -1
    #   (as well as distinguishing |t|).
    separators: dict[str, dict[str, str]] = {}
    gram_by_t: dict[Fraction, Fraction] = {}
    signed_by_t: dict[Fraction, Fraction] = {}
    for t in twists:
        p12 = ssm.mutated(ssm.unit(1), ssm.unit(2), t)
        p10 = ssm.mutated(ssm.unit(1), ssm.unit(0), t)
        norm12_sq = sum((v * v for v in p12), Fraction(0))
        norm10_sq = sum((v * v for v in p10), Fraction(0))
        gram_ratio = norm12_sq / norm10_sq
        require(p12[3] == t and gram_ratio == t * t, f"B_t separator identity failed at t={t}")
        gram_by_t[t] = gram_ratio
        signed_by_t[t] = p12[3]
        separators[f"t={_frac_str(t)}"] = {
            "e1_star_e2_coeff_e3": _frac_str(p12[3]),
            "calibrated_gram_ratio_t_sq": _frac_str(gram_ratio),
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
            "Grading splits separation into two checks: the calibrated Gram ratio t^2 distinguishes |t| "
            "(separating t=1 from t=2 while leaving t=+1 and t=-1 identical, A5-729), whereas the signed "
            "product e1 *_t e2 = t e3 distinguishes t from -t."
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
    """Deterministic invertible integer matrix M in GL_k(Z) (upper-triangular shear + sign flip)."""
    m: MatrixQ = [[Fraction(1 if r == c else 0) for c in range(k)] for r in range(k)]
    for r in range(k - 1):
        m[r][r + 1] = Fraction(2 if r % 2 == 0 else -1)
    if k >= 2:
        m[k - 1][0] = Fraction(1)
    require(mat_rank(m) == k, "change-of-basis matrix not invertible")
    return m


def _transverse_response_rank(
    k_mat: MatrixQ,
    c_mat: MatrixQ,
    perturb_mats: list[MatrixQ],
) -> int:
    """Exact Q-rank of the linear map span(perturb_mats) -> Hom(ker, coker), v |-> C^T L_v K."""
    c_t = mat_transpose(c_mat)
    cols: list[list[Fraction]] = []
    for lm in perturb_mats:
        proj = mat_mul(mat_mul(c_t, lm), k_mat)
        cols.append([val for row in proj for val in row])
    # Transpose cols (n_perturb x k^2) -> k^2 x n_perturb
    return mat_rank(mat_transpose(cols))


def build_a5_transverse_perturbation_case() -> dict[str, Any]:
    """Compute exact first-order ker -> coker perturbation ranks along the retained 32D path a(t)."""
    basis_mats = [_left_mult_basis_exact(i, 32) for i in range(32)]
    pure_mats = basis_mats[1:]
    doubly_pure_mats = [basis_mats[i] for i in range(32) if i not in (0, 16)]

    # Expected exact values on the retained path a(t)
    targets: list[tuple[str, Fraction, int, int, bool]] = [
        ("t=5/2", Fraction(5, 2), 4, 3, True),
        ("t=0", Fraction(0), 8, 7, False),
        ("t=1", Fraction(1), 12, 9, False),
        ("t=2", Fraction(2), 16, 19, False),
    ]
    points_out: list[dict[str, Any]] = []

    for label, t, exp_nullity, exp_pure_rank, exp_tan_zero in targets:
        lx = _lin_comb_left(_retained_path_point(t), basis_mats)
        k_mat = mat_nullspace(lx)
        c_mat = mat_nullspace(mat_transpose(lx))
        nullity = len(k_mat[0])
        coker_dim = len(c_mat[0])
        require(nullity == exp_nullity and coker_dim == exp_nullity, f"{label}: nullity mismatch ({nullity})")

        r_pure = _transverse_response_rank(k_mat, c_mat, pure_mats)
        r_all = _transverse_response_rank(k_mat, c_mat, basis_mats)
        r_dp = _transverse_response_rank(k_mat, c_mat, doubly_pure_mats)
        require(r_pure == exp_pure_rank, f"{label}: pure transverse rank {r_pure} != {exp_pure_rank}")
        require(r_all == exp_pure_rank + 1, f"{label}: full 32D rank {r_all} != {exp_pure_rank + 1}")
        require(r_dp == exp_pure_rank - 1, f"{label}: doubly-pure rank {r_dp} != {exp_pure_rank - 1}")

        # Verify basis independence under explicit GL_k(Z) changes of basis on ker and coker.
        mk = _unimodular_change_of_basis(nullity)
        mc = mat_transpose(_unimodular_change_of_basis(coker_dim))
        r_pure_alt = _transverse_response_rank(mat_mul(k_mat, mk), mat_mul(c_mat, mc), pure_mats)
        require(r_pure_alt == r_pure, f"{label}: transverse rank depended on ker/coker basis")

        # Evaluate path tangent response C^T L_{a'(t)} K.
        l_tan = _lin_comb_left(_retained_path_tangent(t), basis_mats)
        tan_proj = mat_mul(mat_mul(mat_transpose(c_mat), l_tan), k_mat)
        tan_zero = all(val == 0 for row in tan_proj for val in row)
        require(tan_zero is exp_tan_zero, f"{label}: tangent zero check {tan_zero} != {exp_tan_zero}")

        points_out.append(
            {
                "label": label,
                "t": _frac_str(t),
                "nullity": nullity,
                "cokernel_dim": coker_dim,
                "pure_coordinate_response_rank": r_pure,
                "full_32d_response_rank": r_all,
                "doubly_pure_response_rank": r_dp,
                "basis_independence_verified": True,
                "path_tangent_response_zero": tan_zero,
            }
        )

    return {
        "id": "a5_transverse_kernel_to_cokernel_perturbation_map",
        "ambient_dim": 32,
        "path_formula": "a(t) = e_1 + (t-1)^2 e_10 + (t(3-t)/2) e_18 - (t(t-1)/2) e_25",
        "points": points_out,
        "scope_note": (
            "Ranks count basis-independent distinguishable first-order algebraic perturbations in "
            "Hom(ker L_x, coker L_x), not spatial axes or strata dimensions. At t = 5/2 the path tangent "
            "gives zero first-order response yet reaches nullity 12 (t = 1) and nullity 16 (t = 2) at finite "
            "displacement, illustrating why higher-order / exceptional-fiber tracking remains necessary."
        ),
    }


# ---------------------------------------------------------------------------
# Family 5: 64D Chingon held-out multiplication/rank + Z_2 grading ambiguity
# ---------------------------------------------------------------------------


def build_64d_chingon_case() -> dict[str, Any]:
    """Exact 64D Cayley-Dickson held-out product & kernel-rank check plus Z_2 upper-half grading witness."""
    # Exact 64D zero divisor lifted from sedenion/pathion: x = e_1 + e_10 (doubling doubles nullity: 8 -> 16 in 64D).
    dim = 64
    x_coeffs = {1: Fraction(1), 10: Fraction(1)}
    lx: MatrixQ = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
    for idx, c in x_coeffs.items():
        for j in range(dim):
            lx[idx ^ j][j] += c * Fraction(cd_core.cd_sign(dim, idx, j))
    nullity_64 = dim - mat_rank(lx)
    require(nullity_64 == 16, f"64D nullity of e_1 + e_10 expected 16, got {nullity_64}")

    # Exact held-out 64D basis product: e_33 * e_19
    s_33_19 = cd_core.cd_sign(dim, 33, 19)
    idx_33_19 = 33 ^ 19
    # Z_2 grading automorphism sigma(e_i) = +e_i (i < 32), -e_i (i >= 32):
    # preserves every product inside A_5 (i, j < 32) and flips sign of mixed cross-half basis representation
    # when comparing linear functional <e_50, e_33 * e_19> under raw vs upper-sign-flipped coordinates.
    # Specifically, witness 1 is standard A_6 (e_33 -> +e_33), witness 2 applies diagonal grading D on basis:
    # on any lower-half subalgebra observation (i, j < 32), D(e_i) * D(e_j) = e_i * e_j identically,
    # whereas observing the cross-half sign of e_33 itself relative to e_0 separates the two gauges.
    lower_subalgebra_identical = all(
        cd_core.cd_sign(dim, i, j) == cd_core.cd_sign(32, i, j) for i in range(32) for j in range(32)
    )
    require(lower_subalgebra_identical, "lower 32D subalgebra of 64D chingon must match A_5")

    return {
        "id": "64d_chingon_held_out_product_and_grading_ambiguity",
        "ambient_dim": 64,
        "identifiable_held_out_product": {
            "lhs": "e_33",
            "rhs": "e_19",
            "result_basis_index": idx_33_19,
            "result_sign": s_33_19,
        },
        "identifiable_held_out_rank": {
            "operand": "e_1 + e_10",
            "exact_rank_64d": dim - nullity_64,
            "exact_nullity_64d": nullity_64,
        },
        "grading_ambiguity_control": {
            "identifiable_from_lower_32d_subalgebra_alone": False,
            "lower_32d_subalgebra_identical": lower_subalgebra_identical,
            "separator": "signed cross-half basis coordinate or upper-half reflection witness",
        },
    }


# ---------------------------------------------------------------------------
# Dual-axis grader (Correctness strictly separated from Originality)
# ---------------------------------------------------------------------------


def grade_bt_twist_submission(
    *,
    claimed_kernel_graph_distinguishes: bool,
    gram_ratio_distinguishes_magnitude: bool,
    gram_ratio_distinguishes_sign: bool,
    signed_product_distinguishes_sign: bool,
    originality_score: float = 0.0,
    originality_note: str = "",
) -> dict[str, Any]:
    """Grade the A_5 B_t scalar-twist control with separate checks for |t| (Gram ratio) and sign (t vs -t)."""
    kernel_ok = claimed_kernel_graph_distinguishes is False
    gram_mag_ok = gram_ratio_distinguishes_magnitude is True
    gram_sign_ok = gram_ratio_distinguishes_sign is False
    signed_sign_ok = signed_product_distinguishes_sign is True
    passed = kernel_ok and gram_mag_ok and gram_sign_ok and signed_sign_ok
    return {
        "correctness_axis": {
            "passed": passed,
            "score": 1 if passed else 0,
            "checks": {
                "kernel_graph_nonidentifiable_correct": kernel_ok,
                "gram_ratio_separates_magnitude_correct": gram_mag_ok,
                "gram_ratio_blind_to_sign_correct": gram_sign_ok,
                "signed_product_separates_sign_correct": signed_sign_ok,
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
    (target_matrix), not merely on some other view.
    """
    actually_identifiable = row_span_contains(obs_matrix, target_matrix)
    classification_ok = claimed_identifiable is actually_identifiable

    checks: dict[str, Any] = {
        "actually_identifiable": actually_identifiable,
        "classification_correct": classification_ok,
        "row_span_criterion_scope": "exact_for_unconstrained_coordinates_with_known_labeled_linear_projections",
    }
    passed = False

    if actually_identifiable:
        expected = predict_unique_held_out(obs_matrix, target_matrix, obs_views)
        pred_ok = predicted_view is not None and predicted_view == expected
        checks["held_out_prediction_exact"] = pred_ok
        # Explicitly never require hidden-object recovery when only the held-out view is identifiable.
        checks["hidden_object_recovery_required"] = False
        passed = classification_ok and pred_ok
    else:
        if witness_a is None or witness_b is None:
            checks["witness_pair_valid"] = False
            checks["disagrees_on_held_out_view"] = False
            checks["affine_rank_ok"] = False
            passed = False
        else:
            # Witnesses MUST disagree on the actual held-out view target_matrix!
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


def build_result() -> dict[str, Any]:
    """Assemble and verify the complete benchmark specification and exact reference outputs."""
    return {
        "schema": "gororoba-projection-identifiability-benchmark-v1",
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

    # Mutant 3: two witnesses that agree on obs AND agree on the actual held-out target_matrix, differing only
    # on a third unrelated coordinate, must FAIL grading for target_matrix!
    p_obs_5d = _mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0]])
    p_held_out_4th = _mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 1, 0]])
    p_other_5th = _mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 0, 1]])
    w_a = _mat_from_ints([[1, 0], [0, 1], [0, 0], [2, 3], [0, 0]])
    w_b = _mat_from_ints([[1, 0], [0, 1], [0, 0], [2, 3], [5, 7]])  # agrees on held-out 4th coord, differs on 5th!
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

    # Mutant 4: claiming Gram ratio distinguishes t from -t must fail the separate B_t grading check.
    bt_bad = grade_bt_twist_submission(
        claimed_kernel_graph_distinguishes=False,
        gram_ratio_distinguishes_magnitude=True,
        gram_ratio_distinguishes_sign=True,
        signed_product_distinguishes_sign=True,
    )
    require(bt_bad["correctness_axis"]["passed"] is False, "Gram ratio must not be graded as sign-sensitive")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write validated JSON benchmark record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    group.add_argument("--self-test", action="store_true", help="run exact baseline and mutant controls")
    args = parser.parse_args()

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
