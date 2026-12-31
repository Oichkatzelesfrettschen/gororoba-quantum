"""One score from the height and the blur width of a map peak, against the PO175 map rule on unread sector 86 maps.

The record is PREDICTIONS-po175-height-width.md beside this file.

    places --calib CALIB                      the map places of each band, places.tsv.gz and places.json
    read --calib CALIB --strip DIR --band B   every place, bare and planted; read-B.tsv.gz
    fit                                       the score and its cutoffs from the old band; score.json
    rehearse                                  the verdict's own steps on the old band, printed
    judge                                     the verdict on the new bands; verdict.json
    stars --strip DIR                         the star profile of the old strip; star-profile.json
    noise --calib CALIB                       the same readings on white noise; read-noise.tsv.gz and noise.json
    check                                     recompute the records from the retained tables

--calib holds wider86-bins.npz and --strip is a row strip of tess_ffi_strips.py.  Every record lives in
blind-s19-ccd3/po175-height-width, which also holds known-bodies-86.tsv (known_bodies_ccd.py) and the places of those
bodies seen from TESS every 12 hours (JPL Horizons), known-body-paths-86.tsv.  Work runs through parallel.py.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_map_null as mn  # noqa: E402
import po175_peak_shape as shape  # noqa: E402
import po175_sector as ps  # noqa: E402
import po175_sector86_null as s86  # noqa: E402

OUT = HERE / "blind-s19-ccd3" / "po175-height-width"
# One-based detector rows of each band.  The old band is read; the two others are not.
BANDS = {"old": (1470, 1717), "low": (1, 1469), "high": (1718, 2048)}
NEW = ("low", "high")
COLUMNS = (45, 2092)
# Accepted frames, all frames and live bins of sector 86 camera 1 CCD 4, known from the old strip.
FRAMES = {
    "frames": 11207,
    "accepted": 7378,
    "bins_with_data": 152,
    "frame_list_sha256": "8ee2ffb8093b742ec5016221e7c6b35f8781461742d9c24948270d133b3202b4",
}
SHIFTS = np.vstack([[0.0, 0.0], s86.OFFSETS_86])
# First and last bin time of the sector, BTJD, with a margin of half a day.
TIMES = (3635.8, 3663.4)
# Room in px for the light of a body around its path.
BODY_PX = 5.0
# A source shaped like a star: the core and its share of the light from star-blur.json, and a wing that fits the median
# profile of 56 isolated stars of the old strip.  Its rows carry the core's sigma as blur.
STAR_CORE, STAR_SHARE, STAR_WING = 0.71, 0.74, 1.6
# Light of the planted stars, e/s, by turns.  Each place also takes a Gaussian with the light of the core alone.
FLUXES = (0.9, 1.2)
BLURS = shape.BLURS
# Sources lie within this distance of the center on either axis, clear of the control maps, which begin at 3 px.
PLANT_HALF = 2.0
# A planted source counts as recovered when a rule passes a peak within this distance of it.
FOUND_PX = 2.0
RULES = ("map_rule", "height", "joint")
PAIRS = (("joint", "map_rule"), ("joint", "height"), ("height", "map_rule"))
# Sides of the resampled blocks in px.  One place reads 135 px of columns, so every side is wider than that.
BLOCKS = {"squares": (240, 240), "columns": (240, 4096), "rows": (4096, 240)}
RESAMPLES = 4000
# The ratio of a draw in which only the first rule passes a bare map: finite, so that the percentiles are.
NO_BASE = 1e6
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-29T193521Z.json"
SEEDS = {"blocks": f"{DRAW}#5", "noise": f"{DRAW}#6"}
# Most recovery the score may lose at the frozen cutoff.
RECOVERY_LOSS = 0.05
# Widths in px added to every planted star by the descriptive record.
WIDER = (0.0, 0.05, 0.1, 0.2)
# Edges of its bins of height; the last holds every higher peak.
HEIGHT_BINS = (2.75, 3.0, 3.25, 3.6, 99.0)
# White noise of unit spread: at this flux the found sources have a median height of 3.45, against 3.66 on the sky.
NOISE_MAPS, NOISE_FLUX, NOISE_BLUR = 960, 1.0, 0.80
# Maxima from this height up enter the pairs of equal height.
LEAST_HEIGHT = 2.75
# Edges in px of the rings of the star profile, and the peak flux of the stars it takes (po175_peak_shape.STAR_FLUX).
RINGS = (0.0, 0.35, 0.7, 1.05, 1.4, 1.75, 2.1, 2.6, 3.2, 4.0, 5.0)


def body_paths() -> list[np.ndarray]:
    """The detector (column, row) of every known slow body at steps of 3 hours through the sector."""
    with (OUT / "known-body-paths-86.tsv").open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    steps = np.arange(TIMES[0], TIMES[1], 0.125)
    paths = []
    for name in dict.fromkeys(r["name"] for r in rows):
        path = np.array([(r["btjd"], r["column"], r["row"]) for r in rows if r["name"] == name], float)
        paths.append(np.stack([np.interp(steps, path[:, 0], path[:, k]) for k in (1, 2)], 1))
    return paths


def body_near(center: tuple[int, int], box: s86.Box, path: np.ndarray) -> bool:
    """Whether the body stands, at any time of the sector, on a raw pixel that one of the 65 maps of this center reads
    at any time."""
    low, high = box.track.min(0), box.track.max(0)
    reach = (high - low) / 2 + mn.RAW_HALF + BODY_PX
    at = np.asarray(s86.BOX_CORNER) + (low + high) / 2 + np.asarray(center) + SHIFTS
    return bool((np.abs(at[:, None] - path[None]) <= reach).all(2).any())


def band_places(box: s86.Box, paths: list[np.ndarray], band: str) -> tuple[list[tuple[int, int]], int]:
    """The centers of a band that no known body comes near, and how many centers the band holds in all."""
    first, last = BANDS[band]
    home = (s86.BOX_CORNER[0] - COLUMNS[0], s86.BOX_CORNER[1] - first)
    strip = s86.Strip(Path(), np.zeros(0, int), home, (last - first + 1, COLUMNS[1] - COLUMNS[0] + 1))
    every = s86.centers(strip, box)
    return [c for c in every if not any(body_near(c, box, p) for p in paths)], len(every)


def digest(centers: list[tuple[int, int]]) -> str:
    return hashlib.sha256(";".join(f"{x},{y}" for x, y in centers).encode()).hexdigest()


def refuse_once_open(what: str) -> None:
    if any((OUT / f"opened-{band}").exists() for band in NEW):
        raise SystemExit(f"a new band is open; {what} stay as they are")


def places_cmd(calib: Path) -> None:
    refuse_once_open("the places")
    box, _, _ = s86.load_box(calib)
    paths = body_paths()
    record, rows = {}, []
    for band, (first, last) in BANDS.items():
        kept, total = band_places(box, paths, band)
        record[band] = {"rows": [first, last], "centers": total, "kept": len(kept), "sha256": digest(kept)}
        rows += [{"strip": band, "cx": x, "cy": y} for x, y in kept]
    mn.write_rows(OUT / "places.tsv.gz", rows)
    ps.write_json(OUT / "places.json", record)
    print(json.dumps(record, indent=1))


def load_places(band: str) -> list[tuple[int, int]]:
    rows = [r for r in mn.read_table(OUT / "places.tsv.gz") if r["strip"] == band]
    centers = [(int(r["cx"]), int(r["cy"])) for r in rows]
    if digest(centers) != json.loads((OUT / "places.json").read_text())[band]["sha256"]:
        raise ValueError("the places are not the recorded ones")
    return centers


@dataclass
class Reader:
    """The map of one place as it is, and with a source planted, each through its own fit of the background."""

    strip: s86.Strip
    box: s86.Box
    scale: float
    band: str

    def reading(self, cube: np.ndarray) -> dict[str, Any]:
        images, by_gram = s86.filtered(cube, self.box.times)
        sector = ps.Sector(
            s86.SECTOR,
            cube,
            self.box.times,
            self.box.track,
            s86.registered_bins(self.box, images),
            s86.OFFSETS_86,
            None,
        )
        scored = ps.reproduce(sector, images, self.scale)
        mean, sd = scored["control_mean"], scored["control_sd"]
        raw, _, count = ps.map_scores(sector, images, np.zeros(2), self.scale)
        fit = ps.fit_peak((raw - mean) / sd)
        tops = np.array([ps.map_scores(sector, images, o, self.scale)[0].max() for o in s86.OFFSETS_86])
        reached = ps.reached(fit["zmax"], (tops - mean) / sd)
        bins = ps.map_support(sector, images, np.zeros(2), ps.GRID)
        held = mn.as_images(np.ascontiguousarray(images, dtype=np.float32))
        found = shape.readings(held, self.box.track, self.box.times, np.array(fit["peak"]), bins, (mean, sd))
        return {
            "height": fit["zmax"],
            "width": found["shape_width"],
            "misfit": found["shape_misfit"],
            "gx": fit["peak"][0],
            "gy": fit["peak"][1],
            "edge": int(fit["edge"]),
            "reached": reached,
            "passes": int(ps.passes(fit["edge"], reached)),
            "mean": mean,
            "sd": sd,
            "bins": count,
            "by_gram": by_gram,
        }

    def __call__(self, item: tuple[int, tuple[int, int]]) -> list[dict[str, Any]]:
        import blind_s19_cross_search as xs

        index, center = item
        cube = self.strip.cut(self.box, center)
        at = ps.placement(index + 1)[1] * (PLANT_HALF / ps.PLANT_HALF)
        flux, blur = FLUXES[index // len(BLURS) % len(FLUXES)], BLURS[index % len(BLURS)]
        sources = ((0.0, 0.0), (flux, STAR_CORE), (round(flux * STAR_SHARE, 3), blur))
        rows = []
        for flux, sigma in sources:
            here = cube
            parts = ((STAR_SHARE, STAR_CORE), (1 - STAR_SHARE, STAR_WING)) if sigma == STAR_CORE else ((1.0, sigma),)
            for part, width in parts if flux else ():
                here = xs.gaussian_inject(here, (self.box.track + at)[None], flux * part, width)
            head = {"strip": self.band, "cx": center[0], "cy": center[1], "flux": flux, "blur": sigma}
            head |= {"px": float(at[0]), "py": float(at[1])}
            try:
                found = self.reading(here)
                if not np.isfinite(list(found.values())).all():
                    raise ValueError("a reading is not finite")
                rows.append({**head, "failed": 0, **found})
            except ValueError, np.linalg.LinAlgError:
                rows.append({**head, "failed": 1, **dict.fromkeys(READ_KEYS, 0)})
        return rows


READ_KEYS = ("height", "width", "misfit", "gx", "gy", "edge", "reached", "passes", "mean", "sd", "bins", "by_gram")


def gate_strip(directory: Path, band: str) -> None:
    """The strip holds the band's rows and columns and the known counts of frames and bins.  No pixel is read."""
    (first, last), (left, right) = BANDS[band], COLUMNS
    held = json.loads((directory / "provenance.json").read_text())
    want = {"sector": s86.SECTOR, "camera": 1, "ccd": 4, "rows": [first, last], "columns": [left, right], **FRAMES}
    wrong = {k: held.get(k) for k, v in want.items() if held.get(k) != v}
    origin = json.loads((directory / "origin.json").read_text())
    if (origin["column0"], origin["row0"]) != (left, first):
        wrong["origin"] = origin
    size = np.load(directory / "cube.npy", mmap_mode="r").shape[1:]
    if size != (last - first + 1, right - left + 1):
        wrong["size"] = size
    if wrong:
        raise SystemExit(f"the strip is another one: {wrong}")


