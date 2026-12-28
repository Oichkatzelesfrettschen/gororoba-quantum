"""Project the retained eight-season ZTF orbit onto archival observing times.

Run archive_support.py from any directory. Only --write updates the adjacent archive-support.json.
The six-state covariance uses the existing sample. All archive images remain unopened.
"""

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "blind-s19-ccd4"
SAMPLE = DATA / "astrometry/orbits-eight.tsv.gz"
IMAGES = DATA / "identity/image_search.tsv"
PALOMAR = DATA / "identity/palomar_images.txt"
RESULT = HERE / "archive-support.json"
# MPC observatory code, east longitude, rho*cos(phi') and rho*sin(phi').
# U90 identifies the Mayall telescope. Code 675 approximates the Palomar site.
SITES = {
    "SDSS": ("645", 254.17942, 0.841945, 0.538563),
    "KPNO-4m/NEWFIRM": ("U90", 248.40011, 0.849450, 0.526507),
    "ESA-Tautenburg": ("033", 11.71124, 0.630904, 0.773338),
    "PTF": ("675", 243.13746, 0.836357, 0.546831),
}


# IRSA level 1 metadata read on the dates independently identified by palomar_images.
# Keep the neighboring CCD for the edge test. Query coordinates identify the two requests.
PTF_ROWS = [
    (
        145389,
        10,
        55589.196170,
        2.72,
        54.299334,
        37.077071,
        55.020285,
        37.072744,
        55.002992,
        35.921792,
        54.292618,
        35.926046,
    ),
    (
        145461,
        10,
        55589.241050,
        2.54,
        54.300676,
        37.085133,
        55.021821,
        37.080769,
        55.004525,
        35.929809,
        54.293961,
        35.934100,
    ),
    (
        408147,
        1,
        56710.126940,
        2.15,
        60.648199,
        38.232995,
        61.380317,
        38.242957,
        61.398444,
        37.091583,
        60.676839,
        37.082574,
    ),
    (
        408147,
        2,
        56710.126940,
        2.05,
        61.392054,
        38.242689,
        62.124480,
        38.248184,
        62.132202,
        37.096887,
        61.410056,
        37.091867,
    ),
]


def margin(angles, corners):
    """Signed minimum inward distance to the four straight edges in the local east-north plane."""
    points = (np.asarray(corners).reshape(4, 2) - angles) * [np.cos(np.deg2rad(angles[1])), 1] * 3600
    edge = np.roll(points, -1, axis=0) - points
    cross = points[:, 0] * edge[:, 1] - points[:, 1] * edge[:, 0]
    if np.any(np.linalg.norm(edge, axis=1) == 0) or not np.isfinite(points).all() or cross.sum() == 0:
        raise ValueError("invalid footprint")
    return float((np.sign(cross.sum()) * cross / np.linalg.norm(edge, axis=1)).min())


def inventory():
    from astropy.time import Time

    with IMAGES.open() as stream:
        rows = [r for r in csv.DictReader(stream, delimiter="\t") if r["Telescope/Instrument"] in SITES]
    if len({r["Image"] for r in rows}) != len(rows) or len(rows) != 32:
        raise ValueError("incomplete or duplicate CADC inventory")
    exposures = [
        {
            "survey": r["Telescope/Instrument"],
            "image": r["Image"],
            "filter": r["Filter"],
            "seconds": float(r["Exptime"]),
            "mjd_utc": float(r["MJD"]),
            "cadc_search_radec_deg": [float(r["Object_RA"]), float(r["Object_Dec"])],
            "link_present": bool(r["Datalink"]),
        }
        for r in rows
    ]
    ptf = re.fullmatch(
        r"queries 293 failed 0\s+\('PTF', 'R'\) 3 (\d{4}-\d\d-\d\d) (\d{4}-\d\d-\d\d) nights 2",
        PALOMAR.read_text().strip(),
    )
    if not ptf:
        raise ValueError("PTF date summary changed")
    frames = [
        {"survey": "PTF", "expid": expid, "ccdid": ccdid, "mjd_utc": t, "seeing_arcsec": seeing, "corners_deg": corners}
        for expid, ccdid, t, seeing, *corners in PTF_ROWS
    ]
    if {Time(row["mjd_utc"], format="mjd").iso[:10] for row in frames} != set(ptf.groups()):
        raise ValueError("IRSA dates disagree with retained search")
    return exposures, frames


def observer(rows):
    from astropy import units as u
    from astropy.coordinates import EarthLocation, get_body_barycentric
    from astropy.time import Time

    epoch = Time([r["mjd_utc"] for r in rows], format="mjd", scale="utc")
    lon, rho, z = np.asarray([SITES[r["survey"]][1:] for r in rows]).T
    # The MPC parallax constants express Cartesian components in Earth equatorial radii.
    xyz = np.array([rho * np.cos(np.deg2rad(lon)), rho * np.sin(np.deg2rad(lon)), z]) * u.R_earth
    site = EarthLocation.from_geocentric(*xyz)
    offset = site.get_gcrs_posvel(epoch)[0].xyz.to_value(u.au).T
    center = get_body_barycentric("earth", epoch).xyz.to_value(u.au).T
    return epoch.mjd - 56999.5, center + offset


