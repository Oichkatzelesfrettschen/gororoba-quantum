"""Compare reference-block and unrestricted exposure covariance on the same held sky."""

import argparse
import json
from pathlib import Path

import control_transfer as c
import numpy as np

from tess import linear_response as lr

HERE = Path(__file__).resolve().parent


def build(samples):
    original = json.loads((HERE / "control-transfer.json").read_text())
    rows = []
    scores = {key: [] for key in ("diagonal", "block", "full")}
    for base, (m, refs, x) in zip(original["rows"], samples, strict=True):
        if refs != base["reference_candidates"] or not np.array_equal(x, c.h.X - c.h.HALF):
            raise ValueError("night registration")
        pair = lr.calibrate(m, refs, x)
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
            rank=c.reference_noise.bounds(series, c.h.CENTER, np.flatnonzero(c.h.X - c.h.HALF > 10).tolist()),
            shared_error=float(np.median([abs(r[key]["variance"] - 1) for r in rows if r["shared"]])),
            multi_error=float(np.median([abs(r[key]["variance"] - 1) for r in rows if r["images"] > 1])),
            max_condition=max(r[key]["condition"] for r in rows),
        )
    return dict(summary=summary, rows=rows)


def inputs(data):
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
