"""Compare Gaussian and heavy-tailed likelihoods on new control apertures."""

import argparse
import json
from pathlib import Path

import numpy as np
import y_recovery as y

HERE = Path(__file__).resolve().parent


def scores(z, shift):
    """The Gaussian statistic is normalized to unit variance under diagonal noise."""
    gaussian = (z * shift).sum(0) / 4
    student = 2 * (np.log1p(z * z / 3) - np.log1p((z - shift) ** 2 / 3)).sum(0)
    return dict(gaussian=gaussian, student=student)


def compare(flux, grid):
    x, yoff = grid.T
    west = x < -8
    cal = (x > 8) & (yoff > 8)
    test = (x > 8) & (yoff < -8)
    used = np.isfinite(flux)
    if flux.shape != (10, len(grid)) or (used[:, west].sum(1) < 80).any():
        raise ValueError("insufficient training set")
    center = np.nanmedian(flux[:, west], axis=1)
    scale = 1.4826 * np.nanmedian(abs(flux[:, west] - center[:, None]), axis=1)
    if not np.isfinite(scale).all() or (scale <= 0).any():
        raise ValueError("invalid control scale")
    count = used.sum(0)
    classes = []
    combined = {key: dict(test=0, zero=0, positive=0) for key in ("gaussian", "student")}
    for lo, hi in ((5, 7), (8, 9), (10, 10)):
        cohort = (count >= lo) & (count <= hi)
        a = cohort & cal
        b = cohort & test
        n, k = int(a.sum()), int(b.sum())
        entry = dict(coverage=[lo, hi], calibration=n, test=k, minimum_rank=1 / (n + 1))
        classes.append(entry)
        if n < 19 or k < 20:
            continue
        inv = used[:, cohort] / scale[:, None]
        shift = 4 * inv / np.linalg.norm(inv, axis=0)
        z = np.where(used[:, cohort], flux[:, cohort] - center[:, None], 0) * inv
        ca, te = cal[cohort], test[cohort]
        null = scores(z, shift)
        plant = scores(z + shift, shift)
        peak = np.argmax(null["gaussian"][ca])
        contribution = (z * shift)[:, ca][:, peak]
        entry["largest_positive_share"] = float(contribution.max() / np.maximum(0, contribution).sum())
        for name, values in null.items():
            training = values[ca]

            def rank(v, training=training):
                return (1 + (training[:, None] >= v).sum(0)) / (len(training) + 1)

            zero = rank(values[te])
            positive = rank(plant[name][te])
            entry[name] = [
                dict(alpha=alpha, zero=int((zero <= alpha).sum()), positive=int((positive <= alpha).sum()))
                for alpha in (0.05, 0.01, 0.001, 0.0001)
                if 1 / (n + 1) <= alpha
            ]
            combined[name]["test"] += k
            for key in ("zero", "positive"):
                combined[name][key] += entry[name][0][key]
    return dict(classes=classes, pooled_at_five_percent=combined)


def build(data):
    frozen = json.loads((HERE / "y-prediction.json").read_text())
    if frozen != y.y_prediction.predict():
        raise ValueError("changed orbit")
    old = json.loads((HERE / "y-recovery.json").read_text())
    digests = json.loads((HERE / "y-inputs.json").read_text())
    grid = np.array([(i, j) for i in range(-34, 35) for j in range(-34, 35) if max(abs(i), abs(j)) >= 18]) * 8
    offsets = np.vstack(([0, 0], grid))
    jobs = [
        (data.resolve(), r, digests, offsets)
        for r, base in zip(frozen["records"], old["frames"], strict=True)
        if r["image"] == base["image"] and base["status"] == "usable"
    ]
    values = []
    for _info, pair in y.parallel.ordered_map(y.warp.measure, jobs, min_items=2):
        if pair is None:
            raise ValueError("lost epoch")
        values.append(pair[0][1:])
    return compare(np.stack(values), grid)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(args.data), indent=1, allow_nan=False) + "\n"
    path = HERE / "outer-controls.json"
    if args.write:
        path.write_text(text)
    elif path.read_text() != text:
        raise SystemExit("outer replay differs")