def projection(states, line):
    """Propagate the full correlated covariance by centered differences along six Cholesky columns."""
    if states.ndim != 2 or states.shape[1] != 6 or len(states) < 7 or not np.isfinite(states).all():
        raise ValueError("expected finite six-state sample")
    middle = np.median(states, axis=0)
    scales = states.std(axis=0)
    if np.any(scales == 0) or np.linalg.matrix_rank((states - states.mean(axis=0)) / scales) != 6:
        raise ValueError("orbit sample lacks six independent directions")
    steps = np.linalg.cholesky(np.cov(states.T)).T
    nominal = line(middle)
    ra = np.arctan2(nominal[:, 1], nominal[:, 0])
    east = np.column_stack((-np.sin(ra), np.cos(ra), np.zeros_like(ra)))
    basis = np.stack((east, np.cross(nominal, east)), axis=1)
    delta = np.stack([(line(middle + h) - line(middle - h)) / 2 for h in steps])
    jac = np.einsum("njk,ink->nji", basis, delta) * np.rad2deg(3600.0)
    cov = jac @ jac.transpose(0, 2, 1)
    if not np.isfinite(cov).all():
        raise ValueError("invalid projected covariance")
    return np.column_stack((np.rad2deg(ra) % 360, np.rad2deg(np.arcsin(nominal[:, 2])))), cov


def build():
    from astropy.utils import iers

    iers.conf.auto_download = False
    sys.path.insert(0, str(HERE.parent))
    import blind_s19_ccd4_astrometry as orbit

    exposures, frames = inventory()
    rows = exposures + frames
    times, site = observer(rows)
    grid, _ = orbit.planets()
    elapsed = times - orbit.T0
    if elapsed.min() - 1 < grid.min() or elapsed.max() > grid.max():
        raise ValueError("outside planetary correction grid")
    states = np.loadtxt(SAMPLE, skiprows=1)
    if states.shape != (400, 6):
        raise ValueError("eight-season orbit sample changed")
    pos, cov = projection(states, lambda state: orbit.sky(state, times, site))
    axes = np.sqrt(np.linalg.eigvalsh(cov))
    for row, angles, matrix, sigma in zip(rows, pos, cov, axes, strict=True):
        row["radec_deg"] = angles.round(8).tolist()
        row["cov_east_north_arcsec2"] = matrix.round(7).tolist()
        row["sigma_minor_major_arcsec"] = sigma.round(5).tolist()
        if "corners_deg" in row:
            distance = margin(angles, row["corners_deg"])
            row["inside_nominal_footprint"] = distance > 0
            row["minimum_inward_margin_arcsec"] = round(distance, 3)
        if "image" in row:
            search = row["cadc_search_radec_deg"]
            diff = (angles - search) * [np.cos(np.deg2rad(angles[1])), 1.0]
            row["separation_from_search_arcsec"] = round(float(np.linalg.norm(diff) * 3600), 4)
    files = [
        SAMPLE,
        IMAGES,
        PALOMAR,
        DATA / "seasons/orbits-three-seasons.tsv.gz",
        *(
            HERE.parent / f
            for f in ("blind_s19_ccd4_astrometry.py", "blind_s19_ccd4_seasons.py", "blind_s19_ccd3_ztf_stack.py")
        ),
    ]
    return {
        "sha256": {str(p.relative_to(HERE.parent)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        "orbit": "Median of 400 retained eight-season ZTF states. Local linear covariance with all six directions.",
        "limits": "Conditional on seasonal error floor and fixed planetary correction. Common systematics excluded.",
        "site_source": "https://minorplanetcenter.net/iau/lists/ObsCodes.html",
        "site_units": ["MPC code", "longitude east deg", "rho cos phi prime", "rho sin phi prime"],
        "sites": SITES,
        "time": "CADC MJD and IRSA obsmjd treated as UTC. Exposure midpoint unverified.",
        "cadc": exposures,
        "ptf": {
            "historical_corner_matches": 3,
            "filter": "R",
            "source": "https://irsa.ipac.caltech.edu/ibe/search/ptf/images/level1",
            "positions_deg_by_mjd": {"55589": [54.85011, 36.95603], "56710": [61.38051, 37.96789]},
            "query": "SIZE=0.03, ct=csv, obsmjd in [day, day+1), all columns",
            "frames": frames,
        },
        "coverage": "CADC search matches and nominal PTF footprints only. Pixel coverage unresolved.",
        "calibrated_depth": None,
        "pixel_exposures_scored": 0,
        "control_maximum_percentile": None,
        "orbit_extension": False,
        "status": "Untested. The retained inventory lacks calibrated pixels, masks and displaced control scores.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    content = json.dumps(build(), indent=2, allow_nan=False) + "\n"
    if parser.parse_args().write:
        RESULT.write_text(content)
    elif content != RESULT.read_text():
        raise SystemExit("archive support replay differs")
