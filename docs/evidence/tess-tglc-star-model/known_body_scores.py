"""Forced scores of known bodies on their catalog tracks, the input of the known-body gate.

  known_body_scores.py score WORKDIR OUT.npz [--ccd 3] [--variant V4] [--body NAME ...] [--offset DX,DY]
  known_body_scores.py judge BEFORE.npz AFTER.npz [--found-before NAMES] [--found-after NAMES]
  known_body_scores.py judge-set BEFORE.tsv AFTER.tsv [--column star_z]
  known_body_scores.py judge-set TABLE.tsv --columns raw_z,star_z

score runs the stage 3 images of one CCD (3 or 4) of sector 19 camera 1 (WORKDIR/binned, WORKDIR/stage2, a GPU) and
writes, for each body of known-body-gate/bodies.tsv on that CCD, the maximum of the 3 by 3 px about its catalog position and the same maximum
at places of the core more than 10 px away. A body of class usable has a JPL 3-sigma error under 5 arcsec; class lost
marks positions without meaning, which serve as a control beside the usable tracks run backward in time. The windows
are 240 by 90 px wider than the core, so a body at 15 au stays inside. --offset moves every catalog position by
DX, DY px: a run without bodies on its tracks, the known-bad input of the gate.
judge prints the verdict of tess.known_body_gate and exits 0 for better, 1 for worse or a failed control, 3 for
undecided. A scored body without its backward track in either run, a body
or control scored in one run only, or a failed control exits 1; the verdict on the common bodies is still printed. NAMES joins body names by a
semicolon.
Eight usable bodies bear a verdict on gross faults alone; the undecided verdict states the change they could show.

judge-set takes the second verdict, from a large asteroid set: two tables in the format of
asteroid-calibration/asteroid-scores.tsv, or two columns of one table. It pairs bodies by name and groups them by the
core column. The before table alone chooses the bodies: one whose before score is not positive, and then one capped
before (a capped score sits at the clip), is left out. A kept body whose after score is below 0.1 times its before
score, a score at or below zero included, enters at that floor, a loss of 90 percent. A kept body capped after stays
with its score, a lower bound of its gain. It exits like judge. A body in one table only gives no verdict and exit 1."""

from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "gororoba_quantum"), str(HERE), str(HERE / "search-limits")]

from tess.known_body_gate import Forced, controls_hold, judge, judge_set  # noqa: E402

BODIES = HERE / "known-body-gate/bodies.tsv"
# The smallest after score of judge-set, as a ratio of the before score of the same body.
AFTER_FLOOR = 0.1
MARGINS = (240, 90)
NULL_STEP, NULL_FAR = 3, 10.0
ELEMENTS = ("e", "q", "tp", "node", "peri", "incl")
CCDS = (3, 4)
EXITS = {"better": 0, "worse": 1, "undecided": 3}


def null_seed_name(ccd: int) -> str:
    """The engine's constant that seeds the null tracks of one CCD's retained search passes."""
    if ccd not in CCDS:
        raise ValueError(f"the known-body gate holds bodies of the CCDs {CCDS}, not {ccd}")
    return "CCD3_NULL_TRACK_SEED" if ccd == 3 else "NULL_TRACK_SEED"


def bodies_of(ccd: int) -> list[dict[str, str]]:
    return [b for b in read_bodies() if int(b["ccd"]) == ccd]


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
    """Largest finite score of the 3 by 3 px about (x, y); NaN when the window does not lie inside the map or holds
    no finite score. A window cut by the edge has fewer pixels than the windows of the null, so its maximum is no
    score of the same kind; the caller skips such a body and says so."""
    ny, nx = scores.shape
    if not (1 <= x <= nx - 2 and 1 <= y <= ny - 2):
        return math.nan
    part = scores[y - 1 : y + 2, x - 1 : x + 2]
    part = part[np.isfinite(part)]
    return float(part.max()) if part.size else math.nan


def skip_reason(score: float, null_count: int, x: int, y: int, size: int) -> str:
    """Why a track has no forced score: its window leaves the core, holds no finite score, or the null is too small."""
    if not (1 <= x <= size - 2 and 1 <= y <= size - 2):
        return "the window crosses the edge of the core"
    if not math.isfinite(score):
        return "no finite score in the window"
    if null_count < 100:
        return "fewer than 100 null places"
    raise ValueError("the track has a score")


