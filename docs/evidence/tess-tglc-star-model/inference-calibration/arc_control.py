"""Compare independent dynamics on simultaneous TESS lines of sight in a common solar frame."""

import importlib
import json
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time
from scipy.spatial.transform import Rotation


def elements(line, mu):
    fields = line.split()
    if fields[3] != "K2669":
        raise ValueError("expected 2026 June 9 elements")
    mean, peri, node, inc = np.deg2rad(np.array(fields[4:8], float))
    e, a = float(fields[8]), float(fields[10])
    anomaly = mean
    for _ in range(8):
        anomaly -= (anomaly - e * np.sin(anomaly) - mean) / (1 - e * np.cos(anomaly))
    c, s, b = np.cos(anomaly), np.sin(anomaly), np.sqrt(1 - e**2)
    rotation = Rotation.from_euler("ZXZ", [node, inc, peri])
    position = rotation.apply(a * np.array([c - e, b * s, 0.0]))
    velocity = rotation.apply(np.sqrt(mu / a) / (1 - e * c) * np.array([-s, b * c, 0.0]))
    return position, velocity


def run(root):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    orbit = importlib.import_module("blind_s19_cross_data")
    observer = importlib.import_module("blind_search_s19")
    lambert = importlib.import_module("adam_core.dynamics.lambert")
    gauss = importlib.import_module("adam_core.orbit_determination.algorithms.gauss")
    cov = importlib.import_module("adam_core.coordinates.covariances")
    t = np.load(root / "matched/binned/time.npy")[[0, 47, 95, 189]]
    mu = orbit.GM_SUN
    rotation = Rotation.from_euler("x", 84381.448 / 3600, degrees=True)
    craft = rotation.inv().apply(observer.tess_positions(root / "matched/stage2", 19, t))
    epoch = Time("2026-06-09", scale="tt").tdb.jd - 2457000
    table = (root / "Distant.txt").read_text().splitlines()
    result = {}
    for name in ("2007 XV50", "2018 PO175"):
        (line,) = [row for row in table if name in row]
        p, v = elements(line, mu)
        truth = orbit.kepler(p[None], v[None], t - epoch)[0]
        endpoints = truth[[0, -1]].ravel()

        def solve(samples):
            r1, r2 = samples[:, :3].copy(), samples[:, 3:].copy()
            u, _ = lambert.solve_lambert(r1, r2, float(t[-1] - t[0]), mu=mu)
            return orbit.kepler(r1, u, t[1:2] - t[0])[:, 0]

        def miss(predicted, truth=truth):
            a, b = predicted - craft[1], truth[1] - craft[1]
            return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b), axis=-1), a @ b)) * 3600 / 21

        points, w, wc = cov.sample_covariance_sigma_points(endpoints, 1e-12 * np.eye(6))
        propagated = solve(points)
        estimate = cov.weighted_covariance(w @ propagated, propagated, wc)
        offsets = np.eye(6) * 1e-6
        diff = (solve(endpoints + offsets) - solve(endpoints - offsets)) / 2
        linear = diff.T @ diff
        select = [0, 2, 3]
        q = rotation.apply(truth[select] - craft[select])
        lon = np.arctan2(q[:, 1], q[:, 0])
        lat = np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1]))
        candidates = gauss.gaussIOD(
            np.degrees(np.column_stack((lon % (2 * np.pi), lat))),
            t[select] + 56999.5,
            craft[select],
            light_time=False,
            mu=mu,
        )
        errors = []
        if len(candidates):
            if candidates.coordinates.frame != "ecliptic":
                raise ValueError("unexpected orbit frame")
            states = candidates.coordinates.values
            errors = miss(orbit.kepler(states[:, :3], states[:, 3:], t[1:2] - t[2])[:, 0]).tolist()
        result[name] = {
            "lambert_px": float(miss(solve(endpoints[None]))[0]),
            "gauss_px": errors,
            "relative_covariance_difference": float(np.linalg.norm(estimate - linear) / np.linalg.norm(linear)),
        }
    return result


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False))
