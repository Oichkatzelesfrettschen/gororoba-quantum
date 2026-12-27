"""The CCD 4 body in one SDSS field of December 2005: its predicted place, the power to see it, and one reading.

    blind_s19_ccd4_sdss.py place CUTOUTS_WORK OUT
    blind_s19_ccd4_sdss.py measure SDSS_WORK OUT [--unblind]

CUTOUTS_WORK holds the Pan-STARRS1 cutouts, SDSS_WORK the frames g.fits.bz2 and r.fits.bz2 and the Pan-STARRS1 stacks
ps1-g.fits and ps1-r.fits of the same sky. place fits the eight ZTF seasons and three groups of Pan-STARRS1 nights with
REBOUND and writes drawn places. measure reads null places and planted bodies, and the body with --unblind.
Record: PREDICTIONS-blind-s19-ccd4-sdss.md.
"""

import bz2
import io
import math
import sys
import warnings
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import EarthLocation, get_body_barycentric
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS, FITSFixedWarning
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "blind-s19-ccd4" / "nights")]
# REBOUND is imported here first: blind_s19_ccd4_nights puts a package module of the same name on the path.
import human_made as h  # noqa: E402  # isort: skip
import blind_s19_ccd4_nights as z  # noqa: E402  # isort: skip

fit = h.fit
FIT_OUTPUT = HERE / "blind-s19-ccd4" / "astrometry" / "fit-orbit.txt"
# Index 14 of draw-2026-12-26T190001Z.json.
SEED, DRAWS, FLOOR = 41409, 400, 0.10
GROUPS = ((55000, 56100), (56100, 56400), (56400, 57100))
STAMPS = {"r": 53710.33743727, "g": 53710.34075435}
MAGNITUDE = {"r": 22.08, "g": 22.08 + 0.67}
SCALE = 0.396
STATIC = 5.0
CLIP = 6.0


def turn(ra, dec):
    a, d = np.radians(ra), np.radians(dec)
    seen = np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], -1)
    east = np.stack([-np.sin(a), np.cos(a), 0 * a], -1)
    north = np.stack([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)], -1)
    return seen, east, north


def angles(v):
    return np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360, np.degrees(np.arcsin(v[..., 2]))


