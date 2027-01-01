"""The blur width of known slow bodies in TESS sectors 59 and 86 as one stack, beside planted stars.

The record is PREDICTIONS-po175-joint-width.md beside this file.  The five bodies of sector 86 and their planted stars
come from po175_body_width.py; this script adds three bodies of sector 59 and judges the eight together.

    rehearse --strip OLD    planted stars of the sector 59 bodies on rows read before, and the judgment on stacks of
                            eight planted stars; sums-59-old.npz and rehearsal.json
    read --strip LOW        the boxes of the three bodies of sector 59 and the planted stars of 2003 VS2 around it,
                            once; sums-59-low.npz
    judge                   verdict.json, after both bands of sector 86 are read by po175_body_width.py
    stars --strip LOW       after the verdict: the star cores of sector 59 in the boxes opened, beside those of sector
                            86 that the planted stars had; stars-59.json, which changes no verdict
    check                   recompute the records from the retained sums

Every record lives in blind-s19-ccd3/po175-joint-width, which also holds the JPL list of the slow bodies of sector 59
(known_bodies_ccd.py), their places seen from TESS every 12 hours and the error of the place of each body judged.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import po175_body_width as bw  # noqa: E402
import po175_sector as ps  # noqa: E402

OUT = HERE / "blind-s19-ccd3" / "po175-joint-width"
# The bodies of sector 59 in the stack: the brightest whose place JPL knows to MOST_UNCERTAIN (orbit-uncertainty.tsv).
# By light 2011 UH413 would come second and 2015 AB309 fifth; neither has such a place.
BODIES = ("84922 (2003 VS2)", "470443 (2007 XV50)", "757460 (2003 UP292)")
# The largest 3-sigma error of a place on either axis, arcsec: a tenth of a pixel.
MOST_UNCERTAIN = 2.1
# Least share of the planted stacks above a stack in height, and below it: a width is compared with the quarter nearest
# in height, which then has room on both sides.
EITHER_SIDE = 0.125
# 2003 VS2 holds most of the weight, so its planted stars in the judgment stand around it on the unread rows.
BRIGHTEST = "59:84922 (2003 VS2)"
# 2007 XV50 stands in both sectors, so the names of sector 59 carry it.
ORDER = (*(f"59:{n}" for n in BODIES), *bw.ORDER)
# One-based detector rows: the old band was read before, and of the low one this test reads the boxes of the bodies.
BANDS = {"old": (1492, 1739), "low": (1, 859)}
FRAMES = {
    "sector": 59,
    "camera": 1,
    "ccd": 4,
    "columns": [45, 2092],
    "frames": 11142,
    "accepted": 10623,
    "bins_with_data": 201,
    "frame_list_sha256": "30b732979acc57f0b33c5ec279cb81a45b502e4dfb7ca86e4ebefe763e262394",
}
# First and last bin time of the sector, BTJD, with a margin of a quarter of a day.
TIMES = (2910.1, 2937.0)
# The planted stars of po175_body_width.py, then a small further blur and a brighter star.  In a brightest stack the
# bodies of sector 86, whose planted stars end at twice the light, stand at that.
KINDS = (*bw.KINDS, (1.0, 0.3), (2.8, 0.0))
SLIGHT, BRIGHT = 6, 7
SCALES = (*bw.SCALES, BRIGHT)
# A core near a body that is off by this much, px, moves the width by about 0.02 px.  The results page names it when it
# is also off by two standard errors, from this many stars or more.
CORE_APART, LEAST_STARS = 0.04, 5


@lru_cache(maxsize=1)
def bodies() -> dict[str, bw.Body]:
    """The slow bodies of sector 59.  Their stars are those of sector 86 at the same place of the same detector."""
    from scipy.interpolate import CubicSpline

    def rows(path: Path) -> list[dict[str, str]]:
        with path.open(newline="") as handle:
            return list(csv.DictReader(handle, delimiter="\t"))

    light = {r["name"]: bw.flux_of(float(r["V"])) for r in rows(OUT / "known-bodies-59.tsv")}
    table, stars = rows(OUT / "known-body-paths-59.tsv"), rows(bw.OUT / "stars.tsv")
    column, row, core, share = (np.array([float(s[k]) for s in stars]) for k in ("column", "row", "core", "share"))
    found = {}
    for name, value in light.items():
        path = np.array([(r["btjd"], r["column"], r["row"]) for r in table if r["name"] == name], float)
        at = CubicSpline(path[:, 0], path[:, 1:])
        x, y = at(np.arange(*TIMES, 0.125)).mean(0)
        near = np.hypot(column - x, row - y) < bw.NEAR_STARS
        star = [float(np.median(v[near])) if near.any() else np.nan for v in (core, share)]
        found[name] = bw.Body(name, value, at, star[0], star[1])
    return found


def gate_strip(directory: Path, band: str) -> None:
    """The strip holds the band's rows and the known frames and bins of sector 59.  No pixel is read."""
    held = json.loads((directory / "provenance.json").read_text())
    want = {**FRAMES, "rows": list(BANDS[band])}
    wrong = {k: held.get(k) for k, v in want.items() if held.get(k) != v}
    origin = json.loads((directory / "origin.json").read_text())
    if (origin["column0"], origin["row0"]) != (45, BANDS[band][0]):
        wrong["origin"] = origin
    size = np.load(directory / "cube.npy", mmap_mode="r").shape[1:]
    if size != (BANDS[band][1] - BANDS[band][0] + 1, 2048):
        wrong["size"] = size
    if wrong:
        raise SystemExit(f"the strip is another one: {wrong}")


