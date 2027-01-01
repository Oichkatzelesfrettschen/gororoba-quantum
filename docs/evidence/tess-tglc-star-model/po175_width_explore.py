"""Exploratory: the map widths of known bodies and of planted stars in fields read before.

Sector 19 camera 1 CCD 4 and sector 45 camera 1 CCD 3.  No verdict rests on these readings; they test the method of
po175_joint_width.py on real bodies and are named in its record among what was opened before.

    read --field DIR --sector 19|45 --work DIR     sums of every body and its planted stars, WORK/sums-SECTOR.npz
    controls --low86 DIR --old86 DIR --work DIR    the planted stars of the sector 59 bodies at empty places of sector
                                                   86, read before; WORK/sums-controls.npz and controls.json
    stars --old59 DIR --old86 DIR                  the star fits of both sectors on the old rows; stars-old.tsv and
                                                   stars-old.json
    wing --old59 DIR                               planted stars of 2003 VS2 with the star measured beside it after the
                                                   verdict, next to those it had; wing.json
    reserve --calib DIR --low59 DIR                the places of the joint score on the unread rows of sector 59 that
                                                   the read touches, by geometry alone; reserve.json
    report --field19 DIR --field45 DIR --work DIR  blind-s19-ccd3/po175-joint-width/exploratory.json

A field is the binned CCD of tess/ffi_field.py: flux.npy, time.npy, wcs.txt and bins.json.  WORK also keeps the JPL
Horizons answers and the star fits.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import sys
import time
import urllib.parse
import urllib.request
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_body_width as bw  # noqa: E402
import po175_joint_width as jw  # noqa: E402
import po175_sector as ps  # noqa: E402

# The JPL list of each field, the days of its path and the bodies read.  2011 UH413 is read in sector 45 although its
# orbit gives no place; the box of 2003 UP292 in sector 19 and that of 2007 XV50 in sector 45 leave the CCD.
FIELDS = {
    19: (
        "blind-s19-ccd/known-bodies.tsv",
        ("2019-11-24", "2019-12-28"),
        ("2003 VS2", "Chaos", "2010 WD81", "2018 RW137", "2003 YO179"),
    ),
    45: (
        "sector-45/known-bodies.tsv",
        ("2021-11-03", "2021-12-06"),
        ("2003 VS2", "Chaos", "2003 UP292", "2011 UH413", "2006 SX368", "2014 WO510"),
    ),
}
LOST = "2011 UH413"
KINDS = ((0.3, 0.0), (0.5, 0.0), (0.7, 0.0), (1.0, 0.0), (1.4, 0.0), (1.0, 0.3), (1.0, 0.5), (1.0, 0.8))
PLAIN, EXPECTED, BLURRED = range(5), 3, {"0.3": 5, "0.5": 6, "0.8": 7}
ROUNDS = 6
CONTROL_LIGHTS, CONTROL_PLACES = (0.7, 1.0, 1.4, 2.0, 2.8), 30


def path_of(field: Path, work: Path, command: str, days: tuple[str, str]) -> Any:
    """The detector (column, row) of a body seen from TESS, by the WCS of the field."""
    from astropy.io import fits
    from astropy.wcs import WCS
    from scipy.interpolate import CubicSpline

    name = command.strip(";").replace("=", "_").replace(" ", "_")
    cache = work / f"{name}-{days[0]}.json"
    if not cache.exists():
        query = {
            "format": "json",
            "COMMAND": f"'{command}'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "OBSERVER",
            "CENTER": "'500@-95'",
            "START_TIME": f"'{days[0]}'",
            "STOP_TIME": f"'{days[1]}'",
            "STEP_SIZE": "'12 h'",
            "QUANTITIES": "'1'",
            "ANG_FORMAT": "DEG",
            "CSV_FORMAT": "YES",
            "EXTRA_PREC": "YES",
            "CAL_FORMAT": "JD",
        }
        url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(query)
        request = urllib.request.Request(url, headers={"User-Agent": "tess-known-bodies/1"})
        with urllib.request.urlopen(request, timeout=300) as answer:
            cache.write_bytes(answer.read())
        time.sleep(1)
    text = json.loads(cache.read_text())["result"]
    if "TESS (spacecraft) (-95)" not in text:
        raise ValueError(f"no path from TESS for {command}")
    lines = [x.split(",") for x in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        wcs = WCS(fits.Header.fromstring((field / "wcs.txt").read_text()))
        at = wcs.all_world2pix(np.array([[float(x[3]), float(x[4])] for x in lines]), 1, quiet=True)
    return CubicSpline(np.array([float(x[0]) for x in lines]) - 2457000, at)


def strip_of(field: Path) -> bw.Strip:
    """The whole CCD as a strip.  Its frames are not kept by bin, so the parts of a bin divide its 3 hours evenly."""
    if not (field / "cube.npy").exists():
        (field / "cube.npy").symlink_to("flux.npy")
    record = json.loads((field / "bins.json").read_text())
    data = np.load(field / "cube.npy", mmap_mode="r")
    live = np.array([k for k in range(len(data)) if np.isfinite(data[k, 1000:1040, 500:1500]).any()])
    times = np.load(field / "time.npy")[live]
    parts = times[:, None] + ((np.arange(bw.PARTS) + 0.5) / bw.PARTS - 0.5) / 8
    corner = np.array([record["columns"][0], record["rows"][0]])
    return bw.Strip(field, live, times, parts, corner, np.array([data.shape[2], data.shape[1]]))


def known_of(field: Path, work: Path, sector: int) -> tuple[bw.Strip, dict[str, bw.Body], list[str]]:
    table, days, wanted = FIELDS[sector]
    strip, fits = strip_of(field), work / f"stars-{sector}.json"
    if not fits.exists():
        loads = mock.patch.object(bw, "load_strip", return_value=strip)
        with loads, mock.patch.object(bw.hw, "gate_strip"):
            fits.write_text(json.dumps(bw.StarFits([])(("field", field))))
    stars = json.loads(fits.read_text())
    column, row, core, share = (np.array([s[k] for s in stars]) for k in ("column", "row", "core", "share"))
    known = {}
    with (HERE / table).open(newline="") as handle:
        for body in csv.DictReader(handle, delimiter="\t"):
            if body["on_science_pixels"] == "true":
                at = path_of(field, work, body["horizons_command"], days)
                x, y = at(strip.times).mean(0)
                near = np.hypot(column - x, row - y) < bw.NEAR_STARS
                star = float(np.median(core[near])), float(np.median(share[near]))
                known[body["name"]] = bw.Body(body["name"], bw.flux_of(float(body["V"])), at, *star)
    return strip, known, [n for n in known if any(w in n for w in wanted)]


@dataclass
class Read:
    strip: bw.Strip
    known: dict[str, bw.Body]

    def __call__(self, item: tuple[str, tuple[int, int] | None]) -> np.ndarray:
        name, move = item
        body = self.known[name]
        cube, track, light = bw.cut(self.strip, body, move or (0, 0))
        if move is None:
            return bw.sums(cube, self.strip.times, track)[None]
        cubes = (bw.plant(cube, light, body.light * s, blur, body.core, body.share) for s, blur in KINDS)
        return np.stack([bw.sums(c, self.strip.times, track) for c in cubes])


def read_cmd(field: Path, work: Path, sector: int) -> None:
    import parallel

    strip, known, names = known_of(field, work, sector)
    paths = [b.at(strip.times) for b in known.values()]
    moves = {n: bw.places(strip, known[n], paths, bw.PLACES) for n in names}
    items = [(n, m) for n in names for m in (None, *moves[n])]
    found = iter(parallel.ordered_map(Read(strip, known), items, min_items=2))
    held = {}
    for name in names:
        held[f"body/{name}"] = next(found)[0].astype(np.float32)
        held[f"planted/{name}"] = np.stack([next(found) for _ in moves[name]]).astype(np.float32)
    bw.save_sums(work / f"sums-{sector}.npz", held)


def reading(body: np.ndarray, planted: np.ndarray) -> dict[str, Any]:
    """One body or stack beside its planted stars, and what a further blur would add."""
    stars = [[bw.measure(p) for p in planted[:, k]] for k in range(len(KINDS))]
    plain = [s for k in PLAIN for s in stars[k]]
    found = bw.compared(bw.measure(body), plain)
    blurred = {
        px: float(np.median([bw.compared(s, plain)["excess"] for s in stars[k] if s["whole"]]))
        for px, k in BLURRED.items()
    }
    return {**found, "expected_height": float(np.median([s["height"] for s in stars[EXPECTED]])), "blur_px": blurred}


def stacked(parts: list[tuple[float, np.ndarray, np.ndarray]]) -> dict[str, Any]:
    light = np.array([p[0] for p in parts])
    planted = [
        [
            bw.stack(np.stack([p[2][(k + r * b) % bw.PLACES, kind] for b, p in enumerate(parts)]), light)
            for kind in range(len(KINDS))
        ]
        for r in range(ROUNDS)
        for k in range(bw.PLACES)
    ]
    return reading(bw.stack(np.stack([p[1] for p in parts]), light), np.array(planted))


def report_cmd(fields: dict[int, Path], work: Path) -> None:
    parts: dict[tuple[int, str], tuple[float, np.ndarray, np.ndarray]] = {}
    record: dict[str, dict[str, Any]] = {"alone": {}, "stacks": {}}
    for sector, field in fields.items():
        _, known, names = known_of(field, work, sector)
        with np.load(work / f"sums-{sector}.npz") as held:
            for name in names:
                part = known[name].light, held[f"body/{name}"].astype(float), held[f"planted/{name}"].astype(float)
                record["alone"][f"{sector}:{name}"] = {"light": part[0], **reading(*part[1:])}
                if LOST not in name:
                    parts[sector, name] = part
    for label, sectors in (("sector_19", (19,)), ("sector_45", (45,)), ("both", (19, 45))):
        for suffix, left in (("", ""), ("_without_2003_VS2", "2003 VS2")):
            chosen = [p for (s, n), p in parts.items() if s in sectors and not (left and left in n)]
            record["stacks"][label + suffix] = {"bodies": len(chosen), **stacked(chosen)}
    ps.write_json(jw.OUT / "exploratory.json", record)
    print((jw.OUT / "exploratory.json").read_text())


@dataclass
class Later:
    """The path of a body of sector 59 in the days of sector 86."""

    at: Any
    days: float

    def __call__(self, times: Any) -> Any:
        return self.at(np.asarray(times) - self.days)


@dataclass
class Plant:
    strips: dict[str, bw.Strip]
    known: dict[str, bw.Body]

    def __call__(self, item: tuple[str, str, tuple[int, int]]) -> np.ndarray:
        band, name, move = item
        body, strip = self.known[name], self.strips[band]
        cube, track, light = bw.cut(strip, body, move)
        cubes = (bw.plant(cube, light, body.light * s, 0.0, body.core, body.share) for s in CONTROL_LIGHTS)
        return np.stack([bw.sums(c, strip.times, track) for c in cubes]).astype(np.float32)


def controls_record(held: dict[str, np.ndarray]) -> dict[str, Any]:
    """The stars on the low rows beside those on the old ones.  The error is a jackknife over the places of both."""
    record: dict[str, Any] = {"lights": list(CONTROL_LIGHTS), "places": CONTROL_PLACES}
    for name in jw.BODIES:
        low, old = ([[bw.measured(k) for k in place] for place in held[f"{b}/{name}"]] for b in ("low", "old"))
        found = {}
        for k, scale in enumerate(CONTROL_LIGHTS[1:4], 1):

            def shift(these: list, those: list, k: int = k) -> float:
                pool = [s for place in those for s in place]
                return float(np.mean([bw.compared(p[k], pool)["excess"] for p in these if p[k]["whole"]]))

            size = len(low)
            drops = [[shift(low[:j] + low[j + 1 :], old) for j in range(size)]]
            drops += [[shift(low, old[:j] + old[j + 1 :]) for j in range(size)]]
            found[str(scale)] = {
                "excess_low_beside_old": shift(low, old),
                "error": float(np.sqrt(sum((size - 1) * np.var(d) for d in drops))),
                "height_low": float(np.median([p[k]["height"] for p in low])),
                "height_old": float(np.median([p[k]["height"] for p in old])),
            }
        record[name] = found
    return record


def overlaps(
    strip: bw.Strip, known: dict[str, bw.Body], placed: list[tuple[str, tuple[int, int]]]
) -> list[dict[str, Any]]:
    """The boxes of planted stars that share pixels with the box of a body of sector 86, and the shared size."""
    found = []
    for name, move in placed:
        low, high, _, _ = bw.box_of(strip, known[name], move)
        for body in bw.BODIES["low"]:
            first, last, _, _ = bw.box_of(strip, bw.bodies()[body], (0, 0))
            shared = np.minimum(high, last) - np.maximum(low, first)
            if (shared > 0).all():
                found.append({"star": name, "body": body, "columns": int(shared[0]), "rows": int(shared[1])})
    return found


def controls_cmd(low: Path, old: Path, work: Path) -> None:
    import parallel

    strips = {"low": bw.load_strip(low), "old": bw.load_strip(old)}
    days = float(np.mean(strips["old"].times) - np.mean(np.arange(*jw.TIMES, 0.125)))
    known = {n: dataclasses.replace(b, at=Later(b.at, days)) for n, b in jw.bodies().items()}
    near = bw.paths_of(bw.bodies())
    items = [(b, n, m) for n in jw.BODIES for b in strips for m in bw.places(strips[b], known[n], near, CONTROL_PLACES)]
    found = parallel.ordered_map(Plant(strips, known), items, min_items=2)
    held = {
        f"{b}/{n}": np.stack([f for f, i in zip(found, items, strict=True) if i[:2] == (b, n)])
        for n in jw.BODIES
        for b in strips
    }
    bw.save_sums(work / "sums-controls.npz", held)
    record = controls_record({k: v.astype(float) for k, v in held.items()})
    record["boxes_over_a_body_box"] = overlaps(strips["low"], known, [(n, m) for b, n, m in items if b == "low"])
    ps.write_json(jw.OUT / "controls.json", record)


def quarters(rows: list[dict[str, float]]) -> dict[str, Any]:
    """The stars of each quarter of the columns: how many, and the medians of the core and the share of light."""
    found = {}
    for first in range(45, 2093, 512):
        part = [r for r in rows if first <= r["column"] < first + 512]
        medians = {k: float(np.median([r[k] for r in part])) for k in ("core", "share")}
        found[f"columns {first} to {first + 511}"] = {"stars": len(part), **medians}
    return found


def stars_cmd(strips: dict[str, Path]) -> None:
    with mock.patch.object(bw.hw, "gate_strip"):
        found = [bw.StarFits([])(("old", directory)) for directory in strips.values()]
    keys = ("sector", *found[0][0])
    rows = [(sector, *star.values()) for sector, stars in zip(strips, found, strict=True) for star in stars]
    ps.write_table(jw.OUT / "stars-old.tsv", keys, rows)
    ps.write_json(jw.OUT / "stars-old.json", {s: quarters(f) for s, f in zip(strips, found, strict=True)})


@dataclass
class Wing:
    """One place read twice: with the star that 2003 VS2 had, and with the one of these values."""

    strip: bw.Strip
    core: float
    share: float

    def __call__(self, move: tuple[int, int]) -> list[dict[str, float]]:
        body = jw.bodies()[jw.BRIGHTEST[3:]]
        cube, track, light = bw.cut(self.strip, body, move)
        stars = ((body.core, body.share), (self.core, self.share))
        return [bw.measure(bw.sums(bw.plant(cube, light, body.light, 0.0, *s), self.strip.times, track)) for s in stars]


def wing_cmd(old: Path) -> None:
    import parallel

    name = jw.BRIGHTEST[3:]
    star = json.loads((jw.OUT / "stars-59.json").read_text())[name]
    jw.gate_strip(old, "old")
    strip = bw.load_strip(old)
    moves = jw.moves_on(strip, (name,))[name]
    pairs = parallel.ordered_map(Wing(strip, star["core"], star["share"]), moves, min_items=2)
    record: dict[str, Any] = {"places": len(pairs), "whole": sum(bool(a["whole"] and b["whole"]) for a, b in pairs)}
    for key in ("width", "height"):
        apart = np.array([after[key] - before[key] for before, after in pairs])
        record[key] = {"change": float(apart.mean()), "error": float(apart.std(ddof=1) / len(apart) ** 0.5)}
    ps.write_json(jw.OUT / "wing.json", record)
    print(json.dumps(record, indent=1))


def reserve_cmd(calib: Path, low: Path) -> None:
    """The centers at which the joint score could be read on these rows along the path of 2018 PO175 in sector 59, and
    how many of them have a pixel in a box that the read opens.  A center counts where no listed body comes within
    BODY_PX of the pixels of its maps.  No pixel is read."""
    import po175_height_width as hw
    import po175_map_null as mn
    from blind_s19_cross_data import load_wcs
    from scipy.interpolate import CubicSpline

    strip, known = bw.load_strip(low), jw.bodies()
    table = ps.cached_horizons(calib, *ps.WINDOWS[59])
    sky = CubicSpline(table[:, 0], table[:, 1:3], extrapolate=False)(np.load(low / "time.npy"))
    pixels = load_wcs(low).all_world2pix(sky, 0)
    pixels = pixels[np.isfinite(pixels).all(1)]
    track = pixels - np.floor(pixels.min(0))
    half = (track.max(0) - track.min(0)) / 2 + mn.RAW_HALF + np.abs(mn.ALL_OFFSETS).max(0)
    every = np.array(mn.lattice((int(strip.size[1]), int(strip.size[0])), track, False))
    middle = strip.corner + (track.max(0) + track.min(0)) / 2 + every
    near = np.zeros(len(every), bool)
    for body in known.values():
        path = body.at(np.arange(*jw.TIMES, 0.125))
        near |= (np.abs(middle[:, None] - path[None]) <= half + hw.BODY_PX).all(2).any(1)
    middle = middle[~near]

    def touched(moves: list[tuple[str, tuple[int, int]]]) -> int:
        hit = np.zeros(len(middle), bool)
        for name, move in moves:
            a, b, _, _ = bw.box_of(strip, known[name], move)
            hit |= ((middle + half >= a + strip.corner) & (middle - half <= b - 1 + strip.corner)).all(1)
        return int(hit.sum())

    home = [(n, (0, 0)) for n in jw.BODIES]
    stars = {n: [(n, m) for m in held] for n, held in jw.moves_on(strip, jw.BODIES).items()}
    record = {
        "centers": len(every),
        "places": len(middle),
        "touched_by_the_bodies": touched(home),
        "touched_by_the_read": touched(home + stars[jw.BRIGHTEST[3:]]),
        "touched_were_all_stars_on_these_rows": touched(home + [m for held in stars.values() for m in held]),
    }
    ps.write_json(jw.OUT / "reserve.json", record)
    print(json.dumps(record, indent=1))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("read", "controls", "stars", "wing", "reserve", "report"))
    parser.add_argument("--work", type=Path, default=Path("work"))
    parser.add_argument("--sector", type=int, choices=tuple(FIELDS))
    for name in ("--field", "--field19", "--field45", "--low86", "--old86", "--calib", "--low59", "--old59"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    if args.command == "reserve":
        return reserve_cmd(args.calib, args.low59)
    if args.command == "wing":
        return wing_cmd(args.old59)
    if args.command == "stars":
        return stars_cmd({"59": args.old59, "86": args.old86})
    args.work.mkdir(parents=True, exist_ok=True)
    if args.command == "read":
        read_cmd(args.field, args.work, args.sector)
    elif args.command == "controls":
        controls_cmd(args.low86, args.old86, args.work)
    else:
        report_cmd({19: args.field19, 45: args.field45}, args.work)


if __name__ == "__main__":
    main()
