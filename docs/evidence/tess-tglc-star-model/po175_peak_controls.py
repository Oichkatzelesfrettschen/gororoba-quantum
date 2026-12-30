"""Planted causes as high as the sector 59 peak, on source-free maps where no flag fires before the plant.

The record is PREDICTIONS-po175-peak-controls.md beside this file.  po175_map_null.py left the star residual, outside
structure and static structure open, since its plants never reached the height of the peak.  Here each cause is planted
with the flux that brings the read point to the peak's own z, and the question is how often a cause of that height
looks as quiet as the peak does.

    neighbor --calib DIR --wide DIR --out OUT [--shard I/N]   the rule with the crop filter on CCD 59-1-3
    plant --calib DIR --wide DIR --out OUT --maps N           the planted causes at N quiet sites of 59-1-4
    bodies --out OUT                                          the brightness of the known distant bodies, from JPL
    judge --out OUT                                           peak-controls.json from the retained tables
    check --out OUT                                           recompute peak-controls.json

--calib and --wide hold the inputs of po175_sector.py.  The retained tables of po175_map_null.py are read from
blind-s19-ccd3/po175-map-null and are not written.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import dataclass, replace
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_map_null as mn  # noqa: E402
import po175_sector as ps  # noqa: E402

NULLS = HERE / "blind-s19-ccd3" / "po175-map-null"
TARGET, NEIGHBOR = "59-1-4", "59-1-3"
# The planted map reads the peak's z within this.
Z_TOLERANCE = 0.05
REFINE_STEPS = 60
FINEST = 1 / 32  # of a doubling: 2 percent in flux
# A cause that stays below the peak at this many times the flux of the brighter registered plant cannot reach it.
MAX_FLUX = 256 * ps.FLUXES[1]
# The step of the additive recurrence that orders the candidate maps; it draws no seed.
ORDER_STEP = float(ps.RECURRENCE[0])
# Sites are tried in batches of this many until enough are quiet.
BATCH = 104
# Each map is read at the peak's offset and at its mirror point, 8 px apart, which read no filtered pixel in common.
SIDES = (1, -1)
RIDGE_HALF = 5
# Cause: the reading that betrays it, and whether a high or a low value does.
READINGS = {
    "star": ("corr_flux", "high"),
    "jitter": ("corr_gradient", "high"),
    "few_stars": ("segment_min_ratio", "low"),
    "outside": ("local_max_ratio", "high"),
    "static": ("reversed_ratio", "high"),
    "row": ("row_width_px", "high"),
    "column": ("column_width_px", "high"),
}
CAUSES = {
    "star_residual": ("star", "jitter", "few_stars"),
    "outside_structure": ("outside",),
    "static_structure": ("static", "row", "column"),
}
REJECT_BELOW = 0.05
# One e-/s in the TESS band is magnitude 20.44 (TESS Instrument Handbook).  Distant bodies have the Sun's color or a
# redder one, V - T of 0.6 to 0.9; the limit in V takes the larger value.
ZERO_POINT = 20.44
V_MINUS_T = 0.9
SKY_DEG2 = 41252.96
# Bodies crowd toward the ecliptic; the track lies near 16 degrees from it, and the count is raised by this factor.
CROWDING = 5.0
PIXEL_ARCSEC = 21.1
SBDB = "https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=full_name,H,q&sb-class=TNO,CEN"


def neighbor_strip(strip: mn.Strip) -> mn.Strip:
    """The strip of a neighbor CCD with its crop in the frame its track was moved to.  po175_map_null.load moves the
    track of a neighbor to the origin and leaves the crop in the pixels of the target CCD."""
    if strip.target:
        raise ValueError("the target strip needs no move")
    x0, y0, x1, y1 = strip.crop
    margin = ps.CROP_MARGIN
    return replace(strip, crop=(-margin, -margin, x1 - x0 - margin, y1 - y0 - margin))


def neighbor_centers(strip: mn.Strip, work: mn.CropCenter) -> list[tuple[int, int]]:
    return [c for c in mn.lattice(strip.shape, strip.track, False) if work.fits(c)]


def neighbor_cmd(calib: Path, wide: Path, out: Path, shard: tuple[int, int]) -> None:
    import parallel

    strip = neighbor_strip(mn.load(calib, wide, NEIGHBOR))
    work = mn.CropCenter(strip, mn.published(59)[0], ps.kappa())
    centers = neighbor_centers(strip, work)
    chosen = centers[shard[0] :: shard[1]]
    start = time.perf_counter()
    rows = parallel.ordered_map(work, chosen, min_items=2)
    mn.write_rows(out / f"crop-{NEIGHBOR}-{shard[0]}of{shard[1]}.tsv.gz", rows)
    print(f"{NEIGHBOR}: {len(chosen)} of {len(centers)} centers, {time.perf_counter() - start:.0f} s", flush=True)


def patterns(here: mn.Scene, bins: np.ndarray, peak: np.ndarray) -> dict[str, np.ndarray]:
    """The flux of each cause over the bins, with a mean of one over the bins of the map.

    star and jitter follow the star light and its gradient under the track, in the map's own field: the residual of a
    star model errs in proportion to one or the other.  few_stars holds three passes of seven bins.
    """
    every = np.arange(len(here.track))
    xs, ys = mn.coordinates(here.track, every, peak, np.zeros(1))
    light = here.static[0][ys[0], xs[0]].astype(float) - float(np.median(here.static[0]))
    slope = here.static[1][ys[0], xs[0]].astype(float) - float(np.median(here.static[1]))
    few = np.zeros(len(every))
    for t in bins[[len(bins) // 4, len(bins) // 2, 3 * len(bins) // 4]]:
        few[max(t - 3, 0) : t + 4] = 1.0
    found = {
        "even": np.ones(len(every)),
        "star": np.maximum(light, 0.0),
        "jitter": np.maximum(slope, 0.0),
        "few_stars": few,
    }
    return {name: p / p[bins].mean() for name, p in found.items() if p[bins].sum() > 0}


def layouts(track: np.ndarray, peak: np.ndarray, side: int) -> dict[str, tuple[str, list[np.ndarray]]]:
    """Each cause: its flux pattern and the paths that carry it."""
    path = track + peak
    run = [float(k) for k in range(-RIDGE_HALF, RIDGE_HALF + 1)]
    return {
        "moving": ("even", [path]),
        "star": ("star", [path]),
        "jitter": ("jitter", [path]),
        "few_stars": ("few_stars", [path]),
        "outside": ("even", [path + [0.0, side * mn.OUTSIDE_PX]]),
        # Pixels that brighten when the track passes and again when the reversed track does.
        "static": ("even", [path, track[::-1] + peak]),
        "row": ("even", [path + [k, 0.0] for k in run]),
        "column": ("even", [path + [0.0, k] for k in run]),
    }


@dataclass
class Planted:
    """The planted causes at one site of a null map; a callable for parallel.py.  only_quiet
    stops after the unplanted reading."""

    strip: mn.Strip
    limits: dict[str, float | None]
    peak: np.ndarray
    goal: float
    scale: float
    only_quiet: bool

    def __call__(self, item: tuple[int, int, float, float, int]) -> list[dict[str, Any]]:
        cx, cy, mean, sd, side = item
        peak = side * self.peak
        work = mn.CropCenter(self.strip, np.zeros(0), self.scale)
        cube = self.strip.cube(work.box((cx, cy)))
        track, times = self.strip.track - self.strip.crop[:2], self.strip.times
        level = mn.frame_level(cube, times)
        static = mn.static_images(cube)
        # The filter of po175_sector.fields, redone only where a plant changes a pixel.
        filtered = ps.Filter(cube, times)

        def read(planted: np.ndarray) -> tuple[dict[str, Any], mn.Scene]:
            images = mn.as_images(np.ascontiguousarray(filtered(planted), dtype=np.float32))
            here = mn.Scene(images, track, times, static, *level, self.scale)
            reading = here.reading(np.zeros(2), peak)[0]
            return {**reading, "z": (reading["score"] - mean) / sd}, here

        plain, here = read(cube)
        fired = mn.flags(plain, self.limits)
        site = {"cx": cx, "cy": cy, "side": side}
        first = {**site, "cause": "none", "flux": 0.0, "steps": 0, "reached": 1}
        rows = [{**first, "quiet": int(not any(fired.values())), "flags": names(fired), **plain}]
        if self.only_quiet or not rows[0]["quiet"]:
            return rows
        _, bins = mn.map_values(here.images, track, np.arange(len(track)), np.zeros(2), self.scale)
        shapes = patterns(here, bins, peak)
        for cause, (pattern, paths) in layouts(track, peak, side).items():
            if pattern not in shapes:
                continue
            found = self.solve(read, cube, shapes[pattern], paths, plain["z"])
            rows.append({**site, "cause": cause, **found})
        return rows

    def solve(
        self, read: Any, cube: np.ndarray, pattern: np.ndarray, paths: list[np.ndarray], start: float
    ) -> dict[str, Any]:
        """The reading of one cause at the flux that gives the peak's height, or at the flux nearest to it."""
        readings: dict[float, dict[str, Any]] = {}

        def height(flux: float) -> float:
            planted = cube
            for path in paths:
                planted = mn.plant(planted, path, flux * pattern)
            readings[flux] = read(planted)[0]
            return float(readings[flux]["z"])

        first = ps.FLUXES[0] * max(self.goal - start, 0.5) / 4.0
        flux, reached = find_flux(height, first, start, self.goal)
        reading = readings[flux]
        fired = mn.flags(reading, self.limits)
        out = {"flux": flux, "steps": len(readings), "reached": int(reached), "quiet": int(not any(fired.values()))}
        return {**out, "flags": names(fired), **reading}


