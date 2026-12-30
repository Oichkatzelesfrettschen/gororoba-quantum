"""Box size of the stage 3 box median: faint injections through the blind search at each size (PREDICTION.md).

Usage: python background_box_size.py faint ENGINE_ARGS...
       python background_box_size.py tables ADMIT TABLES SIZE
       python background_box_size.py score TABLES [--check]
       python background_box_size.py trace TABLES SIZE=ADMIT...
       python background_box_size.py law TABLES [--check]
       python background_box_size.py paired TABLES [--check]
       python background_box_size.py calibrate TABLES [--check]
       python background_box_size.py missing TABLES [--check]
       python background_box_size.py subset OUT VARIANT TABLES SIZE [PLACES]
       python background_box_size.py pilot TABLES [--check]
       python background_box_size.py bodies KNOWN_BODIES TABLES SIZE=ADMIT...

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

paired writes TABLES/paired-core.tsv, one row a size under the reference (PREDICTION.md, record 20). The net gain of
a size is the mean over the cores of d, where d of a core is the mean over its injections of ln(score / reference
score) less ln of the ratio of the core's reversed maxima: both terms of a core read the same pixels, so the spread of
d over the cores is the error of the gain, with no law of the null assumed. A size passes at t of T_PASS or more. Of
the sizes of FAMILY the rule takes the passing one of largest gain and then moves to each larger passing size it does
not lead by t of T_TIE in the gain of the smaller over the larger; with no passing size the reference stays; a size
outside FAMILY is scored and never taken. calibrate writes
TABLES/rule-calibration.tsv: the share of DRAWS resamplings of the cores (generator seeded with CALIBRATION_SEED) in
which the rule takes each size, in the worlds of calibration(). missing writes TABLES/paired-missing.tsv: the pairs
of paired-core.tsv with the injections that lack a positive score at one size or both put back under the stated
conventions of missing(). subset writes, for the cores a search of some cores
left in OUT under VARIANT, TABLES/pilot/injections-grid7-bSIZE.tsv and TABLES/pilot/reverse-core-maxima-bSIZE.tsv:
the peak of an injection is the largest snr peak of the grid7 pass within NEAR_IN pixels of its place, as admit3
takes it. With PLACES, an injections table whose places are the grid7 lattice, it writes the two tables into TABLES
itself: a CCD read by this command alone, which paired, calibrate and missing then read without threshold tables.
pilot writes TABLES/pilot/pilot-gain.tsv, the net gain of every pilot size over the retained reference and
over the retained LIFTED size on the pilot's cores, with the effect a one-sided test at 0.05 detects with power 0.8, and
TABLES/pilot/pilot-controls.tsv, the pilot sizes TABLES also holds against those retained tables value by value; the
command exits nonzero where a control value differs or the run holds no control.

bodies writes TABLES/known-body-condition.tsv from the catalogued bodies of a CCD (known-bodies.tsv of the engine) and
the forward peaks of an admit3 output a size: the condition of the amendment to record 20, in body_condition(). Beside
it, known-body-chance.tsv reads the same condition on a lattice of places, in chance_condition().

tables, trace and bodies read their gzipped peak tables through the process pool, one file a worker from two files
up. The whole serial run of score over five sizes of 256 injections takes 6 ms on the build host. calibrate draws every
resampling first, in the generator's order, and maps the worlds through the pool (serial: 0.5 s for five sizes).
missing maps its pairs of sizes through the pool, one scan of the tipping score a pair (serial: 0.4 s for seven pairs
on CCD 3; pooled 0.2 s).
"""