def unwritten(name: str) -> Path:
    if (OUT / name).exists():
        raise SystemExit(f"{name} exists; it is written once")
    return OUT / name


def read_cmd(calib: Path, directory: Path, band: str) -> None:
    import parallel

    target = unwritten(f"read-{band}.tsv.gz")
    if band != "old" and not (OUT / "score.json").exists():
        raise SystemExit("the score is not fixed")
    gate_strip(directory, band)
    box, _, _ = s86.load_box(calib)
    items = list(enumerate(load_places(band)))
    # The mark stays when a run ends early, so that a second look at a band takes a deliberate act.  load_strip looks
    # for finite pixels in every bin, so the mark comes before it.
    if band != "old":
        with (OUT / f"opened-{band}").open("x") as mark:
            mark.write(digest([center for _, center in items]) + "\n")
    strip = s86.load_strip(directory, box)
    start = time.perf_counter()
    rows = parallel.ordered_map(Reader(strip, box, ps.kappa(), band), items, min_items=2)
    mn.write_rows(target, [r for found in rows for r in found])
    print(f"{band}: {len(items)} places, {time.perf_counter() - start:.0f} s", flush=True)


@dataclass
class Noise:
    """Reader.reading on one box of white noise, bare and planted."""

    box: s86.Box
    seed: int
    scale: float

    def __call__(self, index: int) -> list[dict[str, Any]]:
        import blind_s19_cross_search as xs

        rng = np.random.default_rng([self.seed, index])
        cube = 100.0 + rng.standard_normal((len(self.box.times), *self.box.shape))
        at = ps.placement(index + 1)[1] * (PLANT_HALF / ps.PLANT_HALF)
        reader = Reader(s86.Strip(Path(), np.zeros(0, int), (0, 0), self.box.shape), self.box, self.scale, "noise")
        rows = []
        for flux in (0.0, NOISE_FLUX):
            here = xs.gaussian_inject(cube, (self.box.track + at)[None], flux, NOISE_BLUR) if flux else cube
            head = {"strip": "noise", "cx": index, "cy": 0, "flux": flux, "blur": NOISE_BLUR if flux else 0.0}
            rows.append({**head, "px": float(at[0]), "py": float(at[1]), "failed": 0, **reader.reading(here)})
        return rows


