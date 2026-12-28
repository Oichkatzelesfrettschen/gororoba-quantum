"""The flux of a forced read in six segments of the sector (PREDICTION.md, fourth read).

Usage: python segment_split.py table TABLES [--check]
       python segment_split.py share TABLES [--check]
       python segment_split.py drop TABLES [--check]

forced-tracks.tsv of a table folder of ../background-box-size holds, for each faint injection of a CCD and each
box size, a read on the injected track at the injected pixel (kind injected) and one on the same track at an empty
pixel (kind displaced), each with the flux and its error in the six segments of the sector. The statistic of a
read is X' = Σ w_k (f_k - m)² / s², with w_k = e_k^-2, m the weighted mean of the six fluxes and s the null scale
of the read: under independent Gaussian noise it follows chi-square with five degrees of freedom at a source and
at an empty place alike. The published rule keeps a read when Σ (f_k - m)² / ((s e_k)² + (SCATTER m)²) is under
RULE a degree of freedom and the read keeps KEEP of its S/N without its strongest segment. table writes
TABLES/segment-split.tsv, one row a CCD, box size and kind; --check compares it with the recomputation. The
script takes no random input.

share reads forced-segments.tsv of the same folders (fifth read): for the largest reversed peak of each core (set
N), the injected reads of snr LIKE_SCORE (set S) and, where held, the largest forward peak of each core (set F), it
takes q, the share of the score sum of a track in the last third of the first orbit, and writes
TABLES/segment-share.tsv, one row a CCD and set, and TABLES/segment-share-peaks.tsv, one row a forward peak above
the largest reversed peak of its CCD with its q, the 95 percent point of S and the word of the registered rule
(and, added after the read, the share of that third in the weight of the peak's own track).

drop (sixth read) takes the robust score r of a read from its six score sums and weights and r' without segment
THIRD, and writes TABLES/segment-drop.tsv, one row a CCD: the spread of r and of r' over the displaced reads, the
median of ln(r' / r) over the injected reads of retained snr SOURCE_FLOOR or more, their difference D and its
jackknife error over the cores, with the count of sources that keep no positive score without the segment (they
rank lowest in the median). It also writes TABLES/segment-drop-groups.tsv, read after the result: D on the
groups of cores that share a first index, and their mean with its error.
"""

from __future__ import annotations

import math
import statistics
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import orbit_contrast as oc  # noqa: E402

BOX = HERE.parent / "background-box-size"
FOLDERS = {"cam1-ccd3": "tables", "cam1-ccd4": "tables-ccd4", "cam3-ccd2": "tables-cam3-ccd2"}
SEGMENTS = 6
# The 95 percent point of chi-square with five degrees of freedom.
CHI95 = 11.07
SCATTER = 0.30
RULE = 2.5
KEEP = 0.60
LIKE = 5.0
TOLERANCE = 1e-4
# The fifth read: the segment whose share is read (the last third of the first orbit), the snr of the injected
# reads a peak is held against, and the rounding of a printed snr.
THIRD = 3
LIKE_SCORE = (5.5, 8.0)
ROUNDING = 0.00055
SHARE_COLUMNS = (
    "ccd",
    "set",
    "reads",
    "median_q",
    "q_10",
    "q_90",
    "median_weight_share",
    "larger_q_than_s",
    "median_x",
    "larger_x_than_s",
    "largest_snr_gap",
)
# The sixth read: the clip of the score, the retained snr of a source and the rounding of a robust score.
CLIP = 1.345
SOURCE_FLOOR = 4.0
ROBUST_ROUNDING = 0.0005
MAD_TO_SIGMA = 1.4826
DROP_COLUMNS = (
    "ccd",
    "displaced",
    "sources",
    "spread",
    "spread_without",
    "ln_spread_ratio",
    "source_term",
    "gain",
    "error",
    "largest_robust_gap",
    "sources_without_score",
)
GROUP_COLUMNS = ("ccd", "group", "displaced", "sources", "gain", "error")
PEAK_COLUMNS = ("ccd", "core", "column", "row", "delta_au", "snr", "q", "s_95", "x", "weight_share", "word")
COLUMNS = (
    "ccd",
    "box_px",
    "kind",
    "reads",
    "six_segments",
    "mean_x",
    "median_x",
    "share_above_11.07",
    "ks_against_displaced",
    "ks_p",
    "mean_less_displaced",
    "reads_snr_5",
    "kept_by_rule",
    "largest_recombination_gap",
    "median_x_without_third_over_3.357",
    "third_holds_largest_term",
)
# The median of chi-square with four degrees of freedom.
CHI4_MEDIAN = 3.357


