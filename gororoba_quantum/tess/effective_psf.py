"""Vendored from tglc 0.8.1, file tglc/effective_psf.py.

Source: sdist sha256 9879602a0fe017b4f3b562d63d31c9b99a2466c963ab7ddfe83295f5ad2b9c41.
tglc is MIT licensed, Copyright (c) 2022 Te Han; the license text is LICENSE-tglc in this directory.
Functions: _source_pixel_mask, _fit_linear_model, _psf_axis_samples, _target_psf_model, bilinear, get_psf, fit_psf.
Edits and line ranges: docs/evidence/tess-tglc-star-model/README.md.
"""

import numpy as np
from scipy.linalg import lstsq

from .pixel_quality import build_pixel_mask


def _source_pixel_mask(source, time, saturation_limit, saturation_dilation, extra_pixel_mask=None):
    base = np.ma.getmaskarray(source.mask)
    if base.shape != source.flux[time].shape:
        base = np.zeros(source.flux[time].shape, dtype=bool)
    supplied = getattr(source, "pixel_mask", None)
    if supplied is not None:
        supplied = np.asarray(supplied, dtype=bool)
        if supplied.shape == source.flux.shape:
            supplied = supplied[time]
        if supplied.shape != base.shape:
            raise ValueError("source.pixel_mask must match an image or the flux cube")
        base = base | supplied
    if extra_pixel_mask is not None:
        extra = np.asarray(extra_pixel_mask, dtype=bool)
        if extra.shape != base.shape:
            raise ValueError("extra_pixel_mask must match the image shape")
        base = base | extra
    return build_pixel_mask(source.flux[time], base, saturation_limit, saturation_dilation)


def _fit_linear_model(matrix, values):
    """Solve finite, full-rank systems without squaring their condition number.

    gelsy returns the rank k of the largest leading block R11 of its pivoted QR factor whose incremental condition
    estimate (LAPACK xLAIC1) satisfies SMAXPR * RCOND <= SMINPR. The cutoff is max(m, n) eps of the precision SciPy
    solves in, for the m finite rows of an m x n system, the default rcond of numpy.linalg.lstsq: an exactly
    dependent system leaves the estimate at most 0.38 of it under the five x86 OpenBLAS kernels measured, while the
    default cond = eps of scipy.linalg.lstsq lies within that roundoff and the verdict follows the kernel.
    scipy.linalg.lstsq solves in the common type of the matrix and the values (_ensure_dtype_cdsz): single precision
    when its real components have at most 32 bits (float16, float32, complex64), double precision otherwise and for
    integers.
    """
    matrix, values = np.asarray(matrix), np.asarray(values)
    common = np.result_type(matrix, values)
    solved_in_single = np.issubdtype(common, np.inexact) and np.finfo(common).bits <= 32
    failed = np.full(matrix.shape[1], np.nan)
    valid = np.isfinite(values) & np.isfinite(matrix).all(axis=1)
    rows = np.count_nonzero(valid)
    if rows < matrix.shape[1]:
        return failed
    cutoff = max(rows, matrix.shape[1]) * float(np.finfo(np.float32 if solved_in_single else np.float64).eps)
    try:
        fit, _, rank, _ = lstsq(matrix[valid], values[valid], cond=cutoff, lapack_driver="gelsy", check_finite=False)
    except (ValueError, np.linalg.LinAlgError):
        return failed
    return fit if rank == matrix.shape[1] and np.isfinite(fit).all() else failed


def _psf_axis_samples(pixels, position, factor, over_size):
    """Sample the centered ePSF at detector-pixel minus actual star position."""
    coordinates = (pixels - position) * factor + over_size // 2
    nodes = np.floor(coordinates).astype(int)
    # At the last grid node use the interval to its left with weight one.
    # All detector pixels have the same subpixel phase, so shift the entire
    # sequence together and retain the historical four-weights star_info API.
    if len(nodes) and np.max(nodes) == over_size - 1:
        nodes -= 1
    fraction = coordinates[0] - nodes[0] if len(nodes) else 0.0
    if len(nodes) and (np.min(nodes) < 0 or np.max(nodes) >= over_size - 1):
        raise ValueError("Detector samples fall outside the supported PSF grid")
    return nodes, fraction


