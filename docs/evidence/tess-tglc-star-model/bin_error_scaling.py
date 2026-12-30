"""Does scaling each bin's error by the offset tracks stay the best treatment outside the CCD that chose it?

The predictions are those of PREDICTIONS-bin-error-scaling.md. Every number comes from the retained per-bin amplitudes
and variances of gls-bins; scaling, scores and spread are those of strap_or_scatter.py, and the segments those of
bin_order.py. A bin that no offset track holds is dropped, and a track sums the bins it holds. No verdict uses a random
draw; the exploratory jackknife calibration takes one QRNG seed.

At fixed pixel variance and background, a source of constant flux F adds F to the amplitude of every bin and leaves
the variances. The photometry estimates both from pixels that the source's wings reach, so this is an approximation for
a planted source (the exploratory record measures it). Under it the source adds
F sum(1/var) / sqrt(sum 1/var) = F sqrt(sum 1/var) to the S/N of a track. Over the offset scatter of the S/N this is
the contrast C = F sqrt(sum 1/var) / scatter, and a ratio of C between two treatments holds neither F nor a planted
source. The depth of a field is the median of sqrt(sum 1/var) over its 84 offset tracks.

  field NAME [--out JSON | --check JSON]    one gls-gap array: the four treatments, their contrast ratios, the
                                            jackknife over blocks of offset tracks and the verdict
  overall DIR [--out JSON | --check JSON]   the verdict over the three test fields from their records in DIR
  calibrate [--out JSON | --check JSON]     the F sqrt(sum 1/var) identity against the planted source of
                                            strap-or-scatter/remedies-04.npz
  rescore [--out JSON | --check JSON]       exploratory: forward and reverse track of every gls-gap array
  explore [--out JSON | --check JSON]       exploratory: the shifted control of ED138 sector 66, the planted-source
                                            deviation from linearity, and the offset tails of the three test fields
  jackknife-calibration [--out JSON | --check JSON]
                                            exploratory: the jackknife standard error on synthetic offset tracks
  --self-test
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable
from functools import partial
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import bin_order  # noqa: E402
import post_gap_fresh_fields as ff  # noqa: E402
import strap_or_scatter as so  # noqa: E402

import parallel  # noqa: E402

BINS = HERE / "gls-bins"
TESTED = ("tno2-73-gls-gap", "ed138-39-gls-gap", "ed138-66-gls-gap")
ARRAYS = ("tno2-19-gls-gap", "tno2-59-gls-gap", *TESTED)
CALIBRATION = HERE / "strap-or-scatter" / "remedies-04.npz"
TREATMENTS = ("none", "drop", "scaled", "shifted")
RATIOS = (("scaled", "none"), ("scaled", "drop"), ("scaled", "shifted"), ("drop", "none"))
OFFSETS = slice(1, 85)
SIDES = (slice(1, 43), slice(43, 85))
BLOCK = 12
# A log contrast ratio within TIE jackknife standard errors of zero is a tie.
TIE = 2.0
CALLS = ("best", "tie", "loses")
# docs/evidence/anu_qrng/draw-2026-12-28T183353Z.json, index 3.
CALIBRATION_SEED = 50002
TRIALS = 400
# Correlation of adjacent offset tracks and the loud windows of the synthetic offset tracks.
SCENARIOS: tuple[tuple[float, tuple[int, ...]], ...] = ((0.0, ()), (0.6, ()), (0.6, (20, 60)), (0.85, (20, 60)))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def rounded(value: float) -> float:
    return round(float(value), 3) + 0.0


def held_tables(amplitude: np.ndarray, variance: np.ndarray, time: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(track, 1 remedy, 1 source, bin, amplitude and variance), the layout strap_or_scatter.scaled reads.

    A bin without a finite amplitude and a positive variance is NaN, and a bin that no offset track holds is dropped.
    """
    require(amplitude.shape[0] == 86 and amplitude.shape == variance.shape, "expected 86 tracks")
    require(time.shape == amplitude.shape[1:], "the bin times do not match the bins")
    require(bool(np.isfinite(time).all() and (np.diff(time) > 0).all()), "the bin times do not increase")
    good = np.isfinite(amplitude) & np.isfinite(variance) & (variance > 0)
    held = good[OFFSETS].any(axis=0)
    pair = np.stack([np.where(good, amplitude, np.nan), np.where(good, variance, np.nan)], axis=-1).astype(float)
    return pair[:, None, None, held], time[held]


