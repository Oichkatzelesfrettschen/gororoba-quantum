"""Synthetic tests for remote-crop ePSF injection templates in crowded ED138 calibration fields."""

import numpy as np
import pytest
from scipy.ndimage import map_coordinates

import parallel
from tess.calibration import fit_patch
from tess.gaia_calibration import inject_moving_source
from tess.remote_template import (
    EPSF_OVER_SIZE,
    cross_responses,
    epsf_patches,
    inject_remote_template,
    remote_crops,
    stability,
)

PHASES = np.array([[0.0, 0.0], [0.37, -0.21], [-0.5, 0.5], [0.5, -0.5], [-0.13, 0.44]])
FULL = np.ones((11, 11), dtype=bool)


def _grid(sigma_x: float, sigma_y: float | None = None, wing: float = 0.0, shift=(0.0, 0.0)) -> np.ndarray:
    """Elliptical ePSF on the half-pixel grid, rows along detector rows; wing subtracts a broad negative halo."""
    nodes = (np.arange(EPSF_OVER_SIZE) - EPSF_OVER_SIZE // 2) / 2.0
    sy = sigma_x if sigma_y is None else sigma_y
    gx = np.exp(-((nodes - shift[0]) ** 2) / (2 * sigma_x**2))
    gy = np.exp(-((nodes - shift[1]) ** 2) / (2 * sy**2))
    halo = np.exp(-(nodes[:, None] ** 2 + nodes[None, :] ** 2) / (2 * (3 * max(sigma_x, sy)) ** 2))
    return gy[:, None] * gx[None, :] - wing * halo


def _grid_item(item) -> np.ndarray:
    """Picklable form of _grid for parallel.ordered_map: (sigma_x, sigma_y, wing, shift)."""
    return _grid(*item)


def _oracle(grid: np.ndarray, phase) -> np.ndarray:
    """Independent sampler: the map_coordinates call of the common-support fit."""
    yy, xx = np.indices((11, 11))
    u, v = phase
    sample = map_coordinates(grid, [11 + 2 * (yy - 5 - v), 11 + 2 * (xx - 5 - u)], order=1)
    return sample / sample.sum()


def _distinct(count: int) -> np.ndarray:
    items = [(0.8 + 0.07 * j, 1.3 - 0.05 * j, 0.05, (0.3, -0.2)) for j in range(count)]
    return np.stack(parallel.ordered_map(_grid_item, items))


def test_signed_sampling_matches_fit_convention_on_asymmetric_distinct_grids():
    grids = _distinct(len(PHASES))
    kernels, valid = epsf_patches(grids, PHASES, floor=False)
    np.testing.assert_equal(valid, np.ones(len(PHASES), dtype=bool))
    for kernel, grid, phase in zip(kernels, grids, PHASES, strict=True):
        np.testing.assert_allclose(kernel, _oracle(grid, phase), rtol=0, atol=1e-13)
    transposed, _ = epsf_patches(np.swapaxes(grids, 1, 2), PHASES, floor=False)
    np.testing.assert_equal(bool(np.abs(transposed - kernels).max() > 1e-3), True)
    np.testing.assert_equal(bool((kernels < 0).any()), True)


def test_floored_kernels_are_nonnegative_and_negative_grids_invalid():
    kernels, valid = epsf_patches(_grid(1.0, wing=0.2)[None], np.zeros((1, 2)), floor=True)
    np.testing.assert_equal(valid, [True])
    np.testing.assert_equal(bool((kernels >= 0).all()), True)
    np.testing.assert_allclose(kernels.sum(), 1.0, rtol=0, atol=1e-13)
    dead, ok = epsf_patches(-np.abs(_grid(1.0))[None], np.zeros((1, 2)), floor=True)
    np.testing.assert_equal(ok, [False])
    np.testing.assert_equal(bool(np.isnan(dead).all()), True)


def test_one_nonfinite_node_invalidates_only_its_exposure():
    grids = _distinct(3)
    grids[1, 0, 0] = np.inf
    kernels, valid = epsf_patches(grids, np.zeros((3, 2)), floor=False)
    np.testing.assert_equal(valid, [True, False, True])
    clean, _ = epsf_patches(grids[[0, 2]], np.zeros((2, 2)), floor=False)
    np.testing.assert_allclose(kernels[[0, 2]], clean, rtol=0, atol=1e-15)


@pytest.mark.parametrize("injected_sigma", [1.0, 1.35, 0.8])
def test_cross_response_equals_noiseless_fit_amplitude(injected_sigma):
    fit_kernel, _ = epsf_patches(_grid(1.0, wing=0.05)[None], PHASES[1:2], floor=False)
    injected, _ = epsf_patches(_grid(injected_sigma)[None], PHASES[1:2], floor=True)
    common = FULL.copy()
    common[:2] = False
    flux, sky = 2.0, 7.5
    patch = flux * injected[0] + sky
    amplitude = fit_patch(np.stack([fit_kernel[0], fit_kernel[0]]), patch, np.ones((11, 11)), common)[0]
    predicted = cross_responses(fit_kernel, injected, common)[0]
    np.testing.assert_allclose(amplitude / flux, predicted, rtol=0, atol=1e-12)
    stacked = cross_responses(np.repeat(fit_kernel, 2, 0), np.repeat(injected, 2, 0), np.stack([common, FULL]))
    np.testing.assert_allclose(stacked[0], predicted, rtol=0, atol=1e-15)


def test_cross_response_rejects_support_the_fit_rejects():
    kernel, _ = epsf_patches(_grid(1.0)[None], np.zeros((1, 2)), floor=False)
    short = np.zeros((11, 11), dtype=bool)
    short.flat[:59] = True
    yy, xx = np.indices((11, 11))
    outer = np.maximum(abs(yy - 5), abs(xx - 5)) >= 3
    for support in (short, outer):
        np.testing.assert_equal(bool(np.isnan(cross_responses(kernel, kernel, support)[0])), True)
        np.testing.assert_equal(fit_patch(np.stack([kernel[0]] * 2), kernel[0], np.ones((11, 11)), support), None)


def test_crop_agreement_alone_does_not_bound_field_response():
    crop = np.zeros((1, 11, 11))
    crop[0, 2, 2] = 1.0
    field = np.zeros((1, 11, 11))
    field[0, 8, 8] = 1.0
    agreement = stability(crop, crop, FULL)
    np.testing.assert_equal(agreement.passed, True)
    np.testing.assert_allclose(cross_responses(field, crop, FULL), [-1 / 120], rtol=0, atol=1e-15)
    np.testing.assert_equal(stability(field, crop, FULL).failure_reasons, ("out_of_band",))


def _gradient_kernels(positions, slope):
    """Signed kernels whose width grows linearly with column plus row, as about a focal-plane corner."""
    grids = np.stack(parallel.ordered_map(_grid_item, [(1.0 + slope * (c + r) / 360.0,) for c, r in positions]))
    return epsf_patches(grids, np.zeros((len(grids), 2)), floor=False)[0]


def test_bracketing_crops_see_a_gradient_the_lower_left_pair_misses():
    field = (360, 360)
    grid = [(c, r) for c in range(0, 1081, 180) for r in range(0, 1081, 180)]
    low, high = remote_crops(field, grid, 140)
    np.testing.assert_equal((low, high), ((180, 360), (540, 360)))
    lower_left = _gradient_kernels([(180, 360), (360, 180)], 0.2)
    np.testing.assert_equal(stability(lower_left[:1], lower_left[1:], FULL).passed, True)
    field_kernel = _gradient_kernels([field], 0.2)
    np.testing.assert_equal(stability(field_kernel, lower_left[:1], FULL).passed, False)
    bracket = _gradient_kernels([low, high], 0.2)
    np.testing.assert_equal(stability(bracket[:1], bracket[1:], FULL).passed, False)
    gentle = _gradient_kernels([low, high], 0.01)
    np.testing.assert_equal(stability(gentle[:1], gentle[1:], FULL).passed, True)


def test_stability_requires_every_exposure():
    kernels = epsf_patches(_distinct(4), np.zeros((4, 2)), floor=False)[0]
    result = stability(kernels, kernels, FULL)
    np.testing.assert_equal((result.passed, result.exposures), (True, 4))
    np.testing.assert_allclose(result.medians + result.p10 + result.p90, [1.0] * 6, rtol=0, atol=1e-12)
    gap = kernels.copy()
    gap[2] = np.nan
    np.testing.assert_equal(stability(kernels, gap, FULL).failure_reasons, ("missing_kernel",))
    short = np.zeros((11, 11), dtype=bool)
    short[:5] = True
    np.testing.assert_equal(stability(kernels, kernels, short).failure_reasons, ("inadmissible_support",))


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


def _inject(images, mask, track, offset, flux, grids, cadences=None, grid_cadences=None, **kw):
    ids = np.arange(100, 100 + len(images)) if cadences is None else cadences
    gids = ids if grid_cadences is None else grid_cadences
    return inject_remote_template(images, mask, track, offset, flux, grids, cadences=ids, grid_cadences=gids, **kw)


def test_crowded_field_supports_remote_template_where_isolated_template_fails():
    images, mask, xy, magnitude, track = _crowded_scene()
    isolated = inject_moving_source(images, mask, xy, magnitude, track, 0.0, 1.0, trial_centers=track)
    np.testing.assert_equal((isolated.valid, isolated.failure_reasons), (False, ("missing_template",)))
    grids = np.abs(_distinct(len(images)))
    result = _inject(images, mask, track, 12.0, 2.0, grids)
    np.testing.assert_equal((result.valid, result.failure_reasons), (True, ()))
    added = result.images - images
    np.testing.assert_allclose(added.sum((1, 2)), 2.0, rtol=0, atol=1e-12)
    rounded = np.rint(result.track).astype(int)
    for j, (x, y) in enumerate(rounded):
        oracle = _oracle(grids[j], result.track[j] - rounded[j])
        np.testing.assert_allclose(added[j, y - 5 : y + 6, x - 5 : x + 6], 2.0 * oracle, rtol=0, atol=1e-12)
    np.testing.assert_array_equal(images, _crowded_scene()[0])


def test_injection_rejections():
    images, mask, _, _, track = _crowded_scene()
    grids = np.abs(_distinct(len(images)))
    edge = track.copy()
    edge[:, 1] = np.linspace(3.0, 6.0, len(track))
    edge[:, 0] = 30.0 + np.arange(len(track))
    np.testing.assert_equal(_inject(images, mask, edge, 0.0, 1.0, grids).failure_reasons, ("clipped_placement",))
    with pytest.raises(ValueError, match="invalid ePSF grids"):
        _inject(images, mask, edge, 0.0, 1.0, grids[:, :-1])
    bad = grids.copy()
    bad[1, 0, 0] = np.nan
    np.testing.assert_equal(_inject(images, mask, track, 0.0, 1.0, bad).failure_reasons, ("missing_template",))
    holed = images.copy()
    holed[2, 29, 29] = np.nan
    np.testing.assert_equal(_inject(holed, mask, track, 0.0, 1.0, grids).failure_reasons, ("nonfinite_placement",))
    for offset, flux in [(5.0, 1.0), (0.0, 3.0), (0.0, True)]:
        with pytest.raises(ValueError, match="invalid inj"):
            _inject(images, mask, track, offset, flux, grids)
    with pytest.raises(ValueError, match="normal"):
        _inject(images, mask, track, 0.0, 1.0, grids, normal=np.array([1.0, 0.0]))
    ids = np.arange(len(images))
    with pytest.raises(ValueError, match="cadence join"):
        _inject(images, mask, track, 0.0, 1.0, grids, cadences=ids, grid_cadences=ids[::-1])
    with pytest.raises(ValueError, match="cadence join"):
        _inject(images, mask, track, 0.0, 1.0, grids, cadences=np.zeros(len(images), dtype=int))
    with pytest.raises(ValueError, match="cadence identifiers"):
        _inject(images, mask, track, 0.0, 1.0, grids, cadences=ids.astype(float))
    zero = images.copy()
    zero[:, 0, 0] = 0
    with pytest.raises(ValueError, match="persistent zero"):
        _inject(zero, mask, track, 0.0, 1.0, grids)
    with pytest.raises(ValueError, match="zero chord"):
        _inject(images, mask, np.full_like(track, 30.0), 0.0, 1.0, grids)


def test_cross_response_input_checks():
    kernel = epsf_patches(_grid(1.0)[None], np.zeros((1, 2)), floor=False)[0]
    with pytest.raises(ValueError, match="nonpositive"):
        cross_responses(kernel, -kernel, FULL)
    with pytest.raises(ValueError, match="nonfinite"):
        cross_responses(kernel * np.nan, kernel, FULL)
    with pytest.raises(ValueError, match="nonfinite"):
        cross_responses(np.full((1, 11, 11), 1e307), kernel, FULL)
    with pytest.raises(ValueError, match="aperture"):
        cross_responses(kernel, kernel, FULL.astype(int))
    np.testing.assert_equal(bool(np.isnan(cross_responses(np.ones((1, 11, 11)), kernel, FULL)[0])), True)
    with pytest.raises(ValueError, match="subpixel"):
        epsf_patches(_grid(1.0)[None], np.array([[0.0, 0.51]]), floor=False)


def test_remote_crops_bracket_order_gap_and_types():
    grid = [(c, r) for c in range(0, 1081, 180) for r in range(0, 1081, 180)]
    np.testing.assert_equal(remote_crops((0, 360), grid, 140), ((0, 180), (0, 540)))
    np.testing.assert_equal(
        remote_crops((np.int64(360), 360), [tuple(np.int64(g)) for g in grid], 108), ((180, 360), (540, 360))
    )
    tight = [(360 - 151, 360), (360 + 151, 360), (360 - 150, 360 - 150), (360 + 150, 360 + 150)]
    np.testing.assert_equal(remote_crops((360, 360), tight, 140), ((209, 360), (511, 360)))
    with pytest.raises(ValueError, match="insufficient"):
        remote_crops((360, 360), tight[2:], 140)
    for bad in ([(0.0, 0)], [(0, 0), (0, 0)], [(True, 0)]):
        with pytest.raises(ValueError, match="origin"):
            remote_crops((360, 360), bad, 140)
    with pytest.raises(ValueError, match="geometry"):
        remote_crops((360, 360), grid, 140.0)