def _target_psf_model(source, star_num, e_psf, factor, psf_size):
    """Evaluate a target over its full support, including pixels outside the cutout."""
    over_size = psf_size * factor + 1
    x = float(source.gaia[f"sector_{source.sector}_x"][star_num])
    y = float(source.gaia[f"sector_{source.sector}_y"][star_num])
    offsets = np.arange(psf_size) - psf_size // 2
    ix, dx = _psf_axis_samples(offsets + round(x), x, factor, over_size)
    iy, dy = _psf_axis_samples(offsets + round(y), y, factor, over_size)
    nodes = (ix[None, :] + over_size * iy[:, None]).flatten()
    indices = np.stack((nodes, nodes + 1, nodes + over_size, nodes + over_size + 1), axis=1)
    weights = bilinear(dx, dy) * source.gaia["tess_flux_ratio"][star_num]
    return (e_psf[:, indices] @ weights).reshape(len(e_psf), psf_size, psf_size)


def bilinear(x, y, repeat=1):
    """
    A bilinear formula
    np.array([1 - x - y + x * y, x - x * y, y - x * y, x * y] * repeat)
    b, d = array[1]
    a, c = array[0]
    :param x: x
    :param y: y
    :param repeat: side length of epsf
    :return: bilinear interpolation
    """
    return np.array([1 - x - y + x * y, x - x * y, y - x * y, x * y] * repeat)


def get_psf(source, factor=2, psf_size=11, edge_compression=1e-4):
    """
    Generate matrix for PSF fitting
    :param source: tglc.ffi_cut.Source or tglc.ffi_cut.Source_cut, required
    Source or Source_cut object
    :param factor: int, optional
    effective PSF oversampling factor
    :param psf_size: int, optional
    effective PSF side length
    :param edge_compression: float, optional
    parameter for edge compression
    :return: A, star_info, over_size, x_round, y_round
    A: 2d matrix for least_square
    star_info: star parameters
    over_size: size of oversampled grid of ePSF
    x_round: star horizontal pixel coordinates rounded
    y_round: star vertical pixel coordinates rounded
    """
    # even only
    if factor <= 0 or int(factor) != factor or factor % 2 != 0:
        raise ValueError("Factor must be a positive even integer.")
    if psf_size <= 0 or int(psf_size) != psf_size or psf_size % 2 != 1:
        raise ValueError("psf_size must be a positive odd integer.")
    psf_size = psf_size
    half_size = int((psf_size - 1) / 2)
    over_size = psf_size * factor + 1
    size = source.size  # TODO: must be even?
    flux_ratio = np.array(source.gaia["tess_flux_ratio"])
    # flux_ratio = 0.9998 * flux_ratio + 0.0002
    # x_shift = np.array(source.gaia[f'sector_{source.sector}_x'])
    # y_shift = np.array(source.gaia[f'sector_{source.sector}_y'])

    x_shift = np.array(source.gaia[f"sector_{source.sector}_x"])
    y_shift = np.array(source.gaia[f"sector_{source.sector}_y"])

    # x_shift = (x_ - c[0]) * np.cos(c[2]) - (y_ - c[1]) * np.sin(c[2])
    # y_shift = (x_ - c[0]) * np.sin(c[2]) + (y_ - c[1]) * np.cos(c[2])

    x_round = np.round(x_shift).astype(int)
    y_round = np.round(y_shift).astype(int)

    left = np.clip(x_round - half_size, 0, size)
    right = np.clip(x_round + half_size + 1, 0, size)
    down = np.clip(y_round - half_size, 0, size)
    up = np.clip(y_round + half_size + 1, 0, size)

    x_p = np.arange(size)
    y_p = np.arange(size)
    coord = np.arange(size**2).reshape(size, size)
    xx, yy = np.meshgrid((np.arange(size) - (size - 1) / 2), (np.arange(size) - (size - 1) / 2))

    bg_dof = 3
    A = np.zeros((size**2, over_size**2 + bg_dof))
    A[:, -1] = np.ones(size**2)
    A[:, -2] = yy.flatten()
    A[:, -3] = xx.flatten()
    star_info = []
    for i in range(len(source.gaia)):
        #     if i == 8:
        #         continue
        x_psf, x_residual = _psf_axis_samples(x_p[left[i] : right[i]], x_shift[i], factor, over_size)
        y_psf, y_residual = _psf_axis_samples(y_p[down[i] : up[i]], y_shift[i], factor, over_size)
        x_psf, y_psf = np.meshgrid(x_psf, y_psf)  # super slow here
        a = np.array(x_psf + y_psf * over_size, dtype=np.int64).flatten()
        index = coord[down[i] : up[i], left[i] : right[i]]
        A[np.repeat(index, 4), np.array([a, a + 1, a + over_size, a + over_size + 1]).flatten(order="F")] += flux_ratio[
            i
        ] * bilinear(x_residual, y_residual, repeat=len(a))
        # star_info.append(
        #     (np.repeat(index, 4), np.array([a, a + 1, a + over_size, a + over_size + 1]).flatten(order='F'),
        #      flux_ratio[i] * bilinear(x_residual[i], y_residual[i], repeat=len(a))))
        star_info.append((index, a, flux_ratio[i] * bilinear(x_residual, y_residual)))
    coord_ = np.arange(over_size) - over_size // 2
    x_coord, y_coord = np.meshgrid(coord_, coord_)
    variance = psf_size
    dist = (1 - np.exp(-0.5 * (x_coord**4 + y_coord**4) / variance**4)) * edge_compression  # 1e-3
    A_mod = np.diag(dist.flatten())
    A_mod = np.concatenate((A_mod, (np.zeros((over_size**2, bg_dof)))), axis=-1)
    A = np.append(A, A_mod, axis=0)
    return A, star_info, over_size, x_round, y_round


