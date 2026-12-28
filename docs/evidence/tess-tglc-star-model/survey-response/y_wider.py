"""Post-opening control extension. Preserve every original target, noise estimate and inclusion decision."""

import argparse
import json
from pathlib import Path

import numpy as np
import y_recovery as y

HERE = Path(__file__).resolve().parent


def build(root):
    record = json.loads((HERE / "y-prediction.json").read_text())
    if record != y.y_prediction.predict():
        raise ValueError("changed orbit")
    initial = json.loads((HERE / "y-recovery.json").read_text())
    digests = json.loads((HERE / "y-inputs.json").read_text())
    outer = np.array([(i, j) for i in range(-16, 17) for j in range(-16, 17) if max(abs(i), abs(j)) > 8]) * 8
    extended = np.vstack((y.OFFSETS, outer))
    jobs = [(root.resolve(), r, digests, extended) for r in record["records"]]
    full = y.parallel.ordered_map(y.warp.measure, jobs, min_items=2)
    results = []
    for (frame, pair), old in zip(full, initial["frames"], strict=True):
        if frame["image"] != old["image"] or frame["status"] != old["status"]:
            raise ValueError("inclusion changed")
        if pair is not None:
            flux = pair[0]
            original = flux[1 : len(y.OFFSETS)]
            sigma = y.warp.scatter(original[np.isfinite(original)])
            if round(sigma, 6) != old["noise_nmgy"] or frame["target_nmgy"] != old["target_nmgy"]:
                raise ValueError("changed flux or noise")
            results.append((frame, (flux, sigma)))
    return dict(
        scope="Exploratory expansion from 17 to 33 points on each axis. Shared data, fixed aperture and weights.",
        stack=y.warp.summarize(results),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "y-wider.json"
    text = json.dumps(build(args.data), indent=2, allow_nan=False) + "\n"
    if args.write:
        path.write_text(text)
    elif text != path.read_text():
        raise SystemExit("wider control replay differs")
