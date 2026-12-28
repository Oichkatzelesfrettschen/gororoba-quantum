"""Forced scores of the faint injections on their own tracks (PREDICTION.md, record 24).

Usage: python forced_track_scores.py run BINNED OUT TABLES RESULT --camera=C --ccd=N --sizes=15,9,7 [--control=RUN]
       python forced_track_scores.py table TABLES RESULT
       python forced_track_scores.py gain TABLES [--check]
       python forced_track_scores.py maxima BINNED OUT RUN RESULT --camera=C --ccd=N --mode=reverse|forward
       python forced_track_scores.py segments TABLES RESULT...

A peak list gives an injection the largest listed peak within NEAR_IN pixels of its place, so a score exists only
where the list reaches and the match holds. run reads the score at the place and on the track the injection was
given: for every core of the grid7 pass of blind_search_ccd.py at each size, it prepares the core as the search
does, takes the empirical null of the search, and sums the score, flux and weight images along the injected track at
the injected pixel. Each injection is also read on the same track at a pixel DISPLACED away, where no source lies
(kind displaced), and, where RUN holds the core file of that pass, the largest snr row of the file is read at its
pixel and trial track (the control: the read must return the printed value). run appends one JSON line a core and
size to RESULT and skips a core and size that RESULT holds. BINNED and OUT are the arguments of the search and
TABLES the retained tables of the CCD. The background runs on the card; the sums along a track run on the host.

table writes TABLES/forced-tracks.tsv and TABLES/forced-track-controls.tsv from RESULT. gain writes
TABLES/forced-track-gain.tsv, the net gain of record 20 between sizes with forced snr in place of the peak score,
and TABLES/forced-track-summary.tsv, and three tables read after the result: forced-track-terms.tsv (the net gain
read apart into the terms of the snr, the reversed maxima and the listed peaks), forced-track-excess.tsv (the
listed peak over the forced read by band of snr) and forced-track-slots.tsv (the displaced reads by offset and
place in the core); --check compares all five with the recomputation. The net gain of a core is the
mean over its injections of ln(snr_a / snr_b) less ln(R_a / R_b), R the largest reversed peak of the core at each
size, over the injections whose two forced snr are positive and average FLOOR or more: the floor reads both sizes
alike, so it selects on neither. The linear gain is the mean of snr_a / R_a - snr_b / R_b over every injection.
The segments of a track are the thirds, by count of bins, of each of the two orbits.

maxima reads, for every core of the reversed or the forward pass at 15 by 15, the largest snr row of the core file
of RUN on its trial track under the preparation of that pass (kind reverse or forward): the read must return the
printed value, and it adds the score, flux and weight of the peak by segment. A reversed pass runs the bins
backward, so its segments are put back in time order. segments writes TABLES/forced-segments.tsv from the lines
of maxima and of a run at 15 by 15: one row a read with the sum of the score image in each segment.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import background_box_size as bbs  # noqa: E402
import forced_injection_scores as fis  # noqa: E402

FLOOR = 3.0
PARTS = 3
# Offsets tried in order for the displaced read: a quarter of a core and more from the injection.
DISPLACED = ((64, 64), (-64, 64), (64, -64), (-64, -64), (96, 0), (0, 96), (-96, 0), (0, -96))
# The least distance of a displaced pixel from every injection of its core.
CLEAR = 40.0
SEGMENTS = 2 * PARTS
COLUMNS = (
    *bbs.KEY,
    "box_px",
    "core",
    "kind",
    "read_column",
    "read_row",
    "covered",
    "snr",
    "robust",
    "null_mean",
    "null_scale",
    "flux",
    "flux_error",
    *(f"flux_{k}" for k in range(1, SEGMENTS + 1)),
    *(f"error_{k}" for k in range(1, SEGMENTS + 1)),
)
CONTROL_COLUMNS = ("box_px", "core", "column", "row", "printed", "read", "difference")
GAIN_COLUMNS = (
    "box_px",
    "against_px",
    "cores",
    "injections",
    "net_gain",
    "error",
    "t",
    "linear_gain",
    "linear_error",
    "linear_t",
)
SUMMARY_COLUMNS = ("box_px", "statistic", "value")
TERM_COLUMNS = ("box_px", "against_px", "term", "cores", "mean", "error", "t")
EXCESS_COLUMNS = ("box_px", "snr_from", "snr_to", "cells", "mean_forced", "mean_excess", "twice_their_product")
SLOT_COLUMNS = ("box_px", "offset_columns", "offset_rows", "place_column", "place_row", "reads", "mean_snr", "error")
# The terms of ln(snr_a / snr_b) that forced-track-terms.tsv reads apart, and its two other rows.
SNR_TERMS = ("score before the null", "flux over its error", "null scale", "snr")
REVERSED, LISTED = "largest reversed peak of the core", "listed peak less forced read"
BANDS = ((4.0, 5.5), (5.5, 6.5), (6.5, 8.0), (8.0, 10.0), (10.0, 15.0))
SEGMENT_COLUMNS = (
    "kind",
    "core",
    "column",
    "row",
    "delta_au",
    "printed",
    "snr",
    "robust",
    "null_scale",
    "flux",
    "flux_error",
    *(f"flux_{k}" for k in range(1, SEGMENTS + 1)),
    *(f"error_{k}" for k in range(1, SEGMENTS + 1)),
    *(f"score_{k}" for k in range(1, SEGMENTS + 1)),
)
# A flux of the prepared images is of order 1e-6 and a score sum of order 1e6, so these columns are written with
# exponents.
FLUX_COLUMNS = frozenset(c for c in SEGMENT_COLUMNS if c.startswith(("flux", "error_", "score_")))
Rows = list[dict[str, str]]


class Frame(NamedTuple):
    """The cube of a core as prepare_core cuts it: its WCS, bins and spacecraft positions, and its first raw pixel."""

    wcs: Any
    times: np.ndarray
    t0: float
    tess: np.ndarray
    tess0: np.ndarray
    left: int
    bottom: int


def segments(count: int, split: int) -> list[np.ndarray]:
    """The bins of each third of the two orbits, in time order."""
    bins = np.arange(count)
    return [part for a, e in ((0, split), (split, count)) for part in np.array_split(bins[a:e], PARTS)]


def track_sums(images: tuple[np.ndarray, ...], shifts: np.ndarray, y: int, x: int, split: int) -> np.ndarray:
    """Sum over the bins of each segment of each image at (y + dy, x + dx), zero outside the frame and where the
    image is not finite, as GpuStack.stack sums: one row an image, one column a segment."""
    count, height, width = images[0].shape
    ys, xs = y + shifts[:, 1], x + shifts[:, 0]
    inside = (ys >= 0) & (ys < height) & (xs >= 0) & (xs < width)
    bins = np.arange(count)[inside]
    out = np.zeros((len(images), SEGMENTS))
    for a, image in enumerate(images):
        values = np.zeros(count)
        values[inside] = np.nan_to_num(image[bins, ys[inside], xs[inside]], nan=0.0, posinf=0.0, neginf=0.0)
        out[a] = [values[part].sum() for part in segments(count, split)]
    return out


def score(sums: np.ndarray, kappa: float, min_cover: float, null: tuple[float, float]) -> dict[str, Any]:
    """The cells of one read from its sums of u, f, w and support by segment and the null mean and scale there."""
    u, f, w, support = sums.sum(axis=1)
    covered = bool(support >= min_cover and w > 0)
    robust = float(u / math.sqrt(kappa * w)) if w > 0 else math.nan
    parts = [
        (float(a / b), float(b**-0.5)) if b > 0 else (math.nan, math.nan) for a, b in zip(sums[1], sums[2], strict=True)
    ]
    return {
        "covered": covered,
        "robust": robust,
        "snr": (robust - null[0]) / null[1] if covered and null[1] > 0 else math.nan,
        "null_mean": null[0],
        "null_scale": null[1],
        "flux": float(f / w) if w > 0 else math.nan,
        "flux_error": float(w**-0.5) if w > 0 else math.nan,
        "segment_flux": [p[0] for p in parts],
        "segment_error": [p[1] for p in parts],
        "segment_score": [float(v) for v in sums[0]],
    }


def displaced(
    place: tuple[int, int], others: list[tuple[int, int]], window: tuple[int, int, int, int]
) -> tuple[int, int]:
    """The first pixel of DISPLACED from place that lies in the window (first row, end row, first column, end
    column) and CLEAR pixels or more from every injection of the core."""
    for dx, dy in DISPLACED:
        x, y = place[0] + dx, place[1] + dy
        if window[0] <= y < window[1] and window[2] <= x < window[3]:
            if all(math.hypot(x - a, y - b) >= CLEAR for a, b in others):
                return x, y
    raise SystemExit(f"no displaced pixel for the injection at {place}")


def frame_of(engine: Any, binned: Path, out: Path, i: int, j: int) -> Frame:
    from astropy.io import fits

    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    _, _, sx0, sx1, sy0, sy1 = engine.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    times = np.load(binned / "time.npy")
    whole = engine.frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    wcs = whole.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    t0 = 0.5 * (times[0] + times[-1])
    tess = engine.s19.tess_positions(out, engine.SECTOR, times)
    tess0 = engine.s19.tess_positions(out, engine.SECTOR, np.array([t0]))[0]
    return Frame(wcs, times, t0, tess, tess0, c0 + sx0, r0 + sy0)


def injected_shifts(engine: Any, frame: Frame, column: int, row: int, delta: float) -> np.ndarray:
    """The whole-pixel shifts of the track that prepare_core injects at a raw pixel and distance, from that pixel."""
    pixel = np.array([column - frame.left, row - frame.bottom], dtype=float)
    n = engine._unit(*frame.wcs.all_pix2world(pixel[None, :], 0)[0])
    radec = engine.apparent_radec(frame.times, frame.tess, frame.t0, frame.tess0, n, delta, np.zeros(3))
    return np.rint(engine.s19.track_pixels(frame.wcs, radec) - pixel).astype(int)


def control_row(path: Path) -> dict[str, str] | None:
    rows = [r for r in bbs.read(path) if r["statistic"] == "snr"] if path.exists() else []
    return max(rows, key=lambda r: float(r["value"])) if rows else None


class Core(NamedTuple):
    prep: Any
    frame: Frame
    window: tuple[int, int, int, int]
    read: Callable[[np.ndarray, int, int], dict[str, Any]]


def open_core(engine: Any, binned: Path, out: Path, mode: str, variant: str, i: int, j: int) -> Core:
    """The prepared core of a pass with the empirical null of the search, and the read of a track at a pixel."""
    prep = engine.prepare_core(binned, out, mode, i, j, detector="stage3", variant=variant)
    kappa = engine.huber_kappa()
    min_cover = engine.s19.MIN_COVERAGE * len(prep.times)
    support = (prep.w > 0).astype(np.float64)
    gpu = engine.GpuStack(prep.u, prep.f, prep.w, support, prep.split, prep.pad)
    seed = engine.CCD3_NULL_TRACK_SEED if engine.CCD == 3 else engine.NULL_TRACK_SEED
    trial_shifts = [shifts for *_, shifts in prep.trials]
    null_mean, null_scale = engine.empirical_null(gpu, trial_shifts, prep.window, kappa, min_cover, seed=seed)
    del gpu
    engine.release_gpu()
    images = (prep.u, prep.f, prep.w, support)
    y0, y1, x0, x1 = prep.window
    frame = frame_of(engine, binned, out, i, j)
    if (frame.left + x0, frame.bottom + y0) != (prep.column0, prep.row0):
        raise SystemExit(f"core {i},{j}: the frame of the driver is not that of prepare_core")
    window = (prep.row0, prep.row0 + y1 - y0, prep.column0, prep.column0 + x1 - x0)

    def read(shifts: np.ndarray, column: int, row: int) -> dict[str, Any]:
        y, x = row - frame.bottom, column - frame.left
        null = (float(null_mean[y - y0, x - x0]), float(null_scale[y - y0, x - x0]))
        cells = score(track_sums(images, shifts, y, x, prep.split), kappa, min_cover, null)
        return {**cells, "read_column": column, "read_row": row}

    return Core(prep, frame, window, read)


def trial_of(prep: Any, printed: dict[str, str], core: str) -> np.ndarray:
    """The shifts of the one trial track that a row of a core file names by its distance and velocity."""
    east, north = float(printed["v_east_au_day"]), float(printed["v_north_au_day"])
    near = [
        shifts
        for delta, v, shifts in prep.trials
        if abs(delta - float(printed["delta_au"])) < 6e-4
        and math.isclose(float(v @ prep.east), east, rel_tol=2e-6, abs_tol=1e-12)
        and math.isclose(float(v @ prep.north), north, rel_tol=2e-6, abs_tol=1e-12)
    ]
    if len(near) != 1:
        raise SystemExit(f"core {core}: {len(near)} trial tracks match the row of the core file")
    return near[0]


def run_core(
    engine: Any, binned: Path, out: Path, places: Rows, size: int, i: int, j: int, control: Path | None
) -> dict[str, Any]:
    started = time.perf_counter()
    variant = fis.variant_of(size)
    core = open_core(engine, binned, out, "grid7", variant, i, j)
    mine = [(int(p["column"]), int(p["row"])) for p in places]
    rows: list[dict[str, Any]] = []
    for place in places:
        column, row = int(place["column"]), int(place["row"])
        shifts = injected_shifts(engine, core.frame, column, row, float(place["delta_au"]))
        key = {k: place[k] for k in bbs.KEY}
        rows.append({**key, "kind": "injected", **core.read(shifts, column, row)})
        rows.append({**key, "kind": "displaced", **core.read(shifts, *displaced((column, row), mine, core.window))})
    found: dict[str, Any] = {"size": size, "core": f"{i},{j}", "rows": rows, "control": None}
    printed = control_row(control / f"search3-{variant}-grid7" / f"core-{i}-{j}.tsv") if control else None
    if printed:
        cells = core.read(trial_of(core.prep, printed, f"{i},{j}"), int(printed["column"]), int(printed["row"]))
        found["control"] = {
            "column": printed["column"],
            "row": printed["row"],
            "printed": printed["value"],
            "read": cells["snr"],
        }
    found["seconds"] = round(time.perf_counter() - started, 1)
    return found


def in_time_order(cells: dict[str, Any], mode: str) -> dict[str, Any]:
    """The cells of a read with its segments in time order: the reversed pass runs the bins backward."""
    if mode != "reverse":
        return cells
    return {**cells, **{name: cells[name][::-1] for name in ("segment_flux", "segment_error", "segment_score")}}


def maxima_core(engine: Any, binned: Path, out: Path, run_folder: Path, mode: str, i: int, j: int) -> dict[str, Any]:
    """The largest snr row of the core file of a pass, read on its trial track with its segments in time order."""
    started = time.perf_counter()
    variant = fis.variant_of(bbs.REFERENCE)
    printed = control_row(run_folder / f"search3-{variant}-{mode}" / f"core-{i}-{j}.tsv")
    if printed is None:
        raise SystemExit(f"core {i},{j}: the {mode} pass of {run_folder} holds no snr row")
    core = open_core(engine, binned, out, mode, variant, i, j)
    read = core.read(trial_of(core.prep, printed, f"{i},{j}"), int(printed["column"]), int(printed["row"]))
    cells = in_time_order(read, mode)
    row = {"column": printed["column"], "row": printed["row"], "delta_au": printed["delta_au"], "kind": mode}
    row |= {"printed": printed["value"], **cells}
    return {"mode": mode, "core": f"{i},{j}", "rows": [row], "seconds": round(time.perf_counter() - started, 1)}


def maxima(args: list[str]) -> None:
    options = dict(a[2:].split("=", 1) for a in args if a.startswith("--"))
    binned, out, run_folder, result = (Path(a) for a in args if not a.startswith("--"))
    if set(options) - {"camera", "ccd", "mode", "cores"} or not {"camera", "ccd", "mode"} <= set(options):
        raise SystemExit(__doc__)
    if options["mode"] not in ("reverse", "forward"):
        raise SystemExit("--mode is reverse or forward")
    sys.path.insert(0, str(HERE.parent))
    import blind_search_ccd as engine

    engine.set_camera(options["camera"])
    engine.set_ccd(options["ccd"])
    done = (
        {(r["mode"], r["core"]) for r in map(json.loads, result.read_text().splitlines())} if result.exists() else set()
    )
    wanted = {tuple(map(int, c.split(","))) for c in options["cores"].split(";")} if "cores" in options else None
    for j in range(8):
        for i in range(8):
            if (options["mode"], f"{i},{j}") in done or (wanted is not None and (i, j) not in wanted):
                continue
            found = maxima_core(engine, binned, out, run_folder, options["mode"], i, j)
            with result.open("a") as handle:
                handle.write(json.dumps(found) + "\n")
            print(options["mode"], found["core"], found["seconds"], "s", flush=True)


def run(args: list[str]) -> None:
    options = dict(a[2:].split("=", 1) for a in args if a.startswith("--"))
    binned, out, tables, result = (Path(a) for a in args if not a.startswith("--"))
    if set(options) - {"camera", "ccd", "sizes", "control", "cores"} or not {"camera", "ccd", "sizes"} <= set(options):
        raise SystemExit(__doc__)
    sys.path.insert(0, str(HERE.parent))
    import blind_search_ccd as engine

    engine.set_camera(options["camera"])
    engine.set_ccd(options["ccd"])
    if len(engine.GRID7_FACTORS) != len(bbs.FAINT):
        raise SystemExit("the grid7 lattice holds another number of factors")
    engine.GRID7_FACTORS = bbs.FAINT
    sizes = bbs.rule_sizes(tables)
    record = json.loads((binned / "bins.json").read_text())
    lattice = {(c, r, f, d) for c, r, f, d in engine.grid7_injections(record["columns"][0], record["rows"][0])}
    done = (
        {(r["size"], r["core"]) for r in map(json.loads, result.read_text().splitlines())} if result.exists() else set()
    )
    wanted = {tuple(map(int, c.split(","))) for c in options["cores"].split(";")} if "cores" in options else None
    for size in (int(s) for s in options["sizes"].split(",")):
        places = sizes[size].injections
        listed = {(int(p["column"]), int(p["row"]), float(p[bbs.KEY[2]]), float(p["delta_au"])) for p in places}
        if listed != lattice:
            raise SystemExit(f"the injections table at {size} is not the grid7 lattice of the engine")
        for j in range(8):
            for i in range(8):
                if (size, f"{i},{j}") in done or (wanted is not None and (i, j) not in wanted):
                    continue
                core = [p for p in places if bbs.core_of(p["column"], p["row"]) == f"{i},{j}"]
                found = run_core(
                    engine, binned, out, core, size, i, j, Path(options["control"]) if "control" in options else None
                )
                with result.open("a") as handle:
                    handle.write(json.dumps(found) + "\n")
                print(size, found["core"], found["seconds"], "s", flush=True)


def cell(value: Any, exponent: bool = False) -> str:
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        if math.isnan(value):
            return "nan"
        return f"{value:.6e}" if exponent else f"{value:.4f}"
    return str(value)


def table(result: Path) -> dict[str, str]:
    records = sorted(map(json.loads, result.read_text().splitlines()), key=lambda r: (r["size"], r["core"]))
    if len({(r["size"], r["core"]) for r in records}) != len(records):
        raise SystemExit("a core and size is read twice")
    lines, controls = ["\t".join(COLUMNS)], ["\t".join(CONTROL_COLUMNS)]
    for record in records:
        for row in record["rows"]:
            flat = {**row, "box_px": record["size"], "core": record["core"]}
            for k in range(SEGMENTS):
                flat[f"flux_{k + 1}"], flat[f"error_{k + 1}"] = row["segment_flux"][k], row["segment_error"][k]
            lines.append("\t".join(cell(flat[c], c in FLUX_COLUMNS) for c in COLUMNS))
        control = record["control"]
        if control:
            gap = control["read"] - float(control["printed"])
            cells = (record["size"], record["core"], control["column"], control["row"], control["printed"])
            controls.append("\t".join((*map(str, cells), f"{control['read']:.4f}", f"{gap:+.4f}")))
    return {"forced-tracks.tsv": "\n".join(lines) + "\n", "forced-track-controls.tsv": "\n".join(controls) + "\n"}


def segment_table(results: list[Path]) -> str:
    """One row a read at the reference size, from the lines of maxima and of run, with the score by segment."""
    lines, seen = ["\t".join(SEGMENT_COLUMNS)], set()
    records = [json.loads(line) for path in results for line in path.read_text().splitlines()]
    order = {"reverse": 0, "forward": 1, "injected": 2, "displaced": 3}
    rows = []
    for record in records:
        if record.get("size", bbs.REFERENCE) != bbs.REFERENCE:
            continue
        for row in record["rows"]:
            flat = {**row, "core": record["core"], "printed": row.get("printed", "-")}
            for k in range(SEGMENTS):
                flat[f"flux_{k + 1}"], flat[f"error_{k + 1}"] = row["segment_flux"][k], row["segment_error"][k]
                flat[f"score_{k + 1}"] = row["segment_score"][k]
            key = (order[row["kind"]], record["core"], int(row["column"]), int(row["row"]), str(row["delta_au"]))
            if key in seen:
                raise SystemExit(f"a read is held twice: {key}")
            seen.add(key)
            rows.append((key, "\t".join(cell(flat[c], c in FLUX_COLUMNS) for c in SEGMENT_COLUMNS)))
    return "\n".join(lines + [text for _, text in sorted(rows)]) + "\n"


def forced(rows: Rows, size: int, kind: str) -> dict[tuple[str, ...], float]:
    found = {
        tuple(r[k] for k in bbs.KEY): float(r["snr"]) for r in rows if int(r["box_px"]) == size and r["kind"] == kind
    }
    if not found:
        raise SystemExit(f"no {kind} read at {size}")
    return found


def gains(
    a: dict[tuple[str, ...], float], b: dict[tuple[str, ...], float], top: dict[str, float], floor: dict[str, float]
) -> tuple[list[float], int, list[float]]:
    """Net gain by core over the pairs at FLOOR and more, the count of such pairs, and the linear gain by core over
    every pair with two finite reads."""
    if a.keys() != b.keys():
        raise SystemExit("two sizes read other injections")
    nets: dict[str, list[float]] = {}
    lines: dict[str, list[float]] = {}
    for key in sorted(a):
        core = bbs.core_of(key[0], key[1])
        if math.isnan(a[key]) or math.isnan(b[key]):
            continue
        lines.setdefault(core, []).append(a[key] / top[core] - b[key] / floor[core])
        if a[key] > 0.0 and b[key] > 0.0 and 0.5 * (a[key] + b[key]) >= FLOOR:
            nets.setdefault(core, []).append(math.log(a[key] / b[key]) - math.log(top[core] / floor[core]))
    count = sum(len(v) for v in nets.values())
    return (
        [sum(v) / len(v) for _, v in sorted(nets.items())],
        count,
        [sum(v) / len(v) for _, v in sorted(lines.items())],
    )


def term_values(row: dict[str, str]) -> tuple[float, ...]:
    """The cells of a read in the order of SNR_TERMS."""
    return (
        float(row["robust"]),
        float(row["flux"]) / float(row["flux_error"]),
        float(row["null_scale"]),
        float(row["snr"]),
    )


def terms(
    rows: Rows,
    sizes: tuple[int, int],
    maxima: tuple[dict[str, float], dict[str, float]],
    held: tuple[dict[tuple[str, ...], float], dict[tuple[str, ...], float]],
) -> list[tuple[str, ...]]:
    """Over the pairs of the net gain, the mean by core of the log ratio of each term of the snr between two sizes,
    of the log ratio of the core's largest reversed peak, and of the log ratio of the listed peaks less that of
    the forced reads. The snr row less the reversed row is the net gain."""
    cells = {(int(r["box_px"]), tuple(r[k] for k in bbs.KEY)): r for r in rows if r["kind"] == "injected"}
    found: dict[str, dict[str, list[float]]] = {name: {} for name in (*SNR_TERMS, REVERSED, LISTED)}
    for key in sorted(k for size, k in cells if size == sizes[0]):
        a, b = term_values(cells[sizes[0], key]), term_values(cells[sizes[1], key])
        if not (a[3] > 0.0 and b[3] > 0.0 and 0.5 * (a[3] + b[3]) >= FLOOR):
            continue
        core = bbs.core_of(key[0], key[1])
        for name, top, floor in zip(SNR_TERMS, a, b, strict=True):
            if top > 0.0 and floor > 0.0:
                found[name].setdefault(core, []).append(math.log(top / floor))
        found[REVERSED][core] = [math.log(maxima[0][core] / maxima[1][core])]
        if held[0][key] > 0.0 and held[1][key] > 0.0:
            found[LISTED].setdefault(core, []).append(math.log(held[0][key] / held[1][key]) - math.log(a[3] / b[3]))
    lines: list[tuple[str, ...]] = []
    for name, cores in found.items():
        mean, error = bbs.mean_error([sum(v) / len(v) for _, v in sorted(cores.items())])
        tail = (f"{mean:+.4f}", f"{error:.4f}", f"{bbs.student(mean, error):+.2f}")
        lines.append((str(sizes[0]), str(sizes[1]), name, str(len(cores)), *tail))
    return lines


def excess(mine: dict[tuple[str, ...], float], held: dict[tuple[str, ...], float], size: int) -> list[tuple[str, ...]]:
    """By band of the forced snr: the mean excess of the listed peak over the forced read, and twice the product of
    that excess and the mean forced snr, which is the count of fitted dimensions where a peak is the maximum of a
    smooth score field about a source."""
    lines: list[tuple[str, ...]] = []
    for low, high in BANDS:
        pairs = [(mine[k], held[k] - mine[k]) for k in mine if held[k] > 0.0 and low <= mine[k] < high]
        head = (str(size), f"{low:g}", f"{high:g}", str(len(pairs)))
        if len(pairs) < 2:
            lines.append((*head, "nan", "nan", "nan"))
            continue
        forced_mean, over = statistics.fmean(p[0] for p in pairs), statistics.fmean(p[1] for p in pairs)
        lines.append((*head, f"{forced_mean:.3f}", f"{over:+.3f}", f"{2.0 * forced_mean * over:.2f}"))
    return lines


def slots(rows: Rows, size: int) -> list[tuple[str, ...]]:
    """The displaced reads of a size by their offset from the injection and the place of the injection in its
    core."""
    found: dict[tuple[int, ...], list[float]] = {}
    for row in rows:
        if row["kind"] != "displaced" or int(row["box_px"]) != size or math.isnan(float(row["snr"])):
            continue
        column, line = int(row["column"]), int(row["row"])
        offset = (int(row["read_column"]) - column, int(row["read_row"]) - line)
        place = ((column - bbs.FIRST_COLUMN) % bbs.CORE_PX, (line - bbs.FIRST_ROW) % bbs.CORE_PX)
        found.setdefault((*offset, *place), []).append(float(row["snr"]))
    lines: list[tuple[str, ...]] = []
    for key, values in sorted(found.items()):
        mean, error = bbs.mean_error(values)
        lines.append((str(size), *map(str, key), str(len(values)), f"{mean:+.4f}", f"{error:.4f}"))
    return lines


def gain(folder: Path) -> dict[str, str]:
    rows = bbs.read(folder / "forced-tracks.tsv")
    controls = bbs.read(folder / "forced-track-controls.tsv")
    tables = bbs.rule_sizes(folder)
    read = sorted({int(r["box_px"]) for r in rows}, reverse=True)
    maxima = {size: {r["core"]: float(r["value"]) for r in tables[size].cores} for size in read}
    lines = ["\t".join(GAIN_COLUMNS)]
    parts, over, places = ["\t".join(TERM_COLUMNS)], ["\t".join(EXCESS_COLUMNS)], ["\t".join(SLOT_COLUMNS)]
    listed = {size: bbs.scores(tables[size].injections) for size in read}
    for place, size in enumerate(read):
        over += ["\t".join(cells) for cells in excess(forced(rows, size, "injected"), listed[size], size)]
        places += ["\t".join(cells) for cells in slots(rows, size)]
        for against in read[:place]:
            pair = terms(rows, (size, against), (maxima[size], maxima[against]), (listed[size], listed[against]))
            parts += ["\t".join(cells) for cells in pair]
            nets, count, linear = gains(
                forced(rows, size, "injected"), forced(rows, against, "injected"), maxima[size], maxima[against]
            )
            (mean, error), (line, spread) = bbs.mean_error(nets), bbs.mean_error(linear)
            cells = (
                str(size),
                str(against),
                str(len(nets)),
                str(count),
                f"{mean:+.4f}",
                f"{error:.4f}",
                f"{bbs.student(mean, error):+.2f}",
            )
            lines.append("\t".join((*cells, f"{line:+.4f}", f"{spread:.4f}", f"{bbs.student(line, spread):+.2f}")))
    summary = ["\t".join(SUMMARY_COLUMNS)]
    for size in read:
        mine, away = forced(rows, size, "injected"), forced(rows, size, "displaced")
        held = listed[size]
        both = [(held[k], mine[k]) for k in mine if held[k] > 0.0 and not math.isnan(mine[k])]
        lone = [mine[k] for k in mine if not held[k] > 0.0 and not math.isnan(mine[k])]
        clear = [v for v in away.values() if not math.isnan(v)]
        gaps = [abs(float(r["difference"])) for r in controls if int(r["box_px"]) == size]
        facts: list[tuple[str, str]] = [
            ("injections read", str(len(mine))),
            ("injected reads without coverage", str(sum(math.isnan(v) for v in mine.values()))),
            ("displaced reads", str(len(clear))),
            ("displaced mean snr", f"{statistics.fmean(clear):+.4f}"),
            ("displaced spread of snr", f"{statistics.stdev(clear):.4f}"),
            ("cells with a retained score", str(len(both))),
            ("of them, forced under retained", str(sum(f < h for h, f in both))),
            ("median retained less forced", f"{statistics.median(h - f for h, f in both):+.4f}"),
            ("cells without a retained score", str(len(lone))),
            ("of them, forced at 5.0 and more", str(sum(v >= 5.0 for v in lone))),
            ("of them, forced at 5.5 and more", str(sum(v >= 5.5 for v in lone))),
            ("median forced of them", f"{statistics.median(lone):.4f}" if lone else "nan"),
            ("control rows", str(len(gaps))),
            ("largest control difference", f"{max(gaps):.4f}" if gaps else "nan"),
        ]
        summary += ["\t".join((str(size), name, value)) for name, value in facts]
    return {
        "forced-track-gain.tsv": "\n".join(lines) + "\n",
        "forced-track-summary.tsv": "\n".join(summary) + "\n",
        "forced-track-terms.tsv": "\n".join(parts) + "\n",
        "forced-track-excess.tsv": "\n".join(over) + "\n",
        "forced-track-slots.tsv": "\n".join(places) + "\n",
    }


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["run"] and len([a for a in args[1:] if not a.startswith("--")]) == 4:
        run(args[1:])
    elif args[:1] == ["table"] and len(args) == 3:
        for name, text in table(Path(args[2])).items():
            (Path(args[1]) / name).write_text(text)
    elif args[:1] == ["maxima"] and len([a for a in args[1:] if not a.startswith("--")]) == 4:
        maxima(args[1:])
    elif args[:1] == ["segments"] and len(args) >= 3:
        (Path(args[1]) / "forced-segments.tsv").write_text(segment_table([Path(a) for a in args[2:]]))
    elif args[:1] == ["gain"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        folder = Path(args[1])
        for name, text in gain(folder).items():
            if len(args) == 2:
                (folder / name).write_text(text)
            elif (folder / name).read_text() != text:
                raise SystemExit(f"{name} differs from its recomputation")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
