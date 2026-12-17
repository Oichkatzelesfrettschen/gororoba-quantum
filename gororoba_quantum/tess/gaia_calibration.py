"""ED138 Gaia registration, exposure-level empirical templates, and pre-binning injection."""

import hashlib
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.spatial import cKDTree

import parallel

from .recovery import empirical_template

REGISTRATION_G_MIN = 10.0
REGISTRATION_G_MAX = 14.0
REGISTRATION_EDGE_PX = 4.0
REGISTRATION_SEPARATION_PX = 4.0
REGISTRATION_MAX_MATCH_PX = 3.0
REGISTRATION_PATH_EXCLUSION_PX = 6.0
MIN_TRAIN_STARS = 30
MIN_CHECK_STARS = 30
MIN_CHECK_STARS_PER_QUADRANT = 5
MAX_MEDIAN_ERROR_PX = 0.5
MAX_P90_ERROR_PX = 1.0

TEMPLATE_G_MIN_EXCLUSIVE = 14.0
TEMPLATE_G_MAX_INCLUSIVE = 16.0
TEMPLATE_NEIGHBOR_G_MAX = 18.0
TEMPLATE_NEIGHBOR_EXCLUSION_PX = 11.0
TEMPLATE_TRACK_EXCLUSION_PX = 15.0
TEMPLATE_INPUT_HALF = 9
INJECTION_PATCH_HALF = 5
INJECTION_OFFSETS_PX = (-24.0, -12.0, 0.0, 12.0, 24.0)
INJECTION_FLUXES = (0.5, 1.0, 2.0)

_RING_5X5 = np.ones((5, 5), dtype=bool)
_RING_5X5[1:4, 1:4] = False
_OFFSETS_3 = np.array([-1.0, 0.0, 1.0], dtype=float)


@dataclass(frozen=True)
class ResidualMap:
    """Matched star coordinates and post-translation residuals for one hash split."""

    identifiers: tuple[str, ...]
    catalog_xy: np.ndarray
    measured_xy: np.ndarray
    residuals: np.ndarray


@dataclass(frozen=True)
class RegistrationResult:
    """Outcome of independent Gaia registration on a temporal median image."""

    passed: bool
    failure_reasons: tuple[str, ...]
    translation: np.ndarray
    train_count: int
    check_count: int
    check_quadrant_counts: tuple[int, ...]
    median_error_px: float
    p90_error_px: float
    unmatched_candidates: int
    unmatched_maxima: int
    rejected_centroids: int
    train_residuals: ResidualMap
    check_residuals: ResidualMap


@dataclass(frozen=True)
class InjectionResult:
    """Outcome of independent pre-binning moving-source injection."""

    valid: bool
    failure_reasons: tuple[str, ...]
    images: np.ndarray | None
    templates: np.ndarray | None
    template_star_counts: tuple[int, ...]
    offset_px: float
    flux: float
    track: np.ndarray


