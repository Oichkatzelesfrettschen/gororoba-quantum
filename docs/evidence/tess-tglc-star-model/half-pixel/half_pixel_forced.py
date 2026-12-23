"""Forced scores of injected tracks under whole-pixel and half-pixel matched-filter phases (PREDICTION.md).

Usage: python half_pixel_forced.py model STAGE2
       python half_pixel_forced.py run BINNED STAGE2 OUT I,J [I,J ...]
       python half_pixel_forced.py score OUT

The search filters every bin with the ePSF at the pixel center and rounds each track to whole pixels. The ePSF grid
is sampled at half a pixel, so three more kernels, displaced by half a pixel along columns, rows and both, come from
the same grid without interpolation.
"""

import csv
import sys
from functools import partial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

PHASES = ((0, 0), (0, 1), (1, 0), (1, 1))
VARIANTS = (("whole", 1.0), ("half", 0.5))  # step of the searched starts, pixels
LATTICE = 4
AMPLITUDE = 0.91
DISTANCES = (33.0, 45.0, 60.0, 80.0)
COLUMNS = ("core", "track", "delta_au", "offset_x", "offset_y", "variant", "clean", "injected")


def phase_kernel(grid, a, b):
    """The 11 x 11 kernel of a source displaced by (b/2, a/2) pixels in (column, row) from the pixel center."""
    grid = np.asarray(grid, dtype=np.float64)
    if grid.shape != (23, 23) or a not in (0, 1) or b not in (0, 1):
        raise ValueError("a 23 x 23 ePSF grid and phases 0 or 1")
    return grid[1 - a :: 2, 1 - b :: 2][:11, :11]


def split_half(position):
    """Whole pixel and phase of each half-pixel position (positions are multiples of one half)."""
    twice = np.rint(2 * np.asarray(position)).astype(np.int64)
    return twice // 2, twice % 2


def track_score(images, weights, kappa, xs, ys):
    """Sum of psi over sqrt(kappa sum W) along half-pixel positions xs, ys, one image stack per phase."""
    (ix, px), (iy, py) = split_half(xs), split_half(ys)
    t = np.arange(len(ix))
    phase = 2 * py + px
    inside = (ix >= 0) & (iy >= 0) & (ix < images.shape[3]) & (iy < images.shape[2])
    t, phase, iy, ix = t[inside], phase[inside], iy[inside], ix[inside]
    total = weights[phase, t, iy, ix].sum()
    return float(images[phase, t, iy, ix].sum() / np.sqrt(kappa * total)) if total > 0 else 0.0


def best_score(images, weights, kappa, start, displacement, step):
    """Largest score over starts within one pixel of start, with starts and displacements rounded to step."""
    offsets = np.arange(-1.0, 1.0 + step / 2, step)
    base = np.rint(np.asarray(start) / step) * step
    shift = np.rint(displacement / step) * step
    return max(
        track_score(images, weights, kappa, base[0] + dx + shift[:, 0], base[1] + dy + shift[:, 1])
        for dy in offsets
        for dx in offsets
    )


def model(stage2):
    """Mean kept S/N per tile of a source in white noise, whole pixels then half, against the exact kernel."""
    from scipy.interpolate import RegularGridInterpolator
    from scipy.ndimage import map_coordinates

    rows, columns = np.indices((11, 11)) - 5
    reach = np.arange(-16, 17) / 16.0
    out = []
    for grid in np.load(Path(stage2) / "grids.npy")[::16]:

        def shifted(dx, dy, grid=grid):
            return map_coordinates(grid, [11 + 2 * (rows - dy), 11 + 2 * (columns - dx)], order=1)

        center = shifted(0.0, 0.0)
        norm = np.sqrt((center**2).sum())
        response = RegularGridInterpolator(
            (reach, reach), [[(center * shifted(x, y)).sum() / norm for x in reach] for y in reach]
        )
        exact = RegularGridInterpolator(
            (reach, reach), [[np.sqrt((shifted(x, y) ** 2).sum()) for x in reach] for y in reach]
        )

        def kept(width, response=response):
            # Start offset and per-bin rounding residual are each uniform over one step.
            u = ((np.arange(12) + 0.5) / 12 - 0.5) * width
            total = np.add.outer(u, u).ravel()
            return float(np.mean(response(np.stack(np.meshgrid(total, total, indexing="ij"), -1).reshape(-1, 2))))

        u = (np.arange(12) + 0.5) / 12 - 0.5
        ideal = float(np.mean(exact(np.stack(np.meshgrid(u, u, indexing="ij"), -1).reshape(-1, 2))))
        out.append((kept(1.0) / ideal, kept(0.5) / ideal))
    return np.array(out)


