"""Spread of the blind-search score of a trial track against the track's length (PREDICTION.md).

Usage: python track_scale.py measure BINNED STAGE2 OUT I,J [I,J ...]
       python track_scale.py separate TABLES
       python track_scale.py apply BINNED STAGE2 TABLES PEAKS

measure needs CUDA and writes OUT/scale-I-J.tsv: distance, length and spread of 400 trials of the reversed cube.
separate tells length from distance as the driver of the spread, by partial rank correlations.
apply fits a cubic to the tables and divides the retained shell peaks (peaks-shells-reverse.tsv.gz and
peaks-shells-grid7.tsv.gz in PEAKS) by it. Only retained peaks are rescaled: a pixel whose best trial would change is
not followed.
"""

import csv
import gzip
import json
import sys
from functools import partial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))

TRACKS = 400
FLOOR = 4.3  # retained peaks below this score cannot set a threshold or recover a body


def geometry(binned, stage2, i, j):
    """Window, WCS, start direction, epochs and observer positions of one core, as search_core derives them."""
    import blind_search_ccd as ccd
    import blind_search_s19 as s19
    from astropy.io import fits

    from tess.ffi_field import frame_wcs

    ccd.set_ccd(3)
    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    window = ccd.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    cx0, cy0, sx0, sx1, sy0, sy1 = window
    frame = frame_wcs(fits.Header.fromstring((Path(binned) / "wcs.txt").read_text()))
    wcs = frame.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    center = np.array([cx0 - sx0 + (ccd.CORE - 1) / 2, cy0 - sy0 + (ccd.CORE - 1) / 2])
    times = np.load(Path(binned) / "time.npy")
    t0 = 0.5 * (times[0] + times[-1])
    tess0 = s19.tess_positions(Path(stage2), ccd.SECTOR, np.array([t0]))[0]
    n0 = ccd._unit(*wcs.all_pix2world(center[None, :], 0)[0])
    raw = np.array([cx0 + c0 + (ccd.CORE - 1) / 2, cy0 + r0 + (ccd.CORE - 1) / 2])
    tile = min(ccd._tiles(stage2), key=lambda t: np.hypot(t["left"] + 69.5 - raw[0], t["bottom"] + 69.5 - raw[1]))
    return {
        "window": (cy0 - sy0, cy0 - sy0 + ccd.CORE, cx0 - sx0, cx0 - sx0 + ccd.CORE),
        "wcs": wcs,
        "center": center,
        "times": times,
        "t0": t0,
        "tess0": tess0,
        "n0": n0,
        "tile": tile["k"],
    }


def path_pixels(stage2, geo, times, delta, velocity):
    """Pixel track of a body that starts at the core center."""
    import blind_search_s19 as s19

    from tess.blind_search import apparent_radec

    tess = s19.tess_positions(Path(stage2), 19, times)
    return s19.track_pixels(
        geo["wcs"], apparent_radec(times, tess, geo["t0"], geo["tess0"], geo["n0"], delta, velocity)
    )


def trial(node, stage2, geo, times):
    """Distance, end-to-end length and rounded shifts of one trial (distance, velocity)."""
    delta, velocity = node
    offset = path_pixels(stage2, geo, times, delta, velocity) - geo["center"]
    return float(delta), float(np.hypot(*(offset[-1] - offset[0]))), np.rint(offset).astype(int)


