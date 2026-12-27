"""The retained projection distinguishes sampling units, filters and artifact identity."""

# ruff: noqa: S101

import json
from pathlib import Path

import cd_gram_spacing_controls as gram
import pytest
import retained_contrasts as comparison


def test_retained_contrasts() -> None:
    report = comparison.project()
    target = comparison.ROOT / "docs/evidence/retained-contrast-controls/projection.json"
    observed = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    assert observed == target.read_text(encoding="utf-8")
    assert report["gram_norm_addition"]["mean"] == [-69517, 10000000]
    assert report["gram_norm_addition"]["pairs"] == 600
    assert report["gram_between_records"]["status"] == "incompatible"
    assert report["kingston_interaction"]["effect"] == [4988, 65536]
    assert report["kingston_interaction"]["shots_per_setting"] == 8192


def test_pinned_digest_is_checked(tmp_path: Path) -> None:
    (tmp_path / "record.json").write_text('{"data":[2]}', encoding="utf-8")
    with pytest.raises(ValueError, match="digest mismatch"):
        comparison.pinned(tmp_path, ("record.json", "0" * 64, "/data"))


def test_pair_control_rejects_missing_rows_and_changed_zero_policy() -> None:
    before, after = comparison.FILTER["unit"], comparison.FILTER["unit_with_norm"]
    assert comparison.pair_differences([2], [4], before, after) == [2]
    with pytest.raises(ValueError, match="unmatched"):
        comparison.pair_differences([2, 3], [4], before, after)
    with pytest.raises(ValueError, match="norm policy"):
        comparison.pair_differences([2], [4], comparison.FILTER["moment"], after)


def test_kingston_rejects_effect_scale_and_pseudoreplication() -> None:
    interaction = {"total": 4988, "denominator": 65536, "lower": 185, "upper": 9791, "radius": 4803}
    direct = {"anchor": {"denominator": 8192}, "interaction": interaction}
    with pytest.raises(ValueError, match="effect scale"):
        comparison.kingston_interaction({**direct, "interaction": {**interaction, "denominator": 8192}})
    with pytest.raises(ValueError, match="uncertainty"):
        comparison.kingston_interaction({**direct, "anchor": {"denominator": 65536}})
    with pytest.raises(ValueError, match="radius"):
        comparison.kingston_interaction({**direct, "interaction": {**interaction, "radius": 1}})


def test_gram_alignment_rejects_shifted_retained_supports() -> None:
    rows = [{"legacy_with_norm": 0.1}, {"legacy_with_norm": 0.2}]
    gram.check_alignment(rows, [10_000, 20_000], cohort="spacing", denominator=100_000)
    with pytest.raises(ValueError, match="support index 0"):
        gram.check_alignment(rows, [20_000, 10_000], cohort="spacing", denominator=100_000)
