#!/usr/bin/env python3
"""Point-source shape step and forced amplitudes of the CCD 3 variant passes (PREDICTIONS-blind-s19-ccd3-variants.md,
Shape step, V-3 and V-5).

Usage (from this directory): python blind_s19_ccd3_shape.py BINNED OUT DEST [--variant V] [--limit=N], where BINNED and
OUT are the CCD 3 binned and stage 2 trees of blind_search_ccd.py, V is the stage 3 background (V2k30 by default) whose
admission folder blind-s19-ccd3/V/ names the tracks, and DEST receives stamps.tsv and summary.txt. --limit=N runs the
first N tasks of the work list (admitted peaks, then grid7 cores, then reversed maxima), for timing; it writes nothing a
record cites.

Another CCD: --ccd=N and --camera=N select it, --admitted=DIR names the admit3 output that holds its peak lists and
admission table, --injections=FILE an injections table of five columns (place, factor, distance, peak score) in
place of the one in DIR, and --faint injects the grid7 lattice at the factors of background-box-size. --recovered
adds, for each injection, the group recovered: the largest snr peak of DIR/peaks-grid7.tsv.gz within NEAR_IN pixels
of its place, stamped on that peak's trial track in the cube that carries the injections, which is how a forward
peak is stamped.

Each track gives one 9 by 9 stamp, made and fitted by the functions of blind_s19_shape.py: every grid7 injection
(stamped on its injected track rounded to whole pixels, in the forward cube that carries every grid7 injection, as
search3 grid7 builds it), the rank-1 snr peak of each core of peaks-reverse.tsv.gz (on its trial track in the
time-reversed cube) and every admitted forward peak of admission.tsv (forward cube, no injection). epsf_amplitude is
the amplitude of the weighted linear fit of amplitude and constant times the tile's ePSF samples, the fit whose
reduced chi-square is epsf_chi2. The probe takes no random input.
"""

from __future__ import annotations

import gzip
import json
import resource
import sys
import time
from pathlib import Path
from typing import Any

import blind_s19_shape as shp
import numpy as np
from astropy.io import fits

b = shp.b
parallel = shp.parallel
HERE = Path(__file__).resolve().parent
NULL_LIKE_SIGMA = 0.69
# The radius within which admit3 takes a peak as the peak of an injection.
NEAR_IN = 2.0
# The grid7 flux factors of background-box-size (FAINT of background_box_size.py).
FAINT = (0.55, 0.65, 0.75, 0.85)
GRID7_DEFAULT = b.GRID7_FACTORS
HEADER = shp.HEADER.rstrip("\n") + "\tfactor\trecovered_shell\tepsf_amplitude\n"
Task = tuple[Any, ...]


def epsf_amplitude(stamp: np.ndarray, variance: np.ndarray, kernel: np.ndarray) -> float:
    """The amplitude of epsf_chi2's weighted fit of amplitude and constant times the ePSF samples."""
    ok = np.isfinite(stamp) & np.isfinite(variance) & (variance > 0)
    if ok.sum() < 4:
        return np.nan
    root = 1.0 / np.sqrt(variance[ok])
    design = np.stack([kernel[ok], np.ones(int(ok.sum()))], axis=1) * root[:, None]
    return float(np.linalg.lstsq(design, stamp[ok] * root, rcond=None)[0][0])


