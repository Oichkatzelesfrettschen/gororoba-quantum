"""Positive and adversarial tests for ED138 Gaia registration and pre-binning injection."""

import numpy as np
import pytest

from tess.gaia_calibration import (
    apply_registration,
    forward_normal,
    inject_moving_source,
    register_gaia,
    ring_centroid,
    select_exposure_template_stars,
    sha256_is_odd,
)


def _add_gaussian(image: np.ndarray, x0: float, y0: float, amp: float = 1000.0, sigma: float = 1.0) -> None:
    height, width = image.shape
    ix, iy = int(round(x0)), int(round(y0))
    x_lo, x_hi = max(0, ix - 8), min(width, ix + 9)
    y_lo, y_hi = max(0, iy - 8), min(height, iy + 9)
    yy, xx = np.mgrid[y_lo:y_hi, x_lo:x_hi]
    image[y_lo:y_hi, x_lo:x_hi] += amp * np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2.0 * sigma**2))


def _ids_by_parity(even_count: int, odd_count: int) -> tuple[list[str], list[str]]:
    evens: list[str] = []
    odds: list[str] = []
    n = 1
    while len(evens) < even_count or len(odds) < odd_count:
        s = str(n)
        if sha256_is_odd(s):
            if len(odds) < odd_count:
                odds.append(s)
        else:
            if len(evens) < even_count:
                evens.append(s)
        n += 1
    return evens, odds


def _build_registration_scene(
    shift: tuple[float, float] = (0.35, -0.25),
    check_extra_shift: tuple[float, float] = (0.0, 0.0),
    omit_quadrant: int | None = None,
):
    size = 140
    evens, odds = _ids_by_parity(32, 32)
    # 8x8 grid of well-separated stars (spacing 16 px, margin 12 px), 16 per quadrant.
    coords = []
    for row_i in range(8):
        for col_i in range(8):
            coords.append((12.0 + 16.0 * col_i, 12.0 + 16.0 * row_i))

    # Assign 8 even and 8 odd IDs per quadrant so each quadrant has 8 check stars.
    ids: list[str] = []
    xy_list: list[tuple[float, float]] = []
    even_iter = iter(evens)
    odd_iter = iter(odds)
    center = (size - 1) / 2.0
    for idx, (x, y) in enumerate(coords):
        q = int(x >= center) + 2 * int(y >= center)
        use_odd = (idx % 2 == 1) and (q != omit_quadrant)
        if use_odd:
            try:
                ids.append(next(odd_iter))
                xy_list.append((x, y))
            except StopIteration:
                pass
        else:
            try:
                ids.append(next(even_iter))
                xy_list.append((x, y))
            except StopIteration:
                pass

    xy = np.array(xy_list, dtype=float)
    mag = np.full(len(ids), 12.0, dtype=float)
    finite_motion = np.ones(len(ids), dtype=bool)

    base = np.full((size, size), 10.0, dtype=float)
    for src_id, (x, y) in zip(ids, xy, strict=True):
        dx, dy = shift
        if sha256_is_odd(src_id):
            dx += check_extra_shift[0]
            dy += check_extra_shift[1]
        _add_gaussian(base, x + dx, y + dy, amp=500.0, sigma=0.9)

    images = np.stack([base, base + 0.5, base - 0.5], axis=0)
    mask = np.zeros_like(images, dtype=bool)
    # Place target paths in the central gap away from all grid stars (grid is at 12 + 16k: 60, 76).
    forward_path = np.array([[68.0, 68.0], [68.5, 68.5]], dtype=float)
    reverse_path = np.array([[68.5, 68.5], [68.0, 68.0]], dtype=float)
    return images, mask, xy, mag, finite_motion, ids, forward_path, reverse_path