import csv
import gzip
import itertools
import math
import random
import shutil
import statistics
import sys
from collections.abc import Callable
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
# The first science column and row of a CCD and the side of a search core: core I,J of the engine holds the columns
# FIRST_COLUMN + CORE_PX I onward and the rows FIRST_ROW + CORE_PX J onward.
FIRST_COLUMN, FIRST_ROW, CORE_PX, CORES_A_SIDE = 45, 1, 256, 8
# The radius within which admit3 takes a peak as the peak of an injection (near_in of blind_search_ccd.py).
NEAR_IN = 2.0
# Student's one-sided 0.0125 point is 2.296 at 63 degrees of freedom (64 cores) and 2.297 at 62; over the three sizes
# of FAMILY the level is at most 0.0375.
T_PASS = 2.30
T_TIE = 2.0
# The sizes the rule may take (record 20 as amended); 5 by 5 is scored and stays outside.
FAMILY = (7, 9, 11)
# Sum of the one-sided 0.05 point and the 0.8 point of the normal law: the detectable effect in units of the error.
DETECTABLE = 2.486
DRAWS = 2000
CALIBRATION_SEED = 56885
LIFTED = 7
LIFTS = (0.02, 0.04)
# The sixteen cores of record 20, drawn there.
PILOT_CORES = (
    "0,2",
    "0,3",
    "0,4",
    "0,5",
    "0,7",
    "1,4",
    "1,6",
    "2,0",
    "3,4",
    "4,4",
    "4,5",
    "5,1",
    "5,7",
    "6,4",
    "6,5",
    "7,6",
)
PAIRED_COLUMNS = (
    "box_px",
    "cores",
    "injections",
    "net_gain",
    "error",
    "t",
    "passes",
    "in_family",
    "larger_px",
    "gain_over_larger",
    "error_over_larger",
    "t_over_larger",
    "chosen",
)
MISSING_COLUMNS = (
    "box_px",
    "against_px",
    "bar",
    "only_box",
    "only_against",
    "neither",
    "net_gain",
    "t",
    "gain_by_injection",
    "gain_floor",
    "t_floor",
    "tip_score",
    "floor",
    "tip_ratio",
    "lowest_ratio",
)
# The lowest score the scan of missing() gives an injection that the smaller box does not list, and its step.
TIP_LOWEST, TIP_STEP = 1.0, 0.01
SIGN_WORLD = "null, signs flipped"
# The amendment to record 20: a known body with a forward snr peak of BODY_SNR or more within BODY_RADIUS pixels of its
# place at the reference size must have a forward peak within that radius at a size the rule proposes.
BODY_RADIUS, BODY_SNR = 4.0, 5.0
# The lattice of control places of the condition, in pixels.
CHANCE_STEP = 32
PILOT_COLUMNS = ("box_px", "against_px", "source", "cores", "injections", "net_gain", "error", "t", "detectable")
CONTROL_COLUMNS = ("box_px", "cores", "maxima_equal", "injections", "scores_equal")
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


def core_of(column: str, row: str) -> str:
    """The engine's label of the search core that holds a science pixel."""
    i, j = (int(column) - FIRST_COLUMN) // CORE_PX, (int(row) - FIRST_ROW) // CORE_PX
    if not (0 <= i < CORES_A_SIDE and 0 <= j < CORES_A_SIDE):
        raise ValueError(f"pixel ({column}, {row}) lies outside the {CORES_A_SIDE} by {CORES_A_SIDE} search cores")
    return f"{i},{j}"


def core_gains(table: Size, base: Size) -> tuple[dict[str, float], int]:
    """Net gain of one size over another by core, and the injections it rests on. An injection counts where both
    sizes print a positive score; a core counts where it holds such an injection and both sizes list its reversed
    maximum."""
    found, other = scores(table.injections), scores(base.injections)
    logs: dict[str, list[float]] = {}
    for key, value in found.items():
        reference = other.get(key, math.nan)
        if value > 0.0 and reference > 0.0:
            logs.setdefault(core_of(key[0], key[1]), []).append(math.log(value / reference))
    top = {r["core"]: float(r["value"]) for r in table.cores}
    floor = {r["core"]: float(r["value"]) for r in base.cores}
    kept = {c: v for c, v in sorted(logs.items()) if c in top and c in floor}
    gains = {c: sum(v) / len(v) - math.log(top[c] / floor[c]) for c, v in kept.items()}
    return gains, sum(len(v) for v in kept.values())