def run_task(task: Task) -> tuple[list[tuple[Any, ...]], float, int]:
    """One core and cube direction under one background: the background once, then every track of the task."""
    started = time.time()
    binned, out, variant, kind, i, j, items, *setup = task
    ccd, camera, factors = setup or (3, 1, None)
    b.set_ccd(ccd)
    b.set_camera(camera)
    b.GRID7_FACTORS = GRID7_DEFAULT if factors is None else factors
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
    if kind == "grid7":
        per_flux = 1.0 / float(b.centre_kernel(grid).sum())
        for col, row, factor, delta in b.grid7_injections(c0, r0):
            pixel = np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            n_inj = b._unit(*wcs.all_pix2world(pixel[None, :], 0)[0])
            track = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n_inj, delta, np.zeros(3)))
            cube = b.s19.inject(cube, grid, times, [track], factor * b.GRID7_UNIT_FLUX * per_flux)
    if kind == "reverse":
        times, cube = 2.0 * t0 - times[::-1], cube[::-1].copy()
        tess = b.s19.tess_positions(out, b.SECTOR, times)
    residual, variance = b.stage3_background(cube, times, variant)
    ok = np.isfinite(residual) & np.isfinite(variance) & (variance > 0)
    inverse = np.where(ok, 1.0 / np.where(ok, variance, 1.0), 0.0)
    weighted = np.where(ok, residual, 0.0) * inverse
    east, north = b.s19._tangent(n0)
    kernel = b.centre_kernel(grid)[1 : 1 + shp.STAMP, 1 : 1 + shp.STAMP]
    epsf_sigma = shp.fit_gaussian(kernel, np.ones_like(kernel))[0]
    rows = []
    for group, col, row, delta, ve, vn, score, factor, recovered in items:
        if kind == "grid7" and group == "injection":
            pixel = np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            n_inj = b._unit(*wcs.all_pix2world(pixel[None, :], 0)[0])
            pix = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n_inj, delta, np.zeros(3)))
            xs, ys = np.rint(pix[:, 0]).astype(int), np.rint(pix[:, 1]).astype(int)
        else:
            pix = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n0, delta, ve * east + vn * north))
            shifts = np.rint(pix - centre).astype(int)
            xs, ys = col - c0 - sx0 + shifts[:, 0], row - r0 - sy0 + shifts[:, 1]
        stamp, var, bins = shp.gather(inverse, weighted, xs, ys)
        sigma, error, offset = shp.fit_gaussian(stamp, var)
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
                shp.epsf_chi2(stamp, var, kernel),
                offset,
                epsf_sigma,
                bins,
                factor,
                recovered,
                epsf_amplitude(stamp, var, kernel),
            )
        )
    return rows, time.time() - started, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def recovered_peaks(admitted: Path, places: list[tuple[int, int, float, float]]) -> list[tuple[Any, ...]]:
    """For each injection, its recovered item: the largest snr peak of the grid7 lists within NEAR_IN pixels. The
    peaks are indexed by cells of 2 pixels, so each place reads nine cells."""
    with gzip.open(admitted / "peaks-grid7.tsv.gz", "rt") as handle:
        peaks = [line.split("\t") for line in handle.read().splitlines()[1:]]
    cells: dict[tuple[int, int], list[list[str]]] = {}
    for f in peaks:
        if f[2] == "snr":
            cells.setdefault((int(f[4]) // 2, int(f[5]) // 2), []).append(f)
    items = []
    for column, row, factor, _delta in places:
        i, j = column // 2, row // 2
        near = [
            f
            for a in (i - 1, i, i + 1)
            for b in (j - 1, j, j + 1)
            for f in cells.get((a, b), [])
            if np.hypot(int(f[4]) - column, int(f[5]) - row) <= NEAR_IN
        ]
        if near:
            f = max(near, key=lambda f: float(f[3]))
            items.append(
                ("recovered", int(f[4]), int(f[5]), float(f[6]), float(f[7]), float(f[8]), float(f[3]), factor, True)
            )
    return items


def tasks(
    binned: Path,
    out: Path,
    variant: str,
    admitted: Path,
    setup: tuple[Any, ...] = (),
    injections: Path | None = None,
    recovered: bool = False,
) -> list[Task]:
    """Every grid7 track by core, the rank-1 reversed peak of each core, and every admitted forward peak; with
    recovered, the recovered peak of each injection as well. setup, the CCD, camera and grid7 factors, rides on every
    task."""
    record = json.loads((binned / "bins.json").read_text())
    c0, r0 = record["columns"][0], record["rows"][0]
    known = {(c, r, float(f), float(d)) for c, r, f, d in b.grid7_injections(c0, r0)}
    seen: list[tuple[int, int, float, float]] = []
    by_core: dict[tuple[int, int], list[tuple[Any, ...]]] = {}
    for line in (injections or admitted / "injections-grid7.tsv").read_text().splitlines()[1:]:
        cells = line.split("\t")
        if len(cells) == 5:
            column, row, factor, delta, peak_shell = cells
            recovered_shell = str(float(peak_shell) > 0.0)
        else:
            column, row, factor, delta, _shell, peak_shell, _peak, recovered_shell, _single = cells
        key = (int(column), int(row), float(factor), float(delta))
        if key not in known:
            raise SystemExit(f"grid7 row {key} matches no grid7 injection")
        seen.append(key)
        core = ((key[0] - c0) // b.CORE, (key[1] - r0) // b.CORE)
        by_core.setdefault(core, []).append(
            ("injection", key[0], key[1], key[3], 0.0, 0.0, float(peak_shell), key[2], recovered_shell == "True")
        )
    if len(seen) != len(set(seen)) or set(seen) != known:
        raise SystemExit(f"{len(seen)} grid7 rows, {len(set(seen))} distinct, expected each of {len(known)} once")
    if recovered:
        for item in recovered_peaks(admitted, seen):
            core = ((item[1] - c0) // b.CORE, (item[2] - r0) // b.CORE)
            if core not in by_core:
                raise SystemExit(f"the recovered peak at ({item[1]}, {item[2]}) lies in a core without an injection")
            by_core[core].append(item)
    reverse: dict[tuple[int, int], tuple[Any, ...]] = {}
    with gzip.open(admitted / "peaks-reverse.tsv.gz", "rt") as handle:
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
                    False,
                )
    if len(reverse) != 64:
        raise SystemExit(f"{len(reverse)} rank-1 snr rows of peaks-reverse, expected 64")
    forward: dict[tuple[int, int], list[tuple[Any, ...]]] = {}
    for line in (admitted / "admission.tsv").read_text().splitlines()[1:]:
        f = line.split("\t")
        i, j = (int(v) for v in f[0].split(","))
        forward.setdefault((i, j), []).append(
            ("candidate", int(f[1]), int(f[2]), float(f[5]), float(f[6]), float(f[7]), float(f[3]), 0.0, False)
        )
    head = (str(binned), str(out), variant)
    work: list[Task] = [(*head, "forward", i, j, v, *setup) for (i, j), v in sorted(forward.items())]
    work += [(*head, "grid7", i, j, v, *setup) for (i, j), v in sorted(by_core.items())]
    work += [(*head, "reverse", i, j, [v], *setup) for (i, j), v in sorted(reverse.items())]
    return work


def summarize(rows: list[tuple[Any, ...]], listed: bool = False) -> str:
    """The summary of a stamps table. listed says that the flag of an injection row marks a listed peak, as a
    five-column injections table gives it, where the nine-column table of admit3 marks a peak above the null."""
    col = {name: k for k, name in enumerate(HEADER.split())}
    flag = "listed" if listed else "recovered"

    def values(group: str, name: str, keep=lambda r: True) -> np.ndarray:
        return np.array([r[col[name]] for r in rows if r[0] == group and keep(r)], dtype=float)

    recovered = values("injection", "sigma", lambda r: r[col["recovered_shell"]])
    nulls = values("null", "sigma")
    lines = [f"tracks: injection {len(values('injection', 'sigma'))} ({flag} {len(recovered)}), null {len(nulls)}"]
    for name, sig in (("null", nulls), (f"{flag} injection", recovered)):
        finite = sig[np.isfinite(sig)]
        share = float(np.mean(finite > NULL_LIKE_SIGMA)) if len(finite) else float("nan")
        lines.append(f"{name}: {len(finite)} finite sigma, null-like (sigma > {NULL_LIKE_SIGMA}) {share:.3f}")
    per_unit = {}
    for delta in (33.0, 80.0):
        amp = values("injection", "epsf_amplitude", lambda r, d=delta: r[col["distance_au"]] == d)
        factor = values("injection", "factor", lambda r, d=delta: r[col["distance_au"]] == d)
        ratio = (amp / factor)[np.isfinite(amp)]
        per_unit[delta] = float(np.median(ratio)) if len(ratio) else float("nan")
        lines.append(
            f"median epsf_amplitude per unit factor at {delta:g} au: {per_unit[delta]:.6g} ({len(amp)} copies)"
        )
    lines.append(f"ratio 80 au over 33 au: {per_unit[80.0] / per_unit[33.0]:.4f}")
    for r in rows:
        if r[0] == "candidate":
            where = f"{r[col['core']]} ({r[col['column']]}, {r[col['row']]}) {r[col['distance_au']]} au"
            fit = f"sigma {r[col['sigma']]:.4f}, epsf_chi2 {r[col['epsf_chi2']]:.3f}"
            lines.append(f"candidate {where}: {fit}, offset {r[col['centroid_offset']]:.3f}")
    return "\n".join(lines) + "\n"


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    limit = next((int(a.split("=")[1]) for a in sys.argv[1:] if a.startswith("--limit=")), None)
    variant = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--variant=")), "V2k30")

    def option(name: str) -> str | None:
        return next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith(f"--{name}=")), None)

    if len(args) != 3:
        raise SystemExit(__doc__)
    b.check_variant(variant)
    binned, out, dest = (Path(a) for a in args)
    factors = FAINT if "--faint" in sys.argv[1:] else None
    setup = (int(option("ccd") or 3), int(option("camera") or 1), factors)
    b.set_ccd(setup[0])
    b.set_camera(setup[1])
    b.GRID7_FACTORS = GRID7_DEFAULT if factors is None else factors
    b.check_field(binned)
    admitted = Path(option("admitted") or HERE / "blind-s19-ccd3" / variant)
    listed = option("injections")
    work = tasks(binned, out, variant, admitted, setup, Path(listed) if listed else None, "--recovered" in sys.argv[1:])
    if limit is not None:
        work = work[:limit]
    results = parallel.ordered_map(run_task, work, min_items=1)
    rows: list[tuple[Any, ...]] = []
    for task, (part, seconds, rss) in zip(work, results, strict=True):
        print(f"{variant} {task[3]} {task[4]},{task[5]}: {seconds:.1f} s, peak RSS {rss / 1e6:.2f} GB", file=sys.stderr)
        rows += part
    order = {"injection": 0, "null": 1, "candidate": 2, "recovered": 3}
    rows.sort(key=lambda r: (order[r[0]], r[1], r[3], r[4]))
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "stamps.tsv").write_text(HEADER + "".join("\t".join(shp.fmt(v) for v in r) + "\n" for r in rows))
    table = Path(listed) if listed else admitted / "injections-grid7.tsv"
    (dest / "summary.txt").write_text(summarize(rows, len(table.read_text().splitlines()[0].split("\t")) == 5))


if __name__ == "__main__":
    main()
