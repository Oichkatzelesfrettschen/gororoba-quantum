"""Read the three in-field PTF Level 1 images and masks listed by IRSA.

Use ptf_pixels.py --data PTF --out ptf-pixels.json or --check ptf-pixels.json.
PTF holds the six FITS basenames at the URLs in the record. The exploratory
float64 apertures share the SDSS and NEWFIRM offsets. No random draw enters.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import archive_pixels as pixels  # noqa: E402

BASE = "https://irsa.ipac.caltech.edu/ibe/data/ptf/images/level1/"
# The pfilename and afilename1 columns in the two metadata queries of archive-support.json.
FILES = {
    (145389, 10): "proc/2011/01/28/f2/c10/p13/v2/PTF_201101281962_i_p_scie_t044229_u009888140_f02_p004289_c10.fits",
    (145461, 10): "proc/2011/01/28/f2/c10/p13/v2/PTF_201101282411_i_p_scie_t054707_u009888130_f02_p004289_c10.fits",
    (408147, 1): "proc/2014/02/22/f2/c1/p5/v1/PTF_201402221269_i_p_scie_t030248_u019389809_f02_p004291_c01.fits",
}


def photometry(data, mask, positions):
    """Exclude every nonzero flag, including flagged pixels in the local background."""
    if data.shape != mask.shape or mask.dtype.kind not in "iu":
        raise ValueError("wrong mask")
    flux, count = pixels.aperture(np.where(mask == 0, data, np.nan), positions)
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


def read(job):
    from astropy.io import fits
    from astropy.wcs import WCS

    data, row = job
    image = FILES[row["expid"], row["ccdid"]]
    sources, arrays = [], []
    for name in (image, image.replace("_scie_", "_mask_")):
        path = (data / Path(name).name).resolve(strict=True)
        if path.parent != data:
            raise ValueError("outside data directory")
        array, header = fits.getdata(path, header=True)
        check_identity(header, row)
        sources.append(
            dict(url=BASE + name, bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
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
    sky = np.asarray(angles) + pixels.OFFSETS / [3600 * np.cos(np.deg2rad(angles[1])), 3600]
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


def build_result(data):
    sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
    import parallel

    track = HERE / "archive-support.json"
    rows = [r for r in json.loads(track.read_text())["ptf"]["frames"] if r["inside_nominal_footprint"]]
    if len(rows) != 3 or {(r["expid"], r["ccdid"]) for r in rows} != FILES.keys():
        raise ValueError("PTF inventory mismatch")
    measured = parallel.ordered_map(read, [(data.resolve(), r) for r in rows], min_items=2)
    scores = [s for _, s in measured if s is not None]
    return {
        "track_sha256": hashlib.sha256(track.read_bytes()).hexdigest(),
        "frames": [r for r, _ in measured],
        "joint_complete_exposures": pixels.joint(scores) if scores else None,
        "limits": "Exploratory R-band apertures at catalog epochs. Midpoint and calibrated depth unresolved.",
    }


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
            raise ValueError("PTF record differs")
        print("PTF replay matches")
    else:
        args.out.write_bytes(payload)


if __name__ == "__main__":
    main()
