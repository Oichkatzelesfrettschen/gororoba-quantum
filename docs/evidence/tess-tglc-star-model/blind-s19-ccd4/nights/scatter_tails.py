"""Nights of three or more images: the body's scatter and the null cells' tails, by how far the body moves in the night.

    scatter_tails.py FRAMES_WORK ZTF_WORK

Images of a slow night read the same pixels of a shared reference image; those of a long night do not.
"""

import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2, fisher_exact

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_nights as z  # noqa: E402

MEAN = 1.354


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
            top, weight = (sum(maps[i][k][cells[:, 1], cells[:, 0]].astype(float) for i in have) for k in (0, 1))
            s = top[weight > 0] / np.sqrt(weight[weight > 0])
            spread = max(float(np.std(s[1:])), 1.0)
            pull = (top[0] / weight[0] - MEAN) * np.sqrt(weight[0]) / spread
            moved = float(np.hypot(*(path[have[-1]] - path[have[0]])))
            yield len(have), moved, pull, (np.abs(s[1:] / spread) > 2).sum(), len(s) - 1


if __name__ == "__main__":
    count, moved, pull, wild, cells = np.array(list(nights(Path(sys.argv[1]), Path(sys.argv[2])))).T
    groups = {
        "1 or 2 images": count <= 2,
        "3 or more, moved under 1.5 arcsec": (count >= 3) & (moved < 1.5),
        "3 or more, moved 1.5 arcsec or more": (count >= 3) & (moved >= 1.5),
    }
    for name, on in groups.items():
        square = (pull[on] ** 2).sum()
        print(
            f"{name}: {on.sum()} nights, mean square pull {square / on.sum():.2f}, p {chi2.sf(square, on.sum()):.3f},",
            end=" ",
        )
        print(
            f"beyond 2: body {(np.abs(pull[on]) > 2).sum()},",
            f"null cells {100 * wild[on].sum() / cells[on].sum():.1f} percent",
        )
    many = count >= 3
    table = [[(np.abs(pull[on]) > 2).sum(), (np.abs(pull[on]) <= 2).sum()] for on in (many, ~many)]
    print(f"beyond 2 with 3 or more images against fewer: Fisher p {fisher_exact(table).pvalue:.5f}")
    share = wild[many].sum() / cells[many].sum()
    print(f"expected beyond 2 at the null cells' own rate: {share * many.sum():.1f} of {many.sum()}")
