"""A body that moves within a night: seen along its motion, smeared when held still, and refused without an image."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))

import blind_s19_ccd4_nights as z  # noqa: E402


def require(condition):
    if not condition:
        raise AssertionError


def night(places, step):
    """Four images that each hold one source at the given offset from the body's place."""
    fake = object.__new__(z.Night)
    fake.survey, fake.step = "ztf", step
    fake._shift = np.array([(-3.0 * k, 1.0 * k) for k in range(4)])
    axis = np.arange(-40, 41) * step
    maps = []
    for x, y in places(fake._shift):
        top = 4.0 * np.exp(-((axis[None] - x) ** 2 + (axis[:, None] - y) ** 2) / 2.0)
        maps.append((top, np.ones_like(top)))
    return fake, maps


def test_a_body_on_the_orbit_is_seen_along_its_motion_alone():
    fake, maps = night(lambda shift: 0 * shift + (0.4, -0.3), 1.0)
    s, x, y = z.peak(*fake.stamp(maps, np.zeros(2)), 1.0)
    require((x, y) == pytest.approx((0.4, -0.3), abs=0.15))
    still = z.peak(*fake.stamp(maps, np.zeros(2), still=0, reach=12.0), 1.0, 12.0)
    require(still[0] < 0.5 * s)


def test_a_star_is_seen_held_still_alone():
    fake, maps = night(lambda shift: shift[0] - shift, 1.0)
    still = z.peak(*fake.stamp(maps, np.zeros(2), still=0, reach=12.0), 1.0, 12.0)
    require(still[0] == pytest.approx(8.0, abs=0.1) and np.hypot(still[1], still[2]) < 0.1)
    require(z.peak(*fake.stamp(maps, np.zeros(2)), 1.0)[0] < 0.6 * still[0])


def test_a_cell_without_an_image_is_refused():
    ticks = np.arange(-4.0, 5.0)
    with pytest.raises(ValueError, match="no image covers"):
        z.peak(ticks, np.zeros((9, 9)), np.zeros((9, 9)), 1.0)
