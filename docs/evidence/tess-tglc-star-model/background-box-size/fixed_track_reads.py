"""Fixed-track reads of the peaks of the 7 by 7 box: flux and weight at two box sizes, a box median with a central
hole, masks along the tracks, the own-track spread, the trial tracks by distance and the box median of an even count
(PREDICTION.md, records 8 to 16).

Usage: python fixed_track_reads.py score TABLES [--check]
       python fixed_track_reads.py level
       python fixed_track_reads.py record12 TRACKS
       python fixed_track_reads.py setting TRACKS
       python fixed_track_reads.py twosize TRACKS

score writes TABLES/fixed-track-summary.tsv and TABLES/ring-median-summary.tsv from the per-target tables and prints
both; --check compares the retained files with the recomputation and writes nothing. level prints the white-noise
cost of subtracting a local mean from a matched filter, with and without the central pixels in the mean. record12
prints every line of record 12 and its amendments for the fixed-track table TRACKS of one CCD: the line, its value
and held, failed, counts against or not evaluable. setting prints the forward peaks of TRACKS that set a forward
maximum of record 12, which get the catalog check before a line on those maxima is read. twosize prints, for robust
under the 7 by 7 box, under the 15 by 15 box on the same track, and for the smaller and the geometric mean of the two,
the largest value over the reversed targets and the injections, forward peaks and known bodies above it (record 18).

The per-target tables hold what the card runs measured at a fixed place and trial track, the place and track of a
7 by 7 snr peak. The runs call prepare_core, GpuStack.stack and empirical_null of blind_search_ccd.py and are not part
of this script.

- fixed-tracks.tsv: every target under the 15 by 15 and the 7 by 7 box. flux is the stacked sum of f over the stacked
  sum of w, weight the stacked sum of w, typical_weight the median of that sum over the core for the same track,
  robust the stacked sum of u over sqrt(kappa weight). kind is injected (a grid7 injection at factor of 0.91 e/s, placed
  at injected_column and injected_row and read at its peak), reversed or forward (the three largest snr peaks of a
  core in that pass), body (a known body with a forward peak) or new (a forward peak above the threshold at 7 by 7 and
  under it at 15 by 15); a body or a new peak among the three largest of its core is listed under that kind alone.
- ring-median.tsv: the injections and the three largest reversed peaks of the eight cores of column 3 under a box of
  box_px with its central hole_px by hole_px pixels left out of the median (hole_px 0: the engine's box), each with
  the empirical null of that background. ring-median-windows.tsv holds the null medians over each core.
- track-masks.tsv: along the track of a target under 7 by 7, over every bin the track keeps inside the cube whether
  or not the bin carries weight, the bins whose stacked pixel is masked and the mean count of unmasked pixels in its
  box; the share of the weight from bins whose box holds a masked pixel; and, with a masked pixel or the cube border
  within 8 pixels of the stacked pixel (the reach of the 11 by 11 filter and the box) as the test, the bins that carry
  weight and the shares of the weight and of the score sum U.
- own-track.tsv: flux, weight, null and the spread of the target's own track over the 101 pixel box about the place.
- residual-masks.tsv: for three cores, the bins without a live pixel, the masked pixels of the raw cube and of the
  stage 3 residual in the other bins, and the score share of track-masks.tsv at the core's named peak under each mask.
- trial-shells.tsv: the trial tracks of a core by distance, the same list in the two cores read.
- shell-null.tsv: for four cores in reverse mode under boxes of 15 and 7 pixels, the medians over the core of the
  mean and spread maps of empirical_null given 24 tracks at evenly spaced places of one distance shell's trial list
  (tracks shell1 to shell4, with the shell's count of trial tracks and the largest shift of the 24), and given the
  whole trial list as the search gives it (tracks engine).
- middle-median.tsv: nine targets of three cores at their 7 by 7 place and track under boxes of 15, 7 and 5 pixels,
  with the engine's box median (the lower middle value of an even count) and with the mean of the two middle values,
  each with its own empirical null.
- thresholds-b7.tsv, written by background_box_size.py: its row over all shells is the search threshold above which an
  injection counts as recovered.

rho is flux_b7 / flux_b15, omega is (weight_b7 / weight_b15) over (typical_weight_b7 / typical_weight_b15), and the
band is the central 95 percent of rho over the injections. A target whose flux is not positive at either size has no
ratio: it counts as outside every band and enters no median of rho. A quantile interpolates linearly between order
statistics.
The whole serial run of score over the 1,207 retained rows takes 24 ms on the build host, and that of level over
its 12 rows 2 ms.
"""

import functools
import itertools
import math
import statistics
import sys
from collections.abc import Callable, Iterable
from pathlib import Path

from background_box_size import Rows, read, threshold

