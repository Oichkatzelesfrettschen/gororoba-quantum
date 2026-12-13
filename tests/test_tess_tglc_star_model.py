"""Offline invariants of the vendored TGLC ePSF star model (gororoba_quantum/tess)."""

import pickle

import numpy as np
import pytest
import tess_tglc_equivalence as harness
from astropy.io import fits
from astropy.table import Table
from astropy.wcs import WCS
from scipy.interpolate import RegularGridInterpolator

import tess.star_subtract as star_subtract
from tess.astrometry import in_model_catalog, persistent_bad_pixels, propagate_catalog_positions
from tess.effective_psf import _fit_linear_model, _low_flux_threshold, _target_psf_model, fit_psf, get_psf
from tess.pixel_quality import build_pixel_mask, saturation_compare_dtype
from tess.star_source import model_catalog, source_from_arrays
from tess.star_subtract import fit_cube, frame_subtractor, median_epsf_grid, subtract_star_model


def require(condition: object) -> None:
    if not condition:
        raise AssertionError("condition failed")


@pytest.fixture(scope="module")
def scene():
    data = harness.synthetic_cutout(harness.SYNTHETIC_CUTOUT_SEED)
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


@pytest.mark.parametrize("median", [9.0, 21.0])
def test_low_flux_threshold_keeps_numpy1_float32_value(median):
    # At a median of 3 the NumPy 1 and NumPy 2 products round to one float32; at 9 and 21 they differ by one step.
    flux = np.array([median] * 3 + [1.0e6] * 4, dtype=np.float32)
    usable = np.array([True] * 3 + [False] * 4)
    expected = np.float32(np.float64(0.8) * np.float64(median))
    naive = np.float32(0.8) * np.float32(median)
    require(naive != expected)
    threshold = _low_flux_threshold(flux, usable)
    require(threshold == expected and threshold.dtype == np.float32)
    require(not expected < threshold and expected < naive)
    flux64 = flux.astype(np.float64)
    require(_low_flux_threshold(flux64, usable) == 0.8 * median)


def test_low_flux_threshold_of_integer_flux_stays_float64():
    flux = np.array([2, 3, 4], dtype=np.int32)
    threshold = _low_flux_threshold(flux, np.ones(3, bool))
    require(threshold == np.float64(0.8) * 3.0 and threshold.dtype == np.float64)
    require(flux[0] < threshold)


def test_saturation_limit_of_typed_float64_compares_in_float32():
    flux = np.full((5, 5), 10.0, dtype=np.float32)
    flux[2, 2], flux[0, 4] = 80000.0, 79999.9
    for limit in (80000.0 + 1 / 512, np.float64(80000.0 + 1 / 512)):
        mask = build_pixel_mask(flux, None, limit, 0)
        require(mask[2, 2] and not mask[0, 4] and mask.sum() == 1)


@pytest.mark.parametrize("limit", [1e100, np.float64(1e100), 3.4028236e38])
def test_saturation_limit_beyond_the_float32_range_compares_in_float64(limit):
    flux = np.full((5, 5), 10.0, dtype=np.float32)
    flux[2, 2] = np.finfo(np.float32).max
    mask = build_pixel_mask(flux, None, limit, 1)
    require(not mask.any())


@pytest.mark.skipif(bool(np.finfo(np.longdouble).max <= np.finfo(np.float64).max), reason="longdouble is float64 here")
def test_saturation_limit_just_above_the_float64_maximum_does_not_round_down_to_it():
    flux = np.full((5, 5), 10.0)
    flux[2, 2] = np.finfo(np.float64).max
    # A quarter of a float64 step above the maximum rounds to the maximum in float64; the longdouble comparison keeps
    # the pixel below the limit, as NumPy 1 promotion did.
    limit = np.longdouble(np.finfo(np.float64).max) + np.ldexp(np.longdouble(1), 969)
    require(np.float64(limit) == np.finfo(np.float64).max)
    mask = build_pixel_mask(flux, None, limit, 0)
    require(not mask.any())


WIDE_LONGDOUBLE = bool(np.finfo(np.longdouble).max > np.finfo(np.float64).max)

