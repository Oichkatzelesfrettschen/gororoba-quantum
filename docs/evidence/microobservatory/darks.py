"""Measure dark-frame differences and test spatial correction on separate UTC dates."""

import argparse
import hashlib
import json
import re
from io import BytesIO
from pathlib import Path

import numpy as np
from astropy.io import fits

from parallel import ordered_map
from tess.microobservatory import read_image


def read_dark(item):
    folder, line = item
    digest, name = line.split()
    if not re.fullmatch(r"Dark-C-[0-9]{12}\.FITS", name):
        raise ValueError("invalid dark filename")
    raw = (folder / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("dark digest mismatch")
    image, meta, mid = read_image(raw)
    if meta != ("Dark-C-", "Cecilia", "Main", "Opaque", 60.0, 5.0) or name[7:13] != mid.strftime("%y%m%d"):
        raise ValueError("unexpected dark metadata")
    temperature = fits.getheader(BytesIO(raw))["CAMTEMP"]
    if not 0 < temperature < 500:
        raise ValueError("temperature unavailable")
    return mid.date().isoformat(), temperature, image


def compare(item):
    date, temperature, pair, others = item
    result = dict(
        date=date,
        kelvin=temperature.tolist(),
        medians=np.median(pair, axis=(1, 2)).tolist(),
        clipped=int(np.sum(pair >= 4095)),
    )
    if temperature[0] != temperature[1] or result["clipped"]:
        return result
    result["difference_sd"] = np.std(pair[1] - pair[0], ddof=1) / np.sqrt(2)
    if len(others) >= 2 and np.max(others) < 4095:
        master = np.median(others, axis=0)
        result.update(
            training=len(others),
            raw_sd=np.std(pair, axis=(1, 2)).tolist(),
            corrected_sd=np.std(pair - master, axis=(1, 2)).tolist(),
            mirrored_sd=np.std(pair - master[:, ::-1], axis=(1, 2)).tolist(),
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    lines = Path(__file__).with_suffix(".sha256").read_text().splitlines()
    if len(lines) != 20 or len({line.split()[0] for line in lines}) != 20:
        raise ValueError("expected 20 distinct exposures")
    rows = ordered_map(read_dark, [(args.folder, line) for line in lines], min_items=2)
    dates, temperatures, images = (np.asarray(col) for col in zip(*rows, strict=True))
    jobs = []
    for date in np.unique(dates):
        same = dates == date
        if same.sum() != 2:
            raise ValueError("expected pairs")
        matched = ~same & (temperatures == temperatures[same][0])
        jobs.append((str(date), temperatures[same], images[same], images[matched]))
    print(json.dumps(ordered_map(compare, jobs, min_items=2), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
