"""Synthetic tests for remote-crop ePSF injection templates in crowded ED138 calibration fields."""

import numpy as np
import pytest
from scipy.ndimage import map_coordinates

from tess.calibration import fit_patch
from tess.gaia_calibration import inject_moving_source
from tess.remote_template import (
    EPSF_OVER_SIZE,
    cross_response,
    cross_responses,
    epsf_patches,
    inject_remote_template,
    remote_crops,
    stability,
)

PHASES = np.array([[0.0, 0.0], [0.37, -0.21], [-0.5, 0.5], [0.5, -0.5], [-0.13, 0.44]])


def _grid(sigma: float, wing: float = 0.0) -> np.ndarray:
    """Gaussian ePSF on the half-pixel oversampled grid; wing adds a negative ring below zero."""
    nodes = (np.arange(EPSF_OVER_SIZE) - EPSF_OVER_SIZE // 2) / 2.0
    r2 = nodes[:, None] ** 2 + nodes[None, :] ** 2
    return np.exp(-r2 / (2 * sigma**2)) - wing * np.exp(-r2 / (2 * (3 * sigma) ** 2))


def _grids(sigma: float, count: int) -> np.ndarray:
    return np.repeat(_grid(sigma)[None], count, axis=0)


def test_sampling_matches_common_support_fit_convention():
    grid = _grid(1.1)
    kernels, valid = epsf_patches(np.repeat(grid[None], len(PHASES), axis=0), PHASES)
    np.testing.assert_equal(bool(valid.all()), True)
    yy, xx = np.indices((11, 11))
    for kernel, (u, v) in zip(kernels, PHASES, strict=True):
        coords = [11 + 2 * (yy - 5 - v), 11 + 2 * (xx - 5 - u)]
        reference = map_coordinates(grid, coords, order=1)
        np.testing.assert_allclose(kernel, reference / reference.sum(), rtol=0, atol=1e-14)
        np.testing.assert_allclose(kernel.sum(), 1.0, rtol=0, atol=1e-14)


def test_negative_wings_floor_before_normalization():
    kernels, valid = epsf_patches(_grid(1.0, wing=0.2)[None], np.zeros((1, 2)))
    np.testing.assert_equal(bool(valid.all() and (kernels >= 0).all()), True)
    np.testing.assert_allclose(kernels.sum(), 1.0, rtol=0, atol=1e-14)
    dead, ok = epsf_patches(-np.abs(_grid(1.0))[None], np.zeros((1, 2)))
    np.testing.assert_equal(bool(not ok.any() and np.isnan(dead).all()), True)


@pytest.mark.parametrize("injected_sigma", [1.0, 1.35, 0.8])
def test_cross_response_equals_noiseless_fit_amplitude(injected_sigma):
    fit_kernel, _ = epsf_patches(_grid(1.0)[None], PHASES[1:2])
    injected_kernel, _ = epsf_patches(_grid(injected_sigma)[None], PHASES[1:2])
    common = np.ones((11, 11), dtype=bool)
    common[:2] = False
    flux, sky = 2.0, 7.5
    patch = flux * injected_kernel[0] + sky
    amplitude = fit_patch(np.stack([fit_kernel[0], fit_kernel[0]]), patch, np.ones((11, 11)), common)[0]
    predicted = cross_response(fit_kernel[0], injected_kernel[0], common)
    np.testing.assert_allclose(amplitude / flux, predicted, rtol=0, atol=1e-12)
    if injected_sigma == 1.0:
        np.testing.assert_allclose(predicted, 1.0, rtol=0, atol=1e-12)
    else:
        np.testing.assert_equal(bool(abs(predicted - 1.0) > 0.05), True)


def test_stability_passes_matched_and_rejects_mismatched_remote_psfs():
    matched = stability(_grids(1.0, 5), _grids(1.0, 5), PHASES)
    np.testing.assert_equal(bool(matched[0] and matched[2] == 5), True)
    np.testing.assert_allclose(matched[1], [1.0, 1.0], rtol=0, atol=1e-12)
    broad = stability(_grids(1.0, 5), _grids(1.3, 5), PHASES)
    np.testing.assert_equal(bool(not broad[0]), True)
    np.testing.assert_equal(bool(broad[1][0] < 0.95 < 1.05 < broad[1][1]), True)
    damaged = _grids(1.0, 5)
    damaged[2] = np.nan
    np.testing.assert_equal(stability(damaged, _grids(1.0, 5), PHASES)[2], 4)
    with pytest.raises(ValueError, match="no common valid"):
        stability(np.full((1, EPSF_OVER_SIZE, EPSF_OVER_SIZE), np.nan), _grids(1.0, 1), PHASES[:1])


def _crowded_scene(count: int = 4, size: int = 60):
    """Stars on a 1.8-pixel lattice: every template candidate has a neighbor inside the 11-pixel veto."""
    xs = np.arange(4.0, size - 4.0, 1.8)
    xy = np.array([(x, y) for x in xs for y in xs])
    magnitude = np.full(len(xy), 15.0)
    yy, xx = np.indices((size, size))
    frame = np.full((size, size), 10.0)
    for x, y in xy[::7]:
        frame += 50.0 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2.0)
    images = np.stack([frame + j for j in range(count)])
    track = np.column_stack([np.linspace(24.2, 33.6, count), np.linspace(27.4, 31.1, count)])
    return images, np.zeros(images.shape, dtype=bool), xy, magnitude, track