class Split(NamedTuple):
    x: float
    kept: bool
    gap: float
    rest: float
    third_leads: bool


def split(row: dict[str, str]) -> Split | None:
    """X', the verdict of the published rule and the recombination gap of a read; None where a segment has no
    weight."""
    flux = [float(row[f"flux_{k}"]) for k in range(1, SEGMENTS + 1)]
    error = [float(row[f"error_{k}"]) for k in range(1, SEGMENTS + 1)]
    if not all(math.isfinite(v) for v in (*flux, *error)):
        return None
    weight = [e**-2 for e in error]
    total = sum(weight)
    mean = sum(w * f for w, f in zip(weight, flux, strict=True)) / total
    scale = float(row["null_scale"])
    x = sum(w * (f - mean) ** 2 for w, f in zip(weight, flux, strict=True)) / scale**2
    widened = sum(
        (f - mean) ** 2 / ((scale * e) ** 2 + (SCATTER * mean) ** 2) for f, e in zip(flux, error, strict=True)
    )
    strongest = max(range(SEGMENTS), key=lambda k: flux[k] / error[k])
    rest = [k for k in range(SEGMENTS) if k != strongest]
    whole = sum(w * f for w, f in zip(weight, flux, strict=True)) / math.sqrt(total)
    without = sum(weight[k] * flux[k] for k in rest) / math.sqrt(sum(weight[k] for k in rest))
    kept = widened / (SEGMENTS - 1) < RULE and whole > 0.0 and without >= KEEP * whole
    whole_error = float(row["flux_error"])
    gap = max(abs(mean - float(row["flux"])), abs(total**-0.5 - whole_error)) / whole_error
    # Read after the table: X' of the five segments other than THIRD about their own weighted mean, and whether
    # THIRD holds the largest term of X'.
    five = [k for k in range(SEGMENTS) if k != THIRD - 1]
    center = sum(weight[k] * flux[k] for k in five) / sum(weight[k] for k in five)
    rest_x = sum(weight[k] * (flux[k] - center) ** 2 for k in five) / scale**2
    leads = max(range(SEGMENTS), key=lambda k: weight[k] * (flux[k] - mean) ** 2) == THIRD - 1
    return Split(x, kept, gap, rest_x, leads)


def summary(name: str, rows: oc.Rows) -> list[tuple[str, ...]]:
    """The rows of one CCD: by box size, the displaced reads and then the injected reads against them."""
    lines: list[tuple[str, ...]] = []
    for size in sorted({int(r["box_px"]) for r in rows}, reverse=True):
        empty: list[float] = []
        for kind in ("displaced", "injected"):
            members = [r for r in rows if int(r["box_px"]) == size and r["kind"] == kind]
            pairs = [(r, s) for r in members if (s := split(r)) is not None]
            if not pairs:
                raise SystemExit(f"{name}: no {kind} read with six segments at {size} px")
            xs = [s.x for _, s in pairs]
            bright = [s for r, s in pairs if float(r["snr"]) >= LIKE]
            if kind == "displaced":
                empty = xs
                against = ("-", "-", "-")
            else:
                d, p = oc.kolmogorov_smirnov(xs, empty)
                against = (f"{d:.3f}", f"{p:.3f}", f"{statistics.fmean(xs) - statistics.fmean(empty):+.3f}")
            cells = (
                name,
                str(size),
                kind,
                str(len(members)),
                str(len(pairs)),
                f"{statistics.fmean(xs):.3f}",
                f"{statistics.median(xs):.3f}",
                f"{sum(x > CHI95 for x in xs) / len(xs):.3f}",
                *against,
                str(len(bright)),
                str(sum(s.kept for s in bright)),
                f"{max(s.gap for _, s in pairs):.1e}",
                f"{statistics.median(s.rest for _, s in pairs) / CHI4_MEDIAN:.2f}",
                str(sum(s.third_leads for _, s in pairs)),
            )
            lines.append(cells)
    return lines


