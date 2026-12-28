"""Checks 2 to 5 of DESIGN-ztf-second-stage.md on tracked tables; no image is read.

Usage: ztf_second_stage_checks.py [--check]

Writes ztf-second-stage/checks.txt and ztf-second-stage/places-ccdN-{forward,reverse}.tsv beside this file; --check
compares them with what it would write and exits 1 on a difference.

The rule of check 5: the snr rows of the V4 per-shell peak tables, scored by the shell's own score; rows within 5 px of
a catalogued body's midpoint pixel are dropped (floor_edge_audit.keep); the rest are read from the highest score down
and a row within 5 px of a place already listed belongs to that place. A place is admitted at a score of 6.0 or more.
"""

from __future__ import annotations

import csv
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import floor_edge_audit  # noqa: E402
from scipy.stats import t as student  # noqa: E402

OUT = HERE / "ztf-second-stage"
STEP = 72
POOL_SD = (
    6.1  # sd over the mean of a pooled leave-one-out bar at 80 Gumbel cells; an unretained simulation, no derivation
)
GUMBEL_142 = 5.75  # standard deviations above the mean at p = 0.05 / 142, Gumbel law by moments
STACKS = {
    "ccd3": "blind-s19-ccd3/ztf-stack/target",
    "ccd4": "blind-s19-ccd4/ztf-stack/ccd4",
    "xv50": "blind-s19-ccd3/ztf-stack/xv50",
}
FAR = {"far": "blind-s19-ccd4/far-ztf-stack/far", "far7": "blind-s19-ccd4/far-ztf-stack/far7"}
ON_BODY_ARCSEC = 3.0
KNOWN = {"ccd3": "blind-s19-ccd3/known-bodies.tsv", "ccd4": "blind-s19-ccd/known-bodies.tsv"}
BARS = (6.0, 6.5)
MERGE_PX = 5.0
PAIRS = 256  # 64 cores of 4 shells
G_MINUS_R = 0.65
NIGHT_CAP = 6  # the 166 images of one night weigh as 166 / 5.45^2 = 5.6 by the spread their stack measured
NOON = 1 / 3  # day fraction of the Julian date at local noon of Palomar, so a night keeps one number
CONTROL_S = 28.55
CONTROL_V = 21.37

Cells = dict[tuple[int, int], float]
Row = dict[str, str]


def read(path: Path, delimiter: str = "\t") -> list[Row]:
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def null_cells(path: Path) -> Cells:
    """The largest S of each cell that was searched and opened."""
    return {
        (int(float(r["cell_x"])), int(float(r["cell_y"]))): float(r["largest_S"])
        for r in read(path)
        if r["largest_S"] not in ("withheld", "uncovered")
    }


def offset_cells(name: str) -> Cells:
    dropped = {(0, 0)}
    if name == "xv50":
        rows = read(OUT / "control-cells.tsv")
        dropped |= {(int(r["cell_x"]), int(r["cell_y"])) for r in rows if float(r["closest_arcsec"]) <= ON_BODY_ARCSEC}
    return {k: v for k, v in null_cells(HERE / f"{STACKS[name]}-cells.tsv").items() if k not in dropped}


def standardized(values: list[float]) -> list[float]:
    mean, sd = statistics.mean(values), statistics.stdev(values)
    return [(v - mean) / sd for v in values]


def distance(a: list[float], b: list[float]) -> float:
    """The two-sample Kolmogorov distance."""
    return max(abs(sum(x <= v for x in a) / len(a) - sum(x <= v for x in b) / len(b)) for v in a + b)


def critical(n: int, m: int, level: float) -> float:
    """The asymptotic two-sample value; the standardizing by fitted moments makes the true one smaller."""
    return math.sqrt(-0.5 * math.log(level / 2)) * math.sqrt((n + m) / (n * m))


def block_bars(cells: Cells) -> list[tuple[int, float]]:
    """For each 5 by 5 block of the 9 by 9 grid, its count of outer cells and the bar they set."""
    out = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            values = [
                s
                for (x, y), s in cells.items()
                if abs(x - i * STEP) <= 2 * STEP and abs(y - j * STEP) <= 2 * STEP and (x, y) != (i * STEP, j * STEP)
            ]
            out.append((len(values), statistics.mean(values) + GUMBEL_142 * statistics.stdev(values)))
    return out


def stack_limit(maglimits: list[float]) -> float:
    return 1.25 * math.log10(sum(10 ** (0.8 * m) for m in maglimits))