def load(name: str) -> tuple[np.ndarray, np.ndarray]:
    with np.load(BINS / f"{name}.npz") as data:
        return held_tables(data["amplitudes"], data["variances"], data["time"])


def after_gaps(time: np.ndarray) -> np.ndarray:
    """False in the ten bins after every gap, as bin_order.py finds gaps and counts its window."""
    keep = np.ones(len(time), bool)
    for gap, _ in bin_order.segments(time)[1:]:
        keep[gap : gap + bin_order.WIDTH] = False
    return keep


def side_factors(tables: np.ndarray) -> list[tuple[Any, np.ndarray]]:
    """(tracks, factor on their variances per bin) of strap_or_scatter.scaled, read back from its output.

    Every track of a side and both real tracks take one factor per bin, so any track that holds the bin gives it.
    A bin that no track of a group holds is NaN here.
    """
    raised = so.scaled(tables)[:, 0, ..., 1] / tables[:, 0, 0, :, 1]
    out = []
    for tracks in (*SIDES, [0, 85]):
        part = raised[tracks]
        factor = np.full(part.shape[1], np.nan)
        some = np.isfinite(part).any(axis=0)
        factor[some] = np.nanmedian(part[:, some], axis=0)
        out.append((tracks, factor))
    return out


def apply(tables: np.ndarray, factors: list[tuple[Any, np.ndarray]], shift: int) -> np.ndarray:
    out = tables[:, 0, 0].copy()
    for tracks, factor in factors:
        out[tracks, :, 1] *= np.roll(np.nan_to_num(factor, nan=1.0), shift)
    return out


def treated(tables: np.ndarray, time: np.ndarray, shift: int | None = None) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Per treatment, the (track, bin, 2) table and the bins it keeps.

    "shifted" is the control: the ratios of "scaled" moved by half the held bins of the sector, circularly. SHIFT moves
    them by another number of bins for the exploratory record.
    """
    plain, every = tables[:, 0, 0], np.ones(len(time), bool)
    factors = side_factors(tables)
    ratios = so.scaled(tables)[:, 0]
    # The read-back factors reproduce the imported scaling before they are moved.
    require(np.allclose(apply(tables, factors, 0), ratios, rtol=1e-12, atol=0, equal_nan=True), "factors differ")
    for _, factor in factors:
        require(bool(np.isfinite(factor).all()), "a group of tracks holds no bin, so its factor cannot be moved")
    return {
        "none": (plain, every),
        "drop": (plain, after_gaps(time)),
        "scaled": (ratios, every),
        "shifted": (apply(tables, factors, len(time) // 2 if shift is None else shift), every),
    }


def depth(table: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """sqrt(sum 1/var) of each track over the kept bins that have a fit."""
    held = np.isfinite(table[..., 0]) & np.isfinite(table[..., 1]) & keep
    return np.asarray(np.sqrt(np.where(held, 1 / np.where(held, table[..., 1], 1.0), 0.0).sum(axis=-1)))


def statistics(
    table: np.ndarray, keep: np.ndarray, tracks: np.ndarray, spread: Callable[[np.ndarray], Any] = so.spread
) -> dict[str, float]:
    """Offset median, offset scatter, depth and contrast over the given offset tracks."""
    snr = so.score(table[tracks, :, 0], table[tracks, :, 1], keep)[0]
    scatter, deep = float(spread(snr)), float(np.median(depth(table[tracks], keep)))
    require(scatter > 0 and deep > 0, "the offset tracks have no spread or no weight")
    return {
        "offset_median": float(np.median(snr)),
        "offset_scatter": scatter,
        "depth": deep,
        "contrast": deep / scatter,
    }


def measured(
    tables: np.ndarray,
    time: np.ndarray,
    tracks: np.ndarray,
    spread: Callable[[np.ndarray], Any] = so.spread,
    shift: int | None = None,
) -> dict[str, dict[str, float]]:
    return {
        name: statistics(table, keep, tracks, spread) for name, (table, keep) in treated(tables, time, shift).items()
    }


def log_ratios(rows: dict[str, dict[str, float]]) -> np.ndarray:
    return np.array([np.log(rows[a]["contrast"] / rows[b]["contrast"]) for a, b in RATIOS])


def replicate(
    block: np.ndarray, tables: np.ndarray, time: np.ndarray, spread: Callable[[np.ndarray], Any], shift: int | None
) -> np.ndarray:
    """Log contrast ratios without the tracks of BLOCK."""
    fewer = tables.copy()
    fewer[block] = np.nan
    return log_ratios(measured(fewer, time, np.setdiff1d(np.arange(1, 85), block), spread, shift))


def jackknife(
    tables: np.ndarray,
    time: np.ndarray,
    spread: Callable[[np.ndarray], Any] = so.spread,
    shift: int | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Log contrast ratios with each block of BLOCK adjacent offset tracks left out, and their standard errors.

    The block leaves the whole computation: the ratios of its side are recomputed without it. The fourth block holds
    the six tracks on each side of the forward track.
    """
    blocks = np.arange(1, 85).reshape(-1, BLOCK)
    one = partial(replicate, tables=tables, time=time, spread=spread, shift=shift)
    values = np.array(parallel.ordered_map(one, list(blocks), min_items=2))
    count = len(blocks)
    return values, np.sqrt((count - 1) / count * ((values - values.mean(axis=0)) ** 2).sum(axis=0))


