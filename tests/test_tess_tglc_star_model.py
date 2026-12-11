"""Offline invariants of the vendored TGLC ePSF star model (gororoba_quantum/tess)."""

import numpy as np
import pytest

pytest.importorskip("astropy")
import tess_tglc_equivalence as harness  # noqa: E402
from astropy.io import fits  # noqa: E402
from astropy.wcs import WCS  # noqa: E402
from scipy.interpolate import RegularGridInterpolator  # noqa: E402

import qrng_seeds  # noqa: E402
from tess.astrometry import in_model_catalog, persistent_bad_pixels  # noqa: E402
from tess.effective_psf import _low_flux_threshold, fit_psf, get_psf  # noqa: E402
from tess.pixel_quality import build_pixel_mask  # noqa: E402
from tess.star_source import source_from_arrays  # noqa: E402
from tess.star_subtract import fit_cube, median_epsf_grid, subtract_star_model  # noqa: E402


def require(condition: object) -> None:
    if not condition:
        raise AssertionError("condition failed")


SEED_REF = "qrng:docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json#1"


@pytest.fixture(scope="module")
def scene():
    seed = qrng_seeds.resolve(SEED_REF)[0]
    require(seed == 6764)
    data = harness.synthetic_cutout(seed)
    wcs = WCS(fits.Header.fromstring(data["header"], sep="\n"))
    source = source_from_arrays(
        data["catalog"], data["cube"], data["time"], data["quality"], wcs, harness.SECTOR, size=harness.NX
    )
    return data, wcs, source


def test_pixel_mask_excludes_nonfinite_zero_and_dilated_saturation():
    flux = np.full((7, 7), 10.0)
    flux[0, 0], flux[1, 1], flux[4, 4] = np.nan, 0.0, 90000.0
    mask = build_pixel_mask(flux, None, 80000.0, 1)
    require(mask[0, 0] and mask[1, 1] and mask[4, 4])
    require(mask[3, 4] and mask[4, 5] and not mask[3, 3])
    require(not build_pixel_mask(flux, None, None, 0)[3, 4])


def test_persistent_bad_pixels_need_a_never_finite_pixel():
    cube = np.ones((3, 4, 4))
    cube[:, 1, 2] = np.nan
    cube[1, 0, 0] = np.nan
    bad = persistent_bad_pixels(cube)
    require(bad[1, 2] and not bad[0, 0] and bad.sum() == 1)


def test_model_footprint_halo():
    require(bool(in_model_catalog(-6.0, 45.0, (40, 40))) and not bool(in_model_catalog(-6.5, 5.0, (40, 40))))


def test_model_catalog_selection_order_and_positions(scene):
    data, wcs, source = scene
    gaia = source.gaia
    designations = {str(d) for d in gaia["DESIGNATION"]}
    require("Gaia DR3 1003" not in designations and "Gaia DR3 1004" not in designations)
    require(np.all(np.diff(gaia["tess_mag"]) >= 0))
    require(gaia["tess_flux_ratio"].max() == 1.0)
    sector_x = np.asarray(gaia[f"sector_{harness.SECTOR}_x"])
    sector_y = np.asarray(gaia[f"sector_{harness.SECTOR}_y"])
    pixel = wcs.all_world2pix(np.column_stack([gaia["ra_epoch"], gaia["dec_epoch"]]), 0)
    np.testing.assert_allclose(pixel[:, 0], sector_x, atol=1e-6)
    np.testing.assert_allclose(pixel[:, 1], sector_y, atol=1e-6)
    row = list(gaia["DESIGNATION"]).index("Gaia DR3 1005")
    require(gaia["tess_mag"][row] == pytest.approx(gaia["phot_g_mean_mag"][row] - 0.430))


def test_interpolation_matches_independent_kernel(scene):
    _, _, source = scene
    top = int(np.argmin(np.asarray(source.gaia["tess_mag"])))
    x = float(source.gaia[f"sector_{harness.SECTOR}_x"][top])
    y = float(source.gaia[f"sector_{harness.SECTOR}_y"][top])
    solo = type(source)(**{**source.__dict__, "gaia": source.gaia[[top]]})
    solo.gaia["tess_flux_ratio"] = 1.0
    matrix, _, over, xr, yr = get_psf(solo, factor=2, psf_size=11, edge_compression=1e-4)
    kernel = np.arange(over * over, dtype=float).reshape(over, over) % 7.0
    size = solo.size
    fitted = (matrix[: size * size, : over * over] @ kernel.ravel()).reshape(size, size)
    xx, yy = np.meshgrid(np.arange(size), np.arange(size))
    points = np.stack(((yy - y) * 2 + over // 2, (xx - x) * 2 + over // 2), axis=-1)
    oracle = RegularGridInterpolator((np.arange(over), np.arange(over)), kernel, bounds_error=False, fill_value=0)(
        points
    )
    support = (np.abs(xx - xr[0]) <= 5) & (np.abs(yy - yr[0]) <= 5)
    oracle[~support] = 0
    np.testing.assert_allclose(fitted, oracle, atol=2e-13)


def test_fit_recovers_the_model_and_marks_bad_frames(scene):
    data, _, source = scene
    A, _, over, _, _ = get_psf(source, factor=2, psf_size=11, edge_compression=1e-4)
    truth = np.concatenate(
        (np.exp(-0.5 * ((np.arange(over * over) % over - over // 2) ** 2) / 4.0) * 1e3, [0.0, 0.0, 50.0])
    )
    clean = source.__class__(**{**source.__dict__})
    clean.flux = np.repeat((A[: source.size**2] @ truth).reshape(1, source.size, source.size), 3, axis=0)
    clean.mask = np.ma.masked_array(
        np.ones((source.size, source.size)), mask=np.zeros((source.size, source.size), bool)
    )
    fit = fit_cube(A, clean, over, power=0.0, saturation_limit=None)
    sub, failed = subtract_star_model(clean.flux, A, fit, clean.size)
    require(not failed.any() and np.abs(sub).max() < 1e-3 * np.abs(clean.flux).max())
    fits_ = fit_cube(A, source, over, power=1.4, saturation_limit=80000.0, saturation_dilation=1)
    failed_rows = ~np.isfinite(fits_).all(1)
    require(set(np.flatnonzero(failed_rows)) == set(harness.BAD_FRAMES))
    grid = median_epsf_grid(fits_, over, data["quality"] == 0)
    require(grid.shape == (over, over) and np.isfinite(grid).all())


def test_all_masked_frame_returns_nan_row(scene):
    _, _, source = scene
    A, _, over, _, _ = get_psf(source, factor=2, psf_size=11, edge_compression=1e-4)
    require(np.isnan(fit_psf(A, source, over, time=harness.BAD_FRAMES[0])).all())


def test_low_flux_threshold_keeps_numpy1_float32_value():
    flux = np.array([3.0, 1.0, 2.0, 5.0, 4.0], dtype=np.float32)
    usable = np.ones(5, bool)
    median = np.median(flux)
    expected = np.float32(np.float64(0.8) * np.float64(median))
    require(_low_flux_threshold(flux, usable) == expected and _low_flux_threshold(flux, usable).dtype == np.float32)
    flux64 = flux.astype(np.float64)
    require(_low_flux_threshold(flux64, usable) == 0.8 * 3.0)
