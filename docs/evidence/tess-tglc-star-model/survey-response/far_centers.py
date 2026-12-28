"""Registered fixed-center far-window pilot. Retain controls before using --open."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import far_windows as f
import numpy as np
from astropy.utils import iers

sys.path.insert(0, str(f.EVIDENCE))
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402

HERE = Path(__file__).resolve().parent
GRID = 32 * np.array([(x, y) for y in range(-4, 5) for x in range(-4, 5)])
HOME = 40
RATES = np.r_[-f.EXTRA[::-1], -1.9, 0.0, 1.9, f.EXTRA]


def bank(geo):
    states = [("reference", geo.reference)]
    if geo.field == "far7":
        distances = np.arange(geo.near, 72.01, geo.step)
        rows = stack.parallel.ordered_map(f.refits, [(geo, d, stack.RESIDUAL) for d in distances])
        for _, _, group, extra in rows:
            if extra and extra[0] <= stack.RESIDUAL:
                states.append(("low", extra[1]))
            if group:
                states.extend(("low", s) for bound, match, s in group if bound and match)
        f.require(len(states) == 14, "unexpected low-distance support")
    return states


def sample(top, weight, path, omit, opened, common=False):
    """Require minimum support on both selections. Select by weights alone before accessing scores."""
    h = top.shape[1] // 2
    f.require(top.shape == weight.shape == (len(path[0]), 2 * h + 1, 2 * h + 1), "map shape")
    f.require(0 <= omit < len(top), "dense night")
    f.require(np.isfinite(path).all(), "invalid path")
    coords = np.rint(path).astype(int)[:, None, :, :] + GRID[None, :, None, :]
    fits = (np.abs(coords) <= h).all((1, 2, 3))
    x, y = np.moveaxis(coords[fits] + h, -1, 0)
    index = np.arange(len(top))
    q = weight[index, y, x].astype(float)
    present = (q > 0) & np.isfinite(q)
    if common:
        present = np.broadcast_to(present.all(axis=1, keepdims=True), present.shape).copy()
        q = np.where(present, q, 0)
    present[:, :, omit] = False
    good = (present.sum(-1) >= 35).all(-1)
    selected = np.flatnonzero(fits)[good]
    cells = np.arange(len(GRID)) if opened else np.delete(np.arange(len(GRID)), HOME)
    x, y = x[good][:, cells], y[good][:, cells]
    q = q[good][:, cells]
    a = top[index, y, x].astype(float)
    f.require(np.isfinite(q).all() and (q >= 0).all() and np.isfinite(a[q > 0]).all(), "invalid map sample")
    a = np.where(q > 0, a, 0)

    def both(v):
        return np.stack([v.sum(-1), np.delete(v, omit, axis=-1).sum(-1)])

    return selected, cells, both(a), both(q)


def collect(data, field, reverse, opened, geo, states, common=False):
    label = field + ("-reversed" if reverse else "")
    with np.load(data / "ztf" / f"{label}-maps.npz") as archive:
        t, weight, top = archive["times"], archive["weight"], archive["top"]
    source = json.loads((HERE / "far-windows.json").read_text())[field]["reverse" if reverse else "forward"]
    for key, values in [("weight", weight), ("times", t)]:
        f.require(hashlib.sha256(values).hexdigest() == source[key + "_sha256"], "map support changed")
    dense = int(np.argmin(abs(t - source["dense_night_btjd"])))
    f.require(abs(t[dense] - source["dense_night_btjd"]) < 0.001, "wrong dense night")
    dt = t - stack.T0
    center = geo.ground(geo.reference, t, reverse)
    paths = []
    labels = []
    for kind, state in states:
        offset = geo.ground(state, t, reverse) - center
        paths.append(offset[None] + np.outer(RATES, dt)[:, :, None] * [1.0, 0.0])
        for rate in RATES:
            group = "anchor" if abs(rate) <= 1.9 else ("east" if rate > 0 else "west")
            labels.append((field + "_" + kind + "_" + group, state[4], rate, len(paths) - 1))
    selected, cells, a, q = sample(top, weight, np.concatenate(paths), dense, reverse or opened, common)
    return dict(labels=[labels[i] for i in selected], cells=cells, a=a, q=q, digest=hashlib.sha256(top).hexdigest())


def intersect(forward, reverse):
    shared = set(forward["labels"]) & set(reverse["labels"])
    expected = {label[0] for d in (forward, reverse) for label in d["labels"]}
    f.require(shared and {label[0] for label in shared} == expected, "missing window")
    for d in (forward, reverse):
        keep = [i for i, label in enumerate(d["labels"]) if label in shared]
        d["labels"] = [d["labels"][i] for i in keep]
        for key in ("a", "q"):
            d[key] = d[key][:, keep]
    f.require(forward["labels"] == reverse["labels"], "mismatched order")


def paired(data, opened):
    manifest = json.loads((HERE / "far-windows.json").read_text())
    vectors = (data / "ztf/tess-vectors.json").read_bytes()
    f.require(hashlib.sha256(vectors).hexdigest() == manifest["vectors_sha256"], "changed vectors")
    for field in f.FIELDS:
        geo = stack.Geometry(field, data / "ztf", data / "binned")
        states = bank(geo)
        forward = collect(data, field, False, opened, geo, states)
        reverse = collect(data, field, True, opened, geo, states)
        intersect(forward, reverse)
        f.require(
            len({label[0] for label in forward["labels"]}) == 3 * len({kind for kind, _ in states}), "lost window"
        )
        yield forward, reverse


def run(data, opened):
    if opened:
        frozen = json.loads((HERE / "far-center-controls.json").read_text())
        f.require(run(data, False) == frozen, "control replay differs")
    return score(paired(data, opened), opened)


def score(pairs, opened):
    iers.conf.auto_download = False
    controls = np.full(81, -np.inf)
    homes = {}
    ideal = {}
    seeds = {}
    for forward, reverse in pairs:
        for sense, store in (("forward", forward), ("reverse", reverse)):
            a, q, cells = store["a"], store["q"], store["cells"]
            scores = a / np.sqrt(q)
            f.require(np.isfinite(scores).all(), "nonfinite score")
            name = store["labels"][0][0].split("_")[0]
            seeds[name + "_" + sense] = store["digest"]
            ix = cells != HOME if sense == "forward" else np.ones(len(cells), bool)
            controls[cells[ix]] = np.maximum(controls[cells[ix]], scores[:, :, ix].max((0, 1)))
            if sense == "reverse":
                continue
            labels = store["labels"]
            for window in sorted({label[0] for label in labels}):
                tracks = np.array([i for i, label in enumerate(labels) if label[0] == window])
                order = sorted(tracks, key=lambda i: labels[i][1:])
                trial = np.array(order)[np.arange(64) % len(tracks)]
                cols = np.flatnonzero(cells != HOME)[:64]
                ideal[window] = (
                    len(tracks),
                    len({labels[i][-1] for i in trial}),
                    scores[:, trial, cols],
                    np.sqrt(q[:, trial, cols]),
                )
                if opened:
                    best = scores[:, tracks, HOME].max(axis=1)
                    homes[window] = best.tolist()
    f.require(np.isfinite(controls).all(), "invalid control")
    bar = float(controls.max())
    result = {
        "top_sha256": seeds,
        "control_maxima": controls.tolist(),
        "bar": bar,
        "selections": ["all", "without_dense"],
        "ideal_linear_recovery_of_64": {
            window: {
                "tracks": n,
                "sampled_states": k,
                **{str(m): (s + w * 10 ** (-0.4 * (m - 22.5)) > bar).sum(1).tolist() for m in (21.4, 21.8, 22.2)},
            }
            for window, (n, k, s, w) in ideal.items()
        },
    }
    if not opened:
        return result
    f.require(result == json.loads((HERE / "far-center-controls.json").read_text()), "control replay differs")
    largest = max(max(v) for v in homes.values())
    return dict(
        bar=bar,
        maxima=homes,
        largest=largest,
        above_bar=largest > bar,
        paired_upper_rank=(1 + int((np.delete(controls, HOME) >= largest).sum())) / 81,
    )


def sensitivity(data):
    """Post-opening forward ranks with the same search on target and controls."""
    f.require(run(data, True) == json.loads((HERE / "far-center-home.json").read_text()), "home replay differs")
    out = {}
    for common in (False, True):
        scores = np.full(len(GRID), -np.inf)
        counts = {}
        for field in f.FIELDS:
            geo = stack.Geometry(field, data / "ztf", data / "binned")
            store = collect(data, field, False, True, geo, bank(geo), common)
            counts[field] = len(store["labels"])
            if counts[field]:
                scores = np.maximum(scores, (store["a"] / np.sqrt(store["q"])).max((0, 1)))
        metrics = {}
        if all(counts.values()):
            f.require(np.isfinite(scores).all(), "invalid forward maximum")
            metrics = dict(
                target=float(scores[HOME]),
                control_max=float(np.delete(scores, HOME).max()),
                rank=float((scores >= scores[HOME]).sum() / len(scores)),
            )
        out["identical_nights_per_track" if common else "individual_support"] = dict(tracks=counts, **metrics)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--open", action="store_true")
    modes.add_argument("--sensitivity", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(sensitivity(args.data) if args.sensitivity else run(args.data, args.open), indent=1, allow_nan=False)
    )
