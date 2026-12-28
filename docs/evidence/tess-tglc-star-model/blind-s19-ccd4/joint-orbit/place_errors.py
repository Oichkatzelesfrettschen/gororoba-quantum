"""How large the errors of the images' own places are, read from the images, and what they do to the orbit's error.

    place_errors.py STAMPS

Every ZTF season, Pan-STARRS1 and SDSS has its own shift, and the ZTF seasons share a drift, each with a Gaussian
prior of one width. The width is scanned and weighed by the probability of the images under it (Laplace's approximation
about the best fit), so that the data choose it. Written after review, exploratory.
"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revised_fit as r  # noqa: E402

j = r.j
WIDTHS = (0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50)


def design(held, width, seasons):
    """The images' moves with the orbit, then with each place error in units of its prior."""
    names = held["name"]
    if seasons:
        group = np.array([n[:8] if n.startswith("ztf") else n.split("-")[0] for n in names])
    else:
        group = np.array([n.split("-")[0] for n in names])
    ways = [r.phase(names, held["time"]), *((group == g).astype(float) for g in sorted(set(group)))]
    extra = np.zeros((len(names), 2, 2 * len(ways)))
    for k, way in enumerate(ways):
        for axis in (0, 1):
            extra[:, axis, 2 * k + axis] = width * way
    return np.concatenate([held["change"], extra], -1)


def one(task):
    path, width, seasons = task
    held = dict(np.load(path))
    survey = np.array([n.split("-")[0] for n in held["name"]])
    change = design(held, width, seasons)
    images = j.Images({**held, "change": change}, np.ones(len(change), bool))
    on = [survey == s for s in r.SURVEYS]
    size = change.shape[-1]

    def cost(q, strict=False):
        read = images.sums(q)
        if read is None:
            if strict:
                raise ValueError("the curvature reaches past an image's stamp")
            return j.REFUSED
        top, weight = read
        gain = sum(max(top[o].sum(), 0.0) ** 2 / max(weight[o].sum(), 1e-9) for o in on)
        return -gain / 2 + float((q[6:] ** 2).sum()) / 2

    def slope(q, h=1e-3, strict=False):
        return np.array([(cost(q + h * e, strict) - cost(q - h * e, strict)) / (2 * h) for e in np.eye(size)])

    q = j.minimize(cost, np.zeros(size), jac=slope, method="BFGS", options={"gtol": 1e-3, "maxiter": 200}).x
    h = 2e-2
    bend = np.array([(slope(q + h * e, strict=True) - slope(q - h * e, strict=True)) / (2 * h) for e in np.eye(size)])
    bend = (bend + bend.T) / 2
    cov = np.linalg.inv(bend)
    a = [np.array([j.numbers((q + s * h * e)[:6], held)[1][0] for e in np.eye(size)]) for s in (1, -1)]
    rise = (a[0] - a[1]) / (2 * h)
    value = float(j.numbers(q[:6], held)[1][0])
    evidence = -cost(q) - np.linalg.slogdet(bend)[1] / 2
    return width, seasons, value, math.sqrt(rise @ cov @ rise), evidence, float(np.linalg.eigvalsh(bend).min())


if __name__ == "__main__":
    tasks = [(sys.argv[1], w, s) for s in (False, True) for w in WIDTHS]
    rows = j.z.parallel.ordered_map(one, tasks, min_items=2)
    for seasons, name in ((False, "one shift for all ZTF seasons"), (True, "a shift for each ZTF season")):
        part = [v for v in rows if v[1] == seasons]
        odds = np.exp(np.array([v[4] for v in part]) - max(v[4] for v in part))
        print(f"{name}:")
        for (width, _, value, error, _, least), o in zip(part, odds, strict=True):
            print(f"  width {width:.2f} arcsec: a {value:.4f} +- {error:.4f} au, odds {o:.3f}, least bend {least:.2g}")
        share = odds / odds.sum()
        mean = sum(s * v[2] for s, v in zip(share, part, strict=True))
        wide = math.sqrt(sum(s * (v[3] ** 2 + (v[2] - mean) ** 2) for s, v in zip(share, part, strict=True)))
        print(f"  over all widths, each as likely beforehand: a {mean:.4f} +- {wide:.4f} au")
