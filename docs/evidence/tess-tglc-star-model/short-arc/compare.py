#!/usr/bin/env python3
"""Linked tracks of one row of CCD 4 cores against the census: without and with the duplicate rule, then the seam rule.

  compare.py ROW RADIUS SPEED --searches DIR --cache DIR [--cache DIR ...] [--out FILE]

TESS_EV and TESS_DATA as in census.py; no network. --searches holds search-ccd4-cI-ROW.json for I in 2 to 5, and every
--cache the Horizons answers census.py writes. RADIUS (px) and SPEED (px/d) are the duplicate rule's limits. "seam"
applies the seam rule to the tracks the duplicate rule keeps. A census candidate without a Horizons answer in the
caches stops the run with exit 2 before any score: a partial census lowers the eligible count and turns its bodies'
tracks into unmatched ones.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from scipy.interpolate import CubicSpline

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "gororoba_quantum"))

from census import CORE, CORES, Census, read_track  # noqa: E402
from rules import MATCH_PX, match_body, merge, on_seam, seam_rows  # noqa: E402

import parallel  # noqa: E402

VMAX, COPY_PX, COPY_SPEED = 19.5, 7.0, 2.05
# search.py writes -1e9 as the largest score of a window without a stack
EMPTY_SCORE = -1e8
SHIFTS = ((0, 0), (40, 0), (0, 40), (-40, -40))


def series(
    body: dict[str, Any], caches: list[Path], day: np.ndarray, center: np.ndarray
) -> tuple[list[np.ndarray], np.ndarray] | str:
    """A body's (ra, dec) at the window centers and one day to each side and its V at the centers, or why not."""
    answer = read_track(body, caches, len(day))
    if isinstance(answer, str):
        return answer
    radec, magnitude = answer
    ra = CubicSpline(day, np.degrees(np.unwrap(np.radians(radec[:, 0]))))
    dec = CubicSpline(day, radec[:, 1])
    brightness = CubicSpline(day, np.nan_to_num(magnitude, nan=99.0))
    return [np.stack([ra(t) % 360, dec(t)], 1) for t in (center, center + 1, center - 1)], brightness(center)


