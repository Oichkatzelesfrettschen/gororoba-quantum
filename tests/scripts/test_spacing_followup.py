"""Bounded checks for the Gram follow-up controls."""

# ruff: noqa: S101

import cd_gram_border_uncertainty as border
import cd_gram_spacing_controls as controls
import cd_gram_spacing_fresh as fresh
import kernel_echo_frames_crossed as crossed
import pytest

from replay_values import require_replay


def test_independent_ring_matches_iid_standard_error() -> None:
    result = border.ring_uncertainty([1.0, -1.0, -1.0, 1.0, 0.0, 0.0], radius=0)
    assert result["overlap_adjusted_standard_error"] == result["iid_standard_error"]
    assert result["mean_variance_estimate"] == pytest.approx(4 / 30)
    with pytest.raises(ValueError, match="disjoint"):
        border.ring_uncertainty([0.0] * 5, radius=2)


def test_cyclic_donor_substitution_preserves_original_contrasts() -> None:
    item = (5, 5, 6)
    record = controls.border_item(item)
    observed = border.donor_item(item)
    assert set(observed) == {"split", "border_shuffled", "folds_paired", "folds_independent"}
    for key, value in observed.items():
        assert value == record[key]


def test_welch_comparison_reports_unresolved_and_directional_results() -> None:
    original = [190_000_000, 200_000_000, 210_000_000] * 20
    assert fresh.compare(original, original, 0.2)["interval_direction"] == "inconclusive"
    shifted = [value + 10_000_000 for value in original]
    assert fresh.compare(shifted, original, 0.21)["interval_direction"] == "positive"


def test_invalid_and_conflicting_exact_supports_are_rejected() -> None:
    duplicate = {"n": 2, "support": [0, 0, 2, 3], "r_nano": 1}
    with pytest.raises(ValueError, match="invalid"):
        fresh.view([duplicate], 2)
    good = {"n": 2, "support": [0, 1, 2, 3], "r_nano": 1}
    with pytest.raises(ValueError, match="different"):
        fresh.view([good, {**good, "r_nano": 2}], 2)


def test_two_lag_estimator_uses_disjoint_products() -> None:
    values = [1.0, 0.0, -2.0, 3.0, 1.0, 2.0, -1.0]
    products = [sum(a * values[(i + k) % 7] for i, a in enumerate(values)) / 7 for k in range(7)]
    for radius in (1, 2):
        far = sum(products[radius + 1 : 7 - radius]) / (7 - 2 * radius - 1)
        expected = (products[0] + 2 * sum(products[1 : radius + 1]) - (2 * radius + 1) * far) / 7
        result = border.ring_uncertainty(values, radius)
        assert result["mean_variance_estimate"] == pytest.approx(expected)
    result = border.ring_uncertainty([1.0, -1.0] * 4, radius=1)
    assert result["overlap_adjusted_standard_error"] is None


def test_welch_rejects_undefined_variance_and_support_mutation(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(ValueError, match="two defined"):
        fresh.compare([1], [0, 1], 0.5)
    with pytest.raises(ValueError, match="positive variance"):
        fresh.compare([1, 1], [1, 1], 0.5)
    monkeypatch.setattr(fresh.moments, "gap_item", lambda _: {"r_nano": 2})
    with pytest.raises(ValueError, match="predecessor support"):
        fresh.checked_ratio((2, (0, 1, 2, 3), 1))


def test_placement_loadings_allow_attenuation_and_negative_covariance() -> None:
    fixed, random, shared = crossed.placement_covariance(1.0, 0.0, 0.25)
    assert (fixed, random, shared) == (1.0, 0.0625, 0.25)
    assert fixed * random - shared**2 == 0
    fixed, random, shared = crossed.placement_covariance(1.0, 0.25, -0.5)
    assert shared < 0 and fixed * random - shared**2 == 0.0625


def test_replay_tolerates_last_digits_and_rejects_structural_drift() -> None:
    old = {"count": 2, "estimate": 0.25, "supports": [[1, 2]]}
    require_replay({**old, "estimate": 0.25000000001}, old, float_tolerance=1e-9)
    with pytest.raises(ValueError, match="estimate"):
        require_replay({**old, "estimate": 0.26}, old, float_tolerance=1e-9)
    with pytest.raises(ValueError, match="supports"):
        require_replay({**old, "supports": [[1, 3]]}, old, float_tolerance=1e-9)
    with pytest.raises(ValueError, match="count"):
        require_replay({**old, "count": 2.0}, old, float_tolerance=1e-9)


def test_joint_covariance_matches_independent_synthetic_design() -> None:
    import numpy as np

    form = crossed.family.COPIES
    indices = np.array([(0, 0, 0), (0, 1, 0), (0, 0, form), (0, 1, form), (1, 0, 0), (1, 1, 0)])
    names, kernels = crossed.covariance_kernels(indices, correlated_placement=True, placement_echo=True)
    coefficients = crossed.covariance_components(
        np.array([2.0, 0.5, 0.25, 0.1, 2.0, 0.5, -0.5]), correlated_placement=True
    )
    measured = np.einsum("i,ijk->jk", coefficients, kernels) + 0.1 * np.eye(len(indices))
    expected = [
        [4.7, 3.5, -1.0, -1.0, 0.0, 0.0],
        [3.5, 4.7, -1.0, -1.0, 0.0, 0.0],
        [-1.0, -1.0, 1.075, 0.625, 0.0, 0.0],
        [-1.0, -1.0, 0.625, 1.075, 0.0, 0.0],
        [0.0, 0.0, 0.0, 0.0, 4.7, 3.5],
        [0.0, 0.0, 0.0, 0.0, 3.5, 4.7],
    ]
    assert names[-3:] == ["placement_echo_fixed", "placement_echo_random", "placement_cross_covariance"]
    np.testing.assert_allclose(measured, expected, atol=1e-12, rtol=0)
