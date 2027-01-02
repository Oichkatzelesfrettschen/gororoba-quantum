"""The reader of (2015 AB309) in later ZTF seasons, on synthetic images."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

pytest.importorskip("astropy")
pytest.importorskip("scipy")
from astropy.io import fits
from astropy.wcs import WCS

HOME = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
sys.path.insert(0, str(HOME))
import ab309_resonance as rhythm  # noqa: E402
import ab309_ztf_seasons as later  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json, values[12]
NOISE_SEED = 37781
ROW = {
    "filefracday": "20221022409086",
    "field": "1701",
    "ccdid": "2",
    "qid": "3",
    "filtercode": "zr",
    "imgtypecode": "o",
    "ra": "80.0000000",
    "dec": "34.0000000",
}


def require(holds: bool | np.bool_, what: object = "") -> None:
    if not holds:
        raise AssertionError(what)


def image(store: Path, flux: float, east: float, north: float, stream: int = 0, row: dict[str, str] = ROW) -> None:
    """A noisy cutout with one star, this many times the assumed brightness, off the center by so many arcsec."""
    side, pixel, zero, noise = 129, 1.012, 26.2, 6.0
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs.wcs.crval, wcs.wcs.crpix = [80.0, 34.0], [65.0, 65.0]
    # east to the left and turned by 10 degrees
    c, s = np.cos(0.17), np.sin(0.17)
    wcs.wcs.cd = np.array([[-c, s], [s, c]]) * pixel / 3600
    gy, gx = np.mgrid[:25, :25] - 12.0
    psf = np.exp(-(gx**2 + gy**2) / 2 / 1.1**2)
    x, y = wcs.all_world2pix(80 + east / 3600 / np.cos(np.radians(34)), 34 + north / 3600, 0)
    py, px = np.mgrid[:side, :side]
    star = np.exp(-((px - x) ** 2 + (py - y) ** 2) / 2 / 1.1**2) / psf.sum()
    counts = flux * 10 ** (-0.4 * (later.BRIGHT["zr"] - zero))
    data = np.random.default_rng([NOISE_SEED, stream]).normal(3.0, noise, (side, side)) + counts * star
    header = wcs.to_header()
    header["MAGZP"] = zero
    names = later.stack.names(row)[1]
    fits.writeto(store / names[0], data.astype("f4"), header)
    fits.writeto(store / names[1], psf.astype("f4"))


def test_a_planted_star_returns_its_flux_at_its_place(tmp_path: Path) -> None:
    flux = []
    for stream in range(12):
        store = tmp_path / str(stream)
        store.mkdir()
        image(store, 8.0, 7.0, -12.0, stream)
        found = later.frame_map((store, ROW))
        if found is None:
            raise AssertionError
        top, weight = found
        score = np.divide(top, np.sqrt(weight), out=np.zeros_like(top), where=weight > 0)
        north, east = np.unravel_index(score.argmax(), score.shape)
        require(abs(east - later.EXTENT - 7) <= 1 and abs(north - later.EXTENT + 12) <= 1)
        place = (later.EXTENT - 12, later.EXTENT + 7)
        flux.append(top[place] / weight[place])
    require(np.mean(flux) == pytest.approx(8.0, rel=0.08))


def test_an_empty_image_gives_scores_of_unit_scatter(tmp_path: Path) -> None:
    image(tmp_path, 0.0, 0.0, 0.0)
    found = later.frame_map((tmp_path, ROW))
    if found is None:
        raise AssertionError
    top, weight = found
    require((top / np.sqrt(weight)).std() == pytest.approx(1.0, abs=0.15))


def test_a_body_stands_in_each_part_of_a_season_and_not_in_mixed_nights(tmp_path: Path) -> None:
    rows = [
        {**ROW, "filefracday": f"{20221001409086 + k * 1000000}", "mjd_mid": str(59862.4 + k), "filtercode": "zr"}
        for k in range(28)
    ]
    for k, row in enumerate(rows):
        image(tmp_path, 1.5, 1.0, -1.0, 200 + k, row)
    parts = later.quarters((tmp_path, "one", rows))
    require(
        all(abs(float(parts[f"east_{q}"]) - 1) < 1 and abs(float(parts[f"north_{q}"]) + 1) < 1 for q in range(1, 5)),
        parts,
    )
    season = {"season": "one", "error_east": "1", "error_north": "1"}
    read = later.apart((tmp_path, season, rows, 0))
    require(read["nights"] == "28" and read["S_zr"] == read["S_by_night"], read)
    require(read["images_zg"] == "0" and read["S_zg"] == "-" and read["images_zr"] == "28", read)
    nothing = np.zeros((2 * later.EXTENT + 1, 2 * later.EXTENT + 1))
    require(np.isnan(later.home_score(nothing, nothing, (2, 2))))
    require(
        float(read["least_without_one_night"]) > 0.9 * float(read["S_by_night"]) > float(read["largest_mixed"]), read
    )


def test_a_sum_leaves_out_one_wild_image_and_keeps_the_body() -> None:
    size = 2 * later.EXTENT + 1
    rng = np.random.default_rng([NOISE_SEED, 100])
    maps = [(rng.normal(1.0, 1.0, (size, size)), np.ones((size, size))) for _ in range(40)]
    maps[3][0][10, 10] = 80.0
    top, weight = later.sums(maps)
    require(weight[10, 10] < weight.max())
    require(top[10, 10] / np.sqrt(weight[10, 10]) < 12)
    require((top / weight).mean() == pytest.approx(1.0, abs=0.05))


def test_boxes_are_apart_and_inside() -> None:
    for half in ((2, 2), (8, 3)):
        some = later.boxes(half)
        require((0, 0) in some and len(some) >= 24)
        require(all(abs(e) + half[0] <= later.EXTENT and abs(n) + half[1] <= later.EXTENT for e, n in some))
        require(sorted({e for e, _ in some})[1] - sorted({e for e, _ in some})[0] == 2 * half[0] + 3)


def test_a_season_changes_in_july() -> None:
    found = [later.season_of(m) for m in (58849.0, 59029.0, 59031.0, 61400.0)]
    require(found == ["2019-20", "2019-20", "2020-21", "2026-27"], found)


def test_the_archive_is_asked_once_for_a_span(monkeypatch: pytest.MonkeyPatch) -> None:
    asked: list[str] = []

    def get(url: str, *_: Any) -> bytes:
        asked.append(url)
        return b"obsjd,ra1\n2459000.5,10\n"

    monkeypatch.setattr(later.warps, "get", get)
    track = np.array([[79.0, 33.0], [81.0, 34.0]])
    require(later.listing((59000.0, 59300.0, track)) == [{"obsjd": "2459000.5", "ra1": "10"}])
    require(len(asked) == 1 and "POS=80.0000%2C33.5000" in asked[0] and "SIZE=1.77" in asked[0])


def test_the_top_lies_between_pixels_and_stays_put_at_an_edge() -> None:
    gy, gx = np.mgrid[:9, :9]
    score = 10 - (gx - 4.3) ** 2 - (gy - 3.8) ** 2
    east, north = later.summit(score, 4, 4)
    require(np.allclose((east + later.EXTENT, north + later.EXTENT), (4.3, 3.8)))
    require(later.summit(score[:, :5], 4, 4)[0] + later.EXTENT == 4)


def test_elements_return_a_known_ellipse() -> None:
    a, e, peri, eccentric = 39.5, 0.25, 0.7, 1.1
    flat = np.array([a * (np.cos(eccentric) - e), a * np.sqrt(1 - e**2) * np.sin(eccentric)])
    rate = np.sqrt(rhythm.GM_SUN / a**3) / (1 - e * np.cos(eccentric))
    speed = rate * np.array([-a * np.sin(eccentric), a * np.sqrt(1 - e**2) * np.cos(eccentric)])
    c, s, tilt = np.cos(peri), np.sin(peri), 0.3
    state = []
    for x, y in (flat, speed):
        u, w = c * x - s * y, s * x + c * y
        state += [u, w * np.cos(tilt), w * np.sin(tilt)]
    got = rhythm.elements(np.array(state))
    mean = peri + eccentric - e * np.sin(eccentric)
    require(np.allclose([got[0], got[1], *np.cos([got[2], got[3]])], [a, e, np.cos(peri), np.cos(mean)]), got)


def test_a_turning_angle_is_no_swing_and_a_bounded_one_is() -> None:
    def states(a: float, e: float, peri: np.ndarray, mean: np.ndarray) -> np.ndarray:
        x = mean.copy()
        for _ in range(60):
            x -= (x - e * np.sin(x) - mean) / (1 - e * np.cos(x))
        b = np.sqrt(1 - e**2)
        rate = np.sqrt(rhythm.GM_SUN / a**3) / (1 - e * np.cos(x))
        flat = a * np.array([np.cos(x) - e, b * np.sin(x)]), a * rate * np.array([-np.sin(x), b * np.cos(x)])
        c, s, none = np.cos(peri), np.sin(peri), np.zeros_like(mean)
        return np.stack([w for u, v in flat for w in (c * u - s * v, s * u + c * v, none)], 1)

    def reading(turns: float, half: float) -> dict[str, str]:
        t = np.linspace(0, 1, 2000)
        angle = np.pi + 2 * np.pi * turns * t + half * np.sin(40 * t)
        peri = 0.4 + 0.2 * t
        out = np.zeros((2000, 6, 6))
        out[:, 4] = states(30, 0.01, 0 * t, 5 * t)
        out[:, 5] = states(39.5, 0.2, peri, (angle + 2 * 5 * t - 2 * peri) / 3)
        return rhythm.reading(out, 5)

    require(reading(5, 0)["swings"] == "no")
    swing = reading(0, 1.5)
    require(swing["swings"] == "yes" and abs(float(swing["angle_span"]) - 172) < 2, swing)