def noise_cmd(calib: Path) -> None:
    import parallel
    import qrng_seeds

    target = unwritten("read-noise.tsv.gz")
    box, _, _ = s86.load_box(calib)
    seed = qrng_seeds.resolve(SEEDS["noise"])[0]
    rows = parallel.ordered_map(Noise(box, seed, ps.kappa()), range(NOISE_MAPS), min_items=2)
    mn.write_rows(target, [r for found in rows for r in found])
    ps.write_json(OUT / "noise.json", noise_record())


@dataclass
class Table:
    """Columns of the bare maps and of the planted ones, in the same order of places."""

    bare: dict[str, np.ndarray]
    planted: dict[str, np.ndarray]
    failed: int
    places: int

    def take(self, keep: np.ndarray) -> Table:
        return Table({k: v[keep] for k, v in self.bare.items()}, {k: v[keep] for k, v in self.planted.items()}, 0, 0)

    def off_edge(self) -> np.ndarray:
        return (self.bare["edge"] == 0) & (self.bare["failed"] == 0)

    def found(self) -> np.ndarray:
        """Planted maps whose highest point is off the edge and at the source."""
        p = self.planted
        near = np.hypot(p["gx"] - p["px"], p["gy"] - p["py"]) <= FOUND_PX
        return near & (p["edge"] == 0) & (p["failed"] == 0)

    def values(self, rule: str, weight: float) -> tuple[np.ndarray, np.ndarray]:
        """The value of a rule on the bare and the planted maps, -inf where no cutoff can pass it.  The map rule gives
        1 and -inf.  A place without a reading counts against the joint score alone: it takes +inf there on the bare
        map, a false pass at every cutoff, and no rule recovers its source."""
        result = []
        for rows, able in ((self.bare, self.off_edge()), (self.planted, self.found())):
            if rule == "map_rule":
                result.append(np.where(able & (rows["passes"] == 1), 1.0, -np.inf))
            else:
                score = rows["height"] - (weight if rule == "joint" else 0.0) * rows["width"]
                result.append(np.where(able, score, -np.inf))
        if rule == "joint":
            result[0] = np.where(self.bare["failed"] != 0, np.inf, result[0])
        return result[0], result[1]