# The 97.5 percent point of omega over the injections, fixed in record 12 for a test on other data.
WEIGHT_CUT = 1.048
BAND = (0.025, 0.975)
LARGE_SNR = 6.5
# The fourth distance shell of the engine starts at 77.812 au, and its edge (shell_edges of blind_search_ccd.py) is the
# geometric mean of that distance and the one before it, 70.738 au: 74.191 au. The grid holds no distance between them.
FAR_SHELL_AU = 74.2
# The three shell edges, each between two neighbors of the distance grid 30 * 1.1^k au: 34.611, 50.674 and 74.191 au.
SHELL_EDGES_AU = (34.6, 50.7, FAR_SHELL_AU)
# Record 12 on a second CCD: the band of rho over the injections recovered on CCD 3, the smallest snr of a peak the
# fixed-track read takes (third amendment), and the snr from which a known body counts.
RECOVERED_BAND = (0.765, 1.121)
READ_FLOOR = 5.5
BODY_SNR = 5.0
MARGIN = 0.3
# Two peaks of opposite passes this close mark one place on the detector.
PAIR_PX = 6.0
KINDS = ("injected", "reversed", "forward", "body", "new")
# A forward peak at the census place of a body to which the admit table gives no peak: record 12 reads no line on it.
CENSUS = "census"
REFERENCE_BOX = ("7", "0")
RING_COLUMNS = (
    "pass",
    "box_px",
    "hole_px",
    "targets",
    "flux_over_b15_median",
    "flux_over_b7_median",
    "weight_over_b7_median",
    "robust_median",
    "null_mean_median",
    "null_scale_median",
    "core_null_scale_median",
    "snr_median",
    "snr_max",
    "snr_change_percent_median",
    "snr_change_percent_mean",
    "snr_change_percent_error",
)
# Box side and hole side of the level table, and the Gaussian widths whose kernels have 5.8 and 7.4 effective pixels.
LEVEL_SHAPES = ((15, 0), (9, 0), (7, 0), (7, 3), (7, 5), (9, 5))
LEVEL_WIDTHS = (0.69, 0.77)
LEVEL_REACH = 6


def quantile(values: Iterable[float], q: float) -> float:
    """The q quantile by linear interpolation between order statistics, at position (n - 1) q."""
    ordered = sorted(values)
    if not ordered or not 0.0 <= q <= 1.0:
        raise ValueError("a quantile of no values or outside 0 to 1")
    place = (len(ordered) - 1) * q
    low = math.floor(place)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (place - low)


def rho(row: dict[str, str]) -> float:
    return float(row["flux_b7"]) / float(row["flux_b15"])


def measurable(row: dict[str, str]) -> bool:
    """Whether the flux is positive at both box sizes, so that their ratio compares two sources."""
    return float(row["flux_b15"]) > 0.0 and float(row["flux_b7"]) > 0.0


def outside(row: dict[str, str], low: float, high: float) -> bool:
    """A target lies outside a band of rho when its ratio does, or when it has none."""
    return not (measurable(row) and low <= rho(row) <= high)


def exact_excess(hits: int, rows: int, other_hits: int, other_rows: int) -> float:
    """The probability of hits or more among rows when hits + other_hits marks fall at random on rows + other_rows
    (the one-sided exact test of two proportions)."""
    marks = hits + other_hits
    tail = sum(math.comb(rows, k) * math.comb(other_rows, marks - k) for k in range(hits, min(rows, marks) + 1))
    return tail / math.comb(rows + other_rows, marks)


def omega(row: dict[str, str]) -> float:
    typical = float(row["typical_weight_b7"]) / float(row["typical_weight_b15"])
    return float(row["weight_b7"]) / float(row["weight_b15"]) / typical


def weight_over_typical(row: dict[str, str], size: str) -> float:
    return float(row[f"weight_{size}"]) / float(row[f"typical_weight_{size}"])


def cell(row: dict[str, str], column: str) -> float:
    return float(row[column])


def gain(row: dict[str, str]) -> float:
    return float(row["robust_b7"]) / float(row["robust_b15"])


def band(tracks: Rows) -> tuple[float, float]:
    """The central 95 percent interval of rho over the injections."""
    values = [rho(r) for r in tracks if r["kind"] == "injected" and measurable(r)]
    return quantile(values, BAND[0]), quantile(values, BAND[1])


def unique(rows: Rows, columns: tuple[str, ...]) -> None:
    """Refuse a table that lists one target twice."""
    keys = [tuple(r[c] for c in columns) for r in rows]
    if len(set(keys)) != len(keys):
        raise ValueError(f"a target listed twice by {columns}")


def apart(row: dict[str, str], others: Rows) -> float:
    """Pixels from the place of row to the nearest place of others."""
    column, line = float(row["column"]), float(row["row"])
    return min(math.hypot(column - float(o["column"]), line - float(o["row"])) for o in others)


def well_formed(tracks: Rows) -> None:
    """Refuse a place listed twice in a pass and a weight sum that is not positive and finite."""
    unique(tracks, ("pass", "column", "row"))
    sums = ("weight_b15", "weight_b7", "typical_weight_b15", "typical_weight_b7")
    if not all(math.isfinite(float(r[c])) and float(r[c]) > 0.0 for r in tracks for c in sums):
        raise ValueError("a weight sum that is not positive and finite")


