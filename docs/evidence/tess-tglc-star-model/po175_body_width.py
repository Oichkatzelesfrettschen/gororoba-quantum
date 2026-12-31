"""The blur width of known slow bodies in TESS sector 86, beside planted stars that move and smear as they do.

The record is PREDICTIONS-po175-body-width.md beside this file.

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
PLACES, LATTICE = 24, (150, 40)
KINDS = ((0.7, 0.0), (1.0, 0.0), (1.4, 0.0), (1.0, 0.5))
# Stacks of planted stars: each round joins the places of the bodies in another order.
ROUNDS = 10
LEAST_HEIGHT = 4.0
# The added width at which the joint score passes as many maps as the map rule (break_even, from retained tables).
STEPS = np.arange(-0.10, 0.3001, 0.005)


def flux_of(v: float) -> float:
    """The light in e/s expected of a body of magnitude V."""
    return float(FLUX_SCALE * 10 ** (0.4 * (ZERO - v + COLOR)))


@dataclass
class Body:
    """A known body: its expected light and its one-based detector (column, row) at any time of the sector."""

    name: str
    light: float
    at: Any


def bodies() -> dict[str, Body]:
    from scipy.interpolate import CubicSpline

    with (hw.OUT / "known-bodies-86.tsv").open(newline="") as handle:
        light = {r["name"]: flux_of(float(r["V"])) for r in csv.DictReader(handle, delimiter="\t")}
    with (hw.OUT / "known-body-paths-86.tsv").open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    found = {}
    for name, value in light.items():
        path = np.array([(r["btjd"], r["column"], r["row"]) for r in rows if r["name"] == name], float)
        found[name] = Body(name, value, CubicSpline(path[:, 0], path[:, 1:]))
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


def cut(strip: Strip, body: Body, move: tuple[int, int]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The box around the moved path, the track in it at the nominal times, and that of the light by parts of a bin."""
    home = strip.corner - np.array(move)
    track, light = body.at(strip.times) - home, body.at(strip.parts) - home
    low = np.floor(track.min(0)).astype(int) - MARGIN
    high = np.ceil(track.max(0)).astype(int) + MARGIN + 1
    if (low < 0).any() or (high > strip.size).any():
        raise ValueError("the box leaves the strip")
    data = np.load(strip.directory / "cube.npy", mmap_mode="r")
    cube = np.array(data[:, low[1] : high[1], low[0] : high[0]][strip.live], float)
    return cube, track - low, light - low


def plant(cube: np.ndarray, light: np.ndarray, flux: float, blur: float) -> np.ndarray:
    """A star of this light, smeared over the parts of each bin and blurred by one more round Gaussian."""
    import blind_s19_cross_search as xs

    tracks = light.transpose(1, 0, 2)
    for share, sigma in ((hw.STAR_SHARE, hw.STAR_CORE), (1 - hw.STAR_SHARE, hw.STAR_WING)):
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
    """Height, place and width of the highest point within REACH of the expected place."""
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
    return {"height": float(z[best]), "width": float(WIDTHS[fitted]), "gx": float(x), "gy": float(y)}


@dataclass
class Reader:
    """The planted stars of one body at one move, by KINDS; without a move, the body itself."""

    strip: Strip
    known: dict[str, Body]

    def __call__(self, item: tuple[str, tuple[int, int] | None]) -> np.ndarray:
        name, move = item
        body = self.known[name]
        cube, track, light = cut(self.strip, body, move or (0, 0))
        if move is None:
            return sums(cube, self.strip.times, track)[None]
        planted = [plant(cube, light, body.light * scale, blur) for scale, blur in KINDS]
        return np.stack([sums(c, self.strip.times, track) for c in planted])


def paths_of(known: dict[str, Body]) -> list[np.ndarray]:
    steps = np.arange(*hw.TIMES, 0.125)
    return [body.at(steps) for body in known.values()]


def read_strip(directory: Path, names: tuple[str, ...], with_bodies: bool) -> dict[str, np.ndarray]:
    """Arrays by body: its planted stars (places, kinds, 2, points), their moves, and the body's own sums."""
    import parallel

    strip, known = load_strip(directory), bodies()
    moves = {name: places(strip, known[name], paths_of(known), PLACES) for name in names}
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
    """ROUNDS * PLACES stacks of one kind: stack k of round r takes place k + r * b of body number b."""
    found = []
    for r in range(ROUNDS):
        for k in range(PLACES):
            parts = [held[f"planted/{n}"][(k + r * b) % PLACES, kind] for b, n in enumerate(names)]
            found.append(measure(stack(np.stack(parts), light)))
    return found


