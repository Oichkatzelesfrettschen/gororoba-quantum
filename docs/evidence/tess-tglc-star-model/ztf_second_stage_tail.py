"""Check 1 of DESIGN-ztf-second-stage.md: the tail of the null cells around the CCD 3 body, from retained images.

Usage: ztf_second_stage_tail.py cover BINNED WORK
       ztf_second_stage_tail.py tile I J BINNED WORK
       ztf_second_stage_tail.py control east|north BINNED WORK
       ztf_second_stage_tail.py dated BINNED WORK
       ztf_second_stage_tail.py read WORK [--check]

BINNED is the binned field of CCD 3 and WORK a scratch directory that holds tess-vectors.json, target-frames.csv (the
tracked table) and frames, the retained images. No file is requested.

cover    the share of the stack's weight whose image holds each cell of the 72 arcsec grid, from the frame table alone;
         writes ztf-second-stage/tail-cover.tsv
tile     the 9 by 9 cells about the target moved by (9 I, 9 J) cells: the stack's own maps and search; writes WORK/I_J/
control  the same for a move of one cell, most of whose cells the tracked table already holds; writes
         ztf-second-stage/tail-control-east.tsv or tail-control-north.tsv
dated    the first grid again with each image's map no wider than a cutout sized by its date would hold; writes
         ztf-second-stage/tail-dated.tsv. The record is PREDICTIONS-ztf-second-stage-depth.md
read     the counts and the verdict; writes ztf-second-stage/tail-cells.tsv and tail.txt; with --check, compares
         tail.txt with what the retained cells give

The record is PREDICTIONS-ztf-second-stage-tail.md.
"""

from __future__ import annotations

import argparse
import csv
import math
import statistics
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import ztf_second_stage_checks as checks  # noqa: E402

import parallel  # noqa: E402

