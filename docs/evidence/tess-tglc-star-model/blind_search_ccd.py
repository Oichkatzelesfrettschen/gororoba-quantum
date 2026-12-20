"""Sector 19 blind search, stage 2: the whole camera 1 CCD 4 from its calibrated full-frame images.

Subcommands, run on the compute workstation from the repository's Python environment:
  bin FFI_DIR BINNED              three-hour means of the QUALITY 0 frames of the CCD -> BINNED/ (tess.ffi_field)
  compare BINNED TNO2_OUT         the binned square at the stage 1 crop origin against read_field of its TESScut tiles
  tiles BINNED OUT                the grid of 140-pixel star-model tiles over the science pixels -> OUT/tiles.json
  cones OUT K...                  the Gaia DR3 cone of each tile K (remote_field_photometry.assemble_cone) -> OUT/cones/
  residual BINNED OUT K...        star-subtracted cube of each tile K (the stage 1 star model) -> OUT/tiles/tK.npz
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import remote_field_photometry as rfp  # noqa: E402
from tess.ffi_field import bin_frames, square  # noqa: E402
from tess.field_reader import read_field  # noqa: E402

SECTOR = 19
CAMERA = 1
CCD = 4
TILE = 140
# Fifteen tiles a side cover the 2048 science columns and rows with overlaps of 3 to 4 pixels.
TILES_PER_SIDE = 15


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


def tiles_cmd(binned, out):
    import json

    from astropy.io import fits

    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    lefts = np.rint(np.linspace(c0, c1 - TILE + 1, TILES_PER_SIDE)).astype(int)
    bottoms = np.rint(np.linspace(r0, r1 - TILE + 1, TILES_PER_SIDE)).astype(int)
    from tess.ffi_field import _wcs

    wcs = _wcs(fits.Header.fromstring((Path(binned) / "wcs.txt").read_text()))
    tiles = []
    for bottom in bottoms:
        for left in lefts:
            # Zero-based frame pixel of the tile centre.
            ra, dec = wcs.all_pix2world([[left - 1 + (TILE - 1) / 2, bottom - 1 + (TILE - 1) / 2]], 0)[0]
            tiles.append(
                {"k": len(tiles), "left": int(left), "bottom": int(bottom), "ra": float(ra), "dec": float(dec)}
            )
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "tiles.json").write_text(json.dumps(tiles, indent=1) + "\n")
    print(len(tiles), "tiles; lefts", lefts.tolist(), "bottoms", bottoms.tolist())


def _tiles(out):
    import json

    return json.loads((Path(out) / "tiles.json").read_text())


def cones_cmd(out, ks):
    folder = Path(out) / "cones"
    (folder / "queries").mkdir(parents=True, exist_ok=True)
    tiles = _tiles(out)
    for k in ks:
        tile = tiles[k]
        start = time.time()
        result = rfp.assemble_cone(folder, f"t{k:03}", tile["ra"], tile["dec"])
        print(k, *result, f"{time.time() - start:.0f} s", sep="\t", flush=True)


def residual_cmd(binned, out, ks):
    from astropy.table import Table
    from gls_forced_recovery import residual

    tiles = _tiles(out)
    (Path(out) / "tiles").mkdir(parents=True, exist_ok=True)
    for k in ks:
        tile = tiles[k]
        start = time.time()
        field, wcs = square(Path(binned), tile["left"], tile["bottom"], TILE)
        name = f"t{k:03}"
        count = int((Path(out) / "cones" / "queries" / f"{name}-count.csv").read_text().splitlines()[1])
        catalog = Table.read(Path(out) / "cones" / f"{name}-full.csv", format="ascii.csv")
        catalog.rename_column("designation", "DESIGNATION")
        if not len(catalog) == count == len(set(catalog["DESIGNATION"])):
            raise ValueError("cone disagrees with its count")
        src = rfp.built_source(catalog, field, wcs, SECTOR)
        a, grid = residual(src)
        np.savez(
            Path(out) / "tiles" / f"{name}.npz",
            residual=a.astype(np.float32),
            grid=grid,
            time=field["time"],
            left=tile["left"],
            bottom=tile["bottom"],
        )
        print(k, len(catalog), f"{time.time() - start:.0f} s", sep="\t", flush=True)


def main():
    command, *args = sys.argv[1:] or ["-"]
    if command == "bin" and len(args) == 2:
        bin_cmd(*args)
    elif command == "compare" and len(args) == 2:
        compare(*args)
    elif command == "tiles" and len(args) == 2:
        tiles_cmd(*args)
    elif command == "cones" and len(args) >= 2:
        cones_cmd(args[0], [int(k) for k in args[1:]])
    elif command == "residual" and len(args) >= 3:
        residual_cmd(args[0], args[1], [int(k) for k in args[2:]])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