def table(rows: list[dict[str, Any]]) -> Table:
    """The bare and the planted reading of every place, for one kind of source.  A place where either failed is
    marked as failed in both."""
    bare = {(r["strip"], r["cx"], r["cy"]): r for r in rows if r["flux"] == 0}
    planted = {(r["strip"], r["cx"], r["cy"]): r for r in rows if r["flux"] > 0}
    if len(bare) + len(planted) != len(rows) or bare.keys() != planted.keys():
        raise ValueError("a place holds other than one bare and one planted reading")
    pairs = [(bare[k], planted[k]) for k in bare]
    names = [k for k in pairs[0][0] if k != "strip"]
    columns = [{k: np.array([pair[side][k] for pair in pairs]) for k in names} for side in (0, 1)]
    lost = np.maximum(columns[0]["failed"], columns[1]["failed"])
    for column in columns:
        column["failed"] = lost
    return Table(columns[0], columns[1], int(lost.sum()), len(pairs))


def kinds(bands: tuple[str, ...]) -> dict[str, list[dict[str, Any]]]:
    """The retained rows of the bands by kind of planted source, each with every bare map.  Every listed place has its
    three readings, and one that failed marks the place for both kinds."""
    rows = []
    for band in bands:
        held = mn.read_table(OUT / f"read-{band}.tsv.gz")
        places = {(r["cx"], r["cy"]) for r in held}
        if places != set(load_places(band)) or len(held) != 3 * len(places):
            raise ValueError(f"the table of band {band} holds other places than its list")
        if band in NEW and (OUT / f"opened-{band}").read_text().strip() != digest(load_places(band)):
            raise ValueError(f"band {band} was opened with another list of places")
        failed = {(r["cx"], r["cy"]) for r in held if r["failed"]}
        rows += [{**r, "failed": float((r["cx"], r["cy"]) in failed)} for r in held]
    return {
        "star": [r for r in rows if r["flux"] == 0 or r["blur"] == STAR_CORE],
        "gaussian": [r for r in rows if r["blur"] != STAR_CORE],
    }


