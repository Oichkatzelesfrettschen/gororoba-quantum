"""The confirmed CCD 4 core 0,7 body on its opened trial, with and without the night weights of the far fields."""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import blind_s19_ccd3_ztf_stack as z  # noqa: E402

parallel = z.parallel


def spread_of(night):
    return z.spread_of(*night)


def main(work, binned):
    geo = z.Geometry("ccd4", work, binned)
    store = np.load(work / "ccd4-maps.npz")
    top, weight, times = store["top"], store["weight"], store["times"]
    value, trial = z.read_cells(work / "ccd4-cells.tsv")[0.0, 0.0]
    x, y, distance, radial, east, north = trial
    spread = np.array(parallel.ordered_map(spread_of, list(zip(top, weight, strict=True)), min_items=2))
    print(f"nights {len(spread)}, spread of S over a night: median {np.median(spread):.2f}, largest {spread.max():.2f}")
    path = geo.ground(geo.refit(distance, radial)[0], times) + [x, y] + np.outer(times - z.T0, [east, north])
    at = np.round(path - geo.ground(geo.reference, times)).astype(int) + top.shape[1] // 2
    night = np.arange(len(times))
    a, q = (m[night, at[:, 1], at[:, 0]].astype(float) for m in (top, weight))
    print(f"largest S of the opened home cell {value:.2f}; the lines below read its trial at the nearest pixel")
    for name, excess in (("as opened", np.ones(len(spread))), ("nights weighted", np.maximum(spread, 1.0) ** 2)):
        print(f"{name}: S {(a / excess).sum() / math.sqrt((q / excess).sum()):.2f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
