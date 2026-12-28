"""Test conditional velocity estimation on disjoint Sector 20 pixel rectangles."""

import json
import sys

import numpy as np
from astropy.io import fits

import parallel
from tess import pixel_localization as px
from tess.inference_calibration import motion_fit


def site(job):
    data, t = job
    dt = t - t.mean()
    size = data.shape[1]
    path = np.column_stack((7 + 4 * dt, 7 - dt))
    x, y = np.arange(size) - path[:, 0, None], np.arange(size) - path[:, 1, None]
    truth = np.array([0.23, -0.36, 0.17, -0.28, 1.0, 0.8])
    image = px.source_model(truth, x, y, dt).reshape(data.shape)
    axis = np.arange(size)
    spatial = 0.25 ** np.abs(axis[:, None] - axis)
    identity = np.eye(size**2)
    output = {}
    for flux in px.FLUXES:
        for mode, rho, cov in (
            ("white", 0, identity),
            ("gap", 0.95, identity),
            ("joint", 0.95, np.kron(spatial, spatial)),
        ):
            p, stats = motion_fit(data + flux * image, path, t, 1 / 48, rho, cov)
            delta = p[2:4] - truth[2:4]
            hit = None
            if stats["valid"]:
                block = np.array(stats["covariance"])[2:4, 2:4]
                hit = bool(delta @ np.linalg.solve(block, delta) <= px.RADIUS2_95)
            output[f"{flux}_{mode}"] = (float(np.linalg.norm(delta)), hit)
    return output


def run(file):
    with fits.open(file) as h:
        if tuple(h[0].header[k] for k in ("SECTOR", "CAMERA", "CCD")) != (20, 3, 4):
            raise ValueError("unexpected field")
        data = h[1].data
        # A deliberate six-cadence gap tests the transition across missing samples.
        indices = np.flatnonzero((data["QUALITY"] == 0) & np.isfinite(data["TIME"]))[np.r_[0:36, 42:78]]
        t = data["TIME"][indices].astype(float)
        cube = data["FLUX"][indices].astype(float)
    if cube.shape != (72, 96, 96):
        raise ValueError("unexpected cutout")
    jobs = [(cube[:, i : i + 15, j : j + 15], t) for i in range(3, 93, 15) for j in range(3, 93, 15)]
    results = parallel.ordered_map(site, jobs, min_items=2)
    report = {}
    for key in results[0]:
        values = [row[key] for row in results]
        report[key] = {
            "scheduled": len(values),
            "valid": sum(hit is not None for _, hit in values),
            "covered": sum(hit is True for _, hit in values),
            "median_error_px_day": float(np.median([error for error, _ in values])),
        }
    return report


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1]), indent=2, allow_nan=False))
