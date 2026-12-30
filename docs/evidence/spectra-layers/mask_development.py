#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Which pixels of the 380 files already read carry each named SPPIXMASK bit in the and_mask, how noisy they are, and
whether BRIGHTSKY pixels help: mask-development.json.

  mask_development.py --data DIR     DIR holds the templates and the `lite` files of both earlier selections

Exploratory: every file was open before. Noise is flux less its running median, in units of the stated error, so 1 is
right; empty-sky fibers show it without a source. The recovery test adds a scaled science spectrum to a real sky fiber.
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from astropy.io import fits
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import sky_and_repeats as study  # noqa: E402
import spectra_sdss as first  # noqa: E402

import parallel  # noqa: E402
from spectra.classify import best_by_class, decide  # noqa: E402
from spectra.record import fatal_pixels, make_record  # noqa: E402
from spectra.redshift import Template, load_templates  # noqa: E402

BITS = {
    **{"NOPLUG": 0, "BADTRACE": 1, "BADFLAT": 2, "BADARC": 3, "MANYBADCOLUMNS": 4, "MANYREJECTED": 5, "LARGESHIFT": 6},
    **{"BADSKYFIBER": 7, "NEARWHOPPER": 8, "WHOPPER": 9, "SMEARIMAGE": 10, "SMEARHIGHSN": 11, "SMEARMEDSN": 12},
    **{"NEARBADPIXEL": 16, "LOWFLAT": 17, "FULLREJECT": 18, "PARTIALREJECT": 19, "SCATTEREDLIGHT": 20, "CROSSTALK": 21},
    **{"NOSKY": 22, "BRIGHTSKY": 23, "NODATA": 24, "COMBINEREJ": 25, "BADFLUXFACTOR": 26, "BADSKYCHI": 27},
    **{"REDMONSTER": 28},
}
BRIGHTSKY = 1 << BITS["BRIGHTSKY"]
RULES = ("any bit", "fatal", "fatal and BRIGHTSKY")
SIGNALS = (0.5, 1.0, 2.0)  # median flux over error of the added spectrum, per pixel
Row = dict[str, Any]


def columns(data: Path, row: Row) -> dict[str, np.ndarray]:
    with fits.open(data / "lite" / first.file_name(row)) as hdus:
        table = hdus[1].data
        out = {k: np.asarray(table[k], dtype=float) for k in ("loglam", "flux", "ivar")}
        return out | {k: np.asarray(table[k], dtype=np.int64) for k in ("and_mask", "or_mask")}


def masks(c: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    fatal = fatal_pixels(c["and_mask"], c["or_mask"])
    return dict(zip(RULES, (c["and_mask"] != 0, fatal, fatal | ((c["and_mask"] & BRIGHTSKY) != 0)), strict=True))


def census(data: Path, row: Row) -> tuple[Row, dict[str, np.ndarray]]:
    """Pixel counts of a file, and its noise by bit when it is a sky fiber."""
    c = columns(data, row)
    good = c["ivar"] > 0
    out: Row = {"pixels": len(good), "good": {k: int((good & ~m).sum()) for k, m in masks(c).items()}}
    out["bits"] = {k: int((good & ((c["and_mask"] >> b & 1) == 1)).sum()) for k, b in BITS.items()}
    if row["class"] != "SKY":
        return out, {}
    noise = (c["flux"] - median_filter(c["flux"], 101)) * np.sqrt(c["ivar"])
    chosen = {k: noise[good & ((c["and_mask"] >> b & 1) == 1)] for k, b in BITS.items()}
    return out, chosen | {"no bit": noise[good & (c["and_mask"] == 0)]}


def recover(data: Path, templates: list[Template], job: tuple[Row, Row, float]) -> dict[str, dict]:
    """The best fits, by mask rule, of a sky fiber with a science spectrum added at a given signal."""
    row, sky, signal = job
    base, source = columns(data, sky), columns(data, row)
    at = np.round((base["loglam"] - source["loglam"][0]) / 1e-4).astype(int)
    inside = (at >= 0) & (at < len(source["loglam"]))
    at = np.clip(at, 0, len(source["loglam"]) - 1)
    ivar = np.where(inside & (source["ivar"][at] > 0), base["ivar"], 0.0)
    added = np.where(ivar > 0, source["flux"][at], 0.0)
    level = np.median((added * np.sqrt(ivar))[ivar > 0])
    flux = base["flux"] + added * signal / level
    return {k: best_by_class(make_record(base["loglam"], flux, ivar, m), templates) for k, m in masks(base).items()}


def sky_fits(data: Path, templates: list[Template], row: Row) -> dict[str, dict]:
    c = columns(data, row)
    return {k: best_by_class(make_record(c["loglam"], c["flux"], c["ivar"], m), templates) for k, m in masks(c).items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, required=True)
    data = parser.parse_args().data
    templates = load_templates(data / "templates")
    rows = study.earlier_rows()
    sky = [r for r in rows if r["class"] == "SKY"]
    science = [r for r in rows if r["class"] != "SKY"][::2]
    counted = parallel.ordered_map(partial(census, data), rows, min_items=2)
    out: Row = {"files": len(rows), "pixels": sum(c["pixels"] for c, _ in counted)}
    out["good_pixels_with_bit"] = {k: sum(c["bits"][k] for c, _ in counted) for k in BITS}
    out["files_under_2500"] = {k: sum(c["good"][k] < study.FEW_PIXELS for c, _ in counted) for k in RULES}
    out["median_good_pixels"] = {k: float(np.median([c["good"][k] for c, _ in counted])) for k in RULES}
    lost = [c["good"]["fatal"] - c["good"]["fatal and BRIGHTSKY"] for c, _ in counted]
    out["median_pixels_a_file_lost_to_BRIGHTSKY"] = float(np.median(lost))
    out["sky_noise_over_error"] = {}
    for name in ("no bit", *BITS):
        values = np.concatenate([n[name] for _, n in counted if n])
        if len(values) >= 100:
            spread = round(float(1.4826 * np.median(abs(values - np.median(values)))), 2)
            out["sky_noise_over_error"][name] = {"pixels": len(values), "robust_sigma": spread}
    fitted = parallel.ordered_map(partial(sky_fits, data, templates), sky, min_items=2)
    limits = {k: study.thresholds([f[k] for f in fitted]) for k in RULES}
    jobs = [(r, sky[(37 * j + 61 * q) % len(sky)], s) for q, s in enumerate(SIGNALS) for j, r in enumerate(science)]
    found = parallel.ordered_map(partial(recover, data, templates), jobs, min_items=2)
    out["recovery"] = {"thresholds": limits, "right_class": {}}
    for signal in SIGNALS:
        mine = [(row, f) for (row, _, s), f in zip(jobs, found, strict=True) if s == signal]
        right = {k: sum(decide(f[k], detect=limits[k]).label == row["class"] for row, f in mine) for k in RULES}
        out["recovery"]["right_class"][str(signal)] = {"spectra": len(mine)} | right
    (HERE / "mask-development.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
