"""Bin the calibrated full-frame images of one CCD into three-hour means, and cut squares of the binned field.

A TESScut tile carries the calibrated flux (electrons per second), the frame times and the quality flags of the
full-frame images it is cut from, and field_reader.read_field bins a tile into three-hour means of its QUALITY 0 frames
with a saturation mask. bin_frames applies that binning to whole frames in one pass, so every square of the CCD
shares one set of bins; square returns the field dictionary and the WCS that read_field returns for a crop.
"""

from __future__ import annotations

import json
import warnings
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from scipy.ndimage import binary_dilation

from .field_reader import bin_edges, require
from .primitives import (
    BLEED_DILATION_HALF_ROWS,
    SATURATION_LIMIT_E_S,
    SCIENCE_COLUMNS,
    SCIENCE_ROWS,
)

# Retained module-level aliases for callers importing detector and saturation constants from ffi_field.
SATURATION = SATURATION_LIMIT_E_S
BLEED_HALF = BLEED_DILATION_HALF_ROWS


def frame_wcs(header: fits.Header) -> WCS:
    # A frame header carries DATE-OBS without MJD-OBS; astropy fills MJD-OBS ("datfix") and warns, which changes no
    # celestial coordinate.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        return WCS(header)


def frame_record(path: str | Path) -> tuple[float, int]:
    """Mid-exposure time (TESS BJD less 2457000) and quality flags of one calibrated full-frame image."""
    with fits.open(path, memmap=True) as h:
        header = h[1].header
        return 0.5 * (float(header["TSTART"]) + float(header["TSTOP"])), int(header["DQUALITY"])


def bin_frames(
    paths: Sequence[str | Path],
    out: Path,
    *,
    columns: tuple[int, int] = SCIENCE_COLUMNS,
    rows: tuple[int, int] = SCIENCE_ROWS,
    bin_minutes: float = 180.0,
) -> dict[str, object]:
    """Write OUT/flux.npy (bins, rows, columns, float32), OUT/saturated.npy, OUT/time.npy, OUT/wcs.txt and
    OUT/bins.json for the science pixels of PATHS, each bin the mean of its QUALITY 0 frames over `bin_minutes`."""
    records = [frame_record(p) for p in paths]
    order = np.argsort([r[0] for r in records], kind="stable")
    paths = [paths[i] for i in order]
    t = np.array([records[i][0] for i in order])
    quality = np.array([records[i][1] for i in order])
    require(np.unique(t).size == t.size, "repeated frame times")
    ok = (quality == 0) & np.isfinite(t)
    require(ok.any(), "no accepted cadences")
    edges = bin_edges(t, ok, bin_minutes=bin_minutes)
    labels = np.unique(edges[ok])
    ny, nx = rows[1] - rows[0] + 1, columns[1] - columns[0] + 1
    out.mkdir(parents=True, exist_ok=True)
    flux = np.lib.format.open_memmap(out / "flux.npy", "w+", np.float32, (len(labels), ny, nx))
    saturated = np.lib.format.open_memmap(out / "saturated.npy", "w+", np.bool_, (len(labels), ny, nx))
    times = np.empty(len(labels))
    for b, label in enumerate(labels):
        members = np.flatnonzero((edges == label) & ok)
        total = np.zeros((ny, nx))
        hit = np.zeros((ny, nx), bool)
        for i in members:
            with fits.open(paths[i], memmap=True) as h:
                image = np.asarray(h[1].data[rows[0] - 1 : rows[1], columns[0] - 1 : columns[1]], np.float64)
            total += image
            hit |= image >= SATURATION
        flux[b] = total / len(members)
        saturated[b] = hit
        times[b] = t[members].mean()
    flux.flush()
    saturated.flush()
    accepted = np.flatnonzero(ok)
    reference = paths[int(accepted[np.argmin(np.abs(t[accepted] - np.median(t[accepted])))])]
    with fits.open(reference, memmap=True) as h:
        (out / "wcs.txt").write_text(frame_wcs(h[1].header).to_header_string(relax=True))
    np.save(out / "time.npy", times)
    record = {
        "frames": len(paths),
        "accepted": int(ok.sum()),
        "bins": len(labels),
        "columns": list(columns),
        "rows": list(rows),
        "reference": Path(reference).name,
        # Records pin the bytes of bins.json at the default width, so only another width enters the file.
        **({} if bin_minutes == 180.0 else {"bin_minutes": float(bin_minutes)}),
    }
    (out / "bins.json").write_text(json.dumps(record, indent=1) + "\n")
    return record


def square(binned: Path, left: int, bottom: int, size: int) -> tuple[dict[str, np.ndarray], WCS]:
    """The binned field of the square whose first pixel is the one-based raw detector (LEFT, BOTTOM), and its WCS,
    in the form field_reader.read_field returns."""
    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    require(type(size) is int and size > 0, "invalid crop size")
    require(
        c0 <= left and left + size - 1 <= c1 and r0 <= bottom and bottom + size - 1 <= r1,
        "square leaves the science pixels",
    )
    x0, y0 = left - c0, bottom - r0
    flux = np.array(np.load(binned / "flux.npy", mmap_mode="r")[:, y0 : y0 + size, x0 : x0 + size])
    saturated = np.load(binned / "saturated.npy", mmap_mode="r")
    lo, hi = max(0, y0 - BLEED_HALF), min(saturated.shape[1], y0 + size + BLEED_HALF)
    grown = binary_dilation(
        np.array(saturated[:, lo:hi, x0 : x0 + size]), structure=np.ones((1, 2 * BLEED_HALF + 1, 1))
    )
    mask = grown[:, y0 - lo : y0 - lo + size]
    require(np.isfinite(flux).all() and not np.all(flux == 0, axis=0).any(), "invalid detector support")
    require(np.nanmedian(flux) > 0, "nonpositive flux median")
    wcs = frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    # The stored WCS is that of the whole frame, whose zero-based pixel (LEFT - 1, BOTTOM - 1) is the crop's first.
    cropped = wcs.slice((slice(bottom - 1, bottom - 1 + size), slice(left - 1, left - 1 + size)))
    return {"time": np.load(binned / "time.npy"), "flux": flux, "mask": mask}, cropped
