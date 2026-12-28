"""Conditional blind listings by detector. The Gumbel thresholds are single-size extrapolations."""

import csv
import math
from itertools import combinations
from pathlib import Path

import background_box_size as boxes
import completeness

from tess.selection import recovery_by_cell

WIDTHS = (5, 7, 9, 15)
FOLDERS = {"13": "tables", "14": "tables-ccd4", "32": "tables-cam3-ccd2"}


def tables(chip, width):
    base = Path(boxes.__file__).parent / FOLDERS[chip]
    if width == 5 and chip != "13":
        base = Path(boxes.__file__).parent / "whole-ccd"
        suffix = "-b5.tsv"
    else:
        suffix = f"-b{width}.tsv"
    stem = f"c{chip}-" if width == 5 and chip != "13" else ""
    values = boxes.scores(boxes.read(base / (stem + "injections-grid7" + suffix)))
    rev = boxes.read(base / (stem + "reverse-core-maxima" + suffix))
    if (
        len(values) != 256
        or len({k[:2] for k in values}) != 256
        or len(rev) != 64
        or {r["core"] for r in rev} != {f"{i},{j}" for i in range(8) for j in range(8)}
    ):
        raise ValueError("incomplete inputs")
    if chip == "14" and width == 5:
        pilot = Path(boxes.__file__).parent / FOLDERS[chip] / "pilot"
        reference = boxes.scores(boxes.read(pilot / "injections-grid7-b5.tsv"))
        maxima = boxes.read(pilot / "reverse-core-maxima-b5.tsv")
        match = sum(str(v) == str(values[k]) for k, v in reference.items())
        same = sum(r in rev for r in maxima)
        if (match, same) != (64, 16):
            raise ValueError("historical 5-pixel pilot mismatch")
    return values, [float(r["value"]) for r in rev]


def cut(data, p):
    loc, scale = boxes.gumbel_fit(data)
    return loc + scale * math.log(64 / -math.log1p(-p))


def run(chip):
    grids = {w: tables(chip, w) for w in WIDTHS}
    if any(g.keys() != grids[15][0].keys() for g, _ in grids.values()):
        raise ValueError("inconsistent tracks")
    counts = []
    cells = []
    subsets = []
    for level in (0.5, 0.05):
        hits = {}
        for w, (sites, rev) in grids.items():
            threshold = cut(rev, level)
            if level == 0.5 and not math.isclose(threshold, completeness.median_threshold(rev)):
                raise ValueError("changed historical rule")
            hits[w] = boxes.above(sites, threshold)
            groups = list(recovery_by_cell((key[2:], key[:2], key in hits[w]) for key in sites))
            if len(groups) != 16 or any(n != 16 for _, n, *_ in groups):
                raise ValueError("incomplete cell")
            for (factor, distance), n, k, _fraction, low, high in sorted(groups):
                cells.append([chip, level, w, factor, distance, n, k, f"{low:.4f}", f"{high:.4f}"])
        for w, (sites, rev) in grids.items():
            threshold = cut(rev, level)
            counts.append(
                [
                    chip,
                    level,
                    w,
                    f"{threshold:.5f}",
                    len(hits[w]),
                    len(hits[w] - hits[15]),
                    len(hits[15] - hits[w]),
                    sum(math.isnan(v) for v in sites.values()),
                    sum(abs(v - threshold) <= boxes.ROUNDING for v in sites.values()),
                ]
            )
        for n in range(1, 5):
            for subset in combinations(WIDTHS, n):
                union = set.union(*(hits[w] for w in subset))
                shared = set.intersection(*(hits[w] for w in subset))
                high = max(len(hits[w]) for w in subset)
                joint = set.union(*(boxes.above(grids[w][0], cut(grids[w][1], level / n)) for w in subset))
                subsets.append(
                    [
                        chip,
                        level,
                        "+".join(map(str, subset)),
                        len(shared),
                        len(union),
                        high,
                        len(union) - high,
                        len(joint),
                    ]
                )
    return counts, cells, subsets


if __name__ == "__main__":
    all_rows = [run(c) for c in FOLDERS]
    for k, (file, header) in enumerate(
        [
            ("counts", "ccd model_p width threshold listed gained_vs_15 lost_vs_15 missing rounding"),
            ("cells", "ccd model_p width factor au n listed wilson_low wilson_high"),
            ("subsets", "ccd model_p widths all any best added bonferroni_any"),
        ]
    ):
        with Path(file + ".tsv").open("x") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(header.split())
            for grid in all_rows:
                writer.writerows(grid[k])