def cutoff(planted: np.ndarray, weights: np.ndarray, wanted: float) -> float:
    """The highest cutoff at which the planted maps at or above it weigh at least the wanted sum."""
    order = np.argsort(-planted, kind="stable")
    reach = np.cumsum(weights[order])
    at = int(np.searchsorted(reach, wanted - 1e-9))
    if at >= len(order) or not np.isfinite(planted[order[at]]):
        return -np.inf
    return float(planted[order[at]])


def shares(held: Table, weight: float, cutoffs: dict[str, float] | None, times: np.ndarray) -> dict[str, list[float]]:
    """False-pass share and recovered share of each rule, places counted times.  Without cutoffs, height and joint
    take the cutoff at which they recover as many planted sources as the map rule does here."""
    result, wanted = {}, 0.0
    for rule in RULES:
        bare, planted = held.values(rule, weight)
        if rule == "map_rule":
            cut = 1.0
            wanted = float(times[planted >= cut].sum())
        else:
            cut = cutoff(planted, times, wanted) if cutoffs is None else cutoffs[rule]
        hit = (bare > -np.inf) & (bare >= cut), (planted > -np.inf) & (planted >= cut)
        result[rule] = [float(times[h].sum() / times.sum()) for h in hit]
    return result


def equal_height(held: Table) -> dict[str, float]:
    """The chance that a planted source is wider than a chance maximum of like height, by one-to-one pairs."""
    chance = [
        {"zmax": float(h), "width": float(w)}
        for h, w, ok in zip(held.bare["height"], held.bare["width"], held.off_edge(), strict=True)
        if ok and h >= LEAST_HEIGHT
    ]
    planted = [
        {"zmax": float(h), "width": float(w)}
        for h, w, ok in zip(held.planted["height"], held.planted["width"], held.found(), strict=True)
        if ok and h >= LEAST_HEIGHT
    ]
    if len(planted) < len(chance):
        chance = chance[: len(planted)]
    twins = shape.paired(chance, planted)
    a, b = (np.array([r["width"] for r in rows]) for rows in (chance, twins))
    n = len(a)
    band = 1.96 * float(np.sqrt((2 * n + 1) / (12 * n * n)))
    return {
        "pairs": n,
        "area": shape.area(a, b),
        "no_difference_low": 0.5 - band,
        "no_difference_high": 0.5 + band,
        "median_width_chance": float(np.median(a)),
        "median_width_planted": float(np.median(b)),
    }


def width_weight(held: Table) -> float:
    """The width that offsets one unit of height: minus the ratio of the two slopes of a logistic regression that tells
    planted sources from the off-edge maxima of bare maps."""
    from scipy.optimize import minimize

    sides = ((held.bare, held.off_edge(), -1.0), (held.planted, held.found(), 1.0))
    x = np.concatenate([np.stack([r["height"][k], r["width"][k]], 1) for r, k, _ in sides])
    sign = np.concatenate([np.full(int(k.sum()), value) for _, k, value in sides])
    middle, spread = x.mean(0), x.std(0)
    scaled = np.column_stack([np.ones(len(x)), (x - middle) / spread])

    def loss(p: np.ndarray) -> tuple[float, np.ndarray]:
        margin = sign * (scaled @ p)
        chance = 1.0 / (1.0 + np.exp(np.clip(margin, -500, 500)))
        return float(np.logaddexp(0.0, -margin).sum()), -(scaled * (sign * chance)[:, None]).sum(0)

    fit = minimize(loss, np.zeros(3), jac=True, method="BFGS", options={"gtol": 1e-6})
    slopes = fit.x[1:] / spread
    if not slopes[0] > 0:
        raise ValueError("height does not tell planted sources from chance maxima")
    return float(-slopes[1] / slopes[0])


def cutoffs_at(held: Table, weight: float) -> dict[str, float]:
    """The cutoffs at which height and joint recover as many planted sources as the map rule does on these maps."""
    ones = np.ones(len(held.bare["height"]))
    wanted = float((held.values("map_rule", weight)[1] >= 1.0).sum())
    return {rule: cutoff(held.values(rule, weight)[1], ones, wanted) for rule in RULES[1:]}


