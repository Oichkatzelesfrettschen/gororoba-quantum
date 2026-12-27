"""Bounded checks for the Gram follow-up controls."""

# ruff: noqa: S101

import cd_gram_border_uncertainty as border
import cd_gram_spacing_controls as controls
import cd_gram_spacing_fresh as fresh
import pytest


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
