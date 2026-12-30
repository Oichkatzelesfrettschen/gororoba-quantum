#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Gas velocity spread and line ratios: does the gas read as shocked or outflowing, or as ordered or star-lit gas?

  line_ratios.py open --out FILE     the 35 galaxies outside the five of kinematic_axis.py, the control
  line_ratios.py five --out FILE     the five that agree under no fit
  line_ratios.py GROUP --check FILE  recompute and compare with a record
  all need MANGA_MAPS_ROOT, the held MaNGA directory

Shocks raise the gas velocity spread and [N II]/H-alpha together. Two readings ask for that: the rank correlation of the
two over the galaxy, and the same two quantities where the gas moves 100 km/s or more against the stars, compared with
where it moves with them. Neighboring spaxels share a beam, so errors count independent points and not spaxels: one per
beam for the correlation of two maps, one per two beams for the comparison of two regions (points_per_beam).
Neither reading enters the T, D or undecided of kinematic_axis.py. Prediction: PREDICTION-line-ratios.md.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import kinematic_axis as ka
import numpy as np
import signed_field as sf
from scipy.stats import rankdata

import parallel

HERE = Path(__file__).resolve().parent
LINES = {"C15": "Hb-4862", "C17": "OIII-5008", "C21": "OI-6302", "C24": "Ha-6564", "C25": "NII-6585"}
APART_KMS = 100.0
# Exploratory, chosen after the maps were seen: the approaching side of the gas.
APPROACHING_KMS = -50.0
# Beams a comparison needs: the galaxy-wide one takes the 8 of kinematic_axis.py, each side of the split two.
SPLIT_BEAMS = 2.0
# Noise smoothed by a Gaussian beam of width s has the autocorrelation exp(-r^2 / 4 s^2). The variance of a mean sums it
# over the plane, 4 pi s^2 or two beam areas (noise_area.py). The variance of the correlation of two independent maps
# sums the product of their autocorrelations (Bartlett), 2 pi s^2 or one beam area.
BEAMS_PER_POINT_REGIONS = 2.0
BEAMS_PER_POINT_CORRELATION = 1.0
TWO_SIGMA = 1.96


# Lines summed without a cut on each spaxel.
SUMMED = {"C21": "OI-6302", "C24": "Ha-6564", "C25": "NII-6585"}


def rank_correlation(x: np.ndarray, y: np.ndarray) -> float:
    a, b = rankdata(x), rankdata(y)
    if a.std() == 0.0 or b.std() == 0.0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def rising(x: np.ndarray, y: np.ndarray, beams: float) -> dict[str, Any]:
    """Whether y rises with x beyond two errors, with one independent point per beam."""
    if beams < ka.MIN_BEAMS:
        return {"beams": beams, "reading": "too few beams"}
    rho = rank_correlation(x, y)
    z = math.atanh(min(max(rho, -0.999), 0.999)) * math.sqrt(beams / BEAMS_PER_POINT_CORRELATION - 3.0)
    return {"beams": beams, "rho": rho, "z": z, "reading": "rises" if z >= TWO_SIGMA else "does not rise"}


def area_error(beams: tuple[float, float]) -> float:
    """The error of the rank-sum area for two samples of these sizes in beams."""
    n, m = (b / BEAMS_PER_POINT_REGIONS for b in beams)
    return math.sqrt((n + m + 1.0) / (12.0 * n * m))


def above(first: np.ndarray, second: np.ndarray, beams: tuple[float, float]) -> dict[str, Any]:
    """The chance that a spaxel of the first sample exceeds one of the second, and its distance from one half."""
    ranks = rankdata(np.concatenate([first, second]))
    n, m = len(first), len(second)
    area = (float(ranks[:n].sum()) - n * (n + 1) / 2.0) / (n * m)
    return {
        "area": area,
        "z": (area - 0.5) / area_error(beams),
        "medians": [float(np.median(first)), float(np.median(second))],
    }


def split(values: dict[str, np.ndarray], apart: np.ndarray, per_beam: float) -> dict[str, Any]:
    """The readings of the gas that moves against the stars, beside those of the gas that moves with them."""
    beams = (float(apart.sum()) * per_beam, float((~apart).sum()) * per_beam)
    out: dict[str, Any] = {"beams": list(beams)}
    if min(beams) < SPLIT_BEAMS:
        return {**out, "reading": "too few beams"}
    out.update({name: above(v[apart], v[~apart], beams) for name, v in values.items()})
    out["least_area_that_passes"] = 0.5 + TWO_SIGMA * area_error(beams)
    if out["least_area_that_passes"] > 1.0:
        return {**out, "reading": "no separation could pass"}
    both = all(out[name]["z"] >= TWO_SIGMA for name in ("width_kms", "log_nii_ha"))
    return {**out, "reading": "wider and higher" if both else "not both"}