@dataclass
class Reader:
    """The planted stars of one body at one move, by KINDS; without a move, the body itself."""

    strip: bw.Strip

    def __call__(self, item: tuple[str, tuple[int, int] | None]) -> np.ndarray:
        name, move = item
        body = bodies()[name]
        cube, track, light = bw.cut(self.strip, body, move or (0, 0))
        if move is None:
            cubes = [cube]
        else:
            cubes = [bw.plant(cube, light, body.light * scale, blur, body.core, body.share) for scale, blur in KINDS]
        try:
            return np.stack([bw.sums(c, self.strip.times, track) for c in cubes])
        except ValueError, np.linalg.LinAlgError:
            return np.full((len(cubes), 2, len(bw.GRID) + len(bw.s86.OFFSETS_86)), np.nan)


def read_all(strip: bw.Strip, moves: dict[str, list[Any]]) -> dict[str, np.ndarray]:
    import parallel

    items = [(n, m) for n, held in moves.items() for m in held]
    found = iter(parallel.ordered_map(Reader(strip), items, min_items=2))
    return {n: np.stack([next(found) for _ in held]).astype(np.float32) for n, held in moves.items()}


def load_sums(band: str) -> dict[str, np.ndarray]:
    with np.load(OUT / f"sums-59-{band}.npz") as z:
        return {k: z[k].astype(float) for k in z.files}


def load_planted_86(*bands: str) -> dict[str, np.ndarray]:
    """The sums of sector 86, with the kinds of KINDS: twice the light for BRIGHT, and none blurred by SLIGHT."""
    held = bw.load_sums(*bands)
    for key in [k for k in held if k.startswith("planted/")]:
        six = held[key]
        held[key] = np.concatenate([six, np.full_like(six[:, :1], np.nan), six[:, bw.SCALES[-1]][:, None]], 1)
    return held


def lights(names: tuple[str, ...]) -> np.ndarray:
    here = bodies()
    other = bw.bodies()
    return np.array([here[n[3:]].light if n.startswith("59:") else other[n].light for n in names])


def scales_of(names: tuple[str, ...]) -> tuple[int, ...]:
    """The planted light a stack is compared with.  Sector 86 ends at twice the light, which BRIGHT only repeats."""
    return SCALES if any(n.startswith("59:") for n in names) else tuple(bw.SCALES)


