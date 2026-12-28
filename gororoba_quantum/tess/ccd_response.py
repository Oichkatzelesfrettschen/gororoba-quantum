"""Matched CCD exposures and a separate sky-pattern diagnostic for drifting stellar images."""

import numpy as np

from tess.archive_photometry import aperture_geometry


def calibrate(raw, darks, flats, *, science_key, dark_keys, flat_keys, ceiling):
    """Use same-exposure darks including bias. Keys are camera, filter, seconds and kelvin."""
    image, dark, flat = (np.asarray(v, dtype=float) for v in (raw, darks, flats))
    if image.ndim != 2 or any(v.ndim != 3 or v.shape[1:] != image.shape or len(v) < 3 for v in (dark, flat)):
        raise ValueError("expected matched stacks of at least three images")
    camera, band, seconds, kelvin = science_key
    if not (camera and band and band != "Opaque" and 0 < seconds <= 3600 and 0 < kelvin < 500 and 0 < ceiling <= 4095):
        raise ValueError("invalid calibration metadata")
    dark_key = (camera, "Opaque", seconds, kelvin)
    for stack, keys, required in ((dark, dark_keys, dark_key), (flat, flat_keys, science_key)):
        if len(keys) != len(stack) or any(key != required for key in keys):
            raise ValueError("mismatched camera, band, exposure or temperature")
    if any(not np.isfinite(v).all() or v.min() < 0 or v.max() >= ceiling for v in (image, dark, flat)):
        raise ValueError("nonfinite or clipped calibration region")
    offset = np.median(dark, axis=0)
    illumination = flat - offset
    if illumination.min() <= 0:
        raise ValueError("nonpositive flat")
    response = np.median(illumination / np.median(illumination, axis=(1, 2), keepdims=True), axis=0)
    return (image - offset) * np.median(response) / response


def sky_trial(item):
    """Learn a stationary additive pattern from one parity and test it on the other."""
    images, positions, ceiling, train = item
    if (
        images.ndim != 3
        or positions.shape != (len(images), 3, 2)
        or train.shape != (len(images),)
        or train.dtype != bool
        or train.all()
        or not 0 < ceiling <= 4095
    ):
        raise ValueError("invalid sky split")
    col, row, source, sky = aperture_geometry(positions.reshape(-1, 2))
    if col.min() < 0 or col.max() >= images.shape[2] or row.min() < 0 or row.max() >= images.shape[1]:
        raise ValueError("incomplete sky support")
    pixel = row * images.shape[2] + col
    support, index = np.unique(pixel, return_inverse=True)
    index = index.reshape(len(images), 3, -1)
    codes = images.reshape(len(images), -1)[:, support].astype(float)
    # Remove frame offsets before learning the detector pattern. Mask all three stellar stamps.
    centered = codes - np.median(codes, axis=1, keepdims=True)
    training = centered.copy()
    training[codes >= ceiling] = np.nan
    training[np.arange(len(images))[:, None, None], index] = np.nan
    training[~train] = np.nan
    count = np.isfinite(training).sum(axis=0)
    if count.min() < 10:
        raise ValueError("insufficient independent sky samples")
    pattern = np.nanmedian(training, axis=0)
    held = np.flatnonzero(~train)
    raw = centered[held[:, None, None], index[held]]
    correction = pattern[index[held]]
    mask = sky.reshape(index.shape)[held]

    def scatter(values):
        windows = values[mask].reshape(-1)
        return np.median(abs(windows - np.median(windows)))

    if (codes[held[:, None, None], index[held]] >= ceiling).any():
        raise ValueError("clipped held-out stamp")
    values = raw - correction
    disk = source.reshape(index.shape)[held]
    background = np.nanmedian(np.where(mask, values, np.nan), axis=2)
    flux = ((values - background[..., None]) * disk).sum(axis=2)
    return (
        held,
        flux,
        dict(minimum_samples=int(count.min()), raw_sky_mad=scatter(raw), corrected_sky_mad=scatter(values)),
    )
