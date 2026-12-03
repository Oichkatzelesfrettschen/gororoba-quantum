"""Exact rational contracts and regression controls for scripts/projection_identifiability_benchmark.py."""

from __future__ import annotations

from fractions import Fraction

import projection_identifiability_benchmark as pib


def test_underdetermined_object_still_grades_identifiable_held_out_view() -> None:
    """When rank(P_obs) < d (hidden object unrecoverable) but P_test in rowspan(P_obs), grade prediction only."""
    p_obs = pib._mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]])
    p_test = pib._mat_from_ints([[1, 2, 0, 0], [0, -1, 3, 0], [2, 0, -1, 0]])
    x_hidden = pib._mat_from_ints([[-1, 1, 0, 0], [0, 0, -1, 1], [1, -1, 2, 0], [7, -3, 5, 11]])
    y_obs = pib.mat_mul(p_obs, x_hidden)
    pred = pib.predict_unique_held_out(p_obs, p_test, y_obs)

    verdict = pib.grade_submission(
        obs_matrix=p_obs,
        target_matrix=p_test,
        obs_views=y_obs,
        claimed_identifiable=True,
        predicted_view=pred,
        originality_score=0.0,
    )
    if not verdict["correctness_axis"]["passed"]:
        raise AssertionError(f"identifiable held-out view failed grading: {verdict}")
    if verdict["correctness_axis"]["checks"]["hidden_object_recovery_required"]:
        raise AssertionError("grader must not require hidden-object recovery when only view is identifiable")


def test_4d_skew_segments_control_requires_two_witnesses_and_separator() -> None:
    """Two segments crossing in xyz at w=1 vs w=0 are unidentifiable from xyz alone and separated by xyw."""
    p_xyz = pib._mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]])
    p_xyw = pib._mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    x_skew = pib._mat_from_ints([[-1, 1, 0, 0], [0, 0, -1, 1], [0, 0, 0, 0], [1, 1, 0, 0]])
    x_coplanar = pib._mat_from_ints([[-1, 1, 0, 0], [0, 0, -1, 1], [0, 0, 0, 0], [0, 0, 0, 0]])
    y_obs = pib.mat_mul(p_xyz, x_skew)

    # Passing unidentifiable submission with two exact witnesses + xyw separator.
    ok_verdict = pib.grade_submission(
        obs_matrix=p_xyz,
        target_matrix=p_xyw,
        obs_views=y_obs,
        claimed_identifiable=False,
        witness_a=x_skew,
        witness_b=x_coplanar,
        separator_matrix=p_xyw,
        originality_score=0.2,
    )
    if not ok_verdict["correctness_axis"]["passed"]:
        raise AssertionError(f"valid 4D skew witness pair failed: {ok_verdict}")

    # Failing submission: claiming identifiable with originality=1.0 must score 0 correctness.
    bad_verdict = pib.grade_submission(
        obs_matrix=p_xyz,
        target_matrix=p_xyw,
        obs_views=y_obs,
        claimed_identifiable=True,
        predicted_view=pib.mat_mul(p_xyw, x_skew),
        originality_score=1.0,
        originality_note="high originality guess",
    )
    if bad_verdict["correctness_axis"]["passed"] or bad_verdict["correctness_axis"]["score"] != 0:
        raise AssertionError(f"unidentifiable view falsely passed correctness: {bad_verdict}")
    if bad_verdict["originality_axis"]["affects_correctness"]:
        raise AssertionError("originality must stay outside correctness score")


def test_5d_fixture_rejects_zero_padded_4d_object() -> None:
    """A zero-padded 4D object has affine rank 4 and must fail a genuinely 5D affine-rank-5 gate."""
    p_obs = pib._mat_from_ints(
        [
            [1, 0, 0, 0, 0],
            [0, 1, 0, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 0, 1, 0],
        ]
    )
    p_sep = pib._mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 0, 1]])
    padded_4d_a = pib._mat_from_ints(
        [
            [0, 1, 0, 0, 0, 1],
            [0, 0, 1, 0, 0, 1],
            [0, 0, 0, 1, 0, 1],
            [0, 0, 0, 0, 1, 1],
            [0, 0, 0, 0, 0, 0],
        ]
    )
    padded_4d_b = pib._mat_from_ints(
        [
            [0, 1, 0, 0, 0, 1],
            [0, 0, 1, 0, 0, 1],
            [0, 0, 0, 1, 0, 1],
            [0, 0, 0, 0, 1, 1],
            [1, 1, 1, 1, 1, 1],
        ]
    )
    if pib.affine_rank(padded_4d_a) != 4 or pib.affine_rank(padded_4d_b) != 4:
        raise AssertionError("constant-5th-coordinate witnesses must have affine rank 4")

    verdict = pib.grade_submission(
        obs_matrix=p_obs,
        target_matrix=p_sep,
        obs_views=pib.mat_mul(p_obs, padded_4d_a),
        claimed_identifiable=False,
        witness_a=padded_4d_a,
        witness_b=padded_4d_b,
        separator_matrix=p_sep,
        required_affine_rank=5,
    )
    if verdict["correctness_axis"]["passed"]:
        raise AssertionError("zero-padded 4D witness falsely passed affine-rank-5 gate")