def against(log_ratio: float, error: float) -> str:
    require(math.isfinite(log_ratio) and math.isfinite(error), "a log ratio or its error is not finite")
    require(error > 0 or (error == 0 and log_ratio == 0), "an error is negative, or zero beside a nonzero log ratio")
    if log_ratio > TIE * error:
        return "wins"
    return "loses" if log_ratio < -TIE * error else "tie"


def field_verdict(logs: dict[str, float], errors: dict[str, float]) -> str:
    """Read "loses" when "none" or "drop" beats scaling and "best" when scaling beats no remedy and the control
    with no treatment above it in contrast; "tie" otherwise."""
    call = {name: against(logs[name], errors[name]) for name in logs}
    if "loses" in (call["scaled/none"], call["scaled/drop"]):
        return "loses"
    if call["scaled/none"] == call["scaled/shifted"] == "wins" and logs["scaled/drop"] >= 0:
        return "best"
    return "tie"


def overall_verdict(fields: dict[str, str]) -> str:
    require(set(fields) == set(TESTED), "a test field has no verdict")
    require(set(fields.values()) <= set(CALLS), "a field verdict is unknown")
    if "loses" in fields.values():
        return "refuted"
    return "holds" if sum(v == "best" for v in fields.values()) >= 2 else "undecided"


def compare(tables: np.ndarray, time: np.ndarray) -> dict[str, Any]:
    rows = measured(tables, time, np.arange(1, 85))
    logs = log_ratios(rows)
    replicates, errors = jackknife(tables, time)
    names = [f"{a}/{b}" for a, b in RATIOS]
    by_name = {n: float(v) for n, v in zip(names, logs, strict=True)}
    by_error = {n: float(v) for n, v in zip(names, errors, strict=True)}
    return {
        "bins": len(time),
        "segments": [hi - lo for lo, hi in bin_order.segments(time)],
        "bins_dropped": int((~after_gaps(time)).sum()),
        "shift_bins": len(time) // 2,
        "treatments": {
            name: {key: rounded(value) for key, value in row.items()}
            | {"contrast_over_none": rounded(row["contrast"] / rows["none"]["contrast"])}
            for name, row in rows.items()
        },
        "ratios": {
            name: {
                "contrast_ratio": rounded(np.exp(by_name[name])),
                "log": rounded(by_name[name]),
                "standard_error": rounded(by_error[name]),
                "without_each_block": [rounded(v) for v in replicates[:, k]],
                "call": against(by_name[name], by_error[name]),
            }
            for k, name in enumerate(names)
        },
        "verdict": field_verdict(by_name, by_error),
    }


def overall(folder: Path) -> dict[str, Any]:
    fields = {name: str(json.loads((folder / f"{name}.json").read_text())["verdict"]) for name in TESTED}
    return {"fields": fields, "scaling_stays_the_best": overall_verdict(fields)}


def gain_ratio(gains: np.ndarray) -> float:
    """The median planted gain over the identity, inside the tolerance set before the run."""
    ratio = float(np.median(gains))
    require(0.90 <= ratio <= 1.05, "the planted gain departs from the identity by more than its tolerance")
    return ratio


