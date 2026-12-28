"""Replay five August and two October pairs. Supply --stars with the files from
exposure_stars_inputs.json and exposure_stars_extra.json
and --data with the retained astrometry/frames directory under it. Replay uses local files only.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import held_seasons as held
import numpy as np
from astropy.io import fits
from astropy.utils import iers
from astropy.wcs import WCS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from tess import stellar_exposure as star  # noqa: E402

COLOR = 0.72
GRID = star.grid(6, 0.25)
OFFSETS = GRID[np.linalg.norm(GRID, axis=1) <= 1.5]
SITES = star.grid(4, 15)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(root, name, expected):
    star.require(name and name == Path(name).name, "invalid source name")
    path = (root / name).resolve(strict=True)
    star.require(path.parent == root.resolve() and digest(path) == expected, "source identity mismatch")
    return path


def detector(wcs, sky):
    return wcs.all_world2pix(sky.reshape(-1, 2), 0).reshape(sky.shape)


def stellar_fit(image, wcs, sigma, header_zp, cat, band, refine):
    ids = star.isolated(cat)
    stars = cat[ids]
    centers = np.column_stack([stars["raMean"], stars["decMean"]])
    scale = 3600 * np.column_stack([np.cos(np.deg2rad(centers[:, 1])), np.ones(len(ids))])
    xy = detector(wcs, centers[:, None] + OFFSETS[None] / scale[:, None])
    a, q = star.gaussian_terms(image, xy, sigma)
    scores = a / np.sqrt(q)
    k = np.argmax(scores, axis=1)
    ix = np.arange(len(k))
    use = (scores[ix, k] > 20) & (np.linalg.norm(OFFSETS[k], axis=1) <= 1.25)
    flux = (a[ix, k] / q[ix, k])[use]
    r = stars["rMeanPSFMag"][use]
    color = stars["gMeanPSFMag"][use] - r
    delta = stars[band + "MeanPSFMag"][use] + 2.5 * np.log10(flux) - header_zp
    pos = star.subpixel(scores[use], OFFSETS, 0.25) if refine else OFFSETS[k[use]]
    fit = star.calibration(color, np.column_stack([delta, pos]), COLOR)
    return dict(isolated=len(ids), catalog_indices=ids[use].tolist(), **fit)


def exposure(job):
    science, difference, cat, direction, t, refine = job
    band = science.name.split("_")[3][1]
    record = {"science": science.name, "difference": difference.name, "btjd": float(t)}
    samples = []
    october = science.name.startswith("ztf_20221006")
    corner = (direction, *held.z.basis(direction))
    for path, hdu, key in [(science, 0, "direct"), (difference, 1, "subtracted")]:
        with fits.open(path) as hdus:
            h = hdus[hdu].header
            midpoint = float(h["OBSJD"]) - 2457000 + float(h["EXPTIME"]) / 172800
            star.require(
                abs(midpoint - t) < 1e-6 and (h["FILTER"], h["CCDID"], h["QID"]) == ("ZTF_" + band, 8, 3),
                "wrong exposure",
            )
            wcs = WCS(h, fix=False)
            image = hdus[hdu].data
            seeing = float(h["SEEING"])
            zp = float(h["MAGZP"])
            star.require(np.isfinite(seeing) and seeing > 0 and np.isfinite(zp), "invalid header")
            sigma = max(seeing / 2.35482, 0.75)
            if key == "direct":
                fit = stellar_fit(image, wcs, sigma, zp, cat, band, refine)
                record["calibration"] = fit
                record["zeropoint_mag"] = zp
                record["sigma_px"] = sigma
                adjustment, east, north = fit["at_color"]
            else:
                star.require(zp == record["zeropoint_mag"] and sigma == record["sigma_px"], "inconsistent calibration")
            counts = 10 ** (0.4 * (zp + adjustment - 22.5))
            sky = np.stack(held.z.plane_radec(corner, SITES[:, None, :] + OFFSETS + [east, north]), axis=-1)
            xy = detector(wcs, sky)
            if october:
                origin = np.rint(xy[:, 0])
                star.require(
                    np.isfinite(origin).all()
                    and (origin >= 5).all()
                    and (origin < np.array(image.shape[::-1]) - 5).all(),
                    "October projection",
                )
                stamps = origin.astype(int)[:, None] + star.grid(5, 1)
                covered = np.isfinite(image[stamps[..., 1], stamps[..., 0]]).all(axis=1)
                record[key + "_missing_sites"] = SITES[~covered].tolist()
                if not covered[0] or covered.sum() < 21:
                    record[key] = {"unsupported": "incomplete target or fewer than 20 comparison tracks"}
                    continue
                xy = xy[covered]
            a, q = star.gaussian_terms(image, xy, sigma)
            a *= counts
            q *= counts**2
            if not october:
                samples.append([a, q])
            record[key] = star.summarize(np.array([[a, q]]), OFFSETS)
            peak = np.argmax(a[0] / np.sqrt(q[0]))
            record[key]["peak_detector_xy_zero_based"] = xy[0, peak].tolist()
            record[key]["peak_corrected_radec_deg"] = list(map(float, held.z.plane_radec(corner, OFFSETS[peak])))
            record[key]["peak_at_edge"] = bool(np.linalg.norm(OFFSETS[peak]) > 1.25)
    return record, np.asarray(samples)


def run(data, stars):
    iers.conf.auto_download = False
    paths = [HERE / n for n in ("exposure_stars_protocol.json", "exposure_stars_inputs.json", "night-centroid.json")]
    sources, night = [json.loads(path.read_text()) for path in paths[1:]]
    cat = np.genfromtxt(checked(stars, "field.csv", sources["field.csv"]["sha256"]), names=True, delimiter=",")
    times = np.array(night["exposure_midpoints_jd_utc_minus_2457000"])
    images = sorted(k for k in sources if k.endswith("_sciimg.fits"))
    star.require(len(images) == len(times) == 5 and np.all(np.diff(times) > 0), "incomplete night")
    directions = held.a.sky(held.orbit("2022"), times, held.a.seasons.observer(times))
    jobs = []
    for name, t, direction in zip(images, times, directions, strict=True):
        sub = name.removesuffix("sciimg.fits") + "scimrefdiffimg.fits.fz"
        direct = checked(stars, name, sources[name]["sha256"])
        diff = checked(data / "astrometry/frames", sub, night["sha256"][sub])
        jobs.append((direct, diff, cat, direction, t, False))
    rows, terms = zip(*held.a.parallel.ordered_map(exposure, jobs, min_items=2), strict=True)
    joint = {key: star.summarize(np.array(terms)[:, i], OFFSETS) for i, key in enumerate(("direct", "subtracted"))}
    shift = np.linalg.norm(
        np.array(joint["subtracted"]["fitted"]["offset_arcsec"]) - night["fitted"]["east_north_arcsec"]
    )
    additions = [HERE / "exposure_stars_extra.json", HERE / "exposure_stars_refinement.json"]
    extra = json.loads(additions[0].read_text())
    other = np.genfromtxt(checked(stars, "ps1.csv", extra["ps1.csv"]["sha256"]), names=True, delimiter=",")
    more = [(*job[:-1], True) for job in jobs]
    for row in held.a.load_rows(held.ROOT / "blind-s19-ccd4/astrometry", "2022"):
        url, names = held.z.names(row)
        sub = names[0]
        name = sub.removesuffix("scimrefdiffimg.fits.fz") + "sciimg.fits"
        if name not in extra:
            continue
        direct = checked(stars, name, extra[name]["sha256"])
        diff = checked(data / "astrometry/frames", sub, held.manifest()[url + sub])
        t = float(row["btjd"])
        direction = held.a.sky(held.orbit("2022"), np.array([t]), held.a.seasons.observer(np.array([t])))[0]
        more.append((direct, diff, other, direction, t, True))
    star.require(len(more) == 7, "missing October pair")
    refined, matrices = zip(*held.a.parallel.ordered_map(exposure, more, min_items=2), strict=True)
    updated = {
        key: star.summarize(np.array(matrices[:5])[:, i], OFFSETS) for i, key in enumerate(("direct", "subtracted"))
    }
    result = dict(
        exploratory=dict(
            exposures=refined,
            august_joint=updated,
            inputs_sha256={p.name: digest(p) for p in additions},
            flux_unit="PS1 magnitude 22.5 in each band",
        ),
        inputs_sha256={p.name: digest(p) for p in paths},
        exposures=rows,
        joint=joint,
        shift_arcsec=float(shift),
        stellar_columns=["delta_mag", "east_arcsec", "north_arcsec"],
        assumed_g_minus_r=COLOR,
        flux_unit="PS1 r=22.5 conditional on science throughput",
        limits="Selected night. Shared reference, static light, catalog proper motion and PSF mismatch remain. "
        "Formal errors omit pixel covariance. Local ranks omit night selection.",
    )
    original = {k: v for k, v in result.items() if k != "exploratory"}
    grid = json.dumps(original, indent=1, sort_keys=True, allow_nan=False) + "\n"
    frozen = json.loads(additions[1].read_text())["first_grid_sha256"]
    star.require(hashlib.sha256(grid.encode()).hexdigest() == frozen, "original stellar grid differs")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--stars", type=Path, required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()
    result = json.dumps(run(args.data, args.stars), indent=1, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        star.require(args.check.read_text() == result, "record differs")
        print("stellar exposure replay matches")
    else:
        with args.out.open("x") as stream:
            stream.write(result)