TABLES = HERE / "ztf-second-stage"
STEM = HERE / checks.STACKS["ccd3"]
SIDE = 2 * stack.CELLS + 1
TILES = ((-1, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (-1, -1), (0, -1), (1, -1))
COVERED = 0.5
LEVEL = 0.01
LEAST = 500
BODY_S = 10.4
CUTS = (0.4, 0.3)
CONTROLS = {"east": (1, 0), "north": (0, 1), "dated": (0, 0)}


class Moved(stack.Geometry):
    """The target's geometry with every ground path moved by a fixed offset, so its cells are other sky."""

    def __init__(self, shift: tuple[float, float], work: Path, binned: Path) -> None:
        super().__init__("target", work, binned)
        self.shift = np.array(shift)

    def ground(self, state: Any, times: np.ndarray, reverse: bool = False) -> np.ndarray:
        path: np.ndarray = super().ground(state, times, reverse) + self.shift
        return path


def share_of(task: tuple[Any, np.ndarray, list[dict[str, str]], tuple[float, float]]) -> float:
    """The share of the stack's weight whose image holds the path moved by one shift."""
    geo, path, rows, shift = task
    weight = np.array([10 ** (0.8 * float(r["maglimit"])) for r in rows])
    ra, dec = geo.radec(path + np.array(shift))
    held = [stack.inside(float(a), float(d), r) for a, d, r in zip(ra, dec, rows, strict=True)]
    return float(weight[np.array(held)].sum() / weight.sum())


def coverage(geo: Any, rows: list[dict[str, str]], shifts: list[tuple[float, float]]) -> list[float]:
    path = geo.ground(geo.reference, np.array([float(r["btjd"]) for r in rows]))
    return parallel.ordered_map(share_of, [(geo, path, rows, shift) for shift in shifts])


def cover_stage(binned: Path, work: Path) -> None:
    rows = [r for r in checks.read(work / "target-frames.csv", ",") if r["forward"] == "1"]
    cells = [(i, j) for t, u in ((0, 0), *TILES) for j in span(u) for i in span(t)]
    shares = coverage(Moved((0.0, 0.0), work, binned), rows, [(stack.CELL * i, stack.CELL * j) for i, j in cells])
    lines = [f"{i}\t{j}\t{share:.3f}" for (i, j), share in zip(cells, shares, strict=True)]
    (TABLES / "tail-cover.tsv").write_text("\n".join(["cell_i\tcell_j\tcoverage", *lines]) + "\n")
    print(f"{len(cells)} cells, {sum(s >= COVERED for s in shares)} covered at {COVERED}")


def span(tile: int) -> range:
    return range(SIDE * tile - stack.CELLS, SIDE * tile + stack.CELLS + 1)


def stack_moved(shift: tuple[float, float], folder: Path, binned: Path, work: Path) -> None:
    """The stack's prepare and search stages in a folder of their own."""
    folder.mkdir(exist_ok=True)
    for name in ("tess-vectors.json", "target-frames.csv", "frames"):
        if not (folder / name).exists():
            (folder / name).symlink_to((work / name).resolve())
    geo = Moved(shift, folder, binned)
    options = argparse.Namespace(reverse=False, inject=None, unblind=True)
    if not (folder / "target-maps.npz").exists():
        stack.prepare_stage(geo, options)
    stack.search_stage(geo, options)


def dated_maps(geo: Any, whole: Any, tasks: list[Any]) -> list[Any]:
    """The stack's maps, each read from no more pixels than ztf_second_stage_depth.cutout_side gives its date."""
    times = np.array([float(row["btjd"]) for _, row, *_ in tasks])
    spread = np.abs(geo.family(times)[2] - geo.ground(geo.reference, times)).max((0, 2))
    halves = [int(stack.HALF + stack.RATE * abs(t - stack.T0) + s + 12) for t, s in zip(times, spread, strict=True)]
    small = [(store, row, center, h, *rest) for (store, row, center, _, *rest), h in zip(tasks, halves, strict=True)]
    out: list[Any] = []
    for found, h, (_, _, _, half, *_) in zip(whole(small), halves, tasks, strict=True):
        if found is None:
            out.append(None)
            continue
        top, weight = (np.pad(m, half - h) for m in found[:2])
        out.append((top, weight, float(weight.mean())))
    print(f"half-widths {min(halves)} to {max(halves)} arcsec where the stack reads {tasks[0][3]}")
    return out


def dated_stage(binned: Path, work: Path) -> None:
    folder, whole = work / "dated", stack.all_maps
    folder.mkdir(exist_ok=True)
    # a map left by an earlier run may hold whole crops
    (folder / "target-maps.npz").unlink(missing_ok=True)
    geo = Moved((0.0, 0.0), work, binned)
    stack.all_maps = lambda tasks: dated_maps(geo, whole, tasks)
    try:
        stack_moved((0.0, 0.0), folder, binned, work)
    finally:
        stack.all_maps = whole
    (TABLES / "tail-dated.tsv").write_text((folder / "target-cells.tsv").read_text())
    print(control("dated"))


def bars(first: list[float]) -> dict[str, float]:
    """The score each fit puts at LEVEL: the exponential tail of the stack's own reading, and a Gumbel by moments."""
    middle = statistics.median(first)
    excess = statistics.mean(v - middle for v in first if v > middle)
    gumbel = (-math.log(-math.log1p(-LEVEL)) - 0.5772156649) * math.sqrt(6) / math.pi
    return {
        "exponential": middle + excess * math.log(0.5 / LEVEL),
        "gumbel": statistics.mean(first) + gumbel * statistics.stdev(first),
    }


def block_error(above: dict[tuple[int, int], int]) -> float:
    """The jackknife error of the count over blocks of 3 by 3 cells."""
    blocks: dict[tuple[int, int], int] = {}
    for (i, j), hit in above.items():
        blocks[i // 3, j // 3] = blocks.get((i // 3, j // 3), 0) + hit
    n, total = len(blocks), sum(blocks.values())
    # each replicate leaves one block out and is scaled back to all of them
    replicates = [(total - b) * n / (n - 1) for b in blocks.values()]
    middle = statistics.fmean(replicates)
    return math.sqrt((n - 1) / n * sum((r - middle) ** 2 for r in replicates))


def verdict(cells: dict[tuple[int, int], float], first: list[float]) -> list[str]:
    lines = []
    expected = LEVEL * len(cells)
    for name, bar in bars(first).items():
        above = {k: int(v > bar) for k, v in cells.items()}
        count, error = sum(above.values()), block_error(above)
        state = "unread" if len(cells) < LEAST else "refuted" if abs(expected - count) > 2 * error else "not refuted"
        counts = f"{count} cells above, {expected:.1f} expected, jackknife error {error:.2f}"
        lines.append(f"  {name}: bar {bar:.3f}, {counts}: {state}")
    return lines


def gather(work: Path) -> list[dict[str, str]]:
    """Every offset cell with its coverage: the tracked grid of the first stack, then the tiles."""
    share = {(int(r["cell_i"]), int(r["cell_j"])): r["coverage"] for r in checks.read(TABLES / "tail-cover.tsv")}
    out = []
    for tile in ((0, 0), *TILES):
        path = Path(f"{STEM}-cells.tsv") if tile == (0, 0) else work / f"{tile[0]}_{tile[1]}" / "target-cells.tsv"
        for r in checks.read(path):
            i, j = (int(r[k]) // checks.STEP + SIDE * t for k, t in (("cell_x", tile[0]), ("cell_y", tile[1])))
            if (i, j) != (0, 0) and r["largest_S"] != "uncovered":
                out.append({"cell_i": str(i), "cell_j": str(j), "coverage": share[i, j], "largest_S": r["largest_S"]})
    return out


def read_stage(rows: list[dict[str, str]]) -> str:
    first = [*checks.offset_cells("ccd3").values(), *checks.null_cells(Path(f"{STEM}-reversed-cells.tsv")).values()]
    share = {(int(r["cell_i"]), int(r["cell_j"])): float(r["coverage"]) for r in rows}
    score = {(int(r["cell_i"]), int(r["cell_j"])): float(r["largest_S"]) for r in rows}
    kept = {k: v for k, v in score.items() if share[k] >= COVERED}
    new = {k: v for k, v in kept.items() if max(abs(k[0]), abs(k[1])) > stack.CELLS}
    lines = [control(name) for name in CONTROLS if table_of(name).exists()]
    lines.append(f"cells covered at {COVERED}: {len(kept)}, of them {len(new)} outside the first grid")
    lines += ["all covered cells, the registered count", *verdict(kept, first)]
    lines += ["the cells outside the first grid, which no fit has seen", *verdict(new, first)]
    high = {k: v for k, v in kept.items() if v >= BODY_S}
    lines.append(f"cells at {BODY_S} or more: {', '.join(f'{k} {v:.2f}' for k, v in high.items()) or 'none'}")
    lines += ["all covered cells without them", *verdict({k: v for k, v in kept.items() if k not in high}, first)]
    groups = {"0.8 or more": [v for k, v in kept.items() if share[k] >= 0.8]}
    groups["0.5 to 0.8"] = [v for k, v in kept.items() if share[k] < 0.8]
    for name, some in groups.items():
        mean, sd = statistics.mean(some), statistics.stdev(some)
        lines.append(f"coverage {name}: {len(some)} cells, mean {mean:.3f}, sd {sd:.3f}")
    for cut in CUTS:
        lines += [
            f"exploratory, cells covered at {cut}",
            *verdict({k: v for k, v in score.items() if share[k] >= cut}, first),
        ]
    lines += ["exploratory, both fits on the 80 offset cells alone", *verdict(kept, first[:80])]
    lines.append("exploratory, by tile: covered cells, mean, sd")
    for tile, members in by_tile(kept).items():
        values = list(members.values())
        lines.append(f"  {tile}: {len(values)}, {statistics.mean(values):.2f}, {statistics.stdev(values):.2f}")
    lines += [f"  {tile_spread(kept)}", "exploratory, each cell on the scale of its own tile without itself"]
    for cut in (COVERED, *CUTS, 0.0):
        some_cells = {k: v for k, v in score.items() if share[k] >= cut}
        lines.append(f"  covered at {cut}: {own_scale(some_cells, first)}; {coverage_slope(some_cells, share)}")
    top = sorted(kept.values())[-(len(kept) // 100) :]
    lines.append(f"rank bar at {LEVEL} of all covered cells: {top[0]:.3f}; highest cell {top[-1]:.3f}")
    return "\n".join(lines) + "\n"


def by_tile(cells: dict[tuple[int, int], float]) -> dict[tuple[int, int], dict[tuple[int, int], float]]:
    out: dict[tuple[int, int], dict[tuple[int, int], float]] = {}
    for (i, j), v in cells.items():
        out.setdefault(((i + stack.CELLS) // SIDE, (j + stack.CELLS) // SIDE), {})[i, j] = v
    return out


def own_scale(cells: dict[tuple[int, int], float], first: list[float]) -> str:
    """Exploratory: each cell on the scale of its tile's other cells, against the two bars on the scale of the first."""
    middle, spread = statistics.mean(first), statistics.stdev(first)
    scaled_bars = {name: (bar - middle) / spread for name, bar in bars(first).items()}
    over = dict.fromkeys(scaled_bars, 0)
    for some in (list(tile.values()) for tile in by_tile(cells).values()):
        n, mean, variance = len(some), statistics.fmean(some), statistics.variance(some)
        for v in some:
            # the mean and variance of the others, from those of all; serial, 809 cells take 2 ms
            rest = mean - (v - mean) / (n - 1)
            others = ((n - 1) * variance - n / (n - 1) * (v - mean) ** 2) / (n - 2)
            scaled = (v - rest) / math.sqrt(others)
            for name, bar in scaled_bars.items():
                over[name] += scaled > bar
    return ", ".join(f"{count} above the {name} bar" for name, count in over.items()) + f", of {len(cells)}"


def tile_spread(cells: dict[tuple[int, int], float]) -> str:
    """Exploratory: the variance ratio of the tiles' means, whose units are the means of 3 by 3 blocks inside a tile."""
    groups = []
    for tile in by_tile(cells).values():
        blocks: dict[tuple[int, int], list[float]] = {}
        for (i, j), v in tile.items():
            blocks.setdefault(((i + stack.CELLS) // 3, (j + stack.CELLS) // 3), []).append(v)
        groups.append([statistics.mean(b) for b in blocks.values()])
    count = sum(map(len, groups))
    grand = sum(map(sum, groups)) / count
    between = sum(len(g) * (statistics.mean(g) - grand) ** 2 for g in groups) / (len(groups) - 1)
    within = sum((v - statistics.mean(g)) ** 2 for g in groups for v in g) / (count - len(groups))
    return f"variance ratio of the tile means {between / within:.2f} at {len(groups) - 1} and {count - len(groups)}"


def coverage_slope(cells: dict[tuple[int, int], float], share: dict[tuple[int, int], float]) -> str:
    """Exploratory: the slope of S on coverage inside tiles; its error takes the cells as independent."""
    x: list[float] = []
    y: list[float] = []
    tiles = by_tile(cells)
    for tile in tiles.values():
        some, scores = [share[k] for k in tile], list(tile.values())
        middle, level = statistics.fmean(some), statistics.fmean(scores)
        x += [s - middle for s in some]
        y += [v - level for v in scores]
    square = sum(a * a for a in x)
    slope = sum(a * b for a, b in zip(x, y, strict=True)) / square
    rest = sum((b - slope * a) ** 2 for a, b in zip(x, y, strict=True)) / (len(x) - len(tiles) - 1)
    return f"slope of S on coverage inside tiles {slope:.2f}, error {math.sqrt(rest / square):.2f}"


def table(rows: list[dict[str, str]]) -> str:
    return "\n".join(["\t".join(rows[0]), *("\t".join(r.values()) for r in rows)]) + "\n"


def table_of(name: str) -> Path:
    return TABLES / ("tail-dated.tsv" if name == "dated" else f"tail-control-{name}.tsv")


def control(name: str) -> str:
    """A grid moved by one cell, or cut by date, against the tracked one: their shared null cells, and the body."""
    i, j = (checks.STEP * k for k in CONTROLS[name])
    old, new = (checks.null_cells(p) for p in (Path(f"{STEM}-cells.tsv"), table_of(name)))
    gaps = [v - old[x + i, y + j] for (x, y), v in new.items() if (x + i, y + j) in old and (x + i, y + j) != (0, 0)]
    spread = f"mean {statistics.mean(gaps):.3f}, sd {statistics.stdev(gaps):.3f}, largest {max(map(abs, gaps)):.3f}"
    label = "cut by date" if name == "dated" else f"moved {name}"
    return f"control {label}: {len(gaps)} shared cells, difference {spread}; body cell {new[-i, -j]:.3f}"


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[0] == "cover":
        cover_stage(Path(argv[1]), Path(argv[2]))
    elif len(argv) == 5 and argv[0] == "tile" and (int(argv[1]), int(argv[2])) in TILES:
        i, j, work = int(argv[1]), int(argv[2]), Path(argv[4])
        stack_moved((stack.CELL * SIDE * i, stack.CELL * SIDE * j), work / f"{i}_{j}", Path(argv[3]), work)
    elif len(argv) == 4 and argv[0] == "control" and argv[1] in ("east", "north"):
        name, work = argv[1], Path(argv[3])
        i, j = CONTROLS[name]
        stack_moved((stack.CELL * i, stack.CELL * j), work / f"control-{name}", Path(argv[2]), work)
        found = (work / f"control-{name}" / "target-cells.tsv").read_text()
        (TABLES / f"tail-control-{name}.tsv").write_text(found)
        print(control(name))
    elif len(argv) == 3 and argv[0] == "dated":
        dated_stage(Path(argv[1]), Path(argv[2]))
    elif argv == ["read", "--check"]:
        with (TABLES / "tail-cells.tsv").open() as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        same = read_stage(rows) == (TABLES / "tail.txt").read_text()
        print("tail.txt is what the retained cells give" if same else "tail.txt differs")
        return int(not same)
    elif len(argv) == 2 and argv[0] == "read":
        rows = gather(Path(argv[1]))
        (TABLES / "tail-cells.tsv").write_text(table(rows))
        (TABLES / "tail.txt").write_text(read_stage(rows))
        print((TABLES / "tail.txt").read_text(), end="")
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
