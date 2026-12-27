"""Exploratory aperture photometry of the precomputed ZTF track on SDSS and raw NEWFIRM frames.

Run archive_pixels.py DATA --write to generate archive-pixels.json. Omit --write to verify.
DATA holds sdss-{band}.fits.bz2 and newfirm-{md5}.fits, with the pilot named newfirm.fits.
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TRACK = HERE / "archive-support.json"
OUTPUT = HERE / "archive-pixels.json"
PILOT = "0013cd3cb61ecba02e62f27b28db590c"
OFFSETS = np.array([(0, 0)] + [(i, j) for i in range(-12, 13) for j in range(-12, 13) if i or j]) * 7.2


def aperture(data, xy, border=0):
    """Sum finite complete radius-three apertures. Require at least half of each local sky annulus."""
    if not np.isfinite(xy).all():
        raise ValueError("nonfinite projection")
    y, x = np.mgrid[-8:9, -8:9]
    col = np.rint(xy[:, 0]).astype(int)[:, None] + x.ravel()
    row = np.rint(xy[:, 1]).astype(int)[:, None] + y.ravel()
    r2 = (col - xy[:, :1]) ** 2 + (row - xy[:, 1:]) ** 2
    valid = (col >= border) & (col < data.shape[1] - border) & (row >= border) & (row < data.shape[0] - border)
    samples = data[np.where(valid, row, 0), np.where(valid, col, 0)].astype(float)
    valid &= np.isfinite(samples)
    source = r2 <= 9
    ring = (r2 >= 25) & (r2 <= 64)
    count = (ring & valid).sum(axis=1)
    keep = (~source | valid).all(axis=1) & (2 * count >= ring.sum(axis=1))
    flux = np.full(len(xy), np.nan)
    if keep.any():
        sky = np.nanmedian(np.where(ring & valid, samples, np.nan)[keep], axis=1)
        flux[keep] = np.where(source[keep], samples[keep] - sky[:, None], 0).sum(axis=1)
    return flux, count


def edge_comparison(data, position):
    """Hold the subpixel phase and distance to the left edge fixed in every SDSS band."""
    indices = np.r_[0, -95:0, 1:26]
    positions = position + np.column_stack((np.zeros_like(indices), 12 * indices))
    flux, _ = aperture(data, positions)
    valid = flux[1:][np.isfinite(flux[1:])]
    if len(valid) < 99 or not np.isfinite(flux[0]):
        return None
    center = np.median(valid)
    sigma = 1.4826 * np.median(np.abs(valid - center))
    if sigma <= 0:
        return None
    return (flux - center) / sigma


def project(header, angles):
    from astropy.wcs import WCS

    frame = WCS(naxis=2)
    frame.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    frame.wcs.crval = [header["CRVAL1"], header["CRVAL2"]]
    frame.wcs.crpix = [header["CRPIX1"], header["CRPIX2"]]
    frame.wcs.cd = [[header["CD1_1"], header["CD1_2"]], [header["CD2_1"], header["CD2_2"]]]
    sky = angles + OFFSETS / [3600 * np.cos(np.deg2rad(angles[1])), 3600]
    return frame.all_world2pix(sky, 0)


def check_sdss(header, row):
    """Field 177 crosses the five CCDs in scan order r, i, u, z, g at two-frame intervals."""
    band = row["filter"]
    if (header["RUN"], header["CAMCOL"], header["FILTER"], header["FRAME"], str(header["RERUN"])) != (
        5934,
        1,
        band,
        177 + 2 * "riuzg".index(band),
        "301",
    ) or row["image"] != f"frame-{band}-005934-1-0177":
        raise ValueError("wrong SDSS frame")


def inventory(track):
    rows = [r for r in track["cadc"] if r["survey"] in ("SDSS", "KPNO-4m/NEWFIRM")]
    if (
        len(rows) != 28
        or {r["filter"] for r in rows if r["survey"] == "SDSS"} != set("ugriz")
        or len({r["image"].split()[-1] for r in rows if r["survey"] == "KPNO-4m/NEWFIRM"}) != 23
    ):
        raise ValueError("expected distinct archive frames")
    return rows


def read(job):
    from astropy.io import fits

    data, row = job
    sdss = row["survey"] == "SDSS"
    band = row["filter"]
    if sdss:
        if band not in list("ugriz"):
            raise ValueError("unexpected SDSS filter")
        filename = f"sdss-{band}.fits.bz2"
    else:
        digest = row["image"].split()[-1]
        if not re.fullmatch("[a-f0-9]{32}", digest):
            raise ValueError("invalid NOIRLab digest")
        filename = "newfirm.fits" if digest == PILOT else f"newfirm-{digest}.fits"
    path = (data / filename).resolve(strict=True)
    if path.parent != data:
        raise ValueError("outside image directory")
    payload = path.read_bytes()
    if not sdss and hashlib.md5(payload).hexdigest() != digest:
        raise ValueError("NEWFIRM image mismatch")
    result = {
        "image": row["image"],
        "file": filename,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "filter": band,
        "units": "nanomaggy" if sdss else "raw ADU",
    }
    with fits.open(path) as frames:
        if sdss:
            check_sdss(frames[0].header, row)
        for i in [0] if sdss else [1, 2, 3, 4]:
            header = frames[i].header
            if not sdss and header["TRIMSEC"] != "[2:2047,2:2047]":
                raise ValueError("unexpected NEWFIRM illuminated area")
            if header["BUNIT"] != ("nanomaggy" if sdss else "adu"):
                raise ValueError("unexpected flux unit")
            xy = project(header, row["radec_deg"])
            border = 0 if sdss else 1
            width = 2048
            height = header["NAXIS2"] if sdss else 2048
            x, y = xy[0]
            if not (border <= x < width - border and border <= y < height - border):
                continue
            flux, count = aperture(frames[i].data[:height, :width], xy, border)
            result.update(
                hdu=i,
                xy_zero_based=xy[0].round(4).tolist(),
                sky_pixels=int(count[0]),
                valid_controls=int(np.isfinite(flux[1:]).sum()),
            )
            controls = flux[1:][np.isfinite(flux[1:])]
            if not np.isfinite(flux[0]) or len(controls) < 99:
                return {**result, "status": "incomplete aperture or controls"}, None
            median = np.median(controls)
            sigma = 1.4826 * np.median(np.abs(controls - median))
            if sigma <= 0:
                return {**result, "status": "degenerate scatter"}, None
            scores = (flux - median) / sigma
            result.update(
                status="nominal aperture",
                flux=round(float(flux[0]), 6),
                control_median=round(float(median), 6),
                control_sigma=round(float(sigma), 6),
                score=round(float(scores[0]), 5),
                at_or_above=int((controls >= flux[0]).sum()),
                aperture_5sigma_mag=round(float(22.5 - 2.5 * np.log10(5 * sigma)), 4) if sdss else None,
            )
            edge = edge_comparison(frames[i].data, xy[0]) if sdss else None
            if edge is not None:
                result["edge_score"] = round(float(edge[0]), 5)
            return result, (scores, edge)
    return {**result, "status": "outside nominal detector"}, None


def joint(scores):
    if not len(scores):
        raise ValueError("no usable apertures")
    combined = np.max(np.stack(scores), axis=0)
    if not np.isfinite(combined[0]):
        raise ValueError("missing target")
    controls = combined[1:][np.isfinite(combined[1:])]
    n = len(controls)
    above = int((controls >= combined[0]).sum())
    return {
        "frames": len(scores),
        "common_tracks": n,
        "max_home": round(float(combined[0]), 5),
        "controls_at_or_above": above,
        "upper_rank": (1 + above) / (1 + n) if n >= 99 else None,
    }


def build(data):
    sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
    import parallel

    rows = inventory(json.loads(TRACK.read_text()))
    items = parallel.ordered_map(read, [(data.resolve(), row) for row in rows], min_items=2)
    edges = [s[1] for _, s in items if s is not None and s[1] is not None]
    return {
        "track_sha256": hashlib.sha256(TRACK.read_bytes()).hexdigest(),
        "sdss_source": "https://data.sdss.org/sas/dr17/eboss/photoObj/frames/301/5934/1/frame-{band}-005934-1-0177.fits.bz2",
        "newfirm_source": "https://astroarchive.noirlab.edu/api/retrieve/{md5}/",
        "scope": "Exploratory, fixed ZTF median. TAN projection ignores NEWFIRM TNX distortion and frame corrections.",
        "method": "Radius 3 pixels, median sky at 5 to 8 pixels, at least half the annulus and full finite aperture.",
        "controls": "7.2 arcsec east/north grid, -12 to 12. Scores use control median and 1.4826 MAD.",
        "limits": "No quality masks or aperture correction. Raw NEWFIRM lacks flats and zero points. SDSS near edge.",
        "interpretation": "Aperture noise only. Orbit uncertainty, edges and missing archives limit inference.",
        "joint": joint([s[0] for _, s in items if s is not None]),
        "sdss_sky": joint([s[0] for _, s in items if s is not None and s[1] is not None]) if len(edges) == 5 else None,
        "edge_test": "Post-read SDSS check, same column and 12 times -95 to 25 rows excluding zero. Annuli overlap.",
        "sdss_edge": joint(edges) if len(edges) == 5 else None,
        "frames": [r for r, _ in items],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(args.data), indent=2, allow_nan=False) + "\n"
    if args.write:
        OUTPUT.write_text(text)
    elif text != OUTPUT.read_text():
        raise SystemExit("archive pixel replay differs")
