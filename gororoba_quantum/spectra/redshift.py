"""Redshift layer: chi-square of template plus polynomial at every integer log-wavelength lag.

For a lag, only the pixels the shifted template covers enter, and the improvement is the drop in
chi-square from a polynomial alone to polynomial plus a non-negative multiple of the template on
those pixels. Every inner product is a cross-correlation, so one FFT per product serves all lags, and a
scan transforms each distinct input once.
specutils.analysis.template_correlate has neither inverse-variance nuisance terms nor a chi-square,
so this scan is written here.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy.fft import irfft, next_fast_len, rfft
from scipy.signal import correlation_lags

from spectra.record import C_KMS, LOG_STEP, Record

DEGREE = 3
MIN_COVERAGE = 0.5
MIN_PIXELS = 100  # fewer good pixels in one stretch leave the polynomial undetermined
Z_RANGE = {"STAR": (-0.004, 0.004), "GALAXY": (-0.01, 1.2), "QSO": (0.03, 5.0)}


@dataclass(frozen=True)
class Template:
    name: str
    kind: str
    loglam: np.ndarray
    flux: np.ndarray


@dataclass(frozen=True)
class Fit:
    template: str
    kind: str
    delta: float  # chi-square improvement over the polynomial
    z: float
    z_error: float

    @property
    def velocity(self) -> float:
        """c z in km/s, positive for recession."""
        return C_KMS * self.z


def template_kind(index: int) -> str:
    """Class of SDSS DR2 template spDR2-NNN."""
    return "STAR" if index <= 22 else "GALAXY" if index <= 28 else "QSO"


def load_templates(directory: Path) -> list[Template]:
    templates = []
    for index in range(33):
        with fits.open(directory / f"spDR2-{index:03d}.fit") as hdus:
            header, flux = hdus[0].header, np.asarray(hdus[0].data[0], dtype=float)
        loglam = header["COEFF0"] + header["COEFF1"] * np.arange(len(flux))
        templates.append(Template(f"spDR2-{index:03d}", template_kind(index), loglam, flux))
    return templates


def scan(record: Record, template: Template) -> tuple[np.ndarray, np.ndarray]:
    """Lags in pixels of rest-to-observed shift, and the chi-square improvement at each."""
    weight = record.weight
    flux = np.where(weight > 0, record.flux, 0.0)
    loglam = np.log10(record.wavelength)
    start = loglam[0]
    first = int(np.ceil((template.loglam[0] - start) / LOG_STEP))
    last = int(np.floor((template.loglam[-1] - start) / LOG_STEP))
    if last < first:
        raise ValueError(f"template {template.name} covers no grid point")
    grid = start + LOG_STEP * np.arange(first, last + 1)
    model = np.interp(grid, template.loglam, np.nan_to_num(template.flux))
    covered = (model != 0.0).astype(float)
    scale = np.sqrt(np.mean(model**2)) or 1.0
    model = model / scale

    low, high = Z_RANGE[template.kind]
    lags = correlation_lags(len(flux), len(model)) - first
    keep = (lags >= np.floor(np.log10(1 + low) / LOG_STEP)) & (lags <= np.ceil(np.log10(1 + high) / LOG_STEP))

    # One transform for each distinct input. Rows are transformed one at a time, since a stacked transform of the same
    # rows differs in the last bits at some lengths.
    count = len(flux) + len(model) - 1
    length = next_fast_len(count, real=True)

    def cross(data: np.ndarray, shape: np.ndarray) -> np.ndarray:
        return np.asarray(irfft(data * shape, length)[:count][keep])

    footprint, linear, square = (rfft(s[::-1], length) for s in (covered, model * covered, model**2 * covered))
    x = np.linspace(-1.0, 1.0, len(flux))
    basis = np.polynomial.legendre.legvander(x, DEGREE).T
    size = len(basis)
    lag_count = int(keep.sum())
    gram = np.empty((lag_count, size, size))
    right = np.empty((lag_count, size))
    mixed = np.empty((lag_count, size))
    for row in range(size):
        for column in range(row, size):
            moment = rfft(weight * basis[row] * basis[column], length)
            gram[:, row, column] = gram[:, column, row] = cross(moment, footprint)
            if row == 0:  # basis[0] is one
                mixed[:, column] = cross(moment, linear)
            if column == 0:
                norm = cross(moment, square)
        signal = rfft(weight * basis[row] * flux, length)
        right[:, row] = cross(signal, footprint)
        if row == 0:
            projection = cross(signal, linear)
    pixels = cross(rfft((weight > 0).astype(float), length), footprint)

    # Rounding in the FFT leaves the pixel count a little off a whole number.
    enough = (pixels > MIN_PIXELS - 0.5) & (pixels >= MIN_COVERAGE * (weight > 0).sum())
    delta = np.zeros(lag_count)
    if enough.any():
        solved = np.linalg.solve(gram[enough], np.stack([right[enough], mixed[enough]], axis=2))
        numerator = projection[enough] - np.einsum("ij,ij->i", mixed[enough], solved[:, :, 0])
        denominator = norm[enough] - np.einsum("ij,ij->i", mixed[enough], solved[:, :, 1])
        usable = (numerator > 0) & (denominator > 1e-9 * np.abs(norm[enough]))
        delta[enough] = np.where(usable, numerator**2 / np.where(usable, denominator, 1.0), 0.0)
    return lags[keep], delta


def fit_template(record: Record, template: Template) -> Fit:
    """Best lag with a parabolic sub-pixel peak; the error is where chi-square rises by one."""
    lags, delta = scan(record, template)
    peak = int(np.argmax(delta))
    offset, sigma = 0.0, float("nan")
    if 0 < peak < len(delta) - 1:
        left, mid, right = delta[peak - 1 : peak + 2]
        curve = left - 2 * mid + right
        if curve < 0:
            offset = 0.5 * (left - right) / curve
            sigma = float(np.sqrt(-2.0 / curve))
    z = float(10.0 ** ((lags[peak] + offset) * LOG_STEP) - 1.0)
    return Fit(template.name, template.kind, float(delta[peak]), z, (1 + z) * np.log(10.0) * LOG_STEP * sigma)
