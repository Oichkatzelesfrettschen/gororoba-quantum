"""ED138 injection templates sampled from ePSFs fitted on crops that bracket a field in the same exposure."""

import numbers
import operator
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import SupportsIndex, cast

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .gaia_calibration import (
    INJECTION_FLUXES,
    INJECTION_OFFSETS_PX,
    INJECTION_PATCH_HALF,
    InjectionResult,
    forward_normal,
)

EPSF_FACTOR = 2
EPSF_SIZE = 11
EPSF_OVER_SIZE = EPSF_SIZE * EPSF_FACTOR + 1
REMOTE_GAP_PX = 11
MIN_FIT_PIXELS = 60
MIN_CROSS_RESPONSE = 0.95
MAX_CROSS_RESPONSE = 1.05

_OFFSETS = np.arange(EPSF_SIZE) - EPSF_SIZE // 2

Origin = tuple[int, int]


@dataclass(frozen=True)
class StabilityResult:
    """Cross responses between two ePSF sources over every supplied exposure, in both directions."""

    passed: bool
    failure_reasons: tuple[str, ...]
    medians: tuple[float, float]
    p10: tuple[float, float]
    p90: tuple[float, float]
    exposures: int


def _axis_weights(phase: NDArray[np.float64]) -> NDArray[np.float64]:
    """Linear interpolation rows for one axis; grid node 11 + 2 (d - phase) matches the common-support fit."""
    coordinates = EPSF_OVER_SIZE // 2 + EPSF_FACTOR * (_OFFSETS[None, :] - phase[:, None])
    nodes = np.minimum(np.floor(coordinates).astype(int), EPSF_OVER_SIZE - 2)
    fraction = coordinates - nodes
    weights = np.zeros((len(phase), EPSF_SIZE, EPSF_OVER_SIZE))
    rows = np.arange(len(phase))[:, None]
    columns = np.arange(EPSF_SIZE)[None, :]
    weights[rows, columns, nodes] = 1 - fraction
    weights[rows, columns, nodes + 1] += fraction
    return weights


def epsf_patches(grids: ArrayLike, phases: ArrayLike, *, floor: bool) -> tuple[NDArray[np.float64], NDArray[np.bool_]]:
    """Sample each oversampled ePSF grid at its exposure's (column, row) phase as a unit-sum 11 by 11 kernel.

    floor=False keeps signed samples, as the common-support fit does; floor=True clips negative samples
    to zero before normalization, since injected flux has no negative support. An exposure whose grid
    holds any nonfinite node, or whose kernel sum is not positive, is invalid and returns NaN.
    """
    grid = np.asarray(grids, dtype=float)
    phase = np.asarray(phases, dtype=float)
    if grid.ndim != 3 or grid.shape[1:] != (EPSF_OVER_SIZE, EPSF_OVER_SIZE) or phase.shape != (len(grid), 2):
        raise ValueError("invalid ePSF grids")
    if not np.isfinite(phase).all() or (abs(phase) > 0.5).any():
        raise ValueError("invalid subpixel phase")
    finite = np.isfinite(grid).all((1, 2))
    clean = np.where(finite[:, None, None], grid, 0.0)
    sampled = np.einsum("jab,jbc,jdc->jad", _axis_weights(phase[:, 1]), clean, _axis_weights(phase[:, 0]))
    if floor:
        sampled = np.maximum(sampled, 0.0)
    totals = sampled.sum((1, 2))
    valid = finite & np.isfinite(totals) & (totals > 0)
    kernels = np.full(sampled.shape, np.nan)
    kernels[valid] = sampled[valid] / totals[valid, None, None]
    return kernels, valid