def track_summary(tracks: Rows, limit: float) -> list[tuple[str, str]]:
    """Counts and medians of the fixed-track table: the band of rho, the peaks outside it and above WEIGHT_CUT, and,
    computed after the data, the band over the injections above the search threshold limit, the peaks of the fourth
    distance shell, and the peaks with a peak of the other pass within PAIR_PX."""
    if {r["kind"] for r in tracks} != set(KINDS):
        raise ValueError("the fixed-track table holds every kind of target and no other")
    well_formed(tracks)
    low, high = band(tracks)
    by_kind = {k: [r for r in tracks if r["kind"] == k] for k in KINDS}
    injected = by_kind["injected"]
    out = [("targets", str(len(tracks))), *((f"targets_{k}", str(len(by_kind[k]))) for k in KINDS)]
    out += [("band_low", f"{low:.3f}"), ("band_high", f"{high:.3f}")]
    with_ratio = {k: [r for r in by_kind[k] if measurable(r)] for k in KINDS}
    if not all(with_ratio.values()):
        raise ValueError("a kind of target without one positive flux at both sizes")
    out += [(f"rho_median_{k}", f"{statistics.median(map(rho, with_ratio[k])):.3f}") for k in KINDS]
    named = by_kind["body"] + by_kind["new"]
    out += [(f"rho_{r['kind']}_{r['column']}_{r['row']}", f"{rho(r):.3f}" if measurable(r) else "-") for r in named]
    out += [(f"outside_band_{k}", str(sum(outside(r, low, high) for r in by_kind[k]))) for k in KINDS]
    out += [(f"flux_not_positive_{k}", str(len(by_kind[k]) - len(with_ratio[k]))) for k in KINDS]
    for size in ("b15", "b7"):
        kept = statistics.median(float(r[f"flux_{size}"]) / float(r["injected_amplitude"]) for r in injected)
        out.append((f"retention_median_{size}", f"{kept:.3f}"))
    at_place = sum((r["column"], r["row"]) == (r["injected_column"], r["injected_row"]) for r in injected)
    out.append(("injected_peak_at_injected_place", str(at_place)))
    weights = sorted(map(omega, injected))
    out += [("omega_min_injected", f"{weights[0]:.3f}"), ("omega_max_injected", f"{weights[-1]:.3f}")]
    out += [(f"omega_median_{k}", f"{statistics.median(map(omega, by_kind[k])):.3f}") for k in KINDS[:3]]
    out += [(f"omega_{r['kind']}_{r['column']}_{r['row']}", f"{omega(r):.3f}") for r in named]
    out.append(("weight_cut_from_injections", f"{quantile(weights, BAND[1]):.3f}"))
    out += [(f"above_weight_cut_{k}", str(sum(omega(r) > WEIGHT_CUT for r in by_kind[k]))) for k in KINDS]
    for kind in ("reversed", "forward"):
        large = [r for r in by_kind[kind] if float(r["snr_b7"]) >= LARGE_SNR]
        out.append((f"large_snr_{kind}", str(len(large))))
        out.append((f"large_snr_inside_band_{kind}", str(sum(not outside(r, low, high) for r in large))))
        out.append((f"large_snr_above_weight_cut_{kind}", str(sum(omega(r) > WEIGHT_CUT for r in large))))
    # The forward maximum leaves the known bodies out and keeps the peaks new at 7 by 7.
    passes = {"reversed": by_kind["reversed"], "forward": by_kind["forward"] + by_kind["new"]}
    if {r["core"] for r in passes["reversed"]} != {r["core"] for r in passes["forward"]}:
        raise ValueError("the two passes list peaks of different cores")
    for name, rows in passes.items():
        out.append((f"snr_max_{name}", f"{max(float(r['snr_b7']) for r in rows):.4f}"))
        within = [float(r["snr_b7"]) for r in rows if omega(r) <= WEIGHT_CUT]
        out.append((f"snr_max_within_weight_cut_{name}", f"{max(within):.4f}"))
    out += [(f"robust_gain_median_{k}", f"{statistics.median(map(gain, by_kind[k])):.3f}") for k in KINDS[:3]]
    sides: tuple[tuple[str, Callable[[dict[str, str]], bool]], ...] = (
        ("above", lambda r: omega(r) > WEIGHT_CUT),
        ("within", lambda r: omega(r) <= WEIGHT_CUT),
    )
    for name, test in sides:
        gains = [gain(r) for r in by_kind["reversed"] if test(r)]
        out.append((f"robust_gain_median_reversed_{name}_weight_cut", f"{statistics.median(gains):.3f}"))
    recovered = [r for r in injected if float(r["snr_b7"]) > limit]
    out.append(("recovered_injections", str(len(recovered))))
    out.append(("recovered_injections_above_weight_cut", str(sum(omega(r) > WEIGHT_CUT for r in recovered))))
    ratios = [rho(r) for r in recovered if measurable(r)]
    narrow = quantile(ratios, BAND[0]), quantile(ratios, BAND[1])
    out += [("recovered_band_low", f"{narrow[0]:.3f}"), ("recovered_band_high", f"{narrow[1]:.3f}")]
    out += [(f"outside_recovered_band_{k}", str(sum(outside(r, *narrow) for r in by_kind[k]))) for k in KINDS]
    for kind in KINDS[:3]:
        far = [r for r in by_kind[kind] if float(r["delta_au"]) >= FAR_SHELL_AU]
        out.append((f"fourth_shell_{kind}", str(len(far))))
        nearer = [r for r in by_kind[kind] if float(r["delta_au"]) < FAR_SHELL_AU]
        for name, rows in (("fourth_shell", far), ("nearer", nearer)):
            above = sum(omega(r) > WEIGHT_CUT for r in rows)
            out.append((f"above_weight_cut_{name}_{kind}", f"{above} of {len(rows)}"))
    for kind in ("reversed", "forward"):
        far = [r for r in by_kind[kind] if float(r["delta_au"]) >= FAR_SHELL_AU and float(r["snr_b7"]) >= LARGE_SNR]
        out.append((f"large_snr_fourth_shell_{kind}", str(len(far))))
    for name, other in (("forward", "reversed"), ("reversed", "forward")):
        counts = []
        for side, test in sides:
            rows = [r for r in passes[name] if test(r)]
            paired_places = sum(apart(r, passes[other]) <= PAIR_PX for r in rows)
            out.append((f"{name}_{side}_weight_cut_near_{other}_peak", f"{paired_places} of {len(rows)}"))
            counts += [paired_places, len(rows)]
        out.append((f"{name}_near_{other}_peak_exact_one_sided", f"{exact_excess(*counts):.4f}"))
    out += [
        (f"nearest_reversed_px_new_{r['column']}_{r['row']}", f"{apart(r, passes['reversed']):.1f}")
        for r in by_kind["new"]
    ]
    for size in ("b15", "b7"):
        share = functools.partial(weight_over_typical, size=size)
        out += [(f"weight_over_typical_{size}_{r['kind']}_{r['column']}_{r['row']}", f"{share(r):.4f}") for r in named]
        out.append((f"weight_over_typical_{size}_min_reversed", f"{min(map(share, by_kind['reversed'])):.4f}"))
        out.append((f"weight_over_typical_{size}_min_injected", f"{min(map(share, injected)):.4f}"))
    for column in sorted({r["core"].split(",")[0] for r in injected}, key=int):
        rows = [r for r in injected if r["core"].split(",")[0] == column]
        kept = statistics.median(float(r["flux_b15"]) / float(r["injected_amplitude"]) for r in rows)
        out.append((f"retention_median_b15_core_column_{column}", f"{kept:.3f}"))
        out.append((f"rho_median_core_column_{column}", f"{statistics.median(map(rho, filter(measurable, rows))):.3f}"))
    # Every peak a core does not list lies under its smallest listed one.
    for name, rows in passes.items():
        floor: dict[str, float] = {}
        for r in rows:
            floor[r["core"]] = min(floor.get(r["core"], math.inf), float(r["snr_b7"]))
        out.append((f"largest_unlisted_bound_{name}", f"{max(floor.values()):.4f}"))
    return out


