"""Stress-test band transfer on previously opened observations with separated reference keys."""

import csv
import json
from pathlib import Path

import numpy as np

import parallel
from tess import linear_response


def data():
    base = Path(__file__).resolve().parents[1]
    refs = json.loads((base / "survey-response/ztf-references.json").read_text())["keys"]
    root = base / "blind-s19-ccd4"
    lookup = {}
    with (root / "astrometry/astrometry-frames.csv").open() as stream:
        for row in csv.DictReader(stream):
            key = "-".join(row[k] for k in ("field", "ccdid", "qid", "filtercode"))
            match = (round(float(row["btjd"]), 5), row["filtercode"][1:])
            lookup.setdefault(match, []).append(key)
    values = []
    with (root / "nights/by-image.tsv").open() as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            keys = lookup.get((float(row["btjd"]), row["filter"]), [])
            if len(keys) != 1 or len(refs.get(keys[0], [])) != 1:
                continue
            values.append(
                (int(row["season"]), row["filter"], refs[keys[0]][0][0], float(row["flux"]), float(row["error"]))
            )
    if not values:
        raise ValueError("empty exposure join")
    return tuple(np.asarray(col) for col in zip(*values, strict=True))


def forecast(values, errors, keys, rho):
    same = np.equal.outer(keys, keys)
    cov = np.outer(errors, errors) * (rho * same + (1 - rho) * np.eye(len(keys)))
    fit = linear_response.fit(values[:, None], np.ones((len(keys), 1)), cov, verify_response=True)
    grid = np.arange(-100, 501) / 100
    blocks = np.unique(keys)
    loss = np.zeros_like(grid)
    # A multivariate t with three degrees of freedom per independent reference block.
    for ref in blocks:
        take = keys == ref
        white = np.linalg.solve(np.linalg.cholesky(cov[np.ix_(take, take)]), values[take, None] - grid)
        loss += (3 + take.sum()) * np.log1p(np.sum(white**2, axis=0) / 3)
    index = int(np.argmin(loss))
    if index in (0, len(grid) - 1):
        raise ValueError("profile ended at flux limit")
    return float(fit["flux"][0]), float(grid[index])


def evaluate(job):
    values, errors, keys, rho, held, scale = job
    estimates = forecast(values, errors, keys, rho)
    return [float(np.mean(((held - v) / scale) ** 2)) for v in estimates]


def run():
    season, band, refs, flux, err = data()
    test = season == 2025
    train = (season < 2025) & ~np.isin(refs, refs[test])
    if not test.any() or not np.all(np.isfinite(flux) & np.isfinite(err) & (err > 0)):
        raise ValueError("invalid transfer data")
    report = {"joined": len(season), "test": int(test.sum()), "train": int(train.sum())}
    jobs = []
    targets = []
    for label in ("g", "r", "common"):
        use = train if label == "common" else train & (band == label)
        select = test if label == "common" else test & (band == label)
        entry = {"train": int(use.sum()), "test": int(select.sum()), "training_groups": len(np.unique(refs[use]))}
        if use.any() and select.any():
            for rho in (0.0, 0.1):
                jobs.append((flux[use], err[use], refs[use], rho, flux[select], err[select]))
                targets.append((label, str(rho)))
        report[label] = entry
    for (label, key), scores in zip(targets, parallel.ordered_map(evaluate, jobs, min_items=2), strict=True):
        report[label][key] = scores
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