def fit_record() -> dict[str, Any]:
    """The weight and the cutoffs from the star-like sources of the old band, and the same steps on each half of it,
    read on the other half."""
    arms = {name: table(rows) for name, rows in kinds(("old",)).items()}
    held = arms["star"]
    weight = round(width_weight(held), 3)
    cutoffs = {k: round(v, 3) for k, v in cutoffs_at(held, weight).items()}
    left = held.bare["cx"] < np.median(held.bare["cx"])
    halves = {}
    for name, keep in (("left", left), ("right", ~left)):
        fitted, other = held.take(keep), held.take(~keep)
        own = width_weight(fitted)
        read = shares(other, own, cutoffs_at(fitted, own), np.ones(int((~keep).sum())))
        halves[name] = {"weight": own, "read_on_the_other_half": read}
    ones = np.ones(len(left))
    off = held.off_edge()
    design = np.column_stack([np.ones(int(off.sum())), held.bare["height"][off]])

    def beside_height(name: str) -> np.ndarray:
        """What a straight line in height leaves of a column."""
        value = held.bare[name][off]
        return np.asarray(value - design @ np.linalg.lstsq(design, value, rcond=None)[0])

    return {
        "weight": weight,
        "cutoffs": cutoffs,
        "maps": held.places,
        "failed": held.failed,
        "old_band": {name: shares(arm, weight, cutoffs, ones) for name, arm in arms.items()},
        "halves": halves,
        "equal_height": {name: equal_height(arm) for name, arm in arms.items()},
        "median_width": {name: float(np.median(arm.planted["width"][arm.found()])) for name, arm in arms.items()},
        "width_correlation_at_fixed_height": {
            k: float(np.corrcoef(beside_height("width"), beside_height(k))[0, 1]) for k in ("mean", "sd")
        },
    }