# Masks printed by the stock build_pixel_mask under NumPy 1.26.4 (CPython 3.11, tglc 0.8.1) for a 3 x 4 image of ones
# whose first pixels hold the listed values, at zero dilation: flux dtype, leading pixel values, limit, row-major mask.
NUMPY_1_SATURATION_MASKS = [
    ("float32", "[2**24, 2**24 + 2]", "np.int32(2**24 + 1)", "010000000000"),
    ("float32", "[2**24, 2**24 + 2]", "np.int64(2**24 + 1)", "010000000000"),
    ("float32", "[2**24, 2**24 + 2]", "2**24 + 1", "010000000000"),
    ("float32", "[65534, 65535, 65536]", "np.uint16(65535)", "011000000000"),
    ("float32", "[0.5, 1, 2]", "np.int64(1)", "011111111111"),
    ("float32", "[0.5, 1, 2]", "np.int16(1)", "011111111111"),
    ("float32", "[79999, 80000, 80001]", "80000", "011000000000"),
    ("float32", "[79999.9, 80000.0, 80000.0078125]", "80000 + 1 / 512", "011000000000"),
    ("float32", "[79999.9, 80000.0, 80000.0078125]", "np.float64(80000 + 1 / 512)", "011000000000"),
    ("float32", "[79999.9, 80000.0, 80000.0078125]", "np.float32(80000)", "011000000000"),
    ("float32", "[np.finfo(np.float32).max, 1e30]", "3.4028236e38", "000000000000"),
    ("float32", "[np.finfo(np.float32).max, 1e30]", "np.float64(1e100)", "000000000000"),
    ("float32", "[np.finfo(np.float32).max, 1e30]", "np.finfo(np.float32).max", "100000000000"),
    ("float16", "[59968, 60000, 60032]", "np.float64(60016.0)", "001000000000"),
    ("float16", "[60000, 65504]", "80000.0", "000000000000"),
    ("float16", "[1000, 1000.5, 1001]", "1000.3", "011000000000"),
    ("float16", "[60000, 65504]", "np.int32(65536)", "000000000000"),
    ("float64", "[79999.99999, 80000.0]", "np.float32(80000)", "010000000000"),
    ("float64", "[79999.99999, 80000.0]", "80000.0", "010000000000"),
    ("float64", "[2**24, 2**24 + 1]", "np.int32(2**24 + 1)", "010000000000"),
    (
        "float64",
        "[np.finfo(np.float64).max, 1.0]",
        "np.longdouble(np.finfo(np.float64).max) + np.ldexp(np.longdouble(1), 969)",
        "000000000000",
    ),
    ("longdouble", "[79999.9, 80000.0, 80000.0078125]", "np.float64(80000 + 1 / 512)", "001000000000"),
    (
        "longdouble",
        "[80000, np.longdouble(80000) + np.ldexp(np.longdouble(1), -40)]",
        "np.longdouble(80000) + np.ldexp(np.longdouble(1), -40)",
        "010000000000",
    ),
    ("int32", "[79999, 80000, 80001]", "80000.0", "011000000000"),
    ("int16", "[29999, 30000, 30001]", "np.float32(30000)", "011000000000"),
    ("int16", "[99, 100, 101]", "100.000000001", "001000000000"),
    ("uint16", "[99, 100, 101]", "100.000000001", "001000000000"),
    ("int32", "[99, 100, 101]", "100.000000001", "001000000000"),
    ("int16", "[99, 100, 101]", "99.999999999", "011000000000"),
    ("uint16", "[99, 100, 101]", "99.999999999", "011000000000"),
    ("int32", "[99, 100, 101]", "99.999999999", "011000000000"),
    ("float32", "[99, 100, 101]", "100.000000001", "011000000000"),
    ("uint64", "[2**53, 2**53 + 2]", "np.int64(2**53 + 1)", "010000000000"),
    ("uint64", "[2**53, 2**53 + 2]", "2**53 + 1", "010000000000"),
    ("int64", "[2**53, 2**53 + 2]", "np.uint64(2**53 + 1)", "010000000000"),
    ("int64", "[2**53, 2**53 + 2]", "np.int64(2**53 + 1)", "010000000000"),
    ("int64", "[2**63 - 1, 2**62]", "np.uint64(2**63 + 1)", "000000000000"),
    ("int64", "[2**63 - 1, 2**62]", "2**63 + 1", "000000000000"),
    ("int8", "[100, 127]", "200", "000000000000"),
    ("int8", "[100, 127]", "np.int64(200)", "000000000000"),
    ("int8", "[100, 127]", "np.int16(1000)", "000000000000"),
    ("int8", "[100, 127]", "np.uint8(200)", "000000000000"),
    ("int8", "[126, 127]", "127", "010000000000"),
    ("uint8", "[200, 255]", "300", "000000000000"),
    ("uint8", "[200, 255]", "np.int64(300)", "000000000000"),
    ("uint8", "[200, 255]", "np.int32(70000)", "000000000000"),
    ("uint8", "[254, 255]", "255", "010000000000"),
]


@pytest.mark.parametrize(
    ("dtype", "values", "limit", "expected"),
    NUMPY_1_SATURATION_MASKS,
    ids=[f"{dtype}-{limit}" for dtype, _, limit, _ in NUMPY_1_SATURATION_MASKS],
)
def test_saturation_limit_masks_like_numpy_1(dtype, values, limit, expected):
    if not WIDE_LONGDOUBLE and "longdouble" in f"{dtype} {values} {limit}":
        pytest.skip("longdouble is float64 here")
    flux = np.ones((3, 4), dtype=dtype)
    flux.flat[: len(eval(values, {"np": np}))] = np.array(eval(values, {"np": np}), dtype=dtype)
    mask = build_pixel_mask(flux, None, eval(limit, {"np": np}), 0)
    require("".join("1" if bit else "0" for bit in mask.ravel()) == expected)


