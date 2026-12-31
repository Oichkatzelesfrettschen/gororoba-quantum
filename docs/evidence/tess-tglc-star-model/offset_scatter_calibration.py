"""How well does the block jackknife measure the error of an offset scatter ratio on tracks correlated as measured?

bin_error_scaling.py compares treatments by the log ratio of two contrasts and takes its error from a jackknife over
seven blocks of twelve offset tracks. This script draws synthetic arrays that keep, for each of the three scored fields,
its formal variances, its missing bins and the scatter of every bin over the offset tracks, and that correlate tracks
and bins as measured. Under this model the log ratio of an infinite number of tracks is known, so the error, the bias
and the rate beyond two errors each have a value to be read against.

  calibrate [--out JSON | --check JSON]        the synthetic arrays, for both scatters
  explore [--out JSON | --check JSON]          what the model leaves out, after the verdicts
  heldout NAME [--out JSON | --check JSON]     one held-out array under PREDICTIONS-offset-tails.md
  --self-test
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import bin_error_scaling as bs  # noqa: E402
import bin_order  # noqa: E402
import post_gap_fresh_fields as ff  # noqa: E402
import strap_or_scatter as so  # noqa: E402

import parallel  # noqa: E402

HELD_OUT = ("ed138-12-gls", "ed138-104-gls")
# docs/evidence/anu_qrng/draw-2026-12-31T021035Z.json, index 0.
SEED = 17401
# The same draw, index 1.
EXPLORE_SEED = 58116
TRIALS = 400
SEQUENCES = 4000
SIDE = 42
LAGS = (1, 4)
SPREADS: dict[str, Callable[[np.ndarray], Any]] = {"median_distance": so.spread, "standard_deviation": bs.sample_spread}
NAMES = tuple(f"{a}/{b}" for a, b in bs.RATIOS)
require, rounded = bs.require, bs.rounded


def lag_correlation(rows: np.ndarray, lag: int) -> float:
    """Correlation of the S/N of offset tracks LAG apart, pooled over the two sides as bin_error_scaling.tails does."""
    pairs = [(rows[side][:-lag], rows[side][lag:]) for side in (slice(0, SIDE), slice(SIDE, 2 * SIDE))]
    first, second = (np.concatenate(part) for part in zip(*pairs, strict=True))
    return float(np.corrcoef(first, second)[0, 1])


def track_correlation(decay: float, angle: float) -> np.ndarray:
    """Correlation at lags 0 to 41 of a second-order autoregression with the roots DECAY exp(+- i ANGLE)."""
    one, two = 2 * decay * math.cos(angle), -(decay**2)
    out = np.ones(SIDE)
    out[1] = one / (1 - two)
    for lag in range(2, SIDE):
        out[lag] = one * out[lag - 1] + two * out[lag - 2]
    return out


def root(correlation: np.ndarray) -> np.ndarray:
    """Cholesky factor of the Toeplitz matrix of a correlation."""
    index = np.abs(np.subtract.outer(np.arange(len(correlation)), np.arange(len(correlation))))
    return np.asarray(np.linalg.cholesky(correlation[index]))


def sample_lags(model: tuple[float, float], draws: np.ndarray) -> np.ndarray:
    """Mean over the synthetic sequences of the pooled correlations at LAGS."""
    lower = root(track_correlation(*model))
    rows = np.concatenate([draws[:, :SIDE] @ lower.T, draws[:, SIDE:] @ lower.T], axis=1)
    out = []
    for lag in LAGS:
        first = np.concatenate([rows[:, : SIDE - lag], rows[:, SIDE : 2 * SIDE - lag]], axis=1)
        second = np.concatenate([rows[:, lag:SIDE], rows[:, SIDE + lag :]], axis=1)
        first = first - first.mean(axis=1, keepdims=True)
        second = second - second.mean(axis=1, keepdims=True)
        norm = np.sqrt((first**2).sum(axis=1) * (second**2).sum(axis=1))
        out.append(float(((first * second).sum(axis=1) / norm).mean()))
    return np.array(out)


def fit_tracks(target: np.ndarray, draws: np.ndarray) -> tuple[float, float]:
    """The autoregression whose finite sequences show the measured correlations at LAGS, on a grid of its roots."""
    grid = [(d / 100, a * math.pi / 100) for d in range(40, 97, 2) for a in range(2, 50, 2)]
    seen = np.array(parallel.ordered_map(partial(sample_lags, draws=draws), grid))
    best = int(np.argmin(((seen - target) ** 2).sum(axis=1)))
    require(bool(np.abs(seen[best] - target).max() < 0.05), "no autoregression shows the measured correlations")
    return grid[best]


def shape(tables: np.ndarray, time: np.ndarray) -> dict[str, Any]:
    """What a synthetic array takes from a field: scatter over formal error per bin, and the lag-1 bin correlation."""
    offsets = tables[bs.OFFSETS, 0, 0]
    size = offsets[..., 0] / np.sqrt(offsets[..., 1])
    scatter = so.spread(size)
    require(bool((scatter > 0).all()), "a bin has no scatter")
    unit = np.clip((size - np.nanmedian(size, axis=0)) / scatter, -5, 5)
    first, second = [], []
    for low, high in bin_order.segments(time):
        a, b = unit[:, low : high - 1].ravel(), unit[:, low + 1 : high].ravel()
        good = np.isfinite(a) & np.isfinite(b)
        first.append(a[good])
        second.append(b[good])
    adjacent = float(np.corrcoef(np.concatenate(first), np.concatenate(second))[0, 1])
    snr = so.score(offsets[..., 0], offsets[..., 1], np.ones(len(time), bool))[0]
    return {"scatter": scatter, "adjacent": adjacent, "lags": np.array([lag_correlation(snr, lag) for lag in LAGS])}


def bin_root(time: np.ndarray, adjacent: float) -> np.ndarray:
    """Cholesky factor over the bins: a first-order autoregression inside each segment, none across a gap."""
    out = np.zeros((len(time), len(time)))
    for low, high in bin_order.segments(time):
        out[low:high, low:high] = root(adjacent ** np.arange(high - low))
    return out


def mixture_scatter(variances: np.ndarray, spread: str) -> float:
    """What a scatter gives on endless draws of tracks with mean zero and these variances, one per track."""
    if spread == "standard_deviation":
        return math.sqrt(float(variances.mean()))
    # 1.4826 times the median distance: half of the mixture lies within it.
    deviations = np.sqrt(variances)
    low, high = 0.0, 10 * float(deviations.max())
    for _ in range(80):
        middle = (low + high) / 2
        inside = float(np.mean([math.erf(middle / (d * math.sqrt(2))) for d in deviations]))
        low, high = (middle, high) if inside < 0.5 else (low, middle)
    return 1.4826 * low


def true_logs(tables: np.ndarray, time: np.ndarray, scatter: np.ndarray, across: np.ndarray, spread: str) -> np.ndarray:
    """Log contrast ratios of endless draws: median depth over the scatter of the mixture of the 84 tracks.

    SCATTER gives the true scatter over formal error, per bin or per track and bin. "scaled" raises each bin by the
    true scatter of its bin, the limit of the factors that the other side lends.
    """
    plain = tables[bs.OFFSETS, 0, 0, :, 1]
    loads_of = np.broadcast_to(scatter, plain.shape)
    lent = np.concatenate([loads_of[SIDE:], loads_of[:SIDE]])
    raised = np.maximum(1.0, lent) ** 2
    every, half = np.ones(len(time), bool), len(time) // 2
    kept = {"none": every, "drop": bs.after_gaps(time), "scaled": every, "shifted": every}
    factor = {"none": np.ones_like(raised), "drop": np.ones_like(raised), "scaled": raised}
    factor["shifted"] = np.roll(raised, half, axis=1)
    contrast = {}
    for name, keep in kept.items():
        weight = np.where(np.isfinite(plain) & keep, 1 / (plain * factor[name]), 0.0)
        depth = np.sqrt(weight.sum(axis=1))
        loads = (np.nan_to_num(np.sqrt(plain)) * weight * loads_of) @ across
        contrast[name] = float(np.median(depth)) / mixture_scatter((loads**2).sum(axis=1) / depth**2, spread)
    return np.array([math.log(contrast[a] / contrast[b]) for a, b in bs.RATIOS])


def trial(draws: np.ndarray, tables: np.ndarray, time: np.ndarray, spread: str) -> tuple[np.ndarray, ...]:
    """Log ratios, jackknife errors and jackknife bias of one synthetic array."""
    fake = tables.copy()
    fake[bs.OFFSETS, 0, 0, :, 0] = draws
    full = bs.log_ratios(bs.measured(fake, time, np.arange(1, 85), SPREADS[spread]))
    replicates, errors = bs.jackknife(fake, time, SPREADS[spread])
    return full, errors, (len(replicates) - 1) * (replicates.mean(axis=0) - full)


def arrays(
    rng: np.random.Generator, tables: np.ndarray, scatter: np.ndarray, tracks: np.ndarray, across: np.ndarray
) -> list[np.ndarray]:
    """TRIALS offset arrays: each side correlated by TRACKS over its tracks and by ACROSS over the bins."""
    white = rng.standard_normal((TRIALS, 2, SIDE, tables.shape[3]))
    sides = np.matmul(np.matmul(tracks, white), across.T)
    size = np.sqrt(tables[bs.OFFSETS, 0, 0, :, 1]) * scatter
    return list(sides.reshape(TRIALS, 2 * SIDE, -1) * size)


def summary(full: np.ndarray, errors: np.ndarray, bias: np.ndarray, truth: np.ndarray) -> dict[str, Any]:
    out = {}
    for k, name in enumerate(NAMES):
        deviation = float(full[:, k].std(ddof=1))
        away = np.abs(full[:, k] - truth[k])
        out[name] = {
            "true_log": rounded(truth[k]),
            "standard_deviation_of_the_log": rounded(deviation),
            "error_over_standard_deviation": rounded(math.sqrt(float((errors[:, k] ** 2).mean())) / deviation),
            "mean_error_over_standard_deviation": rounded(float(errors[:, k].mean()) / deviation),
            "bias": rounded(float(full[:, k].mean() - truth[k])),
            "mean_jackknife_bias": rounded(float(bias[:, k].mean())),
            "standard_deviation_of_the_jackknife_bias": rounded(float(bias[:, k].std(ddof=1))),
            "rate_beyond_two_errors_of_the_truth": rounded(float((away > bs.TIE * errors[:, k]).mean())),
        }
        corrected = errors[:, k] / out[name]["error_over_standard_deviation"]
        out[name]["rate_beyond_two_corrected_errors"] = rounded(float((away > bs.TIE * corrected).mean()))
    return out


def trials(
    tables: np.ndarray, time: np.ndarray, spread: str, inputs: list[np.ndarray]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Log ratios, jackknife errors and jackknife biases of the arrays, one row per array."""
    one = partial(trial, tables=tables, time=time, spread=spread)
    logs, errors, biases = zip(*parallel.ordered_map(one, inputs), strict=True)
    return np.array(logs), np.array(errors), np.array(biases)


