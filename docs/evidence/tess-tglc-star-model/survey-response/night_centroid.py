"""Exploratory forced photometry and centroid on the selected 2022 ZTF night.

Run night_centroid.py --data DATA --out night-centroid.json or --check night-centroid.json.
DATA contains astrometry/frames/. The orbit omits 2022. Five retained r difference images
share a reference, so the formal pixel errors and local control ranks are descriptive.
The floating-point fit uses native detector samples and the supplied PSF. It draws no samples.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
TABLE = HERE.parent / "blind-s19-ccd4/astrometry"
NIGHT = 2801.98665
HALF = 4
STEP = 0.25
RADIUS = 1.5


def require(ok, message):
    if not ok:
        raise ValueError(message)


def grid(size, step):
    return np.stack(np.meshgrid(*[np.arange(-size, size + 1) * step] * 2), axis=-1).reshape(-1, 2)


def profile(samples, models, variance):
    """Eliminate a free constant in each detector stamp and return the linear and quadratic flux terms."""
    require(samples.ndim == 2 and models.ndim == 3 and models.shape[::2] == samples.shape, "inconsistent stamps")
    require(variance.shape == samples.shape[:1] and (variance > 0).all(), "invalid variance")
    require(np.isfinite(samples).all() and np.isfinite(models).all() and np.isfinite(variance).all(), "invalid pixels")
    centered = models - models.mean(axis=-1, keepdims=True)
    residual = samples - samples.mean(axis=-1, keepdims=True)
    numerator = np.einsum("ckp,cp->ck", centered, residual) / variance[:, None]
    weight = np.einsum("ckp,ckp->ck", centered, centered) / variance[:, None]
    require((weight > 0).all(), "unidentified source")
    return np.stack((numerator, weight))


def detector_terms(image, psf, positions, scale):
    """Shift the point-spread function to each trial while the 9 by 9 pixel samples stay fixed."""
    require(psf.ndim == 2 and psf.shape[0] == psf.shape[1] and psf.shape[0] % 2, "invalid PSF grid")
    require(np.isfinite(psf).all() and psf.sum() > 0 and scale > 0, "invalid PSF normalization")
    origin = np.rint(positions[:, 0]).astype(int)
    xy = origin[:, None, :] + grid(HALF, 1)
    require((xy >= 0).all() and (xy < image.shape[::-1]).all(), "stamp outside detector")
    samples = image[xy[..., 1], xy[..., 0]].astype(float)
    # The median absolute deviation summarizes pixel noise on the same stamp for every trial.
    noise = 1.4826 * np.median(np.abs(samples - np.median(samples, axis=1)[:, None]), axis=1)
    delta = xy[:, None, :, :] - positions[:, :, None, :] + psf.shape[0] // 2
    coords = np.moveaxis(delta[..., ::-1], -1, 0)
    model = map_coordinates(psf.astype(float) / psf.sum(), coords, order=3, mode="constant")
    return profile(samples, scale * model, noise**2)


def read_detector(task):
    from astropy.io import fits
    from astropy.wcs import WCS

    image_path, psf_path, hashes, sky = task
    for path in (image_path, psf_path):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == hashes[path.name], "wrong archived FITS digest")
    with fits.open(image_path) as hdus:
        frame = hdus[1]
        require(frame.header["FILTER"] == "ZTF_r", "wrong filter")
        wcs = WCS(frame.header, fix=False)
        xy = wcs.all_world2pix(sky.reshape(-1, 2), 0).reshape(sky.shape)
        require(np.isfinite(xy).all(), "nonfinite detector projection")
        scale = 10 ** (0.4 * (float(frame.header["MAGZP"]) - 22.5))
        return detector_terms(frame.data, fits.getdata(psf_path), xy, scale)


def summarize(terms, offsets):
    """Compare forced and positive-peak scores with controls receiving identical position searches."""
    require(len(terms) == 5, "expected five frames")
    top, weight = terms.sum(0)
    require(np.isfinite(terms).all() and (terms[:, 1] > 0).all(), "missing exposure support")
    scores = top / np.sqrt(weight)
    flux = top / weight
    peak = int(scores[0].argmax())
    require(np.all(offsets[0] == 0), "first offset must be zero")

    def entry(index, null):
        value = scores[0, index]
        halves = []
        for part in (terms[::2], terms[1::2]):
            a, q = part[:, :, 0, index].sum(0)
            halves.append(float(a / q))
        return dict(
            east_north_arcsec=offsets[index].tolist(),
            signed_flux=float(flux[0, index]),
            formal_se=float(1 / np.sqrt(weight[0, index])),
            formal_score=float(value),
            alternating_flux=halves,
            control_max=float(np.max(null)),
            local_rank=(1 + int((null >= value).sum())) / (1 + len(null)),
        )

    return dict(
        forced=entry(0, scores[1:, 0]),
        fitted=entry(peak, scores[1:].max(axis=1)),
        fitted_at_edge=bool(np.linalg.norm(offsets[peak]) + STEP > RADIUS),
        forced_flux_by_exposure=(terms[:, 0, 0, 0] / terms[:, 1, 0, 0]).tolist(),
        controls=len(scores) - 1,
    )


def origin_first(points):
    return points[np.argsort(np.linalg.norm(points, axis=1), kind="stable")]


def build_result(data):
    from astropy.utils import iers

    iers.conf.auto_download = False
    sys.path.insert(0, str(HERE))
    import held_seasons as held

    a, z = held.a, held.z
    selection = json.loads((HERE / "held-seasons.json").read_text())["maximum"]
    require(abs(selection["btjd"] - NIGHT) < 1e-5 and selection["images"] == 5, "wrong selection")
    rows = sorted(a.load_rows(TABLE, "2022"), key=lambda r: float(r["btjd"]))
    matches = [g for g in z.nights_of(rows) if abs(np.mean([float(rows[i]["btjd"]) for i in g]) - NIGHT) < 1e-5]
    require(len(matches) == 1 and len(matches[0]) == 5, "selected night missing")
    selected = [rows[k] for k in matches[0]]
    times = np.array([float(r["btjd"]) for r in selected])
    require(np.all(np.diff(times) > 0), "duplicate or unordered times")
    line = a.sky(held.orbit("2022"), times, a.seasons.observer(times))
    sites = origin_first(grid(8, 10))
    offsets = origin_first(grid(6, STEP))
    offsets = offsets[np.linalg.norm(offsets, axis=1) <= RADIUS]
    xy = sites[:, None, :] + offsets
    with (TABLE / "astrometry-manifest.tsv").open() as stream:
        hashes = {Path(r["url"]).name: r["sha256"] for r in csv.DictReader(stream, delimiter="\t")}
    jobs, digests = [], {}
    for row, direction in zip(selected, line, strict=True):
        corner = (direction, *z.basis(direction))
        sky = np.stack(z.plane_radec(corner, xy), axis=-1)
        names = z.names(row)[1]
        require(all(Path(n).name == n and n in hashes for n in names), "unknown frame")
        paths = [data / "astrometry/frames" / name for name in names]
        digests.update({n: hashes[n] for n in names})
        jobs.append((*paths, {n: hashes[n] for n in names}, sky))
    terms = np.asarray(a.parallel.ordered_map(read_detector, jobs, min_items=2))
    result = summarize(terms, offsets)
    # Expose the strongest fitted comparison, including any concentration in a single image.
    numerator, weight = terms.sum(0)
    scores = numerator / np.sqrt(weight)
    k, i = np.unravel_index(scores[1:].argmax(), scores[1:].shape)
    result["strongest_fitted_control"] = dict(
        center_arcsec=sites[k + 1].tolist(),
        offset_arcsec=offsets[i].tolist(),
        flux_by_exposure=(terms[:, 0, k + 1, i] / terms[:, 1, k + 1, i]).tolist(),
    )
    result["exposure_radec_deg_at_fit"] = [
        z.plane_radec((direction, *z.basis(direction)), np.array([result["fitted"]["east_north_arcsec"]]))
        for direction in line
    ]
    result["exposure_radec_deg_at_fit"] = np.asarray(result["exposure_radec_deg_at_fit"]).reshape(-1, 2).tolist()
    result["selected_from_nights"] = selection["nights"]
    result["selection_score"] = selection["max_S"]
    result.update(
        selection="exploratory, strongest held-out night, season 2022 omitted from orbit",
        limits="shared reference, nominal pixel noise, local controls omit night selection",
        exposure_midpoints_jd_utc_minus_2457000=times.tolist(),
        offsets=len(offsets),
        offset_step_arcsec=STEP,
        offset_radius_arcsec=RADIUS,
        flux_unit="r = 22.5 from each header MAGZP",
        sha256=digests,
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--check", type=Path)
    args = parser.parse_args()
    payload = (json.dumps(build_result(args.data), allow_nan=False, sort_keys=True, indent=1) + "\n").encode()
    if args.check:
        require(args.check.read_bytes() == payload, "night centroid differs")
        print("night centroid matches")
    else:
        args.out.write_bytes(payload)


if __name__ == "__main__":
    main()
