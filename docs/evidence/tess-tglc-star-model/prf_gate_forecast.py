"""Forecast the remote-template gates from the SPOC pixel response function models, before any flux is read.

Usage: prf_gate_forecast.py fetch|forecast WORKDIR
fetch downloads the camera 1 PRF images valid from sector 4 (a 5 by 5 grid per CCD, about 512 pixels apart);
forecast samples each image at pixel centers (star at phase 0), crops the 11 by 11 aperture, and prints the
cross-response between every pair of adjacent grid nodes in both directions on the full aperture.
"""

import hashlib
import re
import sys
import urllib.request
from pathlib import Path

import numpy as np
from astropy.io import fits

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel
from tess.remote_template import cross_responses

BASE = "https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s0004/"
ROWS = ("0001", "0513", "1025", "1536", "2048")
COLUMNS = ("0045", "0557", "1069", "1580", "2092")
SAMPLES = 9
CENTER = 58
APERTURE = 11


def fetch_ccd(item):
    folder, ccd = item
    directory = folder / f"cam1_ccd{ccd}"
    directory.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(f"{BASE}cam1_ccd{ccd}/", timeout=60) as response:
        listing = response.read().decode()
    names = sorted(set(re.findall(rf"tess\d+-prf-1-{ccd}-row\d{{4}}-col\d{{4}}\.fits", listing)))
    if len(names) != len(ROWS) * len(COLUMNS):
        raise ValueError("incomplete PRF grid listing")
    for name in names:
        path = directory / name
        if not path.is_file():
            with urllib.request.urlopen(f"{BASE}cam1_ccd{ccd}/{name}", timeout=60) as response:
                path.write_bytes(response.read())
    return [(f"cam1_ccd{ccd}/{name}", hashlib.sha256((directory / name).read_bytes()).hexdigest()) for name in names]


def kernels(folder, ccd):
    """Unit-sum 11 by 11 pixel images of a star at a pixel center, per grid node."""
    taps = CENTER + SAMPLES * np.arange(-(APERTURE // 2), APERTURE // 2 + 1)
    out = {}
    for row in ROWS:
        for column in COLUMNS:
            (path,) = (folder / f"cam1_ccd{ccd}").glob(f"*-prf-1-{ccd}-row{row}-col{column}.fits")
            image = fits.getdata(path, 0).astype(float)
            if image.shape != (13 * SAMPLES, 13 * SAMPLES):
                raise ValueError("unexpected PRF image shape")
            kernel = image[np.ix_(taps, taps)]
            out[row, column] = kernel / kernel.sum()
    return out


def forecast_ccd(item):
    folder, ccd = item
    k = kernels(folder, ccd)
    mask = np.ones((APERTURE, APERTURE), bool)
    rows = []
    for i in range(5):
        for j in range(4):
            for axis, a, b in (
                ("row", (ROWS[j], COLUMNS[i]), (ROWS[j + 1], COLUMNS[i])),
                ("column", (ROWS[i], COLUMNS[j]), (ROWS[i], COLUMNS[j + 1])),
            ):
                forward = cross_responses(k[a][None], k[b][None], mask)[0]
                backward = cross_responses(k[b][None], k[a][None], mask)[0]
                rows.append((ccd, axis, "/".join(a), "/".join(b), f"{forward:.6f}", f"{backward:.6f}"))
    return rows


def main():
    command, folder = sys.argv[1], Path(sys.argv[2])
    if command == "fetch":
        print("path", "sha256", sep="\t")
        for entries in parallel.ordered_map(fetch_ccd, [(folder, c) for c in (1, 2, 3, 4)]):
            for entry in entries:
                print(*entry, sep="\t")
    elif command == "forecast":
        print("ccd", "axis", "node_a", "node_b", "forward", "backward", sep="\t")
        for rows in parallel.ordered_map(forecast_ccd, [(folder, c) for c in (1, 2, 3, 4)]):
            for row in rows:
                print(*row, sep="\t")
    else:
        raise SystemExit("usage: prf_gate_forecast.py fetch|forecast WORKDIR")


if __name__ == "__main__":
    main()
