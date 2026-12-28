"""Offline MicroObservatory time series from one digest-bound ZIP of FITS images."""

import argparse
import hashlib
import json
from datetime import UTC, datetime, timedelta
from functools import partial
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve

from parallel import ordered_map
from tess.archive_photometry import aperture, aperture_geometry

CCD_WIDTH = 650
CCD_HEIGHT = 500


def utc(value):
    if not isinstance(value, str):
        raise ValueError("timestamp string required")
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError("explicit UTC offset required")
    return stamp.astimezone(UTC)


def read_image(raw):
    if not raw or len(raw) % 2880:
        raise ValueError("incomplete FITS logical record")
    with fits.open(BytesIO(raw), memmap=False) as hdus:
        h = hdus[0].header
        expected = {"NAXIS": 2, "NAXIS1": CCD_WIDTH, "NAXIS2": CCD_HEIGHT, "BITPIX": 16}
        if len(hdus) != 1 or any(type(h.get(k)) is not int or h[k] != v for k, v in expected.items()):
            raise ValueError("expected one 650 by 500 primary CCD frame")
        for key in (
            *expected,
            "BSCALE",
            "BZERO",
            "BLANK",
            "OBJECT",
            "TELESCOP",
            "INSTRUME",
            "FILTER",
            "EXPTIME",
            "IM_SCALE",
            "DATE-OBS",
        ):
            if key in h and h.count(key) != 1:
                raise ValueError(f"duplicate FITS card {key}")
        for key, default in (("BSCALE", 1), ("BZERO", 0), ("EXPTIME", None), ("IM_SCALE", None)):
            if type(h.get(key, default)) not in (int, float):
                raise ValueError(f"numeric FITS card required for {key}")
        if h.get("BSCALE", 1) != 1 or h.get("BZERO", 0) != 0 or "BLANK" in h:
            raise ValueError("expected original detector codes")
        identity = tuple(h.get(k) for k in ("OBJECT", "TELESCOP", "INSTRUME", "FILTER"))
        exposure = float(h["EXPTIME"])
        scale = float(h["IM_SCALE"])
        if not all(isinstance(v, str) and v.strip() for v in identity) or not (
            0 < exposure <= 3600 and 0 < scale < 3600
        ):
            raise ValueError("invalid observation metadata")
        start = utc(h.get("DATE-OBS"))
        image = hdus[0].data.astype(float)
        if image.min() < 0 or image.max() > 4095:
            raise ValueError("expected unscaled 12-bit counts")
        return image, (*identity, exposure, scale), start + timedelta(seconds=exposure / 2)


def pattern(image):
    """Clip bright stars for translation only. Keep the photometric pixels unchanged."""
    smoothed = gaussian_filter(np.clip(image - np.median(image), 0, 500), 1)
    return np.maximum(smoothed - 40, 0)


def translation(field, reference):
    norm = np.sqrt(np.sum(field**2) * np.sum(reference**2))
    if norm <= 0:
        raise ValueError("empty registration field")
    corr = fftconvolve(field, reference[::-1, ::-1], mode="full") / norm
    row, col = np.unravel_index(corr.argmax(), corr.shape)
    score = float(corr[row, col])
    corr[max(0, row - 5) : row + 6, max(0, col - 5) : col + 6] = 0
    if score < 0.25 or corr.max() >= 0.9 * score:
        raise ValueError("weak or ambiguous translation")
    return np.array([int(col) - reference.shape[1] + 1, int(row) - reference.shape[0] + 1]), score


