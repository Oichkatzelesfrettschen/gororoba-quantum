"""Replay the signed-field experiment with masked, direction-specific noise operators."""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
import sys
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy.special import ndtr, stdtrit

import parallel
from tess.inference_calibration import empirical_kernel, project, spatial_action


def slopes(f, p, x, y, beam):
    def velocity(z):
        return f.smeared_velocity(z, x, y, beam)

    return np.stack([(velocity(p + h) - velocity(p - h)) / (2 * h.sum()) for h in np.diag(f.STEPS)], axis=-1)


def measure(j, keep, noise, sigma, kernel):
    design = j[keep]
    scale = np.broadcast_to(sigma, keep.shape)[keep]
    q = project(design, scale, spatial_action(keep, kernel), interior=True)
    offset = q.influence @ noise[keep]
    residual = np.zeros_like(noise)
    residual[keep] = (noise[keep] - design @ offset) / scale
    apply = spatial_action(keep, empirical_kernel(residual, keep))
    u = q.influence[1] * scale
    estimate = float(u @ apply(u[:, None])[:, 0])
    known = spatial_action(keep, empirical_kernel(noise, keep))
    oracle = float(q.influence[1] @ known(q.influence[1, :, None])[:, 0])
    return np.degrees(
        [offset[1], np.sqrt(q.nominal[1, 1]), np.sqrt(q.covariance[1, 1]), np.sqrt(estimate), np.sqrt(oracle)]
    )


def disk(item):
    f = importlib.import_module("signed_field")
    index, value = item
    d = f.make_truth(index, value)
    x, y = f.sky_offsets(f.make_wcs())
    p = np.array([d.vsys, d.pa_rad, d.inc_rad, d.vmax, d.rturn])
    beam = f.beam_kernel(d.beam_fwhm)
    j = slopes(f, p, x, y, beam)
    sigma = f.NOISE_RMS_KMS
    s = d.beam_fwhm * f.FWHM_TO_SIGMA / f.PIXEL_ARCSEC
    grid = np.arange(1 - f.NPIX, f.NPIX)
    kernel = sigma**2 * np.exp(-(grid[:, None] ** 2 + grid**2) / (4 * s**2))
    radial = np.hypot(x, y)
    circle = radial <= np.quantile(radial, 0.7)
    lane = np.abs(y - 0.4 * x)
    masks = {"random": ~d.mask, "circle": circle, "bar": np.abs(x) < 21, "lane": lane > np.quantile(lane, 0.3)}
    values = {name: measure(j, keep, d.noise, sigma, kernel) for name, keep in masks.items()}
    # Transform marginal ranks on the same field. The Gaussian kernel becomes a misspecified control.
    heavy = sigma * stdtrit(3, ndtr(d.noise / sigma)) / np.sqrt(3)
    values["t3"] = measure(j, circle, heavy, sigma, kernel)
    if index in (1, 93):
        radius = f.disk_geometry(*p, x, y)[1]
        light = f.convolve_fft(np.exp(-radius / p[4]), beam)
        values["cut"] = measure(j, (~d.mask) & (light >= 0.001 * light.max()), d.noise, sigma, kernel)
        data = f.observed_map(d, x, y)
        fits = [f.fit_disk(data, mask, d.beam_fwhm, x, y) for mask in (d.mask, d.mask | (light < 0.001 * light.max()))]
        if any(r["at_bound"] or not r["converged"] for r in fits):
            raise ValueError("ineligible disk refit")
        values["refit"] = [r["pa_sigma_deg"] for r in fits]
    return values


