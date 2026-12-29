#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The iron line of the Circinus galaxy from one public XMM-Newton pn spectrum with its background.

  public_counts.py --data DIR --out FILE | --check FILE

DIR holds the pipeline products and the response file named in `FILES`; each must have the sha256 written there. The
counts stay outside the repository. The published line energy is a rest-frame value of the same observation.
Predictions: predictions-energy-and-file.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from spectra import counts, ogip  # noqa: E402

OBSERVATION = "0111240101"
FILES = {
    "source": ("P0111240101PNS003SRSPEC0001.FTZ", "6ad7647124d31e288354da25b8e13d90da2628a6d4290bbdbd26908320994655"),
    "background": (
        "P0111240101PNS003BGSPEC0001.FTZ",
        "cb2d5742a5fbbe63ac9592b5c2dfef81c5c60462816400232545de6aa7ace883",
    ),
    "response": ("epn_e1_ff20_sdY9.rmf", "5f8ccaff7713d424db68e86fd6495096883122539600e7ef6f7eaba213a53fb4"),
}
# A Gaussian fitted to the response row at 6.4 keV, whose center lies within 0.1 eV of the photon energy.
SIGMA = 0.079
WINDOW = (5.4, 6.8)  # keV: below the K-beta line at 7.05 and the iron edge at 7.1
GROUP = 4  # channels of 5 eV, about a quarter of SIGMA
GUESS = 6.4
REDSHIFT = 0.001448  # heliocentric, 434 km/s
PUBLISHED = (6.400, 0.001)  # keV, rest frame, Arevalo et al. 2014, ApJ 791, 81
SCALE_KEV = 0.010  # the nominal goal of the pn energy scale, quoted in arXiv:1404.3561
SHIFT = 0.05  # keV, planted defect in the declared channel energies
VARIANTS = {"finer": (WINDOW, 2), "coarser": (WINDOW, 8), "narrower": ((5.6, 6.7), GROUP)}


def located(data: Path) -> dict[str, Path]:
    found = {}
    for role, (name, digest) in FILES.items():
        path = data / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} has another sha256")
        found[role] = path
    return found


def fitted(record: counts.CountSpectrum) -> dict[str, Any]:
    line = counts.measure_line(record, guess=GUESS, sigma=SIGMA)
    if line.refusal:
        return {"refusal": line.refusal}
    miss = line.energy * (1 + REDSHIFT) - PUBLISHED[0]
    counted = float(np.hypot(line.energy_error, PUBLISHED[1]))
    return {
        "energy_kev": line.energy,
        "energy_error_kev": line.energy_error,
        "rest_energy_kev": line.energy * (1 + REDSHIFT),
        "flux_per_s": line.flux,
        "flux_error_per_s": line.flux_error,
        "statistic": line.statistic,
        "degrees_of_freedom": len(record.counts) - 4,
        "miss_kev": miss,
        "within_counting_errors": bool(abs(miss) <= counted),
        "within_errors_and_scale": bool(abs(miss) <= np.hypot(counted, SCALE_KEV)),
    }


def record_of(data: Path) -> dict[str, Any]:
    paths = located(data)

    def read(window: tuple[float, float], group: int) -> counts.CountSpectrum:
        low, high = window
        return ogip.read_ogip(**paths, low=low, high=high, group=group)

    main_record = read(WINDOW, GROUP)
    shifted = counts.CountSpectrum(
        main_record.counts,
        main_record.emin + SHIFT,
        main_record.emax + SHIFT,
        main_record.exposure,
        main_record.background,
        main_record.background_scale,
    )
    return {
        "observation": OBSERVATION,
        "files": {role: {"name": name, "sha256": digest} for role, (name, digest) in FILES.items()},
        "channels": len(main_record.counts),
        "exposure_s": main_record.exposure,
        "background_scale": main_record.background_scale,
        "source_counts": int(main_record.counts.sum()),
        "background_counts": int(np.sum(main_record.background)) if main_record.background is not None else None,
        "line": fitted(main_record),
        "variants": {name: fitted(read(*choice)) for name, choice in VARIANTS.items()},
        "shifted_energies": fitted(shifted),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(record_of(args.data), indent=1, sort_keys=True, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check.read_text(encoding="utf-8") != text:
        print("the record differs from a fresh run", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