def calibration(path: Path) -> dict[str, Any]:
    """The S/N that a planted source adds under each treatment, over F times the depth of the bare track."""
    with np.load(path) as data:
        remedies, time = data["tables"], data["time"]
    pair = [held_tables(remedies[:, 0, s, :, 0], remedies[:, 0, s, :, 1], time) for s in (0, 1)]
    (bare, kept), (planted, other) = pair
    require(np.array_equal(kept, other), "the planted source changes the held bins")
    treatments = treated(bare, kept)
    factors = side_factors(bare)
    offsets = np.arange(1, 85)
    record: dict[str, Any] = {"flux": so.FLUX, "bins": len(kept), "treatments": {}}
    for name in ("none", "drop", "scaled"):
        table, keep = treatments[name]
        source = apply(planted, factors, 0) if name == "scaled" else planted[:, 0, 0]
        before, after = (so.score(x[offsets, :, 0], x[offsets, :, 1], keep)[0] for x in (table, source))
        gain = float(np.median(after - before))
        row = statistics(table, keep, offsets)
        record["treatments"][name] = {
            "offset_scatter": rounded(row["offset_scatter"]),
            "planted_gain": rounded(gain),
            "identity_gain": rounded(so.FLUX * row["depth"]),
            "planted_over_identity": rounded(gain_ratio((after - before) / (so.FLUX * depth(table[offsets], keep)))),
            "planted_over_scatter": rounded(gain / row["offset_scatter"]),
            "identity_over_scatter": rounded(so.FLUX * row["contrast"]),
        }
    return record


def rescore() -> dict[str, Any]:
    """Exploratory: forward and reverse S/N over the offset scatter, raw and less the offset median."""
    out: dict[str, Any] = {}
    for name in ARRAYS:
        tables, time = load(name)
        rows = {}
        for treatment, (table, keep) in treated(tables, time).items():
            offsets = statistics(table, keep, np.arange(1, 85))
            snr = so.score(table[[0, 85], :, 0], table[[0, 85], :, 1], keep)[0]
            rows[treatment] = (
                {"offset_median": rounded(offsets["offset_median"])}
                | {
                    key: {
                        "snr": rounded(value),
                        "over_scatter": rounded(value / offsets["offset_scatter"]),
                        "calibrated": rounded((value - offsets["offset_median"]) / offsets["offset_scatter"]),
                    }
                    for key, value in zip(("forward", "reverse"), snr, strict=True)
                }
                | {"offset_scatter": rounded(offsets["offset_scatter"])}
            )
        out[name] = rows
    return out


def sample_spread(values: np.ndarray) -> float:
    return float(np.std(values, ddof=1))


def shifted_row(
    shift: int,
    tables: np.ndarray,
    factors: list[tuple[Any, np.ndarray]],
    spread: Callable[[np.ndarray], Any] = so.spread,
) -> dict[str, float]:
    """Offset scatter and contrast with the factors of "scaled" moved by SHIFT bins."""
    row = statistics(apply(tables, factors, shift), np.ones(tables.shape[3], bool), np.arange(1, 85), spread)
    return {"offset_scatter": rounded(row["offset_scatter"]), "contrast": rounded(row["contrast"])}