# result_type(array of the flux dtype, scalar limit) under NumPy 1.26.4: flux dtype, limit, comparison dtype.
NUMPY_1_COMPARISON_DTYPES = """
bool 200 int64
bool np.int64(200) int64
bool np.uint8(200) uint8
bool 127 int64
bool np.int8(127) int8
bool 128 int64
bool np.int64(9007199254740993) int64
bool np.uint64(9223372036854775808) uint64
bool 9223372036854775808 uint64
bool np.uint64(18446744073709551615) uint64
bool 100.000000001 float64
bool np.float32(100.000000001) float32
bool 65505.0 float64
bool np.float16(65504.0) float16
bool 3.5e38 float64
bool np.longdouble('1e4000') float128
bool 65536 int64
int8 200 int16
int8 np.int64(200) int16
int8 np.uint8(200) int16
int8 127 int8
int8 np.int8(127) int8
int8 128 int16
int8 np.int64(9007199254740993) int64
int8 np.uint64(9223372036854775808) float64
int8 9223372036854775808 float64
int8 np.uint64(18446744073709551615) float64
int8 100.000000001 float64
int8 np.float32(100.000000001) float32
int8 65505.0 float64
int8 np.float16(65504.0) float16
int8 3.5e38 float64
int8 np.longdouble('1e4000') float128
int8 65536 int32
uint8 200 uint8
uint8 np.int64(200) uint8
uint8 np.uint8(200) uint8
uint8 127 uint8
uint8 np.int8(127) uint8
uint8 128 uint8
uint8 np.int64(9007199254740993) uint64
uint8 np.uint64(9223372036854775808) uint64
uint8 9223372036854775808 uint64
uint8 np.uint64(18446744073709551615) uint64
uint8 100.000000001 float64
uint8 np.float32(100.000000001) float32
uint8 65505.0 float64
uint8 np.float16(65504.0) float16
uint8 3.5e38 float64
uint8 np.longdouble('1e4000') float128
uint8 65536 uint32
int16 200 int16
int16 np.int64(200) int16
int16 np.uint8(200) int16
int16 127 int16
int16 np.int8(127) int16
int16 128 int16
int16 np.int64(9007199254740993) int64
int16 np.uint64(9223372036854775808) float64
int16 9223372036854775808 float64
int16 np.uint64(18446744073709551615) float64
int16 100.000000001 float64
int16 np.float32(100.000000001) float32
int16 65505.0 float64
int16 np.float16(65504.0) float32
int16 3.5e38 float64
int16 np.longdouble('1e4000') float128
int16 65536 int32
int64 200 int64
int64 np.int64(200) int64
int64 np.uint8(200) int64
int64 127 int64
int64 np.int8(127) int64
int64 128 int64
int64 np.int64(9007199254740993) int64
int64 np.uint64(9223372036854775808) float64
int64 9223372036854775808 float64
int64 np.uint64(18446744073709551615) float64
int64 100.000000001 float64
int64 np.float32(100.000000001) float64
int64 65505.0 float64
int64 np.float16(65504.0) float64
int64 3.5e38 float64
int64 np.longdouble('1e4000') float128
int64 65536 int64
uint64 200 uint64
uint64 np.int64(200) uint64
uint64 np.uint8(200) uint64
uint64 127 uint64
uint64 np.int8(127) uint64
uint64 128 uint64
uint64 np.int64(9007199254740993) uint64
uint64 np.uint64(9223372036854775808) uint64
uint64 9223372036854775808 uint64
uint64 np.uint64(18446744073709551615) uint64
uint64 100.000000001 float64
uint64 np.float32(100.000000001) float64
uint64 65505.0 float64
uint64 np.float16(65504.0) float64
uint64 3.5e38 float64
uint64 np.longdouble('1e4000') float128
uint64 65536 uint64
float16 200 float16
float16 np.int64(200) float16
float16 np.uint8(200) float16
float16 127 float16
float16 np.int8(127) float16
float16 128 float16
float16 np.int64(9007199254740993) float64
float16 np.uint64(9223372036854775808) float64
float16 9223372036854775808 float64
float16 np.uint64(18446744073709551615) float64
float16 100.000000001 float16
float16 np.float32(100.000000001) float16
float16 65505.0 float32
float16 np.float16(65504.0) float16
float16 3.5e38 float64
float16 np.longdouble('1e4000') float128
float16 65536 float64
float32 200 float32
float32 np.int64(200) float32
float32 np.uint8(200) float32
float32 127 float32
float32 np.int8(127) float32
float32 128 float32
float32 np.int64(9007199254740993) float64
float32 np.uint64(9223372036854775808) float64
float32 9223372036854775808 float64
float32 np.uint64(18446744073709551615) float64
float32 100.000000001 float32
float32 np.float32(100.000000001) float32
float32 65505.0 float32
float32 np.float16(65504.0) float32
float32 3.5e38 float64
float32 np.longdouble('1e4000') float128
float32 65536 float64
float64 200 float64
float64 np.int64(200) float64
float64 np.uint8(200) float64
float64 127 float64
float64 np.int8(127) float64
float64 128 float64
float64 np.int64(9007199254740993) float64
float64 np.uint64(9223372036854775808) float64
float64 9223372036854775808 float64
float64 np.uint64(18446744073709551615) float64
float64 100.000000001 float64
float64 np.float32(100.000000001) float64
float64 65505.0 float64
float64 np.float16(65504.0) float64
float64 3.5e38 float64
float64 np.longdouble('1e4000') float128
float64 65536 float64
float16 1j complex64
float32 1j complex64
float64 1j complex128
float32 np.complex128(1j) complex64
float32 np.complex64(1j) complex64
float64 np.complex64(1j) complex128
float16 np.complex128(1j) complex64
float32 1e300j complex128
float32 1e40j complex128
int16 1j complex128
int16 np.complex64(1j) complex64
bool 1j complex128
"""


@pytest.mark.parametrize("row", NUMPY_1_COMPARISON_DTYPES.split("\n")[1:-1])
def test_saturation_compare_dtype_is_the_numpy_1_result_type(row):
    dtype, limit, expected = row.split()
    if not WIDE_LONGDOUBLE and "longdouble" in limit:
        pytest.skip("longdouble is float64 here")
    require(str(saturation_compare_dtype(np.dtype(dtype), eval(limit, {"np": np}))) == expected)


