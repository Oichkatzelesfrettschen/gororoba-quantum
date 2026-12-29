"""The two-filter reading of docs/evidence/tess-tglc-star-model/po175_filter_drop.py: its rule and its z."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"), str(ROOT / "gororoba_quantum")]
import po175_filter_drop as drop  # noqa: E402
import po175_map_null as null  # noqa: E402


@pytest.mark.parametrize(
    ("peak", "expected"), [(1.5, "noise-like"), (0.1, "undecided"), (4.0, "undecided"), (-3.0, "undecided")]
)
def test_a_drop_past_one_arm_and_inside_the_other_assigns(peak: float, expected: str) -> None:
    planted, noise = np.linspace(-0.5, 0.5, 40), np.linspace(0.0, 3.0, 40)
    np.testing.assert_equal(drop.verdict(peak, planted, noise), expected)


def test_a_small_drop_among_large_ones_is_source_like_and_few_maps_decide_nothing() -> None:
    wide, narrow = np.linspace(-0.5, 3.0, 40), np.linspace(0.0, 1.0, 40)
    np.testing.assert_equal(drop.verdict(2.0, wide, narrow), "source-like")
    np.testing.assert_equal(drop.verdict(2.0, narrow[:19], wide), "undecided: too few maps")


def test_a_drop_is_the_crop_reading_less_the_strip_reading(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(drop, "z_at", lambda images, track, center, peak, scale: center[0] + peak[1])
    row = {"cx": 1, "cy": 2, "gx": 0.5, "gy": 0.25, "crop_z": 4.0}
    images = null.as_images(np.zeros((1, 2, 2, 2), dtype=np.float32))
    (read,) = drop.with_strip([row], images, np.zeros((1, 2)), 1.0)
    np.testing.assert_equal((read["strip_z"], read["drop"]), (1.25, 2.75))


def test_z_at_the_maximum_is_the_z_of_the_rule() -> None:
    phase = np.modf(np.arange(12 * 90 * 90) * null.ps.RECURRENCE[0])[0].reshape(12, 90, 90)
    images = null.as_images(np.stack([phase - 0.5, np.ones_like(phase)], axis=-1).astype(np.float32))
    track = np.stack([np.linspace(43.0, 46.0, 12), np.full(12, 45.0)], axis=1)
    found = [null.position(images, track, offset.astype(float), 1.0) for offset in null.ALL_OFFSETS]
    ruled = null.rule(found, np.zeros(64))
    peak = np.array([ruled["gx"], ruled["gy"]])
    np.testing.assert_allclose(drop.z_at(images, track, np.zeros(2), peak, 1.0), ruled["zmax"], rtol=1e-12)
    # Another point of the map stands lower.
    if drop.z_at(images, track, np.zeros(2), -peak, 1.0) >= ruled["zmax"]:
        raise AssertionError("the reading does not follow the point")