def blocks(held: Table, size: tuple[int, int]) -> np.ndarray:
    """The block number of every place."""
    keys = np.stack(
        [(held.bare[k] - held.bare[k].min()) // side for k, side in zip(("cx", "cy"), size, strict=True)], 1
    )
    return np.asarray(np.unique(keys, axis=0, return_inverse=True)[1]).ravel()


@dataclass
class Replicate:
    """The frozen and the matched shares of one draw, given how often each block is drawn."""

    held: Table
    weight: float
    cutoffs: dict[str, float]
    member: np.ndarray

    def __call__(self, drawn: np.ndarray) -> dict[str, dict[str, list[float]]]:
        times = drawn[self.member].astype(float)
        cuts = {"frozen": self.cutoffs, "matched": None}
        return {kind: shares(self.held, self.weight, cut, times) for kind, cut in cuts.items()}


def resampled(held: Table, score: dict[str, Any], seed: int, size: tuple[int, int]) -> dict[str, Any] | None:
    """95 percent intervals of the ratios of false passes and of the recovery differences.  A block keeps its bare and
    planted maps together, and the matched cutoffs are found again in every draw."""
    import parallel

    member = blocks(held, size)
    count = int(member.max()) + 1
    if count < 2:
        return None
    rng = np.random.default_rng([seed, *size])
    found: dict[str, dict[str, list[float]]] = {k: {} for k in ("frozen", "matched")}
    draws = [np.bincount(rng.integers(0, count, count), minlength=count) for _ in range(RESAMPLES)]
    for replicate in parallel.ordered_map(Replicate(held, score["weight"], score["cutoffs"], member), draws):
        for kind, now in replicate.items():
            for one, other in PAIRS:
                above, below = now[one][0], now[other][0]
                ratio = above / below if below > 0 else NO_BASE if above > 0 else 1.0
                found[kind].setdefault(f"{one}_over_{other}", []).append(ratio)
                found[kind].setdefault(f"{one}_recovery_less_{other}", []).append(now[one][1] - now[other][1])
            for rule in RULES:
                found[kind].setdefault(f"{rule}_false_share", []).append(now[rule][0])
    limits = {
        kind: {k: [float(v) for v in np.percentile(values, (2.5, 97.5))] for k, values in by.items()}
        for kind, by in found.items()
    }
    return {"blocks": count, **limits}


def arm_record(rows: list[dict[str, Any]], score: dict[str, Any], seed: int) -> dict[str, Any]:
    """The three rules on the bare maps and one kind of planted source: shares, intervals and the conditions."""
    held = table(rows)
    weight, cutoffs, ones = score["weight"], score["cutoffs"], np.ones(len(held.bare["height"]))
    measured = {kind: shares(held, weight, cuts, ones) for kind, cuts in (("matched", None), ("frozen", cutoffs))}
    tried = {name: resampled(held, score, seed, size) for name, size in BLOCKS.items()}
    spread = {name: found for name, found in tried.items() if found is not None}

    def end(kind: str, key: str, side: int) -> float:
        """The outermost end of the intervals over the block shapes."""
        ends = [found[kind][key][side] for found in spread.values()]
        return float(max(ends) if side else min(ends))

    planted = held.planted["flux"]
    return {
        "places": held.places,
        "failed": held.failed,
        "measured": measured,
        "false_passes": {k: {r: round(v[0] * len(ones)) for r, v in by.items()} for k, by in measured.items()},
        "intervals": spread,
        "by_flux": {
            f"{f:g}": shares(held.take(planted == f), weight, cutoffs, ones[planted == f]) for f in np.unique(planted)
        },
        "equal_height": equal_height(held),
        "median_height_off_edge": float(np.median(held.bare["height"][held.off_edge()])),
        "beats_map_rule": end("matched", "joint_over_map_rule", 1) < 1,
        "beats_height": end("matched", "joint_over_height", 1) < 1,
        "cutoff_carries": end("frozen", "joint_over_map_rule", 1) < 1
        and end("frozen", "joint_recovery_less_map_rule", 0) > -RECOVERY_LOSS,
    }


def verdict_record(bands: tuple[str, ...] = NEW) -> dict[str, Any]:
    """The verdict on the star-like sources; the Gaussian ones are read beside them."""
    import qrng_seeds

    score = json.loads((OUT / "score.json").read_text())
    ps.compare(mn.finite(fit_record()), score, "score", ps.TABLE_TOLERANCE)
    seed, _, _ = qrng_seeds.resolve(SEEDS["blocks"])
    arms = {name: arm_record(rows, score, seed) for name, rows in kinds(bands).items()}
    star = arms["star"]
    by_band = {}
    for band in bands:
        one = table(kinds((band,))["star"])
        by_band[band] = shares(one, score["weight"], score["cutoffs"], np.ones(len(one.bare["height"])))
    lower = star["beats_map_rule"] and star["beats_height"]
    return {
        **seeded("blocks", seed),
        **arms,
        "by_band": by_band,
        "verdict": "lower" if lower else "not shown",
    }


def seeded(name: str, seed: int) -> dict[str, Any]:
    import qrng_seeds

    script = "docs/evidence/tess-tglc-star-model/po175_height_width.py"
    record = qrng_seeds.seed_record(script, "SEEDS", f"po175-height-width-{name}", SEEDS[name])
    return {"seed": seed, "seed_source": record}


def noise_record() -> dict[str, Any]:
    import qrng_seeds

    held = table(mn.read_table(OUT / "read-noise.tsv.gz"))
    score = json.loads((OUT / "score.json").read_text())
    ones = np.ones(len(held.bare["height"]))
    return {
        **seeded("noise", qrng_seeds.resolve(SEEDS["noise"])[0]),
        "maps": held.places,
        "equal_height": equal_height(held),
        "matched": shares(held, score["weight"], None, ones),
    }


def descriptive_record() -> dict[str, Any]:
    """Readings made after the verdict, which change none.  False passes at equal recovery were every planted star
    of the new maps wider by a fixed amount at the height it has, and the chance that a planted source is wider than a
    chance maximum within bins of height, on the sky and on white noise, for Gaussians of the same blur."""
    score = json.loads((OUT / "score.json").read_text())
    held = table(kinds(NEW)["star"])
    ones, width = np.ones(len(held.bare["height"])), held.planted["width"]
    passes = {}
    for added in WIDER:
        moved = Table(held.bare, {**held.planted, "width": width + added}, held.failed, held.places)
        found = shares(moved, score["weight"], None, ones)
        passes[f"{added:.2f}"] = {rule: round(share[0] * len(ones)) for rule, share in found.items()}
    by_height: dict[str, dict[str, Any]] = {}
    gaussian = table(kinds(NEW)["gaussian"])
    alike = gaussian.take(gaussian.planted["blur"] == NOISE_BLUR)
    noise = table(mn.read_table(OUT / "read-noise.tsv.gz"))
    for name, maps in (("sky", alike), ("white_noise", noise)):
        for low, high in itertools.pairwise(HEIGHT_BINS):
            sides = ((maps.bare, maps.off_edge()), (maps.planted, maps.found()))
            a, b = (r["width"][k & (r["height"] >= low) & (r["height"] < high)] for r, k in sides)
            error = float(np.sqrt((len(a) + len(b) + 1) / (12 * len(a) * len(b))))
            pair = {"chance": len(a), "planted": len(b), "area": shape.area(a, b), "error_without_difference": error}
            by_height.setdefault(f"{low:.2f}_to_{high:.2f}", {})[name] = pair
    height = held.planted["height"]
    like = held.found() & (height >= 3.2) & (height <= 3.8)
    return {
        "false_passes_by_added_px": passes,
        "wider_by_height": by_height,
        "median_height_of_found_sources": {
            name: float(np.median(maps.planted["height"][maps.found()]))
            for name, maps in (("sky_star", held), ("sky", alike), ("white_noise", noise))
        },
        "weight_fitted_on_the_new_maps": width_weight(held),
        "stars_of_height_3.2_to_3.8": int(like.sum()),
        "share_of_these_at_least_1.05_px_wide": float((width[like] >= 1.05).mean()),
    }


def star_model(radius: np.ndarray) -> np.ndarray:
    """The planted star's share of light per px^2 at a distance from its center."""
    parts = ((STAR_SHARE, STAR_CORE), (1 - STAR_SHARE, STAR_WING))
    return np.asarray(sum(k * np.exp(-(radius**2) / (2 * w * w)) / (2 * np.pi * w * w) for k, w in parts))


def stars_cmd(directory: Path) -> None:
    """The median profile of the isolated, unsaturated stars of the old strip (the choice of po175_peak_shape.star_blur)
    beside the planted star."""
    gate_strip(directory, "old")
    image = np.nanmedian(np.load(directory / "cube.npy", mmap_mode="r"), 0)
    y, x = np.mgrid[-5:6, -5:6]
    radii, values = [], []
    for j in range(6, image.shape[0] - 6):
        for i in range(6, image.shape[1] - 6):
            patch = image[j - 5 : j + 6, i - 5 : i + 6]
            top = image[j, i] - np.median(patch)
            if image[j, i] != patch.max() or not shape.STAR_FLUX[0] < top < shape.STAR_FLUX[1]:
                continue
            ring = patch.copy()
            ring[2:9, 2:9] = -np.inf
            if ring.max() - np.median(patch) > 0.05 * top:
                continue
            light = patch - np.median(np.concatenate([patch[0], patch[-1]]))
            core = np.clip(light[3:8, 3:8], 0, None)
            at = [float((core * axis[3:8, 3:8]).sum() / core.sum()) for axis in (x, y)]
            radii.append(np.hypot(x - at[0], y - at[1]).ravel())
            values.append((light / light.sum()).ravel())
    r, v = np.concatenate(radii), np.concatenate(values)
    rings = [(r >= a) & (r < b) for a, b in zip(RINGS, RINGS[1:], strict=False)]
    middle = np.array([np.median(r[k]) for k in rings])
    record = {
        "stars": len(radii),
        "radius_px": [round(float(m), 3) for m in middle],
        "share_per_px2": [round(float(np.median(v[k])), 4) for k in rings],
        "planted_star": [round(float(m), 4) for m in star_model(middle)],
    }
    ps.write_json(OUT / "star-profile.json", record)
    print(json.dumps(record, indent=1))


def check_cmd() -> None:
    done = []
    records = {"score": fit_record, "verdict": verdict_record, "noise": noise_record, "descriptive": descriptive_record}
    for name, record in records.items():
        if (OUT / f"{name}.json").exists():
            stored = json.loads((OUT / f"{name}.json").read_text())
            ps.compare(mn.finite(record()), stored, name, ps.TABLE_TOLERANCE)
            done.append(name)
    print("check passed:", ", ".join(done))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "command", choices=("places", "read", "fit", "rehearse", "judge", "noise", "stars", "descriptive", "check")
    )
    parser.add_argument("--calib", type=Path)
    parser.add_argument("--strip", type=Path)
    parser.add_argument("--band", choices=tuple(BANDS))
    args = parser.parse_args(argv)
    if args.command == "places":
        places_cmd(args.calib)
    elif args.command == "read":
        read_cmd(args.calib, args.strip, args.band)
    elif args.command == "stars":
        stars_cmd(args.strip)
    elif args.command == "noise":
        noise_cmd(args.calib)
    elif args.command == "descriptive":
        ps.write_json(OUT / "descriptive.json", descriptive_record())
        print((OUT / "descriptive.json").read_text())
    elif args.command == "fit":
        refuse_once_open("the score and its cutoffs")
        ps.write_json(OUT / "score.json", fit_record())
        print((OUT / "score.json").read_text())
    elif args.command == "rehearse":
        print(json.dumps(verdict_record(("old",)), indent=1))
    elif args.command == "judge":
        target = unwritten("verdict.json")
        ps.write_json(target, mn.finite(verdict_record()))
        print(target.read_text())
    else:
        check_cmd()


if __name__ == "__main__":
    main()
