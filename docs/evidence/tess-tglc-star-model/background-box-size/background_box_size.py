"""Box size of the stage 3 box median: faint injections through the blind search at each size (PREDICTION.md).

Usage: python background_box_size.py faint ENGINE_ARGS...
       python background_box_size.py tables ADMIT TABLES SIZE
       python background_box_size.py score TABLES [--check]
       python background_box_size.py trace TABLES SIZE=ADMIT...
       python background_box_size.py law TABLES [--check]

faint runs blind_search_ccd.py with the grid7 flux factors FAINT in place of its own, which every box size recovers
nearly whole; ENGINE_ARGS are that script's arguments, with --variant V4 for the 15 by 15 box and --variant V4bN for
an N by N box. The passes of one OUT directory share one factor set, so a faint OUT holds faint passes only. tables
copies the injection and threshold tables of one admit3 output into TABLES under the box size, with the PEAKS
largest snr peaks of its forward and reversed passes (peaks-bSIZE.tsv) and the largest reversed snr peak of every
core (reverse-core-maxima-bSIZE.tsv). score writes TABLES/recovery.tsv, one row a size, and, where TABLES holds
known-bodies.tsv, TABLES/known-body-changes.tsv from it, and prints what it writes; --check compares the retained
files with the recomputation and writes nothing. trace writes TABLES/new-peaks.tsv: every forward snr peak above its
size's threshold that has no forward peak above the reference threshold within NEAR pixels at the reference size,
with the largest forward snr peak within NEAR pixels of that place at every size given. --check also holds
new-peaks.tsv to the retained peak tables: the same rows, and every cell equal to the trace of the retained peaks
or, where that trace finds no peak, under the smallest retained forward peak of the size.

Columns of recovery.tsv. recovered and its split by factor are admit3's flags against the size's own threshold R,
the largest reversed peak of the CCD; recovered_by_shell counts admit3's flags against the reversed maximum of each
distance shell. Both flags are held to the printed scores outside the rounding window. The other counts read the
printed scores against one threshold for every size, and a printed score within ROUNDING of that threshold is
undecided and counts as not above. reverse_core_median and reverse_rank are two
scales of the reversed-pass null of a size, the median of the per-core reversed maxima and the RANK-th largest
reversed peak; recovered_at_core_median_scaled and recovered_at_rank_scaled count against the reference threshold
times the ratio of that scale to the reference size's, which holds the place of the threshold in the null fixed
where the null itself moves with the box.

law writes TABLES/threshold-law.tsv, one row a size (PREDICTION.md, record 19), and --check compares it as score
does. R is the largest of the per-core reversed maxima, one draw of the maximum of as many values as the CCD has
cores. A Gumbel law fitted to those maxima by maximum likelihood gives the law of their largest: location
L = location + scale ln(cores), mean L + 0.5772 scale, standard deviation scale pi / sqrt(6) and median
T = L - scale ln ln 2. recovered_at_T counts the printed scores above T as the other counts do; R_in_sd_from_mean
places the R of the run in that law. The law is not sampled beyond the largest core maximum, and the fit pools every
core.

tables and trace read their gzipped peak tables through the process pool, one file a worker from two files up. The
whole serial run of score over five sizes of 256 injections takes 6 ms on the build host.
"""

import csv
import gzip
import math
import shutil
import statistics
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

FAINT = (0.55, 0.65, 0.75, 0.85)
REFERENCE = 15
PEAKS = 50
RANK = 50
NEAR = 4.0
# The magnitude that splits the known bodies, BRIGHT_V of tess.known_body_gate.
BRIGHT_V = 22.0
PEAK_COLUMNS = ("value", "column", "row", "delta_au")
# Half a unit of the third decimal of a printed score plus half a unit of the fourth decimal of a printed threshold.
ROUNDING = 0.00055
KEY = ("column", "row", "factor_of_0.91_e_s", "delta_au")
EULER = 0.5772156649015329
LAW_COLUMNS = (
    "box_px",
    "cores",
    "location",
    "scale",
    "mean_of_largest",
    "sd_of_largest",
    "T",
    "R",
    "R_in_sd_from_mean",
    "recovered_at_T",
    "recovered_at_R",
)
COLUMNS = (
    "box_px",
    "threshold",
    "injected",
    "no_peak",
    "recovered",
    *(f"recovered_{f}" for f in FAINT),
    "gained",
    "lost",
    "sign_test_p",
    "pairs",
    "mean_change_percent",
    "standard_error_percent",
    "recovered_by_shell",
    "recovered_at_reference_threshold",
    "recovered_at_largest_threshold",
    "reverse_core_median",
    "reverse_rank",
    "recovered_at_core_median_scaled",
    "recovered_at_rank_scaled",
)
Rows = list[dict[str, str]]


