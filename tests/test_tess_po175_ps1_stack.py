"""Synthetic checks of docs/evidence/tess-tglc-star-model/po175_ps1_stack.py."""

import io
import math
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("astropy")
pytest.importorskip("scipy")
from astropy.io import fits  # noqa: E402
from astropy.wcs import WCS  # noqa: E402

HERE = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"
sys.path.insert(0, str(HERE))
import po175_ps1_stack as ps1  # noqa: E402

RA, DEC, ZERO, EXPOSURE = 56.0, 38.0, 25.0, 40.0
FIRST, LAST = 55197.0, 57050.0


def require(holds):
    if not holds:
        raise AssertionError


def sky_header():
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs.wcs.crval, wcs.wcs.crpix = [RA, DEC], [ps1.PIXELS / 2 + 1, ps1.PIXELS / 2 + 1]
    wcs.wcs.cdelt = [-ps1.SCALE / 3600, ps1.SCALE / 3600]
    header = wcs.to_header()
    header["HIERARCH FPA.ZP"], header["EXPTIME"] = ZERO, EXPOSURE
    return header


def source(flux, east, north, fwhm):
    y, x = np.mgrid[: ps1.PIXELS, : ps1.PIXELS]
    s, c = fwhm / 2.3548 / ps1.SCALE, ps1.PIXELS / 2
    r2 = (x - c + east / ps1.SCALE) ** 2 + (y - c - north / ps1.SCALE) ** 2
    return flux * np.exp(-r2 / (2 * s**2)) / (2 * math.pi * s**2)


def noise_image(k):
    """Deterministic noise of unit spread: a wave whose phase runs through the plane and differs by image."""
    n = np.arange(ps1.PIXELS**2, dtype=float).reshape(ps1.PIXELS, ps1.PIXELS)
    return math.sqrt(2) * np.sin(2 * math.pi * ((n * 0.6180339887 + k * 0.4142135624) % 1.0 + n**2 * 1e-3 % 1.0))


def row(k, name="r", mjd=FIRST):
    image = f"rings.v3.skycell.1.{k:03d}.wrp.{name}.{int(mjd)}_{k:05d}"
    return {"image": image, "mjd": str(mjd), "filter": name, "ra": str(RA), "dec": str(DEC)}


def store_pair(folder, r, k, extra=0.0, static=0.0):
    (_, warp), (_, stack) = ps1.cutouts(r)
    fits.PrimaryHDU((100 + noise_image(k) + extra + static).astype(np.float32), sky_header()).writeto(folder / warp)
    fits.PrimaryHDU((0.1 * noise_image(k + 50) + static).astype(np.float32), sky_header()).writeto(folder / stack)


def flux_of(magnitude):
    return 10 ** (-0.4 * (magnitude - ZERO - 2.5 * math.log10(EXPOSURE)))


def test_the_offset_shrinks_as_the_orbit_error_does():
    f = ps1.shape([55197.0, 56293.0, 57058.0])
    require(f[0] == pytest.approx(1.0, abs=1e-3))
    require(f[1] == pytest.approx(1.40 / 2.49, abs=0.01))
    require(f[2] == pytest.approx(0.86 / 2.49, abs=0.01))


def test_asinh_counts_are_made_linear():
    counts = np.array([-3.0, 0.0, 5.0, 400.0])
    header = {"BSOFTEN": 2.0, "BOFFSET": 1.0}
    stored = 2.5 / math.log(10) * np.arcsinh((counts - 1.0) / 4.0)
    require(ps1.linear(stored, header) == pytest.approx(counts))
    require(ps1.linear(counts, {}) is counts)


def test_a_body_is_found_at_its_offset_and_magnitude(tmp_path):
    rows = [row(k, mjd=m) for k, m in enumerate(np.linspace(FIRST, LAST, 6))]
    for k, r in enumerate(rows):
        f = float(ps1.shape(float(r["mjd"])))
        store_pair(tmp_path, r, k, extra=source(flux_of(24.0), 4.0 * f, -3.0 * f, 1.19))
    maps = [ps1.exposure_maps((tmp_path, r, [])) for r in rows]
    found = ps1.scan(maps, np.array([float(r["mjd"]) for r in rows]))
    s, dx, dy, flux, _ = found[0.0, 0.0]
    require((dx, dy) == (pytest.approx(4.0, abs=0.3), pytest.approx(-3.0, abs=0.3)))
    require(22.5 - 2.5 * math.log10(flux) == pytest.approx(24.0, abs=0.1))
    require(s > 1.5 * max(v[0] for c, v in found.items() if c != (0.0, 0.0)))


def test_an_injected_body_matches_a_source_in_the_image(tmp_path):
    r = row(0)
    store_pair(tmp_path, r, 0)
    top, weight = ps1.exposure_maps((tmp_path, r, [(np.array([16.0 + 2.0, 0.0]), 24.0)]))
    half = top.shape[0] // 2
    at = half, half + round(18.0 / ps1.STEP)
    require(22.5 - 2.5 * math.log10(top[at] / weight[at]) == pytest.approx(24.0, abs=0.1))


def test_a_static_source_is_masked(tmp_path):
    r = row(0)
    store_pair(tmp_path, r, 0, static=source(60.0, 0.0, 0.0, 1.2))
    top, weight = ps1.exposure_maps((tmp_path, r, []))
    half = top.shape[0] // 2
    require(weight[half, half] == 0.0)
    require(weight[half, half + 60] > 0.0)