def mean_error(values: list[float]) -> tuple[float, float]:
    """Mean and its standard error; one value has an infinite error."""
    mean = sum(values) / len(values)
    if len(values) < 2:
        return mean, math.inf
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1) / len(values))


def student(mean: float, error: float) -> float:
    """Mean over error; a mean with no error counts by its sign."""
    if error > 0.0:
        return mean / error
    return math.copysign(math.inf, mean) if mean else 0.0


def choose(gain: dict[tuple[int, int], tuple[float, float]]) -> int:
    """The size the rule takes from the (mean, error) of the net gain of each pair (smaller, larger) of the sizes
    read and the reference; a size outside FAMILY is never taken."""
    family = sorted({a for a, b in gain if b == REFERENCE and a in FAMILY})
    passers = [s for s in family if student(*gain[s, REFERENCE]) >= T_PASS]
    if not passers:
        return REFERENCE
    pick = max(passers, key=lambda s: (gain[s, REFERENCE][0], s))
    for larger in passers:
        if larger > pick and student(*gain[pick, larger]) < T_TIE:
            pick = larger
    return pick


def pair_gains(tables: dict[int, Size]) -> dict[tuple[int, int], tuple[dict[str, float], int]]:
    """core_gains of every pair (smaller, larger) of the sizes up to the reference."""
    sizes = sorted(s for s in tables if s <= REFERENCE)
    if REFERENCE not in sizes or len(sizes) < 2:
        raise ValueError("the reference size and one size under it")
    return {(a, b): core_gains(tables[a], tables[b]) for a, b in itertools.combinations(sizes, 2)}


def paired(tables: dict[int, Size]) -> str:
    """One row a size under the reference: its net gain with error and t, whether it passes, whether it is of the
    family, the same gain over the next larger size read, and whether the rule takes it."""
    pairs = pair_gains(tables)
    summary = {pair: mean_error(list(gains.values())) for pair, (gains, _) in pairs.items()}
    family = sorted({a for a, b in pairs if b == REFERENCE})
    pick = choose(summary)
    lines = ["\t".join(PAIRED_COLUMNS)]
    for place, size in enumerate(family):
        gains, count = pairs[size, REFERENCE]
        mean, error = summary[size, REFERENCE]
        cells = [str(size), str(len(gains)), str(count), f"{mean:+.4f}", f"{error:.4f}", f"{student(mean, error):+.2f}"]
        cells += [str(student(mean, error) >= T_PASS), str(size in FAMILY)]
        if place + 1 < len(family):
            over, spread = summary[size, family[place + 1]]
            cells += [str(family[place + 1]), f"{over:+.4f}", f"{spread:.4f}", f"{student(over, spread):+.2f}"]
        else:
            cells += ["", "", "", ""]
        lines.append("\t".join((*cells, str(size == pick))))
    return "\n".join(lines) + "\n"


def rule_shares(
    item: tuple[dict[tuple[int, int], list[float]], list[list[int]], bool, tuple[int, ...]],
) -> list[float]:
    """Share of the draws in which the rule takes each of the sizes given, in one world of pair gains by core. A draw
    lists a core index a place (a resampling) or, where the flag is set, a sign a core."""
    world, draws, signs, sizes = item
    taken = dict.fromkeys(sizes, 0)
    for drawn in draws:
        if signs:
            gain = {
                pair: mean_error([v * s for v, s in zip(values, drawn, strict=True)]) for pair, values in world.items()
            }
        else:
            gain = {pair: mean_error([values[n] for n in drawn]) for pair, values in world.items()}
        taken[choose(gain)] += 1
    return [taken[s] / len(draws) for s in sizes]