def share(row: dict[str, str]) -> tuple[float, float]:
    """q, the share of the score sum in segment THIRD, and the share of that segment in the weight."""
    scores = [float(row[f"score_{k}"]) for k in range(1, SEGMENTS + 1)]
    weights = [e**-2 if math.isfinite(e := float(row[f"error_{k}"])) else 0.0 for k in range(1, SEGMENTS + 1)]
    return scores[THIRD - 1] / sum(scores), weights[THIRD - 1] / sum(weights)


def larger(a: list[float], b: list[float]) -> float:
    """The probability that a member of a exceeds a member of b, ties counting half."""
    return sum((x > y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b))


def share_sets(rows: oc.Rows, held: dict[tuple[str, str, str], float]) -> dict[str, oc.Rows]:
    """N, S and F of one CCD, after the control that each read returns its printed or retained snr."""
    sets: dict[str, oc.Rows] = {"N": [], "S": [], "F": []}
    for row in rows:
        if row["kind"] in ("reverse", "forward"):
            sets["N" if row["kind"] == "reverse" else "F"].append(row | {"gap": row["printed"]})
        elif row["kind"] == "injected":
            first = held[row["column"], row["row"], row["delta_au"]]
            if LIKE_SCORE[0] <= float(row["snr"]) <= LIKE_SCORE[1]:
                sets["S"].append(row | {"gap": f"{first:.4f}"})
    return sets


def share_rows(name: str, rows: oc.Rows, held: dict[tuple[str, str, str], float]) -> tuple[list[tuple[str, ...]], ...]:
    sets = share_sets(rows, held)
    if not sets["N"] or not sets["S"]:
        raise SystemExit(f"{name}: no reversed peak or no injected read of like score")
    qs = {k: [share(r)[0] for r in v] for k, v in sets.items()}
    xs = {k: [s.x for r in v if (s := split(r)) is not None] for k, v in sets.items()}
    lines: list[tuple[str, ...]] = []
    for label, members in sets.items():
        if not members:
            continue
        q = sorted(qs[label])
        against = ("-", "-") if label == "S" else (f"{larger(q, qs['S']):.3f}", f"{larger(xs[label], xs['S']):.3f}")
        gap = max(abs(float(r["snr"]) - float(r["gap"])) for r in members)
        cells = (
            name,
            label,
            str(len(members)),
            f"{statistics.median(q):.3f}",
            f"{quantile(q, 0.1):.3f}",
            f"{quantile(q, 0.9):.3f}",
            f"{statistics.median(share(r)[1] for r in members):.3f}",
            against[0],
            f"{statistics.median(xs[label]):.3f}",
            against[1],
            f"{gap:.4f}",
        )
        lines.append(cells)
    top = max(float(r["snr"]) for r in sets["N"])
    cut = quantile(sorted(qs["S"]), 0.95)
    peaks: list[tuple[str, ...]] = []
    for row in sorted(sets["F"], key=lambda r: -float(r["snr"])):
        if float(row["snr"]) <= top:
            continue
        (mine, weight), found = share(row), split(row)
        word = "carried by the last third of the first orbit" if mine > cut else "not vetoed"
        place = (name, row["core"], row["column"], row["row"], row["delta_au"], row["snr"])
        read = (f"{mine:.3f}", f"{cut:.3f}", "nan" if found is None else f"{found.x:.3f}", f"{weight:.3f}")
        peaks.append((*place, *read, word))
    return lines, peaks


def quantile(values: list[float], q: float) -> float:
    """The q quantile of sorted values, with linear interpolation between ranks."""
    place = q * (len(values) - 1)
    low = math.floor(place)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (place - low)


