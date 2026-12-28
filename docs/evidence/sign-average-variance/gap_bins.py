"""Offset median of the retained TESS score arrays with the ten bins after each orbit gap left out. Exploratory."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sign_average import BINS  # noqa: E402

RUNS = ("tno2-19-gls", "tno2-59-gls", "tno2-59-gls-gap", "tno2-73-gls", "ed138-39-gls", "ed138-66-gls")
GAP_DAYS, WIDTH = 0.5, 10


def score(amplitude, weight, keep):
    """Median and scaled median deviation of the inverse-variance S/N over the 84 offset tracks."""
    total = (weight * keep).sum(1)
    offset = ((amplitude * weight * keep).sum(1) / np.sqrt(total))[1:85]
    middle = np.median(offset)
    return float(middle), float(1.4826 * np.median(np.abs(offset - middle)))


def without(count, starts):
    keep = np.ones(count, bool)
    for start in starts:
        keep[start : start + WIDTH] = False
    return keep


def row(name):
    with np.load(BINS / f"{name}.npz") as data:
        amplitude, variance, time = data["amplitudes"], data["variances"], data["time"]
    good = np.isfinite(amplitude) & np.isfinite(variance) & (variance > 0)
    weight = np.where(good, 1 / np.where(good, variance, 1), 0)
    amplitude, count = np.where(good, amplitude, 0), len(time)
    after = [int(k) + 1 for k in np.flatnonzero(np.diff(time) > GAP_DAYS)]
    clear = [k for k in range(count - WIDTH + 1) if all(k + WIDTH <= g or k >= g + WIDTH for g in after)]
    control = [score(amplitude, weight, without(count, [k]))[0] for k in clear]
    full, cut = score(amplitude, weight, without(count, [])), score(amplitude, weight, without(count, after))
    return {
        "bins": count,
        "first_bin_after_gap": after,
        "all_bins": {"median": round(full[0], 2), "scale": round(full[1], 2)},
        "without_bins_after_gaps": {"median": round(cut[0], 2), "scale": round(cut[1], 2)},
        "median_without_ten_other_bins": [round(min(control), 2), round(max(control), 2)],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps({name: row(name) for name in RUNS}, indent=1) + "\n"
    path = HERE / "gap-bins.json"
    if args.check:
        if path.read_text() != text:
            sys.exit("gap-bins.json differs from the replay")
        print("gap-bins.json reproduced")
    else:
        path.write_text(text)
        print(text)


if __name__ == "__main__":
    main()