def cross_responses(fit_kernels: ArrayLike, injected_kernels: ArrayLike, masks: ArrayLike) -> NDArray[np.float64]:
    """Noiseless common-support amplitude per unit injected flux for each (fit, injected, mask) triple.

    The fit amplitude is linear in the data and its centered template sums to zero on the mask, so a
    unit-sum injection returns sum(h k) / sum(h h) whatever the constant sky. Both kernels normalize on
    the full aperture before masking. A mask the fit would reject (fewer than 60 pixels, or masked
    centered energy below half the full-aperture energy) returns NaN.
    """
    fit, injected = np.asarray(fit_kernels, dtype=float), np.asarray(injected_kernels, dtype=float)
    keep = np.asarray(masks)
    if fit.ndim != 3 or fit.shape[1:] != (EPSF_SIZE, EPSF_SIZE) or injected.shape != fit.shape:
        raise ValueError("invalid aperture geometry")
    if keep.dtype != bool or keep.shape not in (fit.shape, fit.shape[1:]):
        raise ValueError("invalid aperture geometry")
    keep = np.broadcast_to(keep, fit.shape)
    if not np.isfinite(fit).all() or not np.isfinite(injected).all():
        raise ValueError("nonfinite template")
    try:
        with np.errstate(over="raise"):
            fit_sum, injected_sum = fit.sum((1, 2)), injected.sum((1, 2))
    except FloatingPointError:
        raise ValueError("nonfinite template") from None
    if (fit_sum <= 0).any() or (injected_sum <= 0).any():
        raise ValueError("nonpositive template sum")
    unit = fit / fit_sum[:, None, None]
    k_inj = injected / injected_sum[:, None, None]
    full = ((unit - unit.mean((1, 2), keepdims=True)) ** 2).sum((1, 2))
    count = keep.sum((1, 2))
    safe = np.maximum(count, 1)
    mean = np.where(keep, unit, 0.0).sum((1, 2)) / safe
    h = np.where(keep, unit - mean[:, None, None], 0.0)
    energy = (h**2).sum((1, 2))
    admissible = (count >= MIN_FIT_PIXELS) & (full > 0) & (energy > 0) & (energy >= full / 2)
    response = np.full(len(fit), np.nan)
    response[admissible] = (h * k_inj).sum((1, 2))[admissible] / energy[admissible]
    return response


