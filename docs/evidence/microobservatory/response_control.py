"""Test a position confound on artificial stars along the retained rounded tracks."""

import hashlib
import json
from functools import partial
from pathlib import Path

import numpy as np

from parallel import ordered_map
from tess.archive_photometry import aperture, aperture_geometry
from tess.microobservatory import CCD_HEIGHT, CCD_WIDTH, contrasts, measure, utc

RECORD = "5a41699605f2fb21a5545ffa43da9a990fe466bb50ccd42fa670aa56ae8149eb"


def sample(positions, *, defect):
    x, y = np.asarray(positions).T
    dy, dx = np.mgrid[-3:4, -3:4]
    profile = np.exp(-(dx**2 + dy**2) / 2)
    sources = np.zeros((CCD_HEIGHT, CCD_WIDTH))
    sources[y[:, None, None] + dy, x[:, None, None] + dx] = np.rint(np.array([1000, 900, 800])[:, None, None] * profile)
    sky = 300
    gain = np.ones_like(sources)
    gain[defect] = 0.99
    result = []
    for image in (sources + sky, sources * gain + sky, (sources + sky) * gain):
        codes = np.rint(image)
        centers, refined = measure(codes, positions, 4095)
        fixed, _ = aperture(codes, np.asarray(positions))
        area = aperture_geometry(centers)[2].sum(axis=1)
        result.append(np.array([fixed, refined, area]))
    return np.array(result)


def main():
    raw = Path(__file__).with_name("cecilia.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != RECORD:
        raise ValueError("track record differs")
    data = json.loads(raw)
    frames = [r for r in data["frames"] if "flux" in r]
    start = utc(frames[0]["mid_utc"])
    times = np.array([(utc(r["mid_utc"]) - start).total_seconds() / 3600 for r in frames])
    edges = [(utc(t) - start).total_seconds() / 3600 for t in data["boundaries"]]
    positions = np.rint([r["xy"] for r in frames]).astype(int)
    inner = (times >= edges[1]) & (times < edges[2])
    col, row, core, _ = aperture_geometry(positions[inner, 0])
    defect = row[core], col[core]
    print("constructed low-gain pixels", len(np.unique(defect[0] * CCD_WIDTH + defect[1])))
    samples = np.asarray(ordered_map(partial(sample, defect=defect), positions.tolist()))
    for name, values in zip(("uniform", "source only", "source and sky"), samples.transpose(1, 2, 0, 3), strict=True):
        for mode, flux in zip(("fixed", "refined"), values[:2], strict=True):
            result = contrasts(times, flux, edges)
            print(name, mode, result["fractional_drop"], result["passes_contrast"])
        print("target area and frequency", np.unique(values[2, :, 0], return_counts=True))


if __name__ == "__main__":
    main()
