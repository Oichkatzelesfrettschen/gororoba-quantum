"""V4 and the joint fit of a moving source with a constant per pixel, on one core at a time (PREDICTION.md).

Usage: python joint_fit.py mask BINNED STAGE2 VSX_TSV GAIA_TSV OUT
       python joint_fit.py run BINNED STAGE2 MASK OUT I,J [I,J ...]
       python joint_fit.py score OUT

mask writes the detector positions of the stars whose pixels the masked searches drop. run needs CUDA and writes
OUT/joint-I-J.tsv, one row per injected body, and OUT/maxima-I-J.tsv, the largest forward and reversed scores.
"""

import csv
import json
import sys
from functools import partial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3] / "gororoba_quantum"), str(HERE.parent), str(HERE.parent / "track-scale")]

LOW, HIGH, STEP = 110.0, 440.0, 1.5  # au, au, pixels of end-to-end displacement
BODIES = ((150.0, 0.6), (250.0, 0.8), (400.0, 1.2))  # au, e/s
COUNT = 24
BRIGHT, VARIABLE, REACH = 12.5, 16.0, 2.0  # G of a masked star, magnitude of a masked variable, pixels
NULL_TRACKS = 24
MASKS = ("none", "star")
NORMS = ("pool", "track")


def catalog_rows(path):
    """Rows of a VizieR tab-separated answer as dictionaries."""
    lines = [x for x in Path(path).read_text().splitlines() if x and not x.startswith("#")]
    head = lines[0].split("\t")
    return [dict(zip(head, (v.strip() for v in x.split("\t")), strict=False)) for x in lines[3:]]


def bright_stars(path):
    """Designation to (right ascension, declination, G, kind) of the bright stars of one Gaia cone."""
    with path.open() as handle:
        return {
            r["designation"]: (float(r["ra"]), float(r["dec"]), float(r["phot_g_mean_mag"]), "gaia")
            for r in csv.DictReader(handle)
            if r["phot_g_mean_mag"] and float(r["phot_g_mean_mag"]) <= BRIGHT
        }


def mask_table(binned, stage2, vsx, gaia, out):
    from astropy.io import fits

    from parallel import ordered_map
    from tess.ffi_field import frame_wcs

    found = {}
    for part in ordered_map(bright_stars, sorted((Path(stage2) / "cones").glob("t*-full.csv")), min_items=2):
        found |= part
    for path, keys, kind in (
        (vsx, ("RAJ2000", "DEJ2000", "max", "Name"), "vsx"),
        (gaia, ("RA_ICRS", "DE_ICRS", "Gmagmean", "Source"), "gaia-variable"),
    ):
        for r in catalog_rows(path):
            ra, dec, mag, name = (r.get(k, "") for k in keys)
            if ra and dec and mag and float(mag) <= VARIABLE:
                found[f"{kind} {name}"] = (float(ra), float(dec), float(mag), kind)
    names = sorted(found)
    sky = np.array([found[k][:2] for k in names])
    wcs = frame_wcs(fits.Header.fromstring((Path(binned) / "wcs.txt").read_text()))
    place = wcs.all_world2pix(sky, 1, quiet=True)
    lines = ["name\tkind\tmag\tcolumn\trow\n"]
    for name, (x, y) in zip(names, place, strict=True):
        if -20 < x < 2160 and -20 < y < 2100:
            lines.append(f"{name}\t{found[name][3]}\t{found[name][2]:.2f}\t{x:.2f}\t{y:.2f}\n")
    Path(out).write_text("".join(lines))
    print(len(lines) - 1, "stars")


def star_mask(path, left, bottom, shape):
    """True within REACH pixels of a listed star; left and bottom are the raw column and row of pixel (0, 0)."""
    with Path(path).open() as handle:
        place = [(float(r["column"]) - left, float(r["row"]) - bottom) for r in csv.DictReader(handle, delimiter="\t")]
    mask = np.zeros(shape, bool)
    for x, y in place:
        x0, x1 = max(0, int(x - REACH)), min(shape[1], int(x + REACH) + 2)
        y0, y1 = max(0, int(y - REACH)), min(shape[0], int(y + REACH) + 2)
        if x0 < x1 and y0 < y1:
            yy, xx = np.mgrid[y0:y1, x0:x1]
            mask[y0:y1, x0:x1] |= np.hypot(np.rint(x) - xx, np.rint(y) - yy) <= REACH
    return mask


