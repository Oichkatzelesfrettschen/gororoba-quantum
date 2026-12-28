"""Separate local detector effects and chromatic zenith displacement in east and north."""

import numpy as np
from scipy.spatial import ConvexHull

from .stellar_exposure import require

MODELS = ("zero", "translation", "affine", "detector_color", "seeing_color", "zenith", "band_zenith", "green_camera")


def tangent_zenith(radec, vertical):
    """Project the local vertical into the tangent plane, in units of tan(zenith angle)."""
    require(radec.ndim == 2 and radec.shape[1] == 2 and vertical.shape == (3,), "invalid geometry")
    ra, dec = np.deg2rad(radec).T
    cos, sin = np.cos(ra), np.sin(ra)
    up_xy = cos * vertical[0] + sin * vertical[1]
    dot = up_xy * np.cos(dec) + vertical[2] * np.sin(dec)
    require(np.isfinite(dot).all() and (dot > 0).all(), "below horizon")
    return (
        np.column_stack([cos * vertical[1] - sin * vertical[0], np.cos(dec) * vertical[2] - np.sin(dec) * up_xy])
        / dot[:, None]
    )


def designs(data):
    """Each pair of camera coefficients acts along increasing pixel column and row."""
    u, v, c = data["site"].T
    w = data["seeing"] - 1.75
    green = data["green"]
    jac = data["camera"]
    z = (data["zenith"] * c[:, None])[:, :, None]
    require(jac.shape == (len(c), 2, 2) and np.isfinite(jac).all() and np.isfinite(z).all(), "invalid design")
    space = np.concatenate([jac, jac * u[:, None, None], jac * v[:, None, None]], axis=2)
    chrom = np.concatenate([space, space * c[:, None, None]], axis=2)
    seeing = np.concatenate([chrom, jac * w[:, None, None], jac * (w * c)[:, None, None]], axis=2)
    separate = np.concatenate([seeing, z * (~green)[:, None, None], z * green[:, None, None]], axis=2)
    return dict(
        zero=jac[:, :, :0],
        translation=jac,
        affine=space,
        detector_color=chrom,
        seeing_color=seeing,
        zenith=np.concatenate([seeing, z], axis=2),
        band_zenith=separate,
        green_camera=np.concatenate([separate, jac * (green * c)[:, None, None]], axis=2),
    )


def solve(design, response):
    """Normalize columns before measuring conditioning. A missing column makes the fit unavailable."""
    require(design.shape[:2] == response.shape and response.shape[0] > 0, "invalid fit support")
    require(np.isfinite(design).all() and np.isfinite(response).all(), "nonfinite fit")
    columns = design.shape[-1]
    if columns == 0:
        return dict(columns=0, rank=0, condition=None, coefficients=[])
    x = design.reshape(-1, columns)
    scale = np.linalg.norm(x, axis=0)
    scale = np.where(scale > 0, scale, 1.0)
    coeff, _, rank, s = np.linalg.lstsq(x / scale, response.ravel(), rcond=None)
    return dict(
        columns=columns,
        rank=int(rank),
        condition=float(s[0] / s[-1]) if rank == columns else None,
        coefficients=(coeff / scale).tolist() if rank == columns else None,
    )


def support(data, train, query):
    """The color and detector hull, seeing range and both zenith ranges must hold in the same filter."""
    n = len(query["site"])
    result = np.zeros(n, dtype=bool)
    counts = {}
    for band, label in [(False, "r"), (True, "g")]:
        mask = train & (data["green"] == band)
        test = query["green"] == band
        if not test.any():
            continue
        sites = data["site"][mask]
        if len(sites) < 4 or np.linalg.matrix_rank(sites - sites.mean(0)) < 3:
            counts[label] = {"missing_training_hull": int(test.sum())}
            continue
        eq = ConvexHull(sites).equations
        inside = (query["site"][test] @ eq[:, :-1].T + eq[:, -1] <= 1e-10).all(axis=1)
        conditions = {"detector_color": inside}
        for field in ("seeing", "zenith"):
            x = data[field][mask]
            y = query[field][test]
            conditions[field] = ((x.min(0) <= y) & (y <= x.max(0))).reshape(len(y), -1).all(1)
        result[test] = np.logical_and.reduce(list(conditions.values()))
        counts[label] = {key: int((~values).sum()) for key, values in conditions.items()}
    return result, counts


