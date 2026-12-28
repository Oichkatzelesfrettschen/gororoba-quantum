"""Test signed spectral, stellar and measured orbital predictions against archive samples."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import arc_control
import blind_s19_ccd4_seasons as seasons
import blind_s19_cross_data as orbit
import blind_search_s19 as search
import chromatic_fit as color
import numpy as np
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel
from astropy.io import fits
from astropy.time import Time
from astropy.utils import iers
from astropy.wcs import WCS
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

import parallel
from tess.detector_controls import line_velocity, spectral_lag

HERE = Path(__file__).resolve().parent
CUBES = ("10213-1902", "10215-1902", "10217-1902")


def verify(root, field, table=None):
    for base, manifest in ((root, "inputs.sha256"), (field, "field.sha256")):
        for line in (HERE / manifest).read_text().splitlines():
            digest, rel = line.split()
            path = (base / rel).resolve(strict=True)
            if not path.is_relative_to(base.resolve()):
                raise ValueError("input leaves archive")
            with path.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                    raise ValueError(f"input changed: {rel}")
    if (
        table is not None
        and hashlib.sha256(table.read_bytes()).hexdigest()
        != "53d10bde89d6dd38e64c1c06c37378dc2881ef466699a4463311876d1fb5dbf1"
    ):
        raise ValueError("wrong redshift catalog")


def spectral(job):
    root, name, pa, stellar, z = job
    with fits.open(root / f"manga-{name}-LOGCUBE.fits.gz") as h:
        if h[0].header["PLATEIFU"] != name:
            raise ValueError("wrong galaxy")
        wave = h["WAVE"].data.astype(float)
        center = 6564.61 * (1 + z)
        use = abs(wave / center - 1) < 0.0022
        f = h["FLUX"].data[use]
        good = ((h["IVAR"].data[use] > 0) & (h["MASK"].data[use] == 0) & np.isfinite(f)).all(axis=0)
        header = h["FLUX"].header.copy()
        header["PLATEID"] = str(header["PLATEID"])
        wcs = WCS(header, fix=False).celestial
        y, x = np.nonzero(good)
        ra, dec = wcs.all_pix2world(x, y, 0)
        ra0, dec0 = wcs.wcs.crval
        theta = np.deg2rad(pa)
        along = 3600 * ((ra - ra0) * np.cos(np.deg2rad(dec0)) * np.sin(theta) + (dec - dec0) * np.cos(theta))
        v, strong = line_velocity(wave[use], f[:, good].T, center)
        left, right = v[along[strong] < -1.5], v[along[strong] > 1.5]
        delta = None if min(len(left), len(right)) < 5 else float(np.median(right) - np.median(left))
        theta = np.deg2rad(stellar)
        projected = 3600 * ((ra - ra0) * np.cos(np.deg2rad(dec0)) * np.sin(theta) + (dec - dec0) * np.cos(theta))
        lags = []
        for lo, hi in ((4050, 4800), (5100, 5800)):
            band = (wave > lo * (1 + z)) & (wave < hi * (1 + z))
            flux = h["FLUX"].data[band][:, good]
            clean = (h["MASK"].data[band][:, good] == 0) & (h["IVAR"].data[band][:, good] > 0)
            stable = clean.all(0) & np.isfinite(flux).all(0)
            scale = np.median(flux, axis=0)
            halves = []
            for side in (-1, 1):
                selected = stable & (scale > 0) & (projected * side > 1.5)
                if selected.sum() < 5:
                    raise ValueError("insufficient absorption spectra")
                halves.append(np.median(flux[:, selected] / scale[selected], axis=1))
            lags.append(spectral_lag(*halves))
        return name, dict(
            stellar_lags=lags, valid=len(x), strong_sides=[len(left), len(right)], receding_minus_approaching_kms=delta
        )


def horizons(path):
    text = json.loads(path.read_text())["result"]
    if "Center body name: TESS (spacecraft) (-95)" not in text or "JDUT" not in text or "(ICRF)" not in text:
        raise ValueError("wrong observer or frame")
    rows = csv.reader(text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines())
    jd, ra, dec = np.array([[float(r[i]) for i in (0, 3, 4)] for r in rows]).T
    if not (np.diff(jd) > 0).all() or not np.isfinite([jd, ra, dec]).all():
        raise ValueError("invalid ephemeris")
    return Time(jd, format="jd", scale="utc").tdb.jd - 2457000, ra, dec


def angle(a, b):
    return 206264.806247 * np.arctan2(np.linalg.norm(np.cross(a, b), axis=1), (a * b).sum(1))


def dynamics(epoch, state, t, craft, truth):
    """Integrate the catalog state backward in barycentric coordinates."""
    dt = t - (epoch.jd - 2457000)
    grid = np.arange(-2600.0, 11.0, 10.0)
    dates = Time(epoch.jd + grid, format="jd", scale="tdb")
    masses = color.ex.held.a.MASSES
    places = np.stack(
        [get_body_barycentric_posvel(name, dates)[0].xyz.to_value("au").T for name in ("sun", *masses)], axis=1
    )
    bodies = CubicSpline(grid, places, extrapolate=False)
    mu = orbit.GM_SUN * np.array([1 + 6e-6, *masses.values()])
    site = craft + bodies(dt)[:, 0]
    simple = seasons.sky(state, dt + seasons.T0, site)

    def ode(time, x):
        r = bodies(time) - x[:3]
        return np.r_[x[3:], (mu / np.linalg.norm(r, axis=1) ** 3) @ r]

    def integrate(step):
        fit = solve_ivp(
            ode, (0.0, -2600.0), state, method="DOP853", max_step=step, rtol=1e-11, atol=1e-14, dense_output=True
        )
        if not fit.success or fit.sol is None:
            raise ValueError("orbit integration failed")
        delays = np.zeros_like(dt)
        for _ in range(3):
            line = fit.sol(dt - delays)[:3].T - site
            delays = np.linalg.norm(line, axis=1) / seasons.LIGHT
        return line

    a, b = integrate(20), integrate(10)
    return dict(
        central_median_px=float(np.median(angle(simple, truth)) / 21),
        planets_median_max_px=(np.quantile(angle(b, truth), [0.5, 1]) / 21).tolist(),
        convergence_max_px=float(max(angle(a, b)) / 21),
    )


def observed(job):
    root, field, name, code, cut, coords = job
    iers.conf.auto_download = False
    short = name.split()[1]
    table = (root / "Distant.txt").read_text().splitlines()
    (entry,) = [r for r in table if name in r]
    p, v = arc_control.elements(entry, orbit.GM_SUN)
    rot = Rotation.from_euler("x", 84381.448 / 3600, degrees=True)
    p, v = rot.apply([p, v])
    epoch = Time("2026-06-09", scale="tt").tdb
    t, ra, dec = horizons(root / f"{short.lower()}-tess.json")
    use = (t >= 1814.6) & (t < 1842)
    t = t[use]
    craft = search.tess_positions(field / "stage2", 19, t)
    dt = t - (epoch.jd - 2457000)
    delays = np.zeros_like(t)
    for _ in range(3):
        line = orbit.kepler(p[None], v[None], dt - delays)[0] - craft
        delays = np.linalg.norm(line, axis=1) / seasons.LIGHT
    miss = angle(line, seasons.stack.unit(ra[use], dec[use])) / 21
    rows = [r for r in json.loads((root / f"{short}.json").read_text())[0]["ADES_DF"] if r["stn"] == code]
    times = Time([r["obstime"] for r in rows], scale="utc")
    truth = seasons.stack.unit(*np.array([[float(r["ra"]), float(r["dec"])] for r in rows]).T)
    station = EarthLocation.from_geodetic(*coords)
    earth = get_body_barycentric_posvel("earth", times)[0].xyz.to_value("au").T
    sites = earth + station.get_gcrs_posvel(times)[0].xyz.to_value("au").T
    sun, vel = get_body_barycentric_posvel("sun", epoch)
    state = np.r_[p + sun.xyz.to_value("au"), v + vel.xyz.to_value("au/day")]
    comparison = dynamics(epoch, state, t, craft, seasons.stack.unit(ra[use], dec[use]))
    train = times.utc.decimalyear < cut
    ticks = times.tdb.jd - epoch.jd + seasons.T0
    scale = np.array([0.01] * 3 + [1e-5] * 3)

    def residual(offset):
        return (206265 * (seasons.sky(state + scale * offset, ticks[train], sites[train]) - truth[train])).ravel()

    def predict(start):
        fit = least_squares(residual, start, x_scale="jac", jac="3-point", max_nfev=200)
        if not fit.success or np.linalg.matrix_rank(fit.jac) != 6:
            raise ValueError("unidentified orbit")
        return seasons.sky(state + scale * fit.x, ticks[~train], sites[~train])

    a = predict(np.zeros(6))
    b = predict(np.ones(6))
    error = angle(a, truth[~train])
    return name, dict(
        dynamics=comparison,
        jpl_samples=len(t),
        jpl_median_max_px=[float(np.median(miss)), float(max(miss))],
        station=code,
        train=int(train.sum()),
        test=len(error),
        median_max_arcsec=[float(np.median(error)), float(max(error))],
        start_max_arcsec=float(max(angle(a, b))),
    )


def visit(job):
    iers.conf.auto_download = False
    index, file, origin = job
    cat = np.genfromtxt(file.parent / "october.csv", names=True, delimiter=",")
    h = fits.getheader(file)
    if (h["CCDID"], h["QID"]) != (8, 3):
        raise ValueError("wrong ZTF quadrant")
    row = dict(btjd=h["OBSJD"] - 2457000 + h["EXPTIME"] / 172800, sigma_px=max(h["SEEING"] / 2.35482, 0.75))
    return color.read((index, row, file, cat, 1, origin, True))[:2]


def night(job):
    data, indices, night = job
    train = indices != night
    g, r = [np.flatnonzero((indices == night) & (data["green"] == band)) for band in (True, False)]
    ids, a, b = np.intersect1d(data["star"][g], data["star"][r], return_indices=True)
    if len(ids) < 5:
        raise ValueError("insufficient paired support")
    g, r = g[a], r[b]
    result = {"pairs": len(ids)}
    for label, x in color.cf.designs(data).items():
        if label not in ("zero", "band_zenith", "green_camera"):
            continue
        fit = color.cf.solve(x[train], data["response"][train])
        if fit["coefficients"] is None:
            raise ValueError("rank deficient night")
        error = data["response"] - x @ np.asarray(fit["coefficients"])
        result[label] = ((error[g] - error[r]) ** 2).mean(0).tolist()
    return result


def visits(root):
    iers.conf.auto_download = False
    files = sorted(
        root / line.split()[1]
        for line in (HERE / "inputs.sha256").read_text().splitlines()
        if line.endswith("_sciimg.fits")
    )
    dates = [f.name.split("_")[1][:8] for f in files]
    expected = ["2022" + s for s in ("0925", "0927", "0929", "1004", "1008", "1011", "1013")]
    if dates != sorted(expected * 2):
        raise ValueError("unexpected sample")
    t = np.array([fits.getval(f, "OBSJD") - 2457000 + fits.getval(f, "EXPTIME") / 172800 for f in files])
    held = color.ex.held
    lines = held.a.sky(held.orbit("2022"), t, seasons.observer(t))
    sky = np.degrees(np.column_stack([np.arctan2(lines[:, 1], lines[:, 0]), np.arcsin(lines[:, 2])]))
    records = parallel.ordered_map(visit, [(k, f, sky[k]) for k, f in enumerate(files)], min_items=2)
    data, target = map(color.combine, zip(*records, strict=True))
    if not np.all(target["green"].reshape(-1, 2).sum(1) == 1):
        raise ValueError("unpaired visit")
    index = data["frame"] // 2
    results = parallel.ordered_map(night, [(data, index, i) for i in range(7)], min_items=2)
    angle = np.degrees(np.arctan2(target["camera"][:, 1, 0], target["camera"][:, 0, 0]))
    return dict(
        nights=results,
        orientation_span_deg=float(np.ptp(np.unwrap(angle, period=360))),
        zenith_east_range=np.quantile(target["zenith"][:, 0], [0, 1]).tolist(),
        rms_arcsec={
            k: np.sqrt(np.mean([r[k] for r in results], axis=0)).tolist()
            for k in ("zero", "band_zenith", "green_camera")
        },
    )


def run(root, field, table):
    verify(root, field, table)
    angles = json.loads((HERE.parents[1] / "signed-field-control/real_record.json").read_text())["galaxies"]
    with table.open() as stream:
        z = {r["plateifu"]: float(r["z"]) for r in csv.DictReader(stream) if r["plateifu"] in CUBES}
    jobs = [
        (root, r["plateifu"], r["gas"]["pa_deg"], r["stellar"]["pa_deg"], z[r["plateifu"]])
        for r in angles
        if r["plateifu"] in CUBES
    ]
    if len(jobs) != 3:
        raise ValueError("incomplete spectral sample")
    cubes = dict(parallel.ordered_map(spectral, jobs, min_items=2))
    arcs = dict(
        parallel.ordered_map(
            observed,
            [
                (root, field, "2007 XV50", "F51", 2016, (-156.257, 20.708, 3055)),
                (root, field, "2018 PO175", "I41", 2023, (-116.865, 33.3563, 1712)),
            ],
            min_items=2,
        )
    )
    return dict(halpha=cubes, arcs=arcs, color=visits(root))


if __name__ == "__main__":
    print(json.dumps(run(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
