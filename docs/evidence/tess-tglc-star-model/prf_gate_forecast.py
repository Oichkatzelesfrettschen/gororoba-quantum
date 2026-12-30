"""Forecast the remote-template gates from the SPOC pixel response function models, before any flux is read.

Usage: prf_gate_forecast.py fetch|forecast WORKDIR | fields WORKDIR [COLUMN_OFFSET]
fetch downloads the camera 1 PRF images valid from sector 4 (a 5 by 5 grid per CCD, about 512 pixels apart);
forecast samples each image at pixel centers (star at phase 0), crops the 11 by 11 aperture, and prints the
cross-response between every pair of adjacent grid nodes in both directions on the full aperture; fields
interpolates the node images bilinearly at the center of each selected field and of its two crops
(remote-field-candidates.tsv) and prints the crop-gate and field-gate cross-responses on the full aperture.
COLUMN_OFFSET is the FFI column less the PRF column reference, 44 by default (the MAST README reading); 0 takes
the RAWX labels of the node files at face value.
"""

import csv
import hashlib
import os
import re
import sys
import urllib.request
from pathlib import Path

import numpy as np
from astropy.io import fits

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel
from tess.remote_template import cross_responses

BASE = "https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s0004/"
ROWS = ("0001", "0513", "1025", "1536", "2048")
COLUMNS = ("0045", "0557", "1069", "1580", "2092")
SAMPLES = 9
CENTER = 58
APERTURE = 11
FILES = Path(__file__).with_name("remote-field-prf-files.tsv")
NODE_ROWS = np.array([int(r) for r in ROWS], dtype=float)
NODE_COLUMNS = np.array([int(c) for c in COLUMNS], dtype=float)
# The PRF coordinate system sits 44 columns left of the FFI system (MAST start_s0004/00README.txt).
FFI_COLUMN_OFFSET = 44
CANDIDATES = Path(__file__).with_name("remote-field-candidates.tsv")
SUMMARY = Path(__file__).with_name("remote-field-summary.tsv")


def fetch_ccd(item):
    folder, ccd = item
    directory = folder / f"cam1_ccd{ccd}"
    directory.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(f"{BASE}cam1_ccd{ccd}/", timeout=60) as response:
        listing = response.read().decode()
    names = sorted(set(re.findall(rf"tess\d+-prf-1-{ccd}-row\d{{4}}-col\d{{4}}\.fits", listing)))
    if len(names) != len(ROWS) * len(COLUMNS):
        raise ValueError("incomplete PRF grid listing")
    for name in names:
        path = directory / name
        if not path.is_file():
            with urllib.request.urlopen(f"{BASE}cam1_ccd{ccd}/{name}", timeout=60) as response:
                partial = path.with_name(path.name + ".partial")
                partial.write_bytes(response.read())
                os.replace(partial, path)
    return [(f"cam1_ccd{ccd}/{name}", hashlib.sha256((directory / name).read_bytes()).hexdigest()) for name in names]


def committed_digests():
    """PRF file digests of the committed table, keyed by relative path; empty before the first fetch."""
    if not FILES.is_file():
        return {}
    with FILES.open() as stream:
        return dict(line.rstrip("\n").split("\t") for line in list(stream)[1:])


def read_node(folder, path):
    """One PRF image, checked against the committed digest and its header's sampling and center pixel."""
    expected = committed_digests().get(str(path.relative_to(folder)))
    if expected is not None and hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("PRF file differs from the committed table")
    with fits.open(path) as hdul:
        header, image = hdul[0].header, hdul[0].data.astype(float)
    if (header["NSAMP"], header["CRPIX1P"], header["CRPIX2P"]) != (SAMPLES, CENTER + 1, CENTER + 1):
        raise ValueError("unexpected PRF sampling")
    if image.shape != (13 * SAMPLES, 13 * SAMPLES):
        raise ValueError("unexpected PRF image shape")
    return image


