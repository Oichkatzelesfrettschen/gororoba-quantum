"""Point-source shape test of stage 3 peaks (PREDICTIONS-blind-s19-shape-test.md).

Usage (from this directory, with the stage 2 scratch tree): python blind_s19_shape.py BINNED OUT DEST [--limit N],
where BINNED and OUT are the binned and stage 2 trees of blind_s19_ccd_vet.py and DEST is the folder that receives
stamps.tsv and summary.txt. --limit N runs the first N core tasks only, for timing; it writes nothing a record cites.

Each track gives one 9 by 9 stamp: the inverse-variance-weighted mean, over the bins whose whole patch lies inside the
core cube, of the stage 3 residual around the track pixel of the bin. The tracks are the injections of
injections-grid.tsv with a peak score from 5.5 to 9.0 (stamped on the injected track rounded to whole pixels, in the
forward cube that carries every grid injection of its core), the rank-1 snr peak of each core of peaks-reverse.tsv.gz
(stamped on its trial track in the time-reversed cube) and the candidate (forward cube, no injection).

sigma is the width of a circular Gaussian with free amplitude, width, constant and centre (centre within 1 px of the
stamp centre, pixel centres sampled) fitted by scipy.optimize.least_squares (trf, bounds, three fixed starting widths,
lowest chi-square kept) with the pixel variance 1 / (summed weight); sigma_error is the square root of the sigma entry
of inv(J^T J) without rescaling. epsf_chi2 is the reduced chi-square (79 degrees of freedom) of the weighted linear fit
of amplitude and constant times the central 9 by 9 samples of the nearest tile's ePSF at centre phase. centroid_offset
is the distance in px of the fitted Gaussian centre from the stamp centre. epsf_sigma is the same Gaussian fit applied
with unit weights to those ePSF samples. The probe takes no random input.
"""

from __future__ import annotations

import gzip
import json
import resource
import sys
import time
from pathlib import Path
from typing import Any

import blind_search_ccd as b
import numpy as np
from astropy.io import fits
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402

HERE = Path(__file__).resolve().parent
STAMP = 9
HALF = STAMP // 2
SCORE_LOW, SCORE_HIGH = 5.5, 9.0
CANDIDATE = (0, 7, 117, 1901, 33.0, 3.498489e-03, 1.345573e-04)
STARTS = (0.8, 1.5, 3.0)
HEADER = (
    "group\tcore\tcube\tcolumn\trow\tdistance_au\tpeak_score\tsigma\tsigma_error\tepsf_chi2\tcentroid_offset\t"
    "epsf_sigma\tbins\n"
)
YY, XX = np.indices((STAMP, STAMP)) - HALF
Task = tuple[Any, ...]


def gaussian(p: np.ndarray) -> np.ndarray:
    amp, sigma, bg, x0, y0 = p
    return bg + amp * np.exp(-((XX - x0) ** 2 + (YY - y0) ** 2) / (2.0 * sigma * sigma))


def fit_gaussian(stamp: np.ndarray, variance: np.ndarray) -> tuple[float, float, float]:
    """Width, its standard error and the centre offset of the weighted Gaussian fit; NaN where no pixel has weight."""
    ok = np.isfinite(stamp) & np.isfinite(variance) & (variance > 0)
    if ok.sum() < 6:
        return np.nan, np.nan, np.nan
    root = 1.0 / np.sqrt(variance[ok])
    data = stamp[ok]
    bg0 = float(np.median(data))
    amp0 = float(np.mean(stamp[HALF - 1 : HALF + 2, HALF - 1 : HALF + 2][ok[HALF - 1 : HALF + 2, HALF - 1 : HALF + 2]]))
    lower = np.array([-np.inf, 0.1, -np.inf, -1.0, -1.0])
    upper = np.array([np.inf, 6.0, np.inf, 1.0, 1.0])
    best = None
    for start in STARTS:
        p0 = np.array([amp0 - bg0, start, bg0, 0.0, 0.0])
        fit = least_squares(
            lambda p: (gaussian(p)[ok] - data) * root,
            p0,
            bounds=(lower, upper),
            method="trf",
            x_scale="jac",
            xtol=1e-12,
            ftol=1e-12,
            gtol=1e-12,
        )
        if best is None or fit.cost < best.cost:
            best = fit
    if best is None:
        raise RuntimeError("no starting width")
    covariance = np.linalg.pinv(best.jac.T @ best.jac)
    error = float(np.sqrt(max(covariance[1, 1], 0.0)))
    return float(best.x[1]), error, float(np.hypot(best.x[3], best.x[4]))


def epsf_chi2(stamp: np.ndarray, variance: np.ndarray, kernel: np.ndarray) -> float:
    ok = np.isfinite(stamp) & np.isfinite(variance) & (variance > 0)
    if ok.sum() < 4:
        return np.nan
    root = 1.0 / np.sqrt(variance[ok])
    design = np.stack([kernel[ok], np.ones(int(ok.sum()))], axis=1) * root[:, None]
    data = stamp[ok] * root
    coefficients = np.linalg.lstsq(design, data, rcond=None)[0]
    chi2 = float(np.sum((design @ coefficients - data) ** 2))
    return chi2 / (int(ok.sum()) - 2)


