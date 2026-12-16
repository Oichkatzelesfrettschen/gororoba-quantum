"""ED138 detector selection, timing and injection checks before any blind search."""

from fractions import Fraction

import numpy as np

import parallel

from .calibration import fit_patch
from .paired import on_science_pixels


def rank_fields(reference, counts):
    """Rank a complete prefiltered disjoint grid of equal-area detector squares."""
    if type(reference) is not int or reference <= 0:
        raise ValueError("invalid reference")
    rank = []
    grid = set()
    for point, count in counts.items():
        if len(point) != 2 or any(type(v) is not int for v in point) or type(count) is not int or count < 0:
            raise ValueError("missing or malformed field")
        if not on_science_pixels(*point, 1):
            raise ValueError("invalid field origin")
        grid.add(tuple(v % 180 for v in point))
        if len(grid) > 1:
            raise ValueError("inconsistent detector grid")
        if count * 2 >= reference and count <= 2 * reference:
            rank.append((Fraction(max(count, reference), min(count, reference)), point))
    if len(rank) < 4:
        raise ValueError("insufficient fields")
    return [p for _, p in sorted(rank)[:4]]


def direct_check(times, hourly_times, vectors, direct, direct_times, project):
    """Compare projected hourly interpolation with direct samples in forward and reflected order."""
    times, hourly_times, vectors, direct = (np.asarray(a, dtype=float) for a in (times, hourly_times, vectors, direct))
    for axis in (times, hourly_times):
        if axis.ndim != 1 or len(axis) < 2 or not np.isfinite(axis).all() or not (np.diff(axis) > 0).all():
            raise ValueError("invalid times")
    if hourly_times[0] > times[0] or hourly_times[-1] < times[-1] or np.max(np.diff(hourly_times)) > 1 / 24 + 1e-8:
        raise ValueError("ephemeris gap")
    if vectors.shape != (len(hourly_times), 3) or direct.shape != (2, len(times), 3):
        raise ValueError("direction shape")

    def unit(v):
        length = np.linalg.norm(v, axis=-1, keepdims=True)
        if not np.isfinite(length).all() or (length == 0).any():
            raise ValueError("invalid direction")
        return v / length

    t = np.stack([times, times[0] + (times[-1] - times)])
    epochs = np.asarray(direct_times, dtype=float)
    if epochs.shape != t.shape or not np.allclose(epochs, t, rtol=0, atol=1e-9):
        raise ValueError("direct epochs do not match observer times")
    interp = unit(np.stack([np.interp(t, hourly_times, c) for c in unit(vectors).T], axis=-1))
    xy, truth = (np.asarray(project(v)) for v in (interp, unit(direct)))
    if xy.shape != (2, len(times), 2) or truth.shape != xy.shape or not np.isfinite([xy, truth]).all():
        raise ValueError("invalid projection")
    errors = np.linalg.norm(xy - truth, axis=-1)
    if errors.max() > 0.05:
        raise ValueError("ephemeris exceeds 0.05 pixels")
    return xy, errors


def _shift_star(item):
    star, center, phase = item
    if not np.isfinite(star).all() or not np.isfinite(center).all() or (abs(center - 9) > 0.5).any():
        return None
    ring = np.zeros((19, 19), bool)
    ring[2:17, 2:17] = True
    ring[4:15, 4:15] = False
    delta = (center - phase)[:, None, None] + np.arange(-5, 6)[None, :, None] - np.arange(19)
    x, y = np.where(abs(delta) < 3, np.sinc(delta) * np.sinc(delta / 3), 0)
    patch = y @ (star - np.median(star[ring])) @ x.T
    total = patch.sum()
    return patch / total if np.isfinite(total) and total > 0 else None


def empirical_template(stars, centers, phase):
    """Shift isolated unmasked 19-square stars directly to a common fractional phase.

    Centers are zero-based (column, row) centroids. Inputs require a prior neighbor and track veto.
    """
    stars, centers, phase = (np.asarray(x, dtype=float) for x in (stars, centers, phase))
    if stars.ndim != 3 or stars.shape[1:] != (19, 19) or centers.shape != (len(stars), 2) or phase.shape != (2,):
        raise ValueError("invalid star geometry")
    if not np.isfinite(phase).all() or (abs(phase) > 0.5).any():
        raise ValueError("invalid subpixel phase")
    items = [(star, center, phase) for star, center in zip(stars, centers, strict=True)]
    samples = [sample for sample in parallel.ordered_map(_shift_star, items) if sample is not None]
    if len(samples) < 5:
        raise ValueError("insufficient empirical stars")
    kernel = np.maximum(np.median(samples, axis=0), 0)
    if not np.isfinite(kernel.sum()) or kernel.sum() <= 0:
        raise ValueError("invalid empirical template")
    return kernel / kernel.sum()