def run_core(binned, stage2, i, j):
    """Rows of the clean and injected best scores of 16 tracks of core i,j under both variants."""
    import json

    import blind_search_ccd as ccd
    import blind_search_s19 as s19
    from astropy.io import fits

    from tess.blind_search import huber_kappa, matched_filter, score_images
    from tess.ffi_field import frame_wcs

    ccd.set_ccd(3)
    cube, times = ccd._core_cube(binned, stage2, i, j)
    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    cx0, cy0, sx0, sx1, sy0, sy1 = ccd.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    frame = frame_wcs(fits.Header.fromstring((Path(binned) / "wcs.txt").read_text()))
    wcs = frame.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    raw = np.array([cx0 + c0 + (ccd.CORE - 1) / 2, cy0 + r0 + (ccd.CORE - 1) / 2])
    tile = min(ccd._tiles(stage2), key=lambda t: np.hypot(t["left"] + 69.5 - raw[0], t["bottom"] + 69.5 - raw[1]))
    grid = np.load(Path(stage2) / "grids.npy")[tile["k"]]
    t0 = 0.5 * (times[0] + times[-1])
    tess = s19.tess_positions(Path(stage2), ccd.SECTOR, times)
    tess0 = s19.tess_positions(Path(stage2), ccd.SECTOR, np.array([t0]))[0]
    tracks = []
    for n in range(LATTICE * LATTICE):
        # Offsets inside the pixel follow the additive sequence of the plastic number, so no seed enters.
        frac = np.array([(0.5 + 0.7548776662466927 * (n + 1)) % 1, (0.5 + 0.5698402909980532 * (n + 1)) % 1]) - 0.5
        cell = np.array([n % LATTICE, n // LATTICE]) * (ccd.CORE // LATTICE) + ccd.CORE // (2 * LATTICE)
        start = cell + np.array([cx0 - sx0, cy0 - sy0]) + frac
        delta = DISTANCES[(n + n // LATTICE) % 4]
        n0 = ccd._unit(*wcs.all_pix2world(start[None, :], 0)[0])
        track = s19.track_pixels(wcs, s19.apparent_radec(times, tess, t0, tess0, n0, delta, np.zeros(3)))
        origin = s19.track_pixels(
            wcs, s19.apparent_radec(np.array([t0]), tess0[None], t0, tess0, n0, delta, np.zeros(3))
        )[0]
        tracks.append((n, delta, frac, origin, track - origin, track))
    kappa = huber_kappa()
    scores = {}
    for state in ("clean", "injected"):
        data = cube.copy()
        if state == "injected":
            per_flux = AMPLITUDE / float(phase_kernel(grid, 0, 0).sum())
            data = s19.inject(data, grid, times, [t[5] for t in tracks], per_flux)
        residual, variance = ccd.stage3_background(data, times, "V4")
        images, weights = [], []
        for a, b in PHASES:
            f, w = matched_filter(residual, variance, phase_kernel(grid, a, b))
            images.append(score_images(f, w))
            weights.append(w)
        u, w = np.stack(images), np.stack(weights)
        for n, _, _, origin, displacement, _ in tracks:
            for variant, step in VARIANTS:
                scores[n, variant, state] = best_score(u, w, kappa, origin, displacement, step)
    return [
        (f"{i},{j}", n, delta, f"{frac[0]:.4f}", f"{frac[1]:.4f}", variant)
        + tuple(f"{scores[n, variant, state]:.4f}" for state in ("clean", "injected"))
        for n, delta, frac, *_ in tracks
        for variant in ("whole", "half")
    ]


def robust(values):
    middle = float(np.median(values))
    return middle, 1.4826 * float(np.median(np.abs(np.asarray(values) - middle)))


def run_named(core, binned, stage2):
    return run_core(binned, stage2, *core)


def summarize(rows):
    """Clean center and scale per variant, the significance of the injected tracks and the half to whole ratio."""
    significance = {}
    out = {}
    for variant in ("whole", "half"):
        chosen = [r for r in rows if r["variant"] == variant]
        middle, scale = robust([float(r["clean"]) for r in chosen])
        z = {(r["core"], r["track"]): (float(r["injected"]) - middle) / scale for r in chosen}
        significance[variant] = z
        out[variant] = (middle, scale, float(np.median(list(z.values()))), float(np.mean(list(z.values()))))
    if set(significance["whole"]) != set(significance["half"]):
        raise ValueError("the two variants hold different tracks")
    raw = {
        v: np.array([float(r["injected"]) - float(r["clean"]) for r in rows if r["variant"] == v]) for v in significance
    }
    out["ratio"] = out["half"][2] / out["whole"][2]
    out["raw_ratio"] = float(np.median(raw["half"]) / np.median(raw["whole"]))
    out["better"] = float(np.mean(raw["half"] > raw["whole"]))
    out["tracks"] = len(significance["whole"])
    return out


def main():
    command, *args = sys.argv[1:]
    if command == "model":
        kept = model(args[0])
        gain = kept[:, 1] / kept[:, 0]
        print(f"kept S/N: whole {kept[:, 0].mean():.3f}, half {kept[:, 1].mean():.3f}")
        print(f"gain over {len(gain)} tiles: min {gain.min():.3f}, median {np.median(gain):.3f}, max {gain.max():.3f}")
    elif command == "run":
        binned, stage2, out, *cores = args
        named = [tuple(map(int, core.split(","))) for core in cores]
        found = ordered_map(partial(run_named, binned=binned, stage2=stage2), named, min_items=2)
        for (i, j), rows in zip(named, found, strict=True):
            path = Path(out) / f"forced-{i}-{j}.tsv"
            path.parent.mkdir(parents=True, exist_ok=True)
            lines = ["\t".join(COLUMNS)] + ["\t".join(map(str, r)) for r in rows]
            path.write_text("\n".join(lines) + "\n")
            print(path.name, len(lines) - 1, flush=True)
    elif command == "score":
        rows = []
        for path in sorted(Path(args[0]).glob("forced-*.tsv")):
            with path.open() as handle:
                rows += list(csv.DictReader(handle, delimiter="\t"))
        for key, value in summarize(rows).items():
            print(key, value)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