def shell(row: dict[str, str]) -> int:
    """Distance shell 1 to 4 of a target's track."""
    return 1 + sum(float(row["delta_au"]) > edge for edge in SHELL_EDGES_AU)


def largest(rows: Rows) -> float | None:
    """The largest snr of the rows when it is READ_FLOOR or more; a smaller one is known only as under the floor."""
    top = max((float(r["snr_b7"]) for r in rows), default=-math.inf)
    return top if top >= READ_FLOOR else None


def at_most(value: float | None, limit: float | None, margin: float) -> bool | None:
    """Whether value <= limit + margin, where None stands for a value under READ_FLOOR; None when that is undecided."""
    if value is not None and limit is not None:
        return value <= limit + margin
    if limit is not None:
        return True
    if value is not None and value >= READ_FLOOR + margin:
        return False
    return None


def three_largest(rows: Rows) -> Rows:
    """The three largest peaks of each core."""
    cores: dict[str, Rows] = {}
    for r in rows:
        cores.setdefault(r["core"], []).append(r)
    return [r for core in cores.values() for r in sorted(core, key=lambda r: -float(r["snr_b7"]))[:3]]


def judged(hit: int, of: int, held: bool, against: bool) -> str:
    """The share of a count with its verdict; the callers compare the counts as whole numbers."""
    return f"{100.0 * hit / of:.1f} percent: " + ("counts against" if against else "held" if held else "failed")


def body_readings(bodies: Rows) -> Rows:
    """The largest snr peak of each named body, the first listed at equal snr. Its further peaks are the body's as
    well and carry no line."""
    if any(r["name"] == "-" for r in bodies):
        raise ValueError("a peak of kind body without the body's name")
    best: dict[str, dict[str, str]] = {}
    for r in bodies:
        if r["name"] not in best or float(r["snr_b7"]) > float(best[r["name"]]["snr_b7"]):
            best[r["name"]] = r
    return list(best.values())


def setting_peaks(tracks: Rows) -> Rows:
    """The forward peaks that set F or an F_s of record 12: the largest forward peak of READ_FLOOR or more of the CCD
    and of each shell, among all of them and among those within the cut, every peak at a shared maximum. A peak of
    kind body sets none."""
    forward = [r for r in tracks if r["kind"] in ("forward", "new")]
    out: Rows = []
    for group in (forward, *([r for r in forward if shell(r) == s] for s in (1, 2, 3, 4))):
        for rows in (group, [r for r in group if omega(r) <= WEIGHT_CUT]):
            top = max((float(r["snr_b7"]) for r in rows), default=0.0)
            if top >= READ_FLOOR:
                out += [r for r in rows if float(r["snr_b7"]) == top and r not in out]
    return out


def two_size(tracks: Rows) -> list[tuple[str, ...]]:
    """Record 18: robust under one box and under both. A row a statistic: its largest value over the reversed
    targets, the injections above that value, the forward peaks above it that belong to no body, and the known
    bodies above it. The 15 by 15 value is read on the track of the 7 by 7 peak, so its row is no search at 15."""
    well_formed(tracks)
    statistics_of: dict[str, Callable[[float, float], float]] = {
        "robust_b7": lambda wide, narrow: narrow,
        "robust_b15_on_the_b7_track": lambda wide, narrow: wide,
        "smaller_of_both": min,
        "geometric_mean": lambda wide, narrow: math.sqrt(max(wide, 0.0) * max(narrow, 0.0)),
    }
    out: list[tuple[str, ...]] = [("statistic", "reversed_max", "injected_above", "forward_above", "bodies_above")]
    for name, combine in statistics_of.items():
        values = {
            k: [combine(cell(r, "robust_b15"), cell(r, "robust_b7")) for r in tracks if r["kind"] in kinds]
            for k, kinds in (
                ("reversed", ("reversed",)),
                ("injected", ("injected",)),
                ("forward", ("forward", "new")),
                ("body", ("body",)),
            )
        }
        top = max(values["reversed"])
        counts = [f"{sum(v > top for v in values[k])} of {len(values[k])}" for k in ("injected", "forward", "body")]
        out.append((name, f"{top:.3f}", *counts))
    return out


