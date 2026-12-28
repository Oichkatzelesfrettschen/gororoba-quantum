#!/usr/bin/env python3
"""Seam geometry of the star-model residual against the tracks of CCD 4.

  seams.py rows --searches DIR --compare FILE [FILE ...] [--maps DIR] --out FILE
  seams.py split FILE --out FILE

"rows" reads compare.py records (their tracks without the duplicate rule) and counts, per row of cores, the matched,
copy and rest tracks whose median row lies within 4 px of a tile seam row; with --maps (the search's maps-ccd4-cI-J.npz)
it adds the share of map pixels above the core's threshold within 2 px of a seam row and elsewhere. TESS_DATA is the
CCD 4 work directory. "split" reads a forced-score record with 48 offsets per window (angles 0 to 337.5 degrees in
steps of 22.5 at radii 12, 18, 24 px) and takes medians over the offsets along the row and along the column.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "gororoba_quantum"))

from rules import SEAM_PX, seam_distance, seam_rows  # noqa: E402

import parallel  # noqa: E402

ROW = [1 + r * 16 + a for r in range(3) for a in (0, 8)]
COLUMN = [1 + r * 16 + a for r in range(3) for a in (4, 12)]


def map_counts(job: tuple[int, int, float], maps: Path, seams: np.ndarray) -> tuple[int, int, int, int]:
    """Pixels above threshold and pixels scored of one core's maps, within 2 px of a seam row and elsewhere."""
    c, cj, threshold = job
    best = np.load(maps / f"maps-ccd4-c{c}-{cj}.npz")["best"][0]
    d = np.array([seam_distance(cj * 256 + j, seams) for j in range(256)])
    seen = best > -1e8
    above = best > threshold
    return (
        int(above[:, d <= 2].sum()),
        int(seen[:, d <= 2].sum()),
        int(above[:, d > 2].sum()),
        int(seen[:, d > 2].sum()),
    )


def rows(searches: Path, records: list[Path], maps: Path | None) -> dict[str, Any]:
    """The seam counts per row of cores.

    The loop over records and their tracks without maps runs serially: 46 ms for rows 3 and 4 on the build host.
    """
    work = Path(os.environ["TESS_DATA"])
    first_row = json.loads((work / "binned/bins.json").read_text())["rows"][0]
    seams = seam_rows(json.loads((work / "stage2/tiles.json").read_text()), first_row)
    out: dict[str, Any] = {"seam_rows": seams.tolist(), "rows": []}
    for path in records:
        record = json.loads(path.read_text())
        cj = record["row"]
        cores = {c: json.loads((searches / f"search-ccd4-c{c}-{cj}.json").read_text()) for c in (2, 3, 4, 5)}
        near: dict[str, list[bool]] = {"matched": [], "copy": [], "rest": []}
        rest = []
        for t in record["without"]["tracks"]:
            peaks = next(
                x
                for x in cores[t["core"]]["tracks"]
                if x[0]["window"] == t["windows"][0] and x[0]["x"] == t["x"] and x[0]["y"] == t["y"]
            )
            y = float(np.median([p["y"] for p in peaks]))
            kind = "matched" if t["matched"] else "copy" if t["copy"] else "rest"
            near[kind].append(seam_distance(y, seams) <= SEAM_PX)
            if kind == "rest":
                v = np.median([[p["vx"], p["vy"]] for p in peaks], 0)
                rest.append(
                    {
                        "core": t["core"],
                        "windows": t["windows"],
                        "y": y,
                        "seam_px": seam_distance(y, seams),
                        "vx": float(v[0]),
                        "vy": float(v[1]),
                    }
                )
        entry: dict[str, Any] = {
            "row": cj,
            "within_seam_px": {k: [sum(v), len(v)] for k, v in near.items()},
            "rest": rest,
        }
        if maps is not None:
            jobs = [(c, cj, cores[c]["threshold"]) for c in (2, 3, 4, 5)]
            counts = parallel.ordered_map(partial(map_counts, maps=maps, seams=seams), jobs, min_items=1)
            above_near, seen_near, above_far, seen_far = (sum(column) for column in zip(*counts, strict=True))
            entry["map_share_near"] = above_near / seen_near
            entry["map_share_elsewhere"] = above_far / seen_far
        out["rows"].append(entry)
    return out


def split(path: Path) -> list[dict[str, Any]]:
    """Row and column medians per track; serial, 3 ms for the largest record on the build host."""

    def median(per: list[float | None], ids: list[int]) -> float | None:
        values = [v for v in (per[i] for i in ids) if v is not None]
        return float(np.median(values)) if values else None

    out = []
    for track in json.loads(path.read_text())["tracks"]:
        linked = [w for w in track["windows"] if w["k"] in track["linked"]]
        flank = track["flank"]["per_offset"]
        out.append(
            {
                "track": track["i"],
                "linked_row": [median(w["per_offset"], ROW) for w in linked],
                "linked_column": [median(w["per_offset"], COLUMN) for w in linked],
                "flank_score": track["flank"]["score"],
                "flank_row_offsets_4_or_more": sum((flank[i] or 0) >= 4 for i in ROW),
                "flank_column_offsets_4_or_more": sum((flank[i] or 0) >= 4 for i in COLUMN),
            }
        )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("rows")
    one.add_argument("--searches", type=Path, required=True)
    one.add_argument("--compare", type=Path, nargs="+", required=True)
    one.add_argument("--maps", type=Path)
    one.add_argument("--out", type=Path, required=True)
    two = commands.add_parser("split")
    two.add_argument("forced", type=Path)
    two.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = rows(args.searches, args.compare, args.maps) if args.command == "rows" else split(args.forced)
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