def body_and_null(scores: np.ndarray, x: int, y: int) -> tuple[float, np.ndarray]:
    """The window maximum at the body and at every third pixel more than NULL_FAR px away."""
    peak = window_max(scores)
    ny, nx = peak.shape
    yy, xx = np.mgrid[1 : ny - 1 : NULL_STEP, 1 : nx - 1 : NULL_STEP]
    null = peak[yy, xx][np.hypot(xx - x, yy - y) > NULL_FAR]
    return window_at(scores, x, y), null[np.isfinite(null)]


def score_cmd(
    workdir: Path,
    out: Path,
    variant: str,
    only: list[str],
    offset: tuple[float, float] = (0.0, 0.0),
    number: int = 3,
) -> None:
    import in_grid_forced_scores as fs

    seed_name = null_seed_name(number)
    ccd = fs._ccd()
    ccd.set_ccd(number)
    ccd.MARGIN_COLUMNS, ccd.MARGIN_ROWS = MARGINS
    info = fs.field(workdir)
    elements = {b["name"]: b for b in fs.census.load_bodies(number)}
    kept: dict[str, np.ndarray] = {}
    for body in bodies_of(number):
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
            workdir, i, j, variant, getattr(ccd, seed_name), built["shifts"], int(np.abs(track).max())
        )
        runs = [("body", track)] + ([("backward", track[::-1])] if body["class"] == "usable" else [])
        for kind, shifts in runs:
            score, null = body_and_null(scorer.map(shifts), x, y)
            if np.isfinite(score) and len(null) >= 100:
                kept[f"{kind}|{name}"] = np.concatenate([[score], null])
                f = Forced(score, null)
                print(name, body["class"], kind, f"score {score:.3f} z {f.z:.2f} p {f.p:.4f}", sep="\t", flush=True)
            else:
                why = skip_reason(score, len(null), x, y, ccd.CORE)
                print(name, body["class"], kind, f"skip: {why}", sep="\t", flush=True)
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
    incomplete = False
    for label, run in (("before", old), ("after", new)):
        unchecked = sorted(set(run["usable"]) - set(run["backward"]))
        if unchecked:
            print(f"control missing in the {label} run: no backward track for", "; ".join(unchecked))
            incomplete = True
    for group in ("usable", "lost", "backward"):
        once = sorted(set(old[group]) ^ set(new[group]))
        if once:
            print(f"scored in one run only ({group}):", "; ".join(once))
            incomplete = True
    unknown = sorted((found_before | found_after) - (set(old["usable"]) | set(new["usable"])))
    if unknown:
        print("blind finds outside the scored bodies:", "; ".join(unknown))
        return 1
    failed = False
    for label, run in (("before", old), ("after", new)):
        broken = controls_hold(list(run["lost"].values()), list(run["backward"].values()))
        if broken:
            print(f"control failed in the {label} run:", "; ".join(broken))
            failed = True
    if failed:
        return 1
    both = set(old["usable"]) & set(new["usable"])
    if not both:
        print("no usable body is scored in both runs")
        return 1
    magnitude = {b["name"]: float(b["V"]) for b in read_bodies()}
    result = judge(
        {n: f for n, f in old["usable"].items() if n in both},
        {n: f for n, f in new["usable"].items() if n in both},
        magnitude,
        found_before & both,
        found_after & both,
    )
    head = "on the bodies scored in both runs:" if incomplete else "verdict:"
    print(f"{head} {result.verdict}", *result.reasons, sep="; ")
    print("smallest visible change:", ", ".join(f"{k} {v:.2f}" for k, v in result.smallest_visible.items()))
    if result.untested_groups:
        print("too few bodies to test:", ", ".join(result.untested_groups))
    if incomplete:
        print("the two runs do not cover the same bodies and controls: no verdict")
        return 1
    return EXITS[result.verdict]