def filled_gains(table: Size, base: Size, lone: float) -> tuple[list[float], list[int]]:
    """Net gain by core with every injection kept, and how many injections only the first size scores, only the
    second, and neither. One that the first size alone scores takes, at the second, the smallest positive score the
    second table prints; one that the second alone scores takes the score lone at the first; one that neither scores
    counts as no net gain."""
    found, other = scores(table.injections), scores(base.injections)
    low = min(v for v in other.values() if v > 0.0)
    top = {r["core"]: float(r["value"]) for r in table.cores}
    floor = {r["core"]: float(r["value"]) for r in base.cores}
    nets: dict[str, list[float]] = {}
    counts = [0, 0, 0]
    for key in sorted(found.keys() | other.keys()):
        core = core_of(key[0], key[1])
        if core not in top or core not in floor:
            continue
        value, reference = found.get(key, math.nan), other.get(key, math.nan)
        null = math.log(top[core] / floor[core])
        if value > 0.0 and reference > 0.0:
            net = math.log(value / reference) - null
        elif value > 0.0:
            counts[0] += 1
            net = math.log(value / low) - null
        elif reference > 0.0:
            counts[1] += 1
            net = math.log(lone / reference) - null
        else:
            counts[2] += 1
            net = 0.0
        nets.setdefault(core, []).append(net)
    return [sum(v) / len(v) for _, v in sorted(nets.items())], counts


def missing_pair(item: tuple[int, int, Size, Size, dict[str, float], int]) -> str:
    """One row of paired-missing.tsv: the box, the size it is held against, their tables and the gains of the pair."""
    size, other, box, against, gains, count = item
    tables = {size: box, other: against}
    bar = T_PASS if other == REFERENCE else T_TIE
    mean, error = mean_error(list(gains.values()))
    found, held = scores(tables[size].injections), scores(tables[other].injections)
    top = {r["core"]: float(r["value"]) for r in tables[size].cores}
    floor = {r["core"]: float(r["value"]) for r in tables[other].cores}
    each = [
        math.log(value / held[key]) - math.log(top[core_of(*key[:2])] / floor[core_of(*key[:2])])
        for key, value in found.items()
        if value > 0.0 and held.get(key, math.nan) > 0.0 and core_of(*key[:2]) in gains
    ]
    if len(each) != count:
        raise ValueError("the paired injections differ from those of core_gains")
    low = min(v for v in found.values() if v > 0.0)
    filled, counts = filled_gains(tables[size], tables[other], low)
    whole = student(*mean_error(filled))
    lone_scores = [v for key, v in held.items() if v > 0.0 and not found.get(key, math.nan) > 0.0]
    lowest = min(
        math.log(value / held[key]) for key, value in found.items() if value > 0.0 and held.get(key, 0.0) > 0.0
    )
    tip = "none"
    if counts[1] and whole >= bar:
        tip = "under"
        for step in range(int(low / TIP_STEP), round(TIP_LOWEST / TIP_STEP) - 1, -1):
            lone = step * TIP_STEP
            if student(*mean_error(filled_gains(tables[size], tables[other], lone)[0])) < bar:
                tip = f"{lone:.2f}"
                break
    cells = (size, other, f"{bar:.2f}", *counts, f"{mean:+.4f}", f"{student(mean, error):+.2f}")
    cells += (f"{sum(each) / len(each):+.4f}", f"{mean_error(filled)[0]:+.4f}", f"{whole:+.2f}", tip, f"{low:.3f}")
    reach = f"{math.log(float(tip) / min(lone_scores)):+.4f}" if tip not in ("none", "under") else ""
    cells += (reach, f"{lowest:+.4f}")
    return "\t".join(map(str, cells))


