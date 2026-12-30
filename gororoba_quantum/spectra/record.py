"""Record layer: wavelength, flux, inverse variance, mask and resolution with units and frame stated."""

from __future__ import annotations

import warnings
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
from astropy import units as u
from astropy.io import fits
from astropy.nddata import InverseVariance
from specutils import Spectrum
from specutils.utils.wcs_utils import air_to_vac, vac_to_air

LOG_STEP = 1e-4  # dex per pixel of the SDSS spectra and templates
MEDIA = ("vacuum", "air")
C_KMS = 299792.458
# SPPIXMASK bits (https://www.sdss4.org/dr17/algorithms/bitmasks/) of a pixel without data in every exposure. The other
# bits warn; the survey sets the inverse variance to zero where a condition is very bad. BADSKYFIBER, bit 7, judges a
# sky fiber as a whole and keeps its pixels here; the thresholds do not hold for a fiber that carries it.
FATAL_BITS = {"NOPLUG": 0x1, "FULLREJECT": 0x40000, "NOSKY": 0x400000, "NODATA": 0x1000000, "COMBINEREJ": 0x2000000}
# Bad sky residuals in any exposure, dropped with SKY_GROW neighbors as skymask.pro of the survey's idlspec2d does.
SKY_RESIDUAL_BITS = {"BADSKYCHI": 0x8000000, "REDMONSTER": 0x10000000}
SKY_GROW = 2
MASK_RULES = ("fatal", "any")


@dataclass(frozen=True)
class Record:
    """A spectrum on a uniform log10 wavelength grid; `resolving_power` is None when unknown."""

    spectrum: Any
    medium: str
    velocity_frame: str
    resolving_power: np.ndarray | None = None

    def __post_init__(self) -> None:
        if self.medium not in MEDIA:
            raise ValueError(f"medium {self.medium!r} is not one of {MEDIA}")
        if not isinstance(self.spectrum.uncertainty, InverseVariance):
            raise ValueError("the record needs an inverse-variance uncertainty")
        grid = np.log10(self.wavelength)
        # The scan and the line windows count pixels, so a small error of each step must not add up along the spectrum.
        drift = grid - LOG_STEP * np.arange(len(grid))
        if len(grid) < 2 or not np.ptp(drift) <= 0.05 * LOG_STEP:
            raise ValueError("the wavelength grid is not uniform at 1e-4 dex")

    @property
    def wavelength(self) -> np.ndarray:
        return np.asarray(self.spectrum.spectral_axis.to_value(u.AA), dtype=float)

    @property
    def flux(self) -> np.ndarray:
        return np.asarray(self.spectrum.flux.value, dtype=float)

    @property
    def weight(self) -> np.ndarray:
        """Inverse variance with masked and non-finite pixels set to zero."""
        ivar = np.asarray(self.spectrum.uncertainty.array, dtype=float)
        bad = ~np.isfinite(ivar) | ~np.isfinite(self.flux) | (ivar < 0)
        if self.spectrum.mask is not None:
            bad |= np.asarray(self.spectrum.mask, dtype=bool)
        return np.where(bad, 0.0, ivar)


def make_record(
    loglam: np.ndarray,
    flux: np.ndarray,
    ivar: np.ndarray,
    mask: np.ndarray | None = None,
    medium: str = "vacuum",
    velocity_frame: str = "heliocentric",
    resolving_power: np.ndarray | None = None,
) -> Record:
    unit = u.Unit("1e-17 erg / (s cm2 Angstrom)")
    spectrum = Spectrum(
        spectral_axis=(10.0**loglam) * u.AA,
        flux=np.asarray(flux, dtype=float) * unit,
        uncertainty=InverseVariance(np.asarray(ivar, dtype=float) / unit**2),
        mask=np.zeros(len(loglam), dtype=bool) if mask is None else np.asarray(mask, dtype=bool),
    )
    return Record(spectrum, medium, velocity_frame, resolving_power)


