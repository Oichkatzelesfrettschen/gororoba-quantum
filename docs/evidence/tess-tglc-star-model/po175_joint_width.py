"""The blur width of known slow bodies in TESS sectors 59 and 86 as one stack, beside planted stars.

The record is PREDICTIONS-po175-joint-width.md beside this file.  The five bodies of sector 86 and their planted stars
come from po175_body_width.py; this script adds five bodies of sector 59 and judges the ten together.

    rehearse --strip OLD    planted stars of the sector 59 bodies on rows read before, and the judgment on stacks of
                            ten planted stars; sums-59-old.npz and rehearsal.json
    read --strip LOW        the boxes of the five bodies of sector 59, once; sums-59-low.npz
    judge                   verdict.json, after both bands of sector 86 are read by po175_body_width.py
    check                   recompute the records from the retained sums

Every record lives in blind-s19-ccd3/po175-joint-width, which also holds the JPL list of the slow bodies of sector 59
(known_bodies_ccd.py) and their places seen from TESS every 12 hours.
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
# The bodies of sector 59 in the stack.  They hold 99.4 percent of the summed squares of the light on rows 1 to 859.
BODIES = ("84922 (2003 VS2)", "(2011 UH413)", "470443 (2007 XV50)", "757460 (2003 UP292)", "(2015 AB309)")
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
# The planted stars of po175_body_width.py, then a small further blur, then the star without its neighbors.
KINDS = (*bw.KINDS, (1.0, 0.3), (1.0, 0.0))
SLIGHT, LONE = 6, 7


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


def planted(cube: np.ndarray, light: np.ndarray, body: bw.Body, mates: list[Any], kind: int) -> np.ndarray:
    """The star of one kind, with the known bodies beside it as stars of their own light."""
    scale, blur = KINDS[kind]
    for mate, path in mates if kind != LONE else []:
        cube = bw.plant(cube, path, mate.light, 0.0, mate.core, mate.share)
    return bw.plant(cube, light, body.light * scale, blur, body.core, body.share)


@dataclass
class Reader:
    """The planted stars of one body at one move, by KINDS; without a move, the body itself."""

    strip: bw.Strip

    def __call__(self, item: tuple[str, tuple[int, int] | None]) -> np.ndarray:
        name, move = item
        known = bodies()
        body = known[name]
        cube, track, light = bw.cut(self.strip, body, move or (0, 0))
        home = body.at(self.strip.parts) - light
        size = np.array(cube.shape[2:0:-1])
        mates = []
        for mate in known.values():
            path = mate.at(self.strip.parts) - home
            if mate is not body and np.isfinite(mate.core) and ((path > 0) & (path < size)).all(-1).any():
                mates.append((mate, path))
        kinds = range(len(KINDS)) if move is not None else range(1)
        try:
            cubes = (planted(cube, light, body, mates, k) if move is not None else cube for k in kinds)
            return np.stack([bw.sums(c, self.strip.times, track) for c in cubes])
        except ValueError, np.linalg.LinAlgError:
            return np.full((len(kinds), 2, len(bw.GRID) + len(bw.s86.OFFSETS_86)), np.nan)


def read_all(strip: bw.Strip, moves: dict[str, list[Any]]) -> dict[str, np.ndarray]:
    import parallel

    items = [(n, m) for n, held in moves.items() for m in held]
    found = iter(parallel.ordered_map(Reader(strip), items, min_items=2))
    return {n: np.stack([next(found) for _ in held]).astype(np.float32) for n, held in moves.items()}


def load_sums(band: str) -> dict[str, np.ndarray]:
    with np.load(OUT / f"sums-59-{band}.npz") as z:
        return {k: z[k].astype(float) for k in z.files}


def lights(names: tuple[str, ...]) -> np.ndarray:
    here = bodies()
    other = bw.bodies()
    return np.array([here[n[3:]].light if n.startswith("59:") else other[n].light for n in names])


def rest(names: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(n for n in names if n != BRIGHTEST)


def refuse_once_open(what: str) -> None:
    if (OUT / "opened-59").exists():
        raise SystemExit(f"the bodies of sector 59 are open; {what} stays as it is")
    bw.refuse_once_open(what)


def judged(by_kind: list[list[dict[str, float]]], kind: int, count: int) -> list[dict[str, Any]]:
    """Every stack of one kind beside the stacks that share none of its places."""
    found = []
    for own, k in itertools.product(range(bw.ROUNDS), range(bw.PLACES)):
        others = [
            by_kind[scale][r * bw.PLACES + j]
            for r in range(bw.ROUNDS)
            for j in range(bw.PLACES)
            if all((j + r * b - k - own * b) % bw.PLACES for b in range(count))
            for scale in bw.SCALES
        ]
        found.append(bw.compared(by_kind[kind][own * bw.PLACES + k], others))
    return found


def spread(found: list[dict[str, Any]], limit: float) -> dict[str, Any]:
    calls = [bw.verdict_of(f, limit) for f in found]
    ends = [f["excess_interval"] for f in found]
    return {
        "height": [float(np.percentile([f["height"] for f in found], q)) for q in (2.5, 50, 97.5)],
        "excess": [float(np.percentile([f["excess"] for f in found], q)) for q in (2.5, 50, 97.5)],
        "half_interval": float(np.median([(b - a) / 2 for a, b in ends])),
        "share_covering_zero": float(np.mean([a <= 0 <= b for a, b in ends])),
        "verdict_shares": {v: calls.count(v) / len(calls) for v in sorted(set(calls))},
        "stacks": len(found),
    }


def limit_px() -> float:
    return round(bw.break_even() - bw.MOTION_PART, 3)


def rehearsal_record() -> dict[str, Any]:
    """The judgment on stacks of ten planted stars, all on rows read before, and each body of sector 59 alone."""
    held, limit = {**load_sums("old"), **bw.load_sums("old")}, limit_px()
    record: dict[str, Any] = {"limit_px": limit}
    for label, names in (("all", ORDER), ("without_2003_VS2", rest(ORDER))):
        light = lights(names)
        by_kind = [bw.planted_stacks(held, names, light, kind) for kind in range(len(bw.KINDS))]
        record[label] = {
            "as_planted": spread(judged(by_kind, bw.EXPECTED, len(names)), limit),
            "blurred_0.5_px": spread(judged(by_kind, bw.BLURRED, len(names)), limit),
        }
    record["alone"] = {}
    for name in ORDER[: len(BODIES)]:
        kinds = [
            [bw.measured(held[f"planted/{name}"][k, kind]) for k in range(bw.PLACES)] for kind in range(len(KINDS))
        ]
        found = {}
        for label, kind in (
            ("as_planted", 2),
            ("blurred_0.3_px", SLIGHT),
            ("blurred_0.5_px", 5),
            ("no_neighbors", LONE),
        ):
            each = [
                bw.compared(kinds[kind][k], [kinds[s][j] for s in bw.SCALES for j in range(bw.PLACES) if j != k])
                for k in range(bw.PLACES)
            ]
            found[label] = spread(each, limit)
        record["alone"][name] = {"light": float(lights((name,))[0]), **found}
    return record


def rehearse_cmd(directory: Path) -> None:
    refuse_once_open("the rehearsal")
    gate_strip(directory, "old")
    strip, known = bw.load_strip(directory), bodies()
    paths = [b.at(np.arange(*TIMES, 0.125)) for b in known.values()]
    moves = {n: bw.places(strip, known[n], paths, bw.PLACES) for n in BODIES}
    found = read_all(strip, moves)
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
    with (OUT / "opened-59").open("x") as mark:
        mark.write(";".join(BODIES) + "\n")
    found = read_all(strip, {n: [None] for n in BODIES})
    bw.save_sums(target, {f"body/59:{n}": v[0, 0] for n, v in found.items()})


def verdict_record() -> dict[str, Any]:
    """The ten bodies as one stack.  The stack without 2003 VS2 has a veto: a verdict that it reverses is undecided."""
    if (OUT / "opened-59").read_text() != ";".join(BODIES) + "\n":
        raise ValueError("sector 59 was opened for other bodies")
    for band, expected in bw.BODIES.items():
        if (bw.OUT / f"opened-{band}").read_text() != ";".join(expected) + "\n":
            raise ValueError(f"band {band} was opened for other bodies")
    held = {**load_sums("old"), **load_sums("low"), **bw.load_sums(*bw.BODIES)}
    limit = limit_px()
    names = tuple(n for n in ORDER if np.isfinite(held[f"body/{n}"]).all())
    failed = {n: int((~np.isfinite(held[f"planted/{n}"])).any((1, 2, 3)).sum()) for n in ORDER}
    record: dict[str, Any] = {"limit_px": limit, "bodies": list(names), "failed_places": failed, "alone": {}}
    for name in names:
        stars = [bw.measured(held[f"planted/{name}"][k, s]) for k in range(bw.PLACES) for s in bw.SCALES]
        record["alone"][name] = bw.compared(bw.measure(held[f"body/{name}"]), stars)
    calls = {}
    sector_59 = tuple(n for n in names if n.startswith("59:"))
    groups = {"all": names, "without_2003_VS2": rest(names), "sector_59": sector_59}
    groups["sector_86"] = tuple(n for n in names if n not in sector_59)
    for label, group in groups.items():
        if not group:
            calls[label] = "no reading"
            continue
        light = lights(group)
        every = [p for kind in bw.SCALES for p in bw.planted_stacks(held, group, light, kind)]
        whole = bw.compared(bw.measure(bw.stack(np.stack([held[f"body/{n}"] for n in group]), light)), every)
        record[label] = whole
        calls[label] = bw.verdict_of(whole, limit)
    record["calls"] = calls
    record["verdict"] = joined(calls["all"], calls["without_2003_VS2"])
    if "all" in record:
        ends = (record["all"]["excess"], *record["all"]["excess_interval"])
        passes = [bw.false_passes(v + bw.MOTION_PART) for v in ends]
        record["false_passes"] = dict(zip(("excess", "low", "high"), passes, strict=True))
    return record


def joined(whole: str, others: str) -> str:
    return "undecided" if {whole, others} == {"stands", "reverses"} else whole


def check_cmd() -> None:
    for name, record in (("rehearsal", rehearsal_record), ("verdict", verdict_record)):
        if name != "verdict" or (OUT / "verdict.json").exists():
            stored = json.loads((OUT / f"{name}.json").read_text())
            ps.compare(json.loads(json.dumps(record())), stored, name, ps.TABLE_TOLERANCE)
            print("check passed:", name)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("rehearse", "read", "judge", "check"))
    parser.add_argument("--strip", type=Path)
    args = parser.parse_args(argv)
    if args.command == "rehearse":
        rehearse_cmd(args.strip)
    elif args.command == "read":
        read_cmd(args.strip)
    elif args.command == "judge":
        if (OUT / "verdict.json").exists():
            raise SystemExit("verdict.json exists; it is written once")
        ps.write_json(OUT / "verdict.json", verdict_record())
        print((OUT / "verdict.json").read_text())
    else:
        check_cmd()


if __name__ == "__main__":
    main()
