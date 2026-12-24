"""Shared detector geometry, catalog identifier, ePSF sampling, and temporal-window primitives.

This module provides the single home for physical detector constants, deterministic Gaia DR3
identifier validation and SHA-256 parity splitting, oversampled ePSF bilinear patch evaluation,
and local temporal-window exclusion-tube background slices shared across the TESS moving-object
photometry and blind-search modules.
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence

import numpy as np
from scipy.ndimage import map_coordinates

# One-based raw TESS full-frame detector coordinates bounding active science pixels.
SCIENCE_COLUMNS: tuple[int, int] = (45, 2092)
SCIENCE_ROWS: tuple[int, int] = (1, 2048)

# Calibrated TESS full-frame saturation threshold (electrons per second) and column-bleed dilation.
SATURATION_LIMIT_E_S: float = 80000.0
BLEED_DILATION_HALF_ROWS: int = 7
BLEED_DILATION_ROWS: int = 2 * BLEED_DILATION_HALF_ROWS + 1

# Asymptotic normal consistency factor 1 / Phi^-1(3/4) for median absolute deviation.
MAD_TO_SIGMA: float = 1.4826

# Standard moving-source photometry aperture and 2x-oversampled TGLC ePSF grid dimensions.
APERTURE_SIZE: int = 11
APERTURE_HALF: int = APERTURE_SIZE // 2
MIN_APERTURE_PIXELS: int = 60
MIN_CENTERED_ENERGY_FRACTION: float = 0.5
EPSF_OVERSAMPLE_FACTOR: int = 2
EPSF_GRID_SIZE: int = APERTURE_SIZE * EPSF_OVERSAMPLE_FACTOR + 1

_APERTURE_YY, _APERTURE_XX = np.indices((APERTURE_SIZE, APERTURE_SIZE))


def on_science_pixels(left: int, bottom: int, size: int) -> bool:
    """Return True when the one-based square [left, left + size - 1] x [bottom, bottom + size - 1] lies on science."""
    c_min, c_max = SCIENCE_COLUMNS
    r_min, r_max = SCIENCE_ROWS
    return size > 0 and c_min <= left and left + size - 1 <= c_max and r_min <= bottom and bottom + size - 1 <= r_max


def validate_gaia_identifiers(identifiers: Sequence[str]) -> tuple[str, ...]:
    """Validate unique positive ASCII decimal Gaia source designations and return them as a tuple."""
    ids = tuple(identifiers)
    if len(set(ids)) != len(ids) or any(
        not isinstance(s, str) or not s.isascii() or not s.isdecimal() or s.startswith("0") for s in ids
    ):
        raise ValueError("invalid source identifiers")
    return ids


def sha256_is_odd(identifier: str) -> bool:
    """Return True when the least significant bit of SHA-256 over an ASCII Gaia designation equals 1."""
    return bool(hashlib.sha256(identifier.encode("ascii")).digest()[-1] % 2)


def sample_epsf_patch(kernel_grid: np.ndarray, u: float, v: float, col: int, row: int) -> np.ndarray:
    """Evaluate a 23x23 2x-oversampled ePSF grid on the 11x11 aperture centered at (col, row) for subpixel (u, v)."""
    center = EPSF_GRID_SIZE // 2
    coords = [
        center + EPSF_OVERSAMPLE_FACTOR * (_APERTURE_YY + row - APERTURE_HALF - v),
        center + EPSF_OVERSAMPLE_FACTOR * (_APERTURE_XX + col - APERTURE_HALF - u),
    ]
    return np.asarray(map_coordinates(kernel_grid, coords, order=1))


def temporal_window(
    times: np.ndarray, index: int, *, t_min_days: float = 1.5, t_max_days: float = 3.0
) -> tuple[np.ndarray, np.ndarray]:
    """Return the mask of frames whose time offset from `times[index]` lies in `[t_min_days, t_max_days]` in absolute
    value, and the mask of those frames strictly earlier than `times[index]`."""
    dtimes = times - times[index]
    use = (np.abs(dtimes) >= t_min_days) & (np.abs(dtimes) <= t_max_days)
    return use, dtimes[use] < 0


def temporal_exclusion_slice(
    cube: np.ndarray,
    times: np.ndarray,
    index: int,
    path: np.ndarray,
    col: int,
    row: int,
    *,
    t_min_days: float = 1.5,
    t_max_days: float = 3.0,
    exclusion_radius_px: float = 3.0,
    dtype: np.dtype | type | None = None,
    blank_unplaced: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Extract the 11x11 target frame patch and exclusion-blanked temporal-window samples around `index`.

    Returns `(data_patch, window_samples, left_mask)`, where `window_samples` holds a fresh copy of the
    temporal window frames `[t_min_days, t_max_days]` away from `times[index]` with every pixel inside
    `exclusion_radius_px` (inclusive, compared as a square) of `path` set to `NaN`, and `left_mask` marks
    window frames strictly earlier than `times[index]`. Both patches keep the cube's dtype unless `dtype`
    names one, so float32 cubes reduce in float32. The window bounds and radius pass through unchecked: an
    empty window is the caller's "no background" case. With `blank_unplaced`, a frame whose path position is NaN
    is blanked whole, since no pixel of it can be shown to lie outside the exclusion disk; an infinite position lies
    outside every disk and keeps its frame.
    """
    use, left = temporal_window(times, index, t_min_days=t_min_days, t_max_days=t_max_days)

    r0, r1 = row - APERTURE_HALF, row + APERTURE_HALF + 1
    c0, c1 = col - APERTURE_HALF, col + APERTURE_HALF + 1
    around = np.array(cube[use, r0:r1, c0:c1], dtype=dtype, copy=True)
    if around.shape[0] > 0:
        positions = path[use]
        r2 = exclusion_radius_px * exclusion_radius_px
        blank = (
            (_APERTURE_XX + c0 - positions[:, 0, None, None]) ** 2
            + (_APERTURE_YY + r0 - positions[:, 1, None, None]) ** 2
        ) <= r2
        if blank_unplaced:
            blank |= np.isnan(positions).any(axis=1)[:, None, None]
        around[blank] = np.nan

    data = np.asarray(cube[index, r0:r1, c0:c1], dtype=dtype)
    return data, around, left