def missing(tables: dict[int, Size]) -> str:
    """The pairs of paired-core.tsv with the injections that core_gains drops put back. A search lists the largest
    peaks of a core, so an injection without a positive score lies under the list of its core at that size, and
    dropping it selects on the score. Columns: the bar the pair is held to (T_PASS against the reference, T_TIE
    against the next larger size); the injections only the box scores, only the other size scores, and neither;
    net_gain and t as paired-core.tsv gives them; gain_by_injection, the same gain with every paired injection
    weighted alike in place of every core; gain_floor and t_floor under filled_gains with lone at the smallest
    positive score the box's table prints (floor); tip_score, the largest lone at which t falls under the bar,
    stepping down from floor over the multiples of TIP_STEP to TIP_LOWEST (none: no injection takes lone, or t_floor
    is under the bar already; under: t holds the bar down to TIP_LOWEST); floor; tip_ratio, the log of tip_score over
    the smallest score that an injection taking lone has at the other size, which is the least fall between the sizes
    that the tip asks of any of them; lowest_ratio, the smallest log score ratio among the injections both sizes
    score. A tip_ratio under lowest_ratio asks every such injection to fall further than any scored one does. The
    floor is the smallest score of a table and not the end of the list of the injection's core, which the retained
    tables do not hold, so neither convention is a bound."""
    pairs = pair_gains(tables)
    family = sorted({a for a, b in pairs if b == REFERENCE})
    wanted = [(s, REFERENCE) for s in family] + list(itertools.pairwise(family))
    items = [(size, other, tables[size], tables[other], *pairs[size, other]) for size, other in wanted]
    return "\n".join(["\t".join(MISSING_COLUMNS), *ordered_map(missing_pair, items, min_items=2)]) + "\n"


def calibration(tables: dict[int, Size]) -> str:
    """The share of DRAWS resamplings of the cores, with replacement, in which the rule keeps the reference or takes
    each size of FAMILY that the tables hold, in four worlds: observed, the gains as measured; null, the gain of every
    pair less its mean, so that no size differs from another; and the null with LIFTED raised over every other size by
    each of LIFTS. The cores are those every pair holds. A last world, SIGN_WORLD, keeps every core and multiplies the
    measured gains of each core, all pairs together, by a sign drawn for it: a null that is symmetric about no gain
    and keeps the spread and the dependence between the pairs of a core as measured."""
    kept = {s: t for s, t in tables.items() if s in (*FAMILY, REFERENCE)}
    pairs = {pair: gains for pair, (gains, _) in pair_gains(kept).items()}
    cores = sorted(set.intersection(*(set(g) for g in pairs.values())))
    family = sorted({a for a, b in pairs if b == REFERENCE})
    if LIFTED not in family:
        raise ValueError(f"the family lacks the lifted size {LIFTED}")
    measured = {pair: [gains[c] for c in cores] for pair, gains in pairs.items()}
    null = {pair: [v - sum(values) / len(values) for v in values] for pair, values in measured.items()}

    def lifted(lift: float) -> dict[tuple[int, int], list[float]]:
        signs = {pair: (pair[0] == LIFTED) - (pair[1] == LIFTED) for pair in null}
        return {pair: [v + signs[pair] * lift for v in values] for pair, values in null.items()}

    worlds = {"observed": measured, "null": null, **{f"{LIFTED} px raised {lift}": lifted(lift) for lift in LIFTS}}
    generator = random.Random(CALIBRATION_SEED)
    sizes = (REFERENCE, *family)
    items = [
        (world, [[generator.randrange(len(cores)) for _ in cores] for _ in range(DRAWS)], False, sizes)
        for world in worlds.values()
    ]
    items.append((measured, [[1 - 2 * generator.getrandbits(1) for _ in cores] for _ in range(DRAWS)], True, sizes))
    lines = ["\t".join(("world", "draws", f"kept_{REFERENCE}", *(f"took_{s}" for s in family)))]
    for name, shares in zip((*worlds, SIGN_WORLD), ordered_map(rule_shares, items, min_items=2), strict=True):
        lines.append("\t".join((name, str(DRAWS), *(f"{share:.4f}" for share in shares))))
    return "\n".join(lines) + "\n"


