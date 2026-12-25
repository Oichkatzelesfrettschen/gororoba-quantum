#!/usr/bin/env python3
"""JPL Horizons tracks, seen from TESS (500@-95), of the catalogued asteroids of sector 19 camera 1 CCD 3.

  fetch_tracks.py --workdir DIR --cache DIR

--workdir is the CCD 3 search work directory (binned/bins.json, time.npy, wcs.txt); --cache receives one JSON answer
per body. Bodies come from the retained sb_ident list of the CCD (search-limits/): V 17 to 22, 25 to 60 arcsec an
hour, on the chip at the census epoch. The order is the golden-ratio sequence over the list, so any prefix of the
fetch is an even sample of it. At most one request a second, and a cached answer is never asked again.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "search-limits"), str(HERE.parents[3] / "gororoba_quantum")]

import in_grid_forced_scores as g  # noqa: E402

API = "https://ssd.jpl.nasa.gov/api/horizons.api"
CCD = 3


def bodies(workdir: Path) -> tuple[list[dict[str, Any]], np.ndarray, dict[str, Any]]:
    """The bodies in fetch order, the Julian days (less 2457000) of the ephemeris rows and the binned record."""
    g._ccd().set_ccd(CCD)
    info = g.field(workdir)
    found = [
        b
        for b in g.census.load_bodies(CCD)
        if b["kind"] == "a" and 17 <= b["V"] < 22 and 25 <= np.hypot(b["rate_ra"], b["rate_dec"]) < 60
    ]
    place = info["frame"].all_world2pix(np.array([[b["ra"], b["dec"]] for b in found]), 0, quiet=True)
    place = place - [info["c0"] - 1, info["r0"] - 1]
    inside = ((place > 0) & (place < [info["nx"], info["ny"]])).all(1)
    found = [b for b, ok in zip(found, inside, strict=True) if ok]
    order = np.argsort((np.arange(len(found)) * 0.6180339887498949) % 1.0, kind="stable")
    times = info["times"]
    day = np.arange(np.floor(times[0] * 2) / 2 - 0.5, times[-1] + 1, 0.5)
    return [found[i] for i in order], day, info


def key(name: str) -> tuple[str, str]:
    """The Horizons COMMAND of a body and the stem of its cache file."""
    n = name.strip()
    number = re.match(r"(\d+)\b", n)
    if number:
        return f"{number.group(1)};", number.group(1)
    return "DES=" + n.strip("()") + ";", re.sub(r"\W+", "_", n.strip("()"))


def ephemeris(cache: Path, name: str, day: np.ndarray) -> tuple[np.ndarray, np.ndarray] | str:
    """((days, 2) right ascension and declination, V by day) of a cached answer, or why it is unusable."""
    path = cache / f"{key(name)[1]}.json"
    if not path.exists():
        return "not fetched"
    text = json.loads(path.read_text()).get("result", "")
    table = re.search(r"\$\$SOE\s*(.*?)\s*\$\$EOE", text, re.S)
    target = re.search(r"Target body name: (.*?)\s*\{", text)
    if not table or not target:
        return "no ephemeris"
    if name.strip("() ") not in target.group(1) and target.group(1).strip() != name.strip():
        return "other body"
    rows = [[x.strip() for x in line.split(",")] for line in table.group(1).splitlines()]
    if len(rows) != len(day):
        return "row count"
    try:
        radec = np.array([[float(r[3]), float(r[4])] for r in rows])
        magnitude = np.array([float(r[5]) for r in rows])
    except ValueError:
        return "no magnitude"
    return radec, magnitude


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workdir", type=Path, required=True)
    ap.add_argument("--cache", type=Path, required=True)
    args = ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    found, day, _ = bodies(args.workdir)
    print(len(found), "bodies", len(day), "days", flush=True)
    last, got, fail = 0.0, 0, 0
    for k, body in enumerate(found):
        command, stem = key(body["name"])
        path = args.cache / f"{stem}.json"
        if path.exists():
            continue
        query = {
            "format": "json",
            "COMMAND": f"'{command}'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "OBSERVER",
            "CENTER": "'500@-95'",
            "START_TIME": f"'JD{2457000 + day[0]:.4f}'",
            "STOP_TIME": f"'JD{2457000 + day[-1] + 0.01:.4f}'",
            "STEP_SIZE": "'12h'",
            "TIME_TYPE": "TT",
            "QUANTITIES": "'1,9'",
            "ANG_FORMAT": "DEG",
            "EXTRA_PREC": "YES",
            "CSV_FORMAT": "YES",
        }
        time.sleep(max(0.0, last + 1.1 - time.monotonic()))
        last = time.monotonic()
        request = urllib.request.Request(
            f"{API}?{urllib.parse.urlencode(query)}", headers={"User-Agent": "python-urllib"}
        )
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                raw = response.read()
            json.loads(raw)
        except (OSError, ValueError) as error:
            fail += 1
            print("error", body["name"], error, flush=True)
            if fail >= 20:
                print("stop: 20 consecutive errors", flush=True)
                break
            time.sleep(min(300, 10 * fail))
            continue
        fail = 0
        got += 1
        partial = path.with_suffix(".tmp")
        partial.write_bytes(raw)
        partial.replace(path)
        if got % 100 == 0:
            print(k + 1, "of", len(found), "fetched", got, flush=True)
    print("done", got, flush=True)


if __name__ == "__main__":
    main()
