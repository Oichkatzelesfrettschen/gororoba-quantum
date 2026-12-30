"""Does scaling each bin's error by the offset tracks stay the best treatment outside the CCD that chose it?

The predictions are those of PREDICTIONS-bin-error-scaling.md. Every number comes from the retained per-bin amplitudes
and variances of gls-bins; scaling, scores and spread are those of strap_or_scatter.py, and the segments those of
bin_order.py. A bin that no offset track holds is dropped, and a track sums the bins it holds. No random draw enters.

A source of constant flux F adds F to the amplitude of every bin and leaves the variances, so it adds
F sum(1/var) / sqrt(sum 1/var) = F sqrt(sum 1/var) to the S/N of a track. Over the offset scatter of the S/N this is
the contrast C = F sqrt(sum 1/var) / scatter, and a ratio of C between two treatments holds neither F nor a planted
source. The depth of a field is the median of sqrt(sum 1/var) over its 84 offset tracks.

  field NAME [--out JSON | --check JSON]    one gls-gap array: the four treatments, their contrast ratios, the
                                            jackknife over blocks of offset tracks and the verdict
  overall DIR [--out JSON | --check JSON]   the verdict over the three test fields from their records in DIR
  calibrate [--out JSON | --check JSON]     the F sqrt(sum 1/var) identity against the planted source of
                                            strap-or-scatter/remedies-04.npz
  rescore [--out JSON | --check JSON]       exploratory: forward and reverse track of every gls-gap array
  --self-test
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bin_order  # noqa: E402
import post_gap_fresh_fields as ff  # noqa: E402
import strap_or_scatter as so  # noqa: E402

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


def treated(tables: np.ndarray, time: np.ndarray) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Per treatment, the (track, bin, 2) table and the bins it keeps.

    "shifted" is the control: the ratios of "scaled" moved by half the held bins of the sector, circularly.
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
        "shifted": (apply(tables, factors, len(time) // 2), every),
    }


def depth(table: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """sqrt(sum 1/var) of each track over the kept bins that have a fit."""
    held = np.isfinite(table[..., 0]) & np.isfinite(table[..., 1]) & keep
    return np.asarray(np.sqrt(np.where(held, 1 / np.where(held, table[..., 1], 1.0), 0.0).sum(axis=-1)))


def statistics(table: np.ndarray, keep: np.ndarray, tracks: np.ndarray) -> dict[str, float]:
    """Offset median, offset scatter, depth and contrast over the given offset tracks."""
    snr = so.score(table[tracks, :, 0], table[tracks, :, 1], keep)[0]
    scatter, deep = float(so.spread(snr)), float(np.median(depth(table[tracks], keep)))
    require(scatter > 0 and deep > 0, "the offset tracks have no spread or no weight")
    return {
        "offset_median": float(np.median(snr)),
        "offset_scatter": scatter,
        "depth": deep,
        "contrast": deep / scatter,
    }


def measured(tables: np.ndarray, time: np.ndarray, tracks: np.ndarray) -> dict[str, dict[str, float]]:
    return {name: statistics(table, keep, tracks) for name, (table, keep) in treated(tables, time).items()}


def log_ratios(rows: dict[str, dict[str, float]]) -> np.ndarray:
    return np.array([np.log(rows[a]["contrast"] / rows[b]["contrast"]) for a, b in RATIOS])


def jackknife(tables: np.ndarray, time: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Log contrast ratios with each block of BLOCK adjacent offset tracks left out, and their standard errors.

    The block leaves the whole computation: the ratios of its side are recomputed without it. The fourth block holds
    the six tracks on each side of the forward track.
    """
    offsets = np.arange(1, 85)
    blocks = offsets.reshape(-1, BLOCK)
    replicates = []
    for block in blocks:
        fewer = tables.copy()
        fewer[block] = np.nan
        replicates.append(log_ratios(measured(fewer, time, np.setdiff1d(offsets, block))))
    values = np.array(replicates)
    count = len(blocks)
    return values, np.sqrt((count - 1) / count * ((values - values.mean(axis=0)) ** 2).sum(axis=0))


def against(log_ratio: float, error: float) -> str:
    if log_ratio > TIE * error:
        return "wins"
    return "loses" if log_ratio < -TIE * error else "tie"


def field_verdict(logs: dict[str, float], errors: dict[str, float]) -> str:
    """Read "loses" when another treatment beats scaling and "best" when scaling beats no remedy and the control
    with no treatment above it in contrast; "tie" otherwise."""
    call = {name: against(logs[name], errors[name]) for name in logs}
    if "loses" in (call["scaled/none"], call["scaled/drop"]):
        return "loses"
    if call["scaled/none"] == call["scaled/shifted"] == "wins" and logs["scaled/drop"] >= 0:
        return "best"
    return "tie"


def overall_verdict(fields: dict[str, str]) -> str:
    require(len(fields) == len(TESTED), "a test field has no verdict")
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
            "planted_over_identity": rounded(
                float(np.median((after - before) / (so.FLUX * depth(table[offsets], keep))))
            ),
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
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
