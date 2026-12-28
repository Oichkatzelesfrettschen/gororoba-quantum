"""The all-image orbit with a flux for each survey and room for errors of the images' own places.

    revised_fit.py STAMPS OUT
    revised_fit.py STAMPS OUT WIDTH...    all images under other prior widths, arcsec, and nothing written

Revised after review and so exploratory: the registered fit is blind_s19_ccd4_joint_orbit.py. Six numbers of the orbit
are joined by eight place errors in arcsec, each with a Gaussian prior of PRIOR: a drift of the ZTF places across every
season (a stand-in for refraction, which follows the hour angle), and one shift each for ZTF, Pan-STARRS1 and SDSS.
"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_joint_orbit as j  # noqa: E402

PRIOR = 0.10
SURVEYS = ("ztf", "ps1", "sdss")
STEPS = 80000


def phase(names, time):
    """Time within each ZTF season on a scale of -1 to 1; zero for the other surveys."""
    out = np.zeros(len(names))
    season = np.array([n[:8] if n.startswith("ztf") else "" for n in names])
    for one in set(season) - {""}:
        on = season == one
        low, high = time[on].min(), time[on].max()
        out[on] = 2 * (time[on] - low) / (high - low) - 1
    return out


class Fit:
    def __init__(self, held, use, free):
        names = held["name"][use]
        group = np.array([n.split("-")[0] for n in names])
        change = held["change"][use]
        if free:
            drift = phase(held["name"], held["time"])[use]
            extra = np.zeros((len(names), 2, 8))
            for axis in (0, 1):
                extra[:, axis, axis] = PRIOR * drift
                for k, survey in enumerate(SURVEYS):
                    extra[:, axis, 2 + 2 * k + axis] = PRIOR * (group == survey)
            change = np.concatenate([change, extra], -1)
        self.images = j.Images({"change": change, "top": held["top"][use], "weight": held["weight"][use]}, use[use])
        self.on = [group == s for s in SURVEYS if (group == s).any()]
        self.size = change.shape[-1]

    def cost(self, q):
        read = self.images.sums(q)
        if read is None:
            return j.REFUSED
        top, weight = read
        gain = sum(max(top[on].sum(), 0.0) ** 2 / max(weight[on].sum(), 1e-9) for on in self.on)
        return -gain / 2 + float((q[6:] ** 2).sum()) / 2


def chain(fit, rng):
    found = j.minimize(fit.cost, np.zeros(fit.size), method="Powell", options={"maxiter": 200})
    here, value, kept = found.x.copy(), found.fun, []
    cov = np.eye(fit.size) * 0.05
    for step in range(STEPS):
        if step in (3000, 8000, 15000, 25000):
            cov = np.cov(np.array(kept[len(kept) // 2 :]).T) * 2.38**2 / fit.size + np.eye(fit.size) * 1e-8
        if step % 500 == 0:
            root = np.linalg.cholesky(cov)
        new = here + root @ rng.standard_normal(fit.size)
        cost = fit.cost(new)
        if math.log(rng.random()) < value - cost:
            here, value = new, cost
        kept.append(here.copy())
    return found, np.array(kept[30000:])


def one(task):
    global PRIOR
    path, number, name, PRIOR = task
    held = dict(np.load(path))
    names, time = held["name"], held["time"]
    group = np.array([n.split("-")[0] for n in names])
    band = np.array([n[-1] for n in names])
    ztf, when = group == "ztf", phase(names, time)
    if name == "Pan-STARRS1 errors times 1.4":
        for k in ("top", "weight"):
            held[k][group == "ps1"] /= 1.4**2
    use = {
        "without SDSS": group != "sdss",
        "without Pan-STARRS1": group != "ps1",
        "ZTF alone": ztf,
        "ZTF red alone": ztf & (band == "r"),
        "ZTF green alone": ztf & (band == "g"),
        "first half of each ZTF season, others whole": ~ztf | (when < 0),
        "second half of each ZTF season, others whole": ~ztf | (when >= 0),
    }.get(name, np.ones(len(names), bool))
    fit = Fit(held, use, name != "no place errors")
    found, walk = chain(fit, np.random.default_rng([j.SEED, number]))
    table = np.array([j.numbers(q[:6], held)[1] for q in walk[::40]])
    half = len(table) // 2
    drift = abs(table[:half, 0].mean() - table[half:, 0].mean()) / table[:, 0].std()
    text = f"{name}: {use.sum()} images, a {table[:, 0].mean():.4f} +- {table[:, 0].std():.4f} au, "
    text += f"e {table[:, 1].mean():.5f} +- {table[:, 1].std():.5f}, chain halves {drift:.2f} sigma apart"
    text += f", gain in S squared {2 * (fit.cost(np.zeros(fit.size)) - found.fun):.1f}"
    if name == "all images" and fit.size > 6:
        pairs = [
            f"{m:.2f} +- {s:.2f}" for m, s in zip(walk[:, 6:].mean(0) * PRIOR, walk[:, 6:].std(0) * PRIOR, strict=True)
        ]
        text += "\n  place errors east, north, arcsec: drift, ZTF, Pan-STARRS1, SDSS: " + ", ".join(pairs)
    states = np.array([j.numbers(q[:6], held)[0] for q in walk[::125]]) if name == "all images" else None
    return text, states


CASES = (
    "all images",
    "no place errors",
    "Pan-STARRS1 errors times 1.4",
    "without SDSS",
    "without Pan-STARRS1",
    "ZTF alone",
    "ZTF red alone",
    "ZTF green alone",
    "first half of each ZTF season, others whole",
    "second half of each ZTF season, others whole",
)


if __name__ == "__main__":
    wide = [float(v) for v in sys.argv[3:]]
    tasks = [(sys.argv[1], k, name, PRIOR) for k, name in enumerate(CASES)]
    if wide:
        tasks = [(sys.argv[1], 0, CASES[0], v) for v in wide]
    for task, (text, states) in zip(tasks, j.z.parallel.ordered_map(one, tasks, min_items=2), strict=True):
        print(f"width {task[-1]:.2f} arcsec, {text}" if wide else text)
        if states is not None and not wide:
            head = "x\ty\tz\tvx\tvy\tvz"
            np.savetxt(
                Path(sys.argv[2]) / "revised-orbits.tsv", states, fmt="%.12g", delimiter="\t", header=head, comments=""
            )
