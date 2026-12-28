"""Compare unopened ZTF visits against one orbit at fixed sky offsets."""

import csv
import json
from pathlib import Path

import blind_s19_ccd4_astrometry as ast
import numpy as np
import sky
from astropy.utils import iers

import parallel
from tess.detector_controls import sign_maxima


def inventory():
    iers.conf.auto_download = False
    root = sky.HERE.parent / "blind-s19-ccd4/astrometry"
    prior = {r["filefracday"] for r in csv.DictReader((root / "astrometry-frames.csv").read_text().splitlines())}
    state = np.median(np.loadtxt(root / "orbits-eight.tsv.gz", skiprows=1), axis=0)
    results = []
    counts = {}
    for name in ("dec", "jan", "spring", "fall"):
        rows = list(csv.DictReader(Path(name + ".csv").read_text().splitlines()))
        counts[name] = [len(rows), 0, 0, 0]
        if not rows:
            continue
        t = np.array([float(r["obsjd"]) - 2457000 + float(r["exptime"]) / 172800 for r in rows])
        a, d = ast.seasons.degrees(ast.sky(state, t, ast.seasons.observer(t)))
        for r, ra, dec, epoch in zip(rows, a, d, t, strict=True):
            if ast.stack.inside(ra, dec, r):
                counts[name][1] += 1
                if r["filefracday"] not in prior:
                    counts[name][2] += 1
                    if int(r["infobits"]) < ast.stack.USABLE:
                        counts[name][3] += 1
                        results.append(dict(r, btjd=epoch, ra=ra, dec=dec))
    results.sort(key=lambda r: r["btjd"])
    if (
        len(results) != 12
        or len({r["filefracday"] for r in results}) != 12
        or any(r["filtercode"] != "zr" for r in results)
    ):
        raise ValueError("unexpected sample")
    return results, counts


def run():
    rows, counts = inventory()
    tasks = []
    half = 128
    for row in rows:
        if not (
            row["filefracday"].isascii()
            and row["filefracday"].isdigit()
            and len(row["filefracday"]) == 14
            and row["qid"] in ("1", "2", "3", "4")
            and row["imgtypecode"] == "o"
        ):
            raise ValueError("invalid exposure key")
        n = ast.stack.unit(row["ra"], row["dec"])
        corner = (n, *ast.stack.basis(n))
        if any(not p.is_file() for p in ast.stack.map_files((Path("ztf"), row))):
            raise ValueError("incomplete visit")
        tasks.append((Path("ztf"), row, np.zeros(2), half, corner, []))
    maps = parallel.ordered_map(ast.stack.frame_maps, tasks, min_items=2)
    if any(m is None or m[2] <= 0 for m in maps):
        raise ValueError("bad frame support")
    dy, dx = np.mgrid[-10:11, -10:11] * 10
    index = (dy.ravel() + half, dx.ravel() + half)
    nights = ast.stack.nights_of(rows)
    grids = []
    weights = []
    night_scores = []
    inner = np.s_[half - 2 : half + 3, half - 2 : half + 3]
    central = np.zeros((2, 5, 5))
    for night in nights:
        a, q = [sum(maps[i][k].astype(float) for i in night) for k in (0, 1)]
        excess = max(ast.stack.spread_of(a, q), 1.0) ** 2
        central += np.array([a[inner], q[inner]]) / excess
        grids.append(a[index] / excess)
        weights.append(q[index] / excess)
        if q[half, half] <= 0:
            raise ValueError("unsupported center")
        night_scores.append(a[half, half] / np.sqrt(q[half, half] * excess))
    keep = (np.array(weights) > 0).all(0)
    a, q = np.sum(grids, axis=0), np.sum(weights, axis=0)
    score = a[keep] / np.sqrt(q[keep])
    home = a[len(a) // 2] / np.sqrt(q[len(q) // 2])
    mid = len(a) // 2
    root = sky.HERE.parent / "blind-s19-ccd4/astrometry"
    state = np.median(np.loadtxt(root / "orbits-eight.tsv.gz", skiprows=1), axis=0)
    complete = np.array([m[1][index] > 0 for m in maps]).all(0)
    if not complete[mid] or complete.sum() < 100:
        raise ValueError("insufficient full exposure support")
    blocks = np.asarray(grids)[:, complete] / np.sqrt(q[complete])
    center = int(complete[:mid].sum())
    if len(blocks) != 9 or not np.isclose(blocks[:, center].sum(), home, rtol=0, atol=1e-12):
        raise ValueError("inconsistent night support")
    fixed = sign_maxima(blocks[:, center : center + 1])
    maxima = sign_maxima(blocks)
    with Path("night_blocks.json").open("x") as f:
        json.dump(dict(center=center, blocks=blocks.tolist()), f, allow_nan=False)
        f.write("\n")
    omit = (a[mid] - np.asarray(grids)[:, mid]) / np.sqrt(q[mid] - np.asarray(weights)[:, mid])
    inner = np.s_[half - 2 : half + 3, half - 2 : half + 3]
    fine = central[0] / np.sqrt(central[1])
    row, col = np.unravel_index(fine.argmax(), fine.shape)
    times = np.array([r["btjd"] for r in rows])
    reversed_times = times.min() + times.max() - times
    ra, dec = ast.seasons.degrees(ast.sky(state, reversed_times, ast.seasons.observer(reversed_times)))
    reverse_inside = sum(int(ast.stack.inside(x, y, r)) for x, y, r in zip(ra, dec, rows, strict=True))
    if len(score) < 100:
        raise ValueError("insufficient control tracks")
    return dict(
        assignments=len(maxima),
        fixed_at_least=int((fixed >= fixed[0]).sum()),
        maximum_at_least=int((maxima >= maxima[0]).sum()),
        counts=counts,
        images=len(rows),
        night_scores=night_scores,
        home=home,
        each_exposure=int(sum(m[1][half, half] > 0 for m in maps)),
        complete=int(complete.sum()),
        complete_at_least=int((score[complete[keep]] >= home).sum()),
        omit=omit.tolist(),
        peak_east_north=[int(col) - 2, int(row) - 2],
        reverse_inside=reverse_inside,
        at_least=int((score >= home).sum()),
        total=len(score),
        maximum=float(score.max()),
        expected_at_r22_08=float(np.sqrt(q[len(q) // 2]) * 10 ** (0.4 * (22.5 - 22.08))),
        visits=[r["filefracday"] for r in rows],
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