def fatal_pixels(and_mask: np.ndarray, or_mask: np.ndarray) -> np.ndarray:
    """Pixels to drop: a fatal bit in every exposure, or bad sky residuals in one, grown by SKY_GROW pixels."""
    every, one = (np.asarray(mask, dtype=np.int64) for mask in (and_mask, or_mask))
    residual = (one & sum(SKY_RESIDUAL_BITS.values())) != 0
    grown = np.convolve(residual, np.ones(2 * SKY_GROW + 1), mode="same") > 0.5
    return np.asarray(((every & sum(FATAL_BITS.values())) != 0) | grown, dtype=bool)


def read_sdss(path: Path, mask: str = "fatal") -> Record:
    """Read an SDSS `lite` file: vacuum wavelengths, heliocentric, resolution from the wdisp column.

    `mask` is "fatal" (fatal_pixels) or "any", which drops each pixel with any and_mask bit, warnings among them."""
    if mask not in MASK_RULES:
        raise ValueError(f"mask rule {mask!r} is not one of {MASK_RULES}")
    with warnings.catch_warnings():
        # The SDSS flux unit string holds two slashes, which astropy reports on every file.
        warnings.filterwarnings("ignore", category=u.UnitsWarning)
        spectrum = Spectrum.read(path, format="SDSS-III/IV spec")
    with fits.open(path) as hdus:
        table = hdus[1].data
        wdisp = np.asarray(table["wdisp"], dtype=float)  # Gaussian sigma in pixels
        # The specutils loader masks every pixel whose and_mask is not zero.
        if mask == "fatal":
            spectrum.mask = fatal_pixels(table["and_mask"], table["or_mask"])
    with np.errstate(divide="ignore"):
        power = np.where(wdisp > 0, 1.0 / (2.3548 * wdisp * LOG_STEP * np.log(10.0)), np.nan)
    return Record(spectrum, "vacuum", "heliocentric", power)


def _resample(at: np.ndarray, wave: np.ndarray, record: Record) -> tuple[np.ndarray, np.ndarray]:
    """Linear interpolation of the flux, with the inverse variance of the interpolated value.

    A pixel that a masked one enters gets no weight. Neighbors share noise after a shift; the weights do not show it."""
    weight = record.weight
    good = weight > 0
    if not good.any():
        return np.zeros(len(at)), np.zeros(len(at))
    flux = np.interp(at, wave[good], record.flux[good])
    low = np.clip(np.searchsorted(wave, at, side="right") - 1, 0, len(wave) - 2)
    share = (at - wave[low]) / (wave[low + 1] - wave[low])
    share = np.where(np.abs(share - np.round(share)) < 1e-6, np.round(share), share)
    inside = (share >= 0) & (share <= 1)
    usable = inside & (good[low] | (share == 1)) & (good[low + 1] | (share == 0))
    variance = np.divide(1.0, weight, out=np.zeros(len(weight)), where=good)
    total = (1 - share) ** 2 * variance[low] + share**2 * variance[low + 1]
    return flux, np.divide(1.0, total, out=np.zeros(len(at)), where=usable)


def convert_medium(record: Record, medium: str) -> Record:
    """The same pixels with wavelengths in the other medium, resampled back onto a 1e-4 dex grid."""
    if medium == record.medium:
        return record
    convert = vac_to_air if medium == "air" else air_to_vac
    moved = convert(record.wavelength * u.AA).to_value(u.AA)
    loglam = np.log10(moved[0]) + LOG_STEP * np.arange(len(moved))
    at = 10.0**loglam
    flux, weight = _resample(at, moved, record)
    return make_record(
        loglam,
        flux,
        weight,
        medium=medium,
        velocity_frame=record.velocity_frame,
    )


def doppler(record: Record, velocity: float) -> Record:
    """Shift a record by a velocity in km/s, positive moving features to the red; resampled on the same grid."""
    wave = record.wavelength
    source = wave / (1 + velocity / C_KMS)
    flux, moved = _resample(source, wave, record)
    return make_record(np.log10(wave), flux, moved, medium=record.medium, velocity_frame=record.velocity_frame)


def relabel(record: Record, medium: str) -> Record:
    return replace(record, medium=medium)


def vacuum_record(record: Record) -> Record:
    return convert_medium(record, "vacuum")
