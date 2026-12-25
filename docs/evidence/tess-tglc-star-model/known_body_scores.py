"""Forced scores of known bodies on their catalog tracks, the input of the known-body gate.

  known_body_scores.py score WORKDIR OUT.npz [--variant V4] [--body NAME ...] [--offset DX,DY]
  known_body_scores.py judge BEFORE.npz AFTER.npz [--found-before NAMES] [--found-after NAMES]

score runs the stage 3 images of sector 19 camera 1 CCD 3 (WORKDIR/binned, WORKDIR/stage2, a GPU) and writes, for
each body of known-body-gate/bodies.tsv, the maximum of the 3 by 3 px about its catalog position and the same maximum
at places of the core more than 10 px away. A body of class usable has a JPL 3-sigma error under 5 arcsec; class lost
marks positions without meaning, which serve as a control beside the usable tracks run backward in time. The windows
are 240 by 90 px wider than the core, so a body at 15 au stays inside. --offset moves every catalog position by
DX, DY px: a run without bodies on its tracks, the known-bad input of the gate.
judge prints the verdict of tess.known_body_gate and exits 0 for better, 1 for worse or a failed control, 3 for
undecided. A scored body without its backward track, or a failed control, exits 1. NAMES joins body names by a
semicolon.
Eight usable bodies bear a verdict on gross faults alone; the undecided verdict states the change they could show."""

from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "gororoba_quantum"), str(HERE), str(HERE / "search-limits")]

from tess.known_body_gate import Forced, controls_hold, judge  # noqa: E402

BODIES = HERE / "known-body-gate/bodies.tsv"
MARGINS = (240, 90)
NULL_STEP, NULL_FAR = 3, 10.0
ELEMENTS = ("e", "q", "tp", "node", "peri", "incl")
EXITS = {"better": 0, "worse": 1, "undecided": 3}


def read_bodies() -> list[dict[str, str]]:
    with BODIES.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def window_max(scores: np.ndarray) -> np.ndarray:
    """Maximum of the 3 by 3 px about each inner pixel; the outer ring stays without a value."""
    out = np.full(scores.shape, -np.inf)
    seen = np.where(np.isfinite(scores), scores, -np.inf)
    ny, nx = seen.shape
    around = [seen[1 + a : ny - 1 + a, 1 + b : nx - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)]
    out[1:-1, 1:-1] = np.max(around, axis=0)
    return out


def window_at(scores: np.ndarray, x: int, y: int) -> float:
    """Largest finite score of the 3 by 3 px about (x, y), clipped at the edge of the map; NaN when none is finite. A
    position within half a pixel of the upper edge of a core rounds to the pixel after its last one; the clipped
    window is then the last row or column, and no pixel farther than one from the position is read."""
    ny, nx = scores.shape
    if not (-1 <= x <= nx and -1 <= y <= ny):
        raise ValueError("the body lies outside the core")
    part = scores[max(y - 1, 0) : min(y + 2, ny), max(x - 1, 0) : min(x + 2, nx)]
    part = part[np.isfinite(part)]
    return float(part.max()) if part.size else math.nan


def body_and_null(scores: np.ndarray, x: int, y: int) -> tuple[float, np.ndarray]:
    """The window maximum at the body and at every third pixel more than NULL_FAR px away."""
    peak = window_max(scores)
    ny, nx = peak.shape
    yy, xx = np.mgrid[1 : ny - 1 : NULL_STEP, 1 : nx - 1 : NULL_STEP]
    null = peak[yy, xx][np.hypot(xx - x, yy - y) > NULL_FAR]
    return window_at(scores, x, y), null[np.isfinite(null)]


