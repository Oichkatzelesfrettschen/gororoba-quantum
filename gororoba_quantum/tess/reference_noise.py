"""Estimate spatial variance on a training strip and test on a separated strip."""

import numpy as np


def evaluate(maps, refs, east):
    """Estimate the covariance contribution inside each compatible reference group."""
    a = np.asarray(maps, float)
    x = np.asarray(east)
    if a.shape != (len(refs), 2, len(x)) or not len(a) or not np.isfinite(x).all() or not all(refs):
        raise ValueError("invalid exposure lattice")
    top, q = a[:, 0], a[:, 1]
    valid = (np.isfinite(top) & np.isfinite(q) & (q > 0)).all(0)
    west = valid & (x < -10)
    eastward = valid & (x > 10)
    if min(west.sum(), eastward.sum()) < 80:
        return None
    # Use one common position mask for every element of the covariance matrix.
    west_top = top[:, west]
    scale = q[:, west].sum(0).mean()
    diag = west_top.var(axis=1, ddof=1).sum() / scale
    grouped = sum(west_top[np.array(refs) == r].sum(0).var(ddof=1) for r in sorted(set(refs))) / scale
    if not np.isfinite([diag, grouped]).all() or min(diag, grouped) <= 0:
        raise ValueError("degenerate training variance")
    test = top[:, eastward].sum(0).var(ddof=1) / q[:, eastward].sum(0).mean()
    if not np.isfinite(test) or test <= 0:
        raise ValueError("degenerate test variance")
    score = np.full(len(x), np.nan)
    score[valid] = top[:, valid].sum(0) / np.sqrt(q[:, valid].sum(0) * grouped)
    return dict(
        west=int(west.sum()),
        east=int(eastward.sum()),
        diagonal=float(diag),
        grouped=float(grouped),
        observed=float(test),
    ), score


def bounds(series, center, tests):
    """Rank a maximum against fixed tracks, including all completions of missing scores."""
    v = np.asarray(series, float)
    if v.ndim != 2 or not len(v) or not np.isfinite(v[:, center]).all() or np.isinf(v).any():
        raise ValueError("missing center or invalid scores")
    if len(set(tests)) != len(tests) or center in tests or not len(tests) or min(tests) < 0 or max(tests) >= v.shape[1]:
        raise ValueError("invalid test coordinates")
    best = float(v[:, center].max())
    control = v[:, tests]
    known = (control >= best).any(0)
    missing = ~np.isfinite(control).all(0)
    n = len(tests) + 1
    return dict(
        maximum=best,
        nights=len(v),
        controls=n - 1,
        complete=int((~missing).sum()),
        known_ge=int(known.sum()),
        lower=(1 + int(known.sum())) / n,
        upper=(1 + int((known | missing).sum())) / n,
    )
