"""Read the three in-field PTF Level 1 images and masks listed by IRSA.

Use ptf_pixels.py --data PTF --out ptf-pixels.json or --check ptf-pixels.json.
PTF holds the six FITS basenames at the URLs in the record. The exploratory
float64 apertures share the SDSS and NEWFIRM offsets. No random draw enters.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from archive_pixels import OFFSETS  # noqa: E402

sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
from tess import archive_photometry as pixels  # noqa: E402

BASE = "https://irsa.ipac.caltech.edu/ibe/data/ptf/images/level1/"
# The pfilename and afilename1 columns in the two metadata queries of archive-support.json.
FILES = {
    (145389, 10): "proc/2011/01/28/f2/c10/p13/v2/PTF_201101281962_i_p_scie_t044229_u009888140_f02_p004289_c10.fits",
    (145461, 10): "proc/2011/01/28/f2/c10/p13/v2/PTF_201101282411_i_p_scie_t054707_u009888130_f02_p004289_c10.fits",
    (408147, 1): "proc/2014/02/22/f2/c1/p5/v1/PTF_201402221269_i_p_scie_t030248_u019389809_f02_p004291_c01.fits",
}


def read(job):
    data, row = job
    return pixels.read_ptf(data, row, FILES[row["expid"], row["ccdid"]], BASE, OFFSETS)


def build_result(data):
    import parallel

    track = HERE / "archive-support.json"
    rows = [r for r in json.loads(track.read_text())["ptf"]["frames"] if r["inside_nominal_footprint"]]
    if len(rows) != 3 or {(r["expid"], r["ccdid"]) for r in rows} != FILES.keys():
        raise ValueError("PTF inventory mismatch")
    measured = parallel.ordered_map(read, [(data.resolve(), r) for r in rows], min_items=2)
    scores = [s for _, s in measured if s is not None]
    return {
        "track_sha256": hashlib.sha256(track.read_bytes()).hexdigest(),
        "frames": [r for r, _ in measured],
        "joint_complete_exposures": pixels.joint(scores) if scores else None,
        "limits": "Exploratory R-band apertures at catalog epochs. Midpoint and calibrated depth unresolved.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--check", type=Path)
    args = parser.parse_args()
    payload = (json.dumps(build_result(args.data), allow_nan=False, sort_keys=True, indent=1) + "\n").encode()
    if args.check:
        if args.check.read_bytes() != payload:
            raise ValueError("PTF record differs")
        print("PTF replay matches")
    else:
        args.out.write_bytes(payload)


if __name__ == "__main__":
    main()