def rest(names: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(n for n in names if n != BRIGHTEST)


def refuse_once_open(what: str) -> None:
    if (OUT / "opened-59").exists():
        raise SystemExit(f"the bodies of sector 59 are open; {what} stays as it is")
    bw.refuse_once_open(what)


def moves_on(strip: bw.Strip, names: tuple[str, ...]) -> dict[str, list[Any]]:
    """The places of the planted stars, settled without a pixel."""
    known = bodies()
    paths = [b.at(np.arange(*TIMES, 0.125)) for b in known.values()]
    moves = {n: bw.places(strip, known[n], paths, bw.PLACES) for n in names}
    for name, move in ((n, m) for n in names for m in moves[n]):
        bw.box_of(strip, known[name], move)
    return moves


def beside(at: dict[str, float], planted: list[dict[str, float]]) -> dict[str, Any]:
    """The comparison of po175_body_width.py, with the shares of the whole planted stacks above and below in height."""
    height = np.array([p["height"] for p in planted if p["whole"]])
    sides = {
        "share_higher": float((height > at["height"]).mean()),
        "share_lower": float((height < at["height"]).mean()),
    }
    return {**bw.compared(at, planted), **sides}


@dataclass
class Judged:
    """The stacks of one kind and one round, each beside the stacks that share none of its places."""

    by_kind: list[list[dict[str, float]]]
    count: int

    def __call__(self, item: tuple[int, int]) -> list[dict[str, Any]]:
        kind, own = item
        found = []
        for k in range(bw.PLACES):
            others = [
                self.by_kind[scale][r * bw.PLACES + j]
                for r in range(bw.ROUNDS)
                for j in range(bw.PLACES)
                if all((j + r * b - k - own * b) % bw.PLACES for b in range(self.count))
                for scale in SCALES
            ]
            found.append(beside(self.by_kind[kind][own * bw.PLACES + k], others))
        return found


def judged(by_kind: list[list[dict[str, float]]], kinds: list[int], count: int) -> list[list[dict[str, Any]]]:
    """Every stack of these kinds, by kind in order of round and place."""
    import parallel

    items = list(itertools.product(kinds, range(bw.ROUNDS)))
    found = iter(parallel.ordered_map(Judged(by_kind, count), items, min_items=2))
    return [[at for _ in range(bw.ROUNDS) for at in next(found)] for _ in kinds]


def call_of(at: dict[str, Any], limit: float) -> str:
    """The verdict of po175_body_width.py, or undecided for a stack near the end of the planted ones in height."""
    call = bw.verdict_of(at, limit)
    inside = min(at["share_higher"], at["share_lower"]) >= EITHER_SIDE
    return call if inside or call == "no reading" else "undecided"


def spread(found: list[dict[str, Any]], limit: float) -> dict[str, Any]:
    calls = [call_of(f, limit) for f in found]
    ends = [f["excess_interval"] for f in found]
    return {
        "height": [float(np.percentile([f["height"] for f in found], q)) for q in (2.5, 50, 97.5)],
        "excess": [float(np.percentile([f["excess"] for f in found], q)) for q in (2.5, 50, 97.5)],
        "half_interval": float(np.median([(b - a) / 2 for a, b in ends])),
        "share_near_the_end": float(np.mean([min(f["share_higher"], f["share_lower"]) < EITHER_SIDE for f in found])),
        "share_covering_zero": float(np.mean([a <= 0 <= b for a, b in ends])),
        "verdict_shares": {v: calls.count(v) / len(calls) for v in sorted(set(calls))},
        "stacks": len(found),
    }


def limit_px() -> float:
    return round(bw.break_even() - bw.MOTION_PART, 3)


def rehearsal_record() -> dict[str, Any]:
    """The judgment on stacks of eight planted stars, all on rows read before, and each body of sector 59 alone."""
    held, limit = {**load_sums("old"), **load_planted_86("old")}, limit_px()
    record: dict[str, Any] = {"limit_px": limit}
    for label, names in (("all", ORDER), ("without_2003_VS2", rest(ORDER))):
        light = lights(names)
        by_kind = [bw.planted_stacks(held, names, light, kind) for kind in range(len(KINDS))]
        labels = {
            "as_planted": bw.EXPECTED,
            "light_1.4": 3,
            "light_2": 4,
            "light_2.8": BRIGHT,
            "blurred_0.5_px": bw.BLURRED,
        }
        found = judged(by_kind, list(labels.values()), len(names))
        record[label] = {k: spread(each, limit) for k, each in zip(labels, found, strict=True)}
    record["alone"] = {}
    for name in ORDER[: len(BODIES)]:
        kinds = [
            [bw.measured(held[f"planted/{name}"][k, kind]) for k in range(bw.PLACES)] for kind in range(len(KINDS))
        ]
        alone = {}
        for label, kind in (("as_planted", bw.EXPECTED), ("blurred_0.3_px", SLIGHT), ("blurred_0.5_px", bw.BLURRED)):
            each = [
                beside(kinds[kind][k], [kinds[s][j] for s in SCALES for j in range(bw.PLACES) if j != k])
                for k in range(bw.PLACES)
            ]
            alone[label] = spread(each, limit)
        record["alone"][name] = {"light": float(lights((name,))[0]), **alone}
    return record


def rehearse_cmd(directory: Path) -> None:
    refuse_once_open("the rehearsal")
    gate_strip(directory, "old")
    strip = bw.load_strip(directory)
    found = read_all(strip, moves_on(strip, BODIES))
    bw.save_sums(OUT / "sums-59-old.npz", {f"planted/59:{n}": v for n, v in found.items()})
    ps.write_json(OUT / "rehearsal.json", rehearsal_record())
    print((OUT / "rehearsal.json").read_text())


def read_cmd(directory: Path) -> None:
    target = OUT / "sums-59-low.npz"
    if target.exists():
        raise SystemExit(f"{target.name} exists; it is written once")
    if not (OUT / "rehearsal.json").exists():
        raise SystemExit("the rehearsal is not recorded")
    gate_strip(directory, "low")
    strip, known = bw.load_strip(directory), bodies()
    for name in BODIES:
        bw.box_of(strip, known[name], (0, 0))
    moves = moves_on(strip, (BRIGHTEST[3:],))
    with (OUT / "opened-59").open("x") as mark:
        mark.write(";".join(BODIES) + "\n")
    held = {f"planted/59:{n}": v for n, v in read_all(strip, moves).items()}
    held |= {f"body/59:{n}": v[0, 0] for n, v in read_all(strip, {n: [None] for n in BODIES}).items()}
    bw.save_sums(target, held)


def verdict_record() -> dict[str, Any]:
    """The eight bodies as one stack.  A verdict that the stack without 2003 VS2 contradicts is undecided.  The planted
    stars of 2003 VS2 on the low rows take the place of its rehearsed ones."""
    if (OUT / "opened-59").read_text() != ";".join(BODIES) + "\n":
        raise ValueError("sector 59 was opened for other bodies")
    for band, expected in bw.BODIES.items():
        if (bw.OUT / f"opened-{band}").read_text() != ";".join(expected) + "\n":
            raise ValueError(f"band {band} was opened for other bodies")
    held = {**load_sums("old"), **load_sums("low"), **load_planted_86(*bw.BODIES)}
    limit = limit_px()
    names = tuple(n for n in ORDER if np.isfinite(held[f"body/{n}"]).all())
    failed = {n: int((~np.isfinite(held[f"planted/{n}"][:, SCALES])).any((1, 2, 3)).sum()) for n in ORDER}
    record: dict[str, Any] = {"limit_px": limit, "bodies": list(names), "failed_places": failed, "alone": {}}
    for name in names:
        stars = [bw.measured(held[f"planted/{name}"][k, s]) for k in range(bw.PLACES) for s in scales_of((name,))]
        record["alone"][name] = beside(bw.measure(held[f"body/{name}"]), stars)
    calls = {}
    sector_59 = tuple(n for n in names if n.startswith("59:"))
    groups = {"all": names, "without_2003_VS2": rest(names), "sector_59": sector_59}
    groups["sector_86"] = tuple(n for n in names if n not in sector_59)
    for label, group in groups.items():
        if not group:
            calls[label] = "no reading"
            continue
        light = lights(group)
        every = [p for kind in scales_of(group) for p in bw.planted_stacks(held, group, light, kind)]
        whole = beside(bw.measure(bw.stack(np.stack([held[f"body/{n}"] for n in group]), light)), every)
        record[label] = whole
        calls[label] = call_of(whole, limit)
    others = bw.verdict_of(record["without_2003_VS2"], limit) if "without_2003_VS2" in record else "no reading"
    record["calls"] = {**calls, "veto_at_any_height": others}
    record["verdict"] = joined(calls["all"], others)
    if "all" in record:
        ends = (record["all"]["excess"], *record["all"]["excess_interval"])
        passes = [bw.false_passes(v + bw.MOTION_PART) for v in ends]
        record["false_passes"] = dict(zip(("excess", "low", "high"), passes, strict=True))
    return record


def joined(whole: str, others: str) -> str:
    """The verdict of the whole stack, unless the others contradict it.  They do so by their width at any height."""
    return "undecided" if {whole, others} == {"stands", "reverses"} else whole


def star_record(found: list[dict[str, float]], body: bw.Body) -> dict[str, Any]:
    """The median core and share of light of these stars beside those of the body's planted stars."""
    record: dict[str, Any] = {"stars": len(found), "planted_core": body.core, "planted_share": body.share}
    if not found:
        return {**record, "flagged": None}
    core = np.array([s["core"] for s in found])
    record |= {"core": float(np.median(core)), "share": float(np.median([s["share"] for s in found]))}
    if len(core) < LEAST_STARS:
        return {**record, "flagged": None}
    # The standard error of a median of normal values is 1.25 times that of their mean.
    error = 1.25 * float(core.std(ddof=1)) / len(core) ** 0.5
    return {**record, "core_error": error, "flagged": abs(record["core"] - body.core) >= max(CORE_APART, 2 * error)}


def stars_cmd(directory: Path) -> None:
    """The stars in the boxes that read opened, fitted as those of sector 86.  Each box becomes a strip of its own."""
    import shutil
    import tempfile
    from unittest import mock

    if not (OUT / "verdict.json").exists():
        raise SystemExit("the verdict comes first")
    gate_strip(directory, "low")
    strip, known = bw.load_strip(directory), bodies()
    moves = {n: [(0, 0)] for n in BODIES}
    moves[BRIGHTEST[3:]] += moves_on(strip, (BRIGHTEST[3:],))[BRIGHTEST[3:]]
    data = np.load(directory / "cube.npy", mmap_mode="r")
    record: dict[str, Any] = {"flagged_from_px": CORE_APART, "least_stars": LEAST_STARS}
    for name, held in moves.items():
        found: dict[tuple[float, float], dict[str, float]] = {}
        for move in held:
            low, high, _, _ = bw.box_of(strip, known[name], move)
            with tempfile.TemporaryDirectory() as part:
                for kept in ("frames.tsv.gz", "time.npy"):
                    shutil.copy(directory / kept, part)
                corner = {"column0": int(strip.corner[0] + low[0]), "row0": int(strip.corner[1] + low[1])}
                (Path(part) / "origin.json").write_text(json.dumps(corner))
                np.save(Path(part) / "cube.npy", data[:, low[1] : high[1], low[0] : high[0]])
                with mock.patch.object(bw.hw, "gate_strip"):
                    found |= {(s["column"], s["row"]): s for s in bw.StarFits([])(("low", Path(part)))}
        record[name] = star_record(list(found.values()), known[name])
    ps.write_json(OUT / "stars-59.json", record)
    print((OUT / "stars-59.json").read_text())


def check_cmd() -> None:
    for name, record in (("rehearsal", rehearsal_record), ("verdict", verdict_record)):
        if name != "verdict" or (OUT / "verdict.json").exists():
            stored = json.loads((OUT / f"{name}.json").read_text())
            ps.compare(json.loads(json.dumps(record())), stored, name, ps.TABLE_TOLERANCE)
            print("check passed:", name)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("rehearse", "read", "judge", "stars", "check"))
    parser.add_argument("--strip", type=Path)
    args = parser.parse_args(argv)
    if args.command in ("rehearse", "read", "stars") and args.strip is None:
        parser.error("--strip is needed")
    if args.command == "rehearse":
        rehearse_cmd(args.strip)
    elif args.command == "read":
        read_cmd(args.strip)
    elif args.command == "stars":
        stars_cmd(args.strip)
    elif args.command == "judge":
        if (OUT / "verdict.json").exists():
            raise SystemExit("verdict.json exists; it is written once")
        ps.write_json(OUT / "verdict.json", verdict_record())
        print((OUT / "verdict.json").read_text())
    else:
        check_cmd()


if __name__ == "__main__":
    main()