def joined_limit(frames: list[Row], cap: int | None = NIGHT_CAP, color: float = G_MINUS_R) -> float:
    """The 5 sigma limit in r of g and r images together; one night weighs as cap images at most, as the stack
    divides the map of a whole night by the spread it shows."""
    nights: dict[int, list[float]] = {}
    for r in frames:
        shift = color if r["filtercode"] == "zg" else 0.0
        nights.setdefault(math.floor(float(r["obsjd"]) - NOON), []).append(float(r["maglimit"]) - shift)
    total = 0.0
    for limits in nights.values():
        weight = sum(10 ** (0.8 * m) for m in limits)
        total += weight * (min(1.0, cap / len(limits)) if cap else 1.0)
    return 1.25 * math.log10(total) if total else -math.inf


def false_rate(cells: int, level: float) -> float:
    """The chance that a normal target cell, standardized by its place's cells, passes the bar that a pool of cells
    standardized by a mean and sd that include them sets for the level. Exact for a large pool."""
    t = float(student.isf(level, cells - 2))
    bar = (cells - 1) / math.sqrt(cells) * t / math.sqrt(cells - 2 + t * t)
    return float(student.sf(bar / math.sqrt(1 + 1 / cells), cells - 1))


def places(rows: list[Row], bar: float) -> list[Row]:
    """The highest row of each group of rows within MERGE_PX of it, at the bar or above, highest first."""
    kept: list[Row] = []
    for r in sorted(rows, key=lambda r: (-float(r["value"]), int(r["column"]), int(r["row"]), int(r["shell"]))):
        if float(r["value"]) < bar:
            break
        x, y = float(r["column"]), float(r["row"])
        if all(math.hypot(float(k["column"]) - x, float(k["row"]) - y) > MERGE_PX for k in kept):
            kept.append(r)
    return kept


def truncated(rows: list[Row], bar: float) -> int:
    """Core and shell pairs whose lowest retained row already reaches the bar, so the table may omit places."""
    lowest: dict[tuple[str, str], float] = {}
    for r in (r for r in rows if r["statistic"] == "snr"):
        key = (r["core"], r["shell"])
        lowest[key] = min(lowest.get(key, math.inf), float(r["value"]))
    if len(lowest) != PAIRS:
        raise ValueError(f"{len(lowest)} core and shell pairs hold a row, {PAIRS} expected")
    return sum(v >= bar for v in lowest.values())


def exchangeable() -> list[str]:
    lines = ["check 2: null cells standardized by their own place, compared pair by pair at 0.05 / 3"]
    offset = {name: list(offset_cells(name).values()) for name in STACKS}
    reverse = {n: list(null_cells(HERE / f"{STACKS[n]}-reversed-cells.tsv").values()) for n in ("ccd3", "ccd4")}
    pairs = [("offset", a, b, offset[a], offset[b]) for a, b in (("ccd3", "ccd4"), ("ccd3", "xv50"), ("ccd4", "xv50"))]
    pairs.append(("reversed", "ccd3", "ccd4", reverse["ccd3"], reverse["ccd4"]))
    beyond = 0
    for kind, a, b, x, y in pairs:
        d, limit = distance(standardized(x), standardized(y)), critical(len(x), len(y), 0.05 / 3)
        beyond += d > limit
        lines.append(f"  {kind} {a} ({len(x)}) {b} ({len(y)}): distance {d:.3f}, value {limit:.3f}")
    lines.append(f"  pairs beyond their value: {beyond}")
    lines.append(
        "the pooled null: expected false passes over N places at a nominal 0.05, normal cells, each cell standardized"
    )
    lines.append("with itself in its place's mean and sd; leaving it out restores the nominal value")
    for count in (70, 119):
        rates = ", ".join(f"{count * false_rate(cells, 0.05 / count):.2f} at {cells} cells" for cells in (24, 80))
        lines.append(f"  N = {count}: {rates}")
    return lines


def steady_bar() -> list[str]:
    lines = ["check 3: bars set from the 24 outer cells of each 5 by 5 block, mean + 5.75 sd"]
    for name in ("ccd3", "ccd4"):
        cells = offset_cells(name)
        counts, bars = zip(*block_bars(cells), strict=True)
        found = {}
        for magnitude in ("21.4", "21.8"):
            injected = [float(r["largest_S"]) for r in read(HERE / f"{STACKS[name]}-inject{magnitude}-bodies.tsv")]
            found[magnitude] = min(sum(s > bar for s in injected) for bar in bars)
        spread = (max(bars) - min(bars)) / statistics.median(bars)
        fails = found["21.4"] < 58 or found["21.8"] < 32 or spread > 0.10
        lines.append(
            f"  {name}: {min(counts)} to {max(counts)} cells, bars {min(bars):.2f} to {max(bars):.2f}, "
            f"range over median {spread:.3f}; least recovery {found['21.4']} of 64 at r 21.4, "
            f"{found['21.8']} of 64 at r 21.8: {'fails' if fails else 'holds'}"
        )
        values = list(cells.values())
        mean, sd = statistics.mean(values), statistics.stdev(values)
        z = [(v - mean) / statistics.pstdev(values) for v in values]
        skew, excess = statistics.mean(v**3 for v in z), statistics.mean(v**4 for v in z) - 3
        spread_of_bar = sd * math.sqrt(1 + GUMBEL_142 * skew + GUMBEL_142**2 * (excess + 2) / 4)
        errors = ", ".join(f"{spread_of_bar / math.sqrt(n) / (mean + GUMBEL_142 * sd):.3f} at {n}" for n in (24, 80))
        lines.append(f"    standard error over the bar, from the cells' own skew and kurtosis: {errors} cells")
    return lines


