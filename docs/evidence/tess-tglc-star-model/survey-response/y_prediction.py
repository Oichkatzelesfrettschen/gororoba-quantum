"""Freeze the eight-season orbit on y-band epochs excluded from the g, r, i, z analysis."""

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import archive_support as survey
import numpy as np
from astropy.utils import iers

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "y-prediction.json"
sys.path.insert(0, str(ROOT.parent))
import blind_s19_ccd4_astrometry as orbit  # noqa: E402
import blind_s19_ccd4_ps1_stack as ps1  # noqa: E402


def predict():
    iers.conf.auto_download = False
    old = survey.DATA / "ps1/ccd4-exposures.tsv"
    with old.open() as stream:
        seen = {r["image"].split(".")[-1] for r in csv.DictReader(stream, delimiter="\t")}
    with survey.IMAGES.open() as stream:
        rows = sorted(
            (float(r["MJD"]), r["Image"])
            for r in csv.DictReader(stream, delimiter="\t")
            if r["Telescope/Instrument"] == "Pan-STARRS1" and r["Filter"] == "y"
        )
    unique = {}
    for mjd, image in rows:
        if not re.fullmatch(r"rings\.v3\.skycell\.\d{4}\.\d{3}\.wrp\.y\.\d{5}_\d{5}", image):
            raise ValueError("unknown warp")
        if image.split(".")[-1] in seen:
            raise ValueError("exposure was in the earlier stack")
        unique.setdefault(mjd, image)
    if len(rows) != 29 or len(unique) != 27 or len({i.split(".")[-1] for i in unique.values()}) != 27:
        raise ValueError("unexpected exposure inventory")
    times = np.array(list(unique)) - 56999.5
    grid, _ = orbit.planets()
    if min(times) - orbit.T0 - 1 < min(grid) or max(times) - orbit.T0 > max(grid):
        raise ValueError("epoch outside orbit correction")
    site = ps1.haleakala(times)
    states = np.loadtxt(survey.SAMPLE, skiprows=1)
    xy, cov = survey.projection(states, lambda s: orbit.sky(s, times, site))
    records = [
        dict(
            image=name,
            mjd=mjd,
            radec_deg=line.round(8).tolist(),
            covariance_arcsec2=c.round(8).tolist(),
            sigma_major_arcsec=round(float(np.sqrt(np.linalg.eigvalsh(c)[-1])), 5),
        )
        for (mjd, name), line, c in zip(unique.items(), xy, cov, strict=True)
    ]
    return dict(
        inputs={f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in (survey.IMAGES, survey.SAMPLE, old)},
        selection="Pan-STARRS1 y only. Use the first sky cell in lexical order per common MJD. No griz exposure.",
        protocol="Use the predicted pixel at the CADC epoch. Sum signed radius 6 pixel flux after local median sky "
        "at radii 10 through 16. Apply the warp mask, positive weight and WCS. Require complete aperture, "
        "at least half the sky, and at least five local catalog stars for a zero point. Compare identical "
        "complete tracks on an east/north grid of 17 by 17 at 8 arcsec spacing. Combine fluxes with inverse "
        "variance weights estimated from displaced apertures. S is the target excess above the median of "
        "the control sums divided by their 1.4826 MAD. Require at least 99 complete controls and five epochs. "
        "Predict S below 4 at the fixed position given shallow y exposures and orbit uncertainty. A candidate "
        "requires S at least 4, upper rank at most 0.01 and positive odd and even chronological night halves. "
        "A negative constrains only aligned sources. No retrospective choice of a displaced position.",
        records=records,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    text = json.dumps(predict(), indent=2, allow_nan=False) + "\n"
    if parser.parse_args().write:
        OUTPUT.write_text(text)
    elif text != OUTPUT.read_text():
        raise SystemExit("prediction differs")
