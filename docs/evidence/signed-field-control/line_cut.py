#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The gas verdict of kinematic_axis.py when any strong line may carry the detection, and the depth it needs.

  line_cut.py open --out FILE      the 35 galaxies outside the five of kinematic_axis.py
  line_cut.py short --out FILE     the three whose H-alpha is too shallow
  both need MANGA_MAPS_ROOT, the held MaNGA directory

The DAP gives all emission lines of a spaxel one velocity, from a joint fit. kinematic_axis.py keeps a spaxel when
H-alpha alone reaches three times its error, so it drops spaxels whose velocity rests on another line. Here a spaxel
stays when H-alpha, [N II] 6585 or [O III] 5008 does. Every other number is that of kinematic_axis.py.
Prediction: PREDICTION-line-cut.md.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import kinematic_axis as ka
import numpy as np
import signed_field as sf

import parallel

HERE = Path(__file__).resolve().parent
SHORT = ("10213-6102", "10215-6101", "10217-1902")
LINES = {"C24": "Ha-6564", "C25": "NII-6585", "C17": "OIII-5008"}
# Cuts on H-alpha at 3 / f stand for data f times deeper in signal to noise, f * f in exposure.
DEPTHS = (1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0)


def line_snr(file: str) -> dict[str, np.ndarray]:
    """Flux over its error of each line of LINES, zero where the pipeline masks the flux."""
    from astropy.io import fits

    with fits.open(sf.MAPS_ROOT / file, memmap=False) as hdul:
        header = hdul["EMLINE_GFLUX"].header
        found = {}
        for key, name in LINES.items():
            if header[key] != name:
                raise ValueError(f"{key} names {header[key]} and not {name}")
            c = int(key[1:]) - 1
            flux = hdul["EMLINE_GFLUX"].data[c].astype(float)
            ivar = hdul["EMLINE_GFLUX_IVAR"].data[c].astype(float)
            good = (hdul["EMLINE_GFLUX_MASK"].data[c] == 0) & (ivar > 0)
            found[name] = np.where(good, flux * np.sqrt(np.maximum(ivar, 0.0)), 0.0)
    return found


def galaxy(item: tuple[dict[str, Any], bool]) -> dict[str, Any]:
    entry, unseal = item
    maps = ka.read_fields(entry["plateifu"], entry["file"], unseal)
    snr = line_snr(entry["file"])
    where = (maps["east"], maps["north"], sf.REAL_BEAM_FWHM)
    stars = ka.axis_of_field(maps["stellar"]["velocity"], maps["stellar"]["mask"], maps["stellar"]["sigma"], *where)
    gas = maps["gas"]

    def verdict(mask: np.ndarray) -> dict[str, Any]:
        field = ka.axis_of_field(gas["velocity"], mask, gas["sigma"], *where)
        keys = ("pixels", "beams", "entered", "pa_deg", "odd_share", "residual_ratio", "twist_deg", "failed", "short")
        return {**ka.decide(stars, field), "gas": {k: field.get(k) for k in keys}}

    best = np.max(list(snr.values()), axis=0)
    out: dict[str, Any] = {
        "plateifu": entry["plateifu"],
        "gas_spaxels": int((~gas["mask_dap"]).sum()),
        "spaxels_by_line": {name: int(((s >= ka.GAS_SNR) & ~gas["mask_dap"]).sum()) for name, s in snr.items()},
        "halpha_cut": verdict(gas["mask"]),
        "any_line_cut": verdict(gas["mask_dap"] | (best < ka.GAS_SNR)),
    }
    if unseal:
        halpha = snr["Ha-6564"]
        out["by_depth"] = [
            {"depth": f, "exposure": f * f, **verdict(gas["mask_dap"] | (halpha < ka.GAS_SNR / f))} for f in DEPTHS
        ]
        enough = [d["exposure"] for d in out["by_depth"] if not d["gas"]["short"]]
        out["least_exposure_with_enough_data"] = min(enough) if enough else None
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("group", choices=("open", "short"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    listed = json.loads((HERE / "real_galaxies.json").read_text())["galaxies"]
    unseal = args.group == "short"
    chosen = [g for g in listed if (g["plateifu"] in SHORT if unseal else g["plateifu"] not in ka.SEALED)]
    rows = parallel.ordered_map(galaxy, [(g, unseal) for g in chosen], min_items=2)
    counts = {
        cut: {v: sum(r[cut]["verdict"] == v for r in rows) for v in ("T", "D", "undecided")}
        for cut in ("halpha_cut", "any_line_cut")
    }
    changed = [r["plateifu"] for r in rows if r["halpha_cut"]["verdict"] != r["any_line_cut"]["verdict"]]
    record = {"group": args.group, "counts": counts, "changed": changed, "galaxies": rows}
    args.out.write_text(json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"counts": counts, "changed": changed}, indent=1))


if __name__ == "__main__":
    main()
