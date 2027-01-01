"""Synthetic frames for the read of (2015 AB309) in Subaru exposures: body, star mask, boxes and the single fit."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import ab309_hsc_frames as hsc  # noqa: E402

PLACE = np.array([65.2, 26.7])
ROW = {"exposure": "1", "group": "z early", "seeing": "0.5", "mjd_mid": "57716.4"}
# docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json, values[11]
NOISE_SEED = 3452


def require(holds: bool | np.bool_) -> None:
    if not holds:
        raise AssertionError


def write_frame(path: Path, seed: int, bodies: list[tuple[float, float, float]]) -> Path:
    """A frame of 700 pixels at 2.5 nanojansky a count, noise 0.1 microjansky; bodies are (east, north, flux)."""
    rng = np.random.default_rng([NOISE_SEED, seed])
    data = rng.normal(0, 0.1, (700, 700))
    for east, north, flux in bodies:
        x, y = 350 - east / hsc.SCALE, 350 + north / hsc.SCALE
        i, j = round(y), round(x)
        data[i - 12 : i + 13, j - 12 : j + 13] += flux * hsc.gaussian(0.5 / hsc.SCALE, x - j, y - i)
    head = fits.Header()
    head["CTYPE1"], head["CTYPE2"] = "RA---TAN", "DEC--TAN"
    head["CRVAL1"], head["CRVAL2"] = PLACE
    head["CRPIX1"] = head["CRPIX2"] = 351.0
    head["CDELT1"], head["CDELT2"] = -hsc.SCALE / 3600, hsc.SCALE / 3600
    flags = fits.Header()
    for k, name in enumerate(hsc.BAD):
        flags["HIERARCH MP_" + name] = k
    scale = fits.BinTableHDU.from_columns([fits.Column("calibrationMean", "D", array=[2.5])])
    scale.header["AR_NAME"] = "PhotoCalib"
    layers = [
        fits.PrimaryHDU(),
        fits.ImageHDU((data * 400).astype(np.float32), head),
        fits.ImageHDU(np.zeros(data.shape, np.int32), flags),
        fits.ImageHDU(np.full(data.shape, 1600.0, np.float32)),
        scale,
    ]
    fits.HDUList(layers).writeto(path)
    return path


@pytest.fixture(autouse=True)
def small(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(hsc, "HALF", 300)


def others(tmp_path: Path, bodies: list[tuple[float, float, float]]) -> list[Any]:
    frames = [write_frame(tmp_path / f"o{k}.fits", 10 + k, bodies) for k in range(2)]
    return [hsc.still_sources((f, ROW, PLACE)) for f in frames]


def test_a_moving_body_is_read_and_a_fixed_star_is_out(tmp_path: Path) -> None:
    star = (20.0, 12.0, 30.0)
    frame = write_frame(tmp_path / "a.fits", 1, [(0.2, -0.3, 6.0), star])
    grid = hsc.box_grid([(0.0, 0.0), (20.0, 12.0), (-20.0, 8.0)])
    a, b = hsc.maps_of((frame, ROW, PLACE, others(tmp_path, [star]), [([], grid)]))[0]
    s, best = hsc.read_boxes(a, b, 0.25 * float(np.median(b)))
    # 6 microjansky over the noise of this star, 0.45, is 13.3
    require(s[0] == pytest.approx(13.3, abs=3) and s[1] < 5 and s[2] < 5)
    require(bool(np.allclose(grid[0, best[0]], (0.2, -0.3), atol=0.11)))
    require(a[0, best[0]] / b[0, best[0]] == pytest.approx(6.0, rel=0.1))


def test_a_planted_body_returns_its_flux(tmp_path: Path) -> None:
    frame = write_frame(tmp_path / "a.fits", 1, [])
    grid = hsc.box_grid([(-12.0, 16.0)])
    a, b = hsc.maps_of((frame, ROW, PLACE, others(tmp_path, []), [([((-12.0, 16.0), 6.0)], grid)]))[0]
    _, best = hsc.read_boxes(a, b, 0.0)
    require(a[0, best[0]] / b[0, best[0]] == pytest.approx(6.0, rel=0.1))


def test_a_place_that_one_other_frame_covers_gives_no_weight(tmp_path: Path) -> None:
    frame = write_frame(tmp_path / "a.fits", 1, [(0.0, 0.0, 6.0)])
    _, b = hsc.maps_of((frame, ROW, PLACE, others(tmp_path, [])[:1], [([], hsc.box_grid([(0.0, 0.0)]))]))[0]
    require(b.max() == 0)


def test_the_single_fit_returns_place_and_brightness(tmp_path: Path) -> None:
    frame = write_frame(tmp_path / "a.fits", 1, [(0.21, -0.13, 6.0)])
    row = hsc.center_of((frame, ROW, PLACE, others(tmp_path, [(0.21, -0.13, 6.0)])))
    require(abs(float(row["east"]) - 0.21) < 0.04 and abs(float(row["north"]) + 0.13) < 0.04)
    require(float(row["magnitude"]) == pytest.approx(23.9 - 2.5 * np.log10(6.0), abs=0.15))
    require(float(row["under_a_source"]) > 0.9)


def test_control_boxes_stay_clear_of_both_home_boxes() -> None:
    rival = np.array([11.0, 5.0])
    centers = np.array(hsc.boxes(rival))
    require(np.hypot(*centers.T).min() > hsc.CLEAR and np.hypot(*(centers - rival).T).min() > hsc.CLEAR)
    require(2 * hsc.REACH < hsc.STEP)


def test_the_short_way_to_pixels_keeps_to_the_plate_and_refuses_a_rough_one() -> None:
    u, v = np.linspace(-800, 700, 40), np.linspace(-300, 800, 30)

    def plate(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return a + 1e-6 * a * b, b - 1e-9 * a**3

    require(bool(np.allclose(hsc.eased(plate, u, v), plate(*np.meshgrid(u, v)), rtol=0, atol=1e-6)))
    with pytest.raises(ValueError, match="not smooth"):
        hsc.eased(lambda a, b: (a + np.sin(a), b), u, v)


def test_a_masked_region_carries_no_weight_at_all() -> None:
    flux = np.random.default_rng([NOISE_SEED, 98]).normal(0, 1, (200, 200))
    flux[:120] = np.nan
    _, weight = hsc.matched(flux, np.ones(flux.shape), 3.0)
    require(np.count_nonzero(weight[:107]) == 0 and weight[140, 100] > 0)


def test_a_plate_moved_against_the_stars_is_measured(tmp_path: Path) -> None:
    spots = [(20.0 * i + 5, 17.0 * j - 30) for i in range(-2, 2) for j in range(4)]
    frame = write_frame(tmp_path / "a.fits", 1, [(e + 0.06, n - 0.04, 40.0) for e, n in spots])
    stars = np.array([[*hsc.moved(PLACE, e, n), 0.0, 0.0] for e, n in spots])
    row = hsc.plate_of((frame, ROW, PLACE, stars))
    require(row["stars"] == len(spots))
    require(abs(float(row["east"]) - 0.06) < 0.01 and abs(float(row["north"]) + 0.04) < 0.01)


def test_an_empty_place_is_no_position(tmp_path: Path) -> None:
    flat = np.zeros((60, 60))
    _, error = hsc.star_fit(flat, np.ones(flat.shape), 30.0, 30.0, 3.0)
    require(bool(np.isinf(error).all()))
    with pytest.raises(ValueError, match="shows no star"):
        hsc.center_of((write_frame(tmp_path / "a.fits", 1, []), ROW, PLACE, []))


def test_a_date_outside_the_planets_tables_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    class Short:
        spline = {"399": type("Spline", (), {"x": np.array([2457000.5, 2457100.5])})()}

    monkeypatch.setattr(hsc, "planets_of", lambda work, long: Short())
    for mjd in (56999.0, 57101.0):
        with pytest.raises(ValueError, match="outside the planets' tables"):
            hsc.places(Path("none"), np.zeros((1, 6)), np.array([mjd]))