def autocorrelation(grid):
    """rho(dx, dy) of the ePSF averaged over the pixel phase, from the half-pixel grid, as an interpolator."""
    from scipy.interpolate import RegularGridInterpolator
    from scipy.ndimage import map_coordinates

    fine = 4
    axis = (np.arange(23 * fine) - (23 * fine - 1) / 2) / (2 * fine)
    yy, xx = np.meshgrid(axis, axis, indexing="ij")
    kernel = np.where(
        (np.abs(yy) <= 5.5) & (np.abs(xx) <= 5.5),
        map_coordinates(np.asarray(grid, dtype=float), [11 + 2 * yy, 11 + 2 * xx], order=1),
        0.0,
    )
    size = 2 * len(axis)
    power = np.abs(np.fft.fft2(kernel, (size, size))) ** 2
    table = np.fft.fftshift(np.fft.ifft2(power).real)
    lag = (np.arange(size) - size // 2) / (2 * fine)
    look = RegularGridInterpolator((lag, lag), table / table.max(), bounds_error=False, fill_value=0.0)
    return lambda d: look(np.stack([d[..., 1], d[..., 0]], -1))


def precision(covariance, cut=1e-3):
    """Inverse of the covariance on the complement of the constant vector, small eigenvalues dropped."""
    n = len(covariance)
    project = np.eye(n) - 1.0 / n
    value, vector = np.linalg.eigh(project @ covariance @ project)
    keep = value > cut * np.median(value[value > 1e-9 * value[-1]])
    return (vector[:, keep] / value[keep]) @ vector[:, keep].T


def v4_images(cube, times, kernel):
    """Clipped score images, weights and unclipped filter images of the pipeline's V4 background."""
    import blind_search_ccd as ccd

    from tess.blind_search import matched_filter, score_images

    residual, variance = ccd.stage3_background(cube, times, "V4")
    f, w = matched_filter(residual, variance, kernel)
    return score_images(f, w), w, f


def joint_images(cube, kernel, inside):
    """Matched-filter images u in noise units with every pixel's constant removed, their weight and their covariance."""
    import blind_search_ccd as ccd
    from scipy.ndimage import correlate

    some = np.isfinite(cube).any(0)
    middle = np.full(cube.shape[1:], np.nan)
    middle[some] = np.nanmedian(cube[:, some], 0)
    r = ccd.box_median_subtract(ccd.column_median_subtract(cube - middle), 7)
    some = np.isfinite(r).any(0)
    middle = np.full(cube.shape[1:], np.nan)
    middle[some] = np.nanmedian(r[:, some], 0)
    r = r - middle
    variance = np.full(cube.shape[1:], np.inf)
    variance[some] = np.nanmax(ccd.pixel_variance(r)[:, some], 0)
    inverse = np.where(some, 1.0 / variance, 0.0)
    root = np.sqrt(inverse)
    z = np.nan_to_num(r * root, nan=0.0, posinf=0.0, neginf=0.0)
    weight = correlate(inverse, kernel * kernel, mode="constant")
    unit = np.where(weight > 0, 1.0 / np.sqrt(np.where(weight > 0, weight, 1.0)), 0.0)
    images = correlate(np.clip(z, -4, 4) * root, kernel[None], mode="constant") * unit
    free = correlate(z * root, kernel[None], mode="constant") * unit
    sample = free[(slice(None), *inside)].reshape(len(cube), -1)[:, ::3]
    limit = 5 * 1.4826 * np.median(np.abs(sample))
    sample = np.clip(sample, -limit, limit)
    return images, weight, sample @ sample.T / sample.shape[1]


def end_to_end(track):
    return track[-1] - track[0]


def orbit_shift(node, stage2, geo, times, along, basis):
    """Rounded shifts of the orbit at distance d that ends a pixels along the parallax and b across it."""
    from track_scale import path_pixels

    a, b, d = node
    across = np.array([-along[1], along[0]])
    rest = end_to_end(path_pixels(stage2, geo, times, d, np.zeros(3)))
    slope = np.array([end_to_end(path_pixels(stage2, geo, times, d, e * 1e-4)) - rest for e in basis]).T / 1e-4
    velocity = np.linalg.solve(slope, a * along + b * across - rest) @ basis
    return np.rint(path_pixels(stage2, geo, times, d, velocity) - geo["center"]).astype(int)


def trial_bank(geo, stage2, times):
    """Rounded shifts (tracks, bins, 2) of a lattice of end-to-end displacements, STEP pixels apart, that bound orbits
    between LOW and HIGH au reach."""
    from track_scale import path_pixels

    from parallel import ordered_map
    from tess.blind_search import escape_speed_au_day, tangent_basis

    basis = np.array(tangent_basis(geo["n0"]))
    span = times[-1] - times[0]
    near = end_to_end(path_pixels(stage2, geo, times, 30.0, np.zeros(3)))
    length = float(np.hypot(*near))
    distance = np.geomspace(LOW, HIGH, 200)
    parallax = length * 30.0 / distance
    reach = np.array([escape_speed_au_day(d + 1) * span / d * 206264.806 / 21.0 for d in distance])
    ahead = np.arange(-20.0, length + 60.0, STEP)
    side = np.arange(-int(60 / STEP), int(60 / STEP) + 1) * STEP
    bound = np.hypot(ahead[:, None, None] - parallax, side[:, None]) <= reach + 0.5 * STEP
    first, last = bound.argmax(-1), len(distance) - 1 - bound[..., ::-1].argmax(-1)
    middle = 1.0 / np.mean(1.0 / np.stack([distance[first], distance[last]]), axis=0)
    nodes = [(float(ahead[i]), float(side[j]), float(middle[i, j])) for i, j in np.argwhere(bound.any(-1))]
    make = partial(orbit_shift, stage2=stage2, geo=geo, times=times, along=near / length, basis=basis)
    shifts = {}
    for shift in ordered_map(make, nodes):
        shifts.setdefault(shift.tobytes(), shift)
    return np.stack(list(shifts.values()))


class Stack:
    """Sums of image stacks along trial tracks (column and row shift per bin) over the core window."""

    def __init__(self, images, window, pad, device="cuda"):
        import torch

        self.torch, self.pad, self.window = torch, pad, window
        data = torch.from_numpy(np.nan_to_num(np.stack(images)).astype(np.float32)).to(device)
        self.data = torch.nn.functional.pad(data, (pad, pad, pad, pad))

    def sums(self, shift):
        y0, y1, x0, x1 = self.window
        out = 0
        for t, (dx, dy) in enumerate(shift):
            ys, xs = self.pad + y0 + int(dy), self.pad + x0 + int(dx)
            out = out + self.data[:, t, ys : ys + y1 - y0, xs : xs + x1 - x0]
        return out


def best_maps(raw):
    """Per normalization, the best normalized score per start pixel. raw: (tracks, rows, columns), NaN where a track
    has too little coverage from that start; a start with less than half of the tracks is dropped."""
    import torch
    from scipy.ndimage import uniform_filter

    valid = torch.isfinite(raw).float().mean(0).cpu().numpy() > 0.5
    kept = torch.from_numpy(valid).to(raw.device)
    pick = torch.from_numpy(np.linspace(0, len(raw) - 1, NULL_TRACKS).astype(int)).to(raw.device)
    sample = raw[pick].double().cpu().numpy()
    known = np.isfinite(sample) & valid
    sample = np.where(known, sample, 0.0)

    def local(a):
        return uniform_filter(a.astype(float), 101, mode="nearest")

    share = np.maximum(local(known.sum(0)), 1e-9)
    mean = local(sample.sum(0)) / share
    scale = np.sqrt(np.maximum(local((sample**2).sum(0)) / share - mean**2, 1e-12))
    to = lambda a: torch.from_numpy(a.astype(np.float32)).to(raw.device)  # noqa: E731
    z = (raw - to(mean)) / to(scale)
    out = {"pool": torch.nan_to_num(z, nan=-99.0).amax(0).cpu().numpy()}
    for k in range(len(z)):
        good = z[k][torch.isfinite(z[k]) & kept].clamp(-4, 4)
        z[k] = (z[k] - good.mean()) / good.std()
    out["track"] = torch.nan_to_num(z, nan=-99.0).amax(0).cpu().numpy()
    return {k: np.where(valid, v, -99.0) for k, v in out.items()}


def mirrored(times, t0):
    """Times of the bins of the cube played backwards about t0, in the order of the reversed stack."""
    return 2.0 * t0 - times[::-1]


def track_norm(g, rho, shift):
    """Variance of the summed joint score of one track: sum over bin pairs of G times the ePSF autocorrelation."""
    return float((g * rho(shift[None] - shift[:, None])).sum())


def bank_norms(g, rho, bank):
    """track_norm of every track of a bank (tracks, bins, 2) of whole pixels, with rho read from a table of its lags.

    The serial loop takes 16 ms for 119 tracks of 189 bins, the largest bank of the twelve cores.
    """
    reach = int((bank.max(1) - bank.min(1)).max())
    axis = np.arange(-reach, reach + 1.0)
    table = rho(np.stack(np.meshgrid(axis, axis, indexing="ij"), -1)).ravel()
    flat = bank[..., 0] * len(axis) + bank[..., 1]
    middle = reach * len(axis) + reach
    return np.array([float((g * table.take(s[None] - s[:, None] + middle)).sum()) for s in flat])


def track_scores(sums, norm, kappa, cover):
    """V4 and joint score maps of one track from its sums of (clipped score, weight, live bins, joint image).

    Both scores drop a start where the track has fewer than cover live bins, so they search the same tracks.
    """
    import torch

    clipped, weight, count, whitened = sums
    ok = (count >= cover) & (weight > 0)
    v4 = torch.where(ok, clipped / torch.sqrt(kappa * weight.clamp(min=1e-30)), torch.nan)
    return v4, torch.where(ok, whitened / float(np.sqrt(norm)), torch.nan)


def search(images, tracks, weights, window, times_count):
    """Best maps of both scores for one mask: images {"V4": (u, w), "joint": g}; weights: the joint norm per track."""
    import blind_search_s19 as s19
    import torch

    from tess.blind_search import huber_kappa

    u, w = images["V4"]
    stack = Stack([u, w, w > 0, images["joint"]], window, int(np.abs(tracks).max()) + 1)
    shape = (len(tracks), window[1] - window[0], window[3] - window[2])
    raw = {k: torch.empty(shape, device="cuda") for k in ("V4", "joint")}
    for k, shift in enumerate(tracks):
        raw["V4"][k], raw["joint"][k] = track_scores(
            stack.sums(shift), weights[k], huber_kappa(), s19.MIN_COVERAGE * times_count
        )
    return {k: best_maps(v) for k, v in raw.items()}


def bodies(geo, stage2, times, core_index, delta):
    """Start pixel (column, row in the core) and pixel track of COUNT moving bodies; additive sequences, no seed."""
    import blind_search_ccd as ccd
    import blind_search_s19 as s19

    from tess.blind_search import apparent_radec, escape_speed_au_day, tangent_basis

    y0, _, x0, _ = geo["window"]
    tess = s19.tess_positions(Path(stage2), ccd.SECTOR, times)
    out = []
    for k in range(COUNT):
        n = 1 + k + COUNT * core_index
        h = np.mod(
            0.5 + n * np.array([0.8566748838545029, 0.733891856627126, 0.6287067210378087, 0.5385972572236101]), 1
        )
        x, y = 30 + (k * 97) % 196, 8 + 10 * k
        start = np.array([x0 + x + h[0] - 0.5, y0 + y + h[1] - 0.5])
        n0 = ccd._unit(*geo["wcs"].all_pix2world(start[None], 0)[0])
        east, north = tangent_basis(n0)
        speed = 0.6 * escape_speed_au_day(delta + 1.0) * np.sqrt(h[2])
        velocity = speed * (np.cos(2 * np.pi * h[3]) * east + np.sin(2 * np.pi * h[3]) * north)
        out.append(
            (
                x,
                y,
                s19.track_pixels(geo["wcs"], apparent_radec(times, tess, geo["t0"], geo["tess0"], n0, delta, velocity)),
            )
        )
    return out


def along(images, track):
    """Values of an image stack at the rounded track, zero outside."""
    x, y = np.rint(track).astype(int).T
    ok = (x >= 0) & (y >= 0) & (x < images.shape[2]) & (y < images.shape[1])
    out = np.zeros(len(track))
    t = np.flatnonzero(ok)
    out[t] = images[t, y[t], x[t]]
    return out


def run_core(binned, stage2, mask_file, i, j):
    import blind_search_ccd as ccd
    import blind_search_s19 as s19
    from track_scale import geometry

    from tess.blind_search import centre_kernel

    geo = geometry(binned, stage2, i, j)
    times = geo["times"]
    n = len(times)
    cube, _ = ccd._core_cube(Path(binned), Path(stage2), i, j)
    grid = np.load(Path(stage2) / "grids.npy")[geo["tile"]]
    kernel = centre_kernel(grid)
    y0, y1, x0, x1 = geo["window"]
    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    _, _, sx0, _, sy0, _ = ccd.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    masks = {
        "none": np.zeros(cube.shape[1:], bool),
        "star": star_mask(mask_file, sx0 + c0, sy0 + r0, cube.shape[1:]),
    }
    rho = autocorrelation(grid)
    forward = trial_bank(geo, stage2, times)
    backward = trial_bank(geo, stage2, mirrored(times, geo["t0"]))
    inside = (slice(y0, y1), slice(x0, x1))
    clean, weight, covariance = joint_images(cube, kernel, inside)
    g = precision(covariance)
    norm = {
        "forward": bank_norms(g, rho, forward),
        "reverse": bank_norms(g[::-1, ::-1], rho, backward),
    }
    base = {"V4": v4_images(cube, times, kernel), "joint": np.tensordot(g, clean, 1)}

    def masked(images, mask, order=1):
        u, w, _ = images["V4"]
        cut = lambda a: np.where(mask, 0.0, np.nan_to_num(a))[::order]  # noqa: E731
        return {"V4": (cut(u), cut(w)), "joint": cut(images["joint"])}

    maxima, rows = [], []
    top = {}
    for name, mask in masks.items():
        for way, tracks, order in (("forward", forward, 1), ("reverse", backward, -1)):
            found = search(masked(base, mask, order), tracks, norm[way], geo["window"], n)
            for score, maps in found.items():
                for kind, best in maps.items():
                    y, x = np.unravel_index(best.argmax(), best.shape)
                    top[name, way, score, kind] = float(best.max())
                    maxima.append((f"{i},{j}", name, way, score, kind, f"{best.max():.4f}", x, y))
    index = 8 * j + i
    per_flux = 1.0 / float(kernel.sum())
    for delta, amplitude in BODIES:
        placed = bodies(geo, stage2, times, index, delta)
        data = s19.inject(cube.copy(), grid, times, [p[2] for p in placed], amplitude * per_flux)
        images, _, covariance = joint_images(data, kernel, inside)
        # The covariance is measured on the cube that is searched, bodies included.
        h = precision(covariance)
        state = {"V4": v4_images(data, times, kernel), "joint": np.tensordot(h, images, 1)}
        weights = bank_norms(h, rho, forward)
        returned = []
        own = bank_norms(h, rho, np.stack([np.rint(track).astype(int) for *_, track in placed]))
        depth = np.broadcast_to(weight, cube.shape)
        joint_rise = np.tensordot(h, images - clean, 1)
        v4_rise, v4_weight = np.nan_to_num(state["V4"][2] - base["V4"][2]), np.nan_to_num(state["V4"][1])
        # Reading 24 bodies takes 3 ms, their tracks 12 to 33 ms.
        for (_, _, track), norm_of_body in zip(placed, own, strict=True):
            expect = amplitude * per_flux * np.sqrt(np.median(along(depth, track)))
            rise = along(joint_rise, track).sum()
            fu, fw = along(v4_rise, track), along(v4_weight, track)
            returned.append((rise / (expect * norm_of_body), fu.sum() / max(fw.sum(), 1e-30) / (amplitude * per_flux)))
        for name, mask in masks.items():
            found = search(masked(state, mask), forward, weights, geo["window"], n)
            for b, (x, y, _) in enumerate(placed):
                near = (slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2))
                cells = [f"{found[s][k][near].max():.4f}" for s in ("V4", "joint") for k in NORMS]
                rows.append((f"{i},{j}", f"{delta:.0f}", b, name, *cells, *(f"{v:.4f}" for v in returned[b])))
    return maxima, rows, (len(forward), len(backward), float(masks["star"][inside].mean()))


