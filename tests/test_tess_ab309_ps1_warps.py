"""The Pan-STARRS read of (2015 AB309): a planted body comes back at its place and brightness, a star does not."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))
import ab309_ps1_warps as warps  # noqa: E402

PLACE = np.array([54.0, 20.0])
# docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json, values[10]
NOISE_SEED = 57339
NAMES = [f"rings.v3.skycell.1.2.wrp.r.5{k}000_00000.fits" for k in range(5)]


def require(holds: bool | np.bool_) -> None:
    if not holds:
        raise AssertionError


def image(rng: np.random.Generator, bodies: list[tuple[float, float, float]], side: int = 1800) -> fits.HDUList:
    data = rng.normal(0.0, 0.5, (side, side))
    for x, y, flux in bodies:
        i, j = round(y), round(x)
        data[i - 10 : i + 11, j - 10 : j + 11] += flux * warps.star(4.4, x - j, y - i)
    head = fits.Header()
    head["CTYPE1"], head["CTYPE2"] = "RA---TAN", "DEC--TAN"
    head["CRVAL1"], head["CRVAL2"] = PLACE
    head["CRPIX1"] = head["CRPIX2"] = side / 2 + 1
    head["CDELT1"], head["CDELT2"] = -warps.SCALE / 3600, warps.SCALE / 3600
    head["EXPTIME"], head["FPA.ZP"], head["CHIP.SEEING"] = 40.0, 25.0 - 2.5 * np.log10(40.0), 4.4
    return fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(data.astype(np.float32), head)])


@pytest.fixture
def work(tmp_path: Path) -> Path:
    """One exposure with a body of r 21 at the place, a star 20 arcsec east of it, and four references with the star."""
    (tmp_path / "warps").mkdir()
    rng = np.random.default_rng(NOISE_SEED)
    star = (900.0 - 80.0, 900.0, 4000.0)
    for k, name in enumerate(NAMES):
        body = [(900.3, 899.8, 10 ** (0.4 * 4.0))] if k == 0 else []
        image(rng, [star, *body]).writeto(tmp_path / "warps" / name)
    return tmp_path


def exposed(task: tuple[Any, ...]) -> tuple[Any, ...]:
    maps = warps.exposure(task)
    if maps is None:
        raise AssertionError("the exposure was left out")
    return maps


def row(references: list[str]) -> dict[str, str]:
    return {
        "filter": "r",
        "mjd": "50000",
        "warp": "/x/" + NAMES[0],
        "references": ",".join("/x/" + n for n in references),
    }


def test_a_body_is_read_at_its_place_and_the_star_is_out(work: Path) -> None:
    maps = exposed((work, row(NAMES[1:]), PLACE, []))
    top, weight = warps.sampled(maps, np.array([PLACE, warps.moved(PLACE, (20.0, 0.0))]))
    require(22.5 - 2.5 * np.log10(top[0] / weight[0]) == pytest.approx(21.0, abs=0.15))
    require(top[0] / np.sqrt(weight[0]) > 8)
    require(weight[1] == 0.0)


def test_planted_bodies_carry_their_magnitude_and_filter_color(work: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(warps, "HALF", 320)
    there = np.array([warps.moved(PLACE, (15.0 * i, 15.0 * j)) for i in range(-4, 4) for j in (-4, -3, -2, 2, 3, 4)])
    for band in warps.COLOR:
        task = {**row(NAMES[1:]), "filter": band}
        maps = exposed((work, task, PLACE, [(p, 21.3) for p in there]))
        top, weight = warps.sampled(maps, there)
        require(22.5 - 2.5 * np.log10(np.mean(top / weight)) == pytest.approx(21.3, abs=0.15))


def test_an_exposure_with_one_reference_is_not_used(work: Path) -> None:
    require(warps.exposure((work, row(NAMES[1:2]), PLACE, [])) is None)


def test_references_that_miss_the_place_leave_the_exposure_out(work: Path) -> None:
    for name in NAMES[2:]:
        with fits.open(work / "warps" / name, mode="update") as hdus:
            hdus[1].data[:] = np.nan
            hdus[1].data[900, 900] = 0.0
    require(warps.exposure((work, row(NAMES[1:]), PLACE, [])) is None)


def test_references_come_from_other_nights() -> None:
    times = np.array([100.0, 100.01, 101.0, 150.0, 150.01, 200.0, 300.0, 400.0, 500.0])
    held = warps.spread_out(times, 100.0)
    require(len(held) == warps.REFERENCES)
    require(np.all(np.abs(times[held] - 100.0) >= warps.APART))
    require(len({int(times[k]) for k in held}) == len(held))


def test_the_control_cells_leave_the_home_block_out() -> None:
    cells = warps.cells()
    require(len(cells) == 160)
    require(min(max(abs(x), abs(y)) for x, y in cells) == 2 * warps.STEP)


def test_an_archive_name_cannot_leave_the_store(tmp_path: Path) -> None:
    for name in ("/a/../../etc/passwd", "/x/other.fits", "/x/rings.v3.skycell.1.wrp.r.5.txt"):
        with pytest.raises(ValueError, match="unexpected archive name"):
            warps.local(tmp_path, name)


def test_the_plan_holds_other_nights_and_no_published_night() -> None:
    with (warps.OUT / "plan.tsv").open() as f:
        plan = list(csv.DictReader(f, delimiter="\t"))
    published = {57036, 57044, 57046}
    require(len(plan) == 77)
    require(not {int(float(r["mjd"])) for r in plan} & published)
    require(sum(float(r["mjd"]) < warps.SPLIT for r in plan) == 57)


def test_profile_width_returns_a_gaussian() -> None:
    grid = np.arange(-12, 13) * 0.25
    gx, gy = np.meshgrid(grid, grid)
    flux = 0.7 * np.exp(-4 * np.log(2) * ((gx - 0.2) ** 2 + (gy + 0.1) ** 2) / 1.4**2)
    require(bool(np.allclose(warps.profile_width(flux, grid), (1.4, 0.2, -0.1), atol=1e-6)))


def test_scores_refuses_a_thin_cell() -> None:
    s = warps.scores(np.array([3.0, 3.0]), np.array([1.0, 4.0]), 2.0)
    require(s[0] == -np.inf and s[1] == 1.5)


def test_sources_of_one_body_in_three_filters_read_one_r(work: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The fluxes are written into the image here: r 21.3, g - r 0.42 and r - i 0.20, at zero point 25."""
    monkeypatch.setattr(warps, "HALF", 320)

    def read(band: str, change: float) -> tuple[float, float]:
        with fits.open(work / "warps" / NAMES[0], mode="update") as hdus:
            hdus[1].data[890:911, 890:911] += change * warps.star(4.4, 0.3, -0.2)
        top, weight = warps.sampled(exposed((work, {**row(NAMES[1:]), "filter": band}, PLACE, [])), PLACE[None])
        return float(top[0]), float(weight[0])

    read("r", -(10 ** (0.4 * (25 - 21.0))))
    for band, magnitude in (("g", 21.72), ("r", 21.30), ("i", 21.10)):
        flux = 10 ** (0.4 * (25 - magnitude))
        # the same noise stands in both images, so their difference is the source alone
        bare, _ = read(band, 0.0)
        top, weight = read(band, flux)
        read(band, -flux)
        require(22.5 - 2.5 * np.log10((top - bare) / weight) == pytest.approx(21.3, abs=0.06))


def test_the_fetch_never_passes_its_byte_limit(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    plan = [{"warp": f"/x/rings.v3.skycell.{k}.fits", "references": ""} for k in range(12)]
    monkeypatch.setattr(warps, "read_rows", lambda path: plan)
    monkeypatch.setattr(warps, "LIMIT_BYTES", 350)
    monkeypatch.setattr(warps, "size_of", lambda url: 100)
    monkeypatch.setattr(warps, "get", lambda url: bytes(100))
    with pytest.raises(RuntimeError, match="byte limit"):
        warps.fetch_stage(tmp_path)
    held = list((tmp_path / "warps").iterdir())
    require(len(held) == 3 and all(p.suffix == ".fits" for p in held))


def test_a_file_shorter_than_stated_is_not_kept(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(warps, "read_rows", lambda path: [{"warp": "/x/rings.v3.skycell.a.fits", "references": ""}])
    monkeypatch.setattr(warps, "size_of", lambda url: 100)
    monkeypatch.setattr(warps, "get", lambda url: bytes(60))
    with pytest.raises(OSError, match="60 bytes"):
        warps.fetch_stage(tmp_path)
    require(not list((tmp_path / "warps").iterdir()))