def diagram(log_nii: np.ndarray, log_oiii: np.ndarray) -> dict[str, Any]:
    """Spaxels by the curves of Kauffmann et al. 2003 and Kewley et al. 2001 in the [N II] diagram."""
    if not len(log_nii):
        return {"spaxels": 0}
    with np.errstate(divide="ignore"):
        young = (log_nii < 0.05) & (log_oiii < 0.61 / (log_nii - 0.05) + 1.3)
        beyond = (log_nii >= 0.47) | (log_oiii > 0.61 / (log_nii - 0.47) + 1.19)
    return {
        "spaxels": len(log_nii),
        "star_forming": float(np.mean(young)),
        "beyond_starburst": float(np.mean(beyond)),
        "between": float(np.mean(~young & ~beyond)),
    }


def read_sums(file: str) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """The directly summed flux of each line of SUMMED, which can be negative, and its variance; NaN where masked."""
    from astropy.io import fits

    out = {}
    with fits.open(sf.MAPS_ROOT / file, memmap=False) as hdul:
        header = hdul["EMLINE_SFLUX"].header
        for key, name in SUMMED.items():
            if header[key] != name:
                raise ValueError(f"{key} names {header[key]} and not {name}")
            c = int(key[1:]) - 1
            ivar = hdul["EMLINE_SFLUX_IVAR"].data[c].astype(float)
            good = (hdul["EMLINE_SFLUX_MASK"].data[c] == 0) & (ivar > 0)
            flux = np.where(good, hdul["EMLINE_SFLUX"].data[c].astype(float), np.nan)
            out[name] = (flux, np.where(good, 1.0 / np.where(good, ivar, 1.0), np.nan))
    return out


def mean_flux(flux: np.ndarray, variance: np.ndarray, where: np.ndarray, per_beam: float) -> dict[str, Any]:
    """The mean flux of a spaxel in a region, its error with one independent point per two beams."""
    use = where & np.isfinite(flux)
    n = int(use.sum())
    if not n:
        return {"spaxels": 0}
    shared = max(BEAMS_PER_POINT_REGIONS / per_beam, 1.0)
    return {
        "spaxels": n,
        "mean": float(flux[use].mean()),
        "error": math.sqrt(float(variance[use].sum()) * shared) / n,
    }


def read_lines(file: str) -> dict[str, dict[str, np.ndarray]]:
    """Flux and flux over error of each line, and the width and equivalent width of H-alpha."""
    from astropy.io import fits

    with fits.open(sf.MAPS_ROOT / file, memmap=False) as hdul:
        header = hdul["EMLINE_GFLUX"].header
        out: dict[str, dict[str, np.ndarray]] = {}
        for key, name in LINES.items():
            if header[key] != name:
                raise ValueError(f"{key} names {header[key]} and not {name}")
            c = int(key[1:]) - 1
            flux = hdul["EMLINE_GFLUX"].data[c].astype(float)
            ivar = hdul["EMLINE_GFLUX_IVAR"].data[c].astype(float)
            good = (hdul["EMLINE_GFLUX_MASK"].data[c] == 0) & (ivar > 0)
            out[name] = {"flux": flux, "snr": np.where(good, flux * np.sqrt(np.maximum(ivar, 0.0)), 0.0)}
        c = sf.HA_CHANNEL
        out["Ha-6564"]["shape_ok"] = (hdul["EMLINE_GSIGMA_MASK"].data[c] == 0) & (hdul["EMLINE_GEW_MASK"].data[c] == 0)
        out["Ha-6564"]["ew"] = hdul["EMLINE_GEW"].data[c].astype(float)
    return out


def beams_per_spaxel(east: np.ndarray, north: np.ndarray) -> float:
    pixel_area = 1.0 / abs(float(np.linalg.det(ka.pixel_frame(east, north)[:2])))
    return pixel_area / (ka.BEAM_AREA_FACTOR * sf.REAL_BEAM_FWHM**2)


def median_of(values: np.ndarray, where: np.ndarray) -> dict[str, Any]:
    return {"spaxels": int(where.sum()), "median": float(np.median(values[where])) if where.any() else None}


