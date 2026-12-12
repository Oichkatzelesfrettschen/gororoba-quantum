"""Vendored from tglc 0.8.1, file tglc/pixel_quality.py.

Source: sdist sha256 9879602a0fe017b4f3b562d63d31c9b99a2466c963ab7ddfe83295f5ad2b9c41.
tglc is MIT licensed, Copyright (c) 2022 Te Han; the license text is LICENSE-tglc in this directory.
Functions: build_pixel_mask.
Edits and line ranges: docs/evidence/tess-tglc-star-model/README.md.
"""

import numpy as np
from scipy.ndimage import binary_dilation


def _kind_category(dtype):
    return {"b": 0, "i": 1, "u": 1, "f": 2, "c": 2}.get(dtype.kind, 3)


def saturation_compare_dtype(flux_dtype, limit):
    """Return the dtype in which NumPy 1 compared a flux array with the scalar ``limit``.

    NumPy 1 promoted one array with one scalar by value when the scalar's kind category (boolean, integer, inexact,
    where float and complex share one category) did not exceed the array's: the scalar then counted as
    ``np.min_scalar_type(limit)``. A scalar of a higher category kept its own dtype. NumPy 2 gives every typed scalar
    its dtype, which moves the comparison of a limit that fits a narrower type.
    """
    flux_dtype = np.dtype(flux_dtype)
    limit_dtype = np.asarray(limit).dtype
    if _kind_category(limit_dtype) > _kind_category(flux_dtype):
        return np.promote_types(flux_dtype, limit_dtype)
    narrow = np.min_scalar_type(limit)
    if narrow.kind == "u" and flux_dtype.kind in "ifc" and limit < 2 ** (8 * narrow.itemsize - 1):
        # An unsigned minimal type whose value also fits the signed type of its width promoted as that signed type.
        narrow = np.dtype(f"i{narrow.itemsize}")
    return np.promote_types(flux_dtype, narrow)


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
        limit = saturation_limit
        # NumPy 1 and NumPy 2 both compare an integer flux with an integer limit exactly, including int64 against a
        # uint64 limit above 2**63 - 1 where the promoted dtype is float64.
        if not (flux.dtype.kind in "iu" and np.asarray(limit).dtype.kind in "iu"):
            compare_dtype = saturation_compare_dtype(flux.dtype, saturation_limit)
            flux = flux.astype(compare_dtype, copy=False)
            limit = compare_dtype.type(saturation_limit)
        saturated = np.isfinite(flux) & (flux >= limit)
        if saturation_dilation:
            saturated = binary_dilation(saturated, iterations=int(saturation_dilation))
        mask |= saturated
    return mask
