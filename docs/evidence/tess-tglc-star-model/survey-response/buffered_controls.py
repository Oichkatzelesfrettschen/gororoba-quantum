"""Profile unknown positive flux on spatially separated PS1 y controls."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import y_recovery as y
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "buffered-controls-protocol.json"
OUTPUT = HERE / "buffered-controls.json"
GRID = np.arange(129) * 0.5
PLANTS = np.array([0, 3, 6, 9])
MODELS = ("gaussian", "student")
LEVELS = (0.05, 0.01)


def profile(flux, inv):
    """Missing epochs have zero inverse scale and contribute zero to both likelihoods."""
    z = np.where(inv > 0, flux, 0) * inv
    shift = GRID[:, None, None] * inv
    gaussian = (shift * (z - 0.5 * shift)).sum(axis=1)
    student = 2 * (np.log1p(z * z / 3) - np.log1p((z - shift) ** 2 / 3)).sum(axis=1)
    out = {}
    for name, values in zip(MODELS, (gaussian, student), strict=True):
        if not np.isfinite(values).all():
            raise ValueError("nonfinite likelihood")
        out[name] = values.max(axis=0), GRID[values.argmax(axis=0)]
    return out


def ranks(control, values):
    return (1 + (control[:, None, None] >= values).sum(axis=0)) / (len(control) + 1)


def separation(xy):
    distance = float(cKDTree(xy).query(xy, k=2, workers=1)[0][:, 1].min())
    if not np.isfinite(distance) or distance <= 32:
        raise ValueError("sky annuli can touch")
    return distance


def checks():
    flux = np.tile([-1.0, 0, 4.5, 6, 69], (10, 1))
    flux[0] = np.nan
    inv = np.isfinite(flux) / np.arange(1, 11)[:, None]
    for score, fit in profile(flux, inv).values():
        np.testing.assert_array_equal(fit, [0, 0, 4.5, 6, 64])
        np.testing.assert_array_equal(score[:2], [0, 0])
    np.testing.assert_array_equal(ranks(np.zeros(19), np.array([[0, 1]])), [[1, 0.05]])
    with np.testing.assert_raises_regex(ValueError, "annuli"):
        separation(np.array([[0, 0], [32, 0]]))


def measure(job):
    inputs, base = job
    # Inspect the registered WCS before reusing the frozen photometry routine.
    nearest = separation(y.warp.project(*inputs)[1])
    info, pair = y.warp.measure(inputs)
    if pair is None or any(info[k] != base[k] for k in ("image", "status", "target_nmgy", "stellar_zp")):
        raise ValueError("changed exposure")
    return nearest, pair[0][1:]


def paired(flags):
    gaussian, student = flags
    return dict(
        gaussian=int(gaussian.sum()),
        student=int(student.sum()),
        both=int((gaussian & student).sum()),
        gaussian_only=int((gaussian & ~student).sum()),
        student_only=int((student & ~gaussian).sum()),
    )


def cohort(job):
    lo, hi, flux, scale, cal, test = job
    active = np.isfinite(flux)
    count = active.sum(axis=0)
    keep = (count >= lo) & (count <= hi)
    a, b = cal & keep, test & keep
    n, k = int(a.sum()), int(b.sum())
    row = dict(coverage=[lo, hi], calibration=n, test=k, minimum_rank=1 / (n + 1))
    levels = [alpha for alpha in LEVELS if k >= 20 and 1 / (n + 1) <= alpha]
    if not levels:
        return row
    inv = active / scale[:, None]
    null = profile(flux[:, a], inv[:, a])
    shifted = (flux[:, b, None] + PLANTS).reshape(len(scale), -1)
    trial = profile(shifted, np.repeat(inv[:, b], len(PLANTS), axis=1))
    empirical = []
    for name in MODELS:
        control, control_fit = null[name]
        score, fit = (v.reshape(k, len(PLANTS)) for v in trial[name])
        empirical.append(ranks(control, score))
        row[name] = dict(
            calibration_upper=int((control_fit == GRID[-1]).sum()),
            test_upper=(fit == GRID[-1]).sum(axis=0).tolist(),
            median_fit_nmgy=np.median(fit, axis=0).tolist(),
        )
    row["rates"] = [
        dict(alpha=alpha, counts=[paired(flags) for flags in (np.stack(empirical) <= alpha).transpose(2, 0, 1)])
        for alpha in levels
    ]
    return row


def pool(rows, alpha):
    eligible = [(r["test"], v["counts"]) for r in rows for v in r.get("rates", []) if v["alpha"] == alpha]
    if not eligible:
        return dict(alpha=alpha, test=0)
    counts = [
        {key: sum(entry[key] for entry in group) for key in group[0]}
        for group in zip(*(c for _, c in eligible), strict=True)
    ]
    return dict(alpha=alpha, test=sum(k for k, _ in eligible), counts=counts)


def build(data):
    checks()
    protocol = json.loads(PROTOCOL.read_bytes())
    files = {}
    for name in ("y-prediction.json", "y-recovery.json", "y-inputs.json"):
        raw = (HERE / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != protocol["inputs"][name]:
            raise ValueError("changed registration")
        files[name] = json.loads(raw)
    frozen = files["y-prediction.json"]
    if frozen != y.y_prediction.predict():
        raise ValueError("changed orbit")
    x, north = np.mgrid[-264:265:12, -264:265:12].reshape(2, -1)
    use = (x <= -24) | ((x >= 24) & (abs(north) >= 24))
    x, north = x[use], north[use]
    offsets = np.vstack(([0, 0], np.column_stack([x, north])))
    jobs = []
    for record, base in zip(frozen["records"], files["y-recovery.json"]["frames"], strict=True):
        if record["image"] != base["image"]:
            raise ValueError("misaligned exposure")
        if base["status"] == "usable":
            jobs.append(((data.resolve(), record, files["y-inputs.json"], offsets), base))
    if len(jobs) != 10:
        raise ValueError("expected ten accepted epochs")
    distances, values = zip(*y.parallel.ordered_map(measure, jobs, min_items=2), strict=True)
    flux = np.stack(values)
    west, cal, test = x <= -24, (x >= 24) & (north >= 24), (x >= 24) & (north <= -24)
    training = flux[:, west]
    sizes = np.isfinite(training).sum(axis=1)
    if np.any(sizes < 80) or np.isinf(flux).any():
        raise ValueError("invalid training support")
    center = np.nanmedian(training, axis=1)
    scale = 1.4826 * np.nanmedian(abs(training - center[:, None]), axis=1)
    if not np.isfinite(scale).all() or np.any(scale <= 0):
        raise ValueError("invalid training scale")
    tasks = [(lo, hi, flux - center[:, None], scale, cal, test) for lo, hi in ((5, 7), (8, 9), (10, 10))]
    classes = y.parallel.ordered_map(cohort, tasks, min_items=2)
    return dict(
        protocol_sha256=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
        minimum_separation_pixels=min(distances),
        training_per_epoch=sizes.tolist(),
        calibration_sites=int(cal.sum()),
        test_sites=int(test.sum()),
        added_nmgy=PLANTS.tolist(),
        classes=classes,
        pooled=[pool(classes, alpha) for alpha in LEVELS],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = (json.dumps(build(args.data), indent=1, allow_nan=False) + "\n").encode()
    if args.write:
        with OUTPUT.open("xb") as output:
            output.write(text)
    elif OUTPUT.read_bytes() != text:
        raise SystemExit("buffered replay differs")
