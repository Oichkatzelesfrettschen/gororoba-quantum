"""The spread of each frame of a prepared core and the time correlation of its scores. Exploratory: no record
precedes it.

Usage: python frame_spread.py run BINNED OUT RESULT --camera=N --ccd=N --cores=I,J[;I,J...]
       python frame_spread.py table TABLES [--check]

run prepares each named core of the forward pass as the search does (on the card) and appends one JSON line a core
to RESULT: for each bin its time, the spread s_t = 1.4826 MAD of z = F / sqrt(W) over the frame, by which
score_images divides the bin before the clip, the share of the frame's pixels that the clip at CLIP bounds (0.179
for a normal frame), and the standard deviation over the frame of the clipped score in units of its weight (which
the division pins near sqrt(kappa) = 0.843 for any frame near normal); and the lag product of that score at a
pixel between bins 1, 2, 4 and 8 apart, sum(a b) / sum(a a) without centering, over every fourth pixel of the
core.

table reads TABLES/frame-spread.jsonl and writes TABLES/frame-spread.tsv, one row a core and segment of the sector
(the thirds of each orbit, as the forced reads cut them), and TABLES/frame-spread-cores.tsv, one row a core: the
bins whose spread exceeds HOT medians, the correlations, and three ratios for a source of constant flux in white
noise of the spread s_t, each against the present score, which sums psi(z / s_t) sqrt(W) with equal weights and so
has signal sum(1 / s_t) over noise sqrt(N): weights of 1 / s_t (the inverse variance), the present weights without
the hot bins, and the present weights without segment THIRD.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
HOT = 1.5
# The Huber bound of score_images.
CLIP = 1.345
THIRD = 3
LAGS = (1, 2, 4, 8)
COLUMNS = (
    "camera",
    "ccd",
    "core",
    "segment",
    "bins",
    "with_spread",
    "first_time",
    "last_time",
    "median_spread",
    "largest_spread",
    "mean_inverse_spread",
    "mean_score_sd",
    "mean_clipped_share",
)
CORE_COLUMNS = (
    "camera",
    "ccd",
    "core",
    "bins_with_spread",
    "median_spread",
    "hot_bins",
    "first_hot_time",
    "last_hot_time",
    "hot_in_third",
    "inverse_variance_weights",
    "without_hot_bins",
    "without_third",
    *(f"correlation_lag_{lag}" for lag in LAGS),
)


def thirds(count: int, split: int) -> list[list[int]]:
    """The bins of the six segments: each orbit cut in three by count, the longer parts first."""
    parts: list[list[int]] = []
    for start, stop in ((0, split), (split, count)):
        size, extra = divmod(stop - start, 3)
        for k in range(3):
            length = size + (1 if k < extra else 0)
            parts.append(list(range(start, start + length)))
            start += length
    return parts


def ratios(spread: dict[int, float], third: list[int]) -> tuple[list[int], float, float, float]:
    """The hot bins, and the snr of a constant source against the present score under inverse-variance weights,
    without the hot bins and without the bins of one segment."""
    median = statistics.median(spread.values())
    hot = sorted(t for t, s in spread.items() if s > HOT * median)

    def present(bins: list[int]) -> float:
        return sum(1.0 / spread[t] for t in bins) / math.sqrt(len(bins))

    every = sorted(spread)
    now = present(every)
    best = math.sqrt(sum(s**-2 for s in spread.values()))
    cool = present([t for t in every if t not in set(hot)])
    rest = present([t for t in every if t not in set(third)])
    return hot, best / now, cool / now, rest / now


def rows_of(record: dict[str, Any]) -> tuple[list[tuple[str, ...]], tuple[str, ...]]:
    times, split = record["times"], int(record["split"])
    spread = {t: s for t, s in enumerate(record["frame_spread"]) if s is not None and s > 0.0}
    sd, clipped = record["score_sd"], record["clipped_share"]
    head = (str(record["camera"]), str(record["ccd"]), record["core"])
    parts = thirds(len(times), split)
    lines: list[tuple[str, ...]] = []
    for k, part in enumerate(parts, 1):
        held = [t for t in part if t in spread]
        if not held:
            raise SystemExit(f"core {record['core']}: segment {k} has no bin with a spread")
        values = [spread[t] for t in held]
        cells = (
            str(len(part)),
            str(len(held)),
            f"{times[part[0]]:.2f}",
            f"{times[part[-1]]:.2f}",
            f"{statistics.median(values):.3f}",
            f"{max(values):.2f}",
            f"{statistics.fmean(1.0 / v for v in values):.3f}",
            f"{statistics.fmean(sd[t] for t in held):.3f}",
            f"{statistics.fmean(clipped[t] for t in held):.3f}",
        )
        lines.append((*head, str(k), *cells))
    hot, best, cool, rest = ratios(spread, parts[THIRD - 1])
    lags = record["lag_correlation"]
    core = (
        str(len(spread)),
        f"{statistics.median(spread.values()):.3f}",
        str(len(hot)),
        f"{times[hot[0]]:.2f}" if hot else "nan",
        f"{times[hot[-1]]:.2f}" if hot else "nan",
        str(sum(t in set(parts[THIRD - 1]) for t in hot)),
        f"{best:.4f}",
        f"{cool:.4f}",
        f"{rest:.4f}",
        *(f"{float(lags[str(lag)]):+.3f}" for lag in LAGS),
    )
    return lines, (*head, *core)


def tables(folder: Path) -> dict[str, str]:
    records = [json.loads(line) for line in (folder / "frame-spread.jsonl").read_text().splitlines()]
    keys = [(r["camera"], r["ccd"], r["core"]) for r in records]
    if len(set(keys)) != len(keys):
        raise SystemExit("a core is held twice")
    lines, cores = ["\t".join(COLUMNS)], ["\t".join(CORE_COLUMNS)]
    for record in sorted(records, key=lambda r: (str(r["camera"]), str(r["ccd"]), r["core"])):
        found, core = rows_of(record)
        lines += ["\t".join(cells) for cells in found]
        cores.append("\t".join(core))
    return {"frame-spread.tsv": "\n".join(lines) + "\n", "frame-spread-cores.tsv": "\n".join(cores) + "\n"}


def measure(prep: Any) -> dict[str, Any]:
    """The cells of one prepared core."""
    import warnings

    import numpy as np

    held = prep.w > 0
    root = np.sqrt(np.where(held, prep.w, 1.0))
    z = np.where(held, prep.f / root, np.nan)
    with warnings.catch_warnings():
        # A bin without weight is an all-NaN frame, whose spread is recorded as none.
        warnings.simplefilter("ignore", RuntimeWarning)
        middle = np.nanmedian(z, axis=(1, 2))
        spread = 1.4826 * np.nanmedian(np.abs(z - middle[:, None, None]), axis=(1, 2))
        score = np.where(held, prep.u / root, np.nan)
        sd = np.nanstd(score, axis=(1, 2))
        over = np.where(held, np.abs(z / spread[:, None, None]) > CLIP, np.nan)
        clipped = np.nanmean(over, axis=(1, 2))
    y0, y1, x0, x1 = prep.window
    pixels = score[:, y0:y1:4, x0:x1:4].reshape(len(score), -1)
    lags = {}
    for lag in LAGS:
        a, b = pixels[:-lag], pixels[lag:]
        both = np.isfinite(a) & np.isfinite(b)
        lags[str(lag)] = float(np.sum(np.where(both, a * b, 0.0)) / np.sum(np.where(both, a * a, 0.0)))
    return {
        "split": int(prep.split),
        "times": [float(t) for t in prep.times],
        "frame_spread": [float(s) if math.isfinite(s) else None for s in spread],
        "score_sd": [float(s) if math.isfinite(s) else None for s in sd],
        "clipped_share": [float(s) if math.isfinite(s) else None for s in clipped],
        "lag_correlation": lags,
    }


def run(args: list[str]) -> None:
    options = dict(a[2:].split("=", 1) for a in args if a.startswith("--"))
    binned, out, result = (Path(a) for a in args if not a.startswith("--"))
    if set(options) != {"camera", "ccd", "cores"}:
        raise SystemExit(__doc__)
    sys.path.insert(0, str(HERE.parent))
    import blind_search_ccd as engine

    engine.set_camera(options["camera"])
    engine.set_ccd(options["ccd"])
    for core in options["cores"].split(";"):
        i, j = map(int, core.split(","))
        prep = engine.prepare_core(binned, out, "forward", i, j, detector="stage3", variant="V4")
        cells = {"camera": options["camera"], "ccd": options["ccd"], "core": f"{i},{j}", **measure(prep)}
        with result.open("a") as handle:
            handle.write(json.dumps(cells) + "\n")
        print(options["camera"], options["ccd"], core, flush=True)


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["run"] and len([a for a in args[1:] if not a.startswith("--")]) == 3:
        run(args[1:])
    elif args[:1] == ["table"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        folder = Path(args[1])
        for name, text in tables(folder).items():
            if len(args) == 2:
                (folder / name).write_text(text)
            elif (folder / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