def record_12(tracks: Rows) -> list[tuple[str, str, str]]:
    """Every line of record 12 and of its three amendments on the fixed-track table of one CCD, as (line, value,
    verdict). The verdicts are held, failed, counts against and not evaluable; a row without a line reads reported.
    The cut is omega above WEIGHT_CUT, the band RECOVERED_BAND of rho, and a forward peak of kind body is left out of
    the forward maxima and a body is read at its largest peak. The counts of peaks are read on the three largest
    peaks of each core and pass."""
    if not {"injected", "reversed", "forward"} <= {r["kind"] for r in tracks} <= {*KINDS, CENSUS}:
        raise ValueError("the table holds injections and peaks of both passes, and no unknown kind")
    well_formed(tracks)
    by_kind = {k: [r for r in tracks if r["kind"] == k] for k in KINDS}
    injected, reversed_, bodies = by_kind["injected"], by_kind["reversed"], body_readings(by_kind["body"])
    forward = by_kind["forward"] + by_kind["new"]
    listed = three_largest(reversed_)

    def within(rows: Rows) -> Rows:
        return [r for r in rows if omega(r) <= WEIGHT_CUT]

    def show(value: float | None) -> str:
        return f"under {READ_FLOOR}" if value is None else f"{value:.4f}"

    def count(rows: Rows, test: Callable[[dict[str, str]], bool]) -> tuple[int, int]:
        return sum(map(test, rows)), len(rows)

    def above(r: dict[str, str]) -> bool:
        return omega(r) > WEIGHT_CUT

    def beyond(r: dict[str, str]) -> bool:
        return outside(r, *RECOVERED_BAND)

    out: list[tuple[str, str, str]] = [("targets", str(len(tracks)), "reported")]
    out += [(f"targets_{k}", str(len(by_kind[k])), "reported") for k in KINDS]
    out.append((f"targets_{CENSUS}", str(sum(r["kind"] == CENSUS for r in tracks)), "reported"))
    # Record 12.
    known = [r for r in bodies if float(r["snr_b7"]) >= BODY_SNR]
    hit, of = count(known, above)
    out.append(("bodies_above_cut", f"{hit} of {of}", "counts against" if hit else "held" if of else "not evaluable"))
    hit, of = count(injected, above)
    out.append(("injections_above_cut", f"{hit} of {of}", judged(hit, of, 100 * hit <= 6 * of, 10 * hit > of)))
    hit, of = count(listed, above)
    out.append(("reversed_above_cut", f"{hit} of {of}", judged(hit, of, 5 * hit >= of, 10 * hit < of)))
    before = largest(reversed_), largest(forward)
    after = largest(within(reversed_)), largest(within(forward))
    out += [("R_before_cut", show(before[0]), "reported"), ("F_before_cut", show(before[1]), "reported")]
    out += [("R_after_cut", show(after[0]), "reported"), ("F_after_cut", show(after[1]), "reported")]
    close = at_most(after[1], after[0], MARGIN)
    out.append(
        ("F_within_margin_of_R_after_cut", "-", "not evaluable" if close is None else "held" if close else "failed")
    )
    # First amendment.
    if before[0] is None or before[1] is None or before[1] <= before[0]:
        effect = "not evaluable"
    elif close is False:
        effect = "counts against"
    else:
        under = at_most(after[1], after[0], 0.0)
        effect = "not evaluable" if under is None else "held" if under else "failed"
    out.append(("effectiveness_F_at_most_R_after_cut", "-", effect))
    if before[0] is None or after[0] is None:
        out.append(("recovered_injections", "-", "not evaluable"))
        found: Rows = []
    else:
        found = [r for r in injected if float(r["snr_b7"]) > before[0]]
        kept = [r for r in within(injected) if float(r["snr_b7"]) > after[0]]
        out.append(("recovered_injections_before_cut", str(len(found)), "reported"))
        if found:
            hit, of = len(kept), len(found)
            out.append(
                ("depth_after_cut", f"{hit} of {of}", judged(hit, of, 100 * hit >= 97 * of, 100 * hit < 95 * of))
            )
        else:
            out.append(("depth_after_cut", "0 of 0", "not evaluable"))
    hit, of = count(known, beyond)
    out.append(
        ("bodies_outside_band", f"{hit} of {of}", "counts against" if hit else "held" if of else "not evaluable")
    )
    hit, of = count(listed, beyond)
    out.append(("reversed_outside_band", f"{hit} of {of}", judged(hit, of, 5 * hit >= of, 100 * hit < 15 * of)))
    if found:
        hit, of = count(found, beyond)
        out.append(
            ("recovered_injections_outside_band", f"{hit} of {of}", judged(hit, of, 100 * hit <= 12 * of, False))
        )
    else:
        out.append(("recovered_injections_outside_band", "-", "not evaluable"))
    hit, of = count(listed, lambda r: shell(r) == 4)
    out.append(("reversed_in_fourth_shell", f"{hit} of {of}", judged(hit, of, 5 * hit >= 2 * of, 100 * hit < 15 * of)))
    # Second amendment.
    verdicts = []
    for s in (1, 2, 3, 4):
        back = [r for r in reversed_ if shell(r) == s]
        forth = [r for r in forward if shell(r) == s]
        values = largest(back), largest(forth), largest(within(back)), largest(within(forth))
        names = (f"R_{s}_before_cut", f"F_{s}_before_cut", f"R_{s}_after_cut", f"F_{s}_after_cut")
        out += [(name, show(value), "reported") for name, value in zip(names, values, strict=True)]
        verdicts.append(at_most(values[3], values[2], MARGIN))
    met, broken = verdicts.count(True), verdicts.count(False)
    # Under two shells beyond and under three within, a shell is undecided.
    by_shell = "counts against" if broken >= 2 else "held" if met >= 3 else "not evaluable"
    out.append(("shells_with_F_within_margin_of_R_after_cut", f"{met} of 4, {broken} beyond", by_shell))
    near = [r for r in listed if shell(r) < 4]
    hit, of = count(near, above)
    verdict = judged(hit, of, 10 * hit >= of, 20 * hit < of) if of else "not evaluable"
    out.append(("reversed_of_shells_1_to_3_above_cut", f"{hit} of {of}", verdict))
    # Third amendment: the same counts over all targets, without a line.
    for name, rows in (("reversed", reversed_), ("forward", forward)):
        for label, test in (("above_cut", above), ("outside_band", beyond)):
            hit, of = count(rows, test)
            out.append((f"all_{name}_{label}", f"{hit} of {of}", "reported"))
    return out


