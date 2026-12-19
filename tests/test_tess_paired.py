"""Calibrate common-bin support and robust dispersion."""

import numpy as np
import pytest

from tess.field_reader import read_field, reduce_bin
from tess.paired import on_science_pixels, paired_contrast, tile_corner
from tess.path_photometry import matched_patch, patch_amplitude


def test_offset_specific_gaps():
    target = np.arange(51, dtype=float)
    controls = target + np.arange(1, 41)[:, None]
    controls[0, 0] = np.nan
    counts, means, score = paired_contrast(np.vstack([target, controls]))
    np.testing.assert_equal(counts[0], 50)
    np.testing.assert_allclose(means, -np.arange(1, 41))
    np.testing.assert_allclose(score, -20.5 / (1.4826 * 10))
    controls[0, 1] = np.nan
    counts, means, score = paired_contrast(np.vstack([target, controls]))
    np.testing.assert_equal(counts[0], 49)
    np.testing.assert_equal(means[0], np.nan)
    np.testing.assert_equal(score, None)


def test_disjoint_support():
    x = np.zeros((41, 100))
    x[0, :50] = np.nan
    x[1:, 50:] = np.nan
    counts, _, score = paired_contrast(x)
    np.testing.assert_equal(counts, np.zeros(40))
    np.testing.assert_equal(score, None)


def test_invalid_score():
    x = np.zeros((41, 50))
    with pytest.raises(ValueError, match="degenerate"):
        paired_contrast(x)
    x[1, 0] = np.inf
    with pytest.raises(ValueError, match="finite"):
        paired_contrast(x)


def test_field_limits():
    np.testing.assert_equal(on_science_pixels(45, 1, 2048), True)
    np.testing.assert_equal(on_science_pixels(45, 1909, 140), True)
    for x, y in [(44, 1), (1954, 1), (903, 1939), (45, 1910), (45, 0)]:
        np.testing.assert_equal(on_science_pixels(x, y, 140), False)


def test_persistent_exclusion_rejects_complete_patch():
    images = np.ones((3, 25, 25))
    t = np.array([0.0, 2.0, 4.0])
    path = np.array([[10.0, 12.0], [12.0, 12.0], [14.0, 12.0]])
    np.testing.assert_equal(matched_patch(images, t, 1, path, 12, 12), None)
    path[0, 0] = 1.0
    path[2, 0] = 23.0
    np.testing.assert_equal(matched_patch(images, t, 1, path, 12, 12), np.zeros((11, 11)))
    np.testing.assert_equal(images, np.ones_like(images))


@pytest.mark.parametrize("shape", [(51,), (1, 51), (2, 51, 2)])
def test_invalid_tracks(shape):
    with pytest.raises(ValueError, match="target and controls"):
        paired_contrast(np.zeros(shape))


def test_physical_reference():
    h = {"1CRV5P": 900, "2CRV5P": 1937, "1CRP5P": 1, "2CRP5P": 1, "1CDL5P": 1, "2CDL5P": 1}
    np.testing.assert_equal(tile_corner(h), [900, 1937])
    h["1CRP5P"] = 5
    np.testing.assert_equal(tile_corner(h), [896, 1937])
    h["2CDL5P"] = -1
    with pytest.raises(ValueError, match="unit grid"):
        tile_corner(h)


def test_bin_retains_transient_saturation():
    frames = np.array([[[80000.0, 12.0]], [[2.0, 14.0]]], dtype=np.float32)
    time, image, mask = reduce_bin((np.array([0.0, 0.0625]), frames))
    np.testing.assert_equal(time, 0.03125)
    np.testing.assert_equal(image, [[40001.0, 13.0]])
    np.testing.assert_equal(mask, [[True, False]])
    with pytest.raises(ValueError, match="four tiles"):
        read_field([], 12, 1, 2)


def test_partial_patch_rejects_one_sided_pixels_and_recovers_signal():
    y, x = np.indices((11, 11)) - 5
    kernel = np.exp(-(x * x + y * y) / 3)
    a = np.ones((3, 25, 25))
    a[1, 7:18, 7:18] += 7 + 3 * kernel
    curve = np.array([[7.0, 12.0], [12.0, 12.0], [17.0, 12.0]])
    times = np.array([0.0, 2.0, 4.0])
    patch = matched_patch(a, times, 1, curve, 12, 12, allow_partial=True)
    np.testing.assert_array_equal(np.isfinite(patch), ((x + 5) ** 2 + y * y > 9) & ((x - 5) ** 2 + y * y > 9))
    np.testing.assert_allclose(patch_amplitude(kernel, patch), 3)
    np.testing.assert_allclose(patch_amplitude(kernel, patch + 400), 3)
    patch[4:7, 4:7] = np.nan
    np.testing.assert_equal(patch_amplitude(kernel, patch), np.nan)