@pytest.mark.skipif(bool(np.finfo(np.longdouble).max <= np.finfo(np.float64).max), reason="longdouble is float64 here")
def test_saturation_limit_of_a_longdouble_keeps_its_own_precision_for_longdouble_flux():
    flux = np.ones((3, 4), dtype=np.longdouble)
    flux[0, 0], flux[0, 1] = 80000, np.longdouble(80000) + np.ldexp(np.longdouble(1), -40)
    limit = np.longdouble(80000) + np.ldexp(np.longdouble(1), -40)
    require(np.float64(limit) == 80000.0)
    mask = build_pixel_mask(flux, None, limit, 0)
    require(not mask[0, 0] and mask[0, 1] and mask.sum() == 1)


def test_saturation_limit_at_the_float32_maximum_masks_that_value():
    flux = np.full((5, 5), 10.0, dtype=np.float32)
    flux[2, 2] = np.finfo(np.float32).max
    mask = build_pixel_mask(flux, None, float(np.finfo(np.float32).max), 0)
    require(mask[2, 2] and mask.sum() == 1)


def test_power_of_typed_float64_weights_float32_flux_like_python_float(scene):
    _, _, source = scene
    A, _, over, _, _ = get_psf(source, factor=2, psf_size=11, edge_compression=1e-4)
    require(source.flux.dtype == np.float32)
    plain = fit_psf(A, source, over, power=1.4, time=0)
    typed = fit_psf(A, source, over, power=np.float64(1.4), time=0)
    require(np.isfinite(plain).all())
    np.testing.assert_array_equal(typed, plain)


def test_median_epsf_grid_takes_the_median_of_usable_finite_frames():
    over = 3
    base = np.arange(over * over, dtype=float)
    e_psf = np.full((7, over * over + 3), 7.0)
    for frame, offset in enumerate([0.0, 1.0, 2.0, 3.0, 100.0]):
        e_psf[frame, : over * over] = base + offset
    e_psf[5] = np.nan
    e_psf[6, : over * over] = -1.0e6
    usable = np.array([True] * 6 + [False])
    np.testing.assert_array_equal(median_epsf_grid(e_psf, over, usable), (base + 2.0).reshape(over, over))


def test_median_epsf_grid_without_a_usable_frame_is_nan():
    e_psf = np.full((3, 12), np.nan)
    grid = median_epsf_grid(e_psf, 3, np.ones(3, bool))
    require(grid.shape == (3, 3) and np.isnan(grid).all())