def mask_summary(masks: Rows) -> list[tuple[str, str]]:
    """Per target new at 7 by 7 the share of its weight from bins whose box holds a masked pixel and the share of its
    score from bins with a masked pixel within reach of the filter and the box, with the median share of the
    injections and the largest share of the table for each."""
    unique(masks, ("pass", "column", "row"))
    if not {"new", "injected"} <= {r["kind"] for r in masks}:
        raise ValueError("the mask table holds new peaks and injections")
    out = []
    for column, name in (
        ("weight_share_masked_box", "masked_box_weight_share"),
        ("score_share_mask_in_reach", "mask_in_reach_score_share"),
    ):
        share = functools.partial(cell, column=column)
        out += [(f"{name}_{r['column']}_{r['row']}", r[column]) for r in masks if r["kind"] == "new"]
        injected = [share(r) for r in masks if r["kind"] == "injected"]
        out.append((f"{name}_median_injected", f"{statistics.median(injected):.4f}"))
        largest = max(masks, key=share)
        out.append((f"{name}_largest", f"{share(largest):.4f}"))
        out.append((f"{name}_largest_at", f"{largest['kind']} {largest['column']} {largest['row']}"))
    return out


def own_track_summary(own: Rows) -> list[tuple[str, str]]:
    """The spread of each target's own track over the null spread at its place, by box size."""
    unique(own, ("pass", "column", "row", "box_px"))
    sizes: dict[tuple[str, str, str], set[str]] = {}
    for r in own:
        sizes.setdefault((r["pass"], r["column"], r["row"]), set()).add(r["box_px"])
    if not own or any(found != {"15", "7"} for found in sizes.values()):
        raise ValueError("the own-track table holds every target at 15 and at 7 pixels")
    return [
        (
            f"own_track_over_null_b{r['box_px']}_{r['kind']}_{r['column']}_{r['row']}",
            f"{float(r['own_track_spread']) / float(r['null_scale']):.3f}",
        )
        for r in own
    ]


def residual_summary(rows: Rows) -> list[tuple[str, str]]:
    """The pixels the stage 3 residual masks beyond the raw cube, and the largest change of the score share between
    the two masks."""
    unique(rows, ("pass", "core"))
    if not rows:
        raise ValueError("the residual-mask table holds a core")
    added = [int(r["residual_masked_in_live_bins"]) - int(r["raw_masked_in_live_bins"]) for r in rows]
    moved = [
        abs(cell(r, "score_share_mask_in_reach_residual") - cell(r, "score_share_mask_in_reach_raw")) for r in rows
    ]
    if min(added) < 0:
        raise ValueError("a residual masks every pixel its cube masks")
    return [
        ("residual_mask_added_pixels_largest", str(max(added))),
        ("residual_mask_score_share_change_largest", f"{max(moved):.4f}"),
    ]


def shell_summary(shells: Rows) -> list[tuple[str, str]]:
    """The trial tracks of a core and those of the fourth distance shell."""
    unique(shells, ("distance_au",))
    counts = {float(r["distance_au"]): int(r["trial_tracks"]) for r in shells}
    if not counts or min(counts.values()) < 1:
        raise ValueError("the shell table holds a positive count a distance")
    far = sum(c for d, c in counts.items() if d >= FAR_SHELL_AU)
    return [("trial_tracks", str(sum(counts.values()))), ("trial_tracks_fourth_shell", str(far))]


