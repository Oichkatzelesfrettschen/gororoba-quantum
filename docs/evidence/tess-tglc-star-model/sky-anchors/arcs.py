"""Shorten only the training arc, keeping all later test positions fixed."""

import json
import os
from pathlib import Path

import numpy as np
import sky
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

import parallel


def sample(name, code, year):
    iers.conf.auto_download = False
    rows = json.loads((Path(os.environ["X"]) / (name + ".json")).read_text())[0]["ADES_DF"]
    rows = [r for r in rows if r["stn"] == code or (r["obstime"] >= str(year) and r["mode"] == "CCD")]
    st = np.array([r["stn"] for r in rows])
    dates = Time([r["obstime"] for r in rows], scale="utc")
    truth = sky.seasons.stack.unit(*np.array([[float(r["ra"]), float(r["dec"])] for r in rows]).T)
    pos = get_body_barycentric_posvel("earth", dates)[0].xyz.to_value("au").T.copy()
    codes = {s[:3]: s for s in Path("codes.html").read_text().splitlines() if s[:3] in {"705", "G37", "W67"}}
    for site in sorted(set(st)):
        ii = st == site
        if site == code:
            loc = EarthLocation.from_geodetic(
                *{"F51": (-156.257, 20.708, 3055), "I41": (-116.865, 33.3563, 1712)}[code]
            )
        else:
            s = codes[site]
            lam = np.deg2rad(float(s[4:13]))
            u, v = float(s[13:21]), float(s[21:30])
            loc = EarthLocation.from_geocentric(*(6378137 * np.array([u * np.cos(lam), u * np.sin(lam), v])), unit="m")
        pos[ii] += loc.get_gcrs_posvel(dates[ii])[0].xyz.to_value("au").T
    train = (st == code) & (dates.utc.decimalyear < year)
    k = np.argmin(np.where(train, dates.jd, np.inf))
    ticks = dates.tdb.jd - dates.tdb.jd[k] + sky.seasons.T0
    if (train.sum(), (~train).sum()) != {"F51": (84, 45), "I41": (37, 9)}[code]:
        raise ValueError("changed sample")
    return (name, st, code, truth, pos, train, k, ticks, dates.jd - dates.jd[k])


def measure(job):
    (name, st, code, truth, pos, eligible, k, ticks, days), cut = job
    train = eligible & (days <= cut)
    test = ~eligible
    row = dict(name=name, cut=cut, n=int(train.sum()), span=float(days[train].max()))
    if train.sum() < 3:
        row["status"] = "insufficient observations"
        return row
    pole = Rotation.from_euler("x", 84381.448 / 3600, degrees=True).apply([0, 0, 1])
    forecasts = []
    for distance in [35, 50]:
        p = pos[k] + distance * truth[k]
        d = np.cross(pole, p)
        state = np.r_[p, d / np.linalg.norm(d)]
        scale = np.array([0.01] * 3 + [0.004] * 3)

        def predict(x, mask, state=state, scale=scale):
            p0, w = np.split(state + scale * x, 2)
            vel = np.sqrt(2 * sky.seasons.GM / np.linalg.norm(p0) / (1 + w @ w)) * w
            return sky.seasons.sky(np.r_[p0, vel], ticks[mask], pos[mask])

        opt = least_squares(
            lambda x, f=predict: (206265 * (f(x, train) - truth[train])).ravel(),
            np.zeros(6),
            x_scale="jac",
            jac="3-point",
            max_nfev=200,
        )
        if not opt.success or np.linalg.matrix_rank(opt.jac) != 6:
            raise ValueError("unidentified orbit")
        forecasts.append(predict(opt.x, test))
    row["status"] = "both fits rank six"
    row["start_max"] = float(sky.angle(*forecasts).max())
    design = np.column_stack((np.ones(len(days)), days))
    controls = []
    for size in (1, 2):
        coef = np.linalg.lstsq(design[train, :size], truth[train], rcond=None)[0]
        v = design[test, :size] @ coef
        controls.append(v / np.linalg.norm(v, axis=1, keepdims=True))
    for label, m in [("station", st[test] == code), ("other", st[test] != code)]:
        if m.any():
            row[label] = [float(np.median(sky.angle(a[m], truth[test][m]))) for a in forecasts]
            row[label + "_constant_linear"] = [float(np.median(sky.angle(a[m], truth[test][m]))) for a in controls]
    return row


def prepare(args):
    return sample(*args)


if __name__ == "__main__":
    sets = parallel.ordered_map(prepare, [("XV50", "F51", 2016), ("PO175", "I41", 2023)], min_items=2)
    jobs = [(data, cut) for data in sets for cut in (90, 180, 365, 730, 1095, 10000)]
    print(json.dumps(parallel.ordered_map(measure, jobs, min_items=2), indent=2, allow_nan=False))