def _catalog(rows):
    names = ("DESIGNATION", "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "ra", "dec", "pmra", "pmdec")
    return Table(rows=rows, names=names)


def test_proper_motion_moves_the_catalog_position_linearly(scene):
    data, _, _ = scene
    ra0, dec0 = 150.0, 2.0
    catalog = _catalog([("p", 12.0, 12.5, 11.5, ra0, dec0, 500.0, -300.0)])
    catalog["ref_epoch"] = [2016.0]
    moved = propagate_catalog_positions(catalog, data["time"])
    jyear = 2000.0 + (float(np.median(data["time"])) + 2457000.0 - 2451545.0) / 365.25
    years = jyear - 2016.0
    expected_ra = ra0 + 500.0 * years / 3.6e6 / np.cos(np.radians(dec0))
    expected_dec = dec0 - 300.0 * years / 3.6e6
    require(abs(moved["ra_epoch"][0] - ra0) > 1e-4)
    np.testing.assert_allclose([moved["ra_epoch"][0], moved["dec_epoch"][0]], [expected_ra, expected_dec], atol=1e-7)


def test_tess_magnitude_follows_the_gaia_color_polynomial(scene):
    data, wcs, _ = scene
    ra, dec = wcs.all_pix2world([20.0, 25.0], [20.0, 10.0], 0)
    catalog = _catalog(
        [("a", 10.0, 10.5, 9.5, ra[0], dec[0], 0.0, 0.0), ("b", 12.0, 11.75, 12.25, ra[1], dec[1], 0.0, 0.0)]
    )
    gaia = model_catalog(catalog, wcs, data["time"], (harness.NY, harness.NX), harness.SECTOR)
    by_name = {str(name): float(mag) for name, mag in zip(gaia["DESIGNATION"], gaia["tess_mag"], strict=True)}
    # Colors BP - RP = 1.0 and -0.5 with the tabulated coefficients.
    require(by_name["a"] == pytest.approx(10.0 - 0.00522555 + 0.0891337 - 0.633923 + 0.0324473, abs=1e-12))
    require(
        by_name["b"]
        == pytest.approx(12.0 + 0.00522555 * 0.125 + 0.0891337 * 0.25 + 0.633923 * 0.5 + 0.0324473, abs=1e-12)
    )


def test_model_catalog_drops_a_minus_infinity_magnitude(scene):
    data, wcs, _ = scene
    ra, dec = wcs.all_pix2world([20.0, 25.0], [20.0, 10.0], 0)
    catalog = _catalog(
        [("a", 10.0, 10.5, 9.5, ra[0], dec[0], 0.0, 0.0), ("b", -np.inf, 11.75, 12.25, ra[1], dec[1], 0.0, 0.0)]
    )
    gaia = model_catalog(catalog, wcs, data["time"], (harness.NY, harness.NX), harness.SECTOR)
    require([str(name) for name in gaia["DESIGNATION"]] == ["a"] and np.isfinite(gaia["tess_flux_ratio"]).all())


def test_model_catalog_keeps_a_zero_flux_row_and_refuses_a_catalog_without_a_positive_peak(scene):
    data, wcs, _ = scene
    ra, dec = wcs.all_pix2world([20.0, 25.0], [20.0, 10.0], 0)
    # BP - RP of -1000 sends the polynomial to a TESS magnitude near 5e6, whose flux underflows to zero.
    extreme = ("z", 12.0, -488.0, 512.0, ra[1], dec[1], 0.0, 0.0)
    both = _catalog([("a", 10.0, 10.5, 9.5, ra[0], dec[0], 0.0, 0.0), extreme])
    gaia = model_catalog(both, wcs, data["time"], (harness.NY, harness.NX), harness.SECTOR)
    ratio = {str(name): float(value) for name, value in zip(gaia["DESIGNATION"], gaia["tess_flux_ratio"], strict=True)}
    require(ratio == {"a": 1.0, "z": 0.0})
    with pytest.raises(ValueError, match="finite positive maximum"):
        model_catalog(_catalog([extreme]), wcs, data["time"], (harness.NY, harness.NX), harness.SECTOR)
    overflow = ("o", 12.0, 512.0, -488.0, ra[1], dec[1], 0.0, 0.0)
    with pytest.raises(ValueError, match="finite positive maximum"):
        model_catalog(_catalog([overflow]), wcs, data["time"], (harness.NY, harness.NX), harness.SECTOR)


def test_model_catalog_refuses_the_row_whose_exponent_is_the_rounded_overflow_cutoff(scene):
    data, wcs, _ = scene
    ra, dec = wcs.all_pix2world([20.0], [20.0], 0)
    # With BP = RP the magnitude is G + 0.0324473 and -magnitude / 2.5 rounds to log10 of the float64 maximum, whose
    # power is infinite.
    magnitude = -770.66923619979184
    require(-(magnitude + 0.0324473) / 2.5 == np.log10(np.finfo(float).max))
    cutoff = ("c", magnitude, 12.0, 12.0, ra[0], dec[0], 0.0, 0.0)
    with pytest.raises(ValueError, match="finite positive maximum"):
        model_catalog(_catalog([cutoff]), wcs, data["time"], (harness.NY, harness.NX), harness.SECTOR)


def _adapter_arguments(scene):
    data, wcs, _ = scene
    return data["catalog"], data["cube"], data["time"], data["quality"], wcs, harness.SECTOR


def test_adapter_refuses_a_non_square_cube(scene):
    catalog, cube, time, quality, wcs, sector = _adapter_arguments(scene)
    with pytest.raises(ValueError, match="square"):
        source_from_arrays(catalog, cube[:, :, :39], time, quality, wcs, sector)


def test_adapter_refuses_a_size_that_differs_from_the_cube(scene):
    catalog, cube, time, quality, wcs, sector = _adapter_arguments(scene)
    with pytest.raises(ValueError, match="size must equal"):
        source_from_arrays(catalog, cube, time, quality, wcs, sector, size=38)


@pytest.mark.parametrize("size", [40.5, 40.9, np.nan])
def test_adapter_refuses_a_fractional_size_that_truncates_to_the_side(scene, size):
    catalog, cube, time, quality, wcs, sector = _adapter_arguments(scene)
    with pytest.raises(ValueError, match="size must equal"):
        source_from_arrays(catalog, cube, time, quality, wcs, sector, size=size)


@pytest.mark.parametrize("size", [40 + 0j, np.complex128(40), "40", [40]])
def test_adapter_refuses_a_size_that_is_not_a_real_number(scene, size):
    catalog, cube, time, quality, wcs, sector = _adapter_arguments(scene)
    with pytest.raises(ValueError, match="size must equal"):
        source_from_arrays(catalog, cube, time, quality, wcs, sector, size=size)


@pytest.mark.parametrize("size", [True, np.True_])
def test_adapter_refuses_a_boolean_size_equal_to_a_side_of_one(scene, size):
    catalog, cube, time, quality, wcs, sector = _adapter_arguments(scene)
    with pytest.raises(ValueError, match="size must equal"):
        source_from_arrays(catalog, cube[:, :1, :1], time, quality, wcs, sector, size=size)


def test_adapter_accepts_an_integral_size_equal_to_the_side(scene):
    catalog, cube, time, quality, wcs, sector = _adapter_arguments(scene)
    require(source_from_arrays(catalog, cube, time, quality, wcs, sector, size=40.0).size == 40)


@pytest.mark.parametrize("series", ["time", "quality"])
def test_adapter_refuses_a_series_of_another_cadence_count(scene, series):
    catalog, cube, time, quality, wcs, sector = _adapter_arguments(scene)
    shortened = {"time": time, "quality": quality}
    shortened[series] = shortened[series][:-1]
    with pytest.raises(ValueError, match=f"{series} must hold one value per frame"):
        source_from_arrays(catalog, cube, shortened["time"], shortened["quality"], wcs, sector)


def test_fit_cube_of_zero_frames_keeps_the_parameter_axis(scene):
    _, _, source = scene
    A, _, over, _, _ = get_psf(source, factor=2, psf_size=11, edge_compression=1e-4)
    empty = type(source)(**{**source.__dict__, "flux": source.flux[:0]})
    require(fit_cube(A, empty, over).shape == (0, A.shape[1]))


def test_fit_cube_forwards_the_extra_pixel_mask(scene):
    _, _, source = scene
    A, _, over, _, _ = get_psf(source, factor=2, psf_size=11, edge_compression=1e-4)
    three = type(source)(**{**source.__dict__, "flux": source.flux[:3]})
    require(np.isfinite(fit_cube(A, three, over)).all())
    blocked = fit_cube(A, three, over, extra_pixel_mask=np.ones((source.size, source.size), bool))
    require(blocked.shape == (3, A.shape[1]) and np.isnan(blocked).all())


def test_subtraction_maps_frames_through_the_process_pool_helper(scene, monkeypatch):
    _, _, source = scene
    A, _, over, _, _ = get_psf(source, factor=2, psf_size=11, edge_compression=1e-4)
    e_psf = fit_cube(A, source, over, power=1.4, saturation_limit=80000.0, saturation_dilation=1)
    calls = []
    original = star_subtract.parallel.ordered_map

    def spy(function, items, *args, **kwargs):
        calls.append((function, len(items)))
        return original(function, items, *args, **kwargs)

    monkeypatch.setattr(star_subtract.parallel, "ordered_map", spy)
    sub, failed = subtract_star_model(source.flux, A, e_psf, source.size)
    fitted = np.flatnonzero(~failed)
    require(len(calls) == 1 and calls[0][1] == len(fitted))
    for j in fitted[:5]:
        model = (A[: source.size**2] @ e_psf[j]).reshape(source.size, source.size)
        np.testing.assert_array_equal(sub[j], (source.flux[j] - model).astype(np.float32))
    require(np.isnan(sub[failed]).all())
    # A pooled run pickles the per-frame function, which carries only the image rows of A.
    function = pickle.loads(pickle.dumps(frame_subtractor(A, source.size)))
    np.testing.assert_array_equal(function((source.flux[fitted[0]], e_psf[fitted[0]])), sub[fitted[0]])


def test_target_psf_model_matches_the_kernel_oracle_inside_and_beyond_the_cutout(scene):
    _, _, source = scene
    over = 2 * 11 + 1
    kernel = np.arange(over * over + 3, dtype=float) % 7.0
    solo = type(source)(**{**source.__dict__, "gaia": source.gaia[[0]]})
    solo.gaia["tess_flux_ratio"] = 1.0
    for x, y in ((20.3, 18.7), (-6.0, 12.25)):
        solo.gaia[f"sector_{solo.sector}_x"] = x
        solo.gaia[f"sector_{solo.sector}_y"] = y
        model = _target_psf_model(solo, 0, kernel[None, :], 2, 11)
        require(model.shape == (1, 11, 11))
        offsets = np.arange(11) - 5
        px, py = np.meshgrid(round(x) + offsets, round(y) + offsets)
        points = np.stack(((py - y) * 2 + over // 2, (px - x) * 2 + over // 2), axis=-1)
        grid = kernel[: over * over].reshape(over, over)
        oracle = RegularGridInterpolator((np.arange(over), np.arange(over)), grid, bounds_error=False)(points)
        np.testing.assert_allclose(model[0], oracle, atol=2e-13)


def test_linear_fit_returns_nan_unless_the_system_has_full_rank():
    matrix = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [2.0, 1.0]])
    np.testing.assert_allclose(_fit_linear_model(matrix, np.array([1.0, 2.0, 3.0, 4.0])), [1.0, 2.0], atol=1e-12)
    np.testing.assert_allclose(_fit_linear_model(matrix, np.array([1.0, 2.0, 3.0, np.nan])), [1.0, 2.0], atol=1e-12)
    proportional = np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]])
    require(np.isnan(_fit_linear_model(proportional, np.array([1.0, 2.0, 3.0]))).all())
    identical = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])
    require(np.isnan(_fit_linear_model(identical, np.array([1.0, 2.0, 3.0]))).all())
    dependent = np.column_stack([matrix, matrix.sum(axis=1)])
    require(np.isnan(_fit_linear_model(dependent, np.array([1.0, 2.0, 3.0, 4.0]))).all())
    require(np.isnan(_fit_linear_model(matrix[:1], np.array([1.0]))).all())