def test_register_gaia_positive_and_apply():
    images, mask, xy, mag, finite_motion, ids, fwd, rev = _build_registration_scene(shift=(0.35, -0.25))
    res = register_gaia(images, mask, xy, mag, finite_motion, ids, fwd, rev)

    np.testing.assert_equal(res.passed, True)
    np.testing.assert_equal(res.failure_reasons, ())
    np.testing.assert_equal(res.train_count >= 30, True)
    np.testing.assert_equal(res.check_count >= 30, True)
    np.testing.assert_equal(all(c >= 5 for c in res.check_quadrant_counts), True)
    # A finite aperture truncates the shifted Gaussian. Evaluate the exact discrete moment.
    y, x = np.mgrid[-2:3, -2:3]
    signal = np.exp(-((x - 0.35) ** 2 + (y + 0.25) ** 2) / (2 * 0.9**2))
    ring = np.maximum(abs(x), abs(y)) == 2
    weights = np.where(ring, 0, np.maximum(signal - np.median(signal[ring]), 0))
    np.testing.assert_allclose(
        res.translation, [(weights * x).sum() / weights.sum(), (weights * y).sum() / weights.sum()], atol=1e-12
    )
    integer = register_gaia(*_build_registration_scene(shift=(1.0, -1.0)))
    np.testing.assert_allclose(integer.translation, [1.0, -1.0], atol=1e-12)
    np.testing.assert_equal(res.median_error_px <= 0.5, True)
    np.testing.assert_equal(res.p90_error_px <= 1.0, True)
    np.testing.assert_equal(res.unmatched_candidates, 0)
    np.testing.assert_equal(res.unmatched_maxima, 0)
    np.testing.assert_equal(res.rejected_centroids, 0)
    np.testing.assert_equal(len(res.train_residuals.identifiers), res.train_count)
    np.testing.assert_equal(len(res.check_residuals.identifiers), res.check_count)

    shifted_fwd = apply_registration(fwd, res.translation)
    np.testing.assert_allclose(shifted_fwd - fwd, np.broadcast_to(res.translation, fwd.shape))


def test_register_gaia_never_fits_check_stars():
    base_scene = _build_registration_scene(shift=(0.35, -0.25), check_extra_shift=(0.0, 0.0))
    perturbed_scene = _build_registration_scene(shift=(0.35, -0.25), check_extra_shift=(0.8, 0.0))

    res_base = register_gaia(*base_scene)
    res_pert = register_gaia(*perturbed_scene)

    np.testing.assert_allclose(res_pert.translation, res_base.translation, atol=1e-12)
    np.testing.assert_equal(res_pert.passed, False)
    np.testing.assert_equal("median_error_exceeded" in res_pert.failure_reasons, True)


def test_register_gaia_quadrant_and_count_gates():
    scene = _build_registration_scene(omit_quadrant=0)
    res = register_gaia(*scene)
    np.testing.assert_equal(res.passed, False)
    np.testing.assert_equal("insufficient_quadrant_coverage" in res.failure_reasons, True)
    np.testing.assert_equal(res.check_quadrant_counts[0], 0)

    # Small catalog triggers both train and check count failures.
    images, mask, xy, mag, finite_motion, ids, fwd, rev = _build_registration_scene()
    small = register_gaia(images, mask, xy[:4], mag[:4], finite_motion[:4], ids[:4], fwd, rev)
    np.testing.assert_equal(small.passed, False)
    np.testing.assert_equal("insufficient_train_stars" in small.failure_reasons, True)
    np.testing.assert_equal("insufficient_check_stars" in small.failure_reasons, True)


def test_register_gaia_path_exclusion_and_mask_contamination():
    images, mask, xy, mag, finite_motion, ids, fwd, rev = _build_registration_scene()
    # Place forward path right on top of star 0 and reverse path right on top of star 1.
    fwd_hit = np.array([xy[0], xy[0] + [0.5, 0.0]], dtype=float)
    rev_hit = np.array([xy[1], xy[1] + [0.5, 0.0]], dtype=float)
    # Contaminate a pixel inside star 2's 5x5 ring in one exposure.
    sx, sy = int(round(xy[2, 0])), int(round(xy[2, 1]))
    mask[1, sy + 2, sx + 2] = True

    res = register_gaia(images, mask, xy, mag, finite_motion, ids, fwd_hit, rev_hit)
    matched_ids = set(res.train_residuals.identifiers) | set(res.check_residuals.identifiers)
    np.testing.assert_equal(ids[0] not in matched_ids, True)
    np.testing.assert_equal(ids[1] not in matched_ids, True)
    np.testing.assert_equal(ids[2] not in matched_ids, True)
    np.testing.assert_equal(res.unmatched_candidates >= 1, True)


def test_ring_centroid_rejects_flat_and_contaminated():
    flat = np.ones((9, 9), dtype=float)
    clean = np.zeros((9, 9), dtype=bool)
    np.testing.assert_equal(ring_centroid(flat, clean, 4, 4) is None, True)

    img = np.zeros((9, 9), dtype=float)
    _add_gaussian(img, 4.2, 3.8, amp=100.0, sigma=0.8)
    c = ring_centroid(img, clean, 4, 4)
    np.testing.assert_equal(c is not None, True)
    np.testing.assert_allclose(c, [4.2, 3.8], atol=0.1)

    bad = clean.copy()
    bad[2, 2] = True
    np.testing.assert_equal(ring_centroid(img, bad, 4, 4) is None, True)