class Size(NamedTuple):
    """The retained tables of one box size: injections, thresholds, largest peaks and per-core reversed maxima."""

    injections: Rows
    thresholds: Rows
    peaks: Rows
    cores: Rows


def read(path: Path) -> Rows:
    with Path(path).open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def threshold(rows: Rows) -> float:
    """The search threshold R of a thresholds table: its row of every shell."""
    found = [float(r["R_s"]) for r in rows if r["shell"] == "all"]
    if len(found) != 1:
        raise ValueError("one threshold row of every shell")
    return found[0]


def scores(rows: Rows) -> dict[tuple[str, ...], float]:
    """Peak score of each injected track by place, factor and distance; NaN where the search returns no peak."""
    found = {tuple(r[k] for k in KEY): float(r["peak_score"]) for r in rows}
    if len(found) != len(rows):
        raise ValueError("an injection listed twice")
    return found


def above(found: dict[tuple[str, ...], float], limit: float) -> set[tuple[str, ...]]:
    """The injections whose printed peak exceeds the limit by more than ROUNDING, so that the unrounded score
    exceeds it too; an injection without a peak is not among them."""
    return {key for key, value in found.items() if value - limit > ROUNDING}


def recovered(rows: Rows, limit: float) -> set[tuple[str, ...]]:
    """The injections admit3 flags as recovered by the search threshold. The flag compares unrounded scores; the
    table prints a score to ROUNDING, so the flag must agree with the printed score outside that window."""
    flagged = {tuple(r[k] for k in KEY) for r in rows if r["recovered_single"] == "True"}
    printed = scores(rows)
    for key, value in printed.items():
        if (key in flagged) != (value > limit) and not abs(value - limit) <= ROUNDING:
            raise ValueError(f"recovery flag of {key} contradicts its peak score {value} at threshold {limit}")
    return flagged


def recovered_by_shell(rows: Rows, thresholds: Rows) -> int:
    """The count of injections admit3 flags as recovered by the threshold of their own distance shell, each flag
    held to the printed shell score as recovered holds the search flag."""
    limits = {r["shell"]: float(r["R_s"]) for r in thresholds}
    count = 0
    for r in rows:
        value, limit, flag = float(r["peak_score_shell"]), limits[r["shell"]], r["recovered_shell"] == "True"
        if flag != (value > limit) and not abs(value - limit) <= ROUNDING:
            raise ValueError(f"shell flag of {[r[k] for k in KEY]} contradicts its score {value} at threshold {limit}")
        count += flag
    return count


def sign_test(gained: int, lost: int) -> float:
    """Two-sided exact probability of a split at least this uneven among gained + lost fair coins."""
    n, low = gained + lost, min(gained, lost)
    if n == 0:
        return 1.0
    return min(1.0, 2.0 * sum(math.comb(n, k) for k in range(low + 1)) / 2.0**n)


def paired_change(found: dict[tuple[str, ...], float], base: dict[tuple[str, ...], float]) -> tuple[int, float, float]:
    """Pairs with a peak at both sizes, and the mean and standard error of score / base score - 1."""
    change = [found[k] / base[k] - 1.0 for k in found if not math.isnan(found[k]) and not math.isnan(base[k])]
    n = len(change)
    if n < 2:
        raise ValueError("under two pairs with a peak at both sizes")
    mean = sum(change) / n
    spread = math.sqrt(sum((c - mean) ** 2 for c in change) / (n - 1))
    return n, mean, spread / math.sqrt(n)


def core_median(cores: Rows) -> float:
    """Median over the cores of the largest reversed snr peak of each core."""
    values = [float(r["value"]) for r in cores]
    if len({r["core"] for r in cores}) != len(values) or not values:
        raise ValueError("one reversed maximum a core")
    return statistics.median(values)


def rank_value(peaks: Rows) -> float:
    """The RANK-th largest reversed snr peak of a largest-peaks table."""
    values = sorted((float(r["value"]) for r in peaks if r["pass"] == "reverse"), reverse=True)
    if len(values) < RANK:
        raise ValueError(f"under {RANK} reversed peaks")
    return values[RANK - 1]


