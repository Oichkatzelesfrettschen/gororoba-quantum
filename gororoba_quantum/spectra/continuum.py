"""Continuum layer: a running median of the good pixels and its standard error."""

from __future__ import annotations

import numpy as np

from spectra.record import Record

WINDOW = 301  # pixels, 0.03 dex
MEDIAN_ERROR = 1.2533  # standard error of a Gaussian median over that of the mean


def continuum(record: Record, window: int = WINDOW) -> tuple[np.ndarray, np.ndarray]:
    """Continuum and its error per pixel; NaN where the window holds under a tenth of good pixels."""
    if window % 2 == 0:
        raise ValueError("the window needs an odd number of pixels")
    weight = record.weight
    good = weight > 0
    half = window // 2

    def windows(values: np.ndarray) -> np.ndarray:
        return np.lib.stride_tricks.sliding_window_view(np.pad(values, half, constant_values=np.nan), 2 * half + 1)

    level, error = np.full(len(good), np.nan), np.full(len(good), np.nan)
    count = np.sum(np.isfinite(windows(np.where(good, 0.0, np.nan))), axis=1)
    usable = count > 0.1 * window
    if usable.any():
        level[usable] = np.nanmedian(windows(np.where(good, record.flux, np.nan))[usable], axis=1)
        # The spread of a median follows the density of the noise at its center, the sum of 1 / sigma over the pixels.
        density = np.nansum(windows(np.where(good, np.sqrt(weight), np.nan))[usable], axis=1)
        error[usable] = MEDIAN_ERROR * np.sqrt(count[usable]) / density
    return level, error