def compared(at: dict[str, float], planted: list[dict[str, float]]) -> dict[str, Any]:
    """A measured peak beside the third of the planted ones nearest to it in height: the excess of its width, and the
    95 percent interval of a fixed excess."""
    near = sorted(planted, key=lambda p: abs(p["height"] - at["height"]))[: len(planted) // 3]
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


def verdict_of(height: float, interval: list[float], limit: float) -> str:
    if height < LEAST_HEIGHT:
        return "too faint"
    if interval[0] > limit:
        return "reverses"
    if interval[1] < limit:
        return "stands"
    return "undecided"


def lights(names: tuple[str, ...]) -> np.ndarray:
    known = bodies()
    return np.array([known[n].light for n in names])


def verdict_record() -> dict[str, Any]:
    held, light, limit = load_sums(*BODIES), lights(ORDER), break_even()
    scales = range(3)
    every = [p for kind in scales for p in planted_stacks(held, ORDER, light, kind)]
    whole = compared(measure(stack(np.stack([held[f"body/{n}"] for n in ORDER]), light)), every)
    alone = {}
    for name in ORDER:
        planted = [measure(held[f"planted/{name}"][k, kind]) for k in range(PLACES) for kind in scales]
        alone[name] = compared(measure(held[f"body/{name}"]), planted)
    ends = {"excess": whole["excess"], "low": whole["excess_interval"][0], "high": whole["excess_interval"][1]}
    return {
        "stack": whole,
        "alone": alone,
        "break_even_px": limit,
        "false_passes": {k: false_passes(v) for k, v in ends.items()},
        "verdict": verdict_of(whole["height"], whole["excess_interval"], limit),
    }


def rehearsal_record() -> dict[str, Any]:
    """The judgment on stacks of planted stars of the old band, each beside the stacks of the places it does not
    hold: how often each verdict falls, with the light expected and with 0.5 px more blur."""
    held, light, limit = load_sums("old"), lights(ORDER), break_even()
    by_kind = [planted_stacks(held, ORDER, light, kind) for kind in range(len(KINDS))]
    record: dict[str, Any] = {"break_even_px": limit}
    for kind, name in ((1, "as_planted"), (3, "blurred_0.5_px")):
        found = []
        for k in range(PLACES):
            others = [
                by_kind[scale][r * PLACES + j]
                for scale in range(3)
                for r in range(ROUNDS)
                for j in range(PLACES)
                if all((j + r * b) % PLACES != k for b in range(len(ORDER)))
            ]
            found.append(compared(by_kind[kind][k], others))
        calls = [verdict_of(f["height"], f["excess_interval"], limit) for f in found]
        record[name] = {
            "height": [float(np.percentile([f["height"] for f in found], q)) for q in (2.5, 50, 97.5)],
            "excess": [float(np.percentile([f["excess"] for f in found], q)) for q in (2.5, 50, 97.5)],
            "half_interval": float(np.median([np.diff(f["excess_interval"])[0] / 2 for f in found])),
            "covers_zero": sum(f["excess_interval"][0] <= 0 <= f["excess_interval"][1] for f in found),
            "verdicts": {v: calls.count(v) for v in sorted(set(calls))},
            "stacks": len(found),
        }
    record["alone"] = {}
    for name in ORDER:
        planted = [measure(held[f"planted/{name}"][k, 1]) for k in range(PLACES)]
        height, width = (np.array([p[key] for p in planted]) for key in ("height", "width"))
        record["alone"][name] = {
            "light": float(lights((name,))[0]),
            "height": [float(v) for v in np.percentile(height, (16, 50, 84))],
            "width": float(np.median(width)),
            "width_sd": float(width.std(ddof=1)),
        }
    record["target_whole_track"] = measure(held[f"body/{TARGET}"])
    return record


def target_gate(calib: Path, strip: Strip) -> dict[str, float]:
    """The JPL path of 2018 PO175 beside the retained track, and the published reading from the retained box."""
    box, cube, _ = s86.load_box(calib)
    apart = bodies()[TARGET].at(strip.times) - np.array(s86.BOX_CORNER) - box.track
    published = json.loads((HERE / "blind-s19-ccd3/po175-sector/localize.json").read_text())["sectors"]["86"]["zmax"]
    found = s86.replay(box, cube, ps.kappa())
    if np.abs(apart).max() > 0.25 or abs(found["zmax"] - published) > 1e-6:
        raise SystemExit("the path or the reading of 2018 PO175 is another one")
    return {"path_apart_px": float(np.abs(apart).max()), "zmax": found["zmax"], "bins": found["bins"]}


def rehearse_cmd(directory: Path, calib: Path) -> None:
    hw.gate_strip(directory, "old")
    gate = target_gate(calib, load_strip(directory))
    held = read_strip(directory, ORDER, with_bodies=False)
    strip, known = load_strip(directory), bodies()
    held[f"body/{TARGET}"] = Reader(strip, known)((TARGET, None))[0].astype(np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "sums-old.npz", allow_pickle=False, **held)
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
    with (OUT / f"opened-{band}").open("x") as mark:
        mark.write(";".join(BODIES[band]) + "\n")
    np.savez_compressed(target, allow_pickle=False, **read_strip(directory, BODIES[band], with_bodies=True))


def check_cmd() -> None:
    for name, record in (("rehearsal", rehearsal_record), ("verdict", verdict_record)):
        if (OUT / f"{name}.json").exists():
            stored = json.loads((OUT / f"{name}.json").read_text())
            ps.compare(json.loads(json.dumps(record())), stored, name, ps.TABLE_TOLERANCE)
            print("check passed:", name)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("rehearse", "read", "judge", "check"))
    parser.add_argument("--strip", type=Path)
    parser.add_argument("--calib", type=Path)
    parser.add_argument("--band", choices=tuple(BODIES))
    args = parser.parse_args(argv)
    if args.command == "rehearse":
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
