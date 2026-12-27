"""Whiten measured fluxes and profile a linear nuisance model on the observed support."""

import numpy as np


def fit(data, template, covariance, nuisance=None, *, verify_response=False):
    """Fit columns of samples with a common covariance and one template per sample."""
    y, p, cov = (np.asarray(a, float) for a in (data, template, covariance))
    if y.ndim != 2 or y.shape != p.shape or y.size == 0 or cov.shape != (len(y), len(y)):
        raise ValueError("inconsistent design")
    b = np.empty((len(y), 0)) if nuisance is None else np.asarray(nuisance, float)
    if b.ndim != 2 or len(b) != len(y) or not all(np.isfinite(a).all() for a in (y, p, cov, b)):
        raise ValueError("invalid model")
    if not np.allclose(cov, cov.T, rtol=1e-12, atol=1e-14):
        raise ValueError("asymmetric covariance")
    lower = np.linalg.cholesky(cov)
    samples, design = (np.linalg.solve(lower, a) for a in (y, p))
    total = (design**2).sum(0)
    if b.shape[1]:
        basis, singular, _ = np.linalg.svd(np.linalg.solve(lower, b), full_matrices=False)
        rank = int((singular > singular[0] * max(b.shape) * np.finfo(float).eps).sum())
        basis = basis[:, :rank]
        design -= basis @ (basis.T @ design)
    else:
        rank = 0
    info = (design**2).sum(0)
    if np.any(info <= 1e-12 * total) or not np.isfinite(info).all():
        raise ValueError("unidentifiable template")
    numerator = (design * samples).sum(0)
    if verify_response:
        shifted = (design * np.linalg.solve(lower, y + p)).sum(0)
        if not np.allclose(shifted / info - numerator / info, 1, rtol=0, atol=1e-9):
            raise ValueError("incorrect unit response")
    return dict(
        flux=numerator / info,
        score=numerator / np.sqrt(info),
        error=1 / np.sqrt(info),
        transfer=info / total,
        nuisance_rank=rank,
        condition=float(np.linalg.cond(cov)),
    )


def calibrate(maps, refs, east):
    """Fit flux on matched-filter outputs. Estimate noise only at western positions."""
    top, q = np.moveaxis(np.asarray(maps, float), 1, 0)
    x = np.asarray(east)
    valid = (np.isfinite(top) & np.isfinite(q) & (q > 0)).all(0)
    if len(refs) != len(top) or np.count_nonzero(x == 0) != 17:
        raise ValueError("unexpected reference or lattice")
    west, test = x[valid] < -10, x[valid] > 10
    if min(west.sum(), test.sum()) < 80:
        return None
    p = np.sqrt(q[:, valid])
    z = top[:, valid] / p
    z -= z[:, west].mean(1, keepdims=True)
    cov = np.atleast_2d(np.cov(z[:, west]))
    diag = np.diag(np.diag(cov))
    same = np.equal.outer(refs, refs)
    center = np.count_nonzero(valid[: len(x) // 2])
    if not valid[len(x) // 2]:
        raise ValueError("missing center")
    summary, scores, operators = {}, {}, {}
    for name, c in (("diagonal", diag), ("block", 0.9 * same * cov + 0.1 * diag), ("full", 0.9 * cov + 0.1 * diag)):
        # Samples and templates are fixed within this night. Share exact covariance duplicates.
        key = c.tobytes()
        if key not in operators:
            operators[key] = fit(z, p, c, verify_response=True)
        result = operators[key]
        score = np.full(len(x), np.nan)
        score[valid] = result["score"]
        scores[name] = score
        summary[name] = dict(
            variance=float(result["score"][test].var(ddof=1)),
            condition=result["condition"],
            flux=float(result["flux"][center]),
            error=float(result["error"][center]),
            score=float(result["score"][center]),
        )
    return summary, scores