def test_linear_fit_cutoff_is_finite_rows_times_eps_of_the_solve_precision():
    # Orthogonal columns of norms 32767 and 1 give a reciprocal condition of 3.05e-5, which gelsy estimates exactly.
    # Over 300 rows the cutoff is 300 eps: 6.7e-14 in float64, where the fit stands, and 3.6e-5 in float32, where
    # the system is rank deficient.
    tall = np.zeros((300, 2), dtype=np.int16)
    tall[0, 0], tall[1, 1] = 32767, 1
    values = tall.sum(axis=1, dtype=np.int16)
    np.testing.assert_allclose(_fit_linear_model(tall, values), [1.0, 1.0])
    np.testing.assert_allclose(_fit_linear_model(tall.astype(np.float64), values.astype(np.float64)), [1.0, 1.0])
    np.testing.assert_allclose(_fit_linear_model(tall.astype(np.float32), values.astype(np.float64)), [1.0, 1.0])
    require(np.isnan(_fit_linear_model(tall.astype(np.float32), values.astype(np.float32))).all())
    # int16 with float32 solves in float32.
    require(np.isnan(_fit_linear_model(tall, values.astype(np.float32))).all())
    # The cutoff counts finite rows: with 200 rows dropped it is 100 eps = 1.2e-5 in float32 and the fit stands.
    dropped = values.astype(np.float32)
    dropped[100:] = np.nan
    np.testing.assert_allclose(_fit_linear_model(tall.astype(np.float32), dropped), [1.0, 1.0], rtol=1e-5)
    np.testing.assert_allclose(
        _fit_linear_model(tall[:100].astype(np.float32), values[:100].astype(np.float32)), [1.0, 1.0], rtol=1e-5
    )


