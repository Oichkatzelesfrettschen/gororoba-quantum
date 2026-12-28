"""Whether nights of three or more images scatter more than chance allows, and what would do it.

excess_scatter.py NIGHTLY_FLUX
"""

import csv
import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2, spearmanr


def main(path):
    with path.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    flux, error, count = (np.array([float(r[k]) for r in rows]) for k in ("flux", "error", "images"))
    w = error**-2
    mean = (flux * w).sum() / w.sum()
    square = ((flux - mean) / error) ** 2
    for low, high in ((1, 1), (2, 2), (3, 3), (4, 4), (5, 99), (3, 99)):
        use = (count >= low) & (count <= high)
        n = use.sum()
        print(
            f"images {low} to {high}: {n} nights, mean square pull {square[use].mean():.2f},",
            f"p {chi2.sf(square[use].sum(), n):.3f}",
        )
    many = count >= 3
    signal = (mean / error[many]) ** 2
    share = max((square[many] - 1).sum() / signal.sum(), 0) ** 0.5
    print(f"a flux that varies by {100 * share:.0f} percent from night to night would give the excess")
    rank = spearmanr(mean / error, square)
    print(f"rank correlation of the pull's square with the expected S: {rank.statistic:.3f}, p {rank.pvalue:.2f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
