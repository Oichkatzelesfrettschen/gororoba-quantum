"""Shared optical and infrared aperture photometry on an explicit grid of sky offsets."""

import hashlib
import re
from pathlib import Path

import numpy as np


def aperture_geometry(xy, radius=3):
    """Select pixel centers in a source disk and a disjoint five-to-eight pixel sky annulus."""
    if not 0 < radius < 5:
        raise ValueError("source radius must be positive and inside the sky annulus")
    if not np.isfinite(xy).all():
        raise ValueError("nonfinite projection")
    y, x = np.mgrid[-8:9, -8:9]
    col = np.rint(xy[:, 0]).astype(int)[:, None] + x.ravel()
    row = np.rint(xy[:, 1]).astype(int)[:, None] + y.ravel()
    r2 = (col - xy[:, :1]) ** 2 + (row - xy[:, 1:]) ** 2
    return col, row, r2 <= radius**2, (r2 >= 25) & (r2 <= 64)


def aperture(data, xy, border=0, *, radius=3):
    """Sum complete apertures, requiring at least half of each local sky annulus."""
    col, row, source, ring = aperture_geometry(xy, radius)
    valid = (col >= border) & (col < data.shape[1] - border) & (row >= border) & (row < data.shape[0] - border)
    samples = data[np.where(valid, row, 0), np.where(valid, col, 0)].astype(float)
    valid &= np.isfinite(samples)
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


def project(header, angles, offsets):
    from astropy.wcs import WCS

    frame = WCS(naxis=2)
    frame.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    frame.wcs.crval = [header["CRVAL1"], header["CRVAL2"]]
    frame.wcs.crpix = [header["CRPIX1"], header["CRPIX2"]]
    frame.wcs.cd = [[header["CD1_1"], header["CD1_2"]], [header["CD2_1"], header["CD2_2"]]]
    sky = angles + offsets / [3600 * np.cos(np.deg2rad(angles[1])), 3600]
    return frame.all_world2pix(sky, 0)


def coefficients(header, axis):
    keys = sorted(k for k in header if k.startswith(f"WAT{axis}_"))
    if not keys or keys != [f"WAT{axis}_{i + 1:03d}" for i in range(len(keys))]:
        raise ValueError("missing TNX card")
    text = "".join(header[k].ljust(68) for k in keys)
    parts = text.split('"')
    expected = "wtype=tnx axtype=ra lngcor =" if axis == 1 else "wtype=tnx axtype=dec latcor ="
    if len(parts) != 3 or parts[0].strip() != expected or parts[2].strip():
        raise ValueError("unexpected TNX axis")
    values = list(map(float, parts[1].split()))
    if values[:4] != [3, 4, 4, 2] or len(values) != 18 or not np.isfinite(values).all():
        raise ValueError("unsupported TNX basis")
    return np.array(values[8:])


def correct(h, base, sky):
    """Solve target = plane + distortion(plane) in tangent-plane degrees."""
    from astropy.wcs import WCS

    if h["CTYPE1"] != "RA---TNX" or h["CTYPE2"] != "DEC--TNX":
        raise ValueError("expected TNX coordinates")
    c = np.stack([coefficients(h, 1), coefficients(h, 2)])
    cd = np.array([[h[f"CD{i}_{j}"] for j in (1, 2)] for i in (1, 2)])
    origin = np.array([h["CRPIX1"], h["CRPIX2"]]) - 1
    target = (base - origin) @ cd.T
    plane = target
    for _ in range(30):
        x, y = plane.T
        correction = np.stack([x**i * y**j for j in range(4) for i in range(4 - j)], 1) @ c.T
        change = target - correction - plane
        plane = target - correction
        if np.abs(change).max() < 1e-12:
            break
    else:
        raise ValueError("nonconvergent correction")
    pixels = plane @ np.linalg.inv(cd).T + origin
    # Compare a second implementation using the TPV monomial convention in WCSLIB.
    header = {k: h[k] for k in ["CRPIX1", "CRPIX2", "CRVAL1", "CRVAL2", "CD1_1", "CD1_2", "CD2_1", "CD2_2"]}
    header.update(CTYPE1="RA---TPV", CTYPE2="DEC--TPV")
    for axis, order in enumerate(([0, 1, 4, 7, 2, 5, 8, 6, 9, 10], [0, 2, 6, 10, 1, 5, 9, 4, 8, 7]), 1):
        for v, k in zip(c[axis - 1], order, strict=True):
            header[f"PV{axis}_{k}"] = float(v) + (k == 1)
    w = WCS(header, fix=False)
    independent = w.all_world2pix(sky, 0)
    error = float(np.max(np.abs(independent - pixels)))
    if not error < 1e-4:
        raise ValueError(error)
    return pixels, error


