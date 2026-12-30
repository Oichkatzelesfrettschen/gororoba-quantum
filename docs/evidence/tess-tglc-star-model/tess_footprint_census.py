"""TESS footprint census of a solar system object: every sector that held it on science pixels.

Usage: tess_footprint_census.py OUT DESIGNATION [DESIGNATION ...]

A daily JPL Horizons table from TESS (500@-95) over 2018-07-18 to 2026-12-31 gives each day's ICRF position;
tess-point (tess_stars2px) maps the position onto each sector's pointing, and a day counts for a sector when it
falls inside that sector's span in the TESS orbit-times table and the pixel lies on the science area (columns
45 to 2092, rows 1 to 2048, one-based). OUT receives one Horizons JSON per object, the orbit-times table and
census.tsv: designation, sector, camera, CCD, first and last science day, day count, median V.
"""

import csv
import hashlib
import io
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

import numpy as np
from tess_stars2px import tess_stars2px_function_entry

HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
ORBIT_TIMES = "https://tess.mit.edu/public/files/TESS_orbit_times.csv"
SPAN = ("2018-07-18", "2026-12-31")


def fetch(url, timeout=300):
    with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310
        return response.read()


def save(path, body):
    path.write_bytes(body)
    return hashlib.sha256(body).hexdigest()


def horizons(out, designation):
    query = urllib.parse.urlencode(
        {
            "format": "json",
            "COMMAND": f"'DES={designation};'",
            "OBJ_DATA": "YES",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "OBSERVER",
            "CENTER": "'500@-95'",
            "START_TIME": f"'{SPAN[0]}'",
            "STOP_TIME": f"'{SPAN[1]}'",
            "STEP_SIZE": "'1 d'",
            "QUANTITIES": "'1,9'",
            "ANG_FORMAT": "'DEG'",
            "CSV_FORMAT": "YES",
        }
    )
    body = fetch(f"{HORIZONS}?{query}")
    result = json.loads(body)["result"]
    if f"({designation})" not in result or "TESS (spacecraft) (-95)" not in result:
        raise ValueError(f"Horizons answered for another target or center: {designation}")
    sha = save(out / f"horizons-{designation.replace(' ', '_')}.json", body)
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    days = [datetime.strptime(r[0].strip(), "%Y-%b-%d %H:%M") for r in rows]
    return days, np.array([[float(r[3]), float(r[4]), float(r[5])] for r in rows]), sha


def sector_spans(out):
    body = fetch(ORBIT_TIMES)
    sha = save(out / "TESS_orbit_times.csv", body)
    spans = {}
    for row in csv.reader(io.StringIO(body.decode())):
        if not row or not row[0].strip().isdigit():
            continue
        sector = int(row[0])
        start, end = (datetime.strptime(v.strip(), "%Y-%m-%d %H:%M:%S") for v in row[2:4])
        first, last = spans.get(sector, (start, end))
        spans[sector] = (min(first, start), max(last, end))
    return spans, sha


def census(out, designations):
    out.mkdir(parents=True, exist_ok=True)
    spans, orbit_sha = sector_spans(out)
    print("orbit_times", orbit_sha, "sectors", min(spans), max(spans), sep="\t", file=sys.stderr)
    lines = ["designation\tsector\tcamera\tccd\tfirst_day\tlast_day\tdays\tmedian_V"]
    for designation in designations:
        days, sky, sha = horizons(out, designation)
        print(designation, "horizons", sha, len(days), sep="\t", file=sys.stderr)
        ids = np.arange(len(days))
        found = tess_stars2px_function_entry(ids, sky[:, 0], sky[:, 1])
        star, _, _, sector, camera, ccd, column, row = found[:8]
        hits = {}
        for k, s, c, d, x, y in zip(star, sector, camera, ccd, column, row, strict=True):
            if s not in spans or not (spans[s][0] <= days[k] <= spans[s][1]):
                continue
            if not (45 <= x + 1 <= 2092 and 1 <= y + 1 <= 2048):
                continue
            hits.setdefault((int(s), int(c), int(d)), []).append(int(k))
        for (s, c, d), ks in sorted(hits.items()):
            v = np.median(sky[ks, 2])
            lines.append(
                f"{designation}\t{s}\t{c}\t{d}\t{days[min(ks)]:%Y-%m-%d}\t{days[max(ks)]:%Y-%m-%d}\t{len(ks)}\t{v:.2f}"
            )
    partial = out / "census.tsv.partial"
    partial.write_text("\n".join(lines) + "\n")
    partial.replace(out / "census.tsv")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    census(Path(sys.argv[1]), sys.argv[2:])
