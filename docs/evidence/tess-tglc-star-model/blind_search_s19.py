"""Sector 19 blind search for slow moving sources, stage 1 on the retained 140 pixel square of tno2_forced_recovery.

Subcommands, run on the compute workstation from the repository's Python environment:
  vectors OUT SECTOR              hourly heliocentric ICRF vectors of TESS (Horizons target -95, centre the Sun)
                                  -> OUT/SECTOR/tess-vectors.json
  residual OUT SECTOR             star-subtracted cube, bin times and ePSF grid -> OUT/SECTOR/residual.npz
  search OUT SECTOR MODE          MODE forward, reverse, or inject:FACTOR:DISTANCE_AU -> OUT/SECTOR/blind-MODE.tsv
  admit OUT SECTOR                rank of the 2010 WD81 JPL track among the forward peaks of the robust and the plain
                                  search, beside the largest reversed peak of each
  injscore OUT SECTOR MODE...     recovery of each injected track (MODE inject:FACTOR:DISTANCE_AU) against the
                                  largest reversed robust peak

PREDICTIONS-blind-s19.md holds the grid, statistic, null and predictions, committed before this file existed. The
JPL table of 2010 WD81 (OUT/SECTOR/ephem.json) enters only admit, after the peaks exist.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.parse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import parallel  # noqa: E402
from tess.blind_search import (  # noqa: E402
    apparent_radec,
    centre_kernel,
    clean_cube,
    distance_grid,
    escape_speed_au_day,
    huber_kappa,
    local_peaks,
    matched_filter,
    score_images,
    shift_sum,
    velocity_grid,
)

# A peak needs support in at least this fraction of the bins along its track.
MIN_COVERAGE = 0.5
INJECT_STEP_PX = 25.0
WD81_AMPLITUDE = 2.0437e-5
COLUMNS = "rank\tstatistic\tvalue\tx\ty\tdelta_au\tv_east_au_day\tv_north_au_day\tplain_or_robust_at_peak\n"


def vectors(out, n):
    import tno2_forced_recovery as tf

    _, start, stop = tf.SECTORS[n]
    query = urllib.parse.urlencode(
        {
            "format": "json",
            "COMMAND": "'-95'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "VECTORS",
            "CENTER": "'500@10'",
            "REF_PLANE": "FRAME",
            "VEC_TABLE": "1",
            "OUT_UNITS": "AU-D",
            "CSV_FORMAT": "YES",
            "START_TIME": f"'{start}'",
            "STOP_TIME": f"'{stop}'",
            "STEP_SIZE": "'60 min'",
        }
    )
    body = tf.fetch_bytes(f"{tf.rfp.HORIZONS}?{query}", 300)
    result = json.loads(body)["result"]
    if "Target body name: TESS (spacecraft) (-95)" not in result or "Center body name: Sun (10)" not in result:
        raise ValueError("Horizons answered for another target or center")
    print(n, tf.write_atomic(out / str(n) / "tess-vectors.json", body), sep="\t")


def tess_positions(out, n, times):
    """TESS heliocentric ICRF position (au) at bin times in TDB JD less 2457000, linear between hourly rows."""
    result = json.loads((out / str(n) / "tess-vectors.json").read_text())["result"]
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    jd = np.array([float(r[0]) for r in rows]) - 2457000.0
    xyz = np.array([[float(r[2]), float(r[3]), float(r[4])] for r in rows])
    if not (jd[0] <= np.min(times) and np.max(times) <= jd[-1]):
        raise ValueError("the vector table does not cover the bins")
    return np.stack([np.interp(times, jd, xyz[:, k]) for k in range(3)], axis=1)


def residual_cube(out, n):
    import tno2_forced_recovery as tf
    from gls_forced_recovery import residual

    src = tf.source(out, n)
    if src is None:
        raise SystemExit(f"sector {n}: square leaves the science pixels")
    a, grid = residual(src)
    np.savez_compressed(out / str(n) / "residual.npz", cube=a.astype(np.float32), time=np.asarray(src.time), grid=grid)
    (out / str(n) / "residual-wcs.txt").write_text(src.wcs.to_header_string())
    print(n, a.shape, sep="\t")


def load_wcs(out, n):
    from astropy.io.fits import Header
    from astropy.wcs import WCS

    return WCS(Header.fromstring((out / str(n) / "residual-wcs.txt").read_text()))


def track_pixels(wcs, radec):
    return wcs.all_world2pix(radec, 0)


@dataclass
class Trials:
    """Per-bin images and track geometry of one search; a module-level class so the pool can pickle it."""

    f: np.ndarray
    w: np.ndarray
    u: np.ndarray
    support: np.ndarray
    times: np.ndarray
    tess: np.ndarray
    t0: float
    tess0: np.ndarray
    n0: np.ndarray
    centre_px: np.ndarray
    wcs_header: str
    kappa: float

    def __call__(self, delta):
        from astropy.io.fits import Header
        from astropy.wcs import WCS

        wcs = WCS(Header.fromstring(self.wcs_header))
        span = float(self.times[-1] - self.times[0])
        shape = self.f.shape[1:]
        best_robust = np.full(shape, -np.inf)
        best_plain = np.full(shape, -np.inf)
        robust_trial = np.full(shape, -1)
        plain_trial = np.full(shape, -1)
        plain_at_robust = np.full(shape, np.nan)
        robust_at_plain = np.full(shape, np.nan)
        grid = velocity_grid(self.n0, delta, span)
        seen = {}
        for index, v in enumerate(grid):
            pix = track_pixels(wcs, apparent_radec(self.times, self.tess, self.t0, self.tess0, self.n0, delta, v))
            shifts = np.rint(pix - self.centre_px).astype(int)
            key = shifts.tobytes()
            if key in seen:
                continue
            seen[key] = index
            dx, dy = shifts[:, 0], shifts[:, 1]
            sw = shift_sum(self.w, dx, dy)
            covered = shift_sum(self.support, dx, dy) >= MIN_COVERAGE * len(self.times)
            ok = covered & (sw > 0)
            root = np.sqrt(np.where(ok, sw, 1.0))
            robust = np.where(ok, shift_sum(self.u, dx, dy) / (np.sqrt(self.kappa) * root), -np.inf)
            plain = np.where(ok, shift_sum(self.f, dx, dy) / root, -np.inf)
            better = robust > best_robust
            best_robust[better], robust_trial[better], plain_at_robust[better] = robust[better], index, plain[better]
            better = plain > best_plain
            best_plain[better], plain_trial[better], robust_at_plain[better] = plain[better], index, robust[better]
        return {
            "delta": delta,
            "grid": grid,
            "robust": (best_robust, robust_trial, plain_at_robust),
            "plain": (best_plain, plain_trial, robust_at_plain),
            "unique_tracks": len(seen),
            "trials": len(grid),
        }


def reversal_null_guard(out, n, t0, n0):
    """Refuse a field where the time-reversed search could stack a bound orbit of the distance grid.

    Reversed bins show a body at distance D with tangential velocity V as a trial at distance D' = k D with velocity
    near (1 + k) u - k V, where u is TESS's velocity perpendicular to the line of sight. When |u| is at least twice the
    largest escape speed of the grid, that trial speed is at least (2 + k) times it, outside every escape disk. The
    condition is sufficient, not necessary, and covers bodies at the grid's distances (30 au and beyond) only.
    """
    near = tess_positions(out, n, np.array([t0 - 0.5, t0 + 0.5]))
    velocity = near[1] - near[0]
    perpendicular = velocity - (velocity @ n0) * n0
    speed = float(np.linalg.norm(perpendicular))
    limit = 2.0 * escape_speed_au_day(float(distance_grid()[0]) + 1.0)
    if speed < limit:
        raise SystemExit(
            f"sector {n}: TESS tangential speed {speed:.3e} au/day is below {limit:.3e}; reversal is no null"
        )
    print(f"# reversal null: TESS tangential speed {speed:.3e} au/day, guard {limit:.3e}")


def inject(cube, grid, times, positions, amplitude):
    """Add amplitude times the ePSF at each bin's subpixel position of each injected track."""
    yy, xx = np.indices((11, 11))
    for track in positions:
        for index, (u, v) in enumerate(track):
            i, j = round(float(u)), round(float(v))
            if not (5 <= i < cube.shape[2] - 5 and 5 <= j < cube.shape[1] - 5):
                continue
            kernel = map_coordinates(grid, [11 + 2 * (yy + j - 5 - v), 11 + 2 * (xx + i - 5 - u)], order=1)
            cube[index, j - 5 : j + 6, i - 5 : i + 6] += amplitude * kernel
    return cube


