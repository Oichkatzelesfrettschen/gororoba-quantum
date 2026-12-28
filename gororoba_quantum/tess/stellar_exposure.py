"""Calibrate native detector samples with disjoint stellar validation sets."""

import numpy as np
from scipy.spatial import cKDTree


def require(ok, message):
    if not ok:
        raise ValueError(message)


def grid(n, step):
    axis = np.arange(-n, n + 1) * step
    xy = np.stack(np.meshgrid(axis, axis), axis=-1).reshape(-1, 2)
    return xy[np.argsort(np.linalg.norm(xy, axis=1), kind="stable")]


def gaussian_terms(image, positions, sigma):
    """Project a tilted background out of data and unit-flux models on one fixed stamp per site."""
    require(
        image.ndim == 2 and positions.ndim == 3 and positions.shape[-1] == 2 and positions.size, "invalid dimensions"
    )
    require(np.isfinite(sigma) and sigma > 0 and np.isfinite(positions).all(), "invalid projection")
    offsets = grid(5, 1)
    origin = np.rint(positions[:, 0])
    require((origin >= 5).all() and (origin < np.array(image.shape[::-1]) - 5).all(), "stamp outside detector")
    xy = origin.astype(int)[:, None, :] + offsets
    y = image[xy[..., 1], xy[..., 0]].astype(float)
    require(np.isfinite(y).all(), "invalid stamp")
    sky = y[:, np.abs(offsets).max(axis=1) >= 4]
    noise = 1.4826 * np.median(abs(sky - np.median(sky, axis=1, keepdims=True)), axis=1)
    require(np.isfinite(noise).all() and (noise > 0).all(), "invalid sky noise")
    delta = xy[:, None] - positions[:, :, None]
    psf = np.exp(-np.sum(delta**2, axis=-1) / (2 * sigma**2))
    norm = psf.sum(-1, keepdims=True)
    require((norm > 0).all(), "empty profile")
    psf /= norm
    basis = np.column_stack([np.ones(len(offsets)), offsets])
    basis /= np.linalg.norm(basis, axis=0)
    psf -= (psf @ basis) @ basis.T
    top = np.einsum("ijk,ik->ij", psf, y) / noise[:, None] ** 2
    q = np.einsum("ijk,ijk->ij", psf, psf) / noise[:, None] ** 2
    require(np.isfinite(top).all() and np.isfinite(q).all() and (q > 0).all(), "invalid flux terms")
    return np.stack([top, q])


def isolated(catalog):
    """Return PS1 row indices in right ascension order, including all neighbors in the isolation test."""
    coords = np.column_stack([catalog["raMean"], catalog["decMean"]])
    require(len(coords) >= 20 and np.isfinite(coords).all(), "invalid field")
    ra, dec = np.deg2rad(coords).T
    unit = np.column_stack([np.cos(ra) * np.cos(dec), np.sin(ra) * np.cos(dec), np.sin(dec)])
    sep = cKDTree(unit).query(unit, k=2)[0][:, 1]
    color = catalog["gMeanPSFMag"] - catalog["rMeanPSFMag"]
    ok = (sep > 2 * np.sin(np.deg2rad(3 / 3600))) & (color > 0) & (color < 1.5)
    for band in "gr":
        mag = catalog[band + "MeanPSFMag"]
        ok &= (mag > 15) & (mag < 19) & (abs(mag - catalog[band + "MeanKronMag"]) < 0.08)
    ids = np.flatnonzero(ok)
    require(len(ids) >= 20, "insufficient isolated stars")
    return ids[np.argsort(ra[ids], kind="stable")]


