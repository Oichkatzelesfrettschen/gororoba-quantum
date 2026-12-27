"""Recovery of the injected sources by flux and distance at one false-alarm threshold (record 25 of PREDICTION.md).

Usage: python completeness.py TABLES [--check]

TABLES is a tables folder of this study. For each of SIZES the threshold T is the median of the largest of the
folder's reversed core maxima under their fitted Gumbel law, as record 19 defines it, so that one false peak above
T is expected on half the CCDs. An injection is found by the list where its printed peak exceeds T by more than
the rounding of the print, and by the forced read where its forced score on its own track exceeds T.

Writes TABLES/completeness.tsv, one row for each factor and distance, each factor, each distance and the whole
CCD at each size; TABLES/completeness-limit.tsv, the flux limit of each size, the factor at which the share found
over the distances first reaches one half on a line between two factors; and TABLES/completeness-controls.tsv, the
controls of the record. The limit table also counts, for each size, the injections the list finds there and not at
the first of SIZES and the reverse, each at its own threshold, with the two-sided sign test of the pair, and the
medians of the forced score and of its null scale over the injections (added after the record).
TABLES/completeness-places.tsv, also added after the record, counts the injections of each distance by the lattice
column that holds them, with the forced reads whose flux lacks a segment of the sector: a distance has columns of
its own, so a count by distance is also a count by place. --check compares the four with their recomputation and
fails on a control that fails.
"""

from __future__ import annotations

import math
import statistics
import sys
from pathlib import Path

import background_box_size as bbs

SIZES = (15, 9, 7)
ALL = "all"
HALF = 0.5
CELL = 16
# The distances of the lattice, GRID7_DISTANCES of the search; its factors are bbs.FAINT.
DISTANCES = (33.0, 45.0, 60.0, 80.0)
COLUMNS = (
    "box_px",
    "threshold",
    "factor_of_0.91_e_s",
    "delta_au",
    "injections",
    "listed",
    "forced",
    "listed_share",
    "forced_share",
)
LIMIT_COLUMNS = (
    "box_px",
    "threshold",
    "false_peaks_expected",
    "listed",
    "forced",
    "forced_over_listed",
    "flux_limit_listed",
    "flux_limit_forced",
    "gained_over_first",
    "lost_from_first",
    "sign_test_p",
    "median_forced_score",
    "median_null_scale",
)
CONTROL_COLUMNS = ("control", "box_px", "expected", "found", "holds")
PLACE_COLUMNS = ("box_px", "delta_au", "column", "injections", "listed", "forced", "reads_without_a_segment")
Key = tuple[str, ...]


def median_threshold(values: list[float]) -> float:
    """The median of the largest of len(values) draws of the Gumbel law fitted to the values."""
    location, scale = bbs.gumbel_fit(values)
    return location + scale * math.log(len(values)) - scale * math.log(math.log(2.0))


def forced_scores(rows: bbs.Rows, size: int) -> dict[Key, float]:
    """The forced score of each injection of a size on its own track; NaN where the read has no cover."""
    found = {
        tuple(r[k] for k in bbs.KEY): float(r["snr"])
        for r in rows
        if r["kind"] == "injected" and int(r["box_px"]) == size
    }
    if not found:
        raise SystemExit(f"no forced read at {size} px")
    return found


def crossing(shares: list[tuple[float, float]]) -> str:
    """The factor at which the share first reaches one half, on a line between the two factors about it."""
    ordered = sorted(shares)
    if ordered[0][1] >= HALF:
        return f"under {ordered[0][0]:g}"
    for (low, a), (high, b) in zip(ordered, ordered[1:], strict=False):
        if a < HALF <= b:
            return f"{low + (high - low) * (HALF - a) / (b - a):.3f}"
    return f"over {ordered[-1][0]:g}"