def summarize(tables: dict[int, Size]) -> Rows:
    """One row a box size; the paired columns and the scaled thresholds compare with REFERENCE."""
    if REFERENCE not in tables:
        raise ValueError(f"the {REFERENCE} px tables are the reference")
    limits = {size: threshold(t.thresholds) for size, t in tables.items()}
    found = {size: scores(t.injections) for size, t in tables.items()}
    median = {size: core_median(t.cores) for size, t in tables.items()}
    ranked = {size: rank_value(t.peaks) for size, t in tables.items()}
    base = found[REFERENCE]
    reference = recovered(tables[REFERENCE].injections, limits[REFERENCE])
    rows = []
    for size in sorted(tables, reverse=True):
        injections, here = tables[size].injections, found[size]
        if set(here) != set(base):
            raise ValueError(f"the {size} px injections differ from the reference set")
        own = recovered(injections, limits[size])
        pairs, mean, error = paired_change(here, base)
        row = {
            "box_px": str(size),
            "threshold": f"{limits[size]:.4f}",
            "injected": str(len(here)),
            "no_peak": str(sum(math.isnan(v) for v in here.values())),
            "recovered": str(len(own)),
            **{f"recovered_{f}": str(sum(float(k[2]) == f for k in own)) for f in FAINT},
            "gained": str(len(own - reference)),
            "lost": str(len(reference - own)),
            "sign_test_p": f"{sign_test(len(own - reference), len(reference - own)):.2g}",
            "pairs": str(pairs),
            "mean_change_percent": f"{100.0 * mean:.2f}",
            "standard_error_percent": f"{100.0 * error:.2f}",
            "recovered_by_shell": str(recovered_by_shell(injections, tables[size].thresholds)),
            "recovered_at_reference_threshold": str(len(above(here, limits[REFERENCE]))),
            "recovered_at_largest_threshold": str(len(above(here, max(limits.values())))),
            "reverse_core_median": f"{median[size]:.4f}",
            "reverse_rank": f"{ranked[size]:.4f}",
            "recovered_at_core_median_scaled": str(
                len(above(here, limits[REFERENCE] * median[size] / median[REFERENCE]))
            ),
            "recovered_at_rank_scaled": str(len(above(here, limits[REFERENCE] * ranked[size] / ranked[REFERENCE]))),
        }
        rows.append(row)
    return rows


def gumbel_fit(values: list[float]) -> tuple[float, float]:
    """Location and scale of a Gumbel law of maxima by maximum likelihood. The scale b solves
    b = mean(x) - sum(x exp(-x / b)) / sum(exp(-x / b)), whose right side rises as b falls, so b less that side rises
    with b and bisection between the extremes of the spread finds its one zero; the location is
    -b ln mean(exp(-x / b)). Values are shifted by their minimum."""
    if len(set(values)) < 2 or not all(math.isfinite(v) for v in values):
        raise ValueError("a Gumbel fit needs two distinct values, each finite")
    base = min(values)
    shifted = [v - base for v in values]
    mean = sum(shifted) / len(shifted)

    def excess(scale: float) -> float:
        weights = [math.exp(-x / scale) for x in shifted]
        return scale - mean + sum(x * w for x, w in zip(shifted, weights, strict=True)) / sum(weights)

    low, high = max(shifted) * 1e-6, max(shifted)
    for _ in range(200):
        middle = (low + high) / 2.0
        if excess(middle) > 0.0:
            high = middle
        else:
            low = middle
    scale = (low + high) / 2.0
    location = base - scale * math.log(sum(math.exp(-x / scale) for x in shifted) / len(shifted))
    return location, scale


def threshold_law(tables: dict[int, Size]) -> str:
    """One row a size: the Gumbel law of the per-core reversed maxima, the law of the largest of the cores (mean,
    standard deviation and median T), the place of the search threshold R in it, and the injections whose printed
    score lies above T and above R."""
    lines = ["\t".join(LAW_COLUMNS)]
    for size, table in sorted(tables.items(), reverse=True):
        values = [float(r["value"]) for r in table.cores]
        location, scale = gumbel_fit(values)
        largest = location + scale * math.log(len(values))
        mean, spread = largest + EULER * scale, scale * math.pi / math.sqrt(6.0)
        median = largest - scale * math.log(math.log(2.0))
        limit, found = threshold(table.thresholds), scores(table.injections)
        cells = (
            str(size),
            str(len(values)),
            *(f"{x:.3f}" for x in (location, scale, mean, spread, median, limit, (limit - mean) / spread)),
            str(len(above(found, median))),
            str(len(above(found, limit))),
        )
        lines.append("\t".join(cells))
    return "\n".join(lines) + "\n"