def _validate_identifiers(identifiers: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    ids = tuple(identifiers)
    if len(set(ids)) != len(ids) or any(
        not isinstance(s, str) or not s.isascii() or not s.isdecimal() or s.startswith("0") for s in ids
    ):
        raise ValueError("invalid source identifiers")
    return ids


def sha256_is_odd(identifier: str) -> bool:
    """Return True when the low bit of SHA-256 of an ASCII decimal Gaia ID is 1."""
    return bool(hashlib.sha256(identifier.encode("ascii")).digest()[-1] % 2)


def exposure_mask(images, mask):
    """Extend saturated pixels seven rows in each direction before combining exposures."""
    bad = np.asarray(mask)
    if bad.shape != images.shape or bad.dtype != bool:
        raise ValueError("invalid detector mask")
    return bad | ~np.isfinite(images) | maximum_filter1d(images >= 80000.0, size=15, axis=-2)


def temporal_median(images: np.ndarray, mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute the temporal median image and per-pixel contamination mask.

    Masked or nonfinite pixels are excluded from the median. Any pixel that is
    masked in at least one exposure or has no finite sample is marked contaminated.
    """
    arr = np.asarray(images, dtype=float)
    bad = np.asarray(mask)
    if arr.ndim != 3 or arr.shape[0] == 0 or bad.shape != arr.shape or bad.dtype != bool:
        raise ValueError("invalid masked image cube")
    if (arr == 0).all(axis=0).any():
        raise ValueError("persistent zero pixel")
    valid = ~exposure_mask(arr, bad)
    any_valid = valid.any(axis=0)
    median = np.full(arr.shape[1:], np.nan, dtype=float)
    if any_valid.any():
        masked_values = np.where(valid, arr, np.nan)
        median[any_valid] = np.nanmedian(masked_values[:, any_valid], axis=0)
    contaminated = (~valid).any(axis=0)
    return median, contaminated


def ring_centroid(
    image: np.ndarray,
    contaminated: np.ndarray,
    x: int,
    y: int,
) -> np.ndarray | None:
    """Centroid a 3x3 patch with nonnegative weights above the 5x5 ring median."""
    keep, centers = _centroids(image, contaminated, np.array([[x, y]]))
    return centers[0] if keep[0] else None


def _centroids(image, contaminated, points):
    """Evaluate ring-subtracted moments in a batch, keeping the input order."""
    h, w = image.shape
    keep = ((points >= 2) & (points < [w - 2, h - 2])).all(axis=1)
    index = np.flatnonzero(keep)
    x, y = points[index].T
    d = np.arange(-2, 3)
    where = (y[:, None, None] + d[None, :, None], x[:, None, None] + d)
    patches = image[where]
    clean = ~contaminated[where].any((1, 2)) & np.isfinite(patches).all((1, 2))
    patches = patches[clean]
    index = index[clean]
    ring = np.median(patches[:, _RING_5X5], axis=1)
    weights = np.maximum(patches[:, 1:4, 1:4] - ring[:, None, None], 0.0)
    totals = weights.sum((1, 2))
    valid = np.isfinite(totals) & (totals > 0)
    weights = weights[valid]
    index = index[valid]
    keep[:] = False
    keep[index] = True
    moments = np.column_stack(((weights * _OFFSETS_3).sum((1, 2)), (weights * _OFFSETS_3[:, None]).sum((1, 2))))
    return keep, points[index] + moments / totals[valid, None]


def _find_isolated_maxima(image: np.ndarray, contaminated: np.ndarray) -> np.ndarray:
    """Return integer (x, y) coordinates of strict 3x3 local maxima with clean 5x5 support."""
    height, width = image.shape
    if height < 5 or width < 5:
        return np.empty((0, 2), dtype=int)
    clean = (~contaminated) & np.isfinite(image)
    center = image[2:-2, 2:-2]
    is_max = clean[2:-2, 2:-2].copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            neighbor = image[2 + dy : height - 2 + dy, 2 + dx : width - 2 + dx]
            neighbor_clean = clean[2 + dy : height - 2 + dy, 2 + dx : width - 2 + dx]
            is_max &= neighbor_clean & (center > neighbor)
    # Require the full 5x5 ring to be uncontaminated.
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            is_max &= clean[2 + dy : height - 2 + dy, 2 + dx : width - 2 + dx]
    ys, xs = np.nonzero(is_max)
    return np.column_stack((xs + 2, ys + 2)).astype(int)


def _unique_mutual_matches(
    candidates: np.ndarray,
    maxima: np.ndarray,
    max_distance: float,
) -> list[tuple[int, int]]:
    """Return (candidate_idx, maximum_idx) pairs that are unique mutual nearest within max_distance."""
    if len(candidates) == 0 or len(maxima) == 0:
        return []
    distances, nearest = cKDTree(maxima).query(candidates, k=2)
    reverse, owners = cKDTree(candidates).query(maxima, k=2)
    j = nearest[:, 0]
    good = (
        (distances[:, 0] <= max_distance)
        & (distances[:, 0] < distances[:, 1])
        & (owners[j, 0] == np.arange(len(candidates)))
        & (reverse[j, 0] < reverse[j, 1])
    )
    return list(zip(np.flatnonzero(good).tolist(), j[good].tolist(), strict=True))


def _nearest_rank_percentile_90(values: np.ndarray) -> float:
    ordered = np.sort(values)
    count = len(ordered)
    return float(ordered[(9 * count - 1) // 10])


def register_gaia(
    images: np.ndarray,
    mask: np.ndarray,
    xy: np.ndarray,
    magnitude: np.ndarray,
    finite_motion: np.ndarray,
    identifiers: list[str] | tuple[str, ...],
    forward_path: np.ndarray,
    reverse_path: np.ndarray,
) -> RegistrationResult:
    """Register already epoch-projected Gaia stars to a masked image cube.

    Fits a coordinate-median translation on even-hash matches only and evaluates
    quadrant coverage and radial error gates on odd-hash check stars.
    """
    median_image, contaminated = temporal_median(images, mask)
    height, width = median_image.shape
    ids = _validate_identifiers(identifiers)
    n = len(ids)

    pos = np.asarray(xy, dtype=float)
    mag = np.asarray(magnitude, dtype=float)
    motion_ok = np.asarray(finite_motion)
    fwd = np.asarray(forward_path, dtype=float)
    rev = np.asarray(reverse_path, dtype=float)

    if pos.shape != (n, 2) or mag.shape != (n,) or motion_ok.shape != (n,) or motion_ok.dtype != bool:
        raise ValueError("inconsistent catalog")
    if not np.isfinite(pos).all() or not np.isfinite(mag).all():
        raise ValueError("nonfinite astrometry")
    if fwd.ndim != 2 or fwd.shape[1] != 2 or rev.ndim != 2 or rev.shape[1] != 2:
        raise ValueError("invalid target paths")
    if len(fwd) == 0 or len(rev) == 0 or not np.isfinite(fwd).all() or not np.isfinite(rev).all():
        raise ValueError("invalid target paths")

    bright = mag <= REGISTRATION_G_MAX
    dist_neighbor = cKDTree(pos[bright]).query(pos, k=2)[0][:, 1]
    inside = (
        (pos[:, 0] >= REGISTRATION_EDGE_PX)
        & (pos[:, 0] <= width - 1 - REGISTRATION_EDGE_PX)
        & (pos[:, 1] >= REGISTRATION_EDGE_PX)
        & (pos[:, 1] <= height - 1 - REGISTRATION_EDGE_PX)
    )
    path_tree = cKDTree(np.vstack((fwd, rev)))
    dist_path = path_tree.query(pos, k=1)[0]

    eligible_mask = (
        (mag >= REGISTRATION_G_MIN)
        & (mag <= REGISTRATION_G_MAX)
        & motion_ok
        & inside
        & (dist_neighbor >= REGISTRATION_SEPARATION_PX)
        & (dist_path > REGISTRATION_PATH_EXCLUSION_PX)
    )
    eligible_idx = np.flatnonzero(eligible_mask)
    cand_xy = pos[eligible_idx]

    maxima = _find_isolated_maxima(median_image, contaminated)
    pairs = _unique_mutual_matches(cand_xy, maxima.astype(float), REGISTRATION_MAX_MATCH_PX)

    train_ids: list[str] = []
    train_cat: list[np.ndarray] = []
    train_meas: list[np.ndarray] = []
    check_ids: list[str] = []
    check_cat: list[np.ndarray] = []
    check_meas: list[np.ndarray] = []
    candidates, peaks = np.asarray(pairs, dtype=int).reshape(-1, 2).T
    valid, centroids = _centroids(median_image, contaminated, maxima[peaks])
    rejected_centroids = int((~valid).sum())
    for src_idx, centroid in zip(eligible_idx[candidates[valid]], centroids, strict=True):
        src_id = ids[src_idx]
        if sha256_is_odd(src_id):
            check_ids.append(src_id)
            check_cat.append(pos[src_idx])
            check_meas.append(centroid)
        else:
            train_ids.append(src_id)
            train_cat.append(pos[src_idx])
            train_meas.append(centroid)

    matched_total = len(train_ids) + len(check_ids)
    unmatched_candidates = len(eligible_idx) - matched_total
    unmatched_maxima = len(maxima) - matched_total

    train_cat_arr = np.array(train_cat, dtype=float).reshape(-1, 2)
    train_meas_arr = np.array(train_meas, dtype=float).reshape(-1, 2)
    check_cat_arr = np.array(check_cat, dtype=float).reshape(-1, 2)
    check_meas_arr = np.array(check_meas, dtype=float).reshape(-1, 2)

    if len(train_ids) > 0:
        translation = np.median(train_meas_arr - train_cat_arr, axis=0)
        train_res = train_meas_arr - (train_cat_arr + translation)
        check_res = check_meas_arr - (check_cat_arr + translation)
    else:
        translation = np.full(2, np.nan, dtype=float)
        train_res = np.empty((0, 2), dtype=float)
        check_res = np.full_like(check_cat_arr, np.nan)

    center = np.array([(width - 1) / 2.0, (height - 1) / 2.0], dtype=float)
    if len(check_ids) > 0:
        quadrant = ((check_cat_arr >= center) @ np.array([1, 2])).astype(int)
        quad_counts = tuple(int(c) for c in np.bincount(quadrant, minlength=4))
    else:
        quad_counts = (0, 0, 0, 0)

    if len(check_ids) > 0 and np.isfinite(translation).all():
        check_err = np.linalg.norm(check_res, axis=1)
        median_err = float(np.median(check_err))
        p90_err = _nearest_rank_percentile_90(check_err)
    else:
        median_err = float("nan")
        p90_err = float("nan")

    reasons: list[str] = []
    if len(train_ids) < MIN_TRAIN_STARS:
        reasons.append("insufficient_train_stars")
    if len(check_ids) < MIN_CHECK_STARS:
        reasons.append("insufficient_check_stars")
    if any(c < MIN_CHECK_STARS_PER_QUADRANT for c in quad_counts):
        reasons.append("insufficient_quadrant_coverage")
    if not np.isfinite(median_err) or median_err > MAX_MEDIAN_ERROR_PX:
        reasons.append("median_error_exceeded")
    if not np.isfinite(p90_err) or p90_err > MAX_P90_ERROR_PX:
        reasons.append("p90_error_exceeded")

    return RegistrationResult(
        passed=len(reasons) == 0,
        failure_reasons=tuple(reasons),
        translation=translation,
        train_count=len(train_ids),
        check_count=len(check_ids),
        check_quadrant_counts=quad_counts,
        median_error_px=median_err,
        p90_error_px=p90_err,
        unmatched_candidates=unmatched_candidates,
        unmatched_maxima=unmatched_maxima,
        rejected_centroids=rejected_centroids,
        train_residuals=ResidualMap(tuple(train_ids), train_cat_arr, train_meas_arr, train_res),
        check_residuals=ResidualMap(tuple(check_ids), check_cat_arr, check_meas_arr, check_res),
    )


def apply_registration(coords: np.ndarray, translation: np.ndarray) -> np.ndarray:
    """Apply the fitted training translation to source or track (x, y) coordinates."""
    pts = np.asarray(coords, dtype=float)
    shift = np.asarray(translation, dtype=float)
    if pts.ndim < 1 or pts.shape[-1] != 2 or not np.isfinite(pts).all():
        raise ValueError("invalid coordinates")
    if shift.shape != (2,) or not np.isfinite(shift).all():
        raise ValueError("invalid translation")
    return pts + shift


def forward_normal(track: np.ndarray) -> np.ndarray:
    """Rotate the forward endpoint displacement 90 degrees counterclockwise in (col, row)."""
    pts = np.asarray(track, dtype=float)
    if pts.ndim != 2 or pts.shape[0] < 2 or pts.shape[1] != 2 or not np.isfinite(pts).all():
        raise ValueError("invalid track")
    dx, dy = pts[-1] - pts[0]
    length = float(np.hypot(dx, dy))
    if not np.isfinite(length) or length <= 0.0:
        raise ValueError("zero chord")
    return np.array([-dy / length, dx / length], dtype=float)


def isolated_templates(xy, magnitude):
    """Apply only the catalog isolation cut, before edges, paths, masks and centroids."""
    pos, mag = np.asarray(xy, dtype=float), np.asarray(magnitude, dtype=float)
    if mag.ndim != 1 or pos.shape != (len(mag), 2) or not np.isfinite(pos).all() or not np.isfinite(mag).all():
        raise ValueError("invalid template catalog")
    targets = (mag > TEMPLATE_G_MIN_EXCLUSIVE) & (mag <= TEMPLATE_G_MAX_INCLUSIVE)
    pool = pos[mag <= TEMPLATE_NEIGHBOR_G_MAX]
    targets[targets] = cKDTree(pool).query(pos[targets], k=2)[0][:, 1] > TEMPLATE_NEIGHBOR_EXCLUSION_PX
    return targets


def select_exposure_template_stars(
    image: np.ndarray,
    mask: np.ndarray,
    xy: np.ndarray,
    magnitude: np.ndarray,
    trial_centers: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Select isolated 19x19 empirical template star patches and local centroids for one exposure."""
    img = np.asarray(image, dtype=float)
    bad = np.asarray(mask)
    pos = np.asarray(xy, dtype=float)
    mag = np.asarray(magnitude, dtype=float)
    trials = np.asarray(trial_centers, dtype=float)

    if img.ndim != 2 or bad.shape != img.shape or bad.dtype != bool:
        raise ValueError("invalid exposure image or mask")
    if pos.ndim != 2 or pos.shape[1] != 2 or mag.shape != (len(pos),):
        raise ValueError("inconsistent catalog")
    if not np.isfinite(pos).all() or not np.isfinite(mag).all():
        raise ValueError("nonfinite catalog")
    if trials.ndim != 2 or trials.shape[1] != 2 or (len(trials) > 0 and not np.isfinite(trials).all()):
        raise ValueError("invalid trial centers")

    contaminated = exposure_mask(img, bad)

    if not len(trials):
        raise ValueError("missing trial centers")
    eligible = isolated_templates(pos, mag) & (cKDTree(trials).query(pos)[0] > TEMPLATE_TRACK_EXCLUSION_PX)
    return _patches(img, contaminated, pos[eligible])


def _patches(img, contaminated, points):
    height, width = img.shape
    half = TEMPLATE_INPUT_HALF
    rounded = np.rint(points)
    inside = ((rounded >= half) & (rounded < [width - half, height - half])).all(1)
    pixels = rounded[inside].astype(int)
    valid, centroids = _centroids(img, contaminated, pixels)
    pixels = pixels[valid]
    x, y = pixels.T
    d = np.arange(-half, half + 1)
    where = (y[:, None, None] + d[None, :, None], x[:, None, None] + d)
    delta = centroids - pixels
    clean = ~contaminated[where].any((1, 2)) & (np.abs(delta) <= 0.5).all(1)
    return img[where][clean], delta[clean] + half


def _exposure(item):
    image, bad, points, phase = item
    stars, centers = _patches(image, bad, points)
    if len(stars) < 5:
        return None, len(stars)
    try:
        return empirical_template(stars, centers, phase), len(stars)
    except ValueError as exc:
        if str(exc) not in {"insufficient empirical stars", "invalid empirical template"}:
            raise
        return None, len(stars)


def inject_moving_source(
    images: np.ndarray,
    mask: np.ndarray,
    xy: np.ndarray,
    magnitude: np.ndarray,
    track: np.ndarray,
    offset_px: float,
    flux: float,
    *,
    normal: np.ndarray | None = None,
    trial_centers: np.ndarray,
) -> InjectionResult:
    """Inject into a fresh copy before binning. Supply all sampled control and reverse centers.

    Placement needs finite input. Detector masks and saturation apply again to
    the injected images downstream. A valid copy does not certify usable flux.
    """
    arr = np.asarray(images, dtype=float)
    bad = np.asarray(mask)
    base_track = np.asarray(track, dtype=float)

    if arr.ndim != 3 or arr.shape[0] == 0 or bad.shape != arr.shape or bad.dtype != bool:
        raise ValueError("invalid masked image cube")
    if (arr == 0).all(axis=0).any():
        raise ValueError("persistent zero pixel")
    if base_track.shape != (len(arr), 2) or not np.isfinite(base_track).all():
        raise ValueError("invalid track")
    if isinstance(offset_px, (bool, np.bool_)) or float(offset_px) not in INJECTION_OFFSETS_PX:
        raise ValueError("invalid injection offset")
    if isinstance(flux, (bool, np.bool_)) or float(flux) not in INJECTION_FLUXES:
        raise ValueError("invalid injected flux")

    expected = forward_normal(base_track)
    if normal is not None:
        supplied = np.asarray(normal, dtype=float)
        if supplied.shape != (2,) or not np.allclose(supplied, expected, rtol=0, atol=1e-12):
            raise ValueError("invalid forward normal")
    shifted = base_track + float(offset_px) * expected
    trials = np.vstack([base_track + d * expected for d in INJECTION_OFFSETS_PX])
    extra = np.asarray(trial_centers, dtype=float)
    if extra.ndim != 2 or extra.shape[1] != 2 or not len(extra) or not np.isfinite(extra).all():
        raise ValueError("invalid trial centers")
    trials = np.vstack((trials, extra))
    pos = np.asarray(xy, dtype=float)
    isolated = isolated_templates(pos, magnitude)
    points = pos[isolated]
    points = points[cKDTree(trials).query(points)[0] > TEMPLATE_TRACK_EXCLUSION_PX]
    rounded = np.rint(shifted)
    n, height, width = arr.shape

    def rejected(reason, counts):
        return InjectionResult(False, (reason,), None, None, counts, float(offset_px), float(flux), shifted)

    if (rounded < INJECTION_PATCH_HALF).any() or (rounded >= np.array([width, height]) - INJECTION_PATCH_HALF).any():
        return rejected("clipped_placement", ())
    if len(points) < 5:
        return rejected("missing_template", ())
    items = [
        (frame, flags, points, phase)
        for frame, flags, phase in zip(arr, exposure_mask(arr, bad), shifted - rounded, strict=True)
    ]
    results = parallel.ordered_map(_exposure, items, min_items=2)
    counts = tuple(count for _, count in results)
    if any(k is None for k, _ in results):
        return rejected("missing_template", counts)
    templates = np.stack([k for k, _ in results])
    injected = arr.copy()
    x, y = rounded.astype(int).T
    offsets = np.arange(-INJECTION_PATCH_HALF, INJECTION_PATCH_HALF + 1)
    where = (np.arange(n)[:, None, None], y[:, None, None] + offsets[None, :, None], x[:, None, None] + offsets)
    if not np.isfinite(injected[where]).all():
        return rejected("nonfinite_placement", counts)
    injected[where] += float(flux) * templates
    return InjectionResult(True, (), injected, templates, counts, float(offset_px), float(flux), shifted)
