"""Compare separated ZTF strips and TESS camera transfer under the frozen design."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import held_seasons as h
import numpy as np
import selection as s
from astropy.time import Time
from scipy.stats import beta

from tess import reference_noise

HERE = Path(__file__).resolve().parent


def detectors():
    data = []
    for folder in s.FIELDS.values():
        with (s.ROOT / folder / "reverse-core-maxima-b15.tsv").open() as stream:
            data.append(s.reversed_maxima(list(csv.DictReader(stream, delimiter="\t"))))
    if list(s.FIELDS) != ["1/3", "1/4", "3/2"]:
        raise ValueError("unexpected detectors")
    train = np.concatenate(data[:2])
    test = data[2]
    loc, scale = s.fit(train)
    threshold = float(s.threshold(loc, scale, 64))
    ranks = (1 + (train[:, None] >= test).sum(0)) / (len(train) + 1)
    hits = int((ranks <= 0.01).sum())
    return dict(
        training="1/3 and 1/4",
        held="3/2",
        box=15,
        training_cores=len(train),
        held_cores=len(test),
        empirical_floor=1 / (len(train) + 1),
        at_one_percent=hits,
        upper_95_binomial=float(beta.ppf(0.95, hits + 1, len(test) - hits)) if hits < len(test) else 1.0,
        modeled_threshold=threshold,
        above_modeled=int((test > threshold).sum()),
        held_ranks=ranks.tolist(),
    )


def year_data(d, y, catalog, *, raw_maps=False, collect=None):
    rows = sorted(h.a.load_rows(h.ROOT / "blind-s19-ccd4/astrometry", y), key=lambda r: float(r["btjd"]))
    t = np.array([float(r["btjd"]) for r in rows])
    corner, _ = h.a.track(t)
    n, e, b = corner
    lines = h.a.sky(h.orbit(y), t, h.a.seasons.observer(t))
    xy = h.z.AS * np.column_stack([lines @ e, lines @ b]) / (lines @ n)[:, None]
    tasks = [(d, r, xy[i], h.HALF, corner, []) for i, r in enumerate(rows)]
    raw = h.a.parallel.ordered_map(h.read_frame, tasks, min_items=2)
    m = np.stack(raw)[:, :, : len(h.X)]
    keys = []
    dates = Time(t + 2457000, format="jd", scale="utc").iso
    for i, row in enumerate(rows):
        key = "-".join(row[k] for k in ("field", "ccdid", "qid", "filtercode"))
        refs = catalog[key]
        if len(refs) != 1 or refs[0][2] < 1 or refs[0][1] >= dates[i][:10]:
            raise ValueError("ambiguous reference or temporal overlap")
        keys.append(refs[0][0])
    for ids in h.z.nights_of(rows):
        g = [i for i in ids if m[i, 1, h.CENTER] > 0 and np.isfinite(m[i, 0, h.CENTER])]
        if not g:
            continue
        ref = [keys[i] for i in g]
        if collect is not None:
            collect.append(m[g])
        if raw_maps:
            yield m[g], ref, h.X - h.HALF
            continue
        result = reference_noise.evaluate(m[g], ref, h.X - h.HALF)
        row_data = dict(btjd=float(t[g].mean()), images=len(g), reference_candidates=ref)
        if result is None:
            yield dict(row_data, status="insufficient support"), None
        else:
            stats, score = result
            yield dict(row_data, status="measured", **stats), score


def build(data, *, collect=None):
    catalog_path = HERE / "ztf-references.json"
    catalog = json.loads(catalog_path.read_text())["keys"]
    frames = (data / "frames").resolve(strict=True)
    if frames.parent != data.resolve():
        raise ValueError("unexpected frames directory")
    pairs = [entry for y in h.a.YEARS for entry in year_data(frames, y, catalog, collect=collect)]
    if len(pairs) != 308 or sum(r["images"] for r, _ in pairs) != 718:
        raise ValueError("held season census")
    rows = [r for r, _ in pairs]
    scores = [v for _, v in pairs if v is not None]
    multi = [r for r, v in pairs if v is not None and r["images"] > 1]
    shared = [r for r in multi if r["images"] > len(set(r["reference_candidates"]))]

    def errors(items):
        if not items:
            raise ValueError("empty reference comparison")
        return {k: float(np.median([abs(r["observed"] / r[k] - 1) for r in items])) for k in ["diagonal", "grouped"]}

    return dict(
        scope="Historical camera holdout and disjoint sky strips. Unique IRSA field matches are reference "
        "candidates. The subtraction headers do not identify their exact provenance. Positions share images.",
        reference_sha256=hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
        detectors=detectors(),
        multi=len(multi),
        shared=len(shared),
        median_absolute_variance_error=errors(multi),
        shared_error=errors(shared),
        rank=reference_noise.bounds(scores, h.CENTER, np.flatnonzero(h.X - h.HALF > 10).tolist()),
        rows=rows,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "control-transfer.json"
    text = json.dumps(build(args.data), indent=1, allow_nan=False) + "\n"
    if args.write:
        path.write_text(text)
    elif text != path.read_text():
        raise SystemExit("control replay differs")