def render(rows: Rows) -> str:
    return "".join("\t".join(r[c] for c in COLUMNS) + "\n" for r in [dict(zip(COLUMNS, COLUMNS, strict=True)), *rows])


def body_changes(bodies: Rows) -> str:
    """Mean change of the forced score z of the known bodies against REFERENCE at each other size of the table, over
    all bodies, the bright ones (V under BRIGHT_V) and the faint ones, from the printed two-decimal values."""
    sizes = sorted((int(c[1:]) for c in bodies[0] if c[0] == "z" and int(c[1:]) != REFERENCE), reverse=True)
    sets = {
        "all": bodies,
        "bright": [r for r in bodies if float(r["V"]) < BRIGHT_V],
        "faint": [r for r in bodies if float(r["V"]) >= BRIGHT_V],
    }
    lines = ["\t".join(("set", "bodies", *(f"mean_change_b{s}" for s in sizes)))]
    for name, rows in sets.items():
        means = (sum(float(r[f"z{s}"]) - float(r[f"z{REFERENCE}"]) for r in rows) / len(rows) for s in sizes)
        lines.append("\t".join((name, str(len(rows)), *(f"{m:+.2f}" for m in means))))
    return "\n".join(lines) + "\n"


def load(tables: Path) -> dict[int, Size]:
    found = {}
    for path in sorted(Path(tables).glob("injections-grid7-b*.tsv")):
        size = int(path.stem.rsplit("b", 1)[1])
        names = (f"thresholds-b{size}.tsv", f"peaks-b{size}.tsv", f"reverse-core-maxima-b{size}.tsv")
        found[size] = Size(read(path), *(read(path.with_name(n)) for n in names))
    return found


def snr_rows(path: Path) -> Rows:
    """The snr rows of a gzipped peak table of an admit3 output."""
    with gzip.open(path, "rt") as handle:
        return [r for r in csv.DictReader(handle, delimiter="\t") if r["statistic"] == "snr"]


def largest_peaks(passes: dict[str, Rows]) -> str:
    """The PEAKS largest snr peaks of each pass, as a table."""
    lines = ["\t".join(("pass", *PEAK_COLUMNS))]
    for name, rows in passes.items():
        ordered = sorted(rows, key=lambda r: -float(r["value"]))
        lines += ["\t".join((name, *(r[c] for c in PEAK_COLUMNS))) for r in ordered[:PEAKS]]
    return "\n".join(lines) + "\n"


def core_maxima(rows: Rows) -> str:
    """The largest snr peak of every core of one pass, as a table in the order of the core labels."""
    best: dict[str, dict[str, str]] = {}
    for r in rows:
        if r["core"] not in best or float(r["value"]) > float(best[r["core"]]["value"]):
            best[r["core"]] = r
    lines = ["\t".join(("core", *PEAK_COLUMNS))]
    lines += ["\t".join((core, *(best[core][c] for c in PEAK_COLUMNS))) for core in sorted(best)]
    return "\n".join(lines) + "\n"


def forward_peaks(admit: Path) -> list[tuple[float, float, float, str]]:
    """(value, column, row, distance) of every snr peak of the forward pass of an admit3 output."""
    rows = snr_rows(Path(admit) / "peaks-forward.tsv.gz")
    return [(float(r["value"]), float(r["column"]), float(r["row"]), r["delta_au"]) for r in rows]


def trace(peaks: dict[int, list[tuple[float, float, float, str]]], limits: dict[int, float]) -> str:
    """The table of new-peaks.tsv from the forward peaks and the threshold of each size."""

    def near(size: int, column: float, row: float) -> list[tuple[float, float, float, str]]:
        return [p for p in peaks[size] if math.hypot(p[1] - column, p[2] - row) <= NEAR]

    sizes = sorted(peaks, reverse=True)
    lines = ["\t".join(("box_px", "column", "row", "delta_au", *(f"value_b{s}" for s in sizes)))]
    for size in sizes:
        if size == REFERENCE:
            continue
        for value, column, row, distance in sorted(peaks[size], reverse=True):
            if value <= limits[size]:
                break
            if any(p[0] > limits[REFERENCE] for p in near(REFERENCE, column, row)):
                continue
            best = [max((p[0] for p in near(s, column, row)), default=math.nan) for s in sizes]
            cells = ("none" if math.isnan(b) else f"{b:.4f}" for b in best)
            lines.append("\t".join((str(size), f"{column:g}", f"{row:g}", distance, *cells)))
    return "\n".join(lines) + "\n"


