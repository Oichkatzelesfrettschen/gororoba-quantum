"""Per-frame ePSF fit over a cube, model subtraction and the median ePSF grid.

Original code of this repository: the frame loop and subtraction of a pilot that calls the vendored tglc routines.
"""

from functools import partial

import numpy as np

import parallel

from .effective_psf import fit_psf


def _fit_frame(A, source, over_size, power, saturation_limit, saturation_dilation, frame):
    return fit_psf(
        A,
        source,
        over_size,
        power=power,
        time=frame,
        saturation_limit=saturation_limit,
        saturation_dilation=saturation_dilation,
    )


def fit_cube(A, source, over_size, power=1.4, saturation_limit=80000.0, saturation_dilation=1):
    """ePSF parameters of every frame, shape (frames, A.shape[1]); a failed frame is a row of NaN."""
    function = partial(_fit_frame, A, source, over_size, power, saturation_limit, saturation_dilation)
    return np.array(parallel.ordered_map(function, list(range(len(source.flux))), min_items=8))


def subtract_star_model(cube, A, e_psf, size):
    """Cube minus the fitted star model; frames with a non-finite ePSF row stay NaN. Returns (cube, failed)."""
    sub = np.full(cube.shape, np.nan, np.float32)
    fail = ~np.isfinite(e_psf).all(1)
    for j in range(len(cube)):
        if not fail[j]:
            sub[j] = cube[j] - (A[: size * size] @ e_psf[j]).reshape(size, size)
    return sub, fail


def median_epsf_grid(e_psf, over_size, usable):
    """Median over usable, finite frames of the over_size x over_size ePSF samples."""
    ok = np.isfinite(e_psf).all(1) & usable
    return np.nanmedian(e_psf[ok, : over_size**2], axis=0).reshape(over_size, over_size)
