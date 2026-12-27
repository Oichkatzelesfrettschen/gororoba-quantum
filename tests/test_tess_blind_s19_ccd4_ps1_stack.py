"""The Pan-STARRS1 track of the CCD 4 body, its null cells, the star calibration and the resonance angle's arc."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"
sys.path.insert(0, str(HERE))
pytest.importorskip("astropy")
import blind_s19_ccd4_ps1_stack as z  # noqa: E402


def require(condition, message="condition does not hold"):
    if not condition:
        raise AssertionError(message)


def rows_at(mjd):
    line = np.median(z.directions(mjd), 0)
    ra, dec = z.seasons.degrees(line / np.linalg.norm(line, axis=1)[:, None])
    return [{"mjd": str(t), "ra": str(a), "dec": str(d)} for t, a, d in zip(mjd, ra, dec, strict=True)]


def test_trials_center_on_the_orbits_and_widen_backward_in_time():
    offsets, wide = z.trials(rows_at([55197.0, 57004.0, 58828.6]))
    require(offsets.shape == (z.KEPT, 3, 2) and len(wide) % z.KEPT == 0)
    require(np.abs(np.median(offsets, 0)).max() < 0.05)
    spread = np.hypot(*offsets.std(0).T)
    require(spread[0] > 5 * spread[2])
    reach = np.hypot(*np.moveaxis(wide.reshape(z.KEPT, -1, 3, 2) - offsets[:, None], -1, 0)).max((0, 1))
    require(reach[0] == pytest.approx(z.REACH) and reach[0] > reach[1] > reach[2])


def test_null_cells_leave_out_the_home_cell_and_every_other_orbits_track():
    offsets, _ = z.trials(rows_at([55451.6, 56000.0, 56700.0]))
    cells = dict(zip(map(tuple, z.shifts()), z.null_cells(offsets), strict=True))
    require(not cells[(0.0, 0.0)])
    require(cells[(0.0, 30.0)] and sum(cells.values()) >= 40)


def test_each_magnitude_draws_its_own_orbits():
    cells = [False, *([True] * 40)]
    first, second = (z.planted(cells, m) for m in z.MAGNITUDES)
    require(first == z.planted(cells, z.MAGNITUDES[0]) and first != second)
    require([c for c, _ in first] == list(range(1, 41)))


def test_matched_filter_reads_a_wider_star_faint():
    pytest.importorskip("sep")
    import ps1_star_calibration as cal

    y, x = np.mgrid[-40:41, -40:41] * z.ps1.SCALE
    assumed, real = (w / 2.3548 for w in (1.2, 1.7))
    star = np.exp(-(x**2 + y**2) / (2 * real**2))
    read = cal.matched(star / star.sum(), z.ps1.gaussian(1.2))[40, 40]
    require(read == pytest.approx(2 * assumed**2 / (assumed**2 + real**2), rel=0.02))


def test_star_losses_scale_each_exposure():
    import ps1_star_calibration as cal

    loss, weight = np.array([0.0, 0.5, 1.0]), np.array([4.0, 2.0, 1.0])
    top = 0.7 * weight * 10 ** (-0.4 * loss)
    require(cal.scaled(top, weight, loss)[0] == pytest.approx(0.7))
    held = cal.shrunk([[0.2, 0.2, 0.2], [], [0.6]])
    require(held[1] == pytest.approx(0.4) and held[2] == pytest.approx((0.6 + 3 * 0.4) / 4))
    require(cal.pool_error([[0.2], [0.2], []]) == 0.0 and cal.pool_error([[0.2], [0.6]]) > 0.2)


def test_arc_separates_libration_from_circulation():
    pytest.importorskip("rebound")
    import blind_s19_ccd4_resonance as res

    t = np.linspace(0, 40, 4000)
    require(res.spread(350 + 30 * np.sin(t)) == pytest.approx(60.0, abs=0.1))
    require(res.spread(37.0 * t) > 355)
    turned = res.ecliptic(np.array([[0, -math.sin(res.TILT), math.cos(res.TILT), 1.0, 0, 0]]))
    require(turned[0] == pytest.approx([0, 0, 1, 1, 0, 0]))
