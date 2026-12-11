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
        # NumPy 1 compared a scalar limit with a floating array in promote_types(array dtype, min_scalar_type(limit)): a
        # float64 or int64 scalar that fits a narrower type compared in the array's dtype, and a scalar beyond it (an
        # integer above 2**24 against float32, a float above the finite range, a longdouble) compared in the wider
        # dtype. NEP 50 gives every typed scalar its own dtype, which moves the threshold of a fitting value.
        limit = saturation_limit
        if np.issubdtype(flux.dtype, np.floating):
            limit_dtype = np.min_scalar_type(saturation_limit)
            if limit_dtype.kind not in "uif":
                limit_dtype = np.dtype(np.float64)
            compare_dtype = np.promote_types(flux.dtype, limit_dtype)
            flux = flux.astype(compare_dtype, copy=False)
            limit = compare_dtype.type(saturation_limit)
        saturated = np.isfinite(flux) & (flux >= limit)
        if saturation_dilation:
            saturated = binary_dilation(saturated, iterations=int(saturation_dilation))
        mask |= saturated
    return mask