def real(item):
    f = importlib.import_module("signed_field")
    file, row, phi = item
    maps = f.read_maps(file)
    x, y = maps["east"], maps["north"]
    header = fits.getheader(file, "STELLAR_VEL")
    cd = header["CD1_1"] if "CD1_1" in header else header["CDELT1"] * header.get("PC1_1", 1.0)
    valid = (x[:, :-1] != 0) & (x[:, 1:] != 0) & (np.abs(x) < 1000)[:, :-1] & (np.abs(x) < 1000)[:, 1:]
    step = np.median(np.diff(x, axis=1)[valid])
    result = {"wcs": bool(step * cd > 0), "east_step": float(step), "id": row["plateifu"]}
    for label in ("gas", "stellar"):
        fit = row[label]
        angle = fit["pa_deg"]
        result[label] = [abs((angle - phi + 90) % 180 - 90), abs((angle + phi + 90) % 180 - 90)]
        if fit["at_bound"] or not fit["converged"]:
            continue
        p = np.array([fit["vsys"], np.radians(angle), np.radians(fit["inc_deg"]), fit["vmax"], fit["rturn"]])
        beam = f.beam_kernel(f.REAL_BEAM_FWHM)
        design = slopes(f, p, x, y, beam)
        residual = maps[label + "_v"] - f.smeared_velocity(p, x, y, beam)
        keep = ~maps[label + "_mask"]
        scale = maps[label + "_sigma"]
        kernel = empirical_kernel(residual / scale, keep)
        action = spatial_action(keep, kernel)
        sd = scale[keep, None]
        q = project(design[keep], sd[:, 0], lambda a, sd=sd, action=action: sd * action(sd * a), interior=True)
        result[label + "_sigma"] = float(np.degrees(np.sqrt(q.covariance[1, 1])))
    if all(k + "_sigma" in result for k in ("gas", "stellar")):
        result["difference_ratio"] = row["pa_diff_deg"] / np.hypot(result["gas_sigma"], result["stellar_sigma"])
    return result


def run(root):
    source = root / "docs/evidence/signed-field-control"
    if hashlib.sha256((source / "signed_field.py").read_bytes()).hexdigest() not in {
        "928f7d281ce0fd7d51cf9c0528287ff532bf1da1befe5c6eacf8d06b0213a19c",
        "81be9323b1f0b4fc576674f9b1cdbdc431e2a938987de66e8b9495998de907f7",
    }:
        raise ValueError("signed field producer differs")
    f = importlib.import_module("signed_field")
    if Path(f.__file__).resolve() != (source / "signed_field.py").resolve():
        raise ValueError("wrong signed field import root")
    values = parallel.ordered_map(disk, list(enumerate(f.draw_values(100))), min_items=2)
    output = {}
    for key in ("random", "circle", "bar", "lane", "t3"):
        shift, nominal, model, empirical, known = np.array([v[key] for v in values]).T
        output[key] = {
            "hits_diagonal_gaussian_residual_input": [
                int((np.abs(shift) < s).sum()) for s in (nominal, model, empirical, known)
            ],
            "median_model_inflation": float(np.median(model / nominal)),
        }
    output["cut_sigma_ratio"] = {str(i): values[i]["cut"][1] / values[i]["random"][1] for i in (1, 93)}
    output["refit_uncut_cut_deg"] = {str(i): values[i]["refit"] for i in (1, 93)}
    with (root / "dapall_selection.csv").open() as stream:
        catalog = {r["plateifu"]: float(r["nsa_elpetro_phi"]) for r in csv.DictReader(stream)}
    files = {}
    for entry in json.loads((source / "real_galaxies.json").read_text())["galaxies"]:
        path = (root / entry["file"]).resolve(strict=True)
        if not path.is_relative_to(root.resolve()) or not path.name.endswith(".fits.gz"):
            raise ValueError("invalid map path")
        files[entry["plateifu"]] = path
    rows = json.loads((source / "real_record.json").read_text())["galaxies"]
    if len({r["plateifu"] for r in rows}) != 40 or len(rows) != 40:
        raise ValueError("incomplete sample")
    jobs = [(files[r["plateifu"]], r, catalog[r["plateifu"]]) for r in rows]
    pairs = parallel.ordered_map(real, jobs, min_items=2)
    output["wcs_matches"] = sum(p["wcs"] for p in pairs)
    for label in ("stellar", "gas"):
        output[label + "_direct_reflected_deg"] = np.median([p[label] for p in pairs], axis=0).tolist()
    ratios = [p["difference_ratio"] for p in pairs if "difference_ratio" in p]
    output["interior_pairs"] = len(ratios)
    output["within_combined_error"] = sum(float(z) < 1 for z in ratios)
    return output


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False))
