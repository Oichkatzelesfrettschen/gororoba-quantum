"""Per-frame ePSF fit over a cube, model subtraction and the median ePSF grid.

Original code of this repository: the frame loop and subtraction of a pilot that calls the vendored tglc routines.
"""

from functools import partial
from types import SimpleNamespace

import numpy as np

import parallel

from .effective_psf import fit_psf


def _fit_frame(A, mask, over_size, power, saturation_limit, saturation_dilation, extra_pixel_mask, item):
    frame, bad = item
    source = SimpleNamespace(flux=frame[None], mask=mask, pixel_mask=bad)
    return fit_psf(
        A,
        source,
        over_size,
        power=power,
        time=0,
        saturation_limit=saturation_limit,
        saturation_dilation=saturation_dilation,
        extra_pixel_mask=extra_pixel_mask,
    )


def fit_cube(
    A,
    source,
    over_size,
    power=1.4,
    saturation_limit=80000.0,
    saturation_dilation=1,
    extra_pixel_mask=None,
    *,
    reject_flagged=False,
):
    """Fit one image per item. Failed and optionally quality-rejected cadences retain NaN rows."""
    count = len(source.flux)
    if reject_flagged and np.shape(source.quality) != (count,):
        raise ValueError("quality must hold one value per frame")
    accepted = np.flatnonzero(np.asarray(source.quality) == 0) if reject_flagged else np.arange(count)
    bad = getattr(source, "pixel_mask", None)
    if bad is not None:
        bad = np.asarray(bad, dtype=bool)
        if bad.shape not in (source.flux.shape, source.flux.shape[1:]):
            raise ValueError("source.pixel_mask must match an image or the flux cube")
    items = [(source.flux[j], bad[j] if bad is not None and bad.ndim == 3 else bad) for j in accepted]
    function = partial(
        _fit_frame, A, source.mask, over_size, power, saturation_limit, saturation_dilation, extra_pixel_mask
    )
    fits = parallel.ordered_map(function, items, min_items=8)
    if not reject_flagged:
        return np.array(fits).reshape(count, A.shape[1])
    result = np.full((count, A.shape[1]), np.nan)
    if len(accepted):
        result[accepted] = fits
    return result


def _subtract_frame(image_matrix, size, item):
    frame, e_psf = item
    return (frame - (image_matrix @ e_psf).reshape(size, size)).astype(np.float32)


def frame_subtractor(A, size):
    """Picklable per-frame function of one (image, ePSF row) item; it carries only the image rows of A."""
    return partial(_subtract_frame, A[: size * size], size)


def subtract_star_model(cube, A, e_psf, size):
    """Cube minus the fitted star model; frames with a non-finite ePSF row stay NaN. Returns (cube, failed)."""
    sub = np.full(cube.shape, np.nan, np.float32)
    fail = ~np.isfinite(e_psf).all(1)
    fitted = np.flatnonzero(~fail)
    items = [(cube[j], e_psf[j]) for j in fitted]
    for j, frame in zip(fitted, parallel.ordered_map(frame_subtractor(A, size), items), strict=True):
        sub[j] = frame
    return sub, fail


def median_epsf_grid(e_psf, over_size, usable):
    """Median over usable, finite frames of the over_size x over_size ePSF samples."""
    ok = np.isfinite(e_psf).all(1) & usable
    if not ok.any():
        return np.full((over_size, over_size), np.nan)
    return np.nanmedian(e_psf[ok, : over_size**2], axis=0).reshape(over_size, over_size)