def errors(residual):
    require(residual.shape[0] > 0 and residual.shape[1] == 2 and np.isfinite(residual).all(), "empty residuals")
    radial = np.linalg.norm(residual, axis=1)
    return dict(
        n=len(residual),
        squared_arcsec=float(radial @ radial),
        median_radius=float(np.median(radial)),
        rms_radius=float(np.sqrt(np.mean(radial**2))),
        median_east_north=np.median(residual, axis=0).tolist(),
        rms_east_north=np.sqrt(np.mean(residual**2, axis=0)).tolist(),
        p90_abs_east=float(np.percentile(abs(residual[:, 0]), 90)),
    )


def cross_validate(data, group):
    """Use common supported rows across all estimable models within a fold."""
    y = data["response"]
    models = designs(data)
    residual = {name: np.full_like(y, np.nan, dtype=float) for name in MODELS}
    folds = []
    for hold in np.unique(group):
        train = group != hold
        test = ~train
        require(train.any(), "missing training fold")
        allowed, excluded = support(data, train, {k: v[test] for k, v in data.items()})
        rows = np.flatnonzero(test)[allowed]
        fits = {}
        for key, x in models.items():
            fit = solve(x[train], y[train])
            coeff = fit.pop("coefficients")
            if coeff is not None and len(rows):
                residual[key][rows] = y[rows] - x[rows] @ coeff
                fit["error"] = errors(residual[key][rows])
            fits[key] = fit
        folds.append(
            dict(held=int(hold), total=int(test.sum()), supported=len(rows), rejected_overlapping=excluded, models=fits)
        )
    totals = {}
    for key, v in residual.items():
        valid = np.isfinite(v).all(axis=1)
        totals[key] = errors(v[valid]) if valid.any() else None
    return dict(folds=folds, totals=totals), residual


def paired_errors(data, residual, green, red, half_width=0.2):
    """A held-out star contributes once, with its green residual minus its red residual."""
    subset = abs(data["site"][:, 2] + 0.28) <= half_width
    a = np.flatnonzero(subset & (data["frame"] == green))
    b = np.flatnonzero(subset & (data["frame"] == red))
    for ix in (a, b):
        require(len(np.unique(data["star"][ix])) == len(ix), "duplicate star")
    _, i, j = np.intersect1d(data["star"][a], data["star"][b], return_indices=True)
    diffs = residual[a[i]] - residual[b[j]]
    keep = np.isfinite(diffs).all(axis=1)
    return dict(pairs=len(diffs), supported=int(keep.sum()), error=errors(diffs[keep]) if keep.any() else None)


def reserve_color(data, target, green, red, minimum=5):
    """Keep both measurements of each near-color star out of the training set."""
    reserve = np.isin(data["frame"], [green, red]) & (abs(data["site"][:, 2] + 0.28) <= 0.2)
    train = ~reserve
    require(
        train.any() and not np.intersect1d(data["star"][train], data["star"][reserve]).size, "invalid color holdout"
    )
    query = {key: v[reserve] for key, v in data.items()}
    valid, rejected = support(data, train, query)
    rows = np.flatnonzero(reserve)[valid]
    covered, _ = support(data, train, target)
    allowed = bool(covered.all())
    design = designs(target)
    summary = {}
    for name, x in designs(data).items():
        fitted = solve(x[train], data["response"][train])
        coeff = fitted.pop("coefficients")
        residual = np.full_like(data["response"], np.nan, dtype=float)
        if coeff is not None:
            residual[rows] = data["response"][rows] - x[rows] @ coeff
        pairs = paired_errors(data, residual, green, red)
        if pairs["supported"] < minimum:
            pairs["error"] = None
        fitted["pairs"] = pairs
        fitted["green_minus_red"] = (
            ((design[name][0] - design[name][1]) @ coeff).tolist() if allowed and coeff is not None else None
        )
        summary[name] = fitted
    return dict(
        held_rows=int(reserve.sum()),
        rejected_overlapping=rejected,
        target_supported=covered.tolist(),
        minimum_pairs=minimum,
        models=summary,
    )
