"""ED138 injection templates sampled from an ePSF fitted on a remote crop of the same exposure."""

from collections.abc import Iterable, Sequence

import numpy as np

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
MIN_CROSS_RESPONSE = 0.95
MAX_CROSS_RESPONSE = 1.05

_OFFSETS = np.arange(EPSF_SIZE) - EPSF_SIZE // 2


def _axis_weights(phase):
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


def epsf_patches(grids, phases):
    """Sample each oversampled ePSF grid at its exposure's (column, row) phase as a unit-sum 11 by 11 kernel.

    Negative samples floor at zero before normalization, as the injected flux carries no negative support.
    Returns the kernels and a validity flag per exposure.
    """
    grid = np.asarray(grids, dtype=float)
    phase = np.asarray(phases, dtype=float)
    if grid.ndim != 3 or grid.shape[1:] != (EPSF_OVER_SIZE, EPSF_OVER_SIZE) or phase.shape != (len(grid), 2):
        raise ValueError("invalid ePSF grids")
    if not np.isfinite(phase).all() or (abs(phase) > 0.5).any():
        raise ValueError("invalid subpixel phase")
    rows = _axis_weights(phase[:, 1])
    columns = _axis_weights(phase[:, 0])
    with np.errstate(invalid="ignore"):
        sampled = np.maximum(np.einsum("jab,jbc,jdc->jad", rows, grid, columns), 0.0)
    totals = sampled.sum((1, 2))
    valid = np.isfinite(totals) & (totals > 0)
    kernels = np.full(sampled.shape, np.nan)
    kernels[valid] = sampled[valid] / totals[valid, None, None]
    return kernels, valid


def cross_responses(fit_kernels, injected_kernels, mask):
    """Noiseless amplitude per unit injected flux when the common-support fit uses each fit kernel.

    The fit amplitude is linear in the data and its centered template sums to zero, so a pure
    injection of unit-sum injected_kernel returns sum(h k) / sum(h h) on the masked pixels.
    Both kernels normalize on the full aperture before masking, as in the fit.
    """
    fit, injected = np.asarray(fit_kernels, dtype=float), np.asarray(injected_kernels, dtype=float)
    keep = np.asarray(mask)
    if fit.ndim != 3 or fit.shape[1:] != (EPSF_SIZE, EPSF_SIZE) or injected.shape != fit.shape:
        raise ValueError("invalid aperture geometry")
    if keep.shape != fit.shape[1:] or keep.dtype != bool or not keep.any():
        raise ValueError("invalid aperture geometry")
    if not np.isfinite(fit).all() or not np.isfinite(injected).all():
        raise ValueError("nonfinite template")
    fit_sum, injected_sum = fit.sum((1, 2)), injected.sum((1, 2))
    if (fit_sum <= 0).any() or (injected_sum <= 0).any():
        raise ValueError("nonpositive template sum")
    k = fit[:, keep] / fit_sum[:, None]
    h = k - k.mean(1, keepdims=True)
    energy = (h**2).sum(1)
    if not (energy > 0).all():
        raise ValueError("degenerate fit template")
    return (h * (injected[:, keep] / injected_sum[:, None])).sum(1) / energy


def cross_response(fit_kernel, injected_kernel, mask):
    """Scalar form of cross_responses for one pair of 11 by 11 kernels."""
    return float(cross_responses(np.asarray(fit_kernel)[None], np.asarray(injected_kernel)[None], mask)[0])


def stability(grids_a, grids_b, phases):
    """Median cross responses between two remote ePSFs per exposure, each direction on the full aperture."""
    a, valid_a = epsf_patches(grids_a, phases)
    b, valid_b = epsf_patches(grids_b, phases)
    both = valid_a & valid_b
    if not both.any():
        raise ValueError("no common valid exposures")
    full = np.ones((EPSF_SIZE, EPSF_SIZE), dtype=bool)
    ab = cross_responses(a[both], b[both], full)
    ba = cross_responses(b[both], a[both], full)
    medians = (float(np.median(ab)), float(np.median(ba)))
    passed = all(MIN_CROSS_RESPONSE <= m <= MAX_CROSS_RESPONSE for m in medians)
    return passed, medians, int(both.sum())


def remote_crops(
    field: Sequence[int], candidates: Iterable[Sequence[int]], width: int, count: int = 2
) -> tuple[tuple[int, int], ...]:
    """Choose count mutually disjoint crops nearest a field, each separated from it and each other by the gap.

    Origins are integer lower-left (column, row) pixels of equal squares. Order by Chebyshev
    distance, then Manhattan distance, then column and row, before any flux is read.
    """
    if type(width) is not int or width <= 0 or type(count) is not int or count <= 0:
        raise ValueError("invalid crop geometry")
    raw_origin = tuple(field)
    raw_points = [tuple(c) for c in candidates]
    if len(raw_origin) != 2 or any(type(v) is not int for v in raw_origin):
        raise ValueError("invalid field origin")
    if len(set(raw_points)) != len(raw_points) or any(
        len(p) != 2 or any(type(v) is not int for v in p) for p in raw_points
    ):
        raise ValueError("invalid candidate origins")
    origin = (raw_origin[0], raw_origin[1])
    points = [(p[0], p[1]) for p in raw_points]
    reach = width + REMOTE_GAP_PX

    def apart(p: tuple[int, int], r: tuple[int, int]) -> bool:
        return max(abs(p[0] - r[0]), abs(p[1] - r[1])) >= reach

    def key(p: tuple[int, int]) -> tuple[int, int, int, int]:
        dx, dy = abs(p[0] - origin[0]), abs(p[1] - origin[1])
        return max(dx, dy), dx + dy, p[0], p[1]

    chosen: list[tuple[int, int]] = []
    for p in sorted(points, key=key):
        if apart(p, origin) and all(apart(p, c) for c in chosen):
            chosen.append(p)
            if len(chosen) == count:
                return tuple(chosen)
    raise ValueError("insufficient remote crops")


def inject_remote_template(images, mask, track, offset_px, flux, grids, *, normal=None):
    """Add flux times the remote-crop ePSF kernel along an offset track in a fresh copy before binning.

    The kernel comes from a crop disjoint from the field, so its shape stays independent of the
    field fit under test. Detector masks and saturation apply again to the injected images downstream.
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
    rounded = np.rint(shifted)
    n, height, width = arr.shape

    def rejected(reason):
        return InjectionResult(False, (reason,), None, None, (), float(offset_px), float(flux), shifted)

    if (rounded < INJECTION_PATCH_HALF).any() or (rounded >= np.array([width, height]) - INJECTION_PATCH_HALF).any():
        return rejected("clipped_placement")
    kernels, valid = epsf_patches(grids, shifted - rounded)
    if len(kernels) != n or not valid.all():
        return rejected("missing_template")
    injected = arr.copy()
    x, y = rounded.astype(int).T
    offsets = np.arange(-INJECTION_PATCH_HALF, INJECTION_PATCH_HALF + 1)
    where = (np.arange(n)[:, None, None], y[:, None, None] + offsets[None, :, None], x[:, None, None] + offsets)
    if not np.isfinite(injected[where]).all():
        return rejected("nonfinite_placement")
    injected[where] += float(flux) * kernels
    return InjectionResult(True, (), injected, kernels, (), float(offset_px), float(flux), shifted)
