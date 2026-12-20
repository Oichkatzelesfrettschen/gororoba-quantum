"""Sector 19 blind search, stage 2: the whole camera 1 CCD 4 from its calibrated full-frame images.

Subcommands, run on the compute workstation from the repository's Python environment:
  bin FFI_DIR BINNED              three-hour means of the QUALITY 0 frames of the CCD -> BINNED/ (tess.ffi_field)
  compare BINNED TNO2_OUT         the binned square at the stage 1 crop origin against read_field of its TESScut tiles
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

from tess.ffi_field import bin_frames, square  # noqa: E402
from tess.field_reader import read_field  # noqa: E402

SECTOR = 19
CAMERA = 1
CCD = 4


def bin_cmd(ffi_dir, binned):
    paths = sorted(Path(ffi_dir).glob(f"tess*-s{SECTOR:04}-{CAMERA}-{CCD}-*_ffic.fits"))
    start = time.time()
    record = bin_frames(paths, Path(binned))
    print(record, f"{time.time() - start:.0f} s", sep="\t")


def compare(binned, tno2_out):
    import json

    plan = json.loads((Path(tno2_out) / str(SECTOR) / "plan.json").read_text())
    left, bottom = plan["square"]
    tiles = [Path(tno2_out) / str(SECTOR) / f"tile{k}.zip" for k in range(4)]
    reference, wcs_ref = read_field(tiles, SECTOR, CAMERA, plan["ccd"], size=140, crop_origin=(left, bottom))
    field, wcs = square(Path(binned), left, bottom, 140)
    print("bins", len(reference["time"]), len(field["time"]))
    common = np.intersect1d(np.round(reference["time"], 6), np.round(field["time"], 6))
    print(
        "common bin times",
        len(common),
        "max time difference",
        float(np.max(np.abs(reference["time"] - field["time"])))
        if len(reference["time"]) == len(field["time"])
        else "-",
    )
    if len(reference["time"]) == len(field["time"]):
        ratio = field["flux"] / reference["flux"]
        print("flux ratio quantiles", np.quantile(ratio, [0.001, 0.5, 0.999]).round(6).tolist())
        print("max abs flux difference", float(np.max(np.abs(field["flux"] - reference["flux"]))))
        print(
            "mask agreement",
            float(np.mean(field["mask"] == reference["mask"])),
            int(field["mask"].sum()),
            int(reference["mask"].sum()),
        )
    pix = np.array([[0.0, 0.0], [70.0, 70.0], [139.0, 139.0]])
    print(
        "WCS separation arcsec",
        (np.abs(wcs.all_pix2world(pix, 0) - wcs_ref.all_pix2world(pix, 0)) * 3600).max(0).round(3).tolist(),
    )


def main():
    command, *args = sys.argv[1:] or ["-"]
    if command == "bin" and len(args) == 2:
        bin_cmd(*args)
    elif command == "compare" and len(args) == 2:
        compare(*args)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
