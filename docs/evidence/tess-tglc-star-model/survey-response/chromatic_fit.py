"""Read retained native science pixels and assess local transfer of stellar offsets.

Supply --stars with the science files and PS1 tables named in exposure_stars_inputs.json
and exposure_stars_extra.json. Add --local-october to replace the second catalog with
october.csv from chromatic_fit_local_protocol.json. The replay reads local files only.
"""

import argparse
import json
import sys
from pathlib import Path

import exposure_stars as ex
import numpy as np
from astropy.coordinates import EarthLocation
from astropy.io import fits
from astropy.time import Time
from astropy.utils import iers
from astropy.wcs import WCS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from tess import chromatic_fit as cf  # noqa: E402
from tess.stellar_exposure import gaussian_terms, require, subpixel  # noqa: E402


def geometry(wcs, sky, colors, shape, vertical, frame, green, seeing):
    """Central pixel derivatives map a displacement in detector pixels to sky arcseconds."""
    center = wcs.all_world2pix(sky, 0)
    steps = np.array([[0.5, 0], [-0.5, 0], [0, 0.5], [0, -0.5]])
    where = wcs.all_pix2world((center[:, None] + steps).reshape(-1, 2), 0).reshape(len(sky), 4, 2)
    scale = 3600 * np.column_stack([np.cos(np.deg2rad(sky[:, 1])), np.ones(len(sky))])
    jac = np.swapaxes((where[:, ::2] - where[:, 1::2]) * scale[:, None], 1, 2)
    require(np.isfinite(center).all() and (abs(np.linalg.det(jac)) > 0.1).all(), "bad detector coordinates")
    xy = (center - (np.array(shape[::-1]) - 1) / 2) / 1000
    return dict(
        site=np.column_stack([xy, colors - 1]),
        camera=jac,
        zenith=cf.tangent_zenith(sky, vertical),
        frame=np.full(len(sky), frame),
        green=np.full(len(sky), green),
        seeing=np.full(len(sky), seeing),
    )


def read(task):
    iers.conf.auto_download = False
    index, row, source, cat, field, origin, new = task
    ids = ex.star.isolated(cat)
    require(len(ids) == len(np.unique(ids)) and ((0 <= ids) & (ids < len(cat))).all(), "invalid catalog indices")
    selected = cat[ids]
    centers = np.column_stack([selected["raMean"], selected["decMean"]])
    color = selected["gMeanPSFMag"] - selected["rMeanPSFMag"]
    require(np.all(np.diff(centers[:, 0]) >= 0), "unexpected catalog order")
    t = Time(row["btjd"] + 2457000, format="jd", scale="utc")
    heights = EarthLocation.from_geodetic(-116.865, 33.3563, [1712, 2712])
    pos = heights.get_gcrs_posvel(t)[0].xyz.value.T
    vertical = (pos[1] - pos[0]) / np.linalg.norm(pos[1] - pos[0])
    with fits.open(source) as hdus:
        image = hdus[0].data
        h = hdus[0].header
        mid = h["OBSJD"] - 2457000 + h["EXPTIME"] / 172800
        require(abs(mid - row["btjd"]) < 1e-6 and h["FILTER"] in ("ZTF_r", "ZTF_g"), "wrong frame")
        green = h["FILTER"] == "ZTF_g"
        seeing = float(h["SEEING"])
        require(seeing > 0 and np.isfinite(seeing), "invalid seeing")
        wcs = WCS(h, fix=False)
        scale = 3600 * np.column_stack([np.cos(np.deg2rad(centers[:, 1])), np.ones(len(centers))])
        xy = ex.detector(wcs, centers[:, None] + ex.OFFSETS[None] / scale[:, None])
        a, q = gaussian_terms(image, xy, row["sigma_px"])
        scores = a / np.sqrt(q)
        use = (scores.max(axis=1) > 20) & (np.linalg.norm(ex.OFFSETS[scores.argmax(axis=1)], axis=1) <= 1.25)
        ids = ids[use]
        require(len(ids) >= 20, "insufficient stars")
        if not new:
            require(ids.tolist() == row["calibration"]["catalog_indices"], "stellar membership changed")
        centers, color, scores = centers[use], color[use], scores[use]
        shifts = subpixel(scores, ex.OFFSETS, 0.25)
        middle = wcs.all_pix2world([(np.array(image.shape[::-1]) - 1) / 2], 0)
        detector_center = geometry(wcs, middle, np.array([ex.COLOR]), image.shape, vertical, index, green, seeing)
        data = geometry(wcs, centers, color, image.shape, vertical, index, green, seeing)
        target = geometry(wcs, origin[None], np.array([ex.COLOR]), image.shape, vertical, index, green, seeing)
    # Distinct PS1 files cover disjoint fields. The catalog row fixes the fold in every exposure.
    data.update(
        response=shifts, star=2 * ids + field, fold=np.argsort(np.argsort(cat["raMean"], kind="stable"))[ids] % 2
    )
    separations = np.linalg.norm(ex.held.z.unit(*centers.T) - ex.held.z.unit(*origin), axis=1)
    data["distance"] = np.degrees(2 * np.arcsin(separations / 2)) * 3600
    return data, target, detector_center


def combine(samples):
    return {key: np.concatenate([row[key] for row in samples]) for key in samples[0]}


def validate(task):
    return cf.cross_validate(*task)