def calibrate() -> dict[str, Any]:
    rng = np.random.default_rng(SEED)
    sequences = rng.standard_normal((SEQUENCES, 2 * SIDE))
    fields: dict[str, dict[str, Any]] = {}
    for name in bs.TESTED:
        tables, time = bs.load(name)
        field = shape(tables, time)
        model = fit_tracks(field["lags"], sequences)
        across = bin_root(time, field["adjacent"])
        inputs = arrays(rng, tables, field["scatter"], root(track_correlation(*model)), across)
        shown = synthetic_lags(tables, inputs, LAGS)
        fields[name] = {
            "measured_track_correlation": {str(n): rounded(v) for n, v in zip(LAGS, field["lags"], strict=True)},
            "synthetic_track_correlation": {str(n): rounded(v) for n, v in zip(LAGS, shown, strict=True)},
            "autoregression_root": {"decay": rounded(model[0]), "angle": rounded(model[1])},
            "adjacent_bin_correlation": rounded(field["adjacent"]),
            "ratios": {
                spread: summary(
                    *trials(tables, time, spread, inputs), true_logs(tables, time, field["scatter"], across, spread)
                )
                for spread in SPREADS
            },
        }
    return {"seed": SEED, "trials": TRIALS, "fields": fields}


def array_lags(x: np.ndarray, variance: np.ndarray, every: np.ndarray, lags: tuple[int, ...]) -> list[float]:
    row = so.score(x, variance, every)[0]
    return [lag_correlation(row, lag) for lag in lags]


