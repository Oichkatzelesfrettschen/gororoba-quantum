"""Fixed-track reads of the peaks of the 7 by 7 box: flux and weight at two box sizes, a box median with a central
hole, masks along the tracks, and the own-track spread (PREDICTION.md, records 8 to 12).

Usage: python fixed_track_reads.py score TABLES [--check]
       python fixed_track_reads.py level

score writes TABLES/fixed-track-summary.tsv and TABLES/ring-median-summary.tsv from the per-target tables and prints
both; --check compares the retained files with the recomputation and writes nothing. level prints the white-noise
cost of subtracting a local mean from a matched filter, with and without the central pixels in the mean.

The per-target tables hold what the card runs measured at a fixed place and trial track, the place and track of a
7 by 7 snr peak. The runs call prepare_core, GpuStack.stack and empirical_null of blind_search_ccd.py and are not part
of this script.

- fixed-tracks.tsv: every target under the 15 by 15 and the 7 by 7 box. flux is the stacked sum of f over the stacked
  sum of w, weight the stacked sum of w, typical_weight the median of that sum over the core for the same track,
  robust the stacked sum of u over sqrt(kappa weight). kind is injected (a grid7 injection at factor of 0.91 e/s, placed
  at injected_column and injected_row and read at its peak), reversed or forward (the three largest snr peaks of a
  core in that pass), body (a known body with a forward peak) or new (a forward peak above the threshold at 7 by 7 and
  under it at 15 by 15).
- ring-median.tsv: the injections and the three largest reversed peaks of the eight cores of column 3 under a box of
  box_px with its central hole_px by hole_px pixels left out of the median (hole_px 0: the engine's box), each with
  the empirical null of that background. ring-median-windows.tsv holds the null medians over each core.
- track-masks.tsv: along the track of a target under 7 by 7, the bins whose stacked pixel is masked, the mean count
  of unmasked pixels in its box, and the share of the weight from bins whose box holds a masked pixel.
- own-track.tsv: flux, weight, null and the spread of the target's own track over the 101 pixel box about the place.

rho is flux_b7 / flux_b15, omega is (weight_b7 / weight_b15) over (typical_weight_b7 / typical_weight_b15), and the
band is the central 95 percent of rho over the injections. A quantile interpolates linearly between order statistics.
The whole serial run of score over the 1,000 retained rows takes 6 ms on the build host, and that of level over its
12 rows 46 ms.
"""

import math
import statistics
import sys
from collections.abc import Callable, Iterable
from pathlib import Path

from background_box_size import Rows, read