def galaxy(item: tuple[dict[str, Any], bool]) -> dict[str, Any]:
    entry, unseal = item
    maps = ka.read_fields(entry["plateifu"], entry["file"], unseal)
    lines = read_lines(entry["file"])
    ha, nii = lines["Ha-6564"], lines["NII-6585"]
    gas, stars = maps["gas"], maps["stellar"]
    per_beam = beams_per_spaxel(maps["east"], maps["north"])
    halpha = ~gas["mask"]
    use = halpha & (nii["snr"] >= ka.GAS_SNR) & ha["shape_ok"] & np.isfinite(gas["dispersion"])
    out: dict[str, Any] = {
        "plateifu": entry["plateifu"],
        "halpha_spaxels": int(halpha.sum()),
        "used_spaxels": int(use.sum()),
        "beams": float(use.sum()) * per_beam,
    }
    if not use.any():
        return {**out, "galaxy_wide": {"beams": 0.0, "reading": "too few beams"}}
    width = gas["dispersion"]
    ratio = np.log10(np.where(use, nii["flux"], 1.0) / np.where(use, ha["flux"], 1.0))
    paired = use & ~stars["mask"]
    apart = np.abs(gas["velocity"] - stars["velocity"]) >= APART_KMS
    values = {"width_kms": width, "log_nii_ha": ratio, "halpha_snr": ha["snr"], "halpha_ew": ha["ew"]}
    four = use & (lines["Hb-4862"]["snr"] >= ka.GAS_SNR) & (lines["OIII-5008"]["snr"] >= ka.GAS_SNR)
    oiii = np.log10(np.where(four, lines["OIII-5008"]["flux"], 1.0) / np.where(four, lines["Hb-4862"]["flux"], 1.0))
    oxygen = use & (lines["OI-6302"]["snr"] >= ka.GAS_SNR)
    log_oi = np.log10(np.where(oxygen, lines["OI-6302"]["flux"], 1.0) / np.where(use, ha["flux"], 1.0))
    approaching = gas["velocity"] < APPROACHING_KMS
    sides = {}
    for name, side in (("with_the_stars", paired & ~apart), ("against_the_stars", paired & apart)):
        sides[name] = {
            "spaxels": int(side.sum()),
            "halpha_light": float(ha["flux"][side].sum() / ha["flux"][use].sum()),
            "diagram": diagram(ratio[side & four], oiii[side & four]),
            "log_oi_ha": median_of(log_oi, side & oxygen),
        }
    seen = ~stars["mask"]
    faint = seen & ~gas["mask_dap"] & (ha["snr"] < ka.GAS_SNR)
    regions = {"with_the_stars": halpha & seen & ~apart, "against_the_stars": halpha & seen & apart, "no_halpha": faint}
    sums = read_sums(entry["file"])
    return {
        **out,
        "summed_without_a_line_cut": {
            name: {line: mean_flux(*sums[line], where, per_beam) for line in sums} for name, where in regions.items()
        },
        "median_width_kms": float(np.median(width[use])),
        "median_log_nii_ha": float(np.median(ratio[use])),
        "median_halpha_ew": float(np.median(ha["ew"][use])),
        "median_halpha_ew_of_all_halpha_spaxels": float(np.median(ha["ew"][halpha & ha["shape_ok"]])),
        "sides": sides,
        "width_kms_of_approaching_gas": median_of(width, use & approaching),
        "width_kms_of_other_gas": median_of(width, use & ~approaching),
        "diagram": diagram(ratio[four], oiii[four]),
        "galaxy_wide": rising(width[use], ratio[use], out["beams"]),
        "against_the_stars": split({k: v[paired] for k, v in values.items()}, apart[paired], per_beam),
    }


def build(group: str) -> dict[str, Any]:
    listed = json.loads((HERE / "real_galaxies.json").read_text(encoding="utf-8"))["galaxies"]
    unseal = group == "five"
    chosen = [(g, unseal) for g in listed if (g["plateifu"] in ka.SEALED) is unseal]
    rows = parallel.ordered_map(galaxy, chosen, min_items=2)
    counts: dict[str, dict[str, int]] = {}
    for part in ("galaxy_wide", "against_the_stars"):
        found = [r.get(part, {"reading": "too few beams"})["reading"] for r in rows]
        counts[part] = {name: found.count(name) for name in sorted(set(found))}
    return {"group": group, "counts": counts, "galaxies": rows}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("group", choices=("open", "five"))
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--out", type=Path)
    target.add_argument("--check", type=Path)
    args = parser.parse_args(argv)
    record = build(args.group)
    text = json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            raise ValueError(f"{args.check.name} differs from the recomputed record")
    else:
        args.out.write_text(text, encoding="utf-8")
    print(json.dumps(record["counts"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