def pan_places(cutouts):
    """Time, RA, Dec and error of the body in each group of Pan-STARRS1 nights, each group on the ZTF orbit's track."""
    night = object.__new__(z.Night)
    night.survey, night.store, night.step = "ps1", cutouts, z.FINE
    night.state = np.median(z.draws(), 0)
    out = []
    for low, high in GROUPS:
        night.rows = [{**r, "placed": "1"} for r in z.ps1.load_rows(cutouts, "ccd4") if low < float(r["mjd"]) < high]
        night.times = np.array([float(r["mjd"]) for r in night.rows]) + 2400000.5 - 2457000.0
        night.site = z.pan.haleakala(night.times)
        night.track = night.pan_track(night.state)
        maps = night.maps()
        ticks, top, weight = night.stamp(maps, np.zeros(2))
        s, dx, dy = z.peak(ticks, top, weight, 1.28)
        # Matched-filter place error: the PSF's sigma over S, for the PSF of about 1.2 arcsec.
        error = math.hypot(1.2 / 2.3548 * math.sqrt(2) / s, FLOOR)
        each = np.array([0 if m is None else float(m[1][m[1].shape[0] // 2, m[1].shape[1] // 2]) for m in maps])
        mean = (each * night.times).sum() / each.sum()
        spot = z.season_code.sky(night.state, np.array([mean]), z.pan.haleakala(np.array([mean])))[0]
        ra, dec = angles(spot)
        ra, dec = ra + dx / 3600 / math.cos(math.radians(dec)), dec + dy / 3600
        print(f"Pan-STARRS1 {low} to {high}: S {s:.2f}, offset {dx:.2f} {dy:.2f}, error {error:.2f}")
        out.append((mean, ra, dec, error, error))
    return np.array(out)


def site_of(time, name):
    place = {
        "palomar": (-116.8650, 33.3563, 1712),
        "haleakala": (-156.2559, 20.7082, 3055),
        "apache": (-105.820417, 32.780361, 2788),
    }
    lon, lat, height = place[name]
    ground = EarthLocation.from_geodetic(lon * u.deg, lat * u.deg, height * u.m)
    return (get_body_barycentric("earth", time) + ground.get_gcrs_posvel(time)[0]).xyz.to_value(u.au).T


def orbit(table, days, site):
    seen, east, north = turn(table[:, 1], table[:, 2])
    scale = np.array([1, 1, 1, 1e-3, 1e-3, 1e-3])

    def gaps(q):
        miss = (seen - fit.places(q * scale, days, site)) * 206264.806
        return np.r_[(miss * east).sum(1) / table[:, 3], (miss * north).sum(1) / table[:, 4]]

    start = np.median(z.draws(), 0) / scale
    found = least_squares(gaps, start, x_scale="jac", diff_step=1e-7, max_nfev=200)
    _, size, axes = np.linalg.svd(found.jac, full_matrices=False)
    noise = np.random.default_rng(SEED).standard_normal((DRAWS, 6))
    return found, found.x * scale, (found.x + (noise / size) @ axes) * scale


def place(cutouts, out):
    ztf, days, site = h.places(FIT_OUTPUT)
    pan = pan_places(cutouts)
    when = Time(pan[:, 0] + 2457000.0, format="jd", scale="utc")
    table = np.vstack([ztf, pan])
    days = np.r_[days, (when.tdb - fit.START).to_value(u.day)]
    site = np.vstack([site, site_of(when, "haleakala")])
    found, best, drawn = orbit(table, days, site)
    print(f"chi-square {2 * found.cost:.1f} on {2 * len(table) - 6}")
    print("misses of the Pan-STARRS1 groups in their errors:", np.round(found.fun.reshape(2, -1)[:, 8:], 2).tolist())
    time = Time(list(STAMPS.values()), format="mjd", scale="tai")
    look, then = site_of(time, "apache"), (time.tdb - fit.START).to_value(u.day)
    ra, dec = angles(fit.places(best, then, look))
    spots = np.array([angles(fit.places(s, then[:1], look[:1])[0]) for s in drawn])
    x, y = (spots[:, 0] - ra[0]) * np.cos(np.radians(dec[0])) * 3600, (spots[:, 1] - dec[0]) * 3600
    size, _ = np.linalg.eigh(np.cov(x, y))
    print(f"r {ra[0]:.6f} {dec[0]:.6f}; g {ra[1]:.6f} {dec[1]:.6f};", end=" ")
    print(f"error {size[1] ** 0.5:.2f} by {size[0] ** 0.5:.2f} arcsec")
    rows = [f"{a:.7f}\t{b:.7f}" for a, b in np.vstack([[ra[0], dec[0]], [ra[1], dec[1]], spots])]
    (out / "sdss-places.tsv").write_text("ra\tdec\n" + "\n".join(rows) + "\n")


def frame(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        with fits.open(io.BytesIO(bz2.decompress(path.read_bytes()))) as f:
            return np.array(f[0].data, float), WCS(f[0].header)


def robust(v):
    low, middle, high = np.nanpercentile(v, [16, 50, 84])
    return middle, (high - low) / 2


def width_of_stars(data, scatter):
    """Median Gaussian sigma of unsaturated stars, in pixels, from their second moments in a 13-pixel box."""
    found = []
    peaks = np.argwhere((data > 40 * scatter) & (data < 400 * scatter))
    for r, c in peaks:
        if not (8 < r < data.shape[0] - 9 and 40 < c < data.shape[1] - 9):
            continue
        box = data[r - 6 : r + 7, c - 6 : c + 7]
        if box.max() > data[r, c]:
            continue
        near = box[4:9, 4:9]
        curve = [2 * near[2, 2] - near[2, 1] - near[2, 3], 2 * near[2, 2] - near[1, 2] - near[3, 2]]
        if min(curve) > 0:
            found.append(math.sqrt(2 * near[2, 2] / sum(curve)))
    return float(np.median(found)), len(found)


def maps_of(work, band):
    """Matched-filter numerator, weight (flux in units of the body's own) and WCS of one band."""
    data, wcs = frame(work / f"{band}.fits.bz2")
    middle, scatter = robust(data[:, :300])
    sigma, stars = width_of_stars(data - middle, scatter)
    axis = np.arange(-8, 9)
    psf = np.exp(-(axis**2 + axis[:, None] ** 2) / 2 / sigma**2)
    psf /= psf.sum()
    deep, header = z.ps1.read_image(work / f"ps1-{band}.fits")
    deep_wcs = WCS(header)
    sky, grain = robust(deep)
    wide = np.exp(-(np.arange(-10, 11) ** 2 + np.arange(-10, 11)[:, None] ** 2) / 2 / 2.4**2)
    wide /= wide.sum()
    smooth = fftconvolve(np.nan_to_num(deep - sky), wide, mode="same") / grain / math.sqrt((wide**2).sum())
    yy, xx = np.mgrid[: data.shape[0], :60]
    ra, dec = wcs.all_pix2world(xx, yy, 0)
    px, py = deep_wcs.all_world2pix(ra, dec, 0)
    static = map_coordinates(smooth, [py, px], order=1, cval=np.nan) > STATIC
    value = (data - middle)[:, :60]
    good = ~static & (np.abs(value) < CLIP * scatter)
    unit = 10 ** (-0.4 * (MAGNITUDE[band] - 22.5))
    print(
        f"{band}: PSF sigma {sigma * SCALE:.2f} arcsec from {stars} stars, noise {scatter:.4f} nanomaggies a pixel,",
        end=" ",
    )
    print(f"clear share {good.mean():.2f}, S of the body in the open {unit / scatter * math.sqrt((psf**2).sum()):.2f}")
    return value, good, psf, unit, scatter, wcs, sigma


def layers(held, planted=None):
    value, good, psf, unit, scatter, _, sigma = held
    if planted is not None:
        yy, xx = np.mgrid[: value.shape[0], : value.shape[1]]
        value = value.copy()
        for x, y in planted:
            value += unit / (2 * math.pi * sigma**2) * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2 / sigma**2)
    pad = ((8, 8), (8, 8))
    keep = np.pad(good / scatter**2, pad)
    top = fftconvolve(np.pad(np.where(good, value, 0.0), pad) * keep, psf, mode="same")[8:-8, 8:-8] * unit
    weight = np.clip(fftconvolve(keep, psf**2, mode="same")[8:-8, 8:-8], 0, None) * unit**2
    return top, weight


def score(stacks, tracks, down):
    """Largest S over the drawn places moved down the edge, and the best draw; a place below a tenth of the
    open weight counts as unseen."""
    top = weight = 0.0
    for (a, w), t in zip(stacks, tracks, strict=True):
        at = [t[:, 1] + down, t[:, 0]]
        top = top + map_coordinates(a, at, order=1, cval=0.0)
        weight = weight + map_coordinates(w, at, order=1, cval=0.0)
    full = sum(float(w.max()) for _, w in stacks)
    s = np.where(weight > 0.1 * full, top / np.sqrt(np.maximum(weight, 1e-30)), -np.inf)
    k = int(np.argmax(s))
    return float(s[k]), k, float(np.isfinite(s).mean())


def measure(work, out, unblind):
    spots = np.loadtxt(out / "sdss-places.tsv", skiprows=1)
    held = [maps_of(work, band) for band in ("r", "g")]
    tracks = []
    for k, one in enumerate(held):
        ra, dec = spots[2:].T + (spots[k] - spots[0])[:, None]
        tracks.append(np.stack(one[5].all_world2pix(ra, dec, 0), 1))
        tracks[-1] = np.vstack([np.array(one[5].all_world2pix(*spots[k], 0))[None], tracks[-1]])
    print("best place in r, pixels:", np.round(tracks[0][0], 1).tolist(), "in g:", np.round(tracks[1][0], 1).tolist())
    home, rows = tracks[0][0, 1], held[0][0].shape[0]
    downs = np.array([d for d in np.arange(-1500, 1500, 25.0) if 40 < home + d < rows - 40 and abs(d) >= 50])
    plain = [layers(one) for one in held]
    null = np.array([score(plain, tracks, d) for d in downs])
    null = null[null[:, 2] > 0.2]
    print(
        f"null places {len(null)}: median {np.median(null[:, 0]):.2f}, largest {np.sort(null[:, 0])[::-1][:5].round(2)}"
    )
    draws = np.arange(1, 1 + len(downs)) * 3 % DRAWS + 1
    seen = []
    for half in (slice(0, None, 2), slice(1, None, 2)):
        bodies = [[(t[k, 0], t[k, 1] + d) for k, d in zip(draws[half], downs[half], strict=True)] for t in tracks]
        filled = [layers(one, b) for one, b in zip(held, bodies, strict=True)]
        seen += [score(filled, tracks, d)[0] for d in downs[half]]
    seen = np.array(seen)
    bar = null[:, 0].max()
    print(f"planted {len(seen)}: median S {np.median(seen):.2f}, above the largest null {(seen > bar).mean():.2f}")
    if unblind:
        s, k, share = score(plain, tracks, 0.0)
        gap = (
            (spots[k + 1] - spots[0]) * 3600 * np.array([math.cos(math.radians(spots[0, 1])), 1]) if k else np.zeros(2)
        )
        print(f"body: S {s:.2f}, {(null[:, 0] >= s).sum()} of {len(null)} null places as high,", end=" ")
        print(f"places covered {share:.2f},", end=" ")
        print(f"offset {gap[0]:.2f} {gap[1]:.2f} arcsec")
        for name, one, t in zip("rg", plain, tracks, strict=True):
            print(f"  {name} alone at that place: S {score([one], [t[k : k + 1]], 0.0)[0]:.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "place":
        place(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        measure(Path(sys.argv[2]), Path(sys.argv[3]), "--unblind" in sys.argv)
