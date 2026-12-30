"""Exploratory site covariates and identification checks for the frozen factorial sample."""

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from tess import moving_plants as mp  # noqa: E402
from tess import pixel_localization as pixels  # noqa: E402


def conditions(images):
    """Summarize unplanted scenes with a brightness contrast proxy for crowding."""
    good = np.isfinite(images)
    keep = good.all(0)
    if not keep.any():
        raise ValueError("unmeasurable field")
    data = images[:, keep]
    levels = np.median(data, axis=1)
    static = np.median(data - levels[:, None], axis=0)
    residual = data - levels[:, None] - static
    return dict(
        valid=float(good.mean()),
        common_pixels=int(keep.sum()),
        median_e_s=float(np.median(levels)),
        static_p99_minus_median_e_s=float(np.percentile(static, 99) - np.median(static)),
        residual_mad_e_s=float(1.4826 * np.median(abs(residual))),
    )


def summarize(record, cubes):
    schedule = list(itertools.product(pixels.HELD, range(len(pixels.INJECTIONS)), pixels.PHASES, pixels.FLUXES))
    if len(record["plants"]) != len(schedule):
        raise ValueError("incomplete factorial design")
    for row, (site, index, phase, flux) in zip(record["plants"], schedule, strict=True):
        if (row["site"], row["truth"], tuple(row["phase"]), row["flux_e_s"]) != (site, index, tuple(phase), flux):
            raise ValueError("unpaired selection outcome")
    sites = []
    for i in pixels.HELD:
        rows = [r for r in record["plants"] if r["site"] == i]
        stats = []
        for flux in pixels.FLUXES:
            subset = [r for r in rows if r["flux_e_s"] == flux]
            stages = pixels.summarize(subset)
            stats.append(dict(flux_e_s=flux, **stages))
        sites.append(dict(site=i, xy=list(pixels.SITES[i]), scene=conditions(cubes[i]), stages=stats))
    # Every copy of a site has the same scene. A site intercept absorbs any such covariate.
    expanded = np.array(
        [[s["scene"][k] for k in ("median_e_s", "static_p99_minus_median_e_s", "valid")] for s in sites]
    )
    return dict(
        sites=sites,
        site_intercepts=len(sites),
        augmented_rank=int(np.linalg.matrix_rank(np.column_stack([np.eye(len(sites)), expanded]))),
        scope="Exploratory scene proxies on the same sites. Join pixel_localization.json plants by site, truth, "
        "phase and flux. The width was fixed during injection. Follow-up and orbit recovery are unmeasured.",
    )


def build(data):
    record = json.loads((HERE / "pixel_localization.json").read_text())
    _, cubes, _, inputs = mp.read_pixels(data, sites=pixels.SITES)
    mp.require(inputs == record["inputs"], "input changed")
    return summarize(record, cubes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(args.data), indent=1, allow_nan=False) + "\n"
    path = HERE / "site-selection.json"
    if args.write:
        path.write_text(text)
    elif path.read_text() != text:
        raise SystemExit("selection replay differs")