def measure(binned, stage2, i, j):
    """(distance, length, spread) of TRACKS evenly spaced trials over the reversed cube of core i,j."""
    import blind_search_ccd as ccd
    import blind_search_s19 as s19

    from parallel import ordered_map
    from tess.blind_search import (
        centre_kernel,
        distance_grid,
        huber_kappa,
        matched_filter,
        score_images,
        velocity_grid,
    )

    geo = geometry(binned, stage2, i, j)
    cube, _ = ccd._core_cube(Path(binned), Path(stage2), i, j)
    times = 2.0 * geo["t0"] - geo["times"][::-1]
    residual, variance = ccd.stage3_background(cube[::-1].copy(), times, "V4")
    grid = np.load(Path(stage2) / "grids.npy")[geo["tile"]]
    f, w = matched_filter(residual, variance, centre_kernel(grid))
    span = float(times[-1] - times[0])
    nodes = [(delta, velocity) for delta in distance_grid() for velocity in velocity_grid(geo["n0"], delta, span)]
    trials = {}
    for found in ordered_map(partial(trial, stage2=stage2, geo=geo, times=times), nodes):
        trials.setdefault(found[2].tobytes(), found)
    bank = list(trials.values())
    shifts = [shift for *_, shift in bank]
    split = int(np.argmax(np.diff(times))) + 1
    gpu = ccd.GpuStack(
        score_images(f, w), f, w, (w > 0).astype(np.float64), split, int(max(np.abs(s).max() for s in shifts)) + 1
    )
    kappa, cover = huber_kappa(), s19.MIN_COVERAGE * len(times)
    mean, scale = ccd.empirical_null(gpu, shifts, geo["window"], kappa, cover, seed=ccd.CCD3_NULL_TRACK_SEED)
    y0, y1, x0, x1 = geo["window"]
    rows = []
    for k in np.linspace(0, len(bank) - 1, TRACKS).astype(int):
        delta, length, shift = bank[k]
        u, _, weight, count = gpu.stack(shift[:, 0], shift[:, 1]).sum(0)[:, y0:y1, x0:x1].cpu().numpy()
        ok = (count >= cover) & (weight > 0) & np.isfinite(scale)
        z = (u[ok] / np.sqrt(kappa * weight[ok]) - mean[ok]) / scale[ok]
        rows.append((delta, length, float(np.clip(z, -4, 4).std())))
    return rows


def load_tables(folder):
    """Core name to (length, spread, distance) arrays."""
    out = {}
    for path in sorted(Path(folder).glob("scale-*.tsv")):
        with path.open() as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        out[path.stem[6:]] = tuple(np.array([float(r[k]) for r in rows]) for k in ("length_px", "spread", "delta_au"))
    if not out:
        raise SystemExit(f"no scale tables in {folder}")
    return out


def read_peaks(path):
    with gzip.open(path, "rt") as handle:
        rows = [r for r in csv.DictReader(handle, delimiter="\t") if r["statistic"] == "snr"]
    return [r for r in rows if float(r["value"]) > FLOOR]


def lengths(job, binned, stage2):
    """Track length of each (distance, east, north) velocity of one core, over the forward or the reversed epochs."""
    import blind_search_s19 as s19

    core, reverse, trials = job
    geo = geometry(binned, stage2, *map(int, core.split(",")))
    ends = geo["times"][[0, -1]]
    if reverse:
        ends = 2.0 * geo["t0"] - ends[::-1]
    east, north = s19._tangent(geo["n0"])
    paths = [path_pixels(stage2, geo, ends, delta, a * east + b * north) for delta, a, b in trials]
    return [float(np.hypot(*(p[1] - p[0]))) for p in paths]


def track_lengths(rows, reverse, binned, stage2):
    """Track length of every peak row, in row order."""
    from parallel import ordered_map

    where = {}
    for k, r in enumerate(rows):
        where.setdefault(r["core"], []).append(k)
    trials = [tuple(float(r[k]) for k in ("delta_au", "v_east_au_day", "v_north_au_day")) for r in rows]
    jobs = [(core, reverse, [trials[k] for k in ks]) for core, ks in where.items()]
    out = np.empty(len(rows))
    found = ordered_map(partial(lengths, binned=binned, stage2=stage2), jobs)
    for ks, values in zip(where.values(), found, strict=True):
        out[ks] = values
    return out