def stability(
    kernels_a: ArrayLike,
    kernels_b: ArrayLike,
    masks: ArrayLike,
    *,
    lower: float = MIN_CROSS_RESPONSE,
    upper: float = MAX_CROSS_RESPONSE,
) -> StabilityResult:
    """Compare two sources of signed kernels exposure by exposure on the supplied fit masks.

    Every exposure must hold finite kernels from both sources and an admissible mask; one gap fails
    the check, since the injection needs a template at every accepted exposure. Both direction
    medians must lie in [lower, upper]. The nearest-rank 10th and 90th percentiles are reported.
    """
    a, b = np.asarray(kernels_a, dtype=float), np.asarray(kernels_b, dtype=float)
    if a.ndim != 3 or a.shape != b.shape or not len(a):
        raise ValueError("invalid kernel stacks")
    finite = np.isfinite(a).all((1, 2)) & np.isfinite(b).all((1, 2))
    nan = (float("nan"), float("nan"))
    if not finite.all():
        return StabilityResult(False, ("missing_kernel",), nan, nan, nan, len(a))
    ab = cross_responses(a, b, masks)
    ba = cross_responses(b, a, masks)
    if not (np.isfinite(ab) & np.isfinite(ba)).all():
        return StabilityResult(False, ("inadmissible_support",), nan, nan, nan, len(a))

    def rank(values: NDArray[np.float64], q: int) -> float:
        ordered = np.sort(values)
        return float(ordered[max((q * len(ordered) - 1) // 10, 0)])

    medians = (float(np.median(ab)), float(np.median(ba)))
    reasons = () if all(lower <= m <= upper for m in medians) else ("out_of_band",)
    return StabilityResult(
        not reasons, reasons, medians, (rank(ab, 1), rank(ba, 1)), (rank(ab, 9), rank(ba, 9)), len(a)
    )


def _origin(value: Sequence[object]) -> Origin:
    items = tuple(value)
    if len(items) != 2 or any(isinstance(v, bool) or not isinstance(v, numbers.Integral) for v in items):
        raise ValueError("invalid crop origin")
    return operator.index(cast(SupportsIndex, items[0])), operator.index(cast(SupportsIndex, items[1]))


def remote_crops(field: Sequence[object], candidates: Iterable[Sequence[object]], width: int) -> tuple[Origin, Origin]:
    """Choose two crops of the field's width placed symmetrically about it, at field - v and field + v.

    Both crops and the field are equal squares with integer lower-left (column, row) origins. Each crop
    lies at least width + 11 pixels from the field and from the other crop in Chebyshev distance, leaving
    an 11-pixel unused gap. Displacements v order by Chebyshev length, then Manhattan length, then
    column-axis before row-axis component, before any flux is read. To first order in a smooth PSF
    gradient, the field sits at the mean of a bracketing pair.
    """
    if isinstance(width, bool) or not isinstance(width, numbers.Integral) or width <= 0:
        raise ValueError("invalid crop geometry")
    origin = _origin(field)
    points = [_origin(c) for c in candidates]
    if len(set(points)) != len(points):
        raise ValueError("invalid crop origin")
    available = set(points)
    reach = int(width) + REMOTE_GAP_PX
    shifts = {
        (p[0] - origin[0], p[1] - origin[1])
        for p in points
        if max(abs(p[0] - origin[0]), abs(p[1] - origin[1])) >= reach
    }
    canonical = {max(v, (-v[0], -v[1])) for v in shifts}

    def key(v: Origin) -> tuple[int, int, int, int]:
        return max(abs(v[0]), abs(v[1])), abs(v[0]) + abs(v[1]), -abs(v[0]), v[1]

    for v in sorted(canonical, key=key):
        low = (origin[0] - v[0], origin[1] - v[1])
        high = (origin[0] + v[0], origin[1] + v[1])
        if low in available and high in available:
            return low, high
    raise ValueError("insufficient remote crops")


def inject_remote_template(
    images: ArrayLike,
    mask: ArrayLike,
    track: ArrayLike,
    offset_px: float,
    flux: float,
    grids: ArrayLike,
    *,
    cadences: ArrayLike,
    grid_cadences: ArrayLike,
    normal: ArrayLike | None = None,
) -> InjectionResult:
    """Add flux times the remote-crop ePSF kernel along an offset track in a fresh copy before binning.

    The grids join the images on equal cadence identifiers. The kernel comes from pixels disjoint from
    the field; the detector mask is checked here and applies again to the injected images downstream.
    """
    arr = np.asarray(images, dtype=float)
    bad = np.asarray(mask)
    base_track = np.asarray(track, dtype=float)
    grid = np.asarray(grids, dtype=float)
    if arr.ndim != 3 or arr.shape[0] == 0 or bad.shape != arr.shape or bad.dtype != bool:
        raise ValueError("invalid masked image cube")
    n, height, width = arr.shape
    if grid.shape != (n, EPSF_OVER_SIZE, EPSF_OVER_SIZE):
        raise ValueError("invalid ePSF grids")
    ids, grid_ids = np.asarray(cadences), np.asarray(grid_cadences)
    if ids.shape != (n,) or grid_ids.shape != (n,) or ids.dtype.kind not in "iu" or grid_ids.dtype.kind not in "iu":
        raise ValueError("invalid cadence identifiers")
    if not np.array_equal(ids, grid_ids) or len(np.unique(ids)) != n:
        raise ValueError("cadence join mismatch")
    if (arr == 0).all(axis=0).any():
        raise ValueError("persistent zero pixel")
    if base_track.shape != (n, 2) or not np.isfinite(base_track).all():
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
    rounded = np.rint(shifted)

    def rejected(reason: str) -> InjectionResult:
        return InjectionResult(False, (reason,), None, None, (), float(offset_px), float(flux), shifted)

    if (rounded < INJECTION_PATCH_HALF).any() or (rounded >= np.array([width, height]) - INJECTION_PATCH_HALF).any():
        return rejected("clipped_placement")
    kernels, valid = epsf_patches(grid, shifted - rounded, floor=True)
    if not valid.all():
        return rejected("missing_template")
    injected = arr.copy()
    x, y = rounded.astype(int).T
    offsets = np.arange(-INJECTION_PATCH_HALF, INJECTION_PATCH_HALF + 1)
    where = (np.arange(n)[:, None, None], y[:, None, None] + offsets[None, :, None], x[:, None, None] + offsets)
    if not np.isfinite(injected[where]).all():
        return rejected("nonfinite_placement")
    injected[where] += float(flux) * kernels
    return InjectionResult(True, (), injected, kernels, (), float(offset_px), float(flux), shifted)
