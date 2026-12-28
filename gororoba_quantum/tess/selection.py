"""Joint TESS search calibration. The training controls and the rank controls must be disjoint.

Score arrays have one row per unselected trajectory at a common position and epoch. Columns refer
to the same four single-scale backgrounds in WIDTHS order. Sequential backgrounds act on pixels.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from itertools import combinations, permutations, product

import numpy as np

WIDTHS = (5, 7, 9, 15)
SUBSETS = tuple(c for k in range(1, 5) for c in combinations(WIDTHS, k))
CASCADES = tuple(c for k in range(2, 5) for c in permutations(WIDTHS, k))
RULES = ("mean", "geometric", "minimum", "maximum", "median", "gls")
CHOICES = tuple((rule, c) for c in SUBSETS for rule in (RULES if len(c) > 1 else ("single",))) + tuple(
    ("cascade", c) for c in CASCADES
)


def backgrounds(residual, subtract) -> Iterator[tuple[tuple[int, ...], np.ndarray]]:
    """Yield each ordered path once. The nonmutating subtract takes a residual and box half-width."""

    def walk(prefix, image):
        for width in WIDTHS:
            if width not in prefix:
                key = (*prefix, width)
                child = subtract(image, width // 2)
                yield key, child
                yield from walk(key, child)

    yield from walk((), residual)


def crossed_grid(sites, factors, distances, flux_shift, distance_shift):
    """Rotate independently over 16 copies of the original grid. Preserve the physical anchor of each slot."""
    if any(len(axis) != 4 or len(set(axis)) != 4 for axis in (factors, distances)):
        raise ValueError("expected four distinct factors and distances")
    if flux_shift not in range(4) or distance_shift not in range(4):
        raise ValueError("invalid grid shift")
    return [
        (x, y, factors[(factors.index(f) + flux_shift) % 4], distances[(distances.index(d) + distance_shift) % 4])
        for x, y, f, d in sites
    ]


def _complete_scores(scores):
    """Check masks before converting to an array, which exposes hidden values."""
    values = scores if isinstance(scores, np.ndarray) else np.ma.asarray(scores)
    if np.ma.is_masked(values):
        raise ValueError("missing scores")
    return np.asarray(values)


def combinations_of_scores(scores, training) -> Iterator[tuple[tuple[str, tuple[int, ...]], np.ndarray]]:
    """Fuse standardized scores before peak selection. Use the geometric mean of one-sided likelihood ratios.

    For one-sided log likelihood ratio max(z,0)^2/2 the geometric mean maps to RMS of the positive
    parts. Its null differs from that of a single scale. Every output enters the same control maximum.
    """
    train, data = (_complete_scores(a).astype(float, copy=False) for a in (training, scores))
    for table in (train, data):
        if table.ndim != 2 or table.shape[1] != 4 or not len(table) or not np.isfinite(table).all():
            raise ValueError("need finite, aligned four-column scores")
    if len(train) <= 4:
        raise ValueError("insufficient training controls")
    scale = train.std(0, ddof=1)
    if (scale <= 0).any():
        raise ValueError("constant training score")
    z = (data - train.mean(0)) / scale
    correlation = np.corrcoef(train.T)
    for widths in SUBSETS:
        indices = [WIDTHS.index(w) for w in widths]
        v = z[:, indices]
        if len(widths) == 1:
            yield ("single", widths), v[:, 0]
            continue
        cov = correlation[np.ix_(indices, indices)]
        # A fixed ridge bounds sensitivity to nearly identical backgrounds.
        weights = np.linalg.solve(cov + 0.01 * np.eye(len(indices)), np.ones(len(indices)))
        yield ("mean", widths), v.mean(1)
        yield ("geometric", widths), np.sqrt(np.mean(np.maximum(v, 0) ** 2, axis=1))
        yield ("minimum", widths), v.min(1)
        yield ("maximum", widths), v.max(1)
        yield ("median", widths), np.median(v, axis=1)
        yield ("gls", widths), (v @ weights) / weights.sum()


def ccd_ranks(
    peaks,
    controls: Mapping[str, np.ndarray],
    shells: Sequence[str],
    banks: Sequence[str],
    *,
    exchangeable: bool,
    additional: Sequence[str] = (),
    training: Mapping[str, np.ndarray] | None = None,
):
    """Rank against maxima over complete null CCDs, one unique realization per key.

    Each tensor has axes (64 cores, shells, banks, choices). Each entry is the maximum after the
    whole corresponding search. Include other searched statistics such as the historical 11-pixel
    control in additional if eligible. The caller certifies exchangeability and identical search
    procedures, including disjoint upstream training. By default peaks are raw and comparable with
    the control maxima. For a prespecified scaled test supply a complete observed tensor and separate
    training CCDs. Each shell, bank and choice uses its own training distribution of core maxima.
    The result addresses a complete-null detector, without a mixed-sky guarantee.
    """
    if exchangeable is not True or len(controls) < 19:
        raise ValueError("require at least 19 exchangeable complete searches")
    reference = {} if training is None else training
    for labels in (shells, banks, additional, tuple(controls), tuple(reference)):
        if isinstance(labels, (str, bytes)) or any(not isinstance(label, str) or not label.strip() for label in labels):
            raise ValueError("expected a sequence of nonempty labels")
        if len(set(labels)) != len(labels):
            raise ValueError("duplicate or empty identifiers")
    shape = (64, len(shells), len(banks), len(CHOICES) + len(additional))
    values = _complete_scores(peaks)
    if values.dtype.kind in "iu" and np.all((values >= -(2**53)) & (values <= 2**53)):
        values = values.astype(np.float64)
    if values.dtype not in (np.float64, np.float32):
        raise ValueError("use single or double precision scores")
    if 0 in shape or not values.size or not np.isfinite(values).all():
        raise ValueError("empty search or invalid peak")
    by_peak: dict = {}

    def validated(label, control):
        tensor = _complete_scores(control)
        if tensor.dtype != values.dtype:
            raise ValueError("use the same precision for observed and control scores")
        if tensor.shape != shape or not np.isfinite(tensor).all():
            raise ValueError(f"incomplete CCD control {label}")
        tied = by_peak.setdefault(tensor.max(), [])
        if any(np.array_equal(tensor, previous) for previous in tied):
            raise ValueError("repeated complete control")
        tied.append(tensor)
        return tensor

    if training is None:
        maxima = [validated(label, control).max() for label, control in controls.items()]
    else:
        if len(reference) < 2 or reference.keys() & controls.keys() or values.shape != shape:
            raise ValueError("need a complete observed CCD and disjoint training CCDs")
        sample = np.stack([validated(k, v).max(axis=0) for k, v in reference.items()]).astype(float)
        if any(np.array_equal(values, t) for t in by_peak.get(values.max(), ())):
            raise ValueError("observation reused for training")
        center, scale = sample.mean(axis=0), sample.std(axis=0, ddof=1)
        if not np.isfinite(center).all() or not np.isfinite(scale).all() or (scale <= 0).any():
            raise ValueError("invalid training scale")
        maxima = [((validated(k, v) - center) / scale).max() for k, v in controls.items()]
        values = (values - center) / scale
    ties_or_larger = len(maxima) - np.searchsorted(np.sort(maxima), values, side="left")
    return (1 + ties_or_larger) / (1 + len(maxima))


def motion_grid(times, epoch, rates, accelerations, phases):
    """Pixel offsets for arbitrary sky rates, accelerations and phases. Inputs use pixels and days."""
    dt = np.asarray(times, float) - epoch
    if dt.ndim != 1 or not dt.size or not np.isfinite(dt).all():
        raise ValueError("invalid epochs")
    for rate, acceleration, phase in product(rates, accelerations, phases):
        terms = np.asarray((rate, acceleration, phase), float)
        if terms.shape != (3, 2) or not np.isfinite(terms).all():
            raise ValueError("expected finite two-component motion terms")
        yield (rate, acceleration, phase), terms[2] + dt[:, None] * (terms[0] + 0.5 * dt[:, None] * terms[1])


def recovery_by_cell(outcomes, *, confidence=0.95):
    """Count every planted site once per cell, including misses and lost support.

    Rows are (cell, independent site ID, recovered boolean). The Wilson limits assume independent
    Bernoulli sites. Aggregate dependent copies or use a spatial block analysis before inference.
    """
    from statistics import NormalDist

    if not 0 < confidence < 1:
        raise ValueError("invalid confidence level")
    z = NormalDist().inv_cdf((1 + confidence) / 2)
    cells: dict = {}
    for cell, site, recovered in outcomes:
        group = cells.setdefault(cell, {})
        if site in group or not isinstance(recovered, (bool, np.bool_)):
            raise ValueError("repeated site or invalid verdict")
        group[site] = int(recovered)
    if not cells:
        raise ValueError("empty injection set")
    for cell, group in cells.items():
        n, k = len(group), sum(group.values())
        p = k / n
        center = (k + z**2 / 2) / (n + z**2)
        radius = z * (k * (1 - p) + z**2 / 4) ** 0.5 / (n + z**2)
        yield cell, n, k, p, 0.0 if not k else center - radius, 1.0 if k == n else center + radius
