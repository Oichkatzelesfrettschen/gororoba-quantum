"""The reversed neighbor of a peak: whether the other pass has a peak close by (PREDICTION.md, third read).

Usage, with TABLES the tables directory beside this file:
  python reversed_neighbor.py table TABLES [--check]   TABLES/peaks-NAME.tsv -> TABLES/neighbor.tsv,
                                                        TABLES/neighbor-bodies.tsv, TABLES/neighbor-threshold.tsv,
                                                        TABLES/neighbor-controls.tsv

A forward peak has a neighbor at radius RHO when a reversed peak of the table lies within RHO px of it, and a
reversed peak when a forward peak does. neighbor.tsv gives, for each table, set and radius, the peaks, those with
a neighbor, the share, and the share expected of places drawn evenly over the CCD. neighbor-bodies.tsv gives each
body that background-box-size reads at its reference size on a CCD of BODIES: its largest forward peak within
BODY_RADIUS px of its catalogued place and the distance to the nearest reversed peak, with empty cells where the
table holds no such peak. neighbor-threshold.tsv gives
the largest reversed peak of each table and the largest that has no forward neighbor at each radius.
neighbor-controls.tsv, added after the read, gives the share of the forward peaks of each table that lie within
each radius of the reversed peaks of the same table moved by each of SHIFTS, and of the reversed peaks of each
other table at the same detector pixels: two baselines that keep the counts and the clustering of the lists and
remove the shared place. The script takes no random input.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import orbit_contrast as oc  # noqa: E402

RADII = (3.0, 10.0)
SIDE = 2048
BODY_RADIUS = 4.0
BRIGHT = 6.2
# The table folders of background-box-size that hold the bodies of a CCD of these peak tables.
BODIES = {"cam1-ccd3": "tables", "cam1-ccd4": "tables-ccd4"}
BOX = HERE.parent / "background-box-size"
NEIGHBOR_COLUMNS = ("ccd", "set", "radius_px", "peaks", "with_neighbor", "share", "share_if_even")
BODY_COLUMNS = ("ccd", "body", "column", "row", "snr", "nearest_reversed_px", "nearest_reversed_snr")
THRESHOLD_COLUMNS = ("ccd", "radius_px", "largest_reversed", "largest_without_neighbor", "reversed_dropped")
CONTROL_COLUMNS = ("ccd", "radius_px", "reversed_of", "shift_px", "forward", "with_neighbor", "share")
# Four times the largest radius and under a sixth of a core, in the eight directions.
SHIFTS = ((40, 0), (-40, 0), (0, 40), (0, -40), (40, 40), (-40, -40), (40, -40), (-40, 40))
Point = tuple[float, float, float]


def points(rows: oc.Rows, name: str) -> list[Point]:
    return [(float(r["column"]), float(r["row"]), float(r["snr"])) for r in rows if r["pass"] == name]


class Cells:
    """The peaks of one pass in square cells of the largest radius, so a query reads nine cells."""

    def __init__(self, pool: list[Point]) -> None:
        self.size = max(RADII)
        self.cells: dict[tuple[int, int], list[Point]] = {}
        for p in pool:
            self.cells.setdefault((int(p[0] // self.size), int(p[1] // self.size)), []).append(p)

    def within(self, p: Point, radius: float) -> bool:
        i, j = int(p[0] // self.size), int(p[1] // self.size)
        return any(
            math.hypot(p[0] - q[0], p[1] - q[1]) <= radius
            for a in (i - 1, i, i + 1)
            for b in (j - 1, j, j + 1)
            for q in self.cells.get((a, b), [])
        )


def nearest(p: Point, pool: list[Point]) -> tuple[float, Point]:
    return min((math.hypot(p[0] - q[0], p[1] - q[1]), q) for q in pool)


def share_if_even(count: int, radius: float) -> float:
    """The chance that one or more of count places drawn evenly over the CCD lie within the radius of a place."""
    return 1.0 - math.exp(-count * math.pi * radius * radius / (SIDE * SIDE))


def body_rows(name: str, forward: list[Point], reverse: list[Point]) -> list[tuple[str, ...]]:
    found: list[tuple[str, ...]] = []
    for body in oc.read(BOX / BODIES[name] / "known-body-condition.tsv"):
        if body["read"] != "True":
            continue
        place = (float(body["column"]), float(body["row"]), 0.0)
        near = [q for q in forward if math.hypot(place[0] - q[0], place[1] - q[1]) <= BODY_RADIUS]
        if not near:
            # A body read under the floor of the peak tables has no peak in them (the amendment of the third read).
            found.append((name, body["name"], "", "", "", "", ""))
            continue
        peak = max(near, key=lambda q: q[2])
        distance, other = nearest(peak, reverse)
        cells = (f"{peak[0]:.0f}", f"{peak[1]:.0f}", f"{peak[2]:.3f}", f"{distance:.1f}", f"{other[2]:.3f}")
        found.append((name, body["name"], *cells))
    return found


def control_rows(pools: dict[str, tuple[list[Point], list[Point]]]) -> list[tuple[str, ...]]:
    """Forward peaks beside the reversed peaks of their table moved by a shift, and beside those of each other table."""
    rows: list[tuple[str, ...]] = []
    for name, (forward, reverse) in pools.items():
        against = {
            (name, shift): Cells([(q[0] + shift[0], q[1] + shift[1], q[2]) for q in reverse])
            for shift in ((0, 0), *SHIFTS)
        }
        against |= {(other, (0, 0)): Cells(pools[other][1]) for other in pools if other != name}
        for radius in RADII:
            for (source, shift), cells in against.items():
                hits = sum(cells.within(p, radius) for p in forward)
                share = f"{hits / len(forward):.4f}"
                rows.append(
                    (name, f"{radius:g}", source, f"{shift[0]},{shift[1]}", str(len(forward)), str(hits), share)
                )
    return rows


def tables(folder: Path) -> dict[str, str]:
    pools: dict[str, tuple[list[Point], list[Point]]] = {}
    neighbor = ["\t".join(NEIGHBOR_COLUMNS)]
    bodies = ["\t".join(BODY_COLUMNS)]
    threshold = ["\t".join(THRESHOLD_COLUMNS)]
    for path in sorted(folder.glob("peaks-*.tsv")):
        name = path.stem.removeprefix("peaks-")
        rows = oc.read(path)
        forward, reverse, injection = (points(rows, k) for k in ("forward", "reverse", "injection"))
        if not forward or not reverse:
            raise SystemExit(f"{path.name}: a pass without peaks")
        pools[name] = (forward, reverse)
        against = {"forward": Cells(reverse), "reverse": Cells(forward), "injection": Cells(reverse)}
        sets = {
            "forward": forward,
            f"forward, snr {BRIGHT} and more": [p for p in forward if p[2] >= BRIGHT],
            f"forward, snr under {BRIGHT}": [p for p in forward if p[2] < BRIGHT],
            "reverse": reverse,
            "injection": injection,
        }
        for label, members in sets.items():
            if not members:
                continue
            other = against[label.split(",")[0]]
            even = len(forward if label == "reverse" else reverse)
            for radius in RADII:
                hits = sum(other.within(p, radius) for p in members)
                share = f"{hits / len(members):.4f}"
                cells = (name, label, f"{radius:g}", len(members), hits, share, f"{share_if_even(even, radius):.4f}")
                neighbor.append("\t".join(map(str, cells)))
        for radius in RADII:
            kept = [p for p in reverse if not against["reverse"].within(p, radius)]
            largest = f"{max(p[2] for p in reverse):.3f}"
            row = (name, f"{radius:g}", largest, f"{max(p[2] for p in kept):.3f}", str(len(reverse) - len(kept)))
            threshold.append("\t".join(row))
        if name in BODIES:
            bodies += ["\t".join(r) for r in body_rows(name, forward, reverse)]
    return {
        "neighbor.tsv": "\n".join(neighbor) + "\n",
        "neighbor-bodies.tsv": "\n".join(bodies) + "\n",
        "neighbor-threshold.tsv": "\n".join(threshold) + "\n",
        "neighbor-controls.tsv": "\n".join(["\t".join(CONTROL_COLUMNS), *("\t".join(r) for r in control_rows(pools))])
        + "\n",
    }


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["table"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        folder = Path(args[1])
        for name, text in tables(folder).items():
            if len(args) == 2:
                (folder / name).write_text(text)
            elif (folder / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