def test_s_has_zero_mean_and_unit_spread_on_white_noise(tmp_path):
    rng = np.random.default_rng(39594)
    r, shape = row(0), (ps1.PIXELS, ps1.PIXELS)
    (_, warp), (_, stack) = ps1.cutouts(r)
    fits.PrimaryHDU((100 + rng.normal(0, 3, shape)).astype(np.float32), sky_header()).writeto(tmp_path / warp)
    fits.PrimaryHDU(rng.normal(0, 0.1, shape).astype(np.float32), sky_header()).writeto(tmp_path / stack)
    top, weight = ps1.exposure_maps((tmp_path, r, []))
    s = top[weight > 0] / np.sqrt(weight[weight > 0])
    require(abs(s.mean()) < 0.1)
    require(s.std() == pytest.approx(1.0, abs=0.07))


def test_an_exposure_without_a_usable_stack_gives_no_map(tmp_path):
    r = row(0)
    store_pair(tmp_path, r, 0)
    _, name = ps1.cutouts(r)
    with fits.open(tmp_path / name[1] if isinstance(name, tuple) else tmp_path / name, mode="update") as hdus:
        hdus[0].data[: int(0.8 * hdus[0].data.shape[0])] = np.nan
    require(ps1.exposure_maps((tmp_path, r, [])) is None)


def test_static_sources_do_not_shift_the_sky(tmp_path):
    crowd = sum(source(400.0, 12.0 * i, 12.0 * j, 1.2) for i in range(-4, 5) for j in range(-4, 5))
    means = []
    for name, stars in (("empty", 0.0), ("full", crowd)):
        folder = tmp_path / name
        folder.mkdir()
        store_pair(folder, row(0), 0, static=stars)
        top, weight = ps1.exposure_maps((folder, row(0), []))
        means.append((top[weight > 0] / np.sqrt(weight[weight > 0])).mean())
    require(abs(means[1] - means[0]) < 0.15)


def test_a_stored_stack_is_read_on_the_linear_scale(tmp_path):
    header = sky_header()
    header["BSOFTEN"], header["BOFFSET"] = 2.0, 1.0
    counts = np.array([[-3.0, 0.0], [5.0, 400.0]])
    stored = 2.5 / math.log(10) * np.arcsinh((counts - 1.0) / 4.0)
    fits.PrimaryHDU(stored, header).writeto(tmp_path / "s.fits")
    require(ps1.read_image(tmp_path / "s.fits")[0] == pytest.approx(counts))


def test_two_warps_of_one_exposure_count_once(tmp_path):
    (tmp_path / "cutouts").mkdir()
    rows = [row(0), row(1), row(2, mjd=LAST)]
    for k, r in enumerate(rows):
        store_pair(tmp_path / "cutouts", r, k)
    with fits.open(tmp_path / "cutouts" / ps1.cutouts(rows[0])[0][1], mode="update", memmap=False) as hdus:
        hdus[0].data[: ps1.PIXELS // 2 - 20] = np.nan
    lines = ["image\tmjd\tfilter\tra\tdec"] + ["\t".join(r.values()) for r in rows]
    (tmp_path / "po175-exposures.tsv").write_text("\n".join(lines) + "\n")
    kept, maps = ps1.prepared(tmp_path, "po175", [])
    require([r["image"] for r in kept] == [rows[1]["image"], rows[2]["image"]])
    require(len(maps) == 2)


def test_the_target_cell_is_withheld_until_it_is_opened(tmp_path, monkeypatch, capsys):
    found = {c: (3.0, 0.0, 0.0, 1.0, 0.3) for c in ps1.cells()} | {(0.0, 0.0): (20.0, 0.0, 0.0, 1.0, 0.05)}
    blank = [np.ones((9, 9)), np.ones((9, 9))]
    monkeypatch.setattr(ps1, "prepared", lambda *a: ([row(0), row(1, mjd=LAST)], [blank, blank]))
    monkeypatch.setattr(ps1, "scan", lambda *a: dict(found))
    ps1.search_stage(tmp_path, "po175", False)
    text = capsys.readouterr().out
    require("withheld" in text and "20.0" not in text)
    require("\n0.000\t0.000\t" not in (tmp_path / "po175-cells.tsv").read_text())
    ps1.search_stage(tmp_path, "po175", True)
    require("home cell S 20.00" in capsys.readouterr().out)


def test_a_search_without_data_does_not_read_as_a_null(tmp_path, monkeypatch):
    monkeypatch.setattr(ps1, "prepared", lambda *a: ([row(0)], [None]))
    monkeypatch.setattr(ps1, "scan", lambda *a: {(16.0, 0.0): (3.0, 0.0, 0.0, 1.0, 0.3)})
    with pytest.raises(ValueError, match="null cells"):
        ps1.search_stage(tmp_path, "xv50", False)
    covered = {c: (3.0, 0.0, 0.0, 1.0, 0.3) for c in ps1.cells() if c != (0.0, 0.0)}
    monkeypatch.setattr(ps1, "scan", lambda *a: dict(covered))
    with pytest.raises(ValueError, match="home cell"):
        ps1.search_stage(tmp_path, "xv50", False)


def test_a_cutout_keeps_its_place_on_the_sky(tmp_path):
    header, data = sky_header(), np.zeros((ps1.PIXELS, ps1.PIXELS), np.float32)
    data[250, 200] = 7.0
    whole = io.BytesIO()
    fits.PrimaryHDU(data, header).writeto(whole)
    ra, dec = (float(v) for v in WCS(header).all_pix2world(200, 250, 0))
    ps1.cut(whole.getvalue(), [(tmp_path / "c.fits", ra, dec)])
    out, card = ps1.read_image(tmp_path / "c.fits")
    y, x = np.argwhere(out == 7.0)[0]
    require(WCS(card).all_pix2world(x, y, 0) == pytest.approx([ra, dec], abs=1e-6))
    require(ps1.zero_point(card) == pytest.approx(ZERO + 2.5 * math.log10(EXPOSURE)))