def test_crowded_field_supports_remote_template_where_isolated_template_fails():
    images, mask, xy, magnitude, track = _crowded_scene()
    isolated = inject_moving_source(images, mask, xy, magnitude, track, 0.0, 1.0, trial_centers=track)
    np.testing.assert_equal(bool(not isolated.valid and isolated.failure_reasons == ("missing_template",)), True)
    result = inject_remote_template(images, mask, track, 12.0, 2.0, _grids(1.0, len(images)))
    np.testing.assert_equal(bool(result.valid and result.failure_reasons == ()), True)
    added = result.images - images
    np.testing.assert_allclose(added.sum((1, 2)), 2.0, rtol=0, atol=1e-12)
    rounded = np.rint(result.track).astype(int)
    for j, (x, y) in enumerate(rounded):
        np.testing.assert_allclose(added[j, y - 5 : y + 6, x - 5 : x + 6], 2.0 * result.templates[j], atol=1e-12)
    np.testing.assert_equal(bool(np.array_equal(images, _crowded_scene()[0])), True)


def test_injection_rejections():
    images, mask, _, _, track = _crowded_scene()
    grids = _grids(1.0, len(images))
    edge = track.copy()
    edge[:, 1] = np.linspace(3.0, 6.0, len(track))
    edge[:, 0] = 30.0 + np.arange(len(track))
    np.testing.assert_equal(
        inject_remote_template(images, mask, edge, 0.0, 1.0, grids).failure_reasons, ("clipped_placement",)
    )
    bad_grids = grids.copy()
    bad_grids[1] = np.nan
    np.testing.assert_equal(
        inject_remote_template(images, mask, track, 0.0, 1.0, bad_grids).failure_reasons, ("missing_template",)
    )
    holed = images.copy()
    holed[2, 29, 29] = np.nan
    holed_result = inject_remote_template(holed, mask, track, 0.0, 1.0, grids)
    np.testing.assert_equal(holed_result.failure_reasons, ("nonfinite_placement",))
    for offset, flux in [(5.0, 1.0), (0.0, 3.0), (0.0, True)]:
        with pytest.raises(ValueError, match="invalid inj"):
            inject_remote_template(images, mask, track, offset, flux, grids)
    with pytest.raises(ValueError, match="normal"):
        inject_remote_template(images, mask, track, 0.0, 1.0, grids, normal=np.array([1.0, 0.0]))
    with pytest.raises(ValueError, match="invalid ePSF grids"):
        inject_remote_template(images, mask, track, 0.0, 1.0, grids[:, :-1])
    zero = images.copy()
    zero[:, 0, 0] = 0
    with pytest.raises(ValueError, match="persistent zero"):
        inject_remote_template(zero, mask, track, 0.0, 1.0, grids)
    with pytest.raises(ValueError, match="zero chord"):
        inject_remote_template(images, mask, np.full_like(track, 30.0), 0.0, 1.0, grids)


def test_cross_response_input_checks():
    kernel = epsf_patches(_grid(1.0)[None], np.zeros((1, 2)))[0]
    full = np.ones((11, 11), dtype=bool)
    with pytest.raises(ValueError, match="nonpositive"):
        cross_responses(kernel, -kernel, full)
    with pytest.raises(ValueError, match="degenerate"):
        cross_responses(np.ones((1, 11, 11)), kernel, full)
    with pytest.raises(ValueError, match="aperture"):
        cross_responses(kernel, kernel, np.zeros((11, 11), dtype=bool))
    with pytest.raises(ValueError, match="nonfinite"):
        cross_responses(kernel * np.nan, kernel, full)
    with pytest.raises(ValueError, match="subpixel"):
        epsf_patches(_grid(1.0)[None], np.array([[0.0, 0.51]]))


def test_remote_crops_order_gap_and_failures():
    width = 140
    grid = [(c, r) for c in range(0, 1081, 180) for r in range(0, 1081, 180)]
    field = (360, 360)
    chosen = remote_crops(field, grid, width)
    np.testing.assert_equal(chosen, ((180, 360), (360, 180)))
    expected = ((180, 360), (360, 180), (360, 540), (540, 360))
    np.testing.assert_equal(remote_crops(field, grid, width, count=4), expected)
    tight = [(360 + width + 10, 360), (360 + width + 11, 360)]
    np.testing.assert_equal(remote_crops(field, tight, width, count=1), ((360 + width + 11, 360),))
    with pytest.raises(ValueError, match="insufficient"):
        remote_crops(field, tight, width, count=2)
    with pytest.raises(ValueError, match="candidate"):
        remote_crops(field, [(0.0, 0)], width)
    with pytest.raises(ValueError, match="candidate"):
        remote_crops(field, [(0, 0), (0, 0)], width)
    with pytest.raises(ValueError, match="geometry"):
        remote_crops(field, grid, 140.0)
