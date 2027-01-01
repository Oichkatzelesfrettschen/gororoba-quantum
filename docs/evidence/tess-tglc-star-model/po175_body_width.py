"""The blur width of known slow bodies in TESS sector 86, beside planted stars that move and smear as they do.

The record is PREDICTIONS-po175-body-width.md beside this file.

    stars --strip OLD --low LOW --high HIGH   the blur of isolated stars, clear of the bodies; stars.tsv and stars.json
    rehearse --strip OLD --calib CALIB    planted stars on the old band, the judgment on them, and 2018 PO175;
                                          sums-old.npz and rehearsal.json
    read --strip DIR --band low|high      the bodies of a new band and planted stars around them, once; sums-BAND.npz
    judge                                 verdict.json from the two new tables
    check                                 recompute the records from the retained sums

--strip is a row strip of tess_ffi_strips.py and --calib holds wider86-bins.npz.  Every record lives in
blind-s19-ccd3/po175-body-width.  The bodies, their magnitudes and their JPL paths are those of po175_height_width.py.
"""

from __future__ import annotations

import argparse
import csv
import gzip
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

import po175_height_width as hw  # noqa: E402
import po175_peak_shape as shape  # noqa: E402
import po175_sector as ps  # noqa: E402
import po175_sector86_null as s86  # noqa: E402

OUT = HERE / "blind-s19-ccd3" / "po175-body-width"
# The bodies of the stack, the brightest five on the new rows, by band.
BODIES = {
    "low": ("590218 (2011 UD63)", "470443 (2007 XV50)", "523620 (2007 RH283)", "15820 (1994 TB)"),
    "high": ("(2023 XA13)",),
}
ORDER = (*BODIES["low"], *BODIES["high"])
TARGET = "(2018 PO175)"
# Measured flux over that of a V magnitude, asteroid-calibration/RESULT.md.
FLUX_SCALE, ZERO, COLOR = 0.760, 20.44, 0.75
# The peak is sought within REACH px of the expected place, and its width read within 1.75 px of it.
REACH, SHAPE = 1.0, 1.75
AXIS = np.arange(-2.75, 2.76, 0.25)
GRID = np.array([(x, y) for y in AXIS for x in AXIS])
WIDTHS = np.arange(0.6, 3.001, 0.01)
# Room around a track: the farthest control or map point, the filter's edge and rounding.
MARGIN = (8 + ps.EDGE_PX + 3, 20 + ps.EDGE_PX + 3)
# Parts of a bin whose times place the light of a moving source.
PARTS = 6
# Planted stars: places a body, spacing of the places in px, light over that expected of the body, further blur in px.
PLACES, LATTICE = 36, (150, 40)
KINDS = ((0.5, 0.0), (0.7, 0.0), (1.0, 0.0), (1.4, 0.0), (2.0, 0.0), (1.0, 0.5))
SCALES, EXPECTED, BLURRED = range(5), 2, 5
# Stars within this distance of the middle of a body's path give the core and the share of light of its planted stars.
NEAR_STARS = 400.0
# Stacks of planted stars: each round joins the places of the bodies in another order.
ROUNDS = 10
LEAST_HEIGHT = 4.0
# Width in px that the motion of 2018 PO175 within a bin adds to a star, rounded up.  The planted stars here have the
# motion of their body and those of the earlier test had none, so the limit of an excess is that much lower.
MOTION_PART = 0.01
# The added width at which the joint score passes as many maps as the map rule (break_even, from retained tables).
STEPS = np.arange(-0.10, 0.3001, 0.005)


def flux_of(v: float) -> float:
    """The light in e/s expected of a body of magnitude V."""
    return float(FLUX_SCALE * 10 ** (0.4 * (ZERO - v + COLOR)))


@dataclass
class Body:
    """A known body: its expected light, its one-based detector (column, row) at any time of the sector, and the core
    and the share of light of the stars near it."""

    name: str
    light: float
    at: Any
    core: float
    share: float