def synthetic_lags(tables: np.ndarray, inputs: list[np.ndarray], lags: tuple[int, ...]) -> np.ndarray:
    """Mean correlation of the offset S/N at LAGS over the synthetic arrays."""
    variance, every = tables[bs.OFFSETS, 0, 0, :, 1], np.ones(tables.shape[3], bool)
    work = partial(array_lags, variance=variance, every=every, lags=lags)
    return np.array(parallel.ordered_map(work, inputs)).mean(axis=0)


def side_scatter(tables: np.ndarray) -> np.ndarray:
    """Scatter over formal error per track and bin, taken on the side of the track."""
    size = tables[bs.OFFSETS, 0, 0, :, 0] / np.sqrt(tables[bs.OFFSETS, 0, 0, :, 1])
    return np.repeat([so.spread(size[:SIDE]), so.spread(size[SIDE:])], SIDE, axis=0)


def held_factors(block: np.ndarray, tables: np.ndarray, time: np.ndarray) -> np.ndarray:
    """Log ratios without the tracks of BLOCK, on the factors that the full set gives."""
    tracks = np.setdiff1d(np.arange(1, 85), block)
    rows = {
        name: bs.statistics(table, keep, tracks, bs.sample_spread)
        for name, (table, keep) in bs.treated(tables, time).items()
    }
    return bs.log_ratios(rows)