def shell_null_summary(rows: Rows) -> list[tuple[str, str]]:
    """Per box size and shell, the smallest and largest over the cores of the shell's null spread over the spread of
    the search's own null in that core."""
    unique(rows, ("pass", "core", "box_px", "tracks"))
    cores: dict[tuple[str, str], dict[str, float]] = {}
    for r in rows:
        cores.setdefault((r["box_px"], r["core"]), {})[r["tracks"]] = float(r["null_scale_median"])
    names = ("shell1", "shell2", "shell3", "shell4")
    if not cores or any(set(found) != {"engine", *names} for found in cores.values()):
        raise ValueError("the shell-null table holds every core and box under the engine's null and the four shells")
    out = []
    for box in sorted({box for box, _ in cores}, key=int):
        found = [v for (size, _), v in cores.items() if size == box]
        out.append((f"shell_null_cores_b{box}", str(len(found))))
        for name in names:
            ratios = [v[name] / v["engine"] for v in found]
            out.append((f"shell_null_over_engine_b{box}_{name}", f"{min(ratios):.3f} to {max(ratios):.3f}"))
        rising = sum(all(v[a] < v[b] for a, b in itertools.pairwise(names)) for v in found)
        out.append((f"shell_null_rising_cores_b{box}", str(rising)))
    return out


def median_summary(rows: Rows) -> list[tuple[str, str]]:
    """Per reversed target and box size, snr with a box median that takes the mean of the two middle values less snr
    with the engine's, which takes the lower; then the largest change of the table in absolute value."""
    unique(rows, ("pass", "column", "row", "box_px", "median"))
    pairs: dict[tuple[str, ...], dict[str, float]] = {}
    for r in rows:
        pairs.setdefault((r["kind"], r["column"], r["row"], r["box_px"]), {})[r["median"]] = float(r["snr"])
    if not pairs or any(set(found) != {"engine", "middle"} for found in pairs.values()):
        raise ValueError("the median table holds every target and box under both medians")
    change = {key: found["middle"] - found["engine"] for key, found in pairs.items()}
    out = [
        (f"middle_median_snr_change_b{box}_{kind}_{column}_{row}", f"{value:+.3f}")
        for (kind, column, row, box), value in change.items()
        if kind == "reversed"
    ]
    kind, column, row, box = max(change, key=lambda key: abs(change[key]))
    out.append(("middle_median_snr_change_largest", f"{change[(kind, column, row, box)]:+.3f}"))
    out.append(("middle_median_snr_change_largest_at", f"{kind} {column} {row} b{box}"))
    return out


Targets = dict[tuple[str, ...], dict[str, str]]


def paired(rows: Targets, other: Targets, column: str) -> list[float]:
    """The column of each target over the same column of its row in other."""
    return [float(r[column]) / float(other[k][column]) for k, r in rows.items()]


def ring_summary(ring: Rows, windows: Rows) -> Rows:
    """One row a pass and box shape: medians over its targets, and the mean and standard error of snr over the snr of
    the same target under REFERENCE_BOX less one, in percent, with the median of that change. flux_over_b15_median
    and flux_over_b7_median pair each target with its row under the 15 by 15 box and under REFERENCE_BOX, and
    core_null_scale_median is the median over the cores of each core's median null spread."""
    key = lambda r: (r["column"], r["row"], r["injected_amplitude"])  # noqa: E731
    shapes: dict[tuple[str, str, str], Targets] = {}
    for r in ring:
        rows = shapes.setdefault((r["pass"], r["box_px"], r["hole_px"]), {})
        if key(r) in rows:
            raise ValueError("a target listed twice under one box shape")
        rows[key(r)] = r
    unique(windows, ("pass", "core", "box_px", "hole_px"))
    cores: dict[tuple[str, str, str], dict[str, float]] = {}
    for w in windows:
        cores.setdefault((w["pass"], w["box_px"], w["hole_px"]), {})[w["core"]] = float(w["null_scale_median"])
    if set(cores) != set(shapes) or any(
        set(cores[s]) != {r["core"] for r in rows.values()} for s, rows in shapes.items()
    ):
        raise ValueError("the core medians cover other passes, box shapes or cores than the targets")
    out = []
    for (name, box, hole), rows in shapes.items():
        base, wide = shapes[(name, *REFERENCE_BOX)], shapes[(name, "15", "0")]
        if set(rows) != set(base) or set(rows) != set(wide):
            raise ValueError(f"the targets of box {box} hole {hole} differ from the reference set")
        values = {c: [float(r[c]) for r in rows.values()] for c in ("robust", "null_mean", "null_scale", "snr")}
        change = [100.0 * (v - 1.0) for v in paired(rows, base, "snr")]
        out.append(
            {
                "pass": name,
                "box_px": box,
                "hole_px": hole,
                "targets": str(len(rows)),
                "flux_over_b15_median": f"{statistics.median(paired(rows, wide, 'flux')):.3f}",
                "flux_over_b7_median": f"{statistics.median(paired(rows, base, 'flux')):.3f}",
                "weight_over_b7_median": f"{statistics.median(paired(rows, base, 'weight')):.3f}",
                **{f"{c}_median": f"{statistics.median(v):.3f}" for c, v in values.items()},
                "core_null_scale_median": f"{statistics.median(cores[(name, box, hole)].values()):.4f}",
                "snr_max": f"{max(values['snr']):.3f}",
                "snr_change_percent_median": f"{statistics.median(change):+.2f}",
                "snr_change_percent_mean": f"{statistics.fmean(change):+.2f}",
                "snr_change_percent_error": f"{statistics.stdev(change) / math.sqrt(len(change)):.2f}",
            }
        )
    return out