def subset(out: Path, variant: str, places: Rows) -> tuple[str, str]:
    """The injections table and the reversed core maxima of a search of some cores: the cores the grid7 pass and the
    reversed pass of the variant hold, which must be the same, and the injections of places that lie in them."""
    passes = {}
    for mode in ("grid7", "reverse"):
        paths = sorted((out / f"search3-{variant}-{mode}").glob("core-[0-9]*.tsv"))
        passes[mode] = [r for path in paths for r in read(path) if r["statistic"] == "snr"]
        if not paths:
            raise ValueError(f"{out} holds no {mode} pass of {variant}")
    cores = {r["core"] for r in passes["grid7"]}
    if cores != {r["core"] for r in passes["reverse"]}:
        raise ValueError(f"the grid7 and reversed passes of {variant} in {out} hold different cores")
    lines = ["\t".join((*KEY, "peak_score"))]
    for place in places:
        if core_of(place["column"], place["row"]) not in cores:
            continue
        column, row = float(place["column"]), float(place["row"])
        near = [
            float(r["value"])
            for r in passes["grid7"]
            if math.hypot(float(r["column"]) - column, float(r["row"]) - row) <= NEAR_IN
        ]
        lines.append("\t".join((*(place[k] for k in KEY), f"{max(near, default=math.nan):.3f}")))
    return "\n".join(lines) + "\n", core_maxima([r for r in passes["reverse"] if r["core"] in cores])


def pilot_sizes(folder: Path) -> dict[int, Size]:
    found = {}
    for path in sorted(folder.glob("injections-grid7-b*.tsv")):
        size = int(path.stem.rsplit("b", 1)[1])
        found[size] = Size(read(path), [], [], read(path.with_name(f"reverse-core-maxima-b{size}.tsv")))
    return found


def pilot(tables: dict[int, Size], sizes: dict[int, Size]) -> dict[str, str]:
    """pilot-gain.tsv, one row a pilot size the retained tables lack and a retained size it is held against, the
    reference and LIFTED: its net gain over that size on the pilot's cores and the effect DETECTABLE errors wide
    (source run); then one row a retained size against the reference on those cores alone (source retained), so that
    every size reads on the same cores.
    pilot-controls.tsv, one row a pilot size the retained tables also hold: how many of its core maxima equal the
    retained ones, how many injections the retained table places in its cores (with any the control alone lists), and
    how many of those the control prints with the retained score. An injection the control omits counts as unequal."""
    gain, control = ["\t".join(PILOT_COLUMNS)], ["\t".join(CONTROL_COLUMNS)]
    runs = {size: frozenset(r["core"] for r in table.cores) for size, table in sizes.items() if size not in tables}
    if len(set(runs.values())) > 1:
        raise ValueError(f"the pilot sizes {sorted(runs)} hold different cores")
    cores = next(iter(runs.values()), frozenset())

    def row(size: int, other: int, source: str, table: Size, base: Size) -> str:
        gains, count = core_gains(table, base)
        mean, error = mean_error(list(gains.values()))
        cells = (len(gains), count, f"{mean:+.4f}", f"{error:.4f}", f"{student(mean, error):+.2f}")
        return "\t".join(map(str, (size, other, source, *cells, f"{DETECTABLE * error:.4f}")))

    for size, table in sorted(sizes.items()):
        for other in (REFERENCE, LIFTED):
            if size in tables or other not in tables:
                continue
            gain.append(row(size, other, "run", table, tables[other]))
        if size in tables:
            held = {r["core"]: r["value"] for r in tables[size].cores}
            read = {r["core"] for r in table.cores}
            printed = {tuple(r[k] for k in KEY): r["peak_score"] for r in tables[size].injections}
            expected = {key: score for key, score in printed.items() if core_of(*key[:2]) in read}
            found = {tuple(r[k] for k in KEY): r["peak_score"] for r in table.injections}
            maxima = sum(held.get(r["core"]) == r["value"] for r in table.cores)
            equal = sum(found.get(key) == score for key, score in expected.items())
            control.append(
                "\t".join(map(str, (size, len(table.cores), maxima, len(expected.keys() | found.keys()), equal)))
            )
    for size, table in sorted(tables.items()):
        if size == REFERENCE or REFERENCE not in tables or not cores:
            continue
        here = table._replace(cores=[r for r in table.cores if r["core"] in cores])
        gain.append(row(size, REFERENCE, "retained", here, tables[REFERENCE]))
    return {"pilot-gain.tsv": "\n".join(gain) + "\n", "pilot-controls.tsv": "\n".join(control) + "\n"}