def test_support_exact_threshold():
    kernel = np.zeros((11, 11))
    kernel.flat[:2] = [1, -1]
    kernel.flat[-2:] = [1, -1]
    data = kernel.copy()
    data.flat[60:] = np.nan
    np.testing.assert_equal(patch_amplitude(kernel, data), 1)
    data.flat[59] = np.nan
    np.testing.assert_equal(patch_amplitude(kernel, data), np.nan)
    with pytest.raises(ValueError, match="degenerate"):
        patch_amplitude(np.ones_like(kernel), data)


def test_off_detector_crop(tmp_path):
    from zipfile import ZipFile

    from astropy.io import fits
    from astropy.wcs import WCS

    w = WCS(naxis=2)
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    paths = []
    for i, (x, y) in enumerate([(900, 1937), (900, 1998), (962, 1936), (962, 1999)]):
        path = tmp_path / f"tile{i}.zip"
        primary = fits.PrimaryHDU()
        primary.header.update(SECTOR=93, CAMERA=1, CCD=2)
        table = fits.BinTableHDU.from_columns(
            [
                fits.Column(name="TIME", format="D", array=[1.0]),
                fits.Column(name="QUALITY", format="J", array=[0]),
                fits.Column(name="CADENCENO", format="J", array=[10]),
                fits.Column(
                    name="FLUX",
                    format="7056E",
                    dim="(84,84)",
                    array=np.broadcast_to(np.arange(y, y + 84)[:, None], (1, 84, 84)).copy(),
                ),
            ]
        )
        for k, v in enumerate([x, y], 1):
            table.header[f"{k}CRV5P"] = v
            table.header[f"{k}CRP5P"] = 1
            table.header[f"{k}CDL5P"] = 1
        with ZipFile(path, "w") as archive:
            import io

            if i == 0:
                neighbor = io.BytesIO()
                other = fits.PrimaryHDU()
                other.header.update(SECTOR=93, CAMERA=1, CCD=3)
                fits.HDUList([other, table]).writeto(neighbor)
                archive.writestr("a-neighbor.fits", neighbor.getvalue())
            stream = io.BytesIO()
            fits.HDUList([primary, table, fits.ImageHDU(np.zeros((84, 84)), header=w.to_header())]).writeto(stream)
            archive.writestr("field.fits", stream.getvalue())
        paths.append(path)
    np.testing.assert_equal(read_field(paths, 93, 1, 2, size=108), None)
    np.testing.assert_equal(read_field(paths, 93, 1, 2, size=108, row_offset=19), None)
    with pytest.raises(ValueError, match="row offset"):
        read_field(paths, 93, 1, 2, size=108, row_offset=-1)
    field, solution = read_field(paths, 93, 1, 2, size=108, row_offset=4)
    np.testing.assert_array_equal(field["flux"][0, :, 0], np.arange(1940, 2048))
    np.testing.assert_allclose(solution.wcs.crpix, w.wcs.crpix + [-19, -3])
    placed, placed_solution = read_field(paths, 93, 1, 2, size=108, crop_origin=(910, 1940))
    np.testing.assert_array_equal(placed["flux"][0, :, 0], np.arange(1940, 2048))
    np.testing.assert_allclose(placed_solution.wcs.crpix, w.wcs.crpix + [-10, -3])
    with pytest.raises(ValueError, match="crop origin outside"):
        read_field(paths, 93, 1, 2, size=108, crop_origin=(899, 1940))
    with pytest.raises(ValueError, match="crop origin outside"):
        read_field(paths, 93, 1, 2, size=108, crop_origin=(910, 1976))
    with pytest.raises(ValueError, match="exclusive"):
        read_field(paths, 93, 1, 2, size=108, row_offset=4, crop_origin=(910, 1940))
    added, _ = read_field(paths, 93, 1, 2, size=108, crop_origin=(910, 1940), inject=lambda c, t, cad, ok: c + 5)
    np.testing.assert_array_equal(added["flux"][0, :, 0], np.arange(1945, 2053))
    with pytest.raises(ValueError, match="invalid crop origin"):
        read_field(paths, 93, 1, 2, size=108, crop_origin=(910.5, 1940))
    with pytest.raises(ValueError, match="invalid data"):
        read_field(paths, 93, 1, 3, size=108)
    with pytest.raises(ValueError, match="geometry"):
        read_field(paths, 93, 1, 2, size=108, crop_origin=(910, 1940), inject=lambda c, t, cad, ok: c[:, 1:])
