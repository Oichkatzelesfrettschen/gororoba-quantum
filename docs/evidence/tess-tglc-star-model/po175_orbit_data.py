"""The catalog and ephemeris answers that the Pan-STARRS1 places and the orbit of 2018 PO175 read.

    po175_orbit_data.py CUTOUTS WORK

CUTOUTS holds the exposure lists and images of po175_ps1_stack.py and is only read. WORK receives the JPL places at each
exposure time, the Minor Planet Center observations, and the Pan-STARRS1 DR2 and Gaia DR3 stars about each image; a
file already present is kept. The record is PREDICTIONS-po175-orbit.md.

The exposure list's mjd is the middle of the exposure in TAI: the warp header's MJD-OBS, which the archive states in
TAI, plus half of EXPTIME. JPL is asked, and every fit is made, at the UTC of that time.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from astropy.time import Time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import po175_ps1_stack as ps1  # noqa: E402
import ps1_star_calibration as calibration  # noqa: E402

GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
MPC = "https://data.minorplanetcenter.net/api/get-obs"
NAME = "2018 PO175"
BODIES = ("po175", "xv50")


def center(row):
    """The key of the star lists about an exposure's place."""
    return f"{float(row['ra']):.3f}_{float(row['dec']):.3f}"


def utc(mjd_tai):
    """The UTC MJD of a TAI MJD."""
    return float(Time(float(mjd_tai), format="mjd", scale="tai").utc.mjd)


def jd(mjd_utc):
    """The key and the TLIST value of a UTC time."""
    return f"{mjd_utc + 2400000.5:.9f}"


def places_at(work, body, times):
    """JPL's place and rate at each UTC MJD that is not an exposure time; answers are kept in WORK."""
    path = work / f"{body}-epochs.json"
    held = json.loads(path.read_text()) if path.exists() else {}
    keys = [jd(t) for t in times]
    missing = [k for k in keys if k not in held]
    if missing:
        held |= ephemeris(body, missing)
        path.write_text(json.dumps(held))
    return [held[k] for k in keys]


def ephemeris(body, times):
    """Astrometric place (degrees) and sky rate (arcsec an hour, east and north) from Pan-STARRS1 at each UT time."""
    _, command, title = ps1.BODIES[body]
    out = {}
    for start in range(0, len(times), 40):
        part = times[start : start + 40]
        query = {"format": "json", "COMMAND": f"'{command}'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES"}
        query |= {"EPHEM_TYPE": "OBSERVER", "CENTER": "'F51'", "QUANTITIES": "'1,3'", "ANG_FORMAT": "DEG"}
        query |= {"CSV_FORMAT": "YES", "CAL_FORMAT": "JD", "EXTRA_PREC": "YES", "TLIST_TYPE": "JD"}
        query["TLIST"] = " ".join(f"'{t}'" for t in part)
        result = json.loads(ps1.get(f"{ps1.HORIZONS}?{urllib.parse.urlencode(query)}"))["result"]
        if f"Target body name: {title}" not in result:
            raise ValueError("Horizons answered for another body")
        if "JDUT" not in result:
            raise ValueError("Horizons did not read the times as UT")
        rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
        if len(rows) != len(part):
            raise ValueError("Horizons left out a time")
        for asked, r in zip(part, rows, strict=True):
            if abs(float(r[0]) - float(asked)) > 1e-6:
                raise ValueError("Horizons answered for another time")
            out[asked] = [float(r[k]) for k in (3, 4, 5, 6)]
    return out


def observations():
    """The published observations: the Minor Planet Center's ADES records of the designation."""
    request = urllib.request.Request(  # noqa: S310
        MPC,
        data=json.dumps({"desigs": [NAME], "output_format": ["ADES_DF"]}).encode(),
        headers={"Content-Type": "application/json"},
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310
        answer = json.loads(response.read())
    records = (answer[0] if isinstance(answer, list) else answer)["ADES_DF"]
    keep = ("obstime", "stn", "ra", "dec", "rmsra", "rmsdec", "mag", "band", "astcat")
    return keep, sorted([str(o.get(k) or "") for k in keep] for o in records)


def jpl_elements():
    """JPL's barycentric ecliptic elements of the body at fitter A's epoch, a comparison made after the fits."""
    query = {"format": "json", "COMMAND": f"'{ps1.BODIES['po175'][1]}'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES"}
    query |= {"EPHEM_TYPE": "ELEMENTS", "CENTER": "'500@0'", "TLIST": "2458828.6", "TLIST_TYPE": "JD"}
    query |= {"TIME_TYPE": "TDB", "OUT_UNITS": "AU-D", "CSV_FORMAT": "YES"}
    result = json.loads(ps1.get(f"{ps1.HORIZONS}?{urllib.parse.urlencode(query)}"))["result"]
    r = result.split("$$SOE")[1].split("$$EOE")[0].strip().split(",")
    names = ("e", "q_au", "i_deg", "node_deg", "peri_deg", "anomaly_deg", "a_au")
    return dict(zip(names, (float(r[k]) for k in (2, 3, 4, 5, 6, 9, 11)), strict=True))


def gaia(ra, dec):
    query = (
        "SELECT ra, dec, pmra, pmdec, phot_g_mean_mag, ruwe FROM gaiadr3.gaia_source WHERE "
        f"1 = CONTAINS(POINT(ra, dec), CIRCLE({ra:.5f}, {dec:.5f}, {calibration.RADIUS / 60:.5f})) "
        "AND phot_g_mean_mag BETWEEN 15 AND 20.5 AND pmra IS NOT NULL"
    )
    form = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}
    for attempt in range(6):
        try:
            text = ps1.get(f"{GAIA}?{urllib.parse.urlencode(form)}", timeout=60).decode()
            break
        except OSError:
            if attempt == 5:
                raise
            time.sleep(10 * (attempt + 1))
    rows = list(csv.DictReader(io.StringIO(text)))
    return {c: [float(r[c]) if r[c] else float("nan") for r in rows] for c in rows[0]} if rows else {}


def main(cutouts, work):
    work.mkdir(parents=True, exist_ok=True)
    for body in BODIES:
        rows = ps1.load_rows(cutouts, body)
        path = work / f"{body}-exact.json"
        if not path.exists():
            path.write_text(json.dumps(ephemeris(body, sorted({jd(utc(r["mjd"])) for r in rows}))))
        places = {center(r): (float(r["ra"]), float(r["dec"])) for r in rows}
        for kind, query in (("ps1", lambda ra, dec: calibration.stars(ra, dec)), ("gaia", gaia)):
            path = work / f"{body}-{kind}.json"
            held = json.loads(path.read_text()) if path.exists() else {}
            for key, (ra, dec) in places.items():
                if key not in held:
                    held[key] = {k: np.asarray(v).tolist() for k, v in query(ra, dec).items()}
                    path.write_text(json.dumps(held))
            print(body, kind, "places", len(held), "stars", sum(len(next(iter(v.values()), [])) for v in held.values()))
    path = work / "jpl-elements.json"
    if not path.exists():
        path.write_text(json.dumps(jpl_elements()))
    path = work / "mpc.tsv"
    if not path.exists():
        keep, rows = observations()
        path.write_text("\n".join("\t".join(r) for r in [keep, *rows]) + "\n")
    lines = ["file\tbytes\tsha256"]
    for path in [*sorted(work.glob("*.json")), work / "mpc.tsv"]:
        lines.append(f"{path.name}\t{path.stat().st_size}\t{hashlib.sha256(path.read_bytes()).hexdigest()}")
    (work / "inputs.tsv").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
