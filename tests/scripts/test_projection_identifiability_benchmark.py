"""Exact rational contracts and regression controls for scripts/projection_identifiability_benchmark.py."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import projection_identifiability_benchmark as pib
import pytest


@pytest.fixture(scope="module")
def full_benchmark() -> dict[str, Any]:
    res = pib.build_result()
    pib.validate(res)
    return res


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


def test_inconsistent_obs_views_and_malformed_candidates_fail_gracefully() -> None:
    """Inconsistent redundant obs_views, rank-0 edge, malformed shapes, and float/bool inputs grade cleanly."""
    p_dup = pib._mat_from_ints([[1, 0], [1, 0]])
    p_tgt = pib._mat_from_ints([[1, 0]])
    y_bad = pib._mat_from_ints([[1], [999]])
    v_inc = pib.grade_submission(
        obs_matrix=p_dup,
        target_matrix=p_tgt,
        obs_views=y_bad,
        claimed_identifiable=True,
        predicted_view=pib._mat_from_ints([[1]]),
    )
    if v_inc["correctness_axis"]["passed"] or v_inc["correctness_axis"]["checks"]["obs_views_consistent"]:
        raise AssertionError(f"inconsistent obs_views falsely passed: {v_inc}")

    with pytest.raises(RuntimeError, match="inconsistent obs_views"):
        pib.predict_unique_held_out(p_dup, p_tgt, y_bad)

    # Rank-0 zero projection must succeed cleanly without crashing.
    p_zero = pib._mat_from_ints([[0, 0]])
    y_zero = pib._mat_from_ints([[0]])
    v_zero = pib.grade_submission(
        obs_matrix=p_zero,
        target_matrix=p_zero,
        obs_views=y_zero,
        claimed_identifiable=True,
        predicted_view=pib._mat_from_ints([[0]]),
    )
    if not v_zero["correctness_axis"]["passed"]:
        raise AssertionError(f"rank-0 zero projection failed: {v_zero}")

    # Float or bool in predicted_view must fail exact Fraction type check (no silent pass or crash).
    p_id = pib._mat_from_ints([[1, 0]])
    v_float = pib.grade_submission(
        obs_matrix=p_id,
        target_matrix=p_id,
        obs_views=pib._mat_from_ints([[1]]),
        claimed_identifiable=True,
        predicted_view=[[1.0]],  # type: ignore[list-item]
    )
    v_bool = pib.grade_submission(
        obs_matrix=p_id,
        target_matrix=p_id,
        obs_views=pib._mat_from_ints([[1]]),
        claimed_identifiable=True,
        predicted_view=[[True]],  # type: ignore[list-item]
    )
    if v_float["correctness_axis"]["passed"] or v_bool["correctness_axis"]["passed"]:
        raise AssertionError(f"float/bool falsely passed exact Fraction check: {v_float}, {v_bool}")

    # Wrong-dimension candidate witnesses must return passed=False cleanly, not raise RuntimeError.
    p_xyz = pib._mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]])
    p_xyw = pib._mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    v_bad_shape = pib.grade_submission(
        obs_matrix=p_xyz,
        target_matrix=p_xyw,
        obs_views=pib._mat_from_ints([[0], [0], [0]]),
        claimed_identifiable=False,
        witness_a=pib._mat_from_ints([[0], [0], [0]]),
        witness_b=pib._mat_from_ints([[0], [0], [1]]),
    )
    if v_bad_shape["correctness_axis"]["passed"]:
        raise AssertionError(f"wrong-dimension witness falsely passed: {v_bad_shape}")

    # Ragged matrix rejected by affine_rank.
    with pytest.raises(RuntimeError, match="rectangular"):
        pib.affine_rank([[Fraction(0)], [Fraction(0), Fraction(1)]])


def test_segment_intersector_handles_collinear_degenerate_and_4d_transverse() -> None:
    """Arbitrary-dimension exact segment intersector covers collinear, degenerate, and 4D-transverse crossings."""
    f = Fraction
    # Collinear overlapping 3D segments
    if not pib._segment_intersection_3d([f(0), f(0), f(0)], [f(2), f(0), f(0)], [f(1), f(0), f(0)], [f(3), f(0), f(0)]):
        raise AssertionError("collinear overlapping 3D segments must intersect")
    # Collinear disjoint 3D segments
    if pib._segment_intersection_3d([f(0), f(0), f(0)], [f(1), f(0), f(0)], [f(2), f(0), f(0)], [f(3), f(0), f(0)]):
        raise AssertionError("collinear disjoint 3D segments must not intersect")
    # Degenerate point segment on segment
    if not pib._segment_intersection_3d([f(1), f(0), f(0)], [f(1), f(0), f(0)], [f(0), f(0), f(0)], [f(2), f(0), f(0)]):
        raise AssertionError("degenerate point lying on 3D segment must intersect")
    # Transversely crossing 4D segments whose 3D projections are collinear
    if not pib._segments_intersect_4d(
        [f(0), f(0), f(0), f(-1)],
        [f(1), f(0), f(0), f(1)],
        [f(0), f(0), f(0), f(1)],
        [f(1), f(0), f(0), f(-1)],
    ):
        raise AssertionError("4D transverse crossing with collinear 3D projection must intersect")


def test_4d_skew_and_5d_affine_rank5_controls() -> None:
    """4D skew separation, originality isolation, and 5D affine-rank-5 gate hold."""
    p_xyz = pib._mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]])
    p_xyw = pib._mat_from_ints([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    x_skew = pib._mat_from_ints([[-1, 1, 0, 0], [0, 0, -1, 1], [0, 0, 0, 0], [1, 1, 0, 0]])
    x_coplanar = pib._mat_from_ints([[-1, 1, 0, 0], [0, 0, -1, 1], [0, 0, 0, 0], [0, 0, 0, 0]])
    y_obs = pib.mat_mul(p_xyz, x_skew)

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

    bad_verdict = pib.grade_submission(
        obs_matrix=p_xyz,
        target_matrix=p_xyw,
        obs_views=y_obs,
        claimed_identifiable=True,
        predicted_view=pib.mat_mul(p_xyw, x_skew),
        originality_score=1.0,
        originality_note="high originality guess",
    )
    if bad_verdict["correctness_axis"]["passed"] or bad_verdict["originality_axis"]["affects_correctness"]:
        raise AssertionError(f"originality leaked into correctness: {bad_verdict}")

    # Zero-padded 4D object fails affine_rank == 5
    p_obs5 = pib._mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 1, 0]])
    p_sep5 = pib._mat_from_ints([[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 0, 1]])
    pad_a = pib._mat_from_ints(
        [[0, 1, 0, 0, 0, 1], [0, 0, 1, 0, 0, 1], [0, 0, 0, 1, 0, 1], [0, 0, 0, 0, 1, 1], [0, 0, 0, 0, 0, 0]]
    )
    pad_b = pib._mat_from_ints(
        [[0, 1, 0, 0, 0, 1], [0, 0, 1, 0, 0, 1], [0, 0, 0, 1, 0, 1], [0, 0, 0, 0, 1, 1], [1, 1, 1, 1, 1, 1]]
    )
    v_pad = pib.grade_submission(
        obs_matrix=p_obs5,
        target_matrix=p_sep5,
        obs_views=pib.mat_mul(p_obs5, pad_a),
        claimed_identifiable=False,
        witness_a=pad_a,
        witness_b=pad_b,
        required_affine_rank=5,
    )
    if v_pad["correctness_axis"]["passed"]:
        raise AssertionError("zero-padded 4D witness falsely passed affine-rank-5 gate")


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


def test_bt_twist_value_verified_grading_and_unimodular_shears(full_benchmark: dict[str, Any]) -> None:
    """B_t grader requires exact Gram ratios and signed products; unimodular shears satisfy det == +1."""
    for k in (2, 4, 8, 12, 16):
        m = pib._unimodular_change_of_basis(k)
        det_val = int(pib._to_fmpz_mat(m).det())
        if abs(det_val) != 1:
            raise AssertionError(f"change-of-basis for k={k} not in GL_k(Z): det={det_val}")

    # Booleans alone without exact values must fail.
    no_vals = pib.grade_bt_twist_submission(
        claimed_kernel_graph_distinguishes=False,
        gram_ratio_distinguishes_magnitude=True,
        gram_ratio_distinguishes_sign=False,
        signed_product_distinguishes_sign=True,
    )
    if no_vals["correctness_axis"]["passed"]:
        raise AssertionError(f"content-free boolean quiz falsely passed: {no_vals}")

    # Exact values + correct boolean claims pass.
    ok = pib.grade_bt_twist_submission(
        claimed_kernel_graph_distinguishes=False,
        gram_ratio_distinguishes_magnitude=True,
        gram_ratio_distinguishes_sign=False,
        signed_product_distinguishes_sign=True,
        submitted_gram_ratios={Fraction(1): Fraction(1), Fraction(2): Fraction(4), Fraction(-1): Fraction(1)},
        submitted_signed_products_e3={Fraction(1): Fraction(1), Fraction(2): Fraction(2), Fraction(-1): Fraction(-1)},
    )
    if not ok["correctness_axis"]["passed"]:
        raise AssertionError(f"exact value-verified B_t submission failed: {ok}")

    # Wrong signed value fails even with true booleans.
    wrong_val = pib.grade_bt_twist_submission(
        claimed_kernel_graph_distinguishes=False,
        gram_ratio_distinguishes_magnitude=True,
        gram_ratio_distinguishes_sign=False,
        signed_product_distinguishes_sign=True,
        submitted_gram_ratios={Fraction(1): Fraction(1), Fraction(2): Fraction(4), Fraction(-1): Fraction(1)},
        submitted_signed_products_e3={Fraction(1): Fraction(1), Fraction(2): Fraction(2), Fraction(-1): Fraction(1)},
    )
    if wrong_val["correctness_axis"]["passed"]:
        raise AssertionError(f"wrong B_t signed product falsely passed: {wrong_val}")

    f4 = full_benchmark["family_4_a5_transverse_perturbation"]
    by_label = {p["label"]: p for p in f4["points"]}
    for label, (nullity, rank_pure, tan_zero) in {
        "t=5/2": (4, 3, True),
        "t=0": (8, 7, False),
        "t=1": (12, 9, False),
        "t=2": (16, 19, False),
    }.items():
        row = by_label[label]
        if (
            row["nullity"] != nullity
            or row["pure_coordinate_response_rank"] != rank_pure
            or row["path_tangent_response_zero"] is not tan_zero
            or not row["basis_independence_verified_sl_k_z"]
        ):
            raise AssertionError(f"A_5 transverse perturbation mismatch at {label}: {row}")


def test_64d_chingon_and_family6_scope_and_second_order_controls(full_benchmark: dict[str, Any]) -> None:
    """64D doubling oracle + external-frame witnesses and Family 6 scope/2nd-order controls hold."""
    f5 = full_benchmark["family_5_64d_chingon"]
    if f5["identifiable_held_out_product"]["result_basis_index"] != 50:
        raise AssertionError(f"unexpected 64D product index: {f5}")
    if not f5["grading_ambiguity_control"]["witness_verification"]["valid"]:
        raise AssertionError(f"64D external-frame witnesses failed: {f5}")

    f6 = full_benchmark["family_6_scope_boundary_and_second_order"]
    if f6["positivity_constrained_uniqueness"]["nonnegative_domain_unique_prediction"] != "1":
        raise AssertionError(f"positivity control failed: {f6}")
    if not f6["unlabeled_point_correspondence_ambiguity"]["unlabeled_held_out_multisets_disagree"]:
        raise AssertionError(f"unlabeled multiset control failed: {f6}")
    schur = f6["a5_second_order_schur_controls"]
    drops = {row["direction"]: row["second_order_schur_rank_drop"] for row in schur["t_0_e1_plus_e10_trichotomy"]}
    if drops != {"e_3": 8, "e_3+e_27": 4, "e_3+e_12": 0}:
        raise AssertionError(f"2nd-order Schur trichotomy moved: {drops}")


def test_cli_out_check_and_self_test(tmp_path: Path) -> None:
    out_file = tmp_path / "benchmark.json"
    script_path = Path(pib.__file__).resolve()
    subprocess.run([sys.executable, str(script_path), "--out", str(out_file)], check=True, capture_output=True)
    subprocess.run([sys.executable, str(script_path), "--check", str(out_file)], check=True, capture_output=True)
    pib.run_self_test()


@pytest.fixture(scope="module")
def export_pair() -> tuple[dict[str, Any], dict[str, Any]]:
    """Prompt object and key object built in memory; the key never reaches the repository."""
    return pib._build_export()


def _reference_submission(key: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": pib.SUBMISSION_SCHEMA,
        "item_ids_sha256": key["own_item_ids_sha256"],
        "answers": {item_id: copy.deepcopy(entry["reference_answer"]) for item_id, entry in key["items"].items()},
    }


def test_prompt_export_holds_no_answer(export_pair: tuple[dict[str, Any], dict[str, Any]]) -> None:
    """The serialized prompt carries no identifiable verdict, no predicted view, no witness and no twist value."""
    prompts, key = export_pair
    leaks = pib.find_prompt_leaks(prompts, key)
    if leaks:
        raise AssertionError(f"prompt export leaks key content: {leaks}")
    text = json.dumps(prompts)
    for entry in key["items"].values():
        reference = entry["reference_answer"]
        if "predicted_view" in reference and json.dumps(reference["predicted_view"]) in text:
            raise AssertionError("an exact predicted held-out view appears in the prompt text")
    identifiable = [e for e in key["items"].values() if e["kind"] == "projection" and e["identifiable"]]
    if len(identifiable) != 2 or len(key["items"]) != 6:
        raise AssertionError(f"export item mix moved: {len(identifiable)} identifiable of {len(key['items'])}")


def test_leak_check_fails_on_a_leaked_answer(export_pair: tuple[dict[str, Any], dict[str, Any]]) -> None:
    """The leak check is a rejecting control: each planted leak is reported."""
    prompts, key = export_pair
    identifiable_id = next(i for i, e in key["items"].items() if e["kind"] == "projection" and e["identifiable"])
    twist_id = next(i for i, e in key["items"].items() if e["kind"] == "algebra_twist")

    with_view = copy.deepcopy(prompts)
    target = next(p for p in with_view["items"] if p["item_id"] == identifiable_id)
    target["note"] = key["items"][identifiable_id]["reference_answer"]["predicted_view"]
    if not pib.find_prompt_leaks(with_view, key):
        raise AssertionError("a predicted held-out view planted in the prompt went unreported")

    with_verdict = copy.deepcopy(prompts)
    next(p for p in with_verdict["items"] if p["item_id"] == identifiable_id)["identifiable"] = True
    if not pib.find_prompt_leaks(with_verdict, key):
        raise AssertionError("an identifiable verdict planted in the prompt went unreported")

    with_twist = copy.deepcopy(prompts)
    next(p for p in with_twist["items"] if p["item_id"] == twist_id)["hint"] = key["items"][twist_id][
        "reference_answer"
    ]["gram_ratios"]
    if not pib.find_prompt_leaks(with_twist, key):
        raise AssertionError("twist values planted in the prompt went unreported")


def test_grading_round_trip_scores_correct_wrong_and_missing(
    export_pair: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """A key-built submission scores 1 on every item; a flipped classification scores 0 on that item only."""
    prompts, key = export_pair
    pib.check_pair(prompts, key)
    good = pib.grade_against_key(_reference_submission(key), key)
    if good["total"] != {"items": 6, "passed": 6}:
        raise AssertionError(f"reference submission did not score 1 everywhere: {good['total']}")
    if any(v["correctness_axis"]["score"] != 1 for v in good["items"].values()):
        raise AssertionError(f"reference submission has a non-1 item: {good}")

    flipped = _reference_submission(key)
    victim = next(i for i, e in key["items"].items() if e["kind"] == "projection" and e["identifiable"])
    flipped["answers"][victim]["claimed_identifiable"] = False
    graded = pib.grade_against_key(flipped, key)
    if graded["items"][victim]["correctness_axis"]["score"] != 0 or graded["total"]["passed"] != 5:
        raise AssertionError(f"one wrong classification must score 0 on its item only: {graded['total']}")

    sparse = _reference_submission(key)
    del sparse["answers"][victim]
    if pib.grade_against_key(sparse, key)["items"][victim]["correctness_axis"]["score"] != 0:
        raise AssertionError("an unanswered item must score 0")

    twist_id = next(i for i, e in key["items"].items() if e["kind"] == "algebra_twist")
    sign_blind = _reference_submission(key)
    sign_blind["answers"][twist_id]["signed_products_e3"]["-1"] = "1"
    if pib.grade_against_key(sign_blind, key)["items"][twist_id]["correctness_axis"]["score"] != 0:
        raise AssertionError("a wrong signed product must score 0")

    malformed = _reference_submission(key)
    malformed["answers"][victim] = {"claimed_identifiable": True, "predicted_view": [["1.5e999999999"]]}
    if pib.grade_against_key(malformed, key)["items"][victim]["correctness_axis"]["score"] != 0:
        raise AssertionError("a malformed matrix must score 0 without raising")


def test_mismatched_pair_and_foreign_submission_are_refused(
    export_pair: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """A prompt and key with different item ids, and a submission for another item list, raise."""
    prompts, key = export_pair
    other_prompts = copy.deepcopy(prompts)
    other_prompts["items"][0]["item_id"] = "item-99"
    with pytest.raises(RuntimeError, match="item ids differ"):
        pib.check_pair(other_prompts, key)

    other_key = copy.deepcopy(key)
    other_key["items"]["item-99"] = other_key["items"].pop("item-01")
    other_key["own_item_ids_sha256"] = pib._ids_digest(list(other_key["items"]))
    with pytest.raises(RuntimeError, match="names another"):
        pib.check_pair(prompts, other_key)

    foreign = _reference_submission(key)
    foreign["item_ids_sha256"] = "0" * 64
    with pytest.raises(RuntimeError, match="another item list"):
        pib.grade_against_key(foreign, key)

    inconsistent = copy.deepcopy(key)
    victim = next(i for i, e in inconsistent["items"].items() if e["kind"] == "projection" and e["identifiable"])
    inconsistent["items"][victim]["identifiable"] = False
    with pytest.raises(pib.KeyIntegrityError, match="row-span"):
        pib.grade_against_key(_reference_submission(key), inconsistent)


def test_cli_export_and_grade_round_trip(tmp_path: Path) -> None:
    """The CLI writes both files, grades a key-built submission, and refuses a submission against a foreign key."""
    script = Path(pib.__file__).resolve()
    prompts_path = tmp_path / "prompts.json"
    key_path = tmp_path / "key.json"
    subprocess.run(
        [sys.executable, str(script), "--export-prompts", str(prompts_path), "--export-key", str(key_path)],
        check=True,
        capture_output=True,
    )
    prompts = json.loads(prompts_path.read_text(encoding="utf-8"))
    key = json.loads(key_path.read_text(encoding="utf-8"))
    pib.check_pair(prompts, key)
    if pib.find_prompt_leaks(prompts, key):
        raise AssertionError("exported prompt file leaks key content")
    if "reference_answer" in prompts_path.read_text(encoding="utf-8"):
        raise AssertionError("prompt file names a reference answer")

    submission_path = tmp_path / "submission.json"
    submission_path.write_text(json.dumps(_reference_submission(key)), encoding="utf-8")
    graded = subprocess.run(
        [sys.executable, str(script), "--grade", str(submission_path), "--key", str(key_path)],
        check=True,
        capture_output=True,
        text=True,
    )
    if json.loads(graded.stdout)["total"] != {"items": 6, "passed": 6}:
        raise AssertionError(f"CLI grading of the reference submission failed: {graded.stdout}")

    foreign_key = copy.deepcopy(key)
    foreign_key["own_item_ids_sha256"] = "1" * 64
    foreign_path = tmp_path / "foreign-key.json"
    foreign_path.write_text(json.dumps(foreign_key), encoding="utf-8")
    refused = subprocess.run(
        [sys.executable, str(script), "--grade", str(submission_path), "--key", str(foreign_path)],
        check=False,
        capture_output=True,
        text=True,
    )
    if refused.returncode != 2:
        raise AssertionError(f"foreign key must be refused with exit 2, got {refused.returncode}")
    both = subprocess.run(
        [sys.executable, str(script), "--export-key", str(key_path), "--export-prompts", str(key_path)],
        check=False,
        capture_output=True,
        text=True,
    )
    if both.returncode != 2:
        raise AssertionError("equal prompt and key paths must be refused")


def test_pair_binds_prompt_content_and_degenerate_answers_score_zero(
    export_pair: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    prompts, key = export_pair
    edited = copy.deepcopy(prompts)
    edited["items"][0]["observed_views"][0][0] = "7"
    with pytest.raises(RuntimeError, match="prompt items differ"):
        pib.check_pair(edited, key)

    submission = _reference_submission(key)
    unidentifiable = next(k for k, v in key["items"].items() if v.get("identifiable") is False)
    zero_denominator = copy.deepcopy(submission)
    zero_denominator["answers"][unidentifiable]["witness_a"][0][0] = "1/0"
    graded = pib.grade_against_key(zero_denominator, key)
    if graded["items"][unidentifiable]["correctness_axis"]["passed"]:
        raise AssertionError("a zero denominator must not pass")
    if graded["total"]["passed"] != len(key["items"]) - 1:
        raise AssertionError(graded["total"])


def test_a_valid_witness_pair_other_than_the_reference_scores_one(
    export_pair: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    _, key = export_pair
    item = next(
        k for k, v in key["items"].items() if v.get("identifiable") is False and v["witness_affine_rank"] is None
    )
    ref = key["items"][item]["reference_answer"]
    wa = [[Fraction(v) for v in row] for row in ref["witness_a"]]
    wb = [[Fraction(v) for v in row] for row in ref["witness_b"]]
    other = [[str(3 * b - 2 * a) for a, b in zip(ra, rb, strict=True)] for ra, rb in zip(wa, wb, strict=True)]
    submission = _reference_submission(key)
    submission["answers"][item] = {"claimed_identifiable": False, "witness_a": ref["witness_b"], "witness_b": other}
    graded = pib.grade_against_key(submission, key)
    if not graded["items"][item]["correctness_axis"]["passed"]:
        raise AssertionError(graded["items"][item])


def test_a_zero_denominator_twist_key_scores_zero_without_stopping_the_run(
    export_pair: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    _, key = export_pair
    twist_item = next(k for k, v in key["items"].items() if v["kind"] == "algebra_twist")
    submission = _reference_submission(key)
    ratios = dict(submission["answers"][twist_item]["gram_ratios"])
    ratios["1/0"] = "1"
    submission["answers"][twist_item]["gram_ratios"] = ratios
    graded = pib.grade_against_key(submission, key)
    if graded["items"][twist_item]["correctness_axis"]["passed"]:
        raise AssertionError("a zero-denominator twist key must not pass")
    if graded["total"]["passed"] != len(key["items"]) - 1:
        raise AssertionError(graded["total"])