def _low_flux_threshold(flux, usable):
    # NumPy 1 evaluated 0.8 * np.median(float32) in float64 and compared after demoting the threshold to the flux
    # dtype; NumPy 2 rounds 0.8 to float32 first, which moves the threshold by one float32 step for some medians.
    # An integer flux array compared against the float64 threshold in both NumPy generations.
    threshold = np.float64(0.8) * np.median(flux[usable])
    return flux.dtype.type(threshold) if np.issubdtype(flux.dtype, np.floating) else threshold


def fit_psf(
    A, source, over_size, power=0.8, time=0, saturation_limit=80000.0, saturation_dilation=1, extra_pixel_mask=None
):
    """
    Fit the ePSF with weighted, rank-revealing least squares.

    Saturation thresholds are in e-/s. Persistent masks, per-cadence saturation,
    nonfinite pixels, and zero-weight pixels are excluded. An underdetermined or
    numerically failed fit returns NaN parameters rather than plausible values.
    :param A: np.ndarray, required
    2d matrix for least_square
    :param source: tglc.ffi_cut.Source or tglc.ffi_cut.Source_cut, required
    Source or Source_cut object
    :param over_size: int, required
    size of oversampled grid of ePSF
    :param power: float, optional
    power for weighting bright stars' contribution to the fit. 1 means same contribution from all stars,
    <1 means emphasizing dimmer stars
    :param time: int, required
    time index of this ePSF fit
    :param saturation_limit: float or None, optional
    Pixel saturation threshold in e-/s; None disables the brightness threshold.
    :param saturation_dilation: int, optional
    Number of adjacent-pixel dilation iterations around saturated pixels.
    :param extra_pixel_mask: array, optional
    Additional two-dimensional mask, with True indicating excluded pixels.
    :return: fit result
    """
    saturated_index = _source_pixel_mask(
        source, time, saturation_limit, saturation_dilation, extra_pixel_mask
    ).flatten()
    flux = source.flux[time].flatten()
    usable = ~saturated_index
    if not np.any(usable):
        return np.full(A.shape[1], np.nan)
    saturated_index |= flux < _low_flux_threshold(flux, usable)

    b = np.delete(flux, saturated_index)
    # A typed np.float64 power promotes float32 flux under NEP 50; NumPy 1 raised it in the flux dtype.
    if np.issubdtype(flux.dtype, np.floating):
        power = flux.dtype.type(power)
    scaler = np.abs(np.delete(flux, saturated_index)) ** power
    b = np.append(b, np.zeros(over_size**2))
    scaler = np.append(scaler, np.ones(over_size**2))

    # fit = np.linalg.lstsq(A / scaler[:, np.newaxis], b / scaler, rcond=None)[0]
    a = np.delete(A, np.where(saturated_index), 0) / scaler[:, np.newaxis]
    b = b / scaler
    return _fit_linear_model(a, b)