def failed_controls(text: str) -> list[str]:
    """The sizes of a pilot-controls.tsv whose control did not hold, or a line for a table without a control: a
    control holds where it reads a core and an injection, and every core maximum and every score equals the retained
    one."""
    rows = [dict(zip(CONTROL_COLUMNS, line.split("\t"), strict=True)) for line in text.splitlines()[1:]]
    failed = [
        r["box_px"]
        for r in rows
        if not int(r["cores"])
        or not int(r["injections"])
        or r["maxima_equal"] != r["cores"]
        or r["scores_equal"] != r["injections"]
    ]
    return failed if rows else ["no control size"]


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


def body_condition(bodies: Rows, peaks: dict[int, list[tuple[float, float, float, str]]]) -> str:
    """One row a catalogued body on the science pixels: the largest forward snr peak within BODY_RADIUS pixels of its
    place at each size (empty where the peak lists hold none), beside its distance from the spacecraft; read, whether
    that peak reaches BODY_SNR at the reference, which is where the condition reads the body; and, for a body it reads,
    whether each other size keeps a peak there.
    A size meets the condition on a CCD where every body read keeps a peak; a CCD without a body read leaves it not
    evaluable."""
    if REFERENCE not in peaks:
        raise ValueError("the reference size")
    sizes = sorted(peaks, reverse=True)
    others = [s for s in sizes if s != REFERENCE]
    near = {s: nearest(peaks[s]) for s in sizes}
    head = ("name", "V", "delta_au", "column", "row", *(f"snr_b{s}" for s in sizes), "read")
    lines = ["\t".join((*head, *(f"kept_b{s}" for s in others)))]
    for body in bodies:
        if body["on_science_pixels"] != "true":
            continue
        best = {s: near[s](float(body["column"]), float(body["row"])) for s in sizes}
        read_here = best[REFERENCE] >= BODY_SNR
        cells = [body["name"], body["V"], f"{float(body['delta_au']):.2f}", body["column"], body["row"]]
        cells += ["" if math.isnan(best[s]) else f"{best[s]:.4f}" for s in sizes]
        cells.append(str(read_here))
        lines.append("\t".join(cells + [str(not math.isnan(best[s])) if read_here else "" for s in others]))
    return "\n".join(lines) + "\n"