def calibration(color, measurements, target_color):
    """Regress magnitude and east/north residuals on color. Clip training rows only."""
    require(color.ndim == 1 and measurements.shape == (len(color), 3), "wrong stellar shape")
    require(np.isfinite(color).all() and np.isfinite(measurements).all(), "nonfinite stars")
    design = np.column_stack([np.ones(len(color)), color - target_color])
    require(np.isfinite(design).all(), "invalid color")

    def solve(mask):
        for iteration in range(3):
            c = color[mask]
            require(
                len(c) >= 10 and np.ptp(c) >= 0.35 and c.min() <= target_color <= c.max(), "insufficient color support"
            )
            coeff = np.linalg.lstsq(design[mask], measurements[mask], rcond=None)[0]
            if iteration < 2:
                error = measurements - design @ coeff
                centered = abs(error - np.median(error[mask], axis=0))
                scale = 1.4826 * np.median(centered[mask], axis=0)
                mask = mask & (centered <= np.maximum([0.05, 0.25, 0.25], 4 * scale)).all(axis=1)
        return coeff, int(mask.sum())

    errors = np.empty_like(measurements, dtype=float)
    train = []
    fold = np.arange(len(color)) % 2
    for k in (0, 1):
        coeff, n = solve(fold != k)
        errors[fold == k] = measurements[fold == k] - design[fold == k] @ coeff
        train.append(n)
    coeff, n = solve(np.ones(len(color), bool))
    radial = np.linalg.norm(errors[:, 1:], axis=1)
    return dict(
        stars=len(color),
        used=n,
        fold_training=train,
        at_color=coeff[0].tolist(),
        slopes=coeff[1].tolist(),
        heldout_median_abs_mag=float(np.median(abs(errors[:, 0]))),
        heldout_median_radius_arcsec=float(np.median(radial)),
        heldout_p90_radius_arcsec=float(np.percentile(radial, 90)),
        heldout_signed_medians=np.median(errors, axis=0).tolist(),
        heldout_residuals=errors.tolist(),
    )


def summarize(terms, offsets):
    """Apply the same signed flux statistic and peak search to the target and displaced tracks."""
    require(terms.ndim == 4 and terms.shape[1] == 2 and terms.shape[0] > 0 and terms.shape[2] > 1, "incomplete tracks")
    require(
        offsets.shape == (terms.shape[-1], 2) and (offsets[0] == 0).all() and np.isfinite(offsets).all(),
        "invalid offsets",
    )
    require(np.isfinite(terms).all() and (terms[:, 1] > 0).all(), "invalid track support")
    a, q = terms.sum(axis=0)
    scores = a / np.sqrt(q)
    require(np.isfinite(scores).all(), "invalid scores")

    def entry(index, null):
        value = scores[0, index]
        return dict(
            offset_arcsec=offsets[index].tolist(),
            flux=float(a[0, index] / q[0, index]),
            formal_se=float(1 / np.sqrt(q[0, index])),
            formal_score=float(value),
            local_rank=(1 + int((null >= value).sum())) / len(scores),
            control_max=float(null.max()),
        )

    return dict(
        forced=entry(0, scores[1:, 0]),
        fitted=entry(int(scores[0].argmax()), scores[1:].max(1)),
        controls=len(scores) - 1,
    )


def subpixel(scores, offsets, step):
    """Estimate two axial parabola vertices around each interior maximum."""
    require(scores.ndim == 2 and offsets.shape == (scores.shape[1], 2) and step > 0, "invalid search")
    require(np.isfinite(scores).all() and np.isfinite(offsets).all(), "invalid peak")
    peak = scores.argmax(axis=1)
    center = offsets[peak]
    probes = center[:, None] + step * np.array([[-1, 0], [1, 0], [0, -1], [0, 1]])
    dist, idx = cKDTree(offsets).query(probes)
    require((dist < 1e-9).all(), "peak lacks adjacent samples")
    sides = np.take_along_axis(scores, idx, axis=1)
    low, high = sides[:, ::2], sides[:, 1::2]
    curvature = 2 * scores.max(axis=1)[:, None] - low - high
    require((curvature > 0).all(), "flat peak")
    return center + 0.5 * step * (high - low) / curvature