def gather(
    inverse: np.ndarray, weighted: np.ndarray, xs: np.ndarray, ys: np.ndarray
) -> tuple[np.ndarray, np.ndarray, int]:
    """Inverse-variance mean stamp and its variance over the bins whose whole patch lies inside the cube."""
    n_bins, ny, nx = inverse.shape
    num, den, count = np.zeros((STAMP, STAMP)), np.zeros((STAMP, STAMP)), 0
    for t in range(n_bins):
        x, y = int(xs[t]), int(ys[t])
        if x - HALF < 0 or x + HALF + 1 > nx or y - HALF < 0 or y + HALF + 1 > ny:
            continue
        window = (t, slice(y - HALF, y + HALF + 1), slice(x - HALF, x + HALF + 1))
        num += weighted[window]
        den += inverse[window]
        count += 1
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den > 0, num / den, np.nan), np.where(den > 0, 1.0 / den, np.nan), count


def run_task(task: Task) -> tuple[list[tuple[Any, ...]], float, int]:
    """One core and cube direction: the background once, then every track of the task."""
    started = time.time()
    binned, out, kind, i, j, items = task
    binned, out = Path(binned), Path(out)
    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    cx0, cy0, sx0, sx1, sy0, sy1 = b.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    times = np.load(binned / "time.npy")
    cube = np.array(np.load(out / "mosaic.npy", mmap_mode="r")[:, sy0:sy1, sx0:sx1], dtype=np.float64)
    frame = b.frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    wcs = frame.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    centre = np.array([cx0 - sx0 + (b.CORE - 1) / 2, cy0 - sy0 + (b.CORE - 1) / 2])
    n0 = b._unit(*wcs.all_pix2world(centre[None, :], 0)[0])
    t0 = 0.5 * (times[0] + times[-1])
    core_raw = np.array([cx0 + c0 + (b.CORE - 1) / 2, cy0 + r0 + (b.CORE - 1) / 2])
    tile = min(b._tiles(out), key=lambda t: np.hypot(t["left"] + 69.5 - core_raw[0], t["bottom"] + 69.5 - core_raw[1]))
    grid = np.load(out / "grids.npy")[tile["k"]]
    tess = b.s19.tess_positions(out, b.SECTOR, times)
    tess0 = b.s19.tess_positions(out, b.SECTOR, np.array([t0]))[0]
    if kind == "grid":
        per_flux = 1.0 / float(b.centre_kernel(grid).sum())
        for col, row, factor, delta in b.grid_injections(c0, r0):
            pixel = np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            n_inj = b._unit(*wcs.all_pix2world(pixel[None, :], 0)[0])
            track = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n_inj, delta, np.zeros(3)))
            cube = b.s19.inject(cube, grid, times, [track], factor * b.WD81_FLUX * per_flux)
    if kind == "reverse":
        times, cube = 2.0 * t0 - times[::-1], cube[::-1].copy()
        tess = b.s19.tess_positions(out, b.SECTOR, times)
    residual, variance = b.stage3_background(cube, times, b.BACKGROUND3)
    ok = np.isfinite(residual) & np.isfinite(variance) & (variance > 0)
    inverse = np.where(ok, 1.0 / np.where(ok, variance, 1.0), 0.0)
    weighted = np.where(ok, residual, 0.0) * inverse
    east, north = b.s19._tangent(n0)
    kernel = b.centre_kernel(grid)[1 : 1 + STAMP, 1 : 1 + STAMP]
    epsf_sigma = fit_gaussian(kernel, np.ones_like(kernel))[0]
    rows = []
    for group, col, row, delta, ve, vn, score, _factor in items:
        if kind == "grid":
            pixel = np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            n_inj = b._unit(*wcs.all_pix2world(pixel[None, :], 0)[0])
            pix = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n_inj, delta, np.zeros(3)))
            xs, ys = np.rint(pix[:, 0]).astype(int), np.rint(pix[:, 1]).astype(int)
        else:
            pix = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n0, delta, ve * east + vn * north))
            shifts = np.rint(pix - centre).astype(int)
            xs, ys = col - c0 - sx0 + shifts[:, 0], row - r0 - sy0 + shifts[:, 1]
        stamp, var, bins = gather(inverse, weighted, xs, ys)
        sigma, error, offset = fit_gaussian(stamp, var)
        rows.append(
            (
                group,
                f"{i},{j}",
                "reverse" if kind == "reverse" else "forward",
                col,
                row,
                delta,
                score,
                sigma,
                error,
                epsf_chi2(stamp, var, kernel),
                offset,
                epsf_sigma,
                bins,
            )
        )
    return rows, time.time() - started, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def tasks(binned: Path, out: Path, evidence: Path) -> list[Task]:
    record = json.loads((binned / "bins.json").read_text())
    c0, r0 = record["columns"][0], record["rows"][0]
    stage = evidence / "blind-s19-ccd-stage3"
    grid_rows = [line.split("\t") for line in (stage / "injections-grid.tsv").read_text().splitlines()[1:]]
    known = {(c, r, f, d) for c, r, f, d in b.grid_injections(c0, r0)}
    by_core: dict[tuple[int, int], list[tuple[Any, ...]]] = {}
    for column, row, factor, delta, peak, _ in grid_rows:
        if not SCORE_LOW <= float(peak) <= SCORE_HIGH:
            continue
        key = (int(column), int(row), float(factor), float(delta))
        if key not in known:
            raise SystemExit(f"injection row {key} matches no grid injection")
        core = ((key[0] - c0) // b.CORE, (key[1] - r0) // b.CORE)
        by_core.setdefault(core, []).append(("injection", key[0], key[1], key[3], 0.0, 0.0, float(peak), key[2]))
    reverse: dict[tuple[int, int], tuple[Any, ...]] = {}
    with gzip.open(stage / "peaks-reverse.tsv.gz", "rt") as handle:
        for line in handle.read().splitlines()[1:]:
            f = line.split("\t")
            if f[2] == "snr" and f[1] == "1":
                i, j = (int(v) for v in f[0].split(","))
                reverse[(i, j)] = (
                    "null",
                    int(f[4]),
                    int(f[5]),
                    float(f[6]),
                    float(f[7]),
                    float(f[8]),
                    float(f[3]),
                    0.0,
                )
    if len(reverse) != 64:
        raise SystemExit(f"{len(reverse)} rank-1 snr rows of peaks-reverse, expected 64")
    ci, cj, ccol, crow, cdelta, cve, cvn = CANDIDATE
    score = float("nan")
    with gzip.open(stage / "peaks-forward.tsv.gz", "rt") as handle:
        for line in handle.read().splitlines()[1:]:
            f = line.split("\t")
            if f[0] == f"{ci},{cj}" and f[2] == "snr" and (int(f[4]), int(f[5])) == (ccol, crow):
                score = float(f[3])
    out_tasks: list[Task] = [
        (str(binned), str(out), "forward", ci, cj, [("candidate", ccol, crow, cdelta, cve, cvn, score, 0.0)])
    ]
    out_tasks += [(str(binned), str(out), "grid", i, j, v) for (i, j), v in sorted(by_core.items())]
    out_tasks += [(str(binned), str(out), "reverse", i, j, [v]) for (i, j), v in sorted(reverse.items())]
    return out_tasks


def auc(high: np.ndarray, low: np.ndarray) -> float:
    """Mann-Whitney U of high over low divided by the size product; a tie counts one half."""
    diff = high[:, None] - low[None, :]
    return float((np.sum(diff > 0) + 0.5 * np.sum(diff == 0)) / (len(high) * len(low)))


def fmt(v: Any) -> str:
    return f"{v:.6g}" if isinstance(v, float) else str(v)


def summarize(rows: list[tuple[Any, ...]]) -> str:
    col = {name: k for k, name in enumerate(HEADER.split())}
    sig = {
        g: np.array([r[col["sigma"]] for r in rows if r[0] == g], dtype=float)
        for g in ("injection", "null", "candidate")
    }
    finite = {g: v[np.isfinite(v)] for g, v in sig.items()}
    eps = np.array([r[col["epsf_sigma"]] for r in rows if r[0] == "injection"], dtype=float)
    lines = [f"tracks: injection {len(sig['injection'])}, null {len(sig['null'])}, candidate {len(sig['candidate'])}"]
    lines.append(f"finite sigma: injection {len(finite['injection'])}, null {len(finite['null'])}")
    lines.append(f"AUC of sigma, injections over nulls: {auc(finite['injection'], finite['null']):.4f}")
    for group in ("injection", "null"):
        low, high = np.percentile(finite[group], [5, 95])
        lines.append(
            f"{group} median sigma {np.median(finite[group]):.4f}, central 90 percent [{low:.4f}, {high:.4f}] px"
        )
    lines.append(f"median noiseless ePSF sigma over the injection tiles: {np.median(eps):.4f} px")
    lines.append(f"candidate sigma {sig['candidate'][0]:.4f} px")
    return "\n".join(lines) + "\n"


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--limit")]
    limit = next((int(a.split("=")[1]) for a in sys.argv[1:] if a.startswith("--limit=")), None)
    if len(args) != 3:
        raise SystemExit(__doc__)
    binned, out, dest = (Path(a) for a in args)
    evidence = HERE
    work = tasks(binned, out, evidence)
    if limit is not None:
        work = work[:limit]
    results = parallel.ordered_map(run_task, work, min_items=1)
    rows: list[tuple[Any, ...]] = []
    for task, (part, seconds, rss) in zip(work, results, strict=True):
        print(f"{task[2]} {task[3]},{task[4]}: {seconds:.1f} s, peak RSS {rss / 1e6:.2f} GB", file=sys.stderr)
        rows += part
    order = {"injection": 0, "null": 1, "candidate": 2}
    rows.sort(key=lambda r: (order[r[0]], r[1], r[3], r[4]))
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "stamps.tsv").write_text(HEADER + "".join("\t".join(fmt(v) for v in r) + "\n" for r in rows))
    (dest / "summary.txt").write_text(summarize(rows))


if __name__ == "__main__":
    main()
