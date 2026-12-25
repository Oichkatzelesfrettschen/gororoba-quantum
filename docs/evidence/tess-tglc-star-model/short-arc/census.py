#!/usr/bin/env python3
"""The census of one row of CCD 4 cores and its JPL Horizons tracks, seen from TESS (500@-95).

  census.py ROW --cache DIR [--read DIR ...]

TESS_EV is the parent directory of this one and TESS_DATA the CCD 4 work directory (binned/bins.json, time.npy,
wcs.txt). A body of the retained sb_ident answers of CCDs 3 and 4 (asteroids and comets, any V) enters the census when
its linear path comes within 300 px of the cores (2 to 5, ROW) during the sector. --cache receives one JSON answer per
body; a body with an answer there or in a --read directory is not asked again. At most one request in 1.1 s.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections.abc import Sequence
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "gororoba_quantum"))

import parallel  # noqa: E402

API = "https://ssd.jpl.nasa.gov/api/horizons.api"
CORES, CORE = (2, 3, 4, 5), 256


def key(body: dict[str, Any]) -> tuple[str, str]:
    """The Horizons COMMAND of a body and the stem of its cache file."""
    name = body["name"].strip()
    if body["kind"] == "c":
        periodic = re.match(r"(\d+[PD])/", name)
        designation = periodic.group(1) if periodic else name.split(" (")[0]
        return f"DES={designation};CAP;NOFRAG", re.sub(r"\W+", "_", designation)
    number = re.match(r"(\d+)\b", name)
    if number:
        return f"{number.group(1)};", number.group(1)
    return "DES=" + name.strip("()") + ";", re.sub(r"\W+", "_", name.strip("()"))


def project(frame: Any, origin: np.ndarray, radec: np.ndarray) -> np.ndarray:
    """Mosaic pixels of (n, 2) sky positions; a position the projection does not invert lands far off the chip."""
    place = frame.all_world2pix(radec, 0, quiet=True)
    bad = ~(np.abs((frame.all_pix2world(place, 0) - radec + 180) % 360 - 180) < 1e-3).all(1)
    place[bad] = -1e6
    return place - origin


def crosses(
    body: dict[str, Any],
    frame: Any,
    origin: np.ndarray,
    dt: np.ndarray,
    low: np.ndarray,
    high: np.ndarray,
) -> bool:
    """Whether the linear path of a body, dt days from the answer's epoch, enters the box of mosaic pixels."""
    if abs((body["ra"] - 85 + 180) % 360 - 180) > 30:
        return False
    ra = body["ra"] + body["rate_ra"] / np.cos(np.radians(body["dec"])) * dt * 24 / 3600
    dec = body["dec"] + body["rate_dec"] * dt * 24 / 3600
    place = project(frame, origin, np.stack([ra % 360, dec], 1))
    return bool(((place > low) & (place < high)).all(1).any())


def answer_path(body: dict[str, Any], caches: Sequence[Path]) -> Path | None:
    """The first cache file that holds a body's answer."""
    stem = key(body)[1]
    return next((p for p in (d / f"{stem}.json" for d in caches) if p.exists()), None)


def read_track(body: dict[str, Any], caches: Sequence[Path], days: int) -> tuple[np.ndarray, np.ndarray] | str:
    """((days, 2) right ascension and declination, V by day, NaN without one), or why the answer is unusable."""
    path = answer_path(body, caches)
    if path is None:
        return "not fetched"
    text = json.loads(path.read_text()).get("result", "")
    table = re.search(r"\$\$SOE\s*(.*?)\s*\$\$EOE", text, re.S)
    target = re.search(r"Target body name: (.*?)\s*\{", text)
    if not table or not target:
        return "no ephemeris"
    name = body["name"]
    if body["kind"] == "a" and name.strip("() ") not in target.group(1) and target.group(1).strip() != name.strip():
        return "other body"
    rows = [[x.strip() for x in line.split(",")] for line in table.group(1).splitlines()]
    if len(rows) != days:
        return "row count"

    def number(x: str) -> float:
        try:
            return float(x)
        except ValueError:
            return float("nan")

    radec = np.array([[float(r[3]), float(r[4])] for r in rows])
    return radec, np.array([number(r[5]) for r in rows])