def explore() -> dict[str, Any]:
    """Exploratory, after the verdicts: what the model leaves out, and where the jackknife bias comes from."""
    rng = np.random.default_rng(EXPLORE_SEED)
    sequences = rng.standard_normal((SEQUENCES, 2 * SIDE))
    lags = (1, 2, 4, 8, 10, 12)
    out: dict[str, Any] = {}
    chance = []
    for name in (*bs.TESTED, *HELD_OUT):
        tables, time = bs.load(name)
        offsets = tables[bs.OFFSETS, 0, 0]
        size = offsets[..., 0] / np.sqrt(offsets[..., 1])
        snr = so.score(offsets[..., 0], offsets[..., 1], np.ones(len(time), bool))[0]
        unit = np.clip(np.nan_to_num((size - np.nanmedian(size, axis=0)) / so.spread(size)), -5, 5)
        full = bs.log_ratios(bs.measured(tables, time, np.arange(1, 85), bs.sample_spread))
        fixed = np.array([held_factors(b, tables, time) for b in np.arange(1, 85).reshape(-1, bs.BLOCK)])
        row: dict[str, Any] = {
            "track_correlation": {str(lag): rounded(lag_correlation(snr, lag)) for lag in lags},
            "bin_track_correlation_lag_4": rounded(float(np.mean([lag_correlation(u, 4) for u in unit.T if u.any()]))),
            "scatter_of_the_second_side_over_the_first": rounded(
                bs.sample_spread(snr[SIDE:]) / bs.sample_spread(snr[:SIDE])
            ),
            "bias_with_the_factors_held": {
                n: rounded(v) for n, v in zip(NAMES, 6 * (fixed.mean(axis=0) - full), strict=True)
            },
        }
        out[name] = row
        field = shape(tables, time)
        model = fit_tracks(field["lags"], sequences)
        tracks, across = root(track_correlation(*model)), bin_root(time, field["adjacent"])
        inputs = arrays(rng, tables, field["scatter"], tracks, across)
        row["synthetic_track_correlation"] = {
            str(n): rounded(v) for n, v in zip(lags, synthetic_lags(tables, inputs, lags), strict=True)
        }
        sides = side_scatter(tables)
        own = arrays(rng, tables, sides, tracks, across)
        row["scatter_per_side"] = {
            spread: summary(*trials(tables, time, spread, own), true_logs(tables, time, sides, across, spread))
            for spread in SPREADS
        }
        # The mean of the bias over the three ratios of "scaled", in the field and in the arrays that match it.
        row["mean_bias_of_the_ratios_of_scaled"] = {}
        for spread in SPREADS:
            values, _ = bs.jackknife(tables, time, SPREADS[spread])
            whole = bs.log_ratios(bs.measured(tables, time, np.arange(1, 85), SPREADS[spread]))
            seen = float((6 * (values.mean(axis=0) - whole))[:3].mean())
            drawn = trials(tables, time, spread, inputs)[2][:, :3].mean(axis=1)
            rate = float((drawn >= seen).mean()) if seen >= 0 else float((drawn <= seen).mean())
            row["mean_bias_of_the_ratios_of_scaled"][spread] = {
                "field": rounded(seen),
                "synthetic_mean": rounded(float(drawn.mean())),
                "synthetic_standard_deviation": rounded(float(drawn.std(ddof=1))),
                "synthetic_rate_as_far_on_that_side": rounded(rate),
            }
            if spread == "median_distance" and name in bs.TESTED:
                chance.append(rate)
    return {
        "evidence": "exploratory, made after the verdicts",
        "seed": EXPLORE_SEED,
        "fields": out,
        "joint_rate_of_the_three_scored_fields": float(f"{math.prod(chance):.2g}"),
    }


