"""Two readings of the body on every ZTF night, with no night chosen by its S.

    unselected.py FRAMES_WORK ZTF_WORK CUTOUTS_WORK

The sum over all nights on the orbit, beside the same sum on the orbit moved to each null cell; and, over every night
whose images span more than an hour and in which the body moves more than 3 arcsec, the sum along the motion beside the
sum at the body's place in the night's first image held still on the sky.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_nights as z  # noqa: E402


def sample(m, x, y):
    half = m[0].shape[0] // 2
    at = [np.atleast_1d(y) + half, np.atleast_1d(x) + half]
    return [z.map_coordinates(m[k], at, order=order) for k, order in ((0, 3), (1, 1))]


def main(frames, old):
    state = np.median(z.draws(), 0)
    cells = np.concatenate([np.zeros((1, 2)), z.null_cells()])
    total = np.zeros((2, len(cells)))
    motion = {k: np.zeros((2, len(cells))) for k in ("along", "first", "middle", "last")}
    longs = 0
    for year in ("2018", "2019", "2020", *z.season_code.YEARS):
        store, rows = z.ztf_rows(frames, old, year)
        times = np.array([float(r["btjd"]) for r in rows])
        corner, path = z.path_of(state, times, z.seasons.observer(times))
        tasks = [(store / "frames", r, path[i], z.season_code.HALF, corner, []) for i, r in enumerate(rows)]
        maps = z.parallel.ordered_map(z.stack.frame_maps, tasks, min_items=2)
        for group in z.stack.nights_of(rows):
            have = [i for i in group if maps[i] is not None and maps[i][2] > 0]
            if not have:
                continue
            read = {i: sample(maps[i], cells[:, 0], cells[:, 1]) for i in have}
            top, weight = (sum(read[i][k] for i in have) for k in (0, 1))
            good = weight > 0
            if not good[0] or good[1:].sum() < 20:
                continue
            spread = max(float(np.std(top[1:][good[1:]] / np.sqrt(weight[1:][good[1:]]))), 1.0) ** 2
            total += np.array([top, weight]) / spread
            if len(have) < 2 or np.ptp(times[have]) * 24 < 1 or np.hypot(*(path[have[-1]] - path[have[0]])) < 3:
                continue
            longs += 1
            motion["along"] += np.array([top, weight]) / spread
            for name, anchor in (("first", have[0]), ("middle", have[len(have) // 2]), ("last", have[-1])):
                for i in have:
                    d = path[anchor] - path[i]
                    a, q = sample(maps[i], cells[:, 0] + d[0], cells[:, 1] + d[1])
                    motion[name] += np.array([a, q]) / spread
    s = total[0] / np.sqrt(total[1])
    print(
        f"all nights: body S {s[0]:.2f}; {len(s) - 1} orbits moved by 48 to 272 arcsec: mean {s[1:].mean():.2f},",
        end=" ",
    )
    print(f"spread {s[1:].std():.2f}, least {s[1:].min():.2f}, largest {s[1:].max():.2f}")
    print(f"long nights: {longs}")
    for name, (top, weight) in motion.items():
        v = top / np.sqrt(weight)
        print(f"  {name}: body {v[0]:.2f}, null cells spread {v[1:].std():.2f}, largest {v[1:].max():.2f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