def retained_trace(tables: dict[int, Size]) -> tuple[str, dict[int, float]]:
    """The trace of the retained forward peaks alone, and the smallest retained forward peak of each size."""
    peaks = {
        size: [
            (float(r["value"]), float(r["column"]), float(r["row"]), r["delta_au"])
            for r in t.peaks
            if r["pass"] == "forward"
        ]
        for size, t in tables.items()
    }
    limits = {size: threshold(t.thresholds) for size, t in tables.items()}
    return trace(peaks, limits), {size: min(p[0] for p in found) for size, found in peaks.items()}


def trace_agrees(retained: str, tables: dict[int, Size]) -> bool:
    """Whether new-peaks.tsv is what the retained peak tables allow: the rows of their trace, each cell equal to it
    or, where the retained peaks hold no peak near the place, a value under the smallest retained peak of the size."""
    recomputed, floors = retained_trace(tables)
    old, new = ([line.split("\t") for line in text.splitlines()] for text in (retained, recomputed))
    if [row[:4] for row in old] != [row[:4] for row in new] or old[0] != new[0]:
        return False
    sizes = [int(name.removeprefix("value_b")) for name in new[0][4:]]
    for mine, theirs in zip(old[1:], new[1:], strict=True):
        for size, cell, other in zip(sizes, mine[4:], theirs[4:], strict=True):
            if cell != other and not (other == "none" and cell != "none" and float(cell) < floors[size]):
                return False
    return True


def faint(args: list[str]) -> None:
    sys.path.insert(0, str(HERE.parent))
    import blind_search_ccd as engine

    if len(engine.GRID7_FACTORS) != len(FAINT):
        raise SystemExit("the grid7 lattice holds another number of factors")
    engine.GRID7_FACTORS = FAINT
    sys.argv = [str(HERE.parent / "blind_search_ccd.py"), *args]
    engine.main()


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    if command == "faint":
        faint(args)
    elif command == "tables" and len(args) == 3:
        admit, tables, size = Path(args[0]), Path(args[1]), int(args[2])
        tables.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(admit / "injections-grid7.tsv", tables / f"injections-grid7-b{size}.tsv")
        shutil.copyfile(admit / "thresholds.tsv", tables / f"thresholds-b{size}.tsv")
        names = ("forward", "reverse")
        paths = [admit / f"peaks-{n}.tsv.gz" for n in names]
        passes = dict(zip(names, ordered_map(snr_rows, paths, min_items=2), strict=True))
        (tables / f"peaks-b{size}.tsv").write_text(largest_peaks(passes))
        (tables / f"reverse-core-maxima-b{size}.tsv").write_text(core_maxima(passes["reverse"]))
    elif command == "trace" and len(args) >= 3 and all("=" in a for a in args[1:]):
        admits = {int(size): Path(path) for size, path in (a.split("=", 1) for a in args[1:])}
        limits = {size: threshold(read(admit / "thresholds.tsv")) for size, admit in admits.items()}
        peaks = ordered_map(forward_peaks, list(admits.values()), min_items=2)
        text = trace(dict(zip(admits, peaks, strict=True)), limits)
        (Path(args[0]) / "new-peaks.tsv").write_text(text)
        print(text, end="")
    elif command == "score" and args and len(args) <= 2 and args[1:] in ([], ["--check"]):
        tables = Path(args[0])
        texts = {"recovery.tsv": render(summarize(load(tables)))}
        # The forced scores of the known bodies cover both CCDs, so the tables of a second CCD hold none.
        if (tables / "known-bodies.tsv").exists():
            texts["known-body-changes.tsv"] = body_changes(read(tables / "known-bodies.tsv"))
        elif (tables / "known-body-changes.tsv").exists():
            raise SystemExit("known-body-changes.tsv stands without known-bodies.tsv")
        for name, text in texts.items():
            if not args[1:]:
                (tables / name).write_text(text)
            elif (tables / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
            print(text, end="")
        if args[1:] and not trace_agrees((tables / "new-peaks.tsv").read_text(), load(tables)):
            raise SystemExit("new-peaks.tsv differs from the trace of the retained peaks")
    elif command == "law" and args and len(args) <= 2 and args[1:] in ([], ["--check"]):
        text = threshold_law(load(Path(args[0])))
        if not args[1:]:
            (Path(args[0]) / "threshold-law.tsv").write_text(text)
        elif (Path(args[0]) / "threshold-law.tsv").read_text() != text:
            raise SystemExit("threshold-law.tsv differs from its recomputation")
        print(text, end="")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