def score_cmd(
    workdir: Path, out: Path, variant: str, only: list[str], offset: tuple[float, float] = (0.0, 0.0)
) -> None:
    import in_grid_forced_scores as fs

    ccd = fs._ccd()
    ccd.set_ccd(3)
    ccd.MARGIN_COLUMNS, ccd.MARGIN_ROWS = MARGINS
    info = fs.field(workdir)
    elements = {b["name"]: b for b in fs.census.load_bodies(3)}
    kept: dict[str, np.ndarray] = {}
    for body in read_bodies():
        name = body["name"]
        if only and name not in only:
            continue
        place = {"column": float(body["column"]) + offset[0], "row": float(body["row"]) + offset[1]}
        i, j = fs.anchor_core(place, info, info["nx"], info["ny"])
        x, y = fs.anchor_pixel(place, info, i, j, ccd.CORE)
        orbit = [elements[name][k] for k in ELEMENTS]
        built = fs.core_job((workdir, i, j, [(name, orbit)], []))
        track = built["bodies"][name]["exact"].astype(np.int64)
        scorer = fs.CoreScorer(
            workdir, i, j, variant, ccd.CCD3_NULL_TRACK_SEED, built["shifts"], int(np.abs(track).max())
        )
        runs = [("body", track)] + ([("backward", track[::-1])] if body["class"] == "usable" else [])
        for kind, shifts in runs:
            score, null = body_and_null(scorer.map(shifts), x, y)
            if np.isfinite(score) and len(null) >= 100:
                kept[f"{kind}|{name}"] = np.concatenate([[score], null])
                f = Forced(score, null)
                print(name, body["class"], kind, f"score {score:.3f} z {f.z:.2f} p {f.p:.4f}", sep="\t", flush=True)
            else:
                print(name, body["class"], kind, "skip: too few bins on the images", sep="\t", flush=True)
        scorer.release()
    np.savez_compressed(out, **kept)


def load(path: Path) -> dict[str, dict[str, Forced]]:
    """The stored scores by group: usable, lost and backward."""
    kind_of = {b["name"]: b["class"] for b in read_bodies()}
    groups: dict[str, dict[str, Forced]] = {"usable": {}, "lost": {}, "backward": {}}
    with np.load(path) as data:
        for key in data.files:
            kind, name = key.split("|", 1)
            groups["backward" if kind == "backward" else kind_of[name]][name] = Forced(
                float(data[key][0]), data[key][1:]
            )
    return groups


def judge_cmd(before: Path, after: Path, found_before: set[str], found_after: set[str]) -> int:
    old, new = load(before), load(after)
    unchecked = sorted(set(new["usable"]) - set(new["backward"]))
    if unchecked:
        print("control missing: no backward track for", "; ".join(unchecked))
        return 1
    broken = controls_hold(list(new["lost"].values()), list(new["backward"].values()))
    if broken:
        print("control failed:", "; ".join(broken))
        return 1
    magnitude = {b["name"]: float(b["V"]) for b in read_bodies()}
    result = judge(old["usable"], new["usable"], magnitude, found_before, found_after)
    print(result.verdict, *result.reasons, sep="; ")
    print("smallest visible change:", ", ".join(f"{k} {v:.2f}" for k, v in result.smallest_visible.items()))
    if result.untested_groups:
        print("too few bodies to test:", ", ".join(result.untested_groups))
    return EXITS[result.verdict]


def names(text: str) -> set[str]:
    return {part.strip() for part in text.split(";") if part.strip()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("score")
    s.add_argument("workdir", type=Path)
    s.add_argument("out", type=Path)
    s.add_argument("--variant", default="V4")
    s.add_argument("--body", action="append", default=[])
    s.add_argument("--offset", type=lambda t: tuple(float(v) for v in t.split(",")), default=(0.0, 0.0))
    g = sub.add_parser("judge")
    g.add_argument("before", type=Path)
    g.add_argument("after", type=Path)
    g.add_argument("--found-before", type=names, default=set())
    g.add_argument("--found-after", type=names, default=set())
    a = parser.parse_args()
    if a.command == "score":
        score_cmd(a.workdir, a.out, a.variant, a.body, a.offset)
        return 0
    return judge_cmd(a.before, a.after, a.found_before, a.found_after)


if __name__ == "__main__":
    raise SystemExit(main())