def with_every_shift(
    tables: np.ndarray, time: np.ndarray, tracks: np.ndarray, spread: str, step: int = 1
) -> np.ndarray:
    """Log contrast ratios of RATIOS with the median contrast over every nonzero shift as the control.

    The self-test takes one shift in STEP.
    """
    rows = bs.measured(tables, time, tracks, SPREADS[spread])
    factors = [(group, np.nan_to_num(f, nan=1.0)) for group, f in bs.side_factors(tables)]
    every = np.ones(len(time), bool)
    moved = [
        bs.statistics(bs.apply(tables, factors, k), every, tracks, SPREADS[spread])["contrast"]
        for k in range(1, len(time), step)
    ]
    rows["shifted"] = rows["shifted"] | {"contrast": float(np.median(moved))}
    return bs.log_ratios(rows)


def without(block: np.ndarray, tables: np.ndarray, time: np.ndarray, spread: str, step: int = 1) -> np.ndarray:
    fewer = tables.copy()
    fewer[block] = np.nan
    return with_every_shift(fewer, time, np.setdiff1d(np.arange(1, 85), block), spread, step)


def tail(snr: np.ndarray) -> dict[str, float]:
    centered = snr - snr.mean()
    distance = np.abs(snr - np.median(snr))
    return {
        "kurtosis": float((centered**4).mean() / (centered**2).mean() ** 2),
        "percentile_95_over_scatter": float(np.percentile(distance, 95) / so.spread(snr)),
        "standard_deviation": bs.sample_spread(snr),
    }


def heldout_verdict(tails: dict[str, dict[str, float]], calls: dict[str, str], bias: dict[str, float]) -> str:
    """The rule of PREDICTIONS-offset-tails.md: a number in the wrong order or a lost contrast fails the field."""
    lower = [tails["scaled"][k] < tails["none"][k] for k in ("kurtosis", "percentile_95_over_scatter")]
    needed = [calls["scaled/drop"], calls["scaled/shifted"]]
    if not all(lower) or "loses" in needed or not bias["standard_deviation"] < bias["median_distance"]:
        return "fails"
    return "holds" if needed == ["wins", "wins"] else "undecided"