def test_exposure_template_and_prebinning_injection():
    size = 120
    n_exp = 3
    # 6 isolated template stars with G in (14, 16] well separated from each other and from the track.
    star_xy = np.array(
        [
            [20.2, 20.1],
            [20.3, 50.2],
            [20.1, 80.3],
            [100.2, 20.4],
            [100.1, 50.1],
            [100.3, 80.2],
        ],
        dtype=float,
    )
    mag = np.full(len(star_xy), 15.0, dtype=float)
    images = np.full((n_exp, size, size), 5.0, dtype=float)
    for t in range(n_exp):
        for x, y in star_xy:
            _add_gaussian(images[t], x, y, amp=200.0, sigma=1.0)
    mask = np.zeros_like(images, dtype=bool)
    original_copy = images.copy()

    track = np.array([[55.0, 50.0], [56.2, 50.0], [57.4, 50.0]], dtype=float)
    unit_n = forward_normal(track)
    np.testing.assert_allclose(unit_n, [0.0, 1.0])

    result = inject_moving_source(images, mask, star_xy, mag, track, trial_centers=track, offset_px=12.0, flux=2.0)
    np.testing.assert_equal(result.valid, True)
    np.testing.assert_equal(result.failure_reasons, ())
    np.testing.assert_equal(result.images is not None, True)
    np.testing.assert_equal(result.templates is not None, True)
    np.testing.assert_equal(result.template_star_counts, (6, 6, 6))
    flagged = mask.copy()
    for x, y in star_xy[:2].astype(int):
        flagged[0, y, x] = True
    sparse = inject_moving_source(images, flagged, star_xy, mag, track, 12.0, 2.0, trial_centers=track)
    np.testing.assert_equal(sparse.failure_reasons, ("missing_template",))
    np.testing.assert_equal(sparse.template_star_counts, (4, 6, 6))
    blocked = inject_moving_source(images, mask, star_xy, mag, track, 12.0, 2.0, trial_centers=star_xy)
    np.testing.assert_equal(blocked.failure_reasons, ("missing_template",))
    damaged = images.copy()
    damaged[0, 62, 55] = np.nan
    lost = inject_moving_source(damaged, mask, star_xy, mag, track, 12.0, 2.0, trial_centers=track)
    np.testing.assert_equal(lost.failure_reasons, ("nonfinite_placement",))
    # Original exposures must remain untouched.
    np.testing.assert_array_equal(images, original_copy)

    diff = result.images - images
    for t in range(n_exp):
        np.testing.assert_allclose(diff[t].sum(), 2.0, atol=1e-12)
        expected_x, expected_y = track[t] + 12.0 * unit_n
        yy, xx = np.indices((size, size))
        cx = (diff[t] * xx).sum() / diff[t].sum()
        cy = (diff[t] * yy).sum() / diff[t].sum()
        np.testing.assert_allclose([cx, cy], [expected_x, expected_y], atol=0.15)


def test_injection_adversarial_failures():
    size = 120
    star_xy = np.array(
        [[20.0, 20.0], [20.0, 50.0], [20.0, 80.0], [100.0, 20.0], [100.0, 50.0]],
        dtype=float,
    )
    mag = np.full(len(star_xy), 15.0, dtype=float)
    images = np.full((2, size, size), 5.0, dtype=float)
    for t in range(2):
        for x, y in star_xy:
            _add_gaussian(images[t], x, y, amp=200.0, sigma=1.0)
    mask = np.zeros_like(images, dtype=bool)

    # 1. Clipped placement near top edge (y=118 + 0 > 114).
    edge_track = np.array([[60.0, 117.0], [62.0, 117.0]], dtype=float)
    clipped = inject_moving_source(
        images, mask, star_xy, mag, edge_track, trial_centers=edge_track, offset_px=0.0, flux=1.0
    )
    np.testing.assert_equal(clipped.valid, False)
    np.testing.assert_equal("clipped_placement" in clipped.failure_reasons, True)
    np.testing.assert_equal(clipped.images is None, True)

    # 2. Neighbor within 11 px drops one of the 5 stars -> missing_template.
    crowded_xy = np.vstack((star_xy, [[25.0, 20.0]]))
    crowded_mag = np.append(mag, 17.5)
    mid_track = np.array([[55.0, 50.0], [57.0, 50.0]], dtype=float)
    missing = inject_moving_source(
        images, mask, crowded_xy, crowded_mag, mid_track, trial_centers=mid_track, offset_px=0.0, flux=1.0
    )
    np.testing.assert_equal(missing.valid, False)
    np.testing.assert_equal("missing_template" in missing.failure_reasons, True)
    np.testing.assert_equal(missing.images is None, True)

    # 3. Trial center within 15 px excludes a template star.
    patches, _ = select_exposure_template_stars(images[0], mask[0], star_xy, mag, np.array([[25.0, 20.0]], dtype=float))
    np.testing.assert_equal(len(patches), 4)

    # 4. Invalid flux, offset, and zero chord raise ValueError.
    with pytest.raises(ValueError, match="flux"):
        inject_moving_source(images, mask, star_xy, mag, mid_track, trial_centers=mid_track, offset_px=0.0, flux=True)
    with pytest.raises(ValueError, match="offset"):
        inject_moving_source(images, mask, star_xy, mag, mid_track, trial_centers=mid_track, offset_px=5.0, flux=1.0)
    with pytest.raises(ValueError, match="zero chord"):
        forward_normal(np.array([[50.0, 50.0], [50.0, 50.0]], dtype=float))