def paired_fit(kernels, patches, noise):
    """Fit original and injected 11-square apertures on their valid pixel intersection."""
    if kernels.shape != (2, 2, 11, 11) or patches.shape != (2, 11, 11) or noise.shape != patches.shape:
        raise ValueError("invalid paired geometry")
    common = (np.isfinite(patches) & np.isfinite(noise) & (noise > 0)).all(axis=0)
    return tuple(fit_patch(k, p, n, common) for k, p, n in zip(kernels, patches, noise, strict=True))


def response(before, after, center_variance, flux):
    """Use B1 amplitudes at center, minus eight and plus eight in identical bin order."""
    if (
        before.ndim != 2
        or before.shape[1] != 3
        or before.shape != after.shape
        or center_variance.shape != (len(before),)
    ):
        raise ValueError("invalid track")
    if isinstance(flux, (bool, np.bool_)) or flux not in (0.5, 1.0, 2.0):
        raise ValueError("invalid injected flux")
    keep = np.isfinite([before, after]).all(axis=(0, 2)) & np.isfinite(center_variance) & (center_variance > 0)
    if keep.sum() < 50:
        raise ValueError("common bins")
    var = center_variance[keep]
    weights = var.min() / var
    weights /= weights.sum()
    effective = 1 / (weights @ weights)
    if effective < 30:
        raise ValueError("effective bins")
    ratios = weights @ ((after[keep] - before[keep]) / flux)
    if not np.isfinite(ratios).all():
        raise ValueError("nonfinite response")
    return ratios, max(abs(ratios[1:])), np.flatnonzero(keep), effective


def detector_count(source_ids, sky, magnitude, expected, world_to_pixel, origin, width):
    """Count a complete DR3 cone on a half-open square in one-based detector coordinates."""
    ids, sky, mag = map(np.asarray, (source_ids, sky, magnitude))
    if (
        type(expected) is not int
        or expected < 0
        or ids.shape != (expected,)
        or ids.dtype.kind not in "iu"
        or (ids <= 0).any()
        or len(np.unique(ids)) != expected
    ):
        raise ValueError("incomplete or duplicate Gaia IDs")
    if (
        sky.shape != (expected, 2)
        or mag.shape != ids.shape
        or not np.isfinite(sky).all()
        or (abs(sky[:, 1]) > 90).any()
        or (sky[:, 0] < 0).any()
        or (sky[:, 0] >= 360).any()
        or not ((mag >= 10) & (mag <= 18)).all()
    ):
        raise ValueError("invalid Gaia row")
    if width not in (108, 140) or len(origin) != 2 or any(type(x) is not int for x in origin):
        raise ValueError("invalid square")
    if not on_science_pixels(*origin, width):
        raise ValueError("outside science pixels")
    pixels = np.asarray(world_to_pixel(sky, 1))
    if pixels.shape != sky.shape or not np.isfinite(pixels).all():
        raise ValueError("invalid WCS")
    displacement = pixels - (np.asarray(origin) - 0.5)
    return int(((displacement >= 0) & (displacement < width)).all(axis=1).sum())


def calibration(null_scores, tracks):
    """Evaluate the four selected fields per sector in rank order.

    This subgate excludes timing, registration, replay and target recovery.
    Null scores have sector, field and direction axes. Track ratios have sector,
    flux level, field, offset and location axes. An all-NaN triple records a
    rejected track whose reason belongs in the accompanying acquisition ledger.
    """
    null_scores, tracks = map(lambda x: np.asarray(x, dtype=float), (null_scores, tracks))
    if null_scores.shape != (5, 4, 2) or tracks.shape != (5, 3, 4, 5, 3):
        raise ValueError("incomplete calibration grid")
    if not np.isfinite(null_scores).all():
        raise ValueError("missing null")
    valid = np.isfinite(tracks).all(axis=-1)
    if not (valid | np.isnan(tracks).all(axis=-1)).all():
        raise ValueError("invalid track triple")
    null_failures = np.argwhere(abs(null_scores) >= 3)
    records = []
    for i, sector in enumerate((12, 39, 66, 93, 104)):
        for j, level in enumerate((0.5, 1.0, 2.0)):
            sample = tracks[i, j][valid[i, j]]
            count = len(sample)
            values = np.column_stack((sample[:, 0], abs(sample[:, 1:]).max(axis=1)))
            record = dict(sector=sector, level=level, count=count, accepted=False)
            if count:
                center, leak = np.median(values, axis=0)
                ordered = np.sort(values, axis=0)
                outside = (values < [0.9, 0]) | (values > [1.1, 0.05])
                record.update(
                    jointly_inside=int((~outside.any(axis=1)).sum()),
                    medians=[float(center), float(leak)],
                    extrema_and_deciles=ordered[[0, (count - 1) // 10, (9 * count - 1) // 10, -1]].tolist(),
                    outside=outside.sum(axis=0).tolist(),
                    accepted=bool(count >= 18 and 0.9 <= center <= 1.1 and leak <= 0.05),
                )
            records.append(record)
    return len(null_failures) == 0 and all(r["accepted"] for r in records), null_failures, records