def control_depth() -> list[str]:
    lines = ["check 4: the depth predictor on the control field, 2007 XV50 at JPL V 21.37 and S 28.55"]
    frames = [r for r in read(HERE / f"{STACKS['xv50']}-frames.csv", ",") if r["forward"] == "1"]
    red, green = ([float(r["maglimit"]) for r in frames if r["filtercode"] == band] for band in ("zr", "zg"))
    lines.append(f"  {len(red)} r images to {stack_limit(red):.2f}, {len(green)} g images to {stack_limit(green):.2f}")
    for color in (0.45, 0.65, 0.85):
        joined = stack_limit([stack_limit(red), stack_limit(green) - color])
        r = joined - 2.5 * math.log10(CONTROL_S / 5)
        lines.append(
            f"  g - r {color:.2f}: 5 sigma at r {joined:.2f}, the body at r {r:.2f}, V - r {CONTROL_V - r:.2f}"
        )
    lines.append("  unread as registered: no tracked table holds the body's color")
    lines.append("  a sensitivity to the assumed color; the stack that gave S weighted g images at 0.65")
    lines.append(
        "the predictor on the four stacks with injections: limit without and with the night cap, and 5 sigma as"
    )
    lines.append("the median S of 64 injections at r 21.8 gives it")
    for name, stem in {k: v for k, v in (STACKS | FAR).items() if k != "xv50"}.items():
        frames = [r for r in read(HERE / f"{stem}-frames.csv", ",") if r["forward"] == "1"]
        middle = statistics.median(float(r["largest_S"]) for r in read(HERE / f"{stem}-inject21.8-bodies.tsv"))
        lines.append(
            f"  {name}: {len(frames)} images, {joined_limit(frames, None):.2f}, {joined_limit(frames):.2f}, "
            f"{21.8 + 2.5 * math.log10(middle / 5):.2f}"
        )
    lines.append(f"the bar of the reach rule: mean + {POOL_SD} sd of each stack's offset cells")
    for name, stem in (STACKS | FAR).items():
        if name != "xv50":
            cells = [v for k, v in null_cells(HERE / f"{stem}-cells.tsv").items() if k != (0, 0)]
            mean, sd = statistics.mean(cells), statistics.stdev(cells)
            lines.append(f"  {name}: {mean:.3f}, {sd:.3f}, {mean + POOL_SD * sd:.2f}")
    return lines


COLUMNS = ("core", "shell", "value", "column", "row", "delta_au", "v_east_au_day", "v_north_au_day", "orbit1", "orbit2")


def admitted() -> tuple[list[str], dict[str, str]]:
    lines, tables = ["check 5: places at the shell's score, 5 px from every catalogued body"], {}
    for name, known in KNOWN.items():
        bodies = floor_edge_audit.bodies(HERE / known)
        for sense in ("forward", "reverse"):
            rows = floor_edge_audit.read_tsv(HERE / f"blind-s19-{name}/V4/peaks-shells-{sense}.tsv.gz")
            kept = floor_edge_audit.keep(rows, bodies)
            listed = places(kept, BARS[0])
            counts = ", ".join(f"{sum(float(r['value']) >= bar for r in listed)} at {bar}" for bar in BARS)
            lines.append(
                f"  {name} {sense}: {counts}; core and shell pairs cut short at 6.0: {truncated(rows, BARS[0])}"
            )
            text = "\t".join(COLUMNS) + "\n" + "".join("\t".join(r[c] for c in COLUMNS) + "\n" for r in listed)
            tables[f"places-{name}-{sense}.tsv"] = text
    return lines, tables


def texts() -> dict[str, str]:
    counted, tables = admitted()
    return {"checks.txt": "\n".join([*exchangeable(), *steady_bar(), *control_depth(), *counted]) + "\n", **tables}


def main(argv: list[str]) -> int:
    if argv not in ([], ["--check"]):
        raise SystemExit(__doc__)
    different = 0
    for name, text in texts().items():
        if argv:
            different += not (OUT / name).exists() or (OUT / name).read_text() != text
        else:
            OUT.mkdir(exist_ok=True)
            (OUT / name).write_text(text)
    print("different files:", different) if argv else print((OUT / "checks.txt").read_text(), end="")
    return int(different > 0)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
