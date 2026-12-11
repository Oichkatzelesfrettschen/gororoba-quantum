"""Vendored from tglc 0.8.1, file tglc/pixel_quality.py.

Source: sdist sha256 9879602a0fe017b4f3b562d63d31c9b99a2466c963ab7ddfe83295f5ad2b9c41.
tglc is MIT licensed, Copyright (c) 2022 Te Han; the license text is LICENSE-tglc in this directory.
Functions: build_pixel_mask.
Edits and line ranges: docs/evidence/tess-tglc-star-model/README.md.
"""

import numpy as np
from scipy.ndimage import binary_dilation


def build_pixel_mask(flux, base_mask=None, saturation_limit=80000.0, saturation_dilation=1):
    """Return pixels unsuitable for a linear PSF fit.

    ``saturation_limit`` is a rate in e-/s, independent of FFI integration time.
    The default is a conservative 80% of approximately 200,000 electrons per
    two-second detector integration; it is configurable pending detector-specific
    validation. ``None`` disables saturation detection. Saturated pixels and
    their immediate neighbors are excluded; this is not a claim that photometry
    of saturated targets is recovered. Extended bleed trails may need a supplied
    ``base_mask``. Missing and zero-valued pixels are always excluded.
    """
    flux = np.asarray(flux)
    if flux.ndim != 2:
        raise ValueError("flux must be a two-dimensional image")
    mask = ~np.isfinite(flux) | (flux == 0)
    if base_mask is not None:
        base_mask = np.asarray(base_mask, dtype=bool)
        if base_mask.shape != flux.shape:
            raise ValueError("base_mask must have the same shape as flux")
        mask |= base_mask
    if int(saturation_dilation) != saturation_dilation or saturation_dilation < 0:
        raise ValueError("saturation_dilation must be a nonnegative integer")
    if saturation_limit is not None:
        if not np.isfinite(saturation_limit) or saturation_limit <= 0:
            raise ValueError("saturation_limit must be positive and finite, or None")
        # NumPy 1 demoted a float scalar to the dtype of a floating array when the value fits that dtype, so a typed
        # np.float64 limit compared in float32 against float32 flux; a value beyond the dtype's finite range stayed
        # float64. NEP 50 keeps the float64 limit always, which moves the threshold for a fitting value. A limit beyond
        # the float64 range (a longdouble) keeps its own dtype, as NumPy 1 promotion did, since the cast would overflow.
        limit = saturation_limit
        if np.issubdtype(flux.dtype, np.floating):
            if saturation_limit <= float(np.finfo(flux.dtype).max):
                limit = flux.dtype.type(saturation_limit)
            elif saturation_limit <= float(np.finfo(np.float64).max):
                limit = np.float64(saturation_limit)
        saturated = np.isfinite(flux) & (flux >= limit)
        if saturation_dilation:
            saturated = binary_dilation(saturated, iterations=int(saturation_dilation))
        mask |= saturated
    return mask