def read_set(path: Path, column: str) -> dict[str, tuple[float, bool, int]]:
    """Score, capped flag and core of each body of a score table; the capped column of X_z is X_capped."""
    if not column.endswith("_z"):
        raise ValueError(f"a score column ends in _z, not {column}")
    capped = column.removesuffix("_z") + "_capped"
    with path.open(newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        missing = sorted({"name", "core", column, capped} - set(reader.fieldnames or ()))
        if missing:
            raise ValueError(f"{path.name} lacks the columns {', '.join(missing)}")
        rows = list(reader)
    if any(r[capped] not in ("0", "1") for r in rows):
        raise ValueError(f"{path.name}: {capped} holds 0 or 1")
    table = {r["name"]: (float(r[column]), r[capped] == "1", int(r["core"])) for r in rows}
    if len(table) != len(rows):
        raise ValueError(f"{path.name} names a body twice")
    return table


@dataclass(frozen=True)
class Pairs:
    """The kept bodies of two tables, and the count of each rule that left out or changed bodies."""

    z_before: np.ndarray
    z_after: np.ndarray
    groups: np.ndarray
    one_table: int
    not_positive: int
    capped: int
    floored: int
    after_not_positive: int
    after_capped: int


def paired_bodies(before: Path, after: Path, column_before: str, column_after: str) -> Pairs:
    """The before table alone chooses the bodies, so that a change cannot remove the bodies it hurts; an after score
    below AFTER_FLOOR times the before score enters at that floor."""
    old, new = read_set(before, column_before), read_set(after, column_after)
    both = [name for name in old if name in new]
    if any(old[n][2] != new[n][2] for n in both):
        raise ValueError("the two tables put a body in different cores")
    z = np.array([[old[n][0], new[n][0]] for n in both], float).reshape(-1, 2)
    positive = z[:, 0] > 0
    capped = np.array([old[n][1] for n in both], bool)
    kept = positive & ~capped
    z_before, z_after = z[kept, 0], z[kept, 1]
    floor = AFTER_FLOOR * z_before
    return Pairs(
        z_before,
        np.maximum(z_after, floor),
        np.array([old[n][2] for n in both], int)[kept],
        len(set(old) ^ set(new)),
        int((~positive).sum()),
        int((positive & capped).sum()),
        int((z_after < floor).sum()),
        int((z_after <= 0).sum()),
        int((np.array([new[n][1] for n in both], bool) & kept).sum()),
    )


def judge_set_cmd(before: Path, after: Path, column_before: str, column_after: str) -> int:
    try:
        pairs = paired_bodies(before, after, column_before, column_after)
        print(
            f"bodies kept {len(pairs.z_before)}; left out: {pairs.not_positive} with a before score not positive, "
            f"{pairs.capped} capped before; in one table only {pairs.one_table}"
        )
        print(
            f"kept: {pairs.floored} at the floor of {AFTER_FLOOR} times the before score "
            f"({pairs.after_not_positive} with a score not positive), {pairs.after_capped} capped after"
        )
        result = judge_set(pairs.z_before, pairs.z_after, pairs.groups)
    except ValueError as error:
        print(f"no verdict: {error}")
        return 1
    head = "on the bodies of both tables:" if pairs.one_table else "verdict:"
    print(f"{head} {result.verdict}")
    print(
        f"mean ln ratio {result.mean_log_ratio:+.4f}, standard error {result.standard_error:.4f} "
        f"over {result.groups} cores; smallest visible change: ratio {result.smallest_visible_ratio:.4f}"
    )
    if pairs.one_table:
        print("the two tables do not cover the same bodies: no verdict")
        return 1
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
    s.add_argument("--ccd", type=int, choices=CCDS, default=3)
    s.add_argument("--body", action="append", default=[])
    s.add_argument("--offset", type=lambda t: tuple(float(v) for v in t.split(",")), default=(0.0, 0.0))
    g = sub.add_parser("judge")
    g.add_argument("before", type=Path)
    g.add_argument("after", type=Path)
    g.add_argument("--found-before", type=names, default=set())
    g.add_argument("--found-after", type=names, default=set())
    j = sub.add_parser("judge-set")
    j.add_argument("tables", type=Path, nargs="+")
    which = j.add_mutually_exclusive_group()
    which.add_argument("--column", default="star_z")
    which.add_argument("--columns", type=lambda t: t.split(","))
    a = parser.parse_args()
    if a.command == "judge-set":
        columns = a.columns or [a.column, a.column]
        if len(a.tables) != (1 if a.columns else 2) or len(columns) != 2:
            parser.error("judge-set takes BEFORE.tsv AFTER.tsv, or TABLE.tsv --columns BEFORE,AFTER")
        return judge_set_cmd(a.tables[0], a.tables[-1], columns[0], columns[1])
    if a.command == "score":
        score_cmd(a.workdir, a.out, a.variant, a.body, a.offset, a.ccd)
        return 0
    return judge_cmd(a.before, a.after, a.found_before, a.found_after)


if __name__ == "__main__":
    raise SystemExit(main())
