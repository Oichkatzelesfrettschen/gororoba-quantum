"""Project both spin poles and compare resolved color and Balmer proxies."""

import csv
import json
import os
from pathlib import Path

import numpy as np
import sky
from astropy.io import fits
from astropy.wcs import WCS

import parallel


def disk(job):
    name, gas, z = job
    theta, inc = np.deg2rad([gas["pa_deg"], gas["inc_deg"]])
    along = np.array([np.sin(theta), np.cos(theta)])
    minor = np.array([np.cos(theta), -np.sin(theta)])
    spins = np.array([[*np.multiply(np.sin(inc), minor), sg * np.cos(inc)] for sg in [1, -1]])
    with fits.open(Path(os.environ["X"]) / f"manga-{name}-LOGCUBE.fits.gz") as hdus:
        wave = hdus["WAVE"].data / (1 + z)
        hdr = hdus["FLUX"].header.copy()
        hdr["PLATEID"] = str(hdr["PLATEID"])
        wc = WCS(hdr, fix=False).celestial
        y, x = np.indices(hdus["FLUX"].data.shape[1:])
        ra, dec = wc.all_pix2world(x, y, 0)
        a, b = wc.wcs.crval
        pos = np.stack([(ra - a) * np.cos(np.deg2rad(b)), dec - b], axis=-1) * 3600
        if not np.allclose(2 * (wc.wcs.crpix - 1), x.shape[::-1]):
            raise ValueError("unexpected WCS origin")
        pos = pos[1:, 1:]
        if np.max(np.linalg.norm(pos + pos[::-1, ::-1], axis=2)) >= 0.05:
            raise ValueError("reflection misses sky center")
        mid = (pos @ minor > 1.5) & (np.linalg.norm(pos + pos[::-1, ::-1], axis=2) < 0.05)
        flux = hdus["FLUX"].data[:, 1:, 1:].astype(float)
        valid = (hdus["MASK"].data[:, 1:, 1:] == 0) & (hdus["IVAR"].data[:, 1:, 1:] > 0) & np.isfinite(flux)

        def band(lo, hi):
            idx = (wave > lo) & (wave < hi)
            return np.median(flux[idx], axis=0), valid[idx].all(axis=0)

        def line(c):
            v = 299792.458 * (wave / c - 1)
            core = abs(v) < 400
            edges = (abs(v) > 470) & (abs(v) < 610)
            sig = flux[core] - np.median(flux[edges], axis=0)
            ok = valid[core | edges].all(axis=0) & (sig.max(0) > 5 * flux[edges].std(0)) & (sig.sum(0) > 0)
            return sig.sum(0) * np.median(np.diff(wave[core])), ok

        def contrast(red, blue):
            r, ok = red
            g, other = blue
            eligible = ok & other & (r > 0) & (g > 0)
            m = mid & eligible & eligible[::-1, ::-1]
            diff = 2.5 * np.log10((r[m] * g[::-1, ::-1][m]) / (g[m] * r[::-1, ::-1][m]))
            return dict(
                pairs=len(diff),
                median_mag=float(np.median(diff)) if len(diff) >= 5 else None,
                positive=int((diff > 0).sum()),
            )

        color = contrast(band(6100, 6400), band(4450, 4700))
        balmer = contrast(line(6564.61), line(4862.68))
        xy = pos.reshape(-1, 2)
        zz = -(xy @ spins[:, :2].T) / spins[:, 2]
        xyz = np.concatenate([np.broadcast_to(xy[:, None, :], (len(xy), 2, 2)), zz[:, :, None]], axis=2)
        radius = np.linalg.norm(xyz, axis=2)
        vel = np.cross(spins, xyz)[:, :, 2] / np.maximum(radius, 0.01)
        if np.max(abs(vel[:, 0] - vel[:, 1])) >= 1e-12 or not np.allclose(zz[:, 0], -zz[:, 1]):
            raise ValueError("pole mismatch")
        if not np.allclose(vel[:, 0] * np.maximum(radius[:, 0], 0.01), np.sin(inc) * (xy @ along)):
            raise ValueError("wrong sign")
        return dict(
            name=name,
            spin_E_N_away=spins.tolist(),
            max_velocity_difference=float(abs(vel[:, 0] - vel[:, 1]).max()),
            color=color,
            balmer=balmer,
        )


if __name__ == "__main__":
    rows = json.loads((sky.HERE.parents[1] / "signed-field-control/real_record.json").read_text())["galaxies"]
    with (Path(os.environ["TABLE"])).open() as f:
        z = {r["plateifu"]: float(r["z"]) for r in csv.DictReader(f) if r["plateifu"] in sky.CUBES}
    jobs = [(r["plateifu"], r["gas"], z[r["plateifu"]]) for r in rows if r["plateifu"] in sky.CUBES]
    if len(jobs) != 3:
        raise ValueError("missing galaxy")
    print(json.dumps(parallel.ordered_map(disk, jobs, min_items=2), indent=2, allow_nan=False))