def control(name: str) -> dict[str, Any]:
    """Exploratory: where the factors of "scaled" land under the shifted control, and what each shift does."""
    tables, time = load(name)
    half, gap = len(time) // 2, bin_order.segments(time)[1][0]
    window = slice(gap, gap + 15)
    factors = [(tracks, np.nan_to_num(f, nan=1.0)) for tracks, f in side_factors(tables)]

    def contrast(table: np.ndarray) -> dict[str, float]:
        row = statistics(table, np.ones(len(time), bool), np.arange(1, 85))
        return {"offset_scatter": rounded(row["offset_scatter"]), "contrast": rounded(row["contrast"])}

    none = statistics(tables[:, 0, 0], np.ones(len(time), bool), np.arange(1, 85))["contrast"]
    shifts = range(1, len(time))
    swept = dict(
        zip(shifts, parallel.ordered_map(partial(shifted_row, tables=tables, factors=factors), shifts), strict=True)
    )
    scatters = np.array([row["offset_scatter"] for row in swept.values()])
    at = swept[half]["offset_scatter"]
    zeroed = {}
    for stop in (gap + 10, gap + 15):
        moved = [(tracks, np.roll(f, half)) for tracks, f in factors]
        for _, f in moved:
            f[gap:stop] = 1.0
        table = apply(tables, moved, 0)
        over = statistics(table, np.ones(len(time), bool), np.arange(1, 85))["contrast"] / none
        zeroed[f"bins {gap} to {stop - 1}"] = contrast(table) | {"contrast_over_none": rounded(over)}
    quarters = {}
    for shift in (len(time) // 4, len(time) - len(time) // 4):
        rows = measured(tables, time, np.arange(1, 85), shift=shift)
        _, errors = jackknife(tables, time, shift=shift)
        k = RATIOS.index(("scaled", "shifted"))
        value = float(log_ratios(rows)[k])
        quarters[str(shift)] = {
            "offset_scatter": rounded(rows["shifted"]["offset_scatter"]),
            "log_scaled_over_shifted": rounded(value),
            "standard_error": rounded(errors[k]),
            "call": against(value, float(errors[k])),
        }
    return {
        "shift_bins": half,
        "window_bins": [gap, gap + 14],
        "square_root_factor_per_group": [
            {
                "true": [rounded(math.sqrt(v)) for v in f[window]],
                "moved": [rounded(math.sqrt(v)) for v in np.roll(f, half)[window]],
            }
            for _, f in factors
        ],
        "all_shifts": {
            "count": len(swept),
            "median_offset_scatter": rounded(float(np.median(scatters))),
            "median_contrast_over_none": rounded(float(np.median([row["contrast"] for row in swept.values()])) / none),
            "shifts_at_or_below_the_control": [s for s, row in swept.items() if row["offset_scatter"] <= at],
        },
        "shifts": {str(s): row for s, row in swept.items()},
        "control_with_factors_removed": zeroed,
        "quarter_shifts": quarters,
    }


def linearity(path: Path) -> dict[str, Any]:
    """Exploratory: how far the planted source of remedies-04.npz departs from amplitude + F at fixed variance."""
    with np.load(path) as data:
        remedies, time = data["tables"], data["time"]
    (bare, _), (planted, _) = (held_tables(remedies[:, 0, s, :, 0], remedies[:, 0, s, :, 1], time) for s in (0, 1))
    a, b = bare[1:85, 0, 0], planted[1:85, 0, 0]
    both = np.isfinite(a).all(axis=-1) & np.isfinite(b).all(axis=-1)
    change = np.abs(b[..., 1][both] / a[..., 1][both] - 1)
    miss = b[..., 0][both] - a[..., 0][both] - so.FLUX
    factor = [
        float(np.nanmax(np.abs(q / p - 1)))
        for (_, p), (_, q) in zip(side_factors(bare), side_factors(planted), strict=True)
    ]
    return {
        "flux": so.FLUX,
        "offset_bins": int(both.sum()),
        "offset_bins_with_another_variance": int((change != 0).sum()),
        "largest_relative_variance_change": rounded(float(change.max())),
        "offset_bins_off_by_over_0.01": int((np.abs(miss) > 0.01).sum()),
        "largest_amplitude_error": rounded(float(miss[np.argmax(np.abs(miss))])),
        "largest_relative_change_of_a_scaling_factor": rounded(max(factor)),
    }


def tails(name: str) -> dict[str, Any]:
    """Exploratory: tails of the offset S/N, and the contrast ratios with the standard deviation as the scatter."""
    tables, time = load(name)
    offsets = np.arange(1, 85)
    shape = {}
    for treatment, (table, keep) in treated(tables, time).items():
        snr = so.score(table[offsets, :, 0], table[offsets, :, 1], keep)[0]
        centered = snr - snr.mean()
        lags = {}
        for lag in (1, 4):
            pairs = [(snr[side][:-lag], snr[side][lag:]) for side in (slice(0, 42), slice(42, 84))]
            first, second = (np.concatenate(part) for part in zip(*pairs, strict=True))
            lags[str(lag)] = rounded(float(np.corrcoef(first, second)[0, 1]))
        shape[treatment] = {
            "kurtosis": rounded(float((centered**4).mean() / (centered**2).mean() ** 2)),
            "percentile_95_of_absolute_snr_over_scatter": rounded(
                float(np.percentile(np.abs(snr - np.median(snr)), 95) / so.spread(snr))
            ),
            "track_lag_correlation": lags,
        }
    scatters = {}
    for label, spread in (("median_distance", so.spread), ("standard_deviation", sample_spread)):
        full = log_ratios(measured(tables, time, offsets, spread))
        replicates, errors = jackknife(tables, time, spread)
        bias = (len(replicates) - 1) * (replicates.mean(axis=0) - full)
        scatters[label] = {
            f"{a}/{b}": {
                "log": rounded(full[k]),
                "standard_error": rounded(errors[k]),
                "jackknife_bias": rounded(bias[k]),
            }
            for k, (a, b) in enumerate(RATIOS)
        }
    return {"offset_tracks": shape, "ratios": scatters}


def explore() -> dict[str, Any]:
    return {
        "evidence": "exploratory, made after the verdicts",
        "control_ed138_66": control("ed138-66-gls-gap"),
        "linearity_sector_59": linearity(CALIBRATION),
        "tails": {name: tails(name) for name in TESTED},
    }


def student_two_sided(t: float, degrees: int = 6) -> float:
    """P(|T| > t) of Student's distribution with six degrees of freedom, in closed form."""
    require(degrees == 6 and t >= 0, "the closed form is that of six degrees of freedom and t of at least 0")
    angle = math.atan(t / math.sqrt(degrees))
    c = math.cos(angle) ** 2
    return 1 - math.sin(angle) * (1 + c / 2 + 3 * c**2 / 8)


def trial(amplitude: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Log contrast ratios of one synthetic array, their jackknife errors and replicate means."""
    time = np.r_[np.arange(60) / 8, 20 + np.arange(60) / 8]
    tables, kept = held_tables(amplitude, np.ones_like(amplitude), time)
    full = log_ratios(measured(tables, kept, np.arange(1, 85)))
    replicates, errors = jackknife(tables, kept)
    return full, errors, replicates.mean(axis=0)


def jackknife_calibration() -> dict[str, Any]:
    """Exploratory: the jackknife error against the spread of the estimate over independent synthetic arrays."""
    rng = np.random.default_rng(CALIBRATION_SEED)
    rows = []
    for rho, loud in SCENARIOS:
        spreads = np.ones(120)
        for start in loud:
            spreads[start : start + 10] = 12.0
        inputs = []
        for _ in range(TRIALS):
            draws = rng.standard_normal((86, 120))
            for k in range(1, 86):
                draws[k] = rho * draws[k - 1] + math.sqrt(1 - rho**2) * draws[k]
            inputs.append(draws * spreads)
        full, errors, means = (np.array(x) for x in zip(*parallel.ordered_map(trial, inputs), strict=True))
        ratios = {}
        for k, (a, b) in enumerate(RATIOS):
            spread = float(full[:, k].std(ddof=1))
            away = np.abs(full[:, k] - full[:, k].mean())
            ratios[f"{a}/{b}"] = {
                "standard_deviation_of_the_log": rounded(spread),
                "mean_error_over_standard_deviation": rounded(float(errors[:, k].mean()) / spread),
                "rate_beyond_two_errors_of_the_mean": rounded(float((away > TIE * errors[:, k]).mean())),
                "mean_jackknife_bias": rounded(float((6 * (means[:, k] - full[:, k])).mean())),
            }
        rows.append({"track_correlation": rho, "loud_from": list(loud), "ratios": ratios})
    return {
        "evidence": "exploratory, synthetic",
        "seed": CALIBRATION_SEED,
        "trials": TRIALS,
        "two_sided_rate_beyond_two": {
            "student_6": rounded(student_two_sided(TIE)),
            "normal": rounded(math.erfc(TIE / math.sqrt(2))),
        },
        "scenarios": rows,
    }


def noise(tracks: int, bins: int) -> np.ndarray:
    """Normal deviates from a Weyl sequence in the square of the track number."""
    k, n = np.arange(1, tracks + 1)[:, None], np.arange(1, bins + 1)[None, :]
    uniform = np.modf(k**2 * n * np.sqrt(2) + k * np.sqrt(3 * n + 1) + 0.5)[0]
    return np.asarray(np.vectorize(NormalDist().inv_cdf)(np.clip(uniform, 1e-6, 1 - 1e-6)))


def synthetic(loud: tuple[int, ...], size: float = 12.0) -> tuple[np.ndarray, np.ndarray]:
    """Two segments of 60 bins; unit formal errors, and SIZE times that scatter in ten bins from each loud start."""
    time = np.r_[np.arange(60) / 8, 20 + np.arange(60) / 8]
    spreads = np.ones(120)
    for start in loud:
        spreads[start : start + 10] = size
    amplitude = noise(86, 120) * spreads
    return held_tables(amplitude, np.ones_like(amplitude), time)


def self_test() -> None:
    tables, time = synthetic((60,))
    require(int((~after_gaps(time)).sum()) == 10 and not after_gaps(time)[60:70].any(), "drop misses the window")
    require(bin_order.segments(time) == [(0, 60), (60, 120)], "the gap is not found")

    # A constant flux adds F sqrt(sum 1/var) to every track, under unequal variances and a missing bin.
    amplitude = noise(86, 120)
    variance = 0.5 + np.abs(noise(86, 121)[:, 1:])
    variance[3, 7] = np.nan
    bare, kept = held_tables(amplitude, variance, time)
    planted, _ = held_tables(amplitude + 0.7, variance, time)
    keep = after_gaps(kept)
    gain = so.score(planted[:, 0, 0, :, 0], planted[:, 0, 0, :, 1], keep)[0]
    gain -= so.score(bare[:, 0, 0, :, 0], bare[:, 0, 0, :, 1], keep)[0]
    require(np.allclose(gain, 0.7 * depth(bare[:, 0, 0], keep), rtol=1e-10, atol=0), "the identity fails")

    # A bin that no offset track holds is dropped.
    hole = np.ones((86, 120))
    hole[1:85, 5] = np.nan
    require(held_tables(hole, np.ones((86, 120)), time)[0].shape[3] == 119, "an empty bin stays")

    # Noise in the window after the gap and in one outside it: scaling beats every other treatment.
    both = compare(*synthetic((20, 60)))
    contrast = {n: r["contrast"] for n, r in both["treatments"].items()}
    require(contrast["scaled"] > contrast["drop"] > contrast["none"] > 0, f"scaling does not lead: {contrast}")
    require(contrast["shifted"] < 0.6 * contrast["scaled"], f"the control keeps the gain: {contrast}")
    require(both["verdict"] == "best" and both["shift_bins"] == 60, f"a loud field reads {both['verdict']}")
    # Noise in windows half a sector apart puts the moved ratios on loud bins: the control keeps the gain.
    alias = compare(*synthetic((0, 60)))
    require(alias["treatments"]["shifted"]["contrast"] >= alias["treatments"]["scaled"]["contrast"], "no alias")
    require(alias["verdict"] == "tie", "a control that keeps the gain reads as best")
    # Quiet errors: no treatment gains, and the verdict is a tie.
    calm = compare(*synthetic(()))
    require(calm["verdict"] == "tie", f"a quiet field reads {calm['verdict']}")
    require(abs(calm["ratios"]["scaled/none"]["log"]) < 0.1, "scaling moves a quiet field")

    # The verdict rules at their bounds.
    one = {"scaled/none": 0.3, "scaled/drop": 0.3, "scaled/shifted": 0.3, "drop/none": 0.0}
    tenth = dict.fromkeys(one, 0.1)
    require(field_verdict(one, tenth) == "best", "a clear gain is not best")
    for key, value, want in (
        ("scaled/drop", -0.21, "loses"),
        ("scaled/none", -0.21, "loses"),
        ("scaled/drop", -0.19, "tie"),
        ("scaled/drop", 0.01, "best"),
        ("scaled/none", 0.19, "tie"),
        ("scaled/shifted", 0.19, "tie"),
        ("scaled/shifted", -0.5, "tie"),
    ):
        require(field_verdict(one | {key: value}, tenth) == want, f"{key} at {value} is not {want}")
    for verdicts, want in (("best best tie", "holds"), ("best tie tie", "undecided"), ("best best loses", "refuted")):
        require(overall_verdict(dict(zip(TESTED, verdicts.split(), strict=True))) == want, f"{verdicts}: not {want}")
    print("self-test passed")


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    count = 1 if command in ("field", "overall") else 0
    tail = args[count:]
    usage = len(args) >= count and (not tail or (len(tail) == 2 and tail[0] in ("--out", "--check")))
    if command == "--self-test" and not args:
        self_test()
    elif command == "field" and usage and args[0] in ARRAYS:
        ff.emit(compare(*load(args[0])), tail)
    elif command == "overall" and usage:
        ff.emit(overall(Path(args[0])), tail)
    elif command == "calibrate" and usage:
        ff.emit(calibration(CALIBRATION), tail)
    elif command == "rescore" and usage:
        ff.emit(rescore(), tail)
    elif command == "explore" and usage:
        ff.emit(explore(), tail)
    elif command == "jackknife-calibration" and usage:
        ff.emit(jackknife_calibration(), tail)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
