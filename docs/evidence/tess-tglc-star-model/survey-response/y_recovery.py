"""Evaluate the frozen Pan-STARRS y stack. Supply the directory of registered inputs."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import y_prediction

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402
from tess import warp_controls as warp  # noqa: E402

OFFSETS = np.array([(0, 0)] + [(x, y) for x in range(-8, 9) for y in range(-8, 9) if x or y]) * 8


def build(root):
    record = json.loads((HERE / "y-prediction.json").read_text())
    if record != y_prediction.predict():
        raise ValueError("changed orbit")
    digests = json.loads((HERE / "y-inputs.json").read_text())
    jobs = [(root.resolve(), r, digests, OFFSETS) for r in record["records"]]
    if len(digests) != 4 * len(jobs):
        raise ValueError("input census")
    result = parallel.ordered_map(warp.measure, jobs, min_items=2)
    return dict(frames=[r for r, _ in result], stack=warp.summarize(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "y-recovery.json"
    text = json.dumps(build(args.data), indent=2, allow_nan=False) + "\n"
    if args.write:
        path.write_text(text)
    elif text != path.read_text():
        raise SystemExit("y replay differs")