def share_tables(box: Path = BOX) -> dict[str, str]:
    lines, peaks = ["\t".join(SHARE_COLUMNS)], ["\t".join(PEAK_COLUMNS)]
    for name, folder in FOLDERS.items():
        held = retained_snr(box, folder)
        found, above = share_rows(name, oc.read(box / folder / "forced-segments.tsv"), held)
        lines.extend("\t".join(cells) for cells in found)
        peaks.extend("\t".join(cells) for cells in above)
    return {"segment-share.tsv": "\n".join(lines) + "\n", "segment-share-peaks.tsv": "\n".join(peaks) + "\n"}


def kappa() -> float:
    """The mean square of a unit normal clipped at CLIP, which scales the robust score."""
    density = math.exp(-0.5 * CLIP**2) / math.sqrt(2.0 * math.pi)
    tail = 0.5 * math.erfc(CLIP / math.sqrt(2.0))
    return (1.0 - 2.0 * tail) - 2.0 * CLIP * density + 2.0 * CLIP**2 * tail


def robust_pair(row: dict[str, str]) -> tuple[float, float, float]:
    """r from the six score sums and weights, r' without segment THIRD, and the gap of r to the robust cell."""
    scores = [float(row[f"score_{k}"]) for k in range(1, SEGMENTS + 1)]
    weights = [e**-2 if math.isfinite(e := float(row[f"error_{k}"])) else 0.0 for k in range(1, SEGMENTS + 1)]
    whole = sum(scores) / math.sqrt(kappa() * sum(weights))
    rest = sum(weights) - weights[THIRD - 1]
    without = (sum(scores) - scores[THIRD - 1]) / math.sqrt(kappa() * rest) if rest > 0.0 else math.nan
    return whole, without, abs(whole - float(row["robust"]))


def spread(values: list[float]) -> float:
    middle = statistics.median(values)
    return MAD_TO_SIGMA * statistics.median(abs(v - middle) for v in values)


def drop_gain(empty: list[tuple[float, float]], sources: list[tuple[float, float]]) -> tuple[float, ...]:
    """The spreads of r and r' over the empty reads, ln of their ratio, the source term and the gain D."""
    wide, narrow = spread([a for a, _ in empty]), spread([b for _, b in empty])
    # A source that keeps no positive score without the segment has lost the most: it ranks lowest in the median.
    term = statistics.median(math.log(b / a) if b > 0.0 else -math.inf for a, b in sources)
    if not math.isfinite(term):
        raise SystemExit("the source term is undefined: half of the sources keep no score without the segment")
    return wide, narrow, math.log(narrow / wide), term, term - math.log(narrow / wide)


Pairs = dict[str, list[tuple[float, float]]]


def drop_pairs(name: str, rows: oc.Rows, held: dict[tuple[str, str, str], float]) -> tuple[Pairs, Pairs, list[float]]:
    """By core, r and r' of the displaced reads and of the sources, and the gap of every r to its robust cell."""
    empty: Pairs = {}
    sources: Pairs = {}
    gaps = []
    for row in rows:
        if row["kind"] not in ("displaced", "injected"):
            continue
        whole, without, gap = robust_pair(row)
        gaps.append(gap)
        if math.isnan(without):
            continue
        if row["kind"] == "displaced":
            empty.setdefault(row["core"], []).append((whole, without))
        elif held[row["column"], row["row"], row["delta_au"]] >= SOURCE_FLOOR:
            # The record takes the sources by their retained snr alone.
            if whole <= 0.0:
                raise SystemExit(f"{name}: a source of retained snr {SOURCE_FLOOR} or more reads a nonpositive score")
            sources.setdefault(row["core"], []).append((whole, without))
    if len(empty) < 2 or not sources:
        raise SystemExit(f"{name}: too few displaced or injected reads")
    return empty, sources, gaps