def run(stars, local_october=False):
    iers.conf.auto_download = False
    files = [
        HERE / name
        for name in (
            "exposure_stars.json",
            "exposure_stars_inputs.json",
            "exposure_stars_extra.json",
            "chromatic_fit_protocol.json",
        )
    ]
    report, initial, additional = [json.loads(path.read_text()) for path in files[:3]]
    rows = report["exploratory"]["exposures"]
    times = np.array([r["btjd"] for r in rows])
    require(len(times) == 7 and len(set(times)) == 7, "unexpected exposure count")
    lines = ex.held.a.sky(ex.held.orbit("2022"), times, ex.held.a.seasons.observer(times))
    origins = np.degrees(np.column_stack([np.arctan2(lines[:, 1], lines[:, 0]), np.arcsin(lines[:, 2])]))
    extra = {}
    october = "ps1.csv"
    if local_october:
        files.extend([HERE / "chromatic_fit_local_protocol.json", HERE / "chromatic_fit.json"])
        october = "october.csv"
        additional[october] = {"sha256": "5724b58de0d32856cd6d7a83e183ad33bdaa84d27e77185da99ab8d468c22db2"}
        extra["october_csv_sha256"] = additional[october]["sha256"]
    jobs = []
    fields = []
    for field, (source, name) in enumerate(((initial, "field.csv"), (additional, october))):
        cat = np.genfromtxt(ex.checked(stars, name, source[name]["sha256"]), names=True, delimiter=",")
        fields.append((cat["raMean"].min(), cat["raMean"].max()))
        for index, row in enumerate(rows):
            image = row["science"]
            if image in source:
                jobs.append(
                    (
                        index,
                        row,
                        ex.checked(stars, image, source[image]["sha256"]),
                        cat,
                        field,
                        origins[index],
                        local_october and field == 1,
                    )
                )
    require([j[0] for j in jobs] == list(range(7)), "unexpected membership")
    require(fields[0][1] < fields[1][0], "overlapping catalog fields")
    samples, targets, midpoints = zip(*ex.held.a.parallel.ordered_map(read, jobs, min_items=2), strict=True)
    if local_october:
        common = np.intersect1d(samples[5]["star"], samples[6]["star"])
        require(len(common) >= 20, "insufficient paired stars")
        extra["original_counts"] = [len(item["star"]) for item in samples[5:]]
        extra["october_catalog_rows"] = ((common - 1) // 2).tolist()
        samples = (
            *samples[:5],
            *[{k: v[np.isin(item["star"], common)] for k, v in item.items()} for item in samples[5:]],
        )
    data, target = combine(samples), combine(targets)
    nearest = [float(item["distance"].min()) for item in samples]
    if local_october:
        extra["reserved_color"] = cf.reserve_color(data, {k: v[5:] for k, v in target.items()}, 5, 6)
    require(np.array_equal(target["green"], [False] * 5 + [True, False]), "unexpected filter sequence")
    for field in (0, 1):
        frame = 0 if field == 0 else 5
        for row in samples[frame : 5 if field == 0 else 7]:
            require(np.array_equal(samples[frame]["star"], row["star"]), "unmatched repeated stars")
    models = cf.designs(data)
    middle = combine(midpoints)
    fixed = cf.designs(dict(data, camera=middle["camera"][data["frame"]], zenith=middle["zenith"][data["frame"]]))
    fitted = {name: cf.solve(x, data["response"]) for name, x in models.items()}
    design = cf.designs(target)
    supported, rejected = cf.support(data, np.ones(len(data["star"]), bool), target)
    transfer = {}
    for name, fit in fitted.items():
        if fit["coefficients"] is None:
            continue
        predicted = design[name] @ fit["coefficients"]
        transfer[name] = dict(
            east_north_arcsec=[p.tolist() if good else None for p, good in zip(predicted, supported, strict=True)],
            october_green_minus_red=(predicted[5] - predicted[6]).tolist() if supported[5:].all() else None,
        )
    (star_cv, residual), (image_cv, _) = ex.held.a.parallel.ordered_map(
        validate, [(data, data["fold"]), (data, data["frame"])], min_items=2
    )
    pairs = {name: cf.paired_errors(data, r, 5, 6) for name, r in residual.items()}
    return dict(
        **extra,
        inputs={path.name: ex.digest(path) for path in files},
        exposures=[
            dict(
                index=i,
                name=r["science"],
                seeing_px=float(target["seeing"][i]),
                tangent_zenith=target["zenith"][i].tolist(),
                stars=len(samples[i]["star"]),
                nearest_calibrator_arcsec=nearest[i],
                detector_kpx=target["site"][i, :2].tolist(),
            )
            for i, r in enumerate(rows)
        ],
        observations=len(data["star"]),
        unique_stars=len(np.unique(data["star"])),
        fits=fitted,
        constant_field_green_camera=cf.solve(fixed["green_camera"], data["response"]),
        camera_terms="column and row for 1, u, v, c, uc, vc, w, wc. u,v in kpx, c=g-r-1, w=seeing-1.75 px.",
        atmospheric_terms="arcsec per magnitude per tan(z), red then green. green_camera appends two green c terms.",
        star_cv=star_cv,
        exposure_cv=image_cv,
        october_heldout_pairs=pairs,
        transfers=transfer,
        target_supported=supported.tolist(),
        target_rejections=rejected,
        target_color=ex.COLOR,
        limits="Single green exposure. Local offsets compare science images with PS1 mean positions. "
        "The known moving object and other seasons lack this calibration. No cause assigned.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stars", type=Path, required=True)
    parser.add_argument("--local-october", action="store_true")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    result = json.dumps(run(args.stars, args.local_october), sort_keys=True, indent=1, allow_nan=False) + "\n"
    if args.check:
        require(args.check.read_text() == result, "chromatic fit differs")
        print("chromatic replay matches")
    else:
        with args.out.open("x") as stream:
            stream.write(result)