def margins(rows, values, thresholds, bodies):
    """Best peak over the threshold of its shell within 2 px of each injected body, 0 without a peak."""
    place = np.array([[float(r["column"]), float(r["row"])] for r in rows])
    shell = np.array([int(r["shell"]) for r in rows]) - 1
    ratio = values / thresholds[shell]
    near = [np.hypot(place[:, 0] - c, place[:, 1] - r) <= 2.0 for c, r, *_ in bodies]
    return np.array([ratio[m].max() if m.any() else 0.0 for m in near])


def partial_rank(a, b, held):
    """Rank correlation of a and b with the ranks of a third quantity held fixed."""
    from scipy.stats import rankdata

    ab, ah, bh = np.corrcoef([rankdata(v) for v in (a, b, held)])[(0, 0, 1), (1, 2, 2)]
    return float((ab - ah * bh) / np.sqrt((1 - ah**2) * (1 - bh**2)))


def separate(tables):
    """Print whether the spread follows the length or the distance of a track, each with the other held fixed."""
    for core, (length, spread, distance) in load_tables(tables).items():
        print(
            f"core {core}: spread with length at fixed distance {partial_rank(spread, length, distance):.3f}, "
            f"with distance at fixed length {partial_rank(spread, distance, length):.3f}"
        )


def rescaled(values, lengths, fit):
    """Scores in units of the spread that the curve gives for the length of their track."""
    return values / np.polyval(fit, lengths)


def apply(binned, stage2, tables, peaks):
    import blind_search_ccd as ccd
    from scipy.stats import spearmanr

    data = load_tables(tables)
    for core, (length, spread, _) in data.items():
        rho = spearmanr(length, spread)[0]
        print(f"core {core}: spread {spread.min():.3f} to {spread.max():.3f}, rank correlation with length {rho:.3f}")
    fit = np.polyfit(*(np.concatenate([d[k] for d in data.values()]) for k in (0, 1)), 3)
    print("cubic at 40 60 80 100 150 px:", np.polyval(fit, [40, 60, 80, 100, 150]).round(3))
    present, scaled = {}, {}
    rows = {m: read_peaks(Path(peaks) / f"peaks-shells-{m}.tsv.gz") for m in ("reverse", "grid7")}
    for mode, chosen in rows.items():
        present[mode] = np.array([float(r["value"]) for r in chosen])
        scaled[mode] = rescaled(present[mode], track_lengths(chosen, mode == "reverse", binned, stage2), fit)
    shell = np.array([int(r["shell"]) for r in rows["reverse"]])
    record = json.loads((Path(binned) / "bins.json").read_text())
    ccd.set_ccd(3)
    bodies = ccd.grid7_injections(record["columns"][0], record["rows"][0])
    margin = {}
    for name, values in (("present", present), ("scaled", scaled)):
        each = np.array([values["reverse"][shell == k].max() for k in range(1, 5)])
        one = np.full(4, each.max())
        margin[name] = [margins(rows["grid7"], values["grid7"], t, bodies) for t in (each, one)]
        counts = [int((m > 1).sum()) for m in margin[name]]
        print(
            f"{name}: shell thresholds {each.round(3)}, largest over smallest {each.max() / each.min():.3f}; "
            f"recovered of {len(bodies)} with shell thresholds {counts[0]}, with one threshold {counts[1]}"
        )
    for k, label in enumerate(("shell thresholds", "one threshold")):
        seen = margin["present"][k] > 0
        change = np.median(margin["scaled"][k][seen] / margin["present"][k][seen])
        print(f"median margin, scaled over present, {label}: {change:.4f}")


def main():
    command, *args = sys.argv[1:]
    if command == "measure":
        binned, stage2, out, *cores = args
        for core in cores:
            i, j = map(int, core.split(","))
            path = Path(out) / f"scale-{i}-{j}.tsv"
            lines = [f"{d:.3f}\t{length:.3f}\t{s:.4f}\n" for d, length, s in measure(binned, stage2, i, j)]
            path.write_text("delta_au\tlength_px\tspread\n" + "".join(lines))
            print(core, "done", flush=True)
    elif command == "apply":
        apply(*args)
    elif command == "separate":
        separate(*args)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