# The 97.5 percent point of omega over the injections, fixed in record 12 for a test on other data.
WEIGHT_CUT = 1.048
BAND = (0.025, 0.975)
LARGE_SNR = 6.5
KINDS = ("injected", "reversed", "forward", "body", "new")
REFERENCE_BOX = ("7", "0")
RING_COLUMNS = (
    "pass",
    "box_px",
    "hole_px",
    "targets",
    "flux_over_b15_median",
    "weight_over_b7_median",
    "robust_median",
    "null_mean_median",
    "null_scale_median",
    "core_null_scale_median",
    "snr_median",
    "snr_max",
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


def omega(row: dict[str, str]) -> float:
    typical = float(row["typical_weight_b7"]) / float(row["typical_weight_b15"])
    return float(row["weight_b7"]) / float(row["weight_b15"]) / typical


def gain(row: dict[str, str]) -> float:
    return float(row["robust_b7"]) / float(row["robust_b15"])


def band(tracks: Rows) -> tuple[float, float]:
    """The central 95 percent interval of rho over the injections."""
    values = [rho(r) for r in tracks if r["kind"] == "injected"]
    return quantile(values, BAND[0]), quantile(values, BAND[1])


def track_summary(tracks: Rows) -> list[tuple[str, str]]:
    """Counts and medians of the fixed-track table: the band of rho, the peaks outside it and above WEIGHT_CUT."""
    if {r["kind"] for r in tracks} != set(KINDS):
        raise ValueError("the fixed-track table holds every kind of target and no other")
    places = [(r["pass"], r["column"], r["row"], r["delta_au"], r["factor_of_0.91_e_s"], r["snr_b7"]) for r in tracks]
    if len(set(places)) != len(places):
        raise ValueError("a target listed twice")
    low, high = band(tracks)
    by_kind = {k: [r for r in tracks if r["kind"] == k] for k in KINDS}
    injected = by_kind["injected"]
    out = [("targets", str(len(tracks))), *((f"targets_{k}", str(len(by_kind[k]))) for k in KINDS)]
    out += [("band_low", f"{low:.3f}"), ("band_high", f"{high:.3f}")]
    out += [(f"rho_median_{k}", f"{statistics.median(map(rho, by_kind[k])):.3f}") for k in KINDS]
    named = by_kind["body"] + by_kind["new"]
    out += [(f"rho_{r['kind']}_{r['column']}_{r['row']}", f"{rho(r):.3f}") for r in named]
    out += [(f"outside_band_{k}", str(sum(not low <= rho(r) <= high for r in by_kind[k]))) for k in KINDS]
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
        out.append((f"large_snr_inside_band_{kind}", str(sum(low <= rho(r) <= high for r in large))))
        out.append((f"large_snr_above_weight_cut_{kind}", str(sum(omega(r) > WEIGHT_CUT for r in large))))
    # The forward maximum leaves the known bodies out and keeps the peaks new at 7 by 7.
    passes = {"reversed": by_kind["reversed"], "forward": by_kind["forward"] + by_kind["new"]}
    for name, rows in passes.items():
        out.append((f"snr_max_{name}", f"{max(float(r['snr_b7']) for r in rows):.4f}"))
        within = [float(r["snr_b7"]) for r in rows if omega(r) <= WEIGHT_CUT]
        out.append((f"snr_max_within_weight_cut_{name}", f"{max(within):.4f}"))
    out += [(f"robust_gain_median_{k}", f"{statistics.median(map(gain, by_kind[k])):.3f}") for k in KINDS[:3]]
    for name, test in (("above", lambda r: omega(r) > WEIGHT_CUT), ("within", lambda r: omega(r) <= WEIGHT_CUT)):
        gains = [gain(r) for r in by_kind["reversed"] if test(r)]
        out.append((f"robust_gain_median_reversed_{name}_weight_cut", f"{statistics.median(gains):.3f}"))
    return out


def mask_summary(masks: Rows) -> list[tuple[str, str]]:
    """Per target new at 7 by 7 the share of its weight from bins whose box holds a masked pixel, the median share
    of the injections and the largest share of the table."""
    share: Callable[[dict[str, str]], float] = lambda r: float(r["weight_share_masked_box"])  # noqa: E731
    out = [
        (f"masked_box_weight_share_{r['column']}_{r['row']}", r["weight_share_masked_box"])
        for r in masks
        if r["kind"] == "new"
    ]
    injected = [share(r) for r in masks if r["kind"] == "injected"]
    out.append(("masked_box_weight_share_median_injected", f"{statistics.median(injected):.4f}"))
    largest = max(masks, key=share)
    out.append(("masked_box_weight_share_largest", f"{share(largest):.4f}"))
    out.append(("masked_box_weight_share_largest_at", f"{largest['kind']} {largest['column']} {largest['row']}"))
    return out


def own_track_summary(own: Rows) -> list[tuple[str, str]]:
    """The spread of each target's own track over the null spread at its place, by box size."""
    return [
        (
            f"own_track_over_null_b{r['box_px']}_{r['kind']}_{r['column']}_{r['row']}",
            f"{float(r['own_track_spread']) / float(r['null_scale']):.3f}",
        )
        for r in own
    ]


Targets = dict[tuple[str, ...], dict[str, str]]


def paired(rows: Targets, other: Targets, column: str) -> list[float]:
    """The column of each target over the same column of its row in other."""
    return [float(r[column]) / float(other[k][column]) for k, r in rows.items()]


def ring_summary(ring: Rows, windows: Rows) -> Rows:
    """One row a pass and box shape: medians over its targets, and the mean and standard error of snr over the snr of
    the same target under REFERENCE_BOX less one, in percent. flux_over_b15_median pairs each target with its row
    under the 15 by 15 box, and core_null_scale_median is the median over the cores of each core's median null
    spread."""
    key = lambda r: (r["pass"], r["column"], r["row"], r["injected_amplitude"])  # noqa: E731
    shapes: dict[tuple[str, str, str], Targets] = {}
    for r in ring:
        rows = shapes.setdefault((r["pass"], r["box_px"], r["hole_px"]), {})
        if key(r) in rows:
            raise ValueError("a target listed twice under one box shape")
        rows[key(r)] = r
    cores: dict[tuple[str, str, str], list[float]] = {}
    for w in windows:
        cores.setdefault((w["pass"], w["box_px"], w["hole_px"]), []).append(float(w["null_scale_median"]))
    if set(cores) != set(shapes) or len({len(v) for v in cores.values()}) != 1:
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
                "weight_over_b7_median": f"{statistics.median(paired(rows, base, 'weight')):.3f}",
                **{f"{c}_median": f"{statistics.median(v):.3f}" for c, v in values.items()},
                "core_null_scale_median": f"{statistics.median(cores[(name, box, hole)]):.4f}",
                "snr_max": f"{max(values['snr']):.3f}",
                "snr_change_percent_mean": f"{statistics.fmean(change):+.2f}",
                "snr_change_percent_error": f"{statistics.stdev(change) / math.sqrt(len(change)):.2f}",
            }
        )
    return out


def level_cost(width: float, box: int, hole: int) -> tuple[float, float]:
    """(signal, noise) of a matched filter after the mean over a box by box stencil, less its central hole by hole
    pixels, is subtracted from every pixel, each over its value without subtraction: white noise, a Gaussian kernel of
    the given width in pixels, exact for the mean. With kernel K and stencil S of m pixels the filter weights become
    K' = K - (K summed over S) / m; the signal is sum K' K and the noise the root of sum K'^2."""
    reach = range(-LEVEL_REACH, LEVEL_REACH + 1)
    kernel = {(x, y): math.exp(-(x * x + y * y) / (2.0 * width * width)) for x in reach for y in reach}
    half, gap = box // 2, hole // 2
    stencil = [
        (x, y) for x in range(-half, half + 1) for y in range(-half, half + 1) if hole == 0 or max(abs(x), abs(y)) > gap
    ]
    wide = range(-LEVEL_REACH - half, LEVEL_REACH + half + 1)
    level = {
        (x, y): sum(kernel.get((x - dx, y - dy), 0.0) for dx, dy in stencil) / len(stencil) for x in wide for y in wide
    }
    left = {place: kernel.get(place, 0.0) - value for place, value in level.items()}
    power = sum(v * v for v in kernel.values())
    signal = sum(left[place] * value for place, value in kernel.items()) / power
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


def summaries(tables: Path) -> dict[str, str]:
    tracks, masks, own = (read(tables / name) for name in ("fixed-tracks.tsv", "track-masks.tsv", "own-track.tsv"))
    return {
        "fixed-track-summary.tsv": render(track_summary(tracks) + mask_summary(masks) + own_track_summary(own)),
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
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