def measure(image, seeds, ceiling):
    """Refine isolated peaks locally. Reject the complete triplet on any bad stamp."""
    if not 0 < ceiling <= 4095:
        raise ValueError("invalid detector ceiling")
    center = np.asarray(seeds, dtype=float)
    if center.shape != (3, 2) or not np.isfinite(center).all():
        raise ValueError("expected three finite column,row pairs")
    height, width = image.shape
    if np.any(center < 12) or np.any(center >= [width - 12, height - 12]):
        raise ValueError("incomplete aperture or sky")
    y, x = np.mgrid[-4:5, -4:5]
    col, row = np.rint(center).astype(int).T[:, :, None] + np.stack([x.ravel(), y.ravel()])[:, None, :]
    patch = image[row, col].astype(float)
    if not np.isfinite(patch).all() or patch.max() >= ceiling:
        raise ValueError("invalid or clipped core")
    sky = np.median(patch, axis=1, keepdims=True)
    noise = np.median(abs(patch - sky), axis=1)
    if np.any((patch - sky).max(axis=1) <= 8 * np.maximum(1, noise)):
        raise ValueError("weak source")
    weights = np.maximum(patch - sky, 0)
    xy = np.column_stack([(p * weights).sum(axis=1) / weights.sum(axis=1) for p in (col, row)])
    if np.max(abs(xy - center)) > 3:
        raise ValueError("inconsistent centroid")
    if np.min(np.linalg.norm(xy - np.roll(xy, 1, axis=0), axis=1)) <= 16:
        raise ValueError("overlapping stamps")
    col, row, _, _ = aperture_geometry(xy)
    stamp = image[row, col]
    if not np.isfinite(stamp).all() or stamp.max() >= ceiling:
        raise ValueError("invalid or clipped stamp")
    flux, _ = aperture(image, xy)
    if not np.isfinite(flux).all() or flux.min() <= 0:
        raise ValueError("nonpositive aperture flux")
    return xy, flux


def reduce_frame(member, *, reference, identity, seeds, ceiling):
    name, raw = member
    image, meta, mid = read_image(raw)
    if meta != identity:
        raise ValueError("mixed object, instrument, filter, exposure or scale")
    result = dict(member=name, mid_utc=mid.isoformat(), sha256=hashlib.sha256(raw).hexdigest())
    try:
        shift, score = translation(pattern(image), reference)
        result.update(shift=shift.tolist(), score=score)
        xy, flux = measure(image, seeds + shift, ceiling)
        wide, _ = aperture(image, xy, radius=4.5)
        result.update(xy=xy.tolist(), flux=flux.tolist(), wide_flux=wide.tolist())
    except ValueError as exc:
        result["rejection"] = str(exc)
    return result


def detector_support(hours, centers, edges):
    """Compare the inner target footprint with all other measured pixels in the three windows."""
    t = np.asarray(hours)
    used = (t < edges[0]) | (t >= edges[3]) | ((t >= edges[1]) & (t < edges[2]))
    inner = (t[used] >= edges[1]) & (t[used] < edges[2])
    target = inner[:, None] & (np.arange(3) == 0)
    xy = np.asarray(centers)[used].reshape(-1, 2)
    col, row, source, sky = aperture_geometry(xy)
    pixel = CCD_WIDTH * row + col
    selected = target.reshape(-1, 1)
    core = np.unique(pixel[selected & source])
    return dict(
        inner_target_pixels=len(core),
        other_core_overlap=len(np.intersect1d(core, pixel[~selected & source])),
        other_sky_overlap=len(np.intersect1d(core, pixel[~selected & sky])),
        inner_target_sky_overlap=len(np.intersect1d(core, pixel[selected & sky])),
    )


