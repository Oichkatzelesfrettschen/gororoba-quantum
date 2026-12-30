"""How well 128 tracks fix the half to whole ratio: three scales, leave-one-core-out errors, the paired spread test.

Exploratory; the registered score is `half_pixel_forced.py score`. Usage: diagnose_scale.py TABLES
"""

import csv
import sys
from pathlib import Path

import numpy as np


def load(folder):
    """Core names and, per variant, clean and injected scores in one track order."""
    rows = []
    for path in sorted(Path(folder).glob("forced-*.tsv")):
        with path.open() as handle:
            rows += list(csv.DictReader(handle, delimiter="\t"))
    by = {(r["variant"], r["core"], int(r["track"])): (float(r["clean"]), float(r["injected"])) for r in rows}
    keys = sorted({k[1:] for k in by})
    return np.array([k[0] for k in keys]), *(np.array([by[v, *k] for k in keys]) for v in ("whole", "half"))


def mad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def quartile(x):
    return (np.percentile(x, 75) - np.percentile(x, 25)) / 1.349


def ratio(whole, half, scale):
    """Median significance of the injected tracks, half over whole."""
    z = [np.median((a[:, 1] - np.median(a[:, 0])) / scale(a[:, 0])) for a in (whole, half)]
    return z[1] / z[0]


def main():
    core, whole, half = load(sys.argv[1])
    names = sorted(set(core))
    for label, scale in (("MAD (registered)", mad), ("standard deviation", np.std), ("quartile range", quartile)):
        left = np.array([ratio(whole[core != c], half[core != c], scale) for c in names])
        error = np.sqrt((len(left) - 1) / len(left) * ((left - left.mean()) ** 2).sum())
        print(
            f"{label}: scales {scale(whole[:, 0]):.3f} {scale(half[:, 0]):.3f}, ratio {ratio(whole, half, scale):.3f}, "
            f"leave-one-core-out se {error:.3f}"
        )
    rise = [np.median(a[:, 1] - a[:, 0]) for a in (whole, half)]
    print(f"rise of the median injected minus clean score: {rise[1] / rise[0]:.3f}")
    r = np.corrcoef(half[:, 0] + whole[:, 0], half[:, 0] - whole[:, 0])[0, 1]
    free = len(core) - 2
    print(f"paired spread test: r {r:.3f}, t {r * np.sqrt(free / (1 - r * r)):.2f}, {free} degrees of freedom")


if __name__ == "__main__":
    main()
