"""Box size of the stage 3 box median: faint injections through the blind search at each size (PREDICTION.md).

Usage: python background_box_size.py faint ENGINE_ARGS...
       python background_box_size.py tables ADMIT TABLES SIZE
       python background_box_size.py score TABLES [--check]
       python background_box_size.py trace TABLES SIZE=ADMIT...

faint runs blind_search_ccd.py with the grid7 flux factors FAINT in place of its own, which every box size recovers
nearly whole; ENGINE_ARGS are that script's arguments, with --variant V4 for the 15 by 15 box and --variant V4bN for
an N by N box. The passes of one OUT directory share one factor set, so a faint OUT holds faint passes only. tables
copies the injection and threshold tables of one admit3 output into TABLES under the box size, with the PEAKS
largest snr peaks of its forward and reversed passes (peaks-bSIZE.tsv). score writes
TABLES/recovery.tsv, one row a size, and prints it; --check compares the retained file with the recomputation and
writes nothing. The recovered counts are admit3's flags; the two counts at a common threshold read the printed
scores. trace writes TABLES/new-peaks.tsv: every forward snr peak above its size's threshold that has no forward peak
above the reference threshold within NEAR pixels at the reference size, with the largest forward snr peak within NEAR
pixels of that place at every size given. The whole serial run of score over five sizes of 256 injections takes 6 ms
on the build host.
"""

import csv
import gzip
import math
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAINT = (0.55, 0.65, 0.75, 0.85)
REFERENCE = 15
PEAKS = 8
NEAR = 4.0
PEAK_COLUMNS = ("value", "column", "row", "delta_au")
# Half a unit of the third decimal of a printed score plus half a unit of the fourth decimal of a printed threshold.
ROUNDING = 0.00055
KEY = ("column", "row", "factor_of_0.91_e_s", "delta_au")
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
    "recovered_at_reference_threshold",
    "recovered_at_largest_threshold",
)


def read(path: Path) -> list[dict[str, str]]:
    with Path(path).open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def threshold(rows: list[dict[str, str]]) -> float:
    """The search threshold R of a thresholds table: its row of every shell."""
    found = [float(r["R_s"]) for r in rows if r["shell"] == "all"]
    if len(found) != 1:
        raise ValueError("one threshold row of every shell")
    return found[0]


def scores(rows: list[dict[str, str]]) -> dict[tuple[str, ...], float]:
    """Peak score of each injected track by place, factor and distance; NaN where the search returns no peak."""
    found = {tuple(r[k] for k in KEY): float(r["peak_score"]) for r in rows}
    if len(found) != len(rows):
        raise ValueError("an injection listed twice")
    return found


def above(found: dict[tuple[str, ...], float], limit: float) -> set[tuple[str, ...]]:
    """The injections whose peak exceeds the limit; an injection without a peak is not among them."""
    return {key for key, value in found.items() if value > limit}


def recovered(rows: list[dict[str, str]], limit: float) -> set[tuple[str, ...]]:
    """The injections admit3 flags as recovered by the search threshold. The flag compares unrounded scores; the
    table prints a score to ROUNDING, so the flag must agree with the printed score outside that window."""
    flagged = {tuple(r[k] for k in KEY) for r in rows if r["recovered_single"] == "True"}
    printed = scores(rows)
    for key in flagged ^ above(printed, limit):
        if not abs(printed[key] - limit) <= ROUNDING:
            raise ValueError(f"recovery flag of {key} contradicts its peak score {printed[key]} at threshold {limit}")
    return flagged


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


def summarize(tables: dict[int, tuple[list[dict[str, str]], list[dict[str, str]]]]) -> list[dict[str, str]]:
    """One row a box size from its (injections, thresholds) tables; the paired columns compare with REFERENCE."""
    if REFERENCE not in tables:
        raise ValueError(f"the {REFERENCE} px tables are the reference")
    limits = {size: threshold(t) for size, (_, t) in tables.items()}
    found = {size: scores(i) for size, (i, _) in tables.items()}
    base = found[REFERENCE]
    rows = []
    for size in sorted(tables, reverse=True):
        injections, here = tables[size][0], found[size]
        if set(here) != set(base):
            raise ValueError(f"the {size} px injections differ from the reference set")
        own = recovered(injections, limits[size])
        reference = recovered(tables[REFERENCE][0], limits[REFERENCE])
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
            "recovered_at_reference_threshold": str(len(above(here, limits[REFERENCE]))),
            "recovered_at_largest_threshold": str(len(above(here, max(limits.values())))),
        }
        rows.append(row)
    return rows


def render(rows: list[dict[str, str]]) -> str:
    return "".join("\t".join(r[c] for c in COLUMNS) + "\n" for r in [dict(zip(COLUMNS, COLUMNS, strict=True)), *rows])


def load(tables: Path) -> dict[int, tuple[list[dict[str, str]], list[dict[str, str]]]]:
    found = {}
    for path in sorted(Path(tables).glob("injections-grid7-b*.tsv")):
        size = int(path.stem.rsplit("b", 1)[1])
        found[size] = (read(path), read(path.with_name(f"thresholds-b{size}.tsv")))
    return found


def largest_peaks(admit: Path) -> str:
    """The PEAKS largest snr peaks of the forward and the reversed pass of an admit3 output, as a table."""
    lines = ["\t".join(("pass", *PEAK_COLUMNS))]
    for name in ("forward", "reverse"):
        with gzip.open(admit / f"peaks-{name}.tsv.gz", "rt") as handle:
            rows = [r for r in csv.DictReader(handle, delimiter="\t") if r["statistic"] == "snr"]
        rows.sort(key=lambda r: -float(r["value"]))
        lines += ["\t".join((name, *(r[c] for c in PEAK_COLUMNS))) for r in rows[:PEAKS]]
    return "\n".join(lines) + "\n"


def forward_peaks(admit: Path) -> list[tuple[float, float, float, str]]:
    """(value, column, row, distance) of every snr peak of the forward pass of an admit3 output."""
    with gzip.open(admit / "peaks-forward.tsv.gz", "rt") as handle:
        rows = [r for r in csv.DictReader(handle, delimiter="\t") if r["statistic"] == "snr"]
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
        (tables / f"peaks-b{size}.tsv").write_text(largest_peaks(admit))
    elif command == "trace" and len(args) >= 3 and all("=" in a for a in args[1:]):
        admits = {int(size): Path(path) for size, path in (a.split("=", 1) for a in args[1:])}
        limits = {size: threshold(read(admit / "thresholds.tsv")) for size, admit in admits.items()}
        text = trace({size: forward_peaks(admit) for size, admit in admits.items()}, limits)
        (Path(args[0]) / "new-peaks.tsv").write_text(text)
        print(text, end="")
    elif command == "score" and args and len(args) <= 2 and args[1:] in ([], ["--check"]):
        text = render(summarize(load(Path(args[0]))))
        retained = Path(args[0]) / "recovery.tsv"
        if args[1:]:
            if retained.read_text() != text:
                raise SystemExit("recovery.tsv differs from its recomputation")
        else:
            retained.write_text(text)
        print(text, end="")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
