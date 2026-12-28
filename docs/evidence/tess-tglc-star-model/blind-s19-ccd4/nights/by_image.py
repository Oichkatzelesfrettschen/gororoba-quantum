"""The body's flux on every ZTF image, and what the scatter within and between nights says about its cause.

    by_image.py FRAMES_WORK ZTF_WORK OUT

Writes by-image.tsv (body, one row an image), night-spreads.tsv (each night with both spreads) and long-nights.tsv (the
nights of the motion test, as unselected.py picks them). Two images of one night that miss the mean flux in the same
direction give a positive product: brightness that changes from night to night does that to the body alone, and a shared
reference image does it to the null cells as well.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import blind_s19_ccd4_nights as z  # noqa: E402
import unselected  # noqa: E402

MEAN = 1.354


def pairs(pull):
    """Mean product of two different images of a night, for each column of pulls."""
    n = np.isfinite(pull).sum(0)
    total, square = np.nansum(pull, 0), np.nansum(pull**2, 0)
    return np.where(n > 1, (total**2 - square) / 2, 0.0), n * (n - 1) / 2


def is_long(have, times, path):
    if len(have) < 2:
        return False
    return np.ptp(times[have]) * 24 >= 1 and np.hypot(*(path[have[-1]] - path[have[0]])) >= 3


def long_night(maps, read, have, times, path):
    """Whether two or more covering images meet the same limits, then the four sums; None for a night not taken."""
    if not is_long(have, times, path):
        return None
    top, weight = (sum(read[i][k] for i in have) for k in (0, 1))
    good = weight > 0
    if not good[0] or good[1:].sum() < 20:
        return None
    spread = max(float(np.std(top[1:][good[1:]] / np.sqrt(weight[1:][good[1:]]))), 1.0) ** 2
    values = [top[0] / spread, weight[0] / spread]
    for anchor in (have[0], have[len(have) // 2], have[-1]):
        still = [unselected.sample(maps[i], *(path[anchor] - path[i])[:, None]) for i in have]
        values += [sum(float(v[k][0]) for v in still) / spread for k in (0, 1)]
    return int(is_long([i for i in have if read[i][1][0] > 0], times, path)), *values


def main(frames, old, out):
    state = np.median(z.draws(), 0)
    cells = np.concatenate([np.zeros((1, 2)), z.null_cells()])
    spreads = ["season\tbtjd\timages\tflux\tbare_error\tspread_cells\tspread_map"]
    images, longs, many = ["season\tbtjd\tfilter\tnight\tflux\terror\tspread"], [], []
    names = ("along", "first", "middle", "last")
    for year in ("2018", "2019", "2020", *z.season_code.YEARS):
        store, rows = z.ztf_rows(frames, old, year)
        times = np.array([float(r["btjd"]) for r in rows])
        corner, path = z.path_of(state, times, z.seasons.observer(times))
        tasks = [(store / "frames", r, path[i], z.season_code.HALF, corner, []) for i, r in enumerate(rows)]
        maps = z.parallel.ordered_map(z.stack.frame_maps, tasks, min_items=2)
        for group in z.stack.nights_of(rows):
            have = [i for i in group if maps[i] is not None and maps[i][2] > 0]
            read = {i: unselected.sample(maps[i], cells[:, 0], cells[:, 1]) for i in have}
            row = long_night(maps, read, have, times, path)
            if row:
                longs.append((year, times[have[0]], len(have), *row))
            have = [i for i in have if read[i][1][0] > 0]
            if not have:
                continue
            pull = np.full((len(have), len(cells)), np.nan)
            for k, i in enumerate(have):
                a, q = read[i]
                good = q > 0
                s = a[good] / np.sqrt(q[good])
                spread = max(float(np.std(s[1:])), 1.0)
                pull[k, good] = s / spread
                pull[k, 0] = (a[0] / q[0] - MEAN) * np.sqrt(q[0]) / spread
                images.append(
                    f"{year}\t{times[i]:.5f}\t{rows[i]['filtercode'][1]}\t{times[have[0]]:.3f}"
                    f"\t{a[0] / q[0]:.4f}\t{spread / np.sqrt(q[0]):.4f}\t{spread:.3f}"
                )
            top, weight = (sum(maps[i][k].astype(float) for i in have) for k in (0, 1))
            a, q = unselected.sample((top, weight), cells[:, 0], cells[:, 1])
            wide, good = z.stack.spread_of(top, weight), q[1:] > 0
            narrow = max(float(np.std(a[1:][good] / np.sqrt(q[1:][good]))), 1.0)
            spreads.append(
                f"{year}\t{times[have[0]]:.3f}\t{len(have)}\t{a[0] / q[0]:.4f}\t{q[0] ** -0.5:.4f}"
                f"\t{narrow:.3f}\t{wide:.3f}"
            )
            if len(have) > 2:
                many.append((*pairs(pull), a / np.sqrt(np.where(q > 0, q, np.nan)) / wide, (pull[:, 0] ** 2).mean()))
    (out / "by-image.tsv").write_text("\n".join(images) + "\n")
    (out / "night-spreads.tsv").write_text("\n".join(spreads) + "\n")
    head = "season\tbtjd\timages\tcovered\t" + "\t".join(f"{n}_{k}" for n in names for k in ("top", "weight"))
    lines = [f"{y}\t{t:.3f}\t{n}\t{c}\t" + "\t".join(f"{v:.4f}" for v in rest) for y, t, n, c, *rest in longs]
    (out / "long-nights.tsv").write_text("\n".join([head, *lines]) + "\n")
    table, covered = np.array([row[4:] for row in longs]), np.array([row[3] for row in longs], bool)
    print(f"{len(images) - 1} images; {len(spreads) - 1} nights")
    for label, on in (("long nights", covered | True), ("  with the body covered in two or more images", covered)):
        sums = table[on].sum(0)
        text = ", ".join(f"{n} {sums[2 * k] / np.sqrt(sums[2 * k + 1]):.2f}" for k, n in enumerate(names))
        print(f"{label}: {on.sum()}: {text}")
    product, count = (np.sum([m[k] for m in many], 0) for k in (0, 1))
    each = product / count
    null = each[1:][np.isfinite(each[1:])]
    print(f"nights of 3 or more images: {len(many)}, pairs of images {int(count[0])}")
    print(f"  mean product of a pair: body {each[0]:.3f} +- {count[0] ** -0.5:.3f},", end=" ")
    print(f"null cells {null.mean():.3f}, spread of one cell {null.std():.3f}, as high {(null >= each[0]).sum()}")
    print(f"  mean square pull of one image: {np.mean([m[3] for m in many]):.3f}")
    s = np.array([m[2] for m in many])[:, 1:]
    s = s[np.isfinite(s)]
    print(f"  null cells by the whole map's spread: beyond 2 {100 * (np.abs(s) > 2).mean():.1f} percent,", end=" ")
    print(f"standard deviation {s.std():.3f}, readings {len(s)}")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
