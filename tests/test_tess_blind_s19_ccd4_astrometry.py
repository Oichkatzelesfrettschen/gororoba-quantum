"""The planets' pull, the place of a peak between pixels, and a home cell that stays shut until asked for."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))

import blind_s19_ccd4_astrometry as z  # noqa: E402


def require(condition):
    if not condition:
        raise AssertionError


def test_the_correction_vanishes_over_the_fitted_seasons_and_grows_after():
    grid, _ = z.planets()
    size = np.linalg.norm(z.correction(), axis=1) / 35.0 * z.stack.AS
    require(size[np.abs(grid) < 500].max() < 0.02)
    require(0.1 < size[np.argmin(np.abs(grid - 2560))] < 0.25)


def test_a_peak_between_pixels_is_placed_to_a_tenth_of_an_arcsec():
    axis = np.arange(-z.HALF, z.HALF + 1)
    top = 9.0 * np.exp(-((axis[None] - 3.3) ** 2 + (axis[:, None] + 4.4) ** 2) / (4 * 0.9**2))
    s, x, y, flux = z.peak(top, np.ones_like(top), (0.0, 0.0))
    require((x, y) == pytest.approx((3.3, -4.4), abs=0.1))
    require(s == flux and s > 8.0)


def test_bodies_stay_inside_their_cells_and_leave_the_home_cell_empty():
    cells = np.array([s for s in z.seasons.shifts() if s.any()])
    bodies = z.bodies_for("2021")
    require(len(bodies) == 80 and np.hypot(*(bodies - cells).T).max() <= z.DISC - 2)
    require(np.hypot(*bodies.T).min() > 30)
    require(not np.allclose(bodies, z.bodies_for("2022")))


def test_the_home_cell_is_read_only_when_asked(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(z, "YEARS", {"2021": 2559.1})
    monkeypatch.setattr(z, "load_rows", lambda work, year: [{"btjd": "2559.1", "filtercode": "zr"}])
    flat = np.zeros((2 * z.HALF + 1,) * 2)
    monkeypatch.setattr(z, "season_map", lambda work, rows, bodies, corner=None: (flat, flat + 1, 2559.1, 0))
    z.measure_stage(tmp_path, False, False)
    require("withheld" in (tmp_path / "astrometry-cells.tsv").read_text() and "home" not in capsys.readouterr().out)
    z.measure_stage(tmp_path, False, True)
    require("\thome\t" in (tmp_path / "astrometry-cells.tsv").read_text())


def test_a_cell_without_an_image_is_refused():
    side = 2 * z.HALF + 1
    top, weight = np.zeros((side, side)), np.zeros((side, side))
    weight[: z.HALF // 2] = 1.0
    with pytest.raises(ValueError, match="no image covers"):
        z.peak(top, weight, (0.0, 0.0))