def tables(folder: Path) -> dict[str, str]:
    forced_rows = bbs.read(folder / "forced-tracks.tsv")
    law = (
        {int(r["box_px"]): r for r in bbs.read(folder / "threshold-law.tsv")}
        if (folder / "threshold-law.tsv").exists()
        else {}
    )
    lines, limits, controls = ["\t".join(COLUMNS)], ["\t".join(LIMIT_COLUMNS)], ["\t".join(CONTROL_COLUMNS)]
    places = ["\t".join(PLACE_COLUMNS)]
    first: set[Key] | None = None
    lattice: set[Key] | None = None
    for size in SIZES:
        listed_scores = bbs.scores(bbs.read(folder / f"injections-grid7-b{size}.tsv"))
        maxima = [float(r["value"]) for r in bbs.read(folder / f"reverse-core-maxima-b{size}.tsv")]
        limit = median_threshold(maxima)
        forced = forced_scores(forced_rows, size)
        listed_found = bbs.above(listed_scores, limit)
        forced_found = {key for key, value in forced.items() if value > limit}
        first = listed_found if first is None else first
        gained, lost = len(listed_found - first), len(first - listed_found)
        keys = sorted(listed_scores, key=lambda k: (float(k[2]), float(k[3])))
        factors = sorted({k[2] for k in keys}, key=float)
        distances = sorted({k[3] for k in keys}, key=float)
        smallest = min(sum(k[2] == f and k[3] == d for k in keys) for f in factors for d in distances)
        largest = max(sum(k[2] == f and k[3] == d for k in keys) for f in factors for d in distances)
        whole = [float(f) for f in factors] == list(bbs.FAINT) and [float(d) for d in distances] == list(DISTANCES)
        lattice = set(keys) if lattice is None else lattice
        even = smallest == largest == CELL and set(forced) == set(keys) and whole and set(keys) == lattice
        seen = f"{smallest} to {largest} in {len(factors)} factors and {len(distances)} distances"
        expected = f"{CELL} a cell of the whole lattice, the places of the first size, a forced read for each"
        controls.append("\t".join(("C2", str(size), expected, seen, str(even))))
        if size in law:
            same = abs(float(law[size]["T"]) - limit) <= 0.001 and int(law[size]["recovered_at_T"]) == len(listed_found)
            printed = f"{law[size]['T']}, {law[size]['recovered_at_T']}"
            controls.append("\t".join(("C1", str(size), printed, f"{limit:.3f}, {len(listed_found)}", str(same))))
        by_factor: dict[str, list[tuple[float, float]]] = {"listed": [], "forced": []}
        for factor in (*factors, ALL):
            for distance in (*distances, ALL):
                cell = [k for k in keys if factor in (k[2], ALL) and distance in (k[3], ALL)]
                a, b = sum(k in listed_found for k in cell), sum(k in forced_found for k in cell)
                head = (str(size), f"{limit:.3f}", factor, distance, str(len(cell)), str(a), str(b))
                lines.append("\t".join((*head, f"{a / len(cell):.3f}", f"{b / len(cell):.3f}")))
                if distance == ALL and factor != ALL:
                    by_factor["listed"].append((float(factor), a / len(cell)))
                    by_factor["forced"].append((float(factor), b / len(cell)))
        ratio = f"{len(forced_found) / len(listed_found):.3f}" if listed_found else "nan"
        cells = (
            str(size),
            f"{limit:.3f}",
            f"{math.log(2.0):.2f}",
            str(len(listed_found)),
            str(len(forced_found)),
            ratio,
        )
        scales = [float(r["null_scale"]) for r in forced_rows if r["kind"] == "injected" and int(r["box_px"]) == size]
        middle = (statistics.median(v for v in forced.values() if not math.isnan(v)), statistics.median(scales))
        paired = (str(gained), str(lost), f"{bbs.sign_test(gained, lost):.2g}", *(f"{m:.3f}" for m in middle))
        limits.append("\t".join((*cells, crossing(by_factor["listed"]), crossing(by_factor["forced"]), *paired)))
        cut = {
            tuple(r[name] for name in bbs.KEY)
            for r in forced_rows
            if r["kind"] == "injected" and int(r["box_px"]) == size and "nan" in [r[s] for s in r if s[:5] == "flux_"]
        }
        for distance, column in sorted({(k[3], int(k[0])) for k in keys}, key=lambda p: (float(p[0]), p[1])):
            place = [k for k in keys if k[3] == distance and int(k[0]) == column]
            counts = (sum(k in found for k in place) for found in (listed_found, forced_found, cut))
            places.append("\t".join((str(size), distance, str(column), str(len(place)), *map(str, counts))))
    return {
        "completeness.tsv": "\n".join(lines) + "\n",
        "completeness-limit.tsv": "\n".join(limits) + "\n",
        "completeness-controls.tsv": "\n".join(controls) + "\n",
        "completeness-places.tsv": "\n".join(places) + "\n",
    }


def failed(text: str) -> list[str]:
    return [line for line in text.splitlines()[1:] if line.rsplit("\t", 1)[1] != "True"]


def main() -> None:
    args = sys.argv[1:]
    if len(args) not in (1, 2) or args[1:] not in ([], ["--check"]):
        raise SystemExit(__doc__)
    folder = Path(args[0])
    found = tables(folder)
    # A control that fails stops the script before a table is written: the counts of a lattice that lacks a cell,
    # or whose places differ between sizes, compare other injections.
    bad = failed(found["completeness-controls.tsv"])
    if bad:
        raise SystemExit("a control fails: " + "; ".join(bad))
    for name, text in found.items():
        if len(args) == 1:
            (folder / name).write_text(text)
        elif (folder / name).read_text() != text:
            raise SystemExit(f"{name} differs from its recomputation")


if __name__ == "__main__":
    main()