def scored(tables: np.ndarray, time: np.ndarray, step: int = 1) -> dict[str, Any]:
    tails = {
        name: tail(so.score(table[bs.OFFSETS, :, 0], table[bs.OFFSETS, :, 1], keep)[0])
        for name, (table, keep) in bs.treated(tables, time).items()
    }
    ratios: dict[str, Any] = {}
    calls: dict[str, dict[str, str]] = {}
    mean_bias = {}
    blocks = list(np.arange(1, 85).reshape(-1, bs.BLOCK))
    for spread in SPREADS:
        full = with_every_shift(tables, time, np.arange(1, 85), spread, step)
        one = partial(without, tables=tables, time=time, spread=spread, step=step)
        values = np.array(parallel.ordered_map(one, blocks, min_items=2))
        count = len(blocks)
        errors = np.sqrt((count - 1) / count * ((values - values.mean(axis=0)) ** 2).sum(axis=0))
        bias = (count - 1) * (values.mean(axis=0) - full)
        calls[spread] = {name: bs.against(float(full[k]), float(errors[k])) for k, name in enumerate(NAMES)}
        mean_bias[spread] = float(np.abs(bias[:3]).mean())
        ratios[spread] = {
            name: {
                "log": rounded(full[k]),
                "standard_error": rounded(errors[k]),
                "jackknife_bias": rounded(bias[k]),
                "call": calls[spread][name],
            }
            for k, name in enumerate(NAMES)
        }
    return {
        "bins": len(time),
        "segments": bin_order.segments(time),
        "offset_tracks": {name: {k: rounded(v) for k, v in row.items()} for name, row in tails.items()},
        "ratios": ratios,
        "mean_size_of_the_jackknife_bias": {k: rounded(v) for k, v in mean_bias.items()},
        "verdict": heldout_verdict(tails, calls["standard_deviation"], mean_bias),
    }


