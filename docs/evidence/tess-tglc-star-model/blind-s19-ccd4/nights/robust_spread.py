"""The night-by-night flux with the spread taken from the middle 90 percent of each night's whole map, without a floor.

    robust_spread.py FRAMES_WORK ZTF_WORK

Beside it the 80-cell spread with its floor, and chi-square by the number of images and by season for both.
"""

import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2, norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_nights as z  # noqa: E402


def nights(frames, old):
    state = np.median(z.draws(), 0)
    cells = np.concatenate([np.zeros((1, 2)), z.null_cells()]).astype(int) + z.season_code.HALF
    for year in ("2018", "2019", "2020", *z.season_code.YEARS):
        store, rows = z.ztf_rows(frames, old, year)
        times = np.array([float(r["btjd"]) for r in rows])
        corner, path = z.path_of(state, times, z.seasons.observer(times))
        tasks = [(store / "frames", r, path[i], z.season_code.HALF, corner, []) for i, r in enumerate(rows)]
        maps = z.parallel.ordered_map(z.stack.frame_maps, tasks, min_items=2)
        for group in z.stack.nights_of(rows):
            have = [i for i in group if maps[i] is not None and maps[i][1][cells[0, 1], cells[0, 0]] > 0]
            if not have:
                continue
            top, weight = (sum(maps[i][k].astype(float) for i in have) for k in (0, 1))
            a, q = top[cells[:, 1], cells[:, 0]], weight[cells[:, 1], cells[:, 0]]
            good = q[1:] > 0
            old_way = max(float(np.std(a[1:][good] / np.sqrt(q[1:][good]))), 1.0)
            yield int(year), len(have), a[0] / q[0], q[0] ** -0.5, z.stack.spread_of(top, weight), old_way


def report(name, year, count, flux, error):
    w = 1 / error**2
    mean = (flux * w).sum() / w.sum()
    pull = (flux - mean) / error
    n = len(flux)
    print(
        f"{name}: flux {mean:.3f}, S {mean * w.sum() ** 0.5:.1f}, chi-square {(pull**2).sum():.1f} on {n - 1},", end=" "
    )
    print(f"p {chi2.sf((pull**2).sum(), n - 1):.3f}")
    for label, use in (("1 or 2 images", count <= 2), ("3 or more", count >= 3)):
        print(f"  {label}: {use.sum()} nights, mean square pull {(pull[use] ** 2).mean():.3f}")
    each = [((flux * w)[year == y].sum() / w[year == y].sum(), w[year == y].sum() ** -0.5) for y in np.unique(year)]
    between = sum(((f - mean) / e) ** 2 for f, e in each)
    print(f"  seasons: {', '.join(f'{f:.2f}' for f, _ in each)}; chi-square {between:.1f} on {len(each) - 1},", end=" ")
    print(f"p {chi2.sf(between, len(each) - 1):.3f}")
    print(f"  at S 5: steady source {norm.sf(5 - mean / error).sum():.1f}, read {(flux / error >= 5).sum()}")
    print(f"  median S: steady source {np.median(mean / error):.2f}, read {np.median(flux / error):.2f}")


if __name__ == "__main__":
    year, count, flux, bare, robust, cells80 = (
        np.array(v) for v in zip(*nights(*map(Path, sys.argv[1:3])), strict=True)
    )
    print(f"spread: robust median {np.median(robust):.2f}, 80 cells {np.median(cells80):.2f}")
    report("80 cells, floor 1", year, count, flux, bare * cells80)
    report("whole map, no floor", year, count, flux, bare * robust)
    pull = (flux - 1.35) / (bare * robust)
    excess = math.sqrt(max((pull**2).mean(), 0))
    print(f"errors that would give a mean square pull of 1: times {excess:.3f}")
