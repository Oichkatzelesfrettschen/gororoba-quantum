"""Use a single displaced track across every readable archive and keep incomplete coverage explicit."""

import json
import sys
from pathlib import Path

import archive_pixels
import ptf_pixels
import tautenburg_pixels

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402


def main(data):
    track = json.loads(archive_pixels.TRACK.read_text())
    jobs = [(data.resolve(), r) for r in archive_pixels.inventory(track)]
    ground = [((data / "ptf").resolve(), r) for r in track["ptf"]["frames"] if r["inside_nominal_footprint"]]
    if len(jobs) != 28 or len(ground) != 3:
        raise ValueError("archive inventory changed")
    first = parallel.ordered_map(archive_pixels.read, jobs, min_items=2)
    second = parallel.ordered_map(ptf_pixels.read, ground, min_items=2)
    for name, rows in [("archive-pixels.json", first), ("ptf-pixels.json", second)]:
        if [r for r, _ in rows] != json.loads((HERE / name).read_text())["frames"]:
            raise ValueError(f"replay mismatch for {name}")
    tls = tautenburg_pixels.build_result(data / "tautenburg")
    if tls != json.loads((HERE / "tautenburg-pixels.json").read_text()) or tls["covered_positions"]:
        raise ValueError("Tautenburg coverage changed")
    sdss = [pair[0] for r, pair in first if pair is not None and r["units"] == "nanomaggy"]
    ptf = [s for _, s in second if s is not None]
    all_scores = [pair[0] for _, pair in first if pair is not None] + ptf
    return dict(
        all_complete=archive_pixels.pixels.joint(all_scores),
        optical_only=archive_pixels.pixels.joint(sdss + ptf),
        outside_detector_tautenburg=[r["image"] for r in tls["frames"]],
        scope="Fixed positions. Secondary optical subset. Incomplete apertures supply no brightness limit.",
    )


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=1, allow_nan=False))