def bodies() -> dict[str, Body]:
    from scipy.interpolate import CubicSpline

    with (hw.OUT / "known-bodies-86.tsv").open(newline="") as handle:
        light = {r["name"]: flux_of(float(r["V"])) for r in csv.DictReader(handle, delimiter="\t")}
    with (hw.OUT / "known-body-paths-86.tsv").open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    stars = json.loads((OUT / "stars.json").read_text())["near"] if (OUT / "stars.json").exists() else {}
    found = {}
    for name, value in light.items():
        path = np.array([(r["btjd"], r["column"], r["row"]) for r in rows if r["name"] == name], float)
        near = stars.get(name, {"core": np.nan, "share": np.nan})
        found[name] = Body(name, value, CubicSpline(path[:, 0], path[:, 1:]), near["core"], near["share"])
    return found


@dataclass
class Strip:
    """The live bins of a strip, their nominal times, and PARTS times that divide the frames of each bin evenly."""

    directory: Path
    live: np.ndarray
    times: np.ndarray
    parts: np.ndarray
    corner: np.ndarray
    size: np.ndarray


def load_strip(directory: Path) -> Strip:
    with gzip.open(directory / "frames.tsv.gz", "rt") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    middle = np.array([(float(r["tstart"]) + float(r["tstop"])) / 2 for r in rows])
    label = np.array([int(r["bin"]) for r in rows])
    live = np.unique(label[label >= 0])
    share = (np.arange(PARTS) + 0.5) / PARTS
    parts = np.array([np.quantile(middle[label == b], share) for b in live])
    origin = json.loads((directory / "origin.json").read_text())
    shape = np.load(directory / "cube.npy", mmap_mode="r").shape
    corner, size = np.array([origin["column0"], origin["row0"]]), np.array([shape[2], shape[1]])
    return Strip(directory, live, np.load(directory / "time.npy")[live], parts, corner, size)


def places(strip: Strip, body: Body, known: list[np.ndarray], count: int) -> list[tuple[int, int]]:
    """The whole-pixel moves, nearest first, that carry the body's path to places of the strip where no known body
    comes into the box."""
    path = body.at(strip.times)
    low, high = np.floor(path.min(0)).astype(int), np.ceil(path.max(0)).astype(int)
    first = strip.corner + MARGIN
    last = strip.corner + strip.size - 1 - MARGIN - (high - low)
    found = []
    for y in range(int(first[1]), int(last[1]) + 1, LATTICE[1]):
        for x in range(int(first[0]), int(last[0]) + 1, LATTICE[0]):
            move = np.array([x, y]) - low
            box = low + move - MARGIN, high + move + MARGIN
            if not any(((p >= box[0]) & (p <= box[1])).all(1).any() for p in known):
                found.append((int(move[0]), int(move[1])))
    found.sort(key=lambda m: (m[0] ** 2 + m[1] ** 2, m))
    if len(found) < count:
        raise ValueError(f"{len(found)} places for {body.name}, {count} wanted")
    return found[:count]