def self_test() -> None:
    # A white sequence and a damped wave: the kernel solves its own recursion and is positive definite.
    wave = track_correlation(0.8, 0.9)
    require(abs(wave[3] - 2 * 0.8 * math.cos(0.9) * wave[2] + 0.64 * wave[1]) < 1e-12, "the recursion fails")
    lower = root(wave)
    require(bool(np.allclose((lower @ lower.T)[0], wave, atol=1e-12)), "the factor is not that of the kernel")
    tables, time = bs.synthetic((20, 60))
    across = bin_root(time, 0.7)
    covariance = across @ across.T
    gap = bin_order.segments(time)[1][0]
    require(covariance[gap - 1, gap] == 0 and abs(covariance[gap, gap + 1] - 0.7) < 1e-12, "the gap is bridged")

    # The limits against 200 draws of the 84 tracks, whose formal variances differ by a factor of up to nine.
    scatter = np.ones(len(time))
    scatter[20:30] = scatter[60:70] = 12.0
    uneven = np.linspace(1, 3, 84)[:, None] * np.linspace(3, 1, len(time)) ** np.linspace(0, 1, 84)[:, None]
    tables[bs.OFFSETS, 0, 0, :, 1] = uneven**2
    white = bs.noise(200 * 84, len(time)).reshape(200, 84, -1)
    rows = white @ across.T * scatter * uneven
    raised, plain = np.maximum(1.0, scatter) ** 2, np.ones(len(time))
    every = np.ones(len(time), bool)
    cases = {"none": (plain, every), "drop": (plain, bs.after_gaps(time)), "scaled": (raised, every)}
    cases["shifted"] = (np.roll(raised, len(time) // 2), every)
    for spread in SPREADS:
        seen = {}
        for name, (factor, keep) in cases.items():
            variance = uneven**2 * factor
            deep = float(np.median(np.sqrt((keep / variance).sum(axis=1))))
            snr = so.score(rows.reshape(-1, len(time)), np.tile(variance, (200, 1)), keep)[0]
            seen[name] = deep / float(SPREADS[spread](snr))
        direct = np.array([math.log(seen[a] / seen[b]) for a, b in bs.RATIOS])
        truth = true_logs(tables, time, scatter, across, spread)
        require(bool(np.abs(direct - truth).max() < 0.05), f"{spread}: limits {truth} differ from long draws {direct}")

    # A summary flags an estimate that is off by a constant.
    rng = np.random.default_rng(SEED)
    full = np.repeat(rng.standard_normal((400, 1)), len(NAMES), axis=1)
    row = summary(full + 1, np.ones_like(full), np.zeros_like(full), np.zeros(len(NAMES)))[NAMES[0]]
    require(abs(row["bias"] - 1) < 0.2 and row["rate_beyond_two_errors_of_the_truth"] > 0.1, "a bias passes unseen")

    # Loud windows make "scaled" win; an array without them gives it nothing to win.
    loud = scored(*bs.synthetic((20, 60)), step=12)
    require(loud["ratios"]["standard_deviation"]["scaled/none"]["call"] == "wins", "loud windows go unseen")
    require(loud["ratios"]["standard_deviation"]["scaled/shifted"]["call"] == "wins", "the control keeps the gain")
    # The control of the held-out rule is the median over every shift, not the registered half turn.
    tables, time = bs.synthetic((20, 60))
    factors = [(group, np.nan_to_num(f, nan=1.0)) for group, f in bs.side_factors(tables)]
    row = [bs.shifted_row(k, tables, factors, bs.sample_spread)["contrast"] for k in range(1, len(time))]
    rows_of = bs.measured(tables, time, np.arange(1, 85), bs.sample_spread)
    expected = math.log(rows_of["scaled"]["contrast"] / float(np.median(row)))
    got = with_every_shift(tables, time, np.arange(1, 85), "standard_deviation")[2]
    require(abs(got - expected) < 0.01, "the control is not the median over the shifts")
    quiet = scored(*bs.synthetic(()), step=12)
    require(quiet["verdict"] != "holds", "an array without loud bins passes")
    good = {"none": {"kurtosis": 5.0, "percentile_95_over_scatter": 2.2}}
    good["scaled"] = {"kurtosis": 2.7, "percentile_95_over_scatter": 1.9}
    wins, sizes = {"scaled/drop": "wins", "scaled/shifted": "wins"}, {"standard_deviation": 0.1, "median_distance": 0.3}
    require(heldout_verdict(good, wins, sizes) == "holds", "a full set of wins does not hold")
    require(heldout_verdict(good, wins | {"scaled/drop": "tie"}, sizes) == "undecided", "a tie decides")
    require(heldout_verdict(good, wins | {"scaled/drop": "loses"}, sizes) == "fails", "a loss passes")
    require(heldout_verdict(good, wins, {k: 0.2 for k in sizes}) == "fails", "an equal bias passes")
    require(heldout_verdict(good, wins, sizes | {"standard_deviation": math.nan}) == "fails", "a missing bias passes")
    require(heldout_verdict({k: good["none"] for k in good}, wins, sizes) == "fails", "unchanged tails pass")
    print("self-test passed")


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    usage = not args or (len(args) == 2 and args[0] in ("--out", "--check"))
    if command == "--self-test" and not args:
        self_test()
    elif command == "calibrate" and usage:
        ff.emit(calibrate(), args)
    elif command == "explore" and usage:
        ff.emit(explore(), args)
    elif command == "heldout" and args and args[0] in HELD_OUT and len(args) in (1, 3):
        require(len(args) == 1 or args[1] in ("--out", "--check"), "heldout NAME [--out JSON | --check JSON]")
        ff.emit({"array": args[0], **scored(*bs.load(args[0]))}, args[1:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
