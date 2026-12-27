"""Compare reference-block and unrestricted exposure covariance on the same held sky."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402
from tess import linear_response as lr  # noqa: E402
from tess import reference_noise  # noqa: E402

EAST = np.repeat(np.arange(-80, 81, 10), 17)


def solve_night(sample):
    return lr.calibrate(*sample)


def build(samples):
    original = json.loads((HERE / "control-transfer.json").read_text())
    rows = []
    scores = {key: [] for key in ("diagonal", "block", "full")}
    jobs = list(samples)
    for base, (m, refs, x), pair in zip(original["rows"], jobs, parallel.ordered_map(solve_night, jobs), strict=True):
        if len(m) != base["images"] or refs != base["reference_candidates"] or not np.array_equal(x, EAST):
            raise ValueError("night registration")
        if (pair is None) != (base["status"] != "measured"):
            raise ValueError("support change")
        if pair is None:
            continue
        stats, values = pair
        for key in scores:
            scores[key].append(values[key])
        rows.append(dict(btjd=base["btjd"], shared=len(set(refs)) < len(refs), images=len(refs), **stats))
    summary = {}
    for key, series in scores.items():
        peak = rows[int(np.argmax([r[key]["score"] for r in rows]))]
        summary[key] = dict(
            peak_btjd=peak["btjd"],
            rank=reference_noise.bounds(series, len(EAST) // 2, np.flatnonzero(EAST > 10).tolist()),
            shared_error=float(np.median([abs(r[key]["variance"] - 1) for r in rows if r["shared"]])),
            multi_error=float(np.median([abs(r[key]["variance"] - 1) for r in rows if r["images"] > 1])),
            max_condition=max(r[key]["condition"] for r in rows),
        )
    return dict(summary=summary, rows=rows)


def inputs(data):
    import control_transfer as c

    catalog = json.loads((HERE / "ztf-references.json").read_text())["keys"]
    frames = (data / "frames").resolve(strict=True)
    if frames.parent != data.resolve():
        raise ValueError("unexpected frames directory")
    for year in c.h.a.YEARS:
        yield from c.year_data(frames, year, catalog, raw_maps=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(inputs(args.data)), indent=1, allow_nan=False) + "\n"
    path = HERE / "gls.json"
    if args.write:
        path.write_text(text)
    elif path.read_text() != text:
        raise SystemExit("GLS replay differs")