def test_tied_matches_and_nonfinite_support():
    from tess.gaia_calibration import _unique_mutual_matches, temporal_median

    center = np.array([[0.0, 0.0]])
    tied = np.array([[1.0, 0.0], [-1.0, 0.0]])
    for a, b in [(center, tied), (tied, center)]:
        np.testing.assert_equal(_unique_mutual_matches(a, b, 3.0), [])
    cube = np.array([[[np.nan]], [[1.0]]])
    _, bad = temporal_median(cube, np.zeros_like(cube, dtype=bool))
    np.testing.assert_array_equal(bad, [[True]])
    with pytest.raises(ValueError, match="normal"):
        inject_moving_source(
            cube,
            np.zeros_like(cube, dtype=bool),
            center,
            [15.0],
            tied,
            0.0,
            1.0,
            trial_centers=tied,
            normal=np.array([0.0, 1.0]),
        )


def test_vertical_bleed_and_template_isolation():
    from tess.gaia_calibration import exposure_mask, isolated_templates

    frame = np.zeros((2, 21, 3))
    frame[0, 10, 1] = 80000.0
    wanted = np.zeros_like(frame, dtype=bool)
    wanted[0, 3:18, 1] = True
    np.testing.assert_array_equal(exposure_mask(frame, np.zeros_like(wanted)), wanted)
    np.testing.assert_array_equal(
        isolated_templates([[0, 0], [11, 0], [40, 0], [70, 0]], [15, 18, 16, 14]), [False, False, True, False]
    )
    np.testing.assert_array_equal(isolated_templates([[0, 0], [11.01, 0]], [15, 18]), [True, False])


def test_template_geometry_errors_propagate():
    from tess.gaia_calibration import _exposure

    image = np.zeros((50, 100))
    pixels = np.array([[10, 20], [27, 20], [44, 20], [61, 20], [78, 20]])
    image[pixels[:, 1], pixels[:, 0]] = 1
    with pytest.raises(ValueError, match="invalid subpixel phase"):
        _exposure((image, np.zeros_like(image, dtype=bool), pixels, [0, 0.51]))


def test_persistent_zero_veto_and_transient_control():
    scene = _build_registration_scene()
    scene[0][0, 0, 0] = 0
    np.testing.assert_equal(register_gaia(*scene).passed, True)
    scene[0][:, 0, 0] = 0
    with pytest.raises(ValueError, match="persistent zero"):
        register_gaia(*scene)
    with pytest.raises(ValueError, match="persistent zero"):
        inject_moving_source(*scene[:4], scene[-2], 0, 1, trial_centers=scene[-1])


def test_registration_bright_band_and_sampled_path_limits():
    images, mask, xy, mag, finite, ids, _, rev = _build_registration_scene()
    mag[:4] = [10, 14, 9.99, 14.01]
    finite[4] = False
    path = np.array([xy[5] + [6, 0], xy[6] + [6.01, 0]])
    result = register_gaia(images, mask, xy, mag, finite, ids, path, rev)
    kept = set(result.train_residuals.identifiers + result.check_residuals.identifiers)
    np.testing.assert_equal([s in kept for s in ids[:7]], [True, True, False, False, False, False, True])