def read_frame(data, row, filename, offsets, check_sdss, *, tnx=False):
    from astropy.io import fits

    sdss = row["survey"] == "SDSS"
    band = row["filter"]
    if not sdss:
        digest = row["image"].split()[-1]
        if not re.fullmatch("[a-f0-9]{32}", digest):
            raise ValueError("invalid NOIRLab digest")
    if Path(filename).name != filename:
        raise ValueError("expected image basename")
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
    errors = []
    with fits.open(path) as frames:
        if sdss:
            check_sdss(frames[0].header, row)
        for i in [0] if sdss else [1, 2, 3, 4]:
            header = frames[i].header
            if not sdss and header["TRIMSEC"] != "[2:2047,2:2047]":
                raise ValueError("unexpected NEWFIRM illuminated area")
            if header["BUNIT"] != ("nanomaggy" if sdss else "adu"):
                raise ValueError("unexpected flux unit")
            angles = row["radec_deg"]
            xy = project(header, angles, offsets)
            if tnx:
                sky = angles + offsets / [3600 * np.cos(np.deg2rad(angles[1])), 3600]
                xy, error = correct(header, xy, sky)
                errors.append(error)
                result["max_component_error_pixels"] = max(errors)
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


def photometry(data, mask, positions):
    """Exclude every nonzero flag, including flagged pixels in the local background."""
    if data.shape != mask.shape or mask.dtype.kind not in "iu":
        raise ValueError("wrong mask")
    flux, count = aperture(np.where(mask == 0, data, np.nan), positions)
    controls = flux[1:][np.isfinite(flux[1:])]
    report = dict(sky_pixels=int(count[0]), controls=len(controls), complete_aperture=bool(np.isfinite(flux[0])))
    if len(controls) < 99 or not np.isfinite(flux[0]):
        return report, None
    median = float(np.median(controls))
    sigma = float(1.4826 * np.median(np.abs(controls - median)))
    if not sigma > 0:
        raise ValueError("zero control scatter")
    scores = (flux - median) / sigma
    report.update(
        flux_dn=float(flux[0]),
        control_median_dn=median,
        control_sigma_dn=sigma,
        score=float(scores[0]),
        at_or_above=int((controls >= flux[0]).sum()),
    )
    return report, scores


def check_identity(header, row):
    if (
        int(header["CCDID"]) != row["ccdid"]
        or header["FILTER"] != "R"
        or not np.isclose(header["OBSMJD"], row["mjd_utc"], rtol=0, atol=1e-7)
        or header["EXPTIME"] != 60
        or header["BUNIT"] != "DN"
    ):
        raise ValueError("wrong PTF exposure")


def read_ptf(data, row, image, base, offsets):
    from astropy.io import fits
    from astropy.wcs import WCS

    sources, arrays = [], []
    for name in (image, image.replace("_scie_", "_mask_")):
        path = (data / Path(name).name).resolve(strict=True)
        if path.parent != data:
            raise ValueError("outside data directory")
        array, header = fits.getdata(path, header=True)
        check_identity(header, row)
        sources.append(
            dict(url=base + name, bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        )
        arrays.append((array, header))
    (science, h), (mask, _) = arrays
    if h["CTYPE1"] != "RA---TAN-SIP" or h["CTYPE2"] != "DEC--TAN-SIP":
        raise ValueError("expected PTF SIP astrometry")
    # PTF includes both PV and SIP coefficients. Use the distortion named in CTYPE.
    for key in list(h):
        if key.startswith(("PV1_", "PV2_")):
            del h[key]
    if "RADECSYS" in h:
        h["RADESYS"] = h.pop("RADECSYS")
    wcs = WCS(h, fix=False)
    angles = row["radec_deg"]
    sky = np.asarray(angles) + offsets / [3600 * np.cos(np.deg2rad(angles[1])), 3600]
    xy = wcs.all_world2pix(sky, 0)
    result, scores = photometry(science, mask, xy)
    x, y = xy[0]
    # Hold detector column and subpixel phase fixed to check sensitivity to the nearby 2014 edge.
    shift = np.arange(-science.shape[0] // 12, science.shape[0] // 12 + 1)
    along = xy[0] + np.column_stack((np.zeros_like(shift), 12 * shift))
    alternate = np.vstack((xy[0], along[shift != 0]))
    result["fixed_column"], _ = photometry(science, mask, alternate)
    result.update(
        expid=row["expid"],
        ccdid=row["ccdid"],
        mjd_utc=row["mjd_utc"],
        xy_zero_based=xy[0].round(7).tolist(),
        edge_pixels=round(float(min(x + 0.5, y + 0.5, science.shape[1] - x - 0.5, science.shape[0] - y - 0.5)), 7),
        sources=sources,
    )
    return result, scores