def contrasts(hours, flux, edges):
    """Return descriptive log contrasts with a two-sided linear baseline."""
    t = np.asarray(hours, dtype=float)
    f = np.asarray(flux, dtype=float)
    cuts = np.asarray(edges, dtype=float)
    if t.ndim != 1 or f.shape != (len(t), 3) or cuts.shape != (4,):
        raise ValueError("expected three fluxes per frame and four boundaries")
    if not all(np.isfinite(a).all() for a in (t, f, cuts)) or np.any(f <= 0):
        raise ValueError("invalid flux or time")
    if np.any(np.diff(t) <= 0) or np.any(np.diff(cuts) <= 0):
        raise ValueError("unordered or duplicate times")
    before, inner, after = t < cuts[0], (t >= cuts[1]) & (t < cuts[2]), t >= cuts[3]
    counts = [int(np.sum(mask)) for mask in (before, inner, after)]
    if min(counts) < 10:
        raise ValueError("insufficient window coverage")
    target, a, b = np.log(f).T
    ratios = np.column_stack((target - a, target - b, a - b, target - (a + b) / 2))
    left, right = ratios[before].mean(0), ratios[after].mean(0)
    t0, t1 = t[before].mean(), t[after].mean()
    trend = left + np.outer((t - t0) / (t1 - t0), right - left)
    residual = ratios - trend
    delta = residual[inner].mean(0)
    depth = -np.expm1(delta)
    flat = -np.expm1(ratios[inner].mean(0) - ratios[before | after].mean(0))
    return dict(
        window_counts=counts,
        order=["target/a", "target/b", "a/b", "target/geometric_mean"],
        fractional_drop=depth.tolist(),
        constant_baseline_drop=flat.tolist(),
        baseline_log_scatter=residual[before | after].std(0, ddof=1).tolist(),
        log_residuals=residual.tolist(),
        directed_fractional_check=bool(min(depth[:2]) > abs(depth[2])),
        passes_contrast=bool(min(-delta[:2]) > abs(delta[2])),
    )


def analyze(path, digest, seeds, ceiling, boundaries):
    if path.stat().st_size > 256_000_000:
        raise ValueError("oversized ZIP")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("archive digest mismatch")
    if not 0 < ceiling <= 4095 or len(boundaries) != 4:
        raise ValueError("invalid ceiling or windows")
    with ZipFile(BytesIO(data)) as archive:
        names = sorted(n for n in archive.namelist() if n.lower().endswith((".fits", ".fit")))
        if not 30 <= len(names) <= 300 or len(set(names)) != len(names):
            raise ValueError("expected 30 to 300 distinct FITS members")
        if any(archive.getinfo(n).file_size > 1_000_000 for n in names):
            raise ValueError("oversized frame")
        first, identity, _ = read_image(archive.read(names[0]))
        measure(first, seeds, ceiling)
        reduce = partial(
            reduce_frame, reference=pattern(first), identity=identity, seeds=np.asarray(seeds), ceiling=ceiling
        )
        rows = ordered_map(reduce, [(n, archive.read(n)) for n in names], min_items=2)
    rows.sort(key=lambda row: row["mid_utc"])
    times = [utc(row["mid_utc"]) for row in rows]
    if len(set(times)) != len(times) or times[-1] - times[0] > timedelta(hours=24):
        raise ValueError("duplicate timestamp or multiple nights")
    good = [r for r in rows if "flux" in r]
    hours = [(utc(r["mid_utc"]) - times[0]).total_seconds() / 3600 for r in good]
    edges = [(utc(v) - times[0]).total_seconds() / 3600 for v in boundaries]
    summary = contrasts(hours, [r["flux"] for r in good], edges)
    summary["support"] = detector_support(hours, [r["xy"] for r in good], edges)
    wide_flux = np.asarray([r["wide_flux"] for r in good])
    if np.all(wide_flux > 0):
        wide = contrasts(hours, wide_flux, edges)
        for r, values in zip(good, wide.pop("log_residuals"), strict=True):
            r["wide_log_residuals"] = values
        summary["wide_aperture"] = wide
    else:
        summary["wide_aperture"] = {"unavailable": "nonpositive flux on primary support"}
    residuals = summary.pop("log_residuals")
    for r, values in zip(good, residuals, strict=True):
        r["log_residuals"] = values
    return dict(
        archive_sha256=digest,
        metadata=identity,
        seeds=seeds,
        ceiling=ceiling,
        boundaries=boundaries,
        accepted=len(good),
        rejected=len(rows) - len(good),
        summary=summary,
        frames=rows,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("sha256")
    parser.add_argument("--xy", type=float, nargs=6, required=True)
    parser.add_argument("--ceiling", type=int, required=True)
    parser.add_argument("--utc", nargs=4, required=True)
    args = parser.parse_args()
    seeds = np.reshape(args.xy, (3, 2)).tolist()
    print(json.dumps(analyze(args.archive, args.sha256, seeds, args.ceiling, args.utc), allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
