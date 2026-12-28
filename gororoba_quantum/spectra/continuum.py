"""Continuum layer: a running weighted-pixel median and its standard error."""

from __future__ import annotations

import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d

from spectra.record import Record

WINDOW = 301  # pixels, 0.03 dex
MEDIAN_ERROR = 1.2533  # standard error of a Gaussian median over that of the mean


def continuum(record: Record, window: int = WINDOW) -> tuple[np.ndarray, np.ndarray]:
    """Continuum and its error per pixel; NaN where the window holds under a tenth of good pixels."""
    weight = record.weight
    good = weight > 0
    if good.sum() < window // 2:
        nan = np.full(len(good), np.nan)
        return nan, nan
    wave = record.wavelength
    filled = np.interp(wave, wave[good], record.flux[good])
    level = median_filter(filled, size=window, mode="reflect")
    fraction = uniform_filter1d(good.astype(float), window, mode="reflect")
    # The spread of a median follows the density of the noise at its center, the mean of 1 / sigma over the pixels.
    density = uniform_filter1d(np.where(good, np.sqrt(weight), 0.0), window, mode="reflect")
    usable = (fraction > 0.1) & (density > 0)
    safe = np.where(usable, fraction, 1.0)
    error = MEDIAN_ERROR * safe / np.where(usable, density, 1.0) / np.sqrt(safe * window)
    return np.where(usable, level, np.nan), np.where(usable, error, np.nan)
