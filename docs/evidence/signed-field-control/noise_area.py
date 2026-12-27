#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Widen each disk's angle error by the area its noise is smooth over, and count how often it covers the truth.

Noise smoothed by a Gaussian of s pixels has variance 4 pi s^2 times larger, summed over many pixels, than independent
noise of the same scatter. With a random mask that keeps a share k of the pixels, the factor on the error is
sqrt(k 4 pi s^2 + 1 - k).

  noise_area.py RECORD            the disks of a record
  noise_area.py --fresh OUT       disks 100 to 199 of the draw, fitted anew
"""

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import signed_field as f


def factor(beam_fwhm: float) -> float:
    s = beam_fwhm * f.FWHM_TO_SIGMA / f.PIXEL_ARCSEC
    kept = 1 - f.MASK_FRACTION
    return math.sqrt(kept * 4 * math.pi * s * s + 1 - kept)


def one(item: tuple[int, int]) -> dict[str, Any]:
    index, value = item
    east, north = f.sky_offsets(f.make_wcs())
    disk = f.make_truth(index, value)
    fit = f.fit_disk(f.observed_map(disk, east, north), disk.mask, disk.beam_fwhm, east, north)
    miss = f.wrap_deg(fit["pa_deg"] - math.degrees(disk.pa_rad))
    return {"index": index, "beam_fwhm": disk.beam_fwhm, "z": miss / max(fit["pa_sigma_deg"], 1e-9)}


def report(rows: list[dict[str, Any]]) -> str:
    raw = np.abs([r["z"] for r in rows])
    wide = raw / np.array([factor(r["beam_fwhm"]) for r in rows])
    return "\n".join(
        f"{name}: {(z < 1).sum()} of {len(z)} within one error, "
        f"{(z < 2).sum()} within two, rms {np.sqrt((z**2).mean()):.2f}"
        for name, z in (("as fitted", raw), ("widened", wide))
    )


def main() -> int:
    if sys.argv[1] == "--fresh":
        with ProcessPoolExecutor(max_workers=5) as pool:
            rows = list(pool.map(one, list(enumerate(f.draw_values(200)))[100:]))
        Path(sys.argv[2]).write_text(json.dumps(rows, indent=1) + "\n")
    else:
        rows = [{**d, "z": d["unmutated"]["z"]} for d in json.loads(Path(sys.argv[1]).read_text())["disks"]]
    print(report(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