def drop_groups(name: str, rows: oc.Rows, held: dict[tuple[str, str, str], float]) -> list[tuple[str, ...]]:
    """D on the groups of cores that share a first index, then their mean with the error of that mean.

    Read after the result of the sixth read, as a second error of D: a jackknife that leaves one core out is not a
    consistent error of a median or of a median absolute deviation, and disjoint groups make no such assumption.
    """
    empty, sources, _ = drop_pairs(name, rows, held)
    found, gains = [], []
    for group in sorted({core.split(",")[0] for core in empty}):
        parts = [
            [p for core, pairs in sorted(side.items()) if core.split(",")[0] == group for p in pairs]
            for side in (empty, sources)
        ]
        if len(parts[0]) < 2 or not parts[1]:
            raise SystemExit(f"{name}: group {group} holds too few reads")
        gains.append(drop_gain(parts[0], parts[1])[4])
        found.append((name, group, str(len(parts[0])), str(len(parts[1])), f"{gains[-1]:+.4f}", "-"))
    error = statistics.stdev(gains) / math.sqrt(len(gains))
    counts = (str(sum(map(len, empty.values()))), str(sum(map(len, sources.values()))))
    return [*found, (name, "mean of the groups", *counts, f"{statistics.fmean(gains):+.4f}", f"{error:.4f}")]


def drop_row(name: str, rows: oc.Rows, held: dict[tuple[str, str, str], float]) -> tuple[str, ...]:
    empty, sources, gaps = drop_pairs(name, rows, held)

    def flat(group: dict[str, list[tuple[float, float]]], less: str | None = None) -> list[tuple[float, float]]:
        return [pair for core, pairs in sorted(group.items()) if core != less for pair in pairs]

    found = drop_gain(flat(empty), flat(sources))
    cores = sorted(empty)
    left = [drop_gain(flat(empty, core), flat(sources, core))[4] for core in cores]
    center = statistics.fmean(left)
    error = math.sqrt((len(cores) - 1) / len(cores) * sum((v - center) ** 2 for v in left))
    counts = (str(len(flat(empty))), str(len(flat(sources))))
    cells = (f"{found[0]:.4f}", f"{found[1]:.4f}", f"{found[2]:+.4f}", f"{found[3]:+.4f}", f"{found[4]:+.4f}")
    lost = sum(without <= 0.0 for _, without in flat(sources))
    return (name, *counts, *cells, f"{error:.4f}", f"{max(gaps):.4f}", str(lost))


def retained_snr(box: Path, folder: str) -> dict[tuple[str, str, str], float]:
    first = oc.read(box / folder / "forced-tracks.tsv")
    return {
        (r["column"], r["row"], r["delta_au"]): float(r["snr"])
        for r in first
        if r["kind"] == "injected" and int(r["box_px"]) == 15
    }


def drop_table(box: Path = BOX) -> str:
    lines = ["\t".join(DROP_COLUMNS)]
    for name, folder in FOLDERS.items():
        rows = oc.read(box / folder / "forced-segments.tsv")
        lines.append("\t".join(drop_row(name, rows, retained_snr(box, folder))))
    return "\n".join(lines) + "\n"


def drop_group_table(box: Path = BOX) -> str:
    lines = ["\t".join(GROUP_COLUMNS)]
    for name, folder in FOLDERS.items():
        rows = oc.read(box / folder / "forced-segments.tsv")
        lines.extend("\t".join(cells) for cells in drop_groups(name, rows, retained_snr(box, folder)))
    return "\n".join(lines) + "\n"


def table(box: Path = BOX) -> str:
    lines = ["\t".join(COLUMNS)]
    for name, folder in FOLDERS.items():
        lines.extend("\t".join(cells) for cells in summary(name, oc.read(box / folder / "forced-tracks.tsv")))
    return "\n".join(lines) + "\n"


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["table"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        path, text = Path(args[1]) / "segment-split.tsv", table()
        if len(args) == 2:
            path.write_text(text)
        elif path.read_text() != text:
            raise SystemExit("segment-split.tsv differs from its recomputation")
    elif args[:1] == ["share"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        for name, text in share_tables().items():
            if len(args) == 2:
                (Path(args[1]) / name).write_text(text)
            elif (Path(args[1]) / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
    elif args[:1] == ["drop"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        for name, text in (("segment-drop.tsv", drop_table()), ("segment-drop-groups.tsv", drop_group_table())):
            if len(args) == 2:
                (Path(args[1]) / name).write_text(text)
            elif (Path(args[1]) / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
