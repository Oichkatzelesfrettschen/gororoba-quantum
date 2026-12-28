"""The body's color from its nights and the variability that its night fluxes allow.

bands_and_variability.py FRAMES_WORK ZTF_WORK NIGHTLY_FLUX
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_nights as z  # noqa: E402


def bands(frames, old):
    state, sums = np.median(z.draws(), 0), {"zg": np.zeros(2), "zr": np.zeros(2)}
    cells = np.concatenate([np.zeros((1, 2)), z.null_cells()]).astype(int) + z.season_code.HALF
    for year in ("2018", "2019", "2020", *z.season_code.YEARS):
        store, rows = z.ztf_rows(frames, old, year)
        times = np.array([float(r["btjd"]) for r in rows])
        corner, path = z.path_of(state, times, z.seasons.observer(times))
        tasks = [(store / "frames", r, path[i], z.season_code.HALF, corner, []) for i, r in enumerate(rows)]
        maps = z.parallel.ordered_map(z.stack.frame_maps, tasks, min_items=2)
        for band, held in sums.items():
            for group in z.stack.nights_of(rows):
                have = [i for i in group if rows[i]["filtercode"] == band and maps[i] is not None and maps[i][2] > 0]
                if not have:
                    continue
                top, weight = (sum(maps[i][k][cells[:, 1], cells[:, 0]].astype(float) for i in have) for k in (0, 1))
                good = weight > 0
                if not good[0] or good[1:].sum() < 20:
                    continue
                spread = max(float(np.std(top[1:][good[1:]] / np.sqrt(weight[1:][good[1:]]))), 1.0) ** 2
                held += np.array([top[0], weight[0]]) / spread
    out = {}
    for band, (top, weight) in sums.items():
        flux, error = top / weight, weight**-0.5
        out[band] = 2.5 * math.log10(flux), 1.0857 * error / flux
        print(f"{band}: flux {flux:.3f} +- {error:.3f}, S {flux / error:.1f}")
    # A g flux is in units of r = 22.5 plus the assumed color.
    color = z.stack.G_MINUS_R - out["zg"][0] + out["zr"][0]
    print(
        f"g - r {color:.2f} +- {math.hypot(out['zg'][1], out['zr'][1]):.2f}, assumed in the units {z.stack.G_MINUS_R}"
    )


def variability(path):
    with path.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    flux, error = (np.array([float(r[k]) for r in rows]) for k in ("flux", "error"))

    def cost(share, scale=1.0):
        """Twice the negative log-likelihood of an intrinsic scatter of the given share of the mean, best mean."""
        mean = 1.35
        for _ in range(20):
            var = (scale * error) ** 2 + (share * mean) ** 2
            mean = (flux / var).sum() / (1 / var).sum()
        return float((np.log(var) + (flux - mean) ** 2 / var).sum())

    for scale in (1.0, 0.95, 0.9):
        best = minimize_scalar(cost, bounds=(0, 1), args=(scale,), method="bounded")
        low = min(best.fun, cost(0.0, scale))
        limit = brentq(lambda s, k=scale, b=low: cost(s, k) - b - 2.71, max(best.x, 1e-3), 1.5)
        print(
            f"errors times {scale}: best scatter {100 * best.x:.0f} percent,",
            f"95 percent limit {100 * limit:.0f} percent of the mean",
        )


if __name__ == "__main__":
    bands(Path(sys.argv[1]), Path(sys.argv[2]))
    variability(Path(sys.argv[3]))
