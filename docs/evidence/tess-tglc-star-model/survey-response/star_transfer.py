"""Check two ZTF stellar color terms against PS1 DR2. Transfer them as a sensitivity test only."""

import hashlib
import json
import sys
from pathlib import Path

import held_seasons as held
import numpy as np
from astropy.io import fits
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
BASE = "https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/2022/"
SOURCES = {
    "ztf-r.fits": BASE + "0810/481551/ztf_20220810481551_000704_zr_c08_o_q3_psfcat.fits",
    "ztf-g.fits": BASE + "1006/454398/ztf_20221006454398_000704_zg_c08_o_q3_psfcat.fits",
    "ps1.csv": "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?ra=84.76823&dec=39.07285"
    "&radius=0.1&nDetections.gte=10&pagesize=5000&columns=%5BraMean,decMean,gMeanPSFMag,rMeanPSFMag,"
    "gMeanKronMag,rMeanKronMag%5D",
}


def fit(color, offset):
    design = np.column_stack([np.ones_like(color), color])
    good = np.isfinite(color) & np.isfinite(offset)
    for step in range(4):
        if good.sum() < 10 or np.ptp(color[good]) < 0.35:
            raise ValueError("insufficient stellar support")
        beta = np.linalg.lstsq(design[good], offset[good], rcond=None)[0]
        residual = offset - design @ beta
        scatter = 1.4826 * np.median(abs(residual[good] - np.median(residual[good])))
        if step < 3:
            good &= abs(residual) < max(0.02, 4 * scatter)
    return dict(
        stars=int(good.sum()),
        intercept=beta[0],
        slope=beta[1],
        mad_sigma=scatter,
        color_range=[color[good].min(), color[good].max()],
    )


def match(task):
    data, band = task
    cat = np.genfromtxt(data / "ps1.csv", delimiter=",", names=True)
    stars = fits.getdata(data / f"ztf-{band}.fits", 1)
    header = fits.getheader(data / f"ztf-{band}.fits")
    origin = np.array([84.76823, 39.07285])
    scale = 3600 * np.array([np.cos(np.deg2rad(origin[1])), 1])
    ref = (np.column_stack([cat["raMean"], cat["decMean"]]) - origin) * scale
    where = (np.column_stack([stars["ra"], stars["dec"]]) - origin) * scale
    dist, idx = cKDTree(where).query(ref, k=2)
    chosen = stars[idx[:, 0]]
    color = cat["gMeanPSFMag"] - cat["rMeanPSFMag"]
    ok = (dist[:, 0] < 0.6) & (dist[:, 1] > 3) & (cKDTree(ref).query(ref, k=2)[0][:, 1] > 3)
    ok &= (chosen["flags"] == 0) & (chosen["snr"] > 30) & (chosen["flux"] > 0) & (color > 0) & (color < 1.5)
    for b in "gr":
        v = cat[b + "MeanPSFMag"]
        ok &= (v > 15) & (v < 19) & (abs(v - cat[b + "MeanKronMag"]) < 0.08)
    delta = cat[band + "MeanPSFMag"][ok] + 2.5 * np.log10(chosen["flux"][ok].astype(float)) - header["MAGZP"]
    return dict(band=band, matched=int(ok.sum()), header_term=header["CLRCOEFF"], **fit(color[ok], delta))


def transfer(g, r):
    denom = 1 - g["slope"] + r["slope"]
    if abs(denom) < 0.1:
        raise ValueError("unstable color solution")
    c = (g["magnitude"] - r["magnitude"] + g["intercept"] - r["intercept"]) / denom
    for b in [g, r]:
        if not b["color_range"][0] <= c <= b["color_range"][1]:
            raise ValueError("color extrapolation")
    return dict(g_minus_r=c, **{b["band"]: b["magnitude"] + b["intercept"] + b["slope"] * c for b in [g, r]})


def main(data):
    held_data = json.loads((HERE / "held-seasons.json").read_text())
    fits_by_band = held.a.parallel.ordered_map(match, [(data, b) for b in "gr"], min_items=2)
    for b in fits_by_band:
        b.update(held_data["header_zero_points"]["z" + b["band"]])
    return dict(
        sources=SOURCES,
        sha256={f: hashlib.sha256((data / f).read_bytes()).hexdigest() for f in SOURCES},
        stellar_fits=fits_by_band,
        constant_color_sensitivity=transfer(*fits_by_band),
        limit="One detector pair only. Shared stars with pipeline calibration are possible. "
        "The time series lacks per-frame stellar transfer and difference-image throughput corrections.",
    )


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=1, allow_nan=False))
