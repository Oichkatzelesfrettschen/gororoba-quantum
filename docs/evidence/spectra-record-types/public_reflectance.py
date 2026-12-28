"""Slope and band of one public SMASS II spectrum of (19) Fortuna. Writes public.json.

The file is data07/19_01.tab of urn:nasa:pds:gbo.ast.smass2.spectra (columns: wavelength in micron, reflectance,
error), downloaded outside the repository and named on the command line.

cd docs/evidence/spectra-record-types && "$PYTHON" public_reflectance.py FILE --out public.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
from astropy import units as u

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))

from spectra import reflectance  # noqa: E402

SLOPE_RANGES = ((4400.0, 5500.0), (8500.0, 9200.0))
BAND_WINDOW, BAND_GUESS = (5500.0, 9000.0), 7000.0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    wave, values, errors = np.loadtxt(args.file, unpack=True)
    record = reflectance.make_reflectance(
        wavelength=wave * u.um,
        reflectance=values,
        error=errors,
        norm_wavelength=5500.0 * u.AA,
        solar_analog="HD 28099 (Hyades 64), the survey's analog for this spectrum",
    )
    result = {
        "file_sha256": hashlib.sha256(args.file.read_bytes()).hexdigest(),
        "points": len(record.wavelength),
        "dropped": record.dropped,
        "solar_analog": record.solar_analog,
        "slope": asdict(reflectance.measure_slope(record, SLOPE_RANGES)),
        "band": asdict(reflectance.measure_band(record, window=BAND_WINDOW, guess=BAND_GUESS)),
    }
    args.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