def nearest(peaks: list[tuple[float, float, float, str]]) -> Callable[[float, float], float]:
    """A reader of the largest peak value within BODY_RADIUS pixels of a place, nan where no peak stands there. The
    peaks are hashed into cells of twice the radius, so a place reads nine cells in place of the whole list."""
    cell = 2.0 * BODY_RADIUS
    cells: dict[tuple[int, int], list[tuple[float, float, float]]] = {}
    for value, column, row, _ in peaks:
        cells.setdefault((int(column // cell), int(row // cell)), []).append((value, column, row))

    def read_place(column: float, row: float) -> float:
        i, j = int(column // cell), int(row // cell)
        found = [
            p[0]
            for a in (i - 1, i, i + 1)
            for b in (j - 1, j, j + 1)
            for p in cells.get((a, b), ())
            if math.hypot(p[1] - column, p[2] - row) <= BODY_RADIUS
        ]
        return max(found, default=math.nan)

    return read_place


def chance_condition(peaks: dict[int, list[tuple[float, float, float, str]]]) -> str:
    """The condition read at places that hold no catalogued body by construction of the count: a lattice of
    CHANCE_STEP pixels over the science pixels of the CCD. One row a size other than the reference: the places, the
    places read at the reference (a forward peak of BODY_SNR or more within BODY_RADIUS pixels), and how many of
    those keep a peak at the size. The share read is the chance that a body the search does not see is read, and one
    less the share kept is the chance that such a read fails the condition at the size."""
    if REFERENCE not in peaks:
        raise ValueError("the reference size")
    first_column, first_row, side = 45, 1, CORES_A_SIDE * 256
    places = [
        (first_column + CHANCE_STEP / 2 + CHANCE_STEP * i, first_row + CHANCE_STEP / 2 + CHANCE_STEP * j)
        for i in range(side // CHANCE_STEP)
        for j in range(side // CHANCE_STEP)
    ]
    reference = nearest(peaks[REFERENCE])
    read_places = [p for p in places if reference(*p) >= BODY_SNR]
    lines = ["box_px\tplaces\tread\tshare_read\tkept\tshare_kept"]
    for size in sorted((s for s in peaks if s != REFERENCE), reverse=True):
        here = nearest(peaks[size])
        kept = sum(not math.isnan(here(*p)) for p in read_places)
        share = f"{kept / len(read_places):.4f}" if read_places else ""
        lines.append(
            f"{size}\t{len(places)}\t{len(read_places)}\t{len(read_places) / len(places):.4f}\t{kept}\t{share}"
        )
    return "\n".join(lines) + "\n"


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


def rule_sizes(folder: Path) -> dict[int, Size]:
    """The sizes of a tables folder for the rule commands: load, or, for a folder without a threshold table (a CCD
    that subset alone read), its injections and reversed core maxima."""
    return load(folder) if any(folder.glob("thresholds-b*.tsv")) else pilot_sizes(folder)


RULE_TABLES = {
    "paired": ("paired-core.tsv", paired),
    "calibrate": ("rule-calibration.tsv", calibration),
    "missing": ("paired-missing.tsv", missing),
}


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
    elif command == "bodies" and len(args) >= 3 and all("=" in a for a in args[2:]):
        admits = {int(size): Path(path) for size, path in (a.split("=", 1) for a in args[2:])}
        peaks = ordered_map(forward_peaks, list(admits.values()), min_items=2)
        text = body_condition(read(Path(args[0])), dict(zip(admits, peaks, strict=True)))
        chance = chance_condition(dict(zip(admits, peaks, strict=True)))
        (Path(args[1]) / "known-body-condition.tsv").write_text(text)
        (Path(args[1]) / "known-body-chance.tsv").write_text(chance)
        print(text + chance, end="")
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
    elif command in RULE_TABLES and args and len(args) <= 2 and args[1:] in ([], ["--check"]):
        name, build = RULE_TABLES[command]
        text = build(rule_sizes(Path(args[0])))
        if not args[1:]:
            (Path(args[0]) / name).write_text(text)
        elif (Path(args[0]) / name).read_text() != text:
            raise SystemExit(f"{name} differs from its recomputation")
        print(text, end="")
    elif command == "subset" and len(args) in (4, 5):
        tables, size = Path(args[2]), int(args[3])
        places = Path(args[4]) if args[4:] else tables / f"injections-grid7-b{REFERENCE}.tsv"
        folder = tables if args[4:] else tables / "pilot"
        injections, maxima = subset(Path(args[0]), args[1], read(places))
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"injections-grid7-b{size}.tsv").write_text(injections)
        (folder / f"reverse-core-maxima-b{size}.tsv").write_text(maxima)
    elif command == "pilot" and args and len(args) <= 2 and args[1:] in ([], ["--check"]):
        folder = Path(args[0]) / "pilot"
        for name, text in pilot(load(Path(args[0])), pilot_sizes(folder)).items():
            if not args[1:]:
                (folder / name).write_text(text)
            elif (folder / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
            print(text, end="")
            if name == "pilot-controls.tsv" and failed_controls(text):
                raise SystemExit(f"{name}: the control fails at {', '.join(failed_controls(text))}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
