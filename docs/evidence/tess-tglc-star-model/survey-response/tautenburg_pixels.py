"""Check four ESA Tautenburg footprints against the retained eight-season ZTF predictions.

Use tautenburg_pixels.py --data TAUTENBURG --out tautenburg-pixels.json or --check tautenburg-pixels.json.
TAUTENBURG holds the four original FITS basenames. The replay runs offline and measures geometry only.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ESA = "https://neo.ssa.esa.int/ImageDB-portlet/"
CADC = (
    "https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl?"
    "lang=en&epoch1=2023+01+16&epoch2=2023+01+17&extres=no&xyres=no&search=bynameCADC&object=2023+AX"
)
# The CADC HTML rows link the ESA frames. The matching TSV rows give Object_RA
# and Object_Dec for the telescope's intended target, 2023 AX, in degrees.
AX = {
    "033_01_20230116205828.fits": [82.9991431718515, 39.6366794620168],
    "033_01_20230116205853.fits": [83.002148604213, 39.6388874773956],
    "033_01_20230116205917.fits": [83.0051576958735, 39.6410981811692],
    "033_01_20230116205950.fits": [83.009142577193, 39.6440257730023],
}


def inventory(track):
    rows = [r for r in track["cadc"] if r["survey"] == "ESA-Tautenburg"]
    if len(rows) != len(AX) or {r["image"] for r in rows} != AX.keys():
        raise ValueError("missing, duplicate or unexpected Tautenburg frame")
    return rows


def margin_pixels(xy, shape):
    """Signed distance to the physical rectangle. Pixel centers start at zero."""
    if len(shape) != 2 or min(shape) <= 0 or np.shape(xy) != (2,) or not np.isfinite(xy).all():
        raise ValueError("invalid detector dimensions or coordinate")
    height, width = shape
    x, y = xy
    dx = min(x + 0.5, width - 0.5 - x)
    dy = min(y + 0.5, height - 0.5 - y)
    if min(dx, dy) < 0:
        return -float(np.hypot(min(dx, 0), min(dy, 0)))
    return float(min(dx, dy))


def check_exposure(header, row):
    from astropy.time import Time

    if (header["OBSCODE"], header["OBJECT"], header["TRACKING"]) != ("033", "2023AX_1", "NON-SIDEREAL"):
        raise ValueError("unexpected telescope, target or tracking mode")
    if header["EXPTIME"] != 15 or row["seconds"] != 15 or header["FILTER"] != "none" or row["filter"] != "none":
        raise ValueError("unexpected duration or filter")
    start = Time(header["DATE-OBS"], format="isot", scale="utc")
    mid = Time(row["mjd_utc"], format="mjd", scale="utc")
    error = float((mid - start).sec - header["EXPTIME"] / 2)
    # DATE-OBS reports hundredths of a second. The catalog time must match within half a last digit.
    if not np.isfinite(error) or abs(error) > 0.005:
        raise ValueError("catalog time differs from exposure midpoint")
    return error


def project(header, angles):
    """Read SCAMP polynomial coefficients explicitly and compare with a distortion-free projection."""
    from astropy.wcs import WCS

    h = header.copy()
    if (h["CTYPE1"], h["CTYPE2"], h["RADECSYS"]) != ("RA---TAN", "DEC--TAN", "ICRS"):
        raise ValueError("unexpected coordinate convention")
    if not all(f"PV{axis}_{k}" in h for axis in (1, 2) for k in range(7)):
        raise ValueError("incomplete distortion coefficients")
    if angles.shape != (3, 2) or not np.isfinite(angles).all() or np.any(np.abs(angles[:, 1]) > 90):
        raise ValueError("invalid sky position")
    h["RADESYS"] = h.pop("RADECSYS")
    plain = h.copy()
    for key in list(plain):
        if key.startswith(("PV1_", "PV2_")):
            del plain[key]
    h["CTYPE1"], h["CTYPE2"] = "RA---TPV", "DEC--TPV"
    corrected = WCS(h, fix=False).all_world2pix(angles, 0)
    tangent = WCS(plain, fix=False).all_world2pix(angles, 0)
    if not np.isfinite([corrected, tangent]).all():
        raise ValueError("invalid detector projection")
    return corrected, tangent


def read(job):
    from astropy.io import fits

    directory, row = job
    name = row["image"]
    if name not in AX:
        raise ValueError("unexpected filename")
    path = (directory / name).resolve(strict=True)
    if path.parent != directory:
        raise ValueError("image outside data directory")
    raw = path.read_bytes()
    data, h = fits.getdata(io.BytesIO(raw), header=True)
    if data.shape != (1024, 1024) or not np.isfinite(data).all():
        raise ValueError("invalid Tautenburg pixel array")
    error = check_exposure(h, row)
    scale = float(h["SCALE"])
    if (h["XBINNING"], h["YBINNING"]) != (1, 1) or not np.isfinite(scale) or scale <= 0:
        raise ValueError("invalid unbinned plate scale")
    angles = np.array([row["radec_deg"], row["cadc_search_radec_deg"], AX[name]], dtype=float)
    (target, search, original), plain = project(h, angles)
    margin = margin_pixels(target, data.shape)
    return dict(
        image=name,
        bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        url=ESA + "ImageDownloadServlet?imgName=" + name,
        header_url=ESA + "rawHeader?imageName=" + name,
        shape=list(data.shape),
        date_obs_utc=h["DATE-OBS"],
        seconds=h["EXPTIME"],
        mjd_utc=row["mjd_utc"],
        midpoint_error_seconds=round(error, 7),
        tracking=h["TRACKING"],
        scale_arcsec_per_pixel=scale,
        radec_deg=row["radec_deg"],
        sigma_minor_major_arcsec=row["sigma_minor_major_arcsec"],
        xy_zero_based=target.round(6).tolist(),
        margin_pixels=round(margin, 6),
        margin_arcsec=round(margin * scale, 5),
        inside_detector=margin > 0,
        tangent_xy=plain[0].round(6).tolist(),
        cadc_search_xy=search.round(6).tolist(),
        target_2023_ax_radec_deg=AX[name],
        target_2023_ax_xy=original.round(6).tolist(),
        target_2023_ax_margin_pixels=round(margin_pixels(original, data.shape), 6),
    )


def build_result(directory):
    sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
    import parallel

    track = (HERE / "archive-support.json").read_bytes()
    rows = inventory(json.loads(track))
    data = directory.resolve(strict=True)
    frames = parallel.ordered_map(read, [(data, row) for row in rows], min_items=2)
    return dict(
        track_sha256=hashlib.sha256(track).hexdigest(),
        predictions_sha256=hashlib.sha256((HERE / "PREDICTIONS.md").read_bytes()).hexdigest(),
        image_links=CADC + "&format=html",
        control_positions=CADC + "&format=tsv",
        archive="https://neo.ssa.esa.int/image-database",
        method="Positive margin inside the half-pixel boundary. Arcseconds use the FITS plate scale.",
        scope="Fixed ZTF position at the exposure midpoint. Geometry only. No flux or depth measurement.",
        frames=frames,
        covered_positions=sum(bool(frame["inside_detector"]) for frame in frames),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--check", type=Path)
    args = parser.parse_args()
    payload = (json.dumps(build_result(args.data), allow_nan=False, sort_keys=True, indent=1) + "\n").encode()
    if args.check:
        if args.check.read_bytes() != payload:
            raise ValueError("Tautenburg record differs")
        print("Tautenburg replay matches")
    else:
        args.out.write_bytes(payload)


if __name__ == "__main__":
    main()