class Census:
    """The field of one work directory, its ephemeris days and the cached Horizons answers."""

    def __init__(self, caches: Sequence[Path]) -> None:
        evidence, work = Path(os.environ["TESS_EV"]), Path(os.environ["TESS_DATA"])
        sys.path[:0] = [str(evidence), str(evidence / "search-limits"), str(evidence.parents[2] / "gororoba_quantum")]
        import in_grid_forced_scores as scorer

        self.bodies_module = scorer.census
        self.info = scorer.field(work)
        self.times = self.info["times"]
        self.day = np.arange(np.floor(self.times[0] * 2) / 2 - 0.5, self.times[-1] + 1, 0.5)
        self.origin = np.array([self.info["c0"] - 1, self.info["r0"] - 1])
        self.caches = list(caches)

    def pixels(self, radec: np.ndarray) -> np.ndarray:
        return project(self.info["frame"], self.origin, radec)

    def candidates(self, row: int) -> list[dict[str, Any]]:
        bodies: dict[str, dict[str, Any]] = {}
        for loaded in parallel.ordered_map(self.bodies_module.load_bodies, (3, 4), min_items=1):
            for body in loaded:
                bodies.setdefault(body["name"], body)
        dt = 2457000 + np.linspace(self.times[0], self.times[-1], 100) - self.bodies_module.OBS_JD
        low = np.array([min(CORES) * CORE, row * CORE]) - 300
        high = np.array([(max(CORES) + 1) * CORE, (row + 1) * CORE]) + 300
        inside = partial(crosses, frame=self.info["frame"], origin=self.origin, dt=dt, low=low, high=high)
        keep = parallel.ordered_map(inside, list(bodies.values()))
        return [body for body, found in zip(bodies.values(), keep, strict=True) if found]

    def missing(self, bodies: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
        """The bodies without a cached answer."""
        paths = parallel.ordered_map(partial(answer_path, caches=self.caches), list(bodies))
        return [body for body, path in zip(bodies, paths, strict=True) if path is None]

    def tracks(self, bodies: Sequence[dict[str, Any]]) -> list[tuple[np.ndarray, np.ndarray] | str]:
        return parallel.ordered_map(partial(read_track, caches=self.caches, days=len(self.day)), list(bodies))

    def query(self, command: str) -> str:
        q = {
            "format": "json",
            "COMMAND": f"'{command}'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "OBSERVER",
            "CENTER": "'500@-95'",
            "START_TIME": f"'JD{2457000 + self.day[0]:.4f}'",
            "STOP_TIME": f"'JD{2457000 + self.day[-1] + 0.01:.4f}'",
            "STEP_SIZE": "'12h'",
            "TIME_TYPE": "TT",
            "QUANTITIES": "'1,9'",
            "ANG_FORMAT": "DEG",
            "EXTRA_PREC": "YES",
            "CSV_FORMAT": "YES",
        }
        return f"{API}?{urllib.parse.urlencode(q)}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("row", type=int)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--read", type=Path, action="append", default=[])
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    census = Census([args.cache, *args.read])
    bodies = census.candidates(args.row)
    todo = census.missing(bodies)
    print(len(bodies), "candidates,", len(todo), "to fetch", flush=True)
    last = 0.0
    for attempt in (1, 2, 3):
        errors = run = 0
        for k, body in enumerate(todo):
            command, stem = key(body)
            time.sleep(max(0.0, last + 1.1 - time.monotonic()))
            last = time.monotonic()
            request = urllib.request.Request(census.query(command), headers={"User-Agent": "python-urllib"})
            try:
                raw = urllib.request.urlopen(request, timeout=90).read()
                json.loads(raw)
                partial = args.cache / f"{stem}.tmp"
                partial.write_bytes(raw)
                partial.replace(args.cache / f"{stem}.json")
                run = 0
            except (OSError, ValueError) as error:
                errors += 1
                run += 1
                print("error", body["name"], error, flush=True)
                time.sleep(min(300, 10 * run))
                if run >= 20:
                    break
            if (k + 1) % 100 == 0:
                print(k + 1, "of", len(todo), flush=True)
        todo = census.missing(bodies)
        print("pass", attempt, "errors", errors, "left", len(todo), flush=True)
        if not todo:
            break
        time.sleep(120)
    unusable: dict[str, list[str]] = {}
    for body, track in zip(bodies, census.tracks(bodies), strict=True):
        if isinstance(track, str):
            unusable.setdefault(track, []).append(body["name"])
    print("unusable", json.dumps(unusable), flush=True)
    if todo:
        raise SystemExit(f"{len(todo)} bodies without an answer")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