@pytest.fixture(scope="module")
def archive(scene, tmp_path_factory):
    arrays = harness.run_candidate(harness.SYNTHETIC_CUTOUT_SEED)
    folder = tmp_path_factory.mktemp("archives")
    return arrays, folder


def _compare(archive, mutate_candidate=None, mutate_reference=None):
    arrays, folder = archive
    reference = {name: np.array(value) for name, value in arrays.items()}
    candidate = {name: np.array(value) for name, value in arrays.items()}
    if mutate_reference:
        mutate_reference(reference)
    if mutate_candidate:
        mutate_candidate(candidate)
    np.savez(folder / "ref.npz", **reference)
    np.savez(folder / "cand.npz", **candidate)
    return harness.compare(str(folder / "ref.npz"), str(folder / "cand.npz"))


def _failed_rows(capsys):
    return [line for line in capsys.readouterr().out.splitlines() if line.startswith("FAIL")]


def test_compare_accepts_a_candidate_equal_to_the_reference(archive, capsys):
    require(_compare(archive) == 0 and not _failed_rows(capsys))


@pytest.mark.parametrize("axis", ["gaia_x", "gaia_y"])
def test_compare_fails_on_a_nan_coordinate(archive, capsys, axis):
    def plant(candidate):
        candidate[axis][0] = np.nan

    require(_compare(archive, plant) == 1)
    require(any("gaia model position" in row for row in _failed_rows(capsys)))


@pytest.mark.parametrize("digest", [7, 1.0, True, "0" * 63, "0" * 65, "A" * 64, "g" * 64, ""])
def test_compare_fails_on_an_inputs_digest_that_is_not_lowercase_hexadecimal(archive, capsys, digest):
    def plant(arrays):
        arrays["inputs_sha256"] = np.array(digest)

    require(_compare(archive, plant, plant) == 1)
    require(any("inputs sha256 equal" in row for row in _failed_rows(capsys)))


def test_compare_fails_on_a_changed_input_pixel_under_a_stale_digest(archive, capsys):
    def plant(candidate):
        candidate["cube"][1, 3, 3] += 1.0

    arrays, _ = archive
    require(np.isfinite(arrays["cube"][1, 3, 3]))
    require(_compare(archive, plant) == 1)
    require(any("archived input cube" in row for row in _failed_rows(capsys)))


def test_compare_fails_on_a_changed_tess_mag(archive, capsys):
    def plant(candidate):
        candidate["tess_mag"][0] += 1.0e-6

    require(_compare(archive, plant) == 1)
    require(any("tess_mag" in row for row in _failed_rows(capsys)))


def test_compare_fails_on_an_empty_residual_selection_without_raising(archive, capsys):
    def plant(candidate):
        candidate["valid"][:] = False

    require(_compare(archive, plant) == 1)
    rows = _failed_rows(capsys)
    require(any("residual selection nonempty" in row for row in rows))
    require(any("subtracted cube" in row for row in rows))


def test_compare_fails_on_a_changed_fit_mask(archive, capsys):
    def plant(candidate):
        candidate["fit_mask"][0, 0] = ~candidate["fit_mask"][0, 0]

    require(_compare(archive, plant) == 1)
    require(any("fit_mask" in row for row in _failed_rows(capsys)))


def test_compare_fails_on_a_failed_frame_that_holds_values(archive, capsys):
    def plant(candidate):
        candidate["sub"][np.flatnonzero(candidate["fail"])[0]] = 0.0

    require(_compare(archive, plant) == 1)
    require(any("failed-frame" in row for row in _failed_rows(capsys)))


def test_compare_fails_closed_on_a_zero_reference_flux_ratio(archive, capsys):
    def plant(arrays):
        arrays["tess_flux_ratio"][-1] = 0.0

    require(_compare(archive, plant, plant) == 1)
    require(any("tess_flux_ratio" in row for row in _failed_rows(capsys)))


def _bump_a_late_residual(candidate):
    frame = next(j for j in range(2, len(candidate["fail"])) if not candidate["fail"][j])
    row, column = np.argwhere(candidate["valid"][frame])[0]
    candidate["sub"][frame, row, column] += 1.0
    return frame


@pytest.mark.parametrize("name", ["fail", "persistent", "fit_mask", "valid"])
def test_compare_fails_on_an_integer_mask_of_equal_values(archive, capsys, name):
    def plant(candidate):
        candidate[name] = candidate[name].astype(np.uint8)
        if name == "valid":
            _bump_a_late_residual(candidate)

    require(_compare(archive, plant) == 1)
    require(any("masks Boolean" in row for row in _failed_rows(capsys)))


def test_compare_fails_on_integer_masks_in_both_archives(archive, capsys):
    def plant(arrays):
        arrays["valid"] = arrays["valid"].astype(np.uint8)

    require(_compare(archive, plant, plant) == 1)
    require(any("masks Boolean" in row for row in _failed_rows(capsys)))


