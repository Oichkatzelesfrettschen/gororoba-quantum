"""Measure the HIPASS spectrum of J0249+02 as predictions.md fixes it. Writes observed.json.

The spectrum is not kept in git: download it from URL and pass its path.

    "$PYTHON" docs/evidence/spectra-radio/observed.py --spectrum FILE --out docs/evidence/spectra-radio/observed.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np
from astropy import units as u

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from spectra.radio import HI_REST, RadioSpectrum, make_radio, measure_line  # noqa: E402

SERVER = "https://www.parkes.atnf.csiro.au/cgi-bin/multi/release/download.cgi"
CUBE = (
    "/var/www/vhosts/www.parkes.atnf.csiro.au/htdocs/research/multibeam/release/MULTI_3_HIDE/PUBLIC/"
    "H394_abcde_luther.FELO.imbin.vrd"
)
URL = (
    f"{SERVER}?cubename={CUBE}&hann=1&coord=02%3A49%3A06.4000%2C02%3A08%3A27.0000"
    "&xrange=1362.6%2C1426.5&xaxis=frequency&datasource=hipass&type=ascii"
)
SHA256 = "3c9b9715c92452f254cddaf2890cdaeb5b7ae2f9e508a0d8cdf7d9a72f90591e"
CHANNEL_RANGE = (300.0, 4000.0)  # km/s, optical; leaves out Galactic HI
WINDOW = (1047.8, 1167.3)  # the Northern HIPASS profile limits
# Catalog midpoint velocities (km/s, optical) and the errors predictions.md assigns them.
CATALOGS = {
    "northern_hipass": {"velocity": 1104.7, "sigma": 6.6, "independent": False, "flux": 55.6, "width": 58.6},
    "alfalfa": {"velocity": 1104.0, "sigma": 1.0, "independent": True, "flux": 50.86, "width": 52.0},
}


def read_spectrum(path: Path) -> RadioSpectrum:
    """The server's ascii file, cut to CHANNEL_RANGE. Columns: channel, frequency in MHz, Jy per beam."""
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"sha256 {digest} differs from the recorded file; the server may serve a new version")
    text = data.decode()
    if "#Spectral  axis = frequency" not in text or "#Intensity axis = Jy/b" not in text:
        raise SystemExit("the header does not state a frequency axis and Jy per beam")
    rows = text.split("#  Channel        Spectral axis      Intensity")[1].split("\n")
    table = np.array([row.split() for row in rows if row.strip()], dtype=float)
    frequency, flux = table[:, 1], table[:, 2]
    velocity = (frequency * u.MHz).to_value(u.km / u.s, equivalencies=u.doppler_optical(HI_REST))
    keep = (velocity >= CHANNEL_RANGE[0]) & (velocity <= CHANNEL_RANGE[1])
    return make_radio(
        frequency=frequency[keep] * u.MHz,
        flux=flux[keep] * u.Jy,
        rest_frequency=HI_REST,
        convention="optical",
        frame="barycentric",
        ra="02h49m06.4s",
        dec="+02d08m27s",
    )


def compare(spectrum: RadioSpectrum) -> dict[str, Any]:
    line = measure_line(spectrum, WINDOW)
    forced = measure_line(spectrum, WINDOW, correlated=False)
    catalogs = {}
    for name, entry in CATALOGS.items():
        allowed = 2.0 * math.hypot(line.midpoint_error, entry["sigma"])
        difference = line.midpoint - entry["velocity"]
        catalogs[name] = {**entry, "difference": difference, "allowed": allowed, "holds": abs(difference) <= allowed}
    return {
        "url": URL,
        "sha256": SHA256,
        "channels": len(spectrum.frequency),
        "window_kms": list(WINDOW),
        "line": asdict(line),
        "forced_1_midpoint_error": forced.midpoint_error,
        "forced_1_flux_error": forced.flux_error,
        "catalogs": catalogs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spectrum", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = compare(read_spectrum(args.spectrum))
    args.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
