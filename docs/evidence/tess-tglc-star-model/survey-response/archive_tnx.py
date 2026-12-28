"""Replay the Kitt Peak apertures with the cubic NEWFIRM distortion in the FITS headers."""

import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "archive-tnx.json"


def measure(job):
    import archive_pixels as ap

    result, pair = ap.read(job, tnx=True)
    return result, pair, result.pop("max_component_error_pixels")


def build(root):
    import archive_joint
    import archive_pixels as ap

    track = json.loads(ap.TRACK.read_text())
    rows = ap.inventory(track)
    jobs = [(root.resolve(), r) for r in rows if r["survey"] != "SDSS"]
    corrected = archive_joint.parallel.ordered_map(measure, jobs, min_items=2)
    original = json.loads(ap.OUTPUT.read_text())["frames"]
    by_id = {r["image"]: r for r in original}
    frames = []
    scores = []
    for r, pair, _error in corrected:
        old = by_id[r["image"]]
        if old["sha256"] != r["sha256"]:
            raise ValueError("changed infrared image")
        if pair is not None:
            scores.append(pair[0])
            if old.get("hdu") == r["hdu"]:
                delta = np.array(r["xy_zero_based"]) - old["xy_zero_based"]
                r["shift_from_tan_pixels"] = round(float(np.linalg.norm(delta)), 4)
        frames.append(r)
    optical = archive_joint.parallel.ordered_map(
        ap.read, [(root.resolve(), r) for r in rows if r["survey"] == "SDSS"], min_items=2
    )
    ptf = archive_joint.parallel.ordered_map(
        archive_joint.ptf_pixels.read,
        [((root / "ptf").resolve(), r) for r in track["ptf"]["frames"] if r["inside_nominal_footprint"]],
        min_items=2,
    )
    if [r for r, _ in optical] != [r for r in original if r["units"] == "nanomaggy"] or [
        r for r, _ in ptf
    ] != json.loads((HERE / "ptf-pixels.json").read_text())["frames"]:
        raise ValueError("changed optical frames")
    optical_scores = [p[0] for _, p in optical if p is not None] + [p for _, p in ptf if p is not None]
    optical_joint = ap.pixels.joint(optical_scores)
    if optical_joint != json.loads((HERE / "archive-joint.json").read_text())["optical_only"]:
        raise ValueError("changed optical controls")
    return dict(
        scope="Exploratory TNX replay of the original apertures. Raw ADU without flats or masks.",
        comparison="WCSLIB TPV versus iterated cubic inverse at target and controls "
        "through the first covering chip, including off-chip projections.",
        max_component_error_pixels=round(max(e for _, _, e in corrected), 10),
        frames=frames,
        infrared=ap.pixels.joint(scores),
        optical=optical_joint,
        joint=ap.pixels.joint(scores + optical_scores),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(args.data), indent=2, allow_nan=False) + "\n"
    if args.write:
        OUTPUT.write_text(text)
    elif text != OUTPUT.read_text():
        raise SystemExit("TNX replay differs")