def read(folder, stem):
    rows = []
    for path in sorted(Path(folder).glob(f"{stem}-*.tsv")):
        with path.open() as handle:
            rows += list(csv.DictReader(handle, delimiter="\t"))
    if not rows:
        raise SystemExit(f"no {stem} tables in {folder}")
    return rows


def sign_flip(differences):
    """Share of all sign assignments whose mean is at least as far from zero as the measured one."""
    n = len(differences)
    signs = 1 - 2 * ((np.arange(2**n)[:, None] >> np.arange(n)) & 1)
    return float((np.abs(signs @ differences) >= abs(differences.sum()) - 1e-9).mean())


def score(folder):
    top = {(r["core"], r["mask"], r["pass"], r["score"], r["norm"]): float(r["value"]) for r in read(folder, "maxima")}
    rows = read(folder, "joint")
    cores = sorted({r["core"] for r in rows})
    print(len(cores), "cores:", " ".join(cores))
    for mask in MASKS:
        for norm in NORMS:
            line = [np.array([top[c, mask, "reverse", s, norm] for c in cores]) for s in ("V4", "joint")]
            ahead = [np.array([top[c, mask, "forward", s, norm] for c in cores]) for s in ("V4", "joint")]
            larger = [np.maximum(a, b) for a, b in zip(line, ahead, strict=True)]
            print(
                f"mask {mask}, scale {norm}: reversed maxima V4 {line[0].round(2)} joint {line[1].round(2)}, "
                f"median ratio {np.median(line[1] / line[0]):.3f}"
            )
            excess = [a - b for a, b in zip(ahead, line, strict=True)]
            print(
                "   forward minus reversed maximum, mean and its error: "
                + ", ".join(
                    f"{s} {e.mean():.2f} {e.std(ddof=1) / np.sqrt(len(e)):.2f} ({(e > 0).sum()} of {len(e)} positive, "
                    f"sign flip {sign_flip(e):.3f})"
                    for s, e in zip(("V4", "joint"), excess, strict=True)
                )
            )
            for delta in ("150", "250", "400"):
                chosen = [r for r in rows if r["mask"] == mask and r["delta_au"] == delta]
                counts, strict, shared = [], [], []
                for s, limit, high in zip(("V4", "joint"), line, larger, strict=True):
                    own = dict(zip(cores, limit, strict=True))
                    value = np.array([float(r[f"{s}_{norm}"]) for r in chosen])
                    counts.append(int((value > np.array([own[r["core"]] for r in chosen])).sum()))
                    own = dict(zip(cores, high, strict=True))
                    strict.append(int((value > np.array([own[r["core"]] for r in chosen])).sum()))
                    shared.append(int((value > limit.max()).sum()))
                print(
                    f"   {delta} au: above the own reversed maximum V4 {counts[0]}, joint {counts[1]} "
                    f"of {len(chosen)}; "
                    f"above the larger of both passes {strict[0]}, {strict[1]}; "
                    f"above the largest of all cores {shared[0]}, {shared[1]}"
                )
    for delta in ("150", "250", "400"):
        chosen = [r for r in rows if r["mask"] == "none" and r["delta_au"] == delta]
        flux = [np.median([float(r[k]) for r in chosen]) for k in ("v4_flux", "joint_flux")]
        print(f"{delta} au: median returned flux V4 {flux[0]:.3f}, joint {flux[1]:.3f}")


def main():
    command, *args = sys.argv[1:]
    if command == "mask":
        mask_table(*args)
    elif command == "run":
        binned, stage2, mask_file, out, *names = args
        for name in names:
            i, j = map(int, name.split(","))
            maxima, rows, (ahead, back, share) = run_core(binned, stage2, mask_file, i, j)
            lines = ["core\tmask\tpass\tscore\tnorm\tvalue\tx\ty"] + ["\t".join(map(str, r)) for r in maxima]
            (Path(out) / f"maxima-{i}-{j}.tsv").write_text("\n".join(lines) + "\n")
            head = "core\tdelta_au\tbody\tmask\tV4_pool\tV4_track\tjoint_pool\tjoint_track\tjoint_flux\tv4_flux"
            (Path(out) / f"joint-{i}-{j}.tsv").write_text(
                "\n".join([head, *("\t".join(map(str, r)) for r in rows)]) + "\n"
            )
            print(f"{name}: {ahead} and {back} tracks, star mask {share:.4f} of the core", flush=True)
    elif command == "score":
        score(*args)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
