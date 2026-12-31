"""How well does the block jackknife measure the error of an offset scatter ratio on tracks correlated as measured?

bin_error_scaling.py compares treatments by the log ratio of two contrasts and takes its error from a jackknife over
seven blocks of twelve offset tracks. This script draws synthetic arrays that keep, for each of the three scored fields,
its formal variances, its missing bins and the scatter of every bin over the offset tracks, and that correlate tracks
and bins as measured. Under this model the log ratio of an infinite number of tracks is known, so the error, the bias
and the rate beyond two errors each have a value to be read against.

  calibrate [--out JSON | --check JSON]        the synthetic arrays, for both scatters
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


def true_logs(tables: np.ndarray, time: np.ndarray, scatter: np.ndarray, across: np.ndarray) -> np.ndarray:
    """Log contrast ratios of an endless number of tracks: each bin's error raised to its own true scatter.

    The scatter of a weighted sum of normal bins follows from their covariance, and the median over the offset tracks
    of depth over scatter stands for the ratio of the two, since the formal variances differ little between tracks.
    """
    plain = tables[bs.OFFSETS, 0, 0, :, 1]
    raised = np.maximum(1.0, scatter) ** 2
    every, half = np.ones(len(time), bool), len(time) // 2
    kept = {"none": every, "drop": bs.after_gaps(time), "scaled": every, "shifted": every}
    factor = {"none": np.ones_like(raised), "drop": np.ones_like(raised), "scaled": raised}
    factor["shifted"] = np.roll(raised, half)
    contrast = {}
    for name, keep in kept.items():
        weight = np.where(np.isfinite(plain) & keep, 1 / (plain * factor[name]), 0.0)
        loads = (np.nan_to_num(np.sqrt(plain)) * weight * scatter) @ across
        contrast[name] = float(np.median(weight.sum(axis=1) / np.sqrt((loads**2).sum(axis=1))))
    return np.array([math.log(contrast[a] / contrast[b]) for a, b in bs.RATIOS])


def trial(draws: np.ndarray, tables: np.ndarray, time: np.ndarray, spread: str) -> tuple[np.ndarray, ...]:
    """Log ratios, jackknife errors and jackknife bias of one synthetic array."""
    fake = tables.copy()
    fake[bs.OFFSETS, 0, 0, :, 0] = draws
    full = bs.log_ratios(bs.measured(fake, time, np.arange(1, 85), SPREADS[spread]))
    replicates, errors = bs.jackknife(fake, time, SPREADS[spread])
    return full, errors, (len(replicates) - 1) * (replicates.mean(axis=0) - full)


def arrays(
    rng: np.random.Generator, tables: np.ndarray, field: dict[str, Any], tracks: np.ndarray, across: np.ndarray
) -> list[np.ndarray]:
    size = np.sqrt(tables[bs.OFFSETS, 0, 0, :, 1]) * field["scatter"]
    out = []
    for _ in range(TRIALS):
        white = rng.standard_normal((2, SIDE, tables.shape[3]))
        out.append(np.concatenate([tracks @ side @ across.T for side in white]) * size)
    return out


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
    return out


def calibrate() -> dict[str, Any]:
    rng = np.random.default_rng(SEED)
    sequences = rng.standard_normal((SEQUENCES, 2 * SIDE))
    fields: dict[str, dict[str, Any]] = {}
    for name in bs.TESTED:
        tables, time = bs.load(name)
        field = shape(tables, time)
        model = fit_tracks(field["lags"], sequences)
        across = bin_root(time, field["adjacent"])
        inputs = arrays(rng, tables, field, root(track_correlation(*model)), across)
        truth = true_logs(tables, time, field["scatter"], across)
        variance = tables[bs.OFFSETS, 0, 0, :, 1]
        every = np.ones(len(time), bool)
        shown = np.array([[lag_correlation(so.score(x, variance, every)[0], lag) for lag in LAGS] for x in inputs])
        fields[name] = {
            "measured_track_correlation": {str(n): rounded(v) for n, v in zip(LAGS, field["lags"], strict=True)},
            "synthetic_track_correlation": {str(n): rounded(v) for n, v in zip(LAGS, shown.mean(axis=0), strict=True)},
            "autoregression_root": {"decay": rounded(model[0]), "angle": rounded(model[1])},
            "adjacent_bin_correlation": rounded(field["adjacent"]),
            "ratios": {},
        }
        for spread in SPREADS:
            one = partial(trial, tables=tables, time=time, spread=spread)
            full, errors, bias = (np.array(x) for x in zip(*parallel.ordered_map(one, inputs), strict=True))
            fields[name]["ratios"][spread] = summary(full, errors, bias, truth)
    return {"seed": SEED, "trials": TRIALS, "fields": fields}


def with_every_shift(tables: np.ndarray, time: np.ndarray, tracks: np.ndarray, spread: str) -> np.ndarray:
    """Log contrast ratios of RATIOS with the median contrast over every nonzero shift as the control."""
    rows = bs.measured(tables, time, tracks, SPREADS[spread])
    factors = [(group, np.nan_to_num(f, nan=1.0)) for group, f in bs.side_factors(tables)]
    every = np.ones(len(time), bool)
    moved = [
        bs.statistics(bs.apply(tables, factors, k), every, tracks, SPREADS[spread])["contrast"]
        for k in range(1, len(time))
    ]
    rows["shifted"] = rows["shifted"] | {"contrast": float(np.median(moved))}
    return bs.log_ratios(rows)


def without(block: np.ndarray, tables: np.ndarray, time: np.ndarray, spread: str) -> np.ndarray:
    fewer = tables.copy()
    fewer[block] = np.nan
    return with_every_shift(fewer, time, np.setdiff1d(np.arange(1, 85), block), spread)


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
    if not all(lower) or "loses" in needed or bias["standard_deviation"] >= bias["median_distance"]:
        return "fails"
    return "holds" if needed == ["wins", "wins"] else "undecided"


def scored(tables: np.ndarray, time: np.ndarray) -> dict[str, Any]:
    tails = {
        name: tail(so.score(table[bs.OFFSETS, :, 0], table[bs.OFFSETS, :, 1], keep)[0])
        for name, (table, keep) in bs.treated(tables, time).items()
    }
    ratios: dict[str, Any] = {}
    calls: dict[str, dict[str, str]] = {}
    mean_bias = {}
    blocks = list(np.arange(1, 85).reshape(-1, bs.BLOCK))
    for spread in SPREADS:
        full = with_every_shift(tables, time, np.arange(1, 85), spread)
        one = partial(without, tables=tables, time=time, spread=spread)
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

    # The endless-track ratio against a long run of independent tracks with the factors held at their true values.
    scatter = np.ones(len(time))
    scatter[20:30] = scatter[60:70] = 12.0
    truth = true_logs(tables, time, scatter, across)
    rows = bs.noise(4000, len(time)) @ across.T * scatter
    raised = np.maximum(1.0, scatter) ** 2
    seen = {}
    for name, factor, keep in (
        ("none", np.ones_like(raised), np.ones(len(time), bool)),
        ("drop", np.ones_like(raised), bs.after_gaps(time)),
        ("scaled", raised, np.ones(len(time), bool)),
        ("shifted", np.roll(raised, len(time) // 2), np.ones(len(time), bool)),
    ):
        snr = so.score(rows, np.broadcast_to(factor, rows.shape), keep)[0]
        seen[name] = math.sqrt(float((keep / factor).sum())) / float(np.std(snr))
    direct = np.array([math.log(seen[a] / seen[b]) for a, b in bs.RATIOS])
    require(bool(np.abs(direct - truth).max() < 0.08), f"the true ratios {truth} differ from a long run {direct}")

    # A summary flags an estimate that is off by a constant.
    rng = np.random.default_rng(SEED)
    full = np.repeat(rng.standard_normal((400, 1)), len(NAMES), axis=1)
    row = summary(full + 1, np.ones_like(full), np.zeros_like(full), np.zeros(len(NAMES)))[NAMES[0]]
    require(abs(row["bias"] - 1) < 0.2 and row["rate_beyond_two_errors_of_the_truth"] > 0.1, "a bias passes unseen")

    # Loud windows make "scaled" win; an array without them gives it nothing to win.
    loud = scored(*bs.synthetic((20, 60)))
    require(loud["ratios"]["standard_deviation"]["scaled/none"]["call"] == "wins", "loud windows go unseen")
    quiet = scored(*bs.synthetic(()))
    require(quiet["verdict"] != "holds", "an array without loud bins passes")
    good = {"none": {"kurtosis": 5.0, "percentile_95_over_scatter": 2.2}}
    good["scaled"] = {"kurtosis": 2.7, "percentile_95_over_scatter": 1.9}
    wins, sizes = {"scaled/drop": "wins", "scaled/shifted": "wins"}, {"standard_deviation": 0.1, "median_distance": 0.3}
    require(heldout_verdict(good, wins, sizes) == "holds", "a full set of wins does not hold")
    require(heldout_verdict(good, wins | {"scaled/drop": "tie"}, sizes) == "undecided", "a tie decides")
    require(heldout_verdict(good, wins | {"scaled/drop": "loses"}, sizes) == "fails", "a loss passes")
    require(heldout_verdict(good, wins, {k: 0.2 for k in sizes}) == "fails", "an equal bias passes")
    require(heldout_verdict({k: good["none"] for k in good}, wins, sizes) == "fails", "unchanged tails pass")
    print("self-test passed")


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    usage = not args or (len(args) == 2 and args[0] in ("--out", "--check"))
    if command == "--self-test" and not args:
        self_test()
    elif command == "calibrate" and usage:
        ff.emit(calibrate(), args)
    elif command == "heldout" and args and args[0] in HELD_OUT and len(args) in (1, 3):
        require(len(args) == 1 or args[1] in ("--out", "--check"), "heldout NAME [--out JSON | --check JSON]")
        ff.emit({"array": args[0], **scored(*bs.load(args[0]))}, args[1:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
