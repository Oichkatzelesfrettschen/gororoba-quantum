"""Measure mask-dependent loss of power on the previously opened Pan-STARRS y warps."""

import argparse
import json
from pathlib import Path

import numpy as np
import y_recovery as y

from tess import linear_response as lr

HERE = Path(__file__).resolve().parent


def preflight(coverage, east):
    """Decide whether a rank can meet its threshold without seeing a test value."""
    bins = [(5, 7), (8, 9), (10, 10)]
    if coverage[0] != 10 or coverage.max() > 10 or east[0] != 0:
        raise ValueError("expected ten registered target exposures")
    out = []
    for low, high in bins:
        eligible = (coverage >= low) & (coverage <= high) & (east > 8)
        calibration = eligible & (east % 16 == 0)
        test = eligible & ~calibration
        count = int(calibration.sum())
        out.append(
            (
                dict(
                    coverage=[low, high],
                    calibration=count,
                    test=int(test.sum()),
                    floor=1 / (1 + count),
                    attainable=[alpha for alpha in [0.05, 0.01, 0.001, 0.0001] if 1 / (1 + count) <= alpha],
                ),
                calibration,
                test,
            )
        )
    return out


def partial(flux, east):
    active = np.isfinite(flux)
    count = active.sum(0)
    groups = preflight(count, east)
    west = east < -8
    if np.any(active[:, west].sum(1) < 80):
        raise ValueError("too few training apertures")
    center = np.nanmedian(flux[:, west], axis=1)
    scale = 1.4826 * np.nanmedian(abs(flux[:, west] - center[:, None]), axis=1)
    if not np.isfinite(scale).all() or not (scale > 0).all():
        raise ValueError("invalid training scale")
    scores = np.full(len(count), np.nan)
    err = scores.copy()
    for mask in np.unique(active.T, axis=0):
        if mask.sum() < 5:
            continue
        use = (active == mask[:, None]).all(0)
        d = (flux - center[:, None])[mask][:, use]
        fit = lr.fit(d, np.ones_like(d), np.diag(scale[mask] ** 2))
        scores[use] = fit["score"]
        err[use] = fit["error"]
    result = []
    for info, cal, test in groups:
        control = scores[cal]

        def ranks(values, control=control):
            return (1 + (control[:, None] >= values).sum(0)) / (1 + len(control))

        if not np.isfinite(scores[cal | test]).all():
            raise ValueError("missing score")
        if test.any():
            info["median_error_nmgy"] = float(np.median(err[test]))
            info["median_score"] = float(np.median(scores[test]))
            info["rates"] = [
                dict(
                    alpha=a,
                    zero=int((ranks(scores[test]) <= a).sum()),
                    plus_four=int((ranks(scores[test] + 4) <= a).sum()),
                )
                for a in info["attainable"]
            ]
        if info["coverage"] == [10, 10]:
            info["retrospective_target"] = dict(
                score=float(scores[0]), flux_nmgy=float(scores[0] * err[0]), rank=float(ranks(scores[:1])[0])
            )
        result.append(info)
    return dict(
        eligible=int(((count >= 5) & (east > 8)).sum()),
        complete=int(((count == 10) & (east > 8)).sum()),
        cohorts=result,
        scope="Within-count calibration. Different masks may sample different depths. "
        "Four formal errors added to measured tracks after aperture selection. "
        "Adjacent tracks share sky structure.",
    )


def build(data):
    frozen = json.loads((HERE / "y-prediction.json").read_text())
    if frozen != y.y_prediction.predict():
        raise ValueError("changed prediction")
    old = json.loads((HERE / "y-recovery.json").read_text())
    digests = json.loads((HERE / "y-inputs.json").read_text())
    grid = np.array([(0, 0)] + [(i, j) for i in range(-16, 17) for j in range(-16, 17) if i or j]) * 8
    jobs = [(data.resolve(), r, digests, grid) for r in frozen["records"]]
    flux = []
    for (info, pair), base in zip(
        y.parallel.ordered_map(y.warp.measure, jobs, min_items=2), old["frames"], strict=True
    ):
        if any(info.get(k) != base.get(k) for k in ("image", "status", "target_nmgy", "stellar_zp")):
            raise ValueError("changed exposure")
        if pair is not None:
            flux.append(pair[0])
    return partial(np.stack(flux), grid[:, 0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(args.data), indent=1, allow_nan=False) + "\n"
    path = HERE / "partial-tracks.json"
    if args.write:
        path.write_text(text)
    elif path.read_text() != text:
        raise SystemExit("partial track replay differs")