@pytest.mark.parametrize("shape", [(0,), (60, 0), (0, 1600), (60, 1599)])
def test_compare_fails_on_matching_fit_masks_of_the_wrong_or_empty_shape(archive, capsys, shape):
    def plant(arrays):
        arrays["fit_mask"] = np.zeros(shape, dtype=bool)

    require(_compare(archive, plant, plant) == 1)
    require(any("masks Boolean" in row for row in _failed_rows(capsys)))


def test_compare_fails_on_an_empty_cube_with_empty_masks(archive, capsys):
    def plant(arrays):
        arrays["cube"] = arrays["cube"][:0]
        arrays["sub"] = arrays["sub"][:0]
        arrays["fail"] = arrays["fail"][:0]
        arrays["fit_mask"] = arrays["fit_mask"][:0]
        arrays["valid"] = arrays["valid"][:0]

    require(_compare(archive, plant, plant) == 1)
    require(any("masks Boolean" in row for row in _failed_rows(capsys)))


@pytest.mark.parametrize("array", ["A", "e_psf"])
def test_compare_fails_on_a_zero_norm_reference_without_a_warning(archive, capsys, array):
    def plant(arrays):
        arrays[array][:] = 0.0

    require(_compare(archive, plant, plant) == 1)
    require(any("relative L2" in row and "nan" in row for row in _failed_rows(capsys)))


def test_compare_fails_on_empty_design_matrices(archive, capsys):
    def plant(arrays):
        arrays["A"] = arrays["A"][:0]

    require(_compare(archive, plant, plant) == 1)
    require(any("design matrix A relative L2" in row for row in _failed_rows(capsys)))


def test_compare_fails_on_float16_design_matrices_that_the_float64_quotient_passes(archive, capsys):
    def plant(arrays, perturbation):
        arrays["A"] = np.array([[195.5, perturbation]], dtype=np.float16)

    def reference(arrays):
        plant(arrays, 0.0)

    def candidate(arrays):
        plant(arrays, 1 / 512)

    # In float64 the quotient is 9.99e-6, inside the 1e-5 threshold; in float16 it is 1.0014e-5, outside it.
    require(float(np.linalg.norm(np.float64(1 / 512)) / np.linalg.norm(np.float64(195.5))) < 1e-5)
    require(_compare(archive, candidate, reference) == 1)
    require(any("written dtypes" in row and "A float16/float16" in row for row in _failed_rows(capsys)))


@pytest.mark.parametrize(
    ("name", "dtype"),
    [
        (name, dtype)
        for name, dtypes in (
            ("A", (np.float16, np.float32)),
            ("e_psf", (np.float16, np.float32)),
            ("tess_mag", (np.float16, np.float32)),
            ("tess_flux_ratio", (np.float16, np.float32)),
            ("gaia_x", (np.float16, np.float32)),
            ("gaia_y", (np.float16, np.float32)),
            ("cube", (np.float64,)),
            ("sub", (np.float64,)),
        )
        for dtype in dtypes
    ],
)
def test_compare_fails_on_a_numeric_array_of_another_dtype_in_both_archives(archive, capsys, name, dtype):
    def plant(arrays):
        arrays[name] = arrays[name].astype(dtype)

    require(_compare(archive, plant, plant) == 1)
    require(any("written dtypes" in row for row in _failed_rows(capsys)))


def test_pilot_flags_and_bleed(scene):
    _, _, source = scene
    matrix, _, over, _, _ = get_psf(source, factor=2, psf_size=11, edge_compression=1e-4)
    images = np.repeat(source.flux[:1], 3, axis=0)
    mask = np.zeros_like(images, dtype=bool)
    mask[2] = True
    sample = type(source)(**{**source.__dict__, "flux": images, "quality": np.array([0, 1, 0]), "pixel_mask": mask})
    fits = fit_cube(matrix, sample, over, reject_flagged=True)
    np.testing.assert_allclose(fits[0], fit_psf(matrix, sample, over, power=1.4))
    require(np.isfinite(fits[0]).all() and np.isnan(fits[1:]).all())
    require(np.isfinite(fit_cube(matrix, sample, over)[1]).all())


def test_planar_background_leaves_zero(scene):
    _, _, source = scene
    matrix, _, over, _, _ = get_psf(source, factor=2, psf_size=11, edge_compression=1e-4)
    plane = np.array([0.03, -0.04, 65.0])
    image = (matrix[: source.size**2, -3:] @ plane).reshape(1, source.size, source.size)
    sample = type(source)(**{**source.__dict__, "flux": image})
    fit = fit_cube(matrix, sample, over)
    residual, failed = subtract_star_model(image, matrix, fit, source.size)
    require(not failed.any())
    np.testing.assert_allclose(residual, 0, atol=1e-7)


def test_two_row_wcs(scene):
    from astropy.wcs import NoConvergence

    catalog, cube, time, _, _, sector = _adapter_arguments(scene)

    class Stub:
        calls = 0

        def all_world2pix(self, coordinates, origin):
            self.calls += 1
            return np.array([[np.nan if self.calls == 1 else 8.0, 9.0]])

    class Failed:
        def all_world2pix(self, coordinates, origin):
            raise NoConvergence("failed inversion")

    pair = catalog[:2].copy()
    pair["phot_g_mean_mag"] = [10.0, 11.0]
    kept = model_catalog(pair, Stub(), time, cube.shape[1:], sector)
    require(list(kept["DESIGNATION"]) == [pair["DESIGNATION"][1]])
    with pytest.raises(NoConvergence):
        model_catalog(pair, Failed(), time, cube.shape[1:], sector)