def names(fired: dict[str, bool | None]) -> str:
    return ",".join(sorted(name for name, value in fired.items() if value)) or "-"


def ordered(count: int) -> list[int]:
    """0 to count - 1 in the order of an additive recurrence, which spreads any prefix over the whole lattice."""
    return [int(k) for k in np.argsort(np.modf(np.arange(1, count + 1) * ORDER_STEP)[0], kind="stable")]


def plant_cmd(calib: Path, wide: Path, out: Path, maps: int) -> None:
    import parallel

    strip = mn.load(calib, wide, TARGET)
    nulls = mn.tables(NULLS, "crop")[TARGET]
    peak, goal = mn.published_peak(59)
    sites = [(r, side) for side in SIDES for r in nulls]
    items = [
        (int(r["cx"]), int(r["cy"]), r["mean"], r["sd"], side) for r, side in (sites[k] for k in ordered(len(sites)))
    ]
    first = Planted(strip, mn.thresholds(nulls), peak, goal, ps.kappa(), True)
    start = time.perf_counter()
    plain: list[dict[str, Any]] = []
    while sum(r["quiet"] for r in plain) < maps and len(plain) < len(items):
        batch = items[len(plain) : len(plain) + BATCH]
        plain += [found[0] for found in parallel.ordered_map(first, batch, min_items=2)]
    quiet = [item for item, row in zip(items, plain, strict=False) if row["quiet"]][:maps]
    print(
        f"{sum(r['quiet'] for r in plain)} of {len(plain)} sites quiet, {time.perf_counter() - start:.0f} s", flush=True
    )
    if len(quiet) < maps:
        raise SystemExit("too few quiet sites")
    rows = parallel.ordered_map(replace(first, only_quiet=False), quiet, min_items=2)
    mn.write_rows(out / "plants.tsv.gz", [row for found in rows for row in found])
    mn.write_rows(out / "unplanted.tsv.gz", plain)
    print(f"{len(quiet)} sites, {time.perf_counter() - start:.0f} s", flush=True)