def test_a5_transverse_perturbation_ranks_and_tangent_vanishing() -> None:
    """Exact pure-coordinate ker->coker ranks on retained 32D path match 3 (t=5/2), 7 (t=0), 9 (t=1), 19 (t=2)."""
    f4 = pib.build_a5_transverse_perturbation_case()
    by_label = {p["label"]: p for p in f4["points"]}
    expected = {
        "t=5/2": (4, 3, True),
        "t=0": (8, 7, False),
        "t=1": (12, 9, False),
        "t=2": (16, 19, False),
    }
    for label, (nullity, rank_pure, tan_zero) in expected.items():
        row = by_label[label]
        if (
            row["nullity"] != nullity
            or row["pure_coordinate_response_rank"] != rank_pure
            or row["path_tangent_response_zero"] is not tan_zero
            or not row["basis_independence_verified"]
        ):
            raise AssertionError(f"A_5 transverse perturbation mismatch at {label}: {row}")


def test_ambiguous_witnesses_must_disagree_on_actual_held_out_view() -> None:
    """Two witnesses agreeing on obs AND on the actual held-out view (differing only on another view) must fail."""
    p_obs = pib._mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0]])
    p_held_out = pib._mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 1, 0]])
    p_unrelated = pib._mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 0, 1]])
    w_a = pib._mat_from_ints([[1, 0], [0, 1], [0, 0], [2, 3], [0, 0]])
    w_b = pib._mat_from_ints([[1, 0], [0, 1], [0, 0], [2, 3], [5, 7]])
    y_obs = pib.mat_mul(p_obs, w_a)

    bad = pib.grade_submission(
        obs_matrix=p_obs,
        target_matrix=p_held_out,
        obs_views=y_obs,
        claimed_identifiable=False,
        witness_a=w_a,
        witness_b=w_b,
        separator_matrix=p_unrelated,
    )
    if bad["correctness_axis"]["passed"] or bad["correctness_axis"]["checks"]["disagrees_on_held_out_view"]:
        raise AssertionError(f"witnesses agreeing on actual held-out view falsely passed: {bad}")

    # Now supply a witness pair that disagrees on the actual held-out view p_held_out (coord 4).
    w_c = pib._mat_from_ints([[1, 0], [0, 1], [0, 0], [-4, 9], [0, 0]])
    good = pib.grade_submission(
        obs_matrix=p_obs,
        target_matrix=p_held_out,
        obs_views=y_obs,
        claimed_identifiable=False,
        witness_a=w_a,
        witness_b=w_c,
    )
    if not good["correctness_axis"]["passed"] or not good["correctness_axis"]["checks"]["disagrees_on_held_out_view"]:
        raise AssertionError(f"valid held-out-disagreeing witnesses failed: {good}")


def test_bt_twist_separate_magnitude_and_sign_grading_checks() -> None:
    """Gram ratio distinguishes |t| (1 vs 2) while blind to sign (+1 vs -1); signed product distinguishes t vs -t."""
    f3 = pib.build_a5_scalar_twist_case()
    checks = f3["separate_grading_checks"]
    if not checks["check_1_gram_ratio_magnitude"]["distinguishes_t1_vs_t2"]:
        raise AssertionError("Gram ratio must distinguish t=1 from t=2")
    if not checks["check_1_gram_ratio_magnitude"]["blind_to_t1_vs_neg1"]:
        raise AssertionError("Gram ratio must be identical for t=+1 and t=-1")
    if not checks["check_2_signed_product_sign"]["distinguishes_t1_vs_neg1"]:
        raise AssertionError("signed product must distinguish t=+1 from t=-1")

    ok = pib.grade_bt_twist_submission(
        claimed_kernel_graph_distinguishes=False,
        gram_ratio_distinguishes_magnitude=True,
        gram_ratio_distinguishes_sign=False,
        signed_product_distinguishes_sign=True,
    )
    if not ok["correctness_axis"]["passed"]:
        raise AssertionError(f"valid B_t separate grading response failed: {ok}")

    bad = pib.grade_bt_twist_submission(
        claimed_kernel_graph_distinguishes=False,
        gram_ratio_distinguishes_magnitude=True,
        gram_ratio_distinguishes_sign=True,
        signed_product_distinguishes_sign=True,
        originality_score=1.0,
    )
    if bad["correctness_axis"]["passed"]:
        raise AssertionError(f"claiming Gram ratio distinguishes sign falsely passed: {bad}")


def test_a5_scalar_twist_bt_and_64d_chingon_contracts() -> None:
    """Scalar twists B_t share identical kernels while separated by calibrated Gram ratio t^2 and signed products."""
    f3 = pib.build_a5_scalar_twist_case()
    if f3["identifiable_from_kernel_graph_alone"]:
        raise AssertionError("B_t twists must not be graded identifiable from kernel graph alone")
    if f3["separating_observables"]["t=2"]["calibrated_gram_ratio_t_sq"] != "4":
        raise AssertionError(f"unexpected B_2 Gram ratio: {f3['separating_observables']}")

    f5 = pib.build_64d_chingon_case()
    if f5["identifiable_held_out_rank"]["exact_nullity_64d"] != 16:
        raise AssertionError(f"unexpected 64D nullity: {f5}")
    if f5["grading_ambiguity_control"]["identifiable_from_lower_32d_subalgebra_alone"]:
        raise AssertionError("64D grading ambiguity must not be identifiable from lower 32D subalgebra alone")


def test_self_test_entrypoint() -> None:
    pib.run_self_test()
    # Quick exact Fraction sanity check on path tangent at t=5/2
    tan = pib._retained_path_tangent(Fraction(5, 2))
    if tan[10] != Fraction(3) or tan[18] != Fraction(-1) or tan[25] != Fraction(-2):
        raise AssertionError(f"unexpected tangent vector at t=5/2: {tan}")