def kernels(folder, ccd):
    """Unit-sum 11 by 11 pixel images of a star at a pixel center, per grid node."""
    taps = CENTER + SAMPLES * np.arange(-(APERTURE // 2), APERTURE // 2 + 1)
    out = {}
    for row in ROWS:
        for column in COLUMNS:
            (path,) = (folder / f"cam1_ccd{ccd}").glob(f"*-prf-1-{ccd}-row{row}-col{column}.fits")
            image = read_node(folder, path)
            kernel = image[np.ix_(taps, taps)]
            out[row, column] = kernel / kernel.sum()
    return out


def node_images(folder, ccd):
    images = {}
    for row in ROWS:
        for column in COLUMNS:
            (path,) = (folder / f"cam1_ccd{ccd}").glob(f"*-prf-1-{ccd}-row{row}-col{column}.fits")
            images[row, column] = read_node(folder, path)
    return images


def bracket(nodes, value):
    """Index of the lower node and the weight of the upper one, clamped to the grid's outer cells."""
    i = int(np.clip(np.searchsorted(nodes, value) - 1, 0, len(nodes) - 2))
    t = float(np.clip((value - nodes[i]) / (nodes[i + 1] - nodes[i]), 0.0, 1.0))
    return i, t


def kernel_at(images, ffi_column, ffi_row, column_offset):
    """Unit-sum 11 by 11 kernel of a star at a pixel center, bilinear between the four nearest nodes."""
    i, s = bracket(NODE_ROWS, ffi_row)
    j, t = bracket(NODE_COLUMNS, ffi_column - column_offset)
    image = (
        (1 - s) * (1 - t) * images[ROWS[i], COLUMNS[j]]
        + (1 - s) * t * images[ROWS[i], COLUMNS[j + 1]]
        + s * (1 - t) * images[ROWS[i + 1], COLUMNS[j]]
        + s * t * images[ROWS[i + 1], COLUMNS[j + 1]]
    )
    taps = CENTER + SAMPLES * np.arange(-(APERTURE // 2), APERTURE // 2 + 1)
    kernel = image[np.ix_(taps, taps)]
    return kernel / kernel.sum()


def selected_fields():
    with SUMMARY.open() as stream:
        kept = {r["sector"] for r in csv.DictReader(stream, delimiter="\t") if r["verdict"] == "selected"}
    with CANDIDATES.open() as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        rows = [r for r in reader if r["decision"] == "selected" and r["sector"] in kept]
    if len(rows) != 16:
        raise ValueError("expected 16 selected fields")
    return rows


def center(left, bottom, width):
    return left + (width - 1) / 2, bottom + (width - 1) / 2


def fields_ccd(item):
    folder, ccd, rows, offset = item
    images = node_images(folder, ccd)
    mask = np.ones((APERTURE, APERTURE), bool)
    out = []
    for r in rows:
        width = int(r["width"])
        low = [int(v) for v in r["crop_low"].split("/")]
        high = [int(v) for v in r["crop_high"].split("/")]
        k_field = kernel_at(images, *center(int(r["left"]), int(r["bottom"]), width), offset)
        k_low = kernel_at(images, *center(low[0], low[1], width), offset)
        k_high = kernel_at(images, *center(high[0], high[1], width), offset)
        stack = (k_low[None], k_high[None], k_field[None])
        crop_ab = cross_responses(stack[0], stack[1], mask)[0]
        crop_ba = cross_responses(stack[1], stack[0], mask)[0]
        field_fl = cross_responses(stack[2], stack[0], mask)[0]
        field_lf = cross_responses(stack[0], stack[2], mask)[0]
        out.append(
            (r["sector"], f"{ccd}/{r['left']}/{r['bottom']}", r["crop_low"], r["crop_high"])
            + tuple(f"{v:.6f}" for v in (crop_ab, crop_ba, field_fl, field_lf))
            + (
                "pass" if all(0.95 <= v <= 1.05 for v in (crop_ab, crop_ba)) else "fail",
                "pass" if all(0.95 <= v <= 1.05 for v in (field_fl, field_lf)) else "fail",
            )
        )
    return out


def forecast_ccd(item):
    folder, ccd = item
    k = kernels(folder, ccd)
    mask = np.ones((APERTURE, APERTURE), bool)
    rows = []
    for i in range(5):
        for j in range(4):
            for axis, a, b in (
                ("row", (ROWS[j], COLUMNS[i]), (ROWS[j + 1], COLUMNS[i])),
                ("column", (ROWS[i], COLUMNS[j]), (ROWS[i], COLUMNS[j + 1])),
            ):
                forward = cross_responses(k[a][None], k[b][None], mask)[0]
                backward = cross_responses(k[b][None], k[a][None], mask)[0]
                rows.append((ccd, axis, "/".join(a), "/".join(b), f"{forward:.6f}", f"{backward:.6f}"))
    return rows


def main():
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[1] != "fields"):
        raise SystemExit("usage: prf_gate_forecast.py fetch|forecast WORKDIR | fields WORKDIR [COLUMN_OFFSET]")
    command, folder = sys.argv[1], Path(sys.argv[2])
    if command == "fetch":
        print("path", "sha256", sep="\t")
        for entries in parallel.ordered_map(fetch_ccd, [(folder, c) for c in (1, 2, 3, 4)]):
            for entry in entries:
                print(*entry, sep="\t")
    elif command == "forecast":
        print("ccd", "axis", "node_a", "node_b", "forward", "backward", sep="\t")
        for rows in parallel.ordered_map(forecast_ccd, [(folder, c) for c in (1, 2, 3, 4)]):
            for row in rows:
                print(*row, sep="\t")
    elif command == "fields":
        offset = int(sys.argv[3]) if len(sys.argv) == 4 else FFI_COLUMN_OFFSET
        rows = selected_fields()
        groups = [(folder, c, [r for r in rows if int(r["ccd"]) == c], offset) for c in (1, 2, 3, 4)]
        print(
            "sector",
            "field",
            "crop_low",
            "crop_high",
            "crop_low_high",
            "crop_high_low",
            "field_low",
            "low_field",
            "crop_gate",
            "field_gate",
            sep="\t",
        )
        for out in parallel.ordered_map(fields_ccd, [g for g in groups if g[2]]):
            for row in sorted(out, key=lambda x: (int(x[0]), x[1])):
                print(*row, sep="\t")
    else:
        raise SystemExit("usage: prf_gate_forecast.py fetch|forecast WORKDIR | fields WORKDIR [COLUMN_OFFSET]")


if __name__ == "__main__":
    main()