def read_plants(path: Path) -> list[dict[str, Any]]:
    import csv
    import gzip

    with gzip.open(path, "rt", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    return [{k: v if k in ("cause", "flags") else float(v) for k, v in row.items()} for row in rows]


def as_quiet(value: float, at_peak: float, side: str) -> bool:
    """Whether a planted cause betrays itself no more than the peak does.  A missing reading betrays nothing."""
    if not np.isfinite(value):
        return True
    return value <= at_peak if side == "high" else value >= at_peak


def find_flux(height: Any, first: float, start: float, goal: float) -> tuple[float, bool]:
    """The flux where height(flux) lies within Z_TOLERANCE of goal, and whether one exists up to MAX_FLUX.

    The scan doubles from first.  Without a crossing it reads four fluxes per doubling, since z falls again once the
    filter takes a bright plant for background.  It then halves every interval whose higher end plus its own change
    of z would reach the goal, down to FINEST of a doubling.  A crossing is then closed by
    false position with a share held in 0.1 to 0.9, for at most REFINE_STEPS steps."""
    if start >= goal - Z_TOLERANCE:
        raise ValueError("the read point has the height before any plant")
    scan = [(0.0, start)]
    flux = first
    while scan[-1][1] < goal - Z_TOLERANCE and scan[-1][0] < MAX_FLUX:
        scan.append((flux, height(flux)))
        flux = min(2.0 * flux, MAX_FLUX)
    if scan[-1][1] < goal - Z_TOLERANCE:
        known = dict(scan)
        for f in np.geomspace(first, MAX_FLUX, 4 * int(np.ceil(np.log2(MAX_FLUX / first))) + 1)[1:-1]:
            known[float(f)] = height(float(f))
        todo = list(pairwise(sorted(f for f in known if f > 0)))
        while todo and max(known.values()) < goal - Z_TOLERANCE:
            low, high = todo.pop()
            ends = known[low], known[high]
            if max(ends) + abs(ends[0] - ends[1]) < goal - Z_TOLERANCE or np.log2(high / low) <= FINEST:
                continue
            middle = float(np.sqrt(low * high))
            known[middle] = height(middle)
            todo += [(low, middle), (middle, high)]
        scan = list(known.items())
    scan.sort()
    over = next((i for i, (_, z) in enumerate(scan) if z >= goal - Z_TOLERANCE), None)
    if over is None:
        return max(scan[1:], key=lambda s: s[1])[0], False
    (low, low_z), (high, high_z) = scan[over - 1], scan[over]
    if abs(high_z - goal) <= Z_TOLERANCE:
        return high, True
    for _ in range(REFINE_STEPS):
        middle = low + (high - low) * float(np.clip((goal - low_z) / (high_z - low_z), 0.1, 0.9))
        z = height(middle)
        if abs(z - goal) <= Z_TOLERANCE:
            return middle, True
        if z < goal:
            low, low_z = middle, z
        else:
            high, high_z = middle, z
    # A step in z holds the height inside it; the site counts as reached and is read just above the step.
    return high, True


def weigh(rows: list[dict[str, Any]], at_peak: dict[str, Any], cause: str) -> dict[str, Any]:
    """On how many sites one cause, at the flux that gives the peak's height, reads as quiet as the peak on its own
    reading.  A site where no flux gives the height is a site where the cause cannot make the peak."""
    key, side = READINGS[cause]
    own = [r for r in rows if r["cause"] == cause]
    reached = [r for r in own if r["reached"]]
    alike = sum(as_quiet(r[key], at_peak[key], side) for r in reached)
    interval = mn.wilson(alike / len(own), len(own))
    return {
        "reading": key,
        "at_peak": at_peak[key],
        "sites": len(own),
        "reach_the_height": len(reached),
        "median_reading": float(np.nanmedian([r[key] for r in reached])) if reached else None,
        "no_flag": int(sum(r["quiet"] for r in reached)),
        "like_the_peak": alike,
        "wilson_95": interval,
        "verdict": "rejected" if interval[1] < REJECT_BELOW else "undecided",
    }


def chance(target: list[dict[str, Any]], neighbor: list[dict[str, Any]], z: float) -> dict[str, Any]:
    """The chance of a maximum as high as the peak, off the edge, with the crop maps of both CCDs of sector 59."""
    pooled = [*target, *neighbor]
    count = sum(not r["edge"] and r["zmax"] >= z for r in pooled)
    share = count / len(pooled)
    upper = mn.wilson(share, len(pooled))
    three = {"share": 1 - (1 - share) ** mn.SECTORS_READ, "upper": 1 - (1 - upper[1]) ** mn.SECTORS_READ}
    verdict = "rejected" if three["upper"] < mn.NOISE_LEVEL else "undecided"
    return {
        "maps": [len(target), len(neighbor)],
        "reaching": [sum(not r["edge"] and r["zmax"] >= z for r in part) for part in (target, neighbor)],
        "share": share,
        "wilson_95": upper,
        "chance_in_three_sectors": three,
        "verdict": verdict,
    }


def bodies_cmd(out: Path) -> None:
    """The distant bodies of the JPL small-body database: V at opposition and perihelion, the brightest each gets."""
    import urllib.request
    from datetime import UTC, datetime

    with urllib.request.urlopen(SBDB, timeout=120) as answer:  # noqa: S310
        found = json.loads(answer.read())
    kept = [(float(h), float(q)) for _, h, q in found["data"] if h is not None and q is not None]
    # Reduced magnitude H + 5 log10(q (q - 1)), without a phase term.
    brightest = np.array([h + 5 * np.log10(q * (q - 1)) for h, q in kept if q > 5.0])
    limits = [float(v) for v in np.arange(18.0, 23.01, 0.25)]
    record = {
        "url": SBDB,
        "utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "bodies": len(found["data"]),
        "used": len(brightest),
        "counts_by_v": {f"{v:.2f}": int((brightest <= v).sum()) for v in limits},
    }
    ps.write_json(out / "distant-bodies.json", record)
    print(json.dumps(record, indent=1))


def body_rate(out: Path, flux: float) -> dict[str, Any]:
    """A bound on the chance that an unrelated distant body as bright as the peak lies in one map."""
    counts = json.loads((out / "distant-bodies.json").read_text())["counts_by_v"]
    faintest = ZERO_POINT - 2.5 * float(np.log10(flux)) + V_MINUS_T
    limit = min((v for v in counts if float(v) >= faintest), key=float)
    area = (2 * ps.MAP_HALF * PIXEL_ARCSEC / 3600) ** 2
    return {
        "flux": flux,
        "v_limit": float(limit),
        "bodies_on_the_sky": counts[limit],
        "bodies_in_one_map": counts[limit] / SKY_DEG2 * CROWDING * area,
    }


def judge(out: Path) -> dict[str, Any]:
    rows = read_plants(out / "plants.tsv.gz")
    unplanted = read_plants(out / "unplanted.tsv.gz")
    kept = json.loads((NULLS / "peak.json").read_text())["readings"]["crop"]
    weighed = {cause: weigh(rows, kept, cause) for cause in READINGS}
    verdicts = {
        name: "rejected" if all(weighed[c]["verdict"] == "rejected" for c in parts) else "undecided"
        for name, parts in CAUSES.items()
    }
    moving = [r for r in rows if r["cause"] == "moving" and r["reached"]]
    place = {}
    for key in sorted({reading for reading, _ in READINGS.values()} | {"gap_share", "corr_level"}):
        values = np.array([r[key] for r in moving])
        values = values[np.isfinite(values)]
        place[key] = {"at_peak": kept[key], "share_at_or_below": float((values <= kept[key]).mean())}
    neighbor = mn.tables(out, "crop")[NEIGHBOR]
    target = mn.tables(NULLS, "crop")[TARGET]
    high = chance(target, neighbor, kept["z"])
    flux = float(np.median([r["flux"] for r in moving]))
    body = body_rate(out, flux)
    return {
        "z": kept["z"],
        "quiet_before_the_plant": {
            "sites": len(unplanted),
            "quiet": int(sum(r["quiet"] for r in unplanted)),
        },
        "causes": weighed,
        "verdicts": verdicts,
        "moving_source": {
            "maps": len(moving),
            "no_flag": int(sum(r["quiet"] for r in moving)),
            "median_flux": flux,
            "peak_among_moving_sources": place,
        },
        "chance_maximum": high,
        "unrelated_body": {**body, "chance_maxima_per_body": high["share"] / body["bodies_in_one_map"]},
        "neighbor_pass_rate": {
            "maps": len(neighbor),
            "passes": int(sum(r["passes"] for r in neighbor)),
            "wilson_95": mn.wilson(float(np.mean([r["passes"] for r in neighbor])), len(neighbor)),
        },
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for command, inputs in (
        ("neighbor", True),
        ("plant", True),
        ("bodies", False),
        ("judge", False),
        ("check", False),
    ):
        one = commands.add_parser(command)
        for name in ("calib", "wide", "out") if inputs else ("out",):
            one.add_argument(f"--{name}", type=Path, required=True)
        if command == "neighbor":
            one.add_argument("--shard", type=mn.shard_of, default=(0, 1))
        if command == "plant":
            one.add_argument("--maps", type=int, required=True)
    args = parser.parse_args(argv)
    if args.command == "neighbor":
        neighbor_cmd(args.calib, args.wide, args.out, args.shard)
    elif args.command == "plant":
        plant_cmd(args.calib, args.wide, args.out, args.maps)
    elif args.command == "bodies":
        bodies_cmd(args.out)
    elif args.command == "judge":
        record = mn.finite(judge(args.out))
        ps.write_json(args.out / "peak-controls.json", record)
        print(json.dumps({**record["verdicts"], "chance_maximum": record["chance_maximum"]["verdict"]}, indent=1))
    else:
        stored = json.loads((args.out / "peak-controls.json").read_text())
        ps.compare(mn.finite(judge(args.out)), stored, "peak-controls", ps.TABLE_TOLERANCE)
        print("check passed")


if __name__ == "__main__":
    main()
