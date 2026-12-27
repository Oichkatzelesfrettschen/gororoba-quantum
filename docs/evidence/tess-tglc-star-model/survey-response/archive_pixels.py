"""Exploratory aperture photometry of the precomputed ZTF track on SDSS and raw NEWFIRM frames.

Run archive_pixels.py DATA --write to generate archive-pixels.json. Omit --write to verify.
DATA holds sdss-{band}.fits.bz2 and newfirm-{md5}.fits, with the pilot named newfirm.fits.
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TRACK = HERE / "archive-support.json"
OUTPUT = HERE / "archive-pixels.json"
PILOT = "0013cd3cb61ecba02e62f27b28db590c"
OFFSETS = np.array([(0, 0)] + [(i, j) for i in range(-12, 13) for j in range(-12, 13) if i or j]) * 7.2


sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from tess import archive_photometry as pixels  # noqa: E402


def check_sdss(header, row):
    """Field 177 crosses the five CCDs in scan order r, i, u, z, g at two-frame intervals."""
    band = row["filter"]
    if (header["RUN"], header["CAMCOL"], header["FILTER"], header["FRAME"], str(header["RERUN"])) != (
        5934,
        1,
        band,
        177 + 2 * "riuzg".index(band),
        "301",
    ) or row["image"] != f"frame-{band}-005934-1-0177":
        raise ValueError("wrong SDSS frame")


def inventory(track):
    rows = [r for r in track["cadc"] if r["survey"] in ("SDSS", "KPNO-4m/NEWFIRM")]
    if (
        len(rows) != 28
        or {r["filter"] for r in rows if r["survey"] == "SDSS"} != set("ugriz")
        or len({r["image"].split()[-1] for r in rows if r["survey"] == "KPNO-4m/NEWFIRM"}) != 23
    ):
        raise ValueError("expected distinct archive frames")
    return rows


def read(job, *, tnx=False):

    data, row = job
    sdss = row["survey"] == "SDSS"
    band = row["filter"]
    if sdss:
        if band not in list("ugriz"):
            raise ValueError("unexpected SDSS filter")
        filename = f"sdss-{band}.fits.bz2"
    else:
        digest = row["image"].split()[-1]
        if not re.fullmatch("[a-f0-9]{32}", digest):
            raise ValueError("invalid NOIRLab digest")
        filename = "newfirm.fits" if digest == PILOT else f"newfirm-{digest}.fits"
    return pixels.read_frame(data, row, filename, OFFSETS, check_sdss, tnx=tnx)


def build(data):
    import parallel

    rows = inventory(json.loads(TRACK.read_text()))
    items = parallel.ordered_map(read, [(data.resolve(), row) for row in rows], min_items=2)
    edges = [s[1] for _, s in items if s is not None and s[1] is not None]
    return {
        "track_sha256": hashlib.sha256(TRACK.read_bytes()).hexdigest(),
        "sdss_source": "https://data.sdss.org/sas/dr17/eboss/photoObj/frames/301/5934/1/frame-{band}-005934-1-0177.fits.bz2",
        "newfirm_source": "https://astroarchive.noirlab.edu/api/retrieve/{md5}/",
        "scope": "Exploratory, fixed ZTF median. TAN projection ignores NEWFIRM TNX distortion and frame corrections.",
        "method": "Radius 3 pixels, median sky at 5 to 8 pixels, at least half the annulus and full finite aperture.",
        "controls": "7.2 arcsec east/north grid, -12 to 12. Scores use control median and 1.4826 MAD.",
        "limits": "No quality masks or aperture correction. Raw NEWFIRM lacks flats and zero points. SDSS near edge.",
        "interpretation": "Aperture noise only. Orbit uncertainty, edges and missing archives limit inference.",
        "joint": pixels.joint([s[0] for _, s in items if s is not None]),
        "sdss_sky": pixels.joint([s[0] for _, s in items if s is not None and s[1] is not None])
        if len(edges) == 5
        else None,
        "edge_test": "Post-read SDSS check, same column and 12 times -95 to 25 rows excluding zero. Annuli overlap.",
        "sdss_edge": pixels.joint(edges) if len(edges) == 5 else None,
        "frames": [r for r, _ in items],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(args.data), indent=2, allow_nan=False) + "\n"
    if args.write:
        OUTPUT.write_text(text)
    elif text != OUTPUT.read_text():
        raise SystemExit("archive pixel replay differs")
