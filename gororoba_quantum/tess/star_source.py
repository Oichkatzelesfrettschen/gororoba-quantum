"""Vendored from tglc 0.8.1, file tglc/ffi_cut.py.

Source: sdist sha256 9879602a0fe017b4f3b562d63d31c9b99a2466c963ab7ddfe83295f5ad2b9c41.
tglc is MIT licensed, Copyright (c) 2022 Te Han; the license text is LICENSE-tglc in this directory.
Functions: Source_cut.select_sector (lines 340-345 and 349-402), reduced to the Gaia table to model catalog step.
Edits and line ranges: docs/evidence/tess-tglc-star-model/README.md.

The StarModelSource dataclass carries the attributes that get_psf and fit_psf read from tglc.ffi_cut.Source_cut.
"""

import numbers
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from astropy.table import Table, hstack

from .astrometry import in_model_catalog, persistent_bad_pixels, propagate_catalog_positions

GAIA_COLUMNS = ("DESIGNATION", "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "ra", "dec", "pmra", "pmdec")


@dataclass
class StarModelSource:
    """Arrays a caller supplies in place of a Tesscut download and a Gaia query."""

    gaia: Table
    size: int
    sector: int
    flux: np.ndarray
    time: np.ndarray
    quality: np.ndarray
    wcs: Any
    mask: np.ma.MaskedArray = field(repr=False)
    pixel_mask: np.ndarray | None = field(default=None, repr=False)


def model_catalog(catalog, wcs, time, image_shape, sector):
    """Gaia rows inside the model footprint with tess_mag, tess_flux_ratio and sector_<n>_x/y, sorted by tess_mag."""
    gaia_targets = catalog.copy(copy_data=True)
    for column in ["phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "pmra", "pmdec"]:
        gaia_targets[column] = np.ma.asarray(gaia_targets[column], dtype=float).filled(np.nan)
    gaia_targets = propagate_catalog_positions(gaia_targets, time)
    num_gaia = len(gaia_targets)
    x_gaia = np.zeros(num_gaia)
    y_gaia = np.zeros(num_gaia)
    tess_mag = np.zeros(num_gaia)
    in_frame = [True] * num_gaia
    for i in range(num_gaia):
        ra = gaia_targets["ra_epoch"][i]
        dec = gaia_targets["dec_epoch"][i]
        pixel = wcs.all_world2pix(np.array([ra, dec]).reshape((1, 2)), 0)
        x_gaia[i] = pixel[0][0]
        y_gaia[i] = pixel[0][1]
        if not np.isfinite(gaia_targets["phot_g_mean_mag"][i]):
            in_frame[i] = False
        elif gaia_targets["phot_g_mean_mag"][i] >= 25:
            in_frame[i] = False
        elif in_model_catalog(x_gaia[i], y_gaia[i], image_shape):
            dif = gaia_targets["phot_bp_mean_mag"][i] - gaia_targets["phot_rp_mean_mag"][i]
            tess_mag[i] = (
                gaia_targets["phot_g_mean_mag"][i]
                - 0.00522555 * dif**3
                + 0.0891337 * dif**2
                - 0.633923 * dif
                + 0.0324473
            )
            if np.isnan(tess_mag[i]):
                tess_mag[i] = gaia_targets["phot_g_mean_mag"][i] - 0.430
        else:
            in_frame[i] = False
    if not np.any(in_frame):
        raise ValueError("No usable Gaia DR3 sources overlap this image and its PSF halo")
    in_frame = np.array(in_frame)
    # log10(finfo.max) rounds up in float64, so the power overflows for an exponent at or above it. Such a row has an
    # infinite flux, which the peak check below refuses, so the guard runs before the power and raises no overflow
    # warning.
    exponent = -tess_mag / 2.5
    overflows = exponent >= np.log10(np.finfo(float).max)
    tess_flux = np.where(overflows, np.inf, 10 ** np.where(overflows, 0.0, exponent))
    peak = np.max(tess_flux[in_frame])
    if not (np.isfinite(peak) and peak > 0):
        raise ValueError("The TESS fluxes of the modeled Gaia rows have no finite positive maximum")
    t = Table()
    t["tess_mag"] = tess_mag[in_frame]
    t["tess_flux"] = tess_flux[in_frame]
    t["tess_flux_ratio"] = tess_flux[in_frame] / np.max(tess_flux[in_frame])
    t[f"sector_{sector}_x"] = x_gaia[in_frame]
    t[f"sector_{sector}_y"] = y_gaia[in_frame]
    gaia_targets = hstack([gaia_targets[in_frame], t])
    gaia_targets.sort("tess_mag")
    return gaia_targets


def source_from_arrays(catalog, flux, time, quality, wcs, sector, size=None):
    """Build the source object from a Gaia table (GAIA_COLUMNS plus optional ref_epoch) and a cutout cube."""
    flux = np.asarray(flux)
    if flux.ndim != 3:
        raise ValueError("flux must be a (time, y, x) cube")
    if flux.shape[1] != flux.shape[2]:
        raise ValueError("flux cutouts must be square")
    if size is not None and (isinstance(size, bool) or not isinstance(size, numbers.Real) or size != flux.shape[1]):
        raise ValueError("size must equal the side of the flux images")
    size = int(flux.shape[1])
    time, quality = np.asarray(time), np.asarray(quality)
    for name, series in (("time", time), ("quality", quality)):
        if series.shape != (len(flux),):
            raise ValueError(f"{name} must hold one value per frame of the flux cube")
    bad_pixels = persistent_bad_pixels(flux)
    mask = np.ma.masked_array(np.ones(np.shape(flux[0])), mask=bad_pixels)
    gaia = model_catalog(catalog, wcs, time, flux.shape[1:], sector)
    return StarModelSource(
        gaia=gaia,
        size=size,
        sector=int(sector),
        flux=flux,
        time=time,
        quality=quality,
        wcs=wcs,
        mask=mask,
    )