def search(out, n, mode):
    loaded = np.load(out / str(n) / "residual.npz")
    cube, times, grid = loaded["cube"].astype(np.float64), loaded["time"], loaded["grid"]
    wcs = load_wcs(out, n)
    centre = np.array([(cube.shape[2] - 1) / 2.0, (cube.shape[1] - 1) / 2.0])
    radec0 = wcs.all_pix2world(centre[None, :], 0)[0]
    ra, dec = np.radians(radec0)
    n0 = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    t0 = 0.5 * (times[0] + times[-1])
    reversal_null_guard(out, n, t0, n0)
    if mode == "reverse":
        times, cube = 2.0 * t0 - times[::-1], cube[::-1].copy()
    tess = tess_positions(out, n, times)
    tess0 = tess_positions(out, n, np.array([t0]))[0]
    injected = []
    if mode.startswith("inject:"):
        _, factor, distance = mode.split(":")
        delta = float(distance)
        base = track_pixels(wcs, apparent_radec(times, tess, t0, tess0, n0, delta, np.zeros(3)))
        motion = base[-1] - base[0]
        normal = np.array([-motion[1], motion[0]]) / np.linalg.norm(motion)
        offsets = [k * INJECT_STEP_PX * normal for k in (-2, -1, 1, 2)]
        injected = [base + o for o in offsets]
        cube = inject(cube, grid, times, injected, float(factor) * WD81_AMPLITUDE)
    residual, variance = clean_cube(cube, times)
    f, w = matched_filter(residual, variance, centre_kernel(grid))
    u = score_images(f, w)
    support = (w > 0).astype(np.float64)
    trials = Trials(f, w, u, support, times, tess, t0, tess0, n0, centre, wcs.to_header_string(), huber_kappa())
    results = parallel.ordered_map(trials, list(distance_grid()))
    lines = [COLUMNS]
    summary = []
    east, north = _tangent(n0)
    for statistic in ("robust", "plain"):
        stack = np.stack([r[statistic][0] for r in results])
        which = np.argmax(stack, axis=0)
        best = np.take_along_axis(stack, which[None], 0)[0]
        peaks = local_peaks(best, np.isfinite(best))
        for rank, (value, x, y) in enumerate(peaks[:200], start=1):
            r = results[int(which[y, x])]
            v = r["grid"][int(r[statistic][1][y, x])]
            lines.append(
                f"{rank}\t{statistic}\t{value:.4f}\t{x}\t{y}\t{r['delta']:.3f}\t{float(v @ east):.6e}\t"
                f"{float(v @ north):.6e}\t{float(r[statistic][2][y, x]):.4f}\n"
            )
        summary.append(f"{statistic}: {len(peaks)} peaks, top {peaks[0][0]:.3f} at ({peaks[0][1]}, {peaks[0][2]})")
    trials_total = sum(r["trials"] for r in results)
    unique_total = sum(r["unique_tracks"] for r in results)
    tag = mode.replace(":", "-")
    path = out / str(n) / f"blind-{tag}.tsv"
    path.write_text("".join(lines))
    if injected:
        np.save(out / str(n) / f"blind-{tag}-injected.npy", np.array([[t[len(times) // 2] for t in injected]]))
    print(f"{path.name}: {trials_total} velocity trials, {unique_total} distinct integer tracks; " + "; ".join(summary))


def _field(out, n, times):
    wcs = load_wcs(out, n)
    loaded = np.load(out / str(n) / "residual.npz")
    shape = loaded["cube"].shape
    centre = np.array([(shape[2] - 1) / 2.0, (shape[1] - 1) / 2.0])
    ra, dec = np.radians(wcs.all_pix2world(centre[None, :], 0)[0])
    n0 = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    return wcs, centre, n0


def _rate(wcs, times, tess, t0, tess0, n0, delta, v):
    """Apparent pixel rate (pixels per day) at t0 of a trial track, by a one-day central difference."""
    near = np.array([t0 - 0.5, t0 + 0.5])
    pix = track_pixels(wcs, apparent_radec(near, tess, t0, tess0, n0, delta, v))
    return pix[1] - pix[0]


def admit(out, n):
    import tno2_forced_recovery as tf

    loaded = np.load(out / str(n) / "residual.npz")
    times = loaded["time"]
    t0 = 0.5 * (times[0] + times[-1])
    wcs, _, n0 = _field(out, n, times)
    near = np.array([t0 - 0.5, t0 + 0.5])
    tess_near = tess_positions(out, n, near)
    tess0 = tess_positions(out, n, np.array([t0]))[0]
    east, north = _tangent(n0)
    jt, jradec = tf.ephemeris(out / str(n) / "ephem.json")
    jpl = track_pixels(wcs, np.stack([np.interp(np.r_[t0, near], jt, jradec[:, k]) for k in range(2)], 1))
    jpl_rate = jpl[2] - jpl[1]
    print(
        f"# JPL 2010 WD81 at t0: pixel ({jpl[0][0]:.2f}, {jpl[0][1]:.2f}), rate ({jpl_rate[0]:.3f}, "
        f"{jpl_rate[1]:.3f}) px/day"
    )
    print("statistic\trank\tvalue\toffset_px\trate_error_px_day\tdelta_au\treversed_max\tvalue_over_reversed_max")
    for statistic in ("robust", "plain"):
        rows = {}
        for mode in ("forward", "reverse"):
            lines = (out / str(n) / f"blind-{mode}.tsv").read_text().splitlines()[1:]
            rows[mode] = [r.split("\t") for r in lines if r.split("\t")[1] == statistic]
        reversed_max = max(float(r[2]) for r in rows["reverse"])
        hit = None
        for r in rows["forward"]:
            offset = float(np.hypot(float(r[3]) - jpl[0][0], float(r[4]) - jpl[0][1]))
            if offset <= 2.0:
                hit = (r, offset)
                break
        if hit is None:
            print(f"{statistic}\tnone\t-\t-\t-\t-\t{reversed_max:.3f}\t-")
            continue
        r, offset = hit
        v = float(r[6]) * east + float(r[7]) * north
        rate = _rate(wcs, near, tess_near, t0, tess0, n0, float(r[5]), v)
        error = float(np.hypot(*(rate - jpl_rate)))
        value = float(r[2])
        print(
            f"{statistic}\t{r[0]}\t{value:.3f}\t{offset:.2f}\t{error:.3f}\t{r[5]}\t{reversed_max:.3f}\t"
            f"{value / reversed_max:.3f}"
        )


def injscore(out, n, modes):
    """Recovery of each injected track: the nearest robust forward peak within 2 pixels of its position at t0, its value
    against the largest reversed peak, and its rate error against the injected track's rate."""
    loaded = np.load(out / str(n) / "residual.npz")
    times = loaded["time"]
    t0 = 0.5 * (times[0] + times[-1])
    wcs, centre, n0 = _field(out, n, times)
    tess = tess_positions(out, n, times)
    tess0 = tess_positions(out, n, np.array([t0]))[0]
    near = np.array([t0 - 0.5, t0 + 0.5])
    tess_near = tess_positions(out, n, near)
    east, north = _tangent(n0)
    lines = (out / str(n) / "blind-reverse.tsv").read_text().splitlines()[1:]
    reversed_max = max(float(r.split("\t")[2]) for r in lines if r.split("\t")[1] == "robust")
    print(f"# reversed robust maximum {reversed_max:.3f}")
    print(
        "mode\toffset_px\tinjected_x\tinjected_y\tpeak_rank\tpeak_value\tposition_error_px\trate_error_px_day\trecovered"
    )
    for mode in modes:
        _, factor, distance = mode.split(":")
        delta = float(distance)
        base = track_pixels(wcs, apparent_radec(times, tess, t0, tess0, n0, delta, np.zeros(3)))
        motion = base[-1] - base[0]
        normal = np.array([-motion[1], motion[0]]) / np.linalg.norm(motion)
        rate = _rate(wcs, near, tess_near, t0, tess0, n0, delta, np.zeros(3))
        rows = (out / str(n) / f"blind-{mode.replace(':', '-')}.tsv").read_text().splitlines()[1:]
        peaks = [r.split("\t") for r in rows if r.split("\t")[1] == "robust"]
        for k in (-2, -1, 1, 2):
            target = centre + k * INJECT_STEP_PX * normal
            hits = [(float(np.hypot(float(p[3]) - target[0], float(p[4]) - target[1])), p) for p in peaks]
            hits = [h for h in hits if h[0] <= 2.0]
            if not hits:
                print(f"{mode}\t{k * INJECT_STEP_PX:+.0f}\t{target[0]:.2f}\t{target[1]:.2f}\tnone\t-\t-\t-\tno")
                continue
            error, p = min(hits, key=lambda h: int(h[1][0]))
            v = float(p[6]) * east + float(p[7]) * north
            found = _rate(wcs, near, tess_near, t0, tess0, n0, float(p[5]), v)
            rate_error = float(np.hypot(*(found - rate)))
            recovered = "yes" if float(p[2]) > reversed_max else "no"
            print(
                f"{mode}\t{k * INJECT_STEP_PX:+.0f}\t{target[0]:.2f}\t{target[1]:.2f}\t{p[0]}\t{float(p[2]):.3f}\t"
                f"{error:.2f}\t{rate_error:.3f}\t{recovered}"
            )


def _tangent(n0):
    from tess.blind_search import tangent_basis

    return tangent_basis(n0)


def main():
    command, *args = sys.argv[1:] or [""]
    if command == "vectors" and len(args) == 2:
        vectors(Path(args[0]).resolve(), int(args[1]))
    elif command == "residual" and len(args) == 2:
        residual_cube(Path(args[0]).resolve(), int(args[1]))
    elif command == "search" and len(args) == 3:
        search(Path(args[0]).resolve(), int(args[1]), args[2])
    elif command == "admit" and len(args) == 2:
        admit(Path(args[0]).resolve(), int(args[1]))
    elif command == "injscore" and len(args) >= 3:
        injscore(Path(args[0]).resolve(), int(args[1]), args[2:])
    else:
        raise SystemExit(
            "usage: blind_search_s19.py vectors OUT SECTOR | residual OUT SECTOR | search OUT SECTOR MODE"
            " | admit OUT SECTOR | injscore OUT SECTOR MODE..."
        )


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    main()