def score_core(
    record: dict[str, Any],
    *,
    row: int,
    position: np.ndarray,
    velocity: np.ndarray,
    magnitude: np.ndarray,
    names: list[str],
    rule: tuple[float, float] | None,
    seams: np.ndarray | None,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """One core's counts, its eligible body-core pairs and its tracks."""
    ci = record["core"][0]
    pairs: list[dict[str, Any]] = []
    tracks = record["tracks"]
    if rule is not None:
        tracks = [tracks[i] for i in merge(tracks, *rule)]
    if seams is not None:
        tracks = [t for t in tracks if not on_seam(t, seams)]
    bins = np.array(record["bins"])
    low = np.array([ci * CORE, row * CORE])
    inside = ((position >= low) & (position < low + CORE)).all(2) & (bins >= 12)[None]
    two = (inside[:, 1:] & inside[:, :-1]).any(1)
    # A window whose largest score is the search's empty-map value holds no stack and can give no peak.
    scored = inside & (np.array(record["real_max"]) > EMPTY_SCORE)[None]
    supported = (scored[:, 1:] & scored[:, :-1]).any(1)
    within = np.where(inside, magnitude, np.nan)
    mean = np.full(len(names), np.nan)
    seen = np.isfinite(within).any(1)
    mean[seen] = np.nanmean(within[seen], 1)
    for i in np.nonzero(two & (mean <= VMAX))[0]:
        linked = max(
            (
                sum(
                    np.hypot(p["x"] - position[i, p["window"], 0], p["y"] - position[i, p["window"], 1]) <= MATCH_PX
                    for p in track
                )
                for track in tracks
            ),
            default=0,
        )
        pairs.append(
            {
                "core": ci,
                "name": names[i],
                "V": float(mean[i]),
                "recovered": bool(linked >= 2),
                "supported": bool(supported[i]),
            }
        )
    counts = []
    mine: list[dict[str, Any]] = []
    for k, (sx, sy) in enumerate(SHIFTS):
        primary = copies = 0
        for track in tracks:
            windows = [p["window"] for p in track]
            xy = np.array([[p["x"] + sx, p["y"] + sy] for p in track])
            peak_velocity = np.array([[p["vx"], p["vy"]] for p in track])
            distance = np.hypot(*(position[:, windows] - xy).transpose(2, 0, 1))
            body, matched = match_body(distance)
            bright = np.median(np.nan_to_num(magnitude[:, windows], nan=99.0), 1) <= VMAX
            near = np.where(bright, np.median(distance, 1), np.inf)
            j = int(np.argmin(near))
            speed = float(np.median(np.hypot(*(velocity[j, windows] - peak_velocity).T)))
            copy = bool(near[j] <= COPY_PX and speed <= COPY_SPEED)
            primary += matched
            copies += copy
            if k == 0:
                mine.append(
                    {
                        "core": ci,
                        "windows": windows,
                        "x": track[0]["x"],
                        "y": track[0]["y"],
                        "score": max(p["score"] for p in track),
                        "matched": names[body] if matched else None,
                        "copy": (not matched) and copy,
                    }
                )
        counts.append((primary, copies))
    eligible = list(pairs)
    unmatched = [t for t in mine if t["matched"] is None]
    summed = {
        "core": ci,
        "threshold": record["threshold"],
        "peaks": sum(map(len, record["peaks"])),
        "eligible": len(eligible),
        "recovered": sum(p["recovered"] for p in eligible),
        "supported": sum(p["supported"] for p in eligible),
        "supported_recovered": sum(p["supported"] and p["recovered"] for p in eligible),
        "tracks": len(mine),
        "unmatched": len(unmatched),
        "copies": sum(t["copy"] for t in unmatched),
        "shifted": counts[1:],
    }
    return summed, pairs, mine


class Row:
    """The census of one row of cores at the window centers of its search records."""

    def __init__(self, census: Census, row: int, searches: Path) -> None:
        self.row = row
        bodies = census.candidates(row)
        self.n = len(bodies)
        self.names: list[str] = []
        self.bad: dict[str, list[str]] = {}
        self.searches = {i: json.loads((searches / f"search-ccd4-c{i}-{row}.json").read_text()) for i in CORES}
        center = np.array(self.searches[CORES[0]]["center"])
        one = partial(series, caches=census.caches, day=census.day, center=center)
        sky, magnitudes = [], []
        for body, answer in zip(bodies, parallel.ordered_map(one, bodies), strict=True):
            if isinstance(answer, str):
                self.bad.setdefault(answer, []).append(body["name"])
                continue
            sky.append(answer[0])
            magnitudes.append(answer[1])
            self.names.append(body["name"])

        def place(k: int) -> np.ndarray:
            pixels = census.pixels(np.concatenate([s[k] for s in sky]))
            return pixels.reshape(len(sky), len(center), 2)

        self.position = place(0)
        self.velocity = (place(1) - place(2)) / 2
        self.magnitude = np.stack(magnitudes)
        self.magnitude[self.magnitude > 90] = np.nan

    def score(self, rule: tuple[float, float] | None, seams: np.ndarray | None = None) -> dict[str, Any]:
        records = [self.searches[ci] for ci in CORES]
        for ci, record in zip(CORES, records, strict=True):
            if record["ccd"] != 4 or record["core"] != [ci, self.row]:
                raise SystemExit(f"search record of core ({ci}, {self.row}) names another core")
        one = partial(
            score_core,
            row=self.row,
            position=self.position,
            velocity=self.velocity,
            magnitude=self.magnitude,
            names=self.names,
            rule=rule,
            seams=seams,
        )
        cores: list[dict[str, Any]] = []
        pairs: list[dict[str, Any]] = []
        listed: list[dict[str, Any]] = []
        for summed, eligible, mine in parallel.ordered_map(one, records, min_items=1):
            cores.append(summed)
            pairs += eligible
            listed += mine
        total: dict[str, Any] = {
            k: sum(r[k] for r in cores)
            for k in ("eligible", "recovered", "supported", "supported_recovered", "tracks", "unmatched", "copies")
        }
        total["distinct_eligible"] = len({p["name"] for p in pairs})
        total["distinct_recovered"] = len({p["name"] for p in pairs if p["recovered"]})
        total["distinct_matched"] = len({(t["core"], t["matched"]) for t in listed if t["matched"]})
        total["shifted"] = [[sum(r["shifted"][k][m] for r in cores) for m in (0, 1)] for k in range(3)]
        return {"cores": cores, "pooled": total, "pairs": pairs, "tracks": listed}


def summary(scored: dict[str, Any]) -> str:
    p = scored["pooled"]
    t = p["tracks"]
    return (
        f"recovered {p['recovered']}/{p['eligible']} ({p['recovered'] / p['eligible']:.3f}), tracks {t}, "
        f"unmatched {p['unmatched']} ({p['unmatched'] / t:.3f}), copies {p['copies']}, "
        f"rest {p['unmatched'] - p['copies']}, matched body-core {p['distinct_matched']}, "
        f"distinct {p['distinct_recovered']}/{p['distinct_eligible']}, "
        f"chance primary {[s[0] for s in p['shifted']]} copy {[s[1] for s in p['shifted']]}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("row", type=int)
    parser.add_argument("radius", type=float)
    parser.add_argument("speed", type=float)
    parser.add_argument("--searches", type=Path, required=True)
    parser.add_argument("--cache", type=Path, action="append", required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    work = Path(os.environ["TESS_DATA"])
    first_row = json.loads((work / "binned/bins.json").read_text())["rows"][0]
    seams = seam_rows(json.loads((work / "stage2/tiles.json").read_text()), first_row)
    row = Row(Census(args.cache), args.row, args.searches)
    missing = len(row.bad.get("not fetched", []))
    if missing:
        print(f"{missing} of {row.n} census candidates have no Horizons answer in the caches; no record written")
        sys.exit(2)
    rule = (args.radius, args.speed)
    out = {
        "row": args.row,
        "R": args.radius,
        "DV": args.speed,
        "candidates": row.n,
        "unusable": row.bad,
        "without": row.score(None),
        "with": row.score(rule),
        "seam": row.score(rule, seams),
    }
    print("candidates", row.n, "unusable", {k: len(v) for k, v in row.bad.items()})
    for name in ("without", "with", "seam"):
        print(name, summary(out[name]))
        for core in out[name]["cores"]:
            print("   ", core)
    if args.out:
        args.out.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