def box_of(strip: Strip, body: Body, move: tuple[int, int]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The first and the end pixel of the box around the moved path, the track in it at the nominal times, and that of
    the light by parts of a bin.  No pixel is read."""
    home = strip.corner - np.array(move)
    track, light = body.at(strip.times) - home, body.at(strip.parts) - home
    low = np.floor(track.min(0)).astype(int) - MARGIN
    high = np.ceil(track.max(0)).astype(int) + MARGIN + 1
    if (low < 0).any() or (high > strip.size).any():
        raise SystemExit(f"the box of {body.name} leaves the strip")
    return low, high, track - low, light - low


def cut(strip: Strip, body: Body, move: tuple[int, int]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The pixels of the box of box_of, its track and its light."""
    low, high, track, light = box_of(strip, body, move)
    data = np.load(strip.directory / "cube.npy", mmap_mode="r")
    return np.array(data[:, low[1] : high[1], low[0] : high[0]][strip.live], float), track, light


def plant(cube: np.ndarray, light: np.ndarray, flux: float, blur: float, core: float, inner: float) -> np.ndarray:
    """A star of this light, smeared over the parts of each bin and blurred by one more round Gaussian.  Its core holds
    the share inner, and a wing the rest."""
    import blind_s19_cross_search as xs

    tracks = light.transpose(1, 0, 2)
    for share, sigma in ((inner, core), (1 - inner, hw.STAR_WING)):
        cube = xs.gaussian_inject(cube, tracks, flux * share / len(tracks), float(np.hypot(sigma, blur)))
    return cube


def sums(cube: np.ndarray, times: np.ndarray, track: np.ndarray) -> np.ndarray:
    """Numerator and weight, summed over the bins that every point holds: at the points of GRID, then at the
    controls; (2, points)."""
    images, _ = s86.filtered(cube, times)
    values = ps.sample(images, track, np.arange(len(track)), np.vstack([GRID, s86.OFFSETS_86]))
    live = (values[..., 1] > 0).all(0)
    if live.sum() < 0.5 * len(track):
        raise ValueError("a map keeps under half of its bins")
    return np.moveaxis(values[:, live].sum(1), -1, 0)


def stack(parts: np.ndarray, light: np.ndarray) -> np.ndarray:
    """The sums of several places as those of one source, each weighed by the light expected of it."""
    return np.stack([np.tensordot(light, parts[:, 0], 1), np.tensordot(light**2, parts[:, 1], 1)])


def measure(total: np.ndarray) -> dict[str, float]:
    """Height, place and width of the highest point within REACH of the expected place.  whole is 1 when that point
    lies inside the reach and the width inside its range, so that a slope of a source beside it does not count."""
    value = total[0] / np.sqrt(ps.kappa() * total[1])
    controls = value[len(GRID) :]
    z = (value[: len(GRID)] - controls.mean()) / controls.std(ddof=1)
    inside = np.flatnonzero((np.abs(GRID) <= REACH + 1e-9).all(1))
    best = inside[int(np.argmax(z[inside]))]
    squared = ((GRID - GRID[best]) ** 2).sum(1)
    near = squared <= SHAPE**2 + 1e-9
    models = np.exp(-squared[near][None] / (2 * WIDTHS[:, None] ** 2))
    gains = (models * z[near]).sum(1) / (models**2).sum(1)
    fitted = int(np.argmin(((z[near] - gains[:, None] * models) ** 2).mean(1)))
    x, y = GRID[best]
    whole = max(abs(x), abs(y)) < REACH and 0 < fitted < len(WIDTHS) - 1
    found = {"height": float(z[best]), "width": float(WIDTHS[fitted]), "gx": float(x), "gy": float(y)}
    if not np.isfinite(list(found.values())).all():
        raise ValueError("a stack is not finite")
    return {**found, "whole": float(whole), "control_mean": float(controls.mean() / controls.std(ddof=1))}


def measured(total: np.ndarray) -> dict[str, float]:
    """measure, or for a place that could not be read a peak of no height that is not whole."""
    if np.isfinite(total).all():
        return measure(total)
    return {"height": 0.0, "width": 0.0, "gx": 0.0, "gy": 0.0, "whole": 0.0, "control_mean": 0.0}


@dataclass
class Reader:
    """The planted stars of one body at one move, by KINDS; without a move, the body itself.  A place that cannot be
    read gives NaN."""

    strip: Strip
    known: dict[str, Body]

    def __call__(self, item: tuple[str, tuple[int, int] | None]) -> np.ndarray:
        name, move = item
        body = self.known[name]
        cube, track, light = cut(self.strip, body, move or (0, 0))
        if move is None:
            cubes = [cube]
        else:
            cubes = [plant(cube, light, body.light * scale, blur, body.core, body.share) for scale, blur in KINDS]
        try:
            return np.stack([sums(c, self.strip.times, track) for c in cubes])
        except ValueError, np.linalg.LinAlgError:
            return np.full((len(cubes), 2, len(GRID) + len(s86.OFFSETS_86)), np.nan)


def paths_of(known: dict[str, Body]) -> list[np.ndarray]:
    steps = np.arange(*hw.TIMES, 0.125)
    return [body.at(steps) for body in known.values()]


@dataclass
class Plan:
    """What a read of a strip takes, settled without a pixel."""

    strip: Strip
    known: dict[str, Body]
    moves: dict[str, list[tuple[int, int]]]


def plan_of(directory: Path, names: tuple[str, ...], with_bodies: bool) -> Plan:
    strip, known = load_strip(directory), bodies()
    moves = {name: places(strip, known[name], paths_of(known), PLACES) for name in names}
    for name in names:
        if not np.isfinite([known[name].core, known[name].share]).all():
            raise SystemExit("the stars are not recorded")
        for move in (*moves[name], *([(0, 0)] if with_bodies else [])):
            box_of(strip, known[name], move)
    return Plan(strip, known, moves)


def read_strip(plan: Plan, with_bodies: bool) -> dict[str, np.ndarray]:
    """Arrays by body: its planted stars (places, kinds, 2, points), their moves, and the body's own sums."""
    import parallel

    strip, known, moves, names = plan.strip, plan.known, plan.moves, tuple(plan.moves)
    items: list[tuple[str, tuple[int, int] | None]] = [(n, m) for n in names for m in moves[n]]
    if with_bodies:
        items += [(n, None) for n in names]
    start = time.perf_counter()
    found = parallel.ordered_map(Reader(strip, known), items, min_items=2)
    print(f"{len(items)} places, {time.perf_counter() - start:.0f} s", flush=True)
    held = {}
    for k, name in enumerate(names):
        held[f"planted/{name}"] = np.stack(found[k * PLACES : (k + 1) * PLACES]).astype(np.float32)
        held[f"moves/{name}"] = np.array(moves[name])
        if with_bodies:
            held[f"body/{name}"] = found[len(names) * PLACES + k][0].astype(np.float32)
    return held


def load_sums(*bands: str) -> dict[str, np.ndarray]:
    held: dict[str, np.ndarray] = {}
    for band in bands:
        with np.load(OUT / f"sums-{band}.npz") as z:
            held |= {k: z[k].astype(float) if z[k].dtype == np.float32 else z[k] for k in z.files}
    return held


def planted_stacks(held: dict[str, np.ndarray], names: tuple[str, ...], light: np.ndarray, kind: int) -> list[dict]:
    """ROUNDS * PLACES stacks of one kind: stack k of round r takes place k + r * b of body number b.  A stack with a
    place that could not be read is no whole one."""
    found = []
    for r in range(ROUNDS):
        for k in range(PLACES):
            parts = [held[f"planted/{n}"][(k + r * b) % PLACES, kind] for b, n in enumerate(names)]
            found.append(measured(stack(np.stack(parts), light)))
    return found


def compared(at: dict[str, float], planted: list[dict[str, float]]) -> dict[str, Any]:
    """A measured peak beside the quarter of the whole planted ones nearest to it in height: the excess of its width,
    and the 95 percent interval of a fixed excess."""
    held = [p for p in planted if p["whole"]]
    near = sorted(held, key=lambda p: abs(p["height"] - at["height"]))[: len(held) // 4]
    width = np.array([p["width"] for p in near])
    low, high = np.percentile(width, (2.5, 97.5))
    return {
        **at,
        "planted_height": float(np.median([p["height"] for p in near])),
        "planted_width": float(np.median(width)),
        "planted_width_sd": float(width.std(ddof=1)),
        "excess": at["width"] - float(np.median(width)),
        "excess_interval": [at["width"] - float(high), at["width"] - float(low)],
        "share_of_planted_as_wide": float((width >= at["width"]).mean()),
    }


def false_passes(added: float) -> dict[str, int]:
    """False passes of the retained new maps at equal recovery, were every planted star wider by this much."""
    score = json.loads((hw.OUT / "score.json").read_text())
    held = hw.table(hw.kinds(hw.NEW)["star"])
    ones = np.ones(len(held.bare["height"]))
    moved = hw.Table(held.bare, {**held.planted, "width": held.planted["width"] + added}, held.failed, held.places)
    return {rule: round(v[0] * len(ones)) for rule, v in hw.shares(moved, score["weight"], None, ones).items()}


def break_even() -> float:
    """The first added width of STEPS at which the joint score passes at least as many maps as the map rule."""
    for added in STEPS:
        found = false_passes(float(added))
        if found["joint"] >= found["map_rule"]:
            return round(float(added), 3)
    raise ValueError("the joint score stays below the map rule")


def verdict_of(at: dict[str, Any], limit: float) -> str:
    interval = at["excess_interval"]
    if not (at["height"] >= LEAST_HEIGHT and at["whole"]):
        return "no reading"
    if interval[0] > limit:
        return "reverses"
    if interval[1] < limit:
        return "stands"
    return "undecided"


def lights(names: tuple[str, ...]) -> np.ndarray:
    known = bodies()
    return np.array([known[n].light for n in names])


def verdict_record() -> dict[str, Any]:
    held, limit = load_sums(*BODIES), break_even()
    for band, names in BODIES.items():
        if (OUT / f"opened-{band}").read_text() != ";".join(names) + "\n":
            raise ValueError(f"band {band} was opened for other bodies")
    limit = round(limit - MOTION_PART, 3)
    # A body that could not be read leaves the stack, and its planted stars leave theirs.
    names = tuple(n for n in ORDER if np.isfinite(held[f"body/{n}"]).all())
    failed = {n: int((~np.isfinite(held[f"planted/{n}"])).any((1, 2, 3)).sum()) for n in ORDER}
    record: dict[str, Any] = {"limit_px": limit, "bodies": list(names), "failed_places": failed}
    if not names:
        return {**record, "verdict": "no reading"}
    light = lights(names)
    every = [p for kind in SCALES for p in planted_stacks(held, names, light, kind)]
    whole = compared(measure(stack(np.stack([held[f"body/{n}"] for n in names]), light)), every)
    alone = {}
    for name in names:
        planted = [measured(held[f"planted/{name}"][k, kind]) for k in range(PLACES) for kind in SCALES]
        alone[name] = compared(measure(held[f"body/{name}"]), planted)
    ends = {"excess": whole["excess"], "low": whole["excess_interval"][0], "high": whole["excess_interval"][1]}
    return {
        **record,
        "stack": whole,
        "alone": alone,
        "false_passes": {k: false_passes(v + MOTION_PART) for k, v in ends.items()},
        "verdict": verdict_of(whole, limit),
    }


def rehearsal_record() -> dict[str, Any]:
    """The judgment on stacks of planted stars of the old band, each beside the stacks of the places it does not
    hold: how often each verdict falls, with the light expected and with 0.5 px more blur."""
    held, light, limit = load_sums("old"), lights(ORDER), round(break_even() - MOTION_PART, 3)
    by_kind = [planted_stacks(held, ORDER, light, kind) for kind in range(len(KINDS))]
    record: dict[str, Any] = {"limit_px": limit}
    for kind, name in ((EXPECTED, "as_planted"), (BLURRED, "blurred_0.5_px")):
        found = []
        for own, k in itertools.product(range(ROUNDS), range(PLACES)):
            others = [
                by_kind[scale][r * PLACES + j]
                for scale in SCALES
                for r in range(ROUNDS)
                for j in range(PLACES)
                if all((j + r * b - k - own * b) % PLACES for b in range(len(ORDER)))
            ]
            found.append(compared(by_kind[kind][own * PLACES + k], others))
        calls = [verdict_of(f, limit) for f in found]
        record[name] = {
            "height": [float(np.percentile([f["height"] for f in found], q)) for q in (2.5, 50, 97.5)],
            "excess": [float(np.percentile([f["excess"] for f in found], q)) for q in (2.5, 50, 97.5)],
            "half_interval": float(np.median([np.diff(f["excess_interval"])[0] / 2 for f in found])),
            "share_covering_zero": float(
                np.mean([f["excess_interval"][0] <= 0 <= f["excess_interval"][1] for f in found])
            ),
            "verdict_shares": {v: calls.count(v) / len(calls) for v in sorted(set(calls))},
            "stacks": len(found),
        }
    record["alone"] = {}
    for name in ORDER:
        planted = [measure(held[f"planted/{name}"][k, EXPECTED]) for k in range(PLACES)]
        judged = []
        for k in range(PLACES):
            others = [measure(held[f"planted/{name}"][j, kind]) for j in range(PLACES) if j != k for kind in SCALES]
            judged.append(compared(planted[k], others))
        height, width = (np.array([p[key] for p in planted]) for key in ("height", "width"))
        record["alone"][name] = {
            "light": float(lights((name,))[0]),
            "height": [float(v) for v in np.percentile(height, (2.5, 16, 50, 84, 97.5))],
            "excess": [float(np.percentile([j["excess"] for j in judged], q)) for q in (2.5, 50, 97.5)],
            "covers_zero": sum(j["excess_interval"][0] <= 0 <= j["excess_interval"][1] for j in judged),
            "width": float(np.median(width)),
            "width_sd": float(width.std(ddof=1)),
        }
    record["target_whole_track"] = measure(held[f"body/{TARGET}"])
    return record


def target_gate(calib: Path, strip: Strip) -> dict[str, float]:
    """The JPL path of 2018 PO175 beside the retained track, and the published reading from the retained box."""
    box, cube, _ = s86.load_box(calib)
    apart = bodies()[TARGET].at(strip.times) - np.array(s86.BOX_CORNER) - box.track
    found = s86.replay(box, cube, ps.kappa())
    if np.abs(apart).max() > 0.25 or abs(found["zmax"] - published_zmax()) > 1e-6:
        raise SystemExit("the path or the reading of 2018 PO175 is another one")
    return {"path_apart_px": float(np.abs(apart).max()), "zmax": found["zmax"], "bins": found["bins"]}


def refuse_once_open(what: str) -> None:
    if any((OUT / f"opened-{band}").exists() for band in BODIES):
        raise SystemExit(f"a new band is open; {what} stay as they are")


def save_sums(path: Path, held: dict[str, np.ndarray]) -> None:
    """The archive under a name of its own first, so that a run cut short leaves none under the final name."""
    part = path.with_name(f"part-{path.name}")
    np.savez_compressed(part, allow_pickle=False, **held)
    part.rename(path)


def near_stars(rows: list[dict[str, float]]) -> dict[str, Any]:
    """The median core and share of light of the stars near each body, and of those of each part of the detector."""

    def middle(keep: np.ndarray) -> dict[str, float]:
        return {"stars": int(keep.sum()), "core": float(np.median(core[keep])), "share": float(np.median(share[keep]))}

    column, row, core, share = (np.array([r[k] for r in rows]) for k in ("column", "row", "core", "share"))
    near = {}
    for name, body in bodies().items():
        if name in (*ORDER, TARGET):
            x, y = body.at(np.arange(*hw.TIMES, 0.125)).mean(0)
            near[name] = middle(np.hypot(column - x, row - y) < NEAR_STARS)
    parts = {
        f"rows {a + 1} to {a + 512}, columns {45 + 512 * k} to {556 + 512 * k}": middle(
            (row > a) & (row <= a + 512) & (column >= 45 + 512 * k) & (column < 557 + 512 * k)
        )
        for a in range(0, 2048, 512)
        for k in range(4)
    }
    return {"near": near, "parts": parts}


@dataclass
class StarFits:
    """One Gaussian fitted to every isolated, unsaturated star of the median image of a strip (the choice of
    po175_peak_shape.star_blur), with the pixels of the boxes left out; a callable for parallel.py."""

    boxes: list[tuple[np.ndarray, np.ndarray]]

    def __call__(self, item: tuple[str, Path]) -> list[dict[str, float]]:
        from scipy.optimize import least_squares

        band, directory = item
        y, x = np.mgrid[-3:4, -3:4]
        rows = []
        hw.gate_strip(directory, band)
        strip = load_strip(directory)
        data = np.load(directory / "cube.npy", mmap_mode="r")
        keep = np.ones(data.shape[1:], bool)
        for low, high in self.boxes:
            a, b = (np.clip(v - strip.corner, 0, None).astype(int) for v in (low, high + 1))
            keep[a[1] : b[1], a[0] : b[0]] = False
        image = np.full(keep.shape, np.nan)
        image[keep] = np.nanmedian(np.stack([data[b][keep] for b in strip.live[::4]]), 0)
        for j, i in itertools.product(range(6, image.shape[0] - 6), range(6, image.shape[1] - 6)):
            patch = image[j - 5 : j + 6, i - 5 : i + 6]
            if not np.isfinite(patch).all() or image[j, i] != patch.max():
                continue
            top = image[j, i] - np.median(patch)
            ring = patch.copy()
            ring[2:9, 2:9] = -np.inf
            if not shape.STAR_FLUX[0] < top < shape.STAR_FLUX[1] or ring.max() - np.median(patch) > 0.05 * top:
                continue
            core = image[j - 3 : j + 4, i - 3 : i + 4]

            def misfit(p: np.ndarray, core: np.ndarray = core, top: float = top) -> np.ndarray:
                model = p[4] + p[0] * np.exp(-((x - p[1]) ** 2 + (y - p[2]) ** 2) / (2 * p[3] ** 2))
                return np.asarray((model - core).ravel() / top)

            start = (np.ptp(core), 0.0, 0.0, 0.8, core.min())
            fit = least_squares(misfit, start, x_scale=(top, 1.0, 1.0, 1.0, top)).x
            light = (patch - np.median(np.concatenate([patch[0], patch[-1]]))).sum()
            place = {"column": float(i + strip.corner[0]), "row": float(j + strip.corner[1])}
            rows.append({**place, "core": abs(fit[3]), "share": fit[0] * 2 * np.pi * fit[3] ** 2 / light})
        return rows


def stars_cmd(strips: dict[str, Path]) -> None:
    """The star fits of each strip, one pool item a strip, without the box of any body of the stack."""
    import parallel

    refuse_once_open("the stars")
    known, boxes = bodies(), []
    for name in ORDER:
        path = known[name].at(np.arange(*hw.TIMES, 0.125))
        boxes.append((np.floor(path.min(0)) - MARGIN - 6, np.ceil(path.max(0)) + MARGIN + 6))
    found = parallel.ordered_map(StarFits(boxes), list(strips.items()), min_items=2)
    rows = [row for strip in found for row in strip]
    OUT.mkdir(parents=True, exist_ok=True)
    ps.write_table(OUT / "stars.tsv", tuple(rows[0]), [tuple(r.values()) for r in rows])
    ps.write_json(OUT / "stars.json", stars_record())
    print((OUT / "stars.json").read_text())


def stars_record() -> dict[str, Any]:
    with (OUT / "stars.tsv").open(newline="") as handle:
        return near_stars([{k: float(v) for k, v in r.items()} for r in csv.DictReader(handle, delimiter="\t")])


def rehearse_cmd(directory: Path, calib: Path) -> None:
    refuse_once_open("the rehearsal")
    hw.gate_strip(directory, "old")
    gate = target_gate(calib, load_strip(directory))
    held = read_strip(plan_of(directory, ORDER, with_bodies=False), with_bodies=False)
    strip, known = load_strip(directory), bodies()
    held[f"body/{TARGET}"] = Reader(strip, known)((TARGET, None))[0].astype(np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    save_sums(OUT / "sums-old.npz", held)
    ps.write_json(OUT / "gate.json", gate)
    ps.write_json(OUT / "rehearsal.json", rehearsal_record())
    print((OUT / "rehearsal.json").read_text())


def read_cmd(directory: Path, band: str) -> None:
    target = OUT / f"sums-{band}.npz"
    if target.exists():
        raise SystemExit(f"{target.name} exists; it is written once")
    if not (OUT / "rehearsal.json").exists():
        raise SystemExit("the rehearsal is not recorded")
    hw.gate_strip(directory, band)
    plan = plan_of(directory, BODIES[band], with_bodies=True)
    with (OUT / f"opened-{band}").open("x") as mark:
        mark.write(";".join(BODIES[band]) + "\n")
    save_sums(target, read_strip(plan, with_bodies=True))


def published_zmax() -> float:
    """The published height of 2018 PO175 in sector 86."""
    held = json.loads((HERE / "blind-s19-ccd3/po175-sector/localize.json").read_text())
    return float(held["sectors"]["86"]["zmax"])


def check_cmd() -> None:
    if abs(json.loads((OUT / "gate.json").read_text())["zmax"] - published_zmax()) > 1e-6:
        raise SystemExit("gate.json holds another reading of 2018 PO175")
    for name, record in (("stars", stars_record), ("rehearsal", rehearsal_record), ("verdict", verdict_record)):
        if name != "verdict" or (OUT / "verdict.json").exists():
            stored = json.loads((OUT / f"{name}.json").read_text())
            ps.compare(json.loads(json.dumps(record())), stored, name, ps.TABLE_TOLERANCE)
            print("check passed:", name)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("stars", "rehearse", "read", "judge", "check"))
    parser.add_argument("--strip", type=Path)
    parser.add_argument("--low", type=Path)
    parser.add_argument("--high", type=Path)
    parser.add_argument("--calib", type=Path)
    parser.add_argument("--band", choices=tuple(BODIES))
    args = parser.parse_args(argv)
    if args.command == "stars":
        stars_cmd({"low": args.low, "high": args.high, "old": args.strip})
    elif args.command == "rehearse":
        rehearse_cmd(args.strip, args.calib)
    elif args.command == "read":
        read_cmd(args.strip, args.band)
    elif args.command == "judge":
        if (OUT / "verdict.json").exists():
            raise SystemExit("verdict.json exists; it is written once")
        ps.write_json(OUT / "verdict.json", verdict_record())
        print((OUT / "verdict.json").read_text())
    else:
        check_cmd()


if __name__ == "__main__":
    main()