def level_cost(width: float, box: int, hole: int) -> tuple[float, float]:
    """(signal, noise) of a matched filter after the mean over a box by box stencil, less its central hole by hole
    pixels, is subtracted from every pixel, each over its value without subtraction: white noise, a Gaussian kernel of
    the given width in pixels, exact for the mean. With kernel K and stencil S of m pixels the filter weights become
    K' = K - (K summed over S) / m; the signal is sum K' K and the noise the root of sum K'^2. The kernel is the product
    of one profile along each axis, so its sum over a square is the product of two sums of the profile, and the
    stencil with a hole is the box less its central square."""
    if box % 2 != 1 or (hole and hole % 2 != 1) or not 0 <= hole < box:
        raise ValueError("a box of odd side and a hole of odd side inside it, or no hole")
    profile = {x: math.exp(-x * x / (2.0 * width * width)) for x in range(-LEVEL_REACH, LEVEL_REACH + 1)}
    wide = range(-LEVEL_REACH - box // 2, LEVEL_REACH + box // 2 + 1)

    def run(side: int) -> dict[int, float]:
        half = side // 2
        return {x: sum(profile.get(x - d, 0.0) for d in range(-half, half + 1)) for x in wide}

    whole, inner = run(box), run(hole) if hole else dict.fromkeys(wide, 0.0)
    count = box * box - hole * hole
    left = {
        (x, y): profile.get(x, 0.0) * profile.get(y, 0.0) - (whole[x] * whole[y] - inner[x] * inner[y]) / count
        for x in wide
        for y in wide
    }
    power = sum(v * v for v in profile.values()) ** 2
    signal = sum(left[(x, y)] * profile[x] * profile[y] for x in profile for y in profile) / power
    return signal, math.sqrt(sum(v * v for v in left.values()) / power)


def effective_pixels(width: float) -> float:
    """(sum K)^2 / sum K^2 of the Gaussian kernel of level_cost."""
    reach = range(-LEVEL_REACH, LEVEL_REACH + 1)
    values = [math.exp(-(x * x + y * y) / (2.0 * width * width)) for x in reach for y in reach]
    return sum(values) ** 2 / sum(v * v for v in values)


def level_table() -> str:
    lines = ["\t".join(("effective_pixels", "box_px", "hole_px", "signal", "noise", "snr"))]
    for width in LEVEL_WIDTHS:
        for box, hole in LEVEL_SHAPES:
            signal, noise = level_cost(width, box, hole)
            cells = (
                f"{effective_pixels(width):.2f}",
                str(box),
                str(hole),
                f"{signal:.3f}",
                f"{noise:.3f}",
                f"{signal / noise:.3f}",
            )
            lines.append("\t".join(cells))
    return "\n".join(lines) + "\n"


def render(pairs: list[tuple[str, str]]) -> str:
    return "".join(f"{name}\t{value}\n" for name, value in [("statistic", "value"), *pairs])


def render_ring(rows: Rows) -> str:
    return "".join(
        "\t".join(r[c] for c in RING_COLUMNS) + "\n"
        for r in [dict(zip(RING_COLUMNS, RING_COLUMNS, strict=True)), *rows]
    )


def coherent(tracks: Rows, other: Rows, name: str) -> None:
    """Refuse a per-target table that holds a place fixed-tracks.tsv does not hold in that pass under that kind."""
    kinds = {(r["pass"], r["column"], r["row"]): r["kind"] for r in tracks}
    for r in other:
        if kinds.get((r["pass"], r["column"], r["row"])) != r["kind"]:
            raise ValueError(f"{name} holds a target that the fixed-track table does not hold under that kind")


def summaries(tables: Path) -> dict[str, str]:
    tracks, masks, own = (read(tables / name) for name in ("fixed-tracks.tsv", "track-masks.tsv", "own-track.tsv"))
    medians = read(tables / "middle-median.tsv")
    for name, rows in (("track-masks.tsv", masks), ("own-track.tsv", own), ("middle-median.tsv", medians)):
        coherent(tracks, rows, name)
    return {
        "fixed-track-summary.tsv": render(
            track_summary(tracks, threshold(read(tables / "thresholds-b7.tsv")))
            + mask_summary(masks)
            + own_track_summary(own)
            + residual_summary(read(tables / "residual-masks.tsv"))
            + shell_summary(read(tables / "trial-shells.tsv"))
            + shell_null_summary(read(tables / "shell-null.tsv"))
            + median_summary(medians)
        ),
        "ring-median-summary.tsv": render_ring(
            ring_summary(read(tables / "ring-median.tsv"), read(tables / "ring-median-windows.tsv"))
        ),
    }


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    if command == "score" and args and args[1:] in ([], ["--check"]):
        tables = Path(args[0])
        for name, text in summaries(tables).items():
            if not args[1:]:
                (tables / name).write_text(text)
            elif (tables / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
            print(text, end="")
    elif command == "level" and not args:
        print(level_table(), end="")
    elif command == "setting" and len(args) == 1:
        columns = ("core", "column", "row", "delta_au", "snr_b7")
        peaks = setting_peaks(read(Path(args[0])))
        print("".join("\t".join(row) + "\n" for row in [columns, *([r[c] for c in columns] for r in peaks)]), end="")
    elif command == "twosize" and len(args) == 1:
        print("".join("\t".join(row) + "\n" for row in two_size(read(Path(args[0])))), end="")
    elif command == "record12" and len(args) == 1:
        print(
            "".join("\t".join(row) + "\n" for row in [("line", "value", "verdict"), *record_12(read(Path(args[0])))]),
            end="",
        )
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
