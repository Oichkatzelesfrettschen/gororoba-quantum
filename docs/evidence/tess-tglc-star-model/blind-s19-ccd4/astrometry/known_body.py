"""Control of the astrometry: 2018 PO175 in ZTF images of 2019-2020, read by the same code against its JPL orbit.

    known_body.py FRAMES_WORK HORIZONS_JSON

HORIZONS_JSON is the JPL answer for the body from Palomar (I41), astrometric places by the hour; it is fetched when
the file is absent. The offsets hold every error the images carry and the injected bodies do not.
"""

import csv
import json
import sys
import urllib.parse
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import blind_s19_ccd4_astrometry as a  # noqa: E402

stack = a.stack
LIST = Path(__file__).resolve().parents[2] / "blind-s19-ccd3" / "ztf-stack" / "target-frames.csv"


def ephemeris(path, first, last):
    if not path.exists():
        query = {
            "format": "json", "COMMAND": "'DES=2018 PO175;'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "OBSERVER", "CENTER": "'I41@399'", "START_TIME": f"'JD {first + 2457000:.4f}'",
            "STOP_TIME": f"'JD {last + 2457000:.4f}'", "STEP_SIZE": "'1 h'", "QUANTITIES": "'1,9,36'",
            "CAL_FORMAT": "JD", "ANG_FORMAT": "DEG", "EXTRA_PREC": "YES", "CSV_FORMAT": "YES",
        }  # fmt: skip
        path.write_bytes(stack.get(f"{stack.HORIZONS}?{urllib.parse.urlencode(query)}"))
    text = json.loads(path.read_text())["result"]
    rows = [r.split(",") for r in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    values = np.array([[float(r[0]) - 2457000, float(r[3]), float(r[4])] for r in rows])
    print("JPL magnitude and 3-sigma errors, first row:", [v.strip() for v in rows[0][5:] if v.strip()])
    return values


def main(work, answer):
    with LIST.open() as f:
        rows = [r for r in csv.DictReader(f) if r["forward"] == "1"]
    times = np.array([float(r["btjd"]) for r in rows])
    jpl = ephemeris(answer, times.min() - 0.2, times.max() + 0.2)
    lines = stack.unit(jpl[:, 1], jpl[:, 2])

    def track(at, corner=None):
        line = np.stack([np.interp(at, jpl[:, 0], lines[:, k]) for k in range(3)], -1)
        line /= np.linalg.norm(line, axis=1)[:, None]
        if corner is None:
            n0 = line.mean(0) / np.linalg.norm(line.mean(0))
            corner = (n0, *stack.basis(n0))
        n0, east, north = corner
        depth = line @ n0
        return corner, np.stack([line @ east / depth, line @ north / depth], -1) * stack.AS

    a.track = track
    corner = track(times)[0]
    middle = float(np.median(times))
    parts = {
        "all": rows,
        "r": [r for r in rows if r["filtercode"] == "zr"],
        "g": [r for r in rows if r["filtercode"] == "zg"],
        "first half": [r for r in rows if float(r["btjd"]) <= middle],
        "second half": [r for r in rows if float(r["btjd"]) > middle],
    }
    for name, chosen in parts.items():
        top, weight, epoch, used = a.season_map(work, chosen, np.zeros((0, 2)), corner)
        s, x, y, _ = a.peak(top, weight, (0.0, 0.0))
        print(f"{name}: images {used} epoch {epoch:.1f} S {s:.2f} at {x:.2f} {y:.2f} arcsec from the JPL orbit")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
