"""Record of where the two Ascella associator-predecessor jobs differ, and of the dark-count model of that difference.

Claim. docs/evidence/ascella-associator-predecessor/job-difference.md: jobs 00 and 01 ran the same 32 settings, and
their counts differ. This record splits the difference into clicks on the unrouted modes 4 to 11 and the distribution
over the routed modes 0 to 3, compares each part with the scatter among repeats of one setting inside a job, fits the
unrouted clicks by the dark rates that the provider reported at plan time, reads those clicks iteration by iteration,
and replays the tests on other jobs that dark-count-predictions.md (D1 to D5) and burst-predictions.md (B1 to B3) state.

Arithmetic. Integer counts from the retained results; Poisson and multinomial likelihoods in double precision, their
minima by bisection and golden section with fixed iteration counts, rounded to six significant digits. No random draw
enters, and nothing is submitted or fetched.

    "$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --out PATH
    "$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --check PATH
    "$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --self-test
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
import math
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import ascella_associator_predecessor as predecessor  # noqa: E402

RESULTS = ROOT / "results" / "quandela"
PREDECESSOR = tuple(f"cases/ascella_associator_predecessor/job-0{i}" for i in (0, 1))
ONE_PHOTON = (
    "runs/2026-10-25T184636Z-qpu_ascella-ascella_signed_coherence-job-02",
    "runs/2026-10-26T035018Z-qpu_ascella-ascella_signed_coherence-job-03",
    "runs/2026-11-06T183602Z-qpu_ascella-ascella_signed_coherence-job-08",
    "runs/2026-11-07T042228Z-qpu_ascella-ascella_signed_coherence-job-09",
)
TWO_PHOTON = (
    "runs/2026-10-31T050944Z-qpu_ascella-ascella_cz_tomography-job-00",
    "runs/2026-10-31T050944Z-qpu_ascella-ascella_cz_tomography-job-01",
    "runs/2026-11-09T174125Z-qpu_ascella-ascella_cz_tomography_reference-job-00",
    "runs/2026-11-09T175201Z-qpu_ascella-ascella_cz_tomography_reference-job-01",
)
FIXED_TRANSMITTANCE = 0.0522
"""The value dark-count-predictions.md fixes for signed-coherence jobs 02 and 03, which record none."""
STEP = 10
"""The iteration of the repeat from which its target settings click more on modes 8 to 10, read from the counts."""
SENTINELS = tuple(range(4, 12))
DARK_MODES = (8, 9, 10)
PAIRS = tuple(itertools.combinations(range(4), 2))
FITTED_WINDOW_NS = 2.4
WINDOW_BOUND_NS = 200.0
CLOCK_HZ = 13.33e6


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sig(value: float) -> float:
    return float(f"{value:.6g}")


class Job:
    """The counts of one retained job by iteration, with the rates the provider reported at plan time."""

    def __init__(self, path: str) -> None:
        folder = RESULTS / path
        self.files = {name: (folder / name).read_bytes() for name in ("results.json", "submission.json")}
        self.path = path
        self.iterations = [
            {tuple(int(x) for x in state.strip("|>").split(",")): int(n) for state, n in entry["counts"].items()}
            for entry in json.loads(self.files["results.json"])["iterations"]
        ]
        fields = [entry["result_fields"] for entry in json.loads(self.files["results.json"])["iterations"]]
        self.shots = np.array([float(row.get("nb_shots_used", "nan")) for row in fields])
        self.perfs = json.loads(self.files["submission.json"])["perfs_at_plan"]
        self.dark = [float(x) for x in self.perfs["Dark counts (detection/s)"]]
        percent = self.perfs.get("Transmittance (%)")
        self.transmittance = FIXED_TRANSMITTANCE if percent is None else float(percent) / 100

    def samples(self) -> int:
        return sum(sum(counts.values()) for counts in self.iterations)

    def clicks(self, mode: int) -> int:
        """The samples with at least one click in the mode."""
        return sum(n for counts in self.iterations for state, n in counts.items() if state[mode])

    def two_clicks_only(self) -> Job:
        """The same job with the samples of exactly two clicks, the filter of the fit that preceded D1 to D5."""
        other = copy.copy(self)
        other.iterations = [{s: n for s, n in counts.items() if sum(s) == 2} for counts in self.iterations]
        return other

    def exposure(self, mode: int, photons: int) -> float:
        """photons x d / T: the dark rate over the ratio of coincidences to single detections, to leading order in T."""
        return photons * self.dark[mode] / self.transmittance


# ---------------------------------------------------------------------------------------------------------------
# Likelihoods


def pearson(table: Sequence[Sequence[int]]) -> tuple[float, int]:
    """Homogeneity chi-square of the rows; columns with an expected count below 5 are pooled into one."""
    counts = np.array(table, dtype=float)
    share = counts.sum(axis=1) / counts.sum()
    low = (counts.sum(axis=0) * share.min()) < 5
    if low.any():
        counts = np.column_stack([counts[:, ~low], counts[:, low].sum(axis=1)])
        counts = counts[:, counts.sum(axis=0) * share.min() >= 1]
    expected = np.outer(counts.sum(axis=1), counts.sum(axis=0)) / counts.sum()
    return float(((counts - expected) ** 2 / expected).sum()), (counts.shape[0] - 1) * (counts.shape[1] - 1)


def golden(function: Callable[[float], float], low: float, high: float) -> float:
    """The minimizer of a unimodal function, by 60 golden-section steps, which narrow the interval by 3e-13."""
    ratio = (math.sqrt(5) - 1) / 2
    a, b = low, high
    x, y = b - ratio * (b - a), a + ratio * (b - a)
    fx, fy = function(x), function(y)
    for _ in range(60):
        if fx <= fy:
            b, y, fy = y, x, fx
            x = b - ratio * (b - a)
            fx = function(x)
        else:
            a, x, fx = x, y, fy
            y = a + ratio * (b - a)
            fy = function(y)
    return (a + b) / 2


def leakage(counts: Sequence[int], samples: Sequence[int], offsets: Sequence[float]) -> float:
    """The A >= 0 that maximizes the Poisson likelihood of rates A + offset: a root of a monotone derivative."""

    def slope(a: float) -> float:
        return sum(n - (c / (a + o) if c else 0.0) for c, n, o in zip(counts, samples, offsets, strict=True))

    if min(offsets) > 0 and slope(0.0) >= 0:
        return 0.0
    low, high = 0.0, 1.0
    for _ in range(55):
        middle = (low + high) / 2
        low, high = (low, middle) if slope(middle) > 0 else (middle, high)
    return high


def deviance(jobs: Sequence[Job], clicks: dict[int, list[int]], photons: int, window: float) -> float:
    """Poisson deviance of the clicks by mode under A_j + window x photons x d_j / T, every A_j at its maximum."""
    total = 0.0
    samples = [job.samples() for job in jobs]
    for mode, counts in clicks.items():
        offsets = [window * job.exposure(mode, photons) for job in jobs]
        a = leakage(counts, samples, offsets)
        for c, n, o in zip(counts, samples, offsets, strict=True):
            mean = n * (a + o)
            total += 2 * ((c * math.log(c / mean) if c else 0.0) - c + mean)
    return total


def window_fit(jobs: Sequence[Job], photons: int) -> dict[str, Any]:
    """One window for the eight unrouted modes. The minimization takes at most 44 ms on the build
    host and stays serial."""
    clicks = {mode: [job.clicks(mode) for job in jobs] for mode in SENTINELS}
    window = golden(lambda t: deviance(jobs, clicks, photons, t * 1e-9), 0.0, WINDOW_BOUND_NS)
    freedom = len(SENTINELS) * (len(jobs) - 1)
    return {
        "window_ns": sig(window),
        "deviance": sig(deviance(jobs, clicks, photons, window * 1e-9)),
        "freedom": freedom - 1,
        "deviance_without_dark_counts": sig(deviance(jobs, clicks, photons, 0.0)),
        "freedom_without_dark_counts": freedom,
    }


def window_by_mode(high: Sequence[Job], low: Sequence[Job], photons: int) -> dict[str, float]:
    """The difference of the pooled click fractions over the difference of the pooled exposures, in ns."""

    def pooled(jobs: Sequence[Job], mode: int) -> tuple[float, float]:
        samples = sum(job.samples() for job in jobs)
        exposure = sum(job.samples() * job.exposure(mode, photons) for job in jobs) / samples
        return sum(job.clicks(mode) for job in jobs) / samples, exposure

    values = {}
    for mode in DARK_MODES:
        (f_high, x_high), (f_low, x_low) = pooled(high, mode), pooled(low, mode)
        values[str(mode)] = sig((f_high - f_low) / (x_high - x_low) * 1e9)
    return values


# ---------------------------------------------------------------------------------------------------------------
# The two predecessor jobs


def focal(counts: dict[tuple[int, ...], int]) -> list[int]:
    """The six coincidences of two different routed modes with nothing elsewhere."""
    return [counts.get(tuple(int(m in pair) for m in range(12)), 0) for pair in PAIRS]


def sentinel(counts: dict[tuple[int, ...], int]) -> int:
    return sum(n for state, n in counts.items() if any(state[4:]))


def split(jobs: Sequence[Job], roles: Sequence[str]) -> dict[str, Any]:
    """Per setting, job against job: clicks outside the routed modes against the rest, then the routed distribution."""
    sums: dict[str, list[float]] = {key: [0.0, 0] for key in ("sentinel", "target focal", "predecessor focal")}
    for index, role in enumerate(roles):
        rows = [job.iterations[index] for job in jobs]
        outside = [sentinel(row) for row in rows]
        for key, table in (
            ("sentinel", [[s, sum(row.values()) - s] for s, row in zip(outside, rows, strict=True)]),
            (f"{role} focal", [focal(row) for row in rows]),
        ):
            value, freedom = pearson(table)
            sums[key][0] += value
            sums[key][1] += freedom
    return {key: {"chi2": sig(value), "freedom": freedom} for key, (value, freedom) in sums.items()}


def repeats(job: Job, kinds: Sequence[str]) -> dict[str, Any]:
    """The same two statistics among the four runs of each target setting inside one job, whose predecessors differ."""
    focal_sum, sentinel_sum = [0.0, 0], [0.0, 0]
    for kind in sorted(set(kinds) - {"predecessor"}):
        rows = [job.iterations[i] for i, name in enumerate(kinds) if name == kind]
        require(len(rows) == 4, "each target setting is repeated four times")
        outside = [sentinel(row) for row in rows]
        for target, table in (
            (focal_sum, [focal(row) for row in rows]),
            (sentinel_sum, [[s, sum(row.values()) - s] for s, row in zip(outside, rows, strict=True)]),
        ):
            value, freedom = pearson(table)
            target[0] += value
            target[1] += freedom
    return {
        name: {"chi2": sig(value), "freedom": freedom}
        for name, (value, freedom) in (("focal", focal_sum), ("sentinel", sentinel_sum))
    }


def exact_repeats(job: Job, settings: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The routed distribution among runs that share the setting and the predecessor: the two target runs after a cold
    predecessor for each block and route, and the runs of each predecessor circuit."""
    record = {}
    for role, fields in (("target", ("block", "route")), ("predecessor", ("pred",))):
        value, freedom = 0.0, 0
        for key in sorted({tuple(s[f] for f in fields) for s in settings}):
            rows = [
                focal(job.iterations[i])
                for i, s in enumerate(settings)
                if s["role"] == role
                and tuple(s[f] for f in fields) == key
                and (role == "predecessor" or s["pred"] == "cold")
            ]
            chi2, df = pearson(rows)
            value, freedom = value + chi2, freedom + df
        record[role] = {"chi2": sig(value), "freedom": freedom}
    return record


def series(job: Job, modes: Sequence[int]) -> tuple[np.ndarray, np.ndarray]:
    """The samples with a click on one of the modes, and all samples, by iteration."""
    clicks = [sum(n for state, n in row.items() if any(state[m] for m in modes)) for row in job.iterations]
    return np.array(clicks, dtype=float), np.array([sum(row.values()) for row in job.iterations], dtype=float)


def intermittence(clicks: np.ndarray, samples: np.ndarray) -> dict[str, Any]:
    """The dispersion and persistence of burst-predictions.md."""
    expected = samples * clicks.sum() / samples.sum()
    residual = (clicks - expected) / np.sqrt(expected)
    return {
        "dispersion": sig(float((residual**2).sum()) / (len(clicks) - 1)),
        "persistence": sig(float((residual[1:] * residual[:-1]).sum() / (residual**2).sum())),
    }


def cold_predecessors(job: Job, settings: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The eight runs of one circuit, the cold predecessor: clicks on modes 8 to 10 and, as control, 4 to 7."""
    chosen = [i for i, s in enumerate(settings) if s["role"] == "predecessor" and s["pred"] == "cold"]
    require(len({json.dumps(settings[i]["circuit_params"], sort_keys=True) for i in chosen}) == 1, "one circuit")
    record: dict[str, Any] = {"iterations": chosen}
    for name, modes in (("modes 8 to 10", DARK_MODES), ("modes 4 to 7", (4, 5, 6, 7))):
        clicks, samples = (x[chosen] for x in series(job, modes))
        dispersion = intermittence(clicks, samples)["dispersion"]
        record[name] = {"clicks": [int(c) for c in clicks], "dispersion": dispersion}
    return record


def role_ratio(job: Job, settings: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The clicks on modes 8 to 10 per million shots in target and predecessor iterations, before STEP and from
    it on, with the ratio of the roles and its counting error. A rate that is constant in a part gives the ratio 1."""
    clicks, _samples = series(job, DARK_MODES)
    target = np.array([s["role"] == "target" for s in settings])
    late = np.arange(len(settings)) >= STEP
    parts: dict[str, Any] = {}
    for name, part in (("before", ~late), ("after", late)):
        counts = [float(clicks[part & mask].sum()) for mask in (target, ~target)]
        high, low = (c / float(job.shots[part & m].sum()) * 1e6 for c, m in zip(counts, (target, ~target), strict=True))
        error = high / low * math.sqrt(sum(1 / c for c in counts))
        parts[name] = {"target": sig(high), "predecessor": sig(low), "ratio": sig(high / low), "error": sig(error)}
    return parts


def swapped_roles(job: Job, start: int) -> dict[str, Any]:
    """The exact two-sided p of the difference of the roles in clicks on modes 8 to 10 per shot, when each predecessor
    and the target after it may trade places. It allows a rate that changes between pairs in any way, and inside a pair
    without regard to the role."""
    clicks, _samples = series(job, DARK_MODES)
    rate = clicks / job.shots
    difference = rate[start + 1 :: 2] - rate[start::2]
    sums = np.zeros(1)
    for value in difference:
        sums = np.concatenate([sums + value, sums - value])
    p = float((np.abs(sums) >= abs(float(difference.sum())) * (1 - 1e-9)).mean())
    return {"pairs": len(difference), "target_higher": int((difference > 0).sum()), "p": sig(p)}


def targets_by_predecessor(job: Job, settings: Sequence[dict[str, Any]]) -> dict[str, float]:
    """The clicks on modes 8 to 10 per 10,000 samples of the target iterations after each kind of predecessor."""
    clicks, samples = series(job, DARK_MODES)
    values = {}
    for kind in ("cold", "hot", "wrapped"):
        chosen = [i for i, s in enumerate(settings) if s["role"] == "target" and s["pred"] == kind]
        values[kind] = sig(float(clicks[chosen].sum() / samples[chosen].sum()) * 1e4)
    return values


def target_level(job: Job, settings: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Poisson deviances of the target clicks on modes 8 to 10 under a constant rate, an exponential trend and one step.
    The step is read at every cut that leaves two target iterations on each side."""
    clicks, samples = series(job, DARK_MODES)
    index = np.array([i for i, s in enumerate(settings) if s["role"] == "target"])
    c, n = clicks[index], samples[index]

    def fitted(weight: np.ndarray) -> float:
        mean = weight * c.sum() / weight.sum()
        return 2 * float((c * np.log(c / mean)).sum())

    def stepped(cut: int) -> float:
        late = index >= cut
        rate = np.where(late, c[late].sum() / n[late].sum(), c[~late].sum() / n[~late].sum())
        return 2 * float((c * np.log(c / (n * rate))).sum())

    cuts = {int(cut): stepped(int(cut)) for cut in index[2:-1]}
    best = min(cuts, key=lambda cut: cuts[cut])
    slope = golden(lambda b: fitted(n * np.exp(b * index)), -0.5, 0.5)
    return {
        "constant": {"deviance": sig(fitted(n)), "freedom": len(index) - 1},
        "trend": {"deviance": sig(fitted(n * np.exp(slope * index))), "freedom": len(index) - 2, "slope": sig(slope)},
        "step": {"deviance": sig(cuts[best]), "first_late_target_iteration": best, "freedom": len(index) - 2},
    }


def setting_correlation(jobs: Sequence[Job]) -> dict[str, float]:
    """Spearman correlation of the click fractions on modes 8 to 10 between two jobs of the same settings, matched by
    setting name."""
    tables = []
    for job in jobs:
        names = [s["name"] for s in json.loads((RESULTS / job.path / "cases.json").read_bytes())["settings"]]
        clicks, samples = series(job, DARK_MODES)
        tables.append(dict(zip(names, clicks / samples, strict=True)))
    require(set(tables[0]) == set(tables[1]) and len(tables[0]) == 64, "both jobs run the same 64 settings")
    order = sorted(tables[0])
    require([list(t) for t in tables][0] != [list(t) for t in tables][1], "the two jobs order them differently")
    rho = spearmanr([tables[0][k] for k in order], [tables[1][k] for k in order]).statistic
    return {"settings": len(order), "spearman": sig(float(rho))}


Law = tuple[np.ndarray, np.ndarray, np.ndarray]


def laws(job: Job, settings: Sequence[dict[str, Any]]) -> list[Law]:
    """Per target setting: the two-click law of indistinguishable and of distinguishable photons, and the counts."""
    rows = []
    for index, setting in enumerate(settings):
        if setting["role"] == "target":
            block = np.array(setting["operator"]["real"], dtype=float)[:4, :4]
            pure, mixed = (predecessor.two_click_law(block, v) for v in (1.0, 0.0))
            keys = ["".join(map(str, pair)) for pair in PAIRS]
            rows.append(
                (
                    np.array([pure[k] for k in keys]),
                    np.array([mixed[k] for k in keys]),
                    np.array(focal(job.iterations[index]), dtype=float),
                )
            )
    return rows


def negative_log_likelihood(visibility: float, rows: Sequence[Law]) -> float:
    total = 0.0
    for pure, mixed, counts in rows:
        law = visibility * pure + (1 - visibility) * mixed
        total -= float((counts * np.log(law / law.sum())).sum())
    return total


def visibility(rows: Sequence[Law]) -> tuple[float, float]:
    """The maximum-likelihood visibility with the standard error of its curvature."""
    value = golden(lambda v: negative_log_likelihood(v, rows), 0.5, 0.999)
    step = 1e-3
    curvature = (
        negative_log_likelihood(value + step, rows)
        - 2 * negative_log_likelihood(value, rows)
        + negative_log_likelihood(value - step, rows)
    ) / step**2
    return value, curvature**-0.5


def setting_visibility(job: Job, settings: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The visibility of each target setting, its four runs together, and the homogeneity chi-square of the values."""
    table = laws(job, settings)
    names = [f"{s['block']} {s['route']}" for s in settings if s["role"] == "target"]
    fits = {}
    for name in sorted(set(names)):
        fits[name] = visibility([row for row, other in zip(table, names, strict=True) if other == name])
    weights = [error**-2 for _v, error in fits.values()]
    mean = sum(w * v for w, (v, _e) in zip(weights, fits.values(), strict=True)) / sum(weights)
    chi2 = sum(w * (v - mean) ** 2 for w, (v, _e) in zip(weights, fits.values(), strict=True))
    values = {name: {"visibility": sig(v), "error": sig(e)} for name, (v, e) in fits.items()}
    return {"settings": values, "chi2": sig(chi2), "freedom": len(fits) - 1}


def shift_ratio(shift: float, slope: np.ndarray, first: np.ndarray, second: np.ndarray) -> float:
    """The likelihood ratio, summed over the rows, of counts whose first law is free in each row and whose second law is
    the first plus shift times the slope. The free law solves l = (first + second l / (l + shift slope)) / N."""
    law = (first + second) / (first + second).sum(axis=1, keepdims=True)
    for _ in range(400):
        update = first + second * law / np.clip(law + shift * slope, 1e-12, None)
        update = update / update.sum(axis=1, keepdims=True)
        change = float(np.abs(update - law).max())
        law = update
        if change < 1e-15:
            break
    other = np.clip(law + shift * slope, 1e-12, None)
    total = 0.0
    for counts, model in ((first, law), (second, other / other.sum(axis=1, keepdims=True))):
        share = counts / counts.sum(axis=1, keepdims=True)
        total += 2 * float((counts * np.log(np.where(counts > 0, share, model) / model)).sum())
    return total


def pooled_settings(jobs: Sequence[Job], settings: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The routed distribution of each target setting, its four runs added in each job, job against job: the likelihood
    ratio against one distribution for both jobs, and against distributions that differ by one visibility shift common
    to the four settings or by one for each. The distribution of the first job is free throughout. The same ratio, run
    by run, measures the scatter: the 16 target iterations job against job with one shift, and the four runs of each
    setting inside a job. All of it takes 69 to 89 ms on the build host, so the minimizations stay serial."""
    names = [f"{s['block']} {s['route']}" for s in settings if s["role"] == "target"]
    kinds = sorted(set(names))
    tables = [laws(job, settings) for job in jobs]
    middle = visibility([row for table in tables for row in table])[0]
    slopes = []
    for pure, mixed, _counts in tables[0]:
        high, low = (v * pure + (1 - v) * mixed for v in (middle + 1e-4, middle - 1e-4))
        slopes.append((high / high.sum() - low / low.sum()) / 2e-4)
    runs = [np.array([counts for _p, _m, counts in table]) for table in tables]
    chosen = [[i for i, name in enumerate(names) if name == kind] for kind in kinds]
    slope = np.array([slopes[index[0]] for index in chosen])
    first, second = (np.array([table[index].sum(axis=0) for index in chosen]) for table in runs)
    require(bool((first + second > 0).all()), "every routed pair has counts")
    best = golden(lambda x: shift_ratio(x, slope, first, second), -0.05, 0.05)
    own = [
        golden(lambda x, k=k: shift_ratio(x, slope[k : k + 1], first[k : k + 1], second[k : k + 1]), -0.05, 0.05)  # type: ignore[misc]
        for k in range(len(kinds))
    ]
    separate = sum(shift_ratio(x, slope[k : k + 1], first[k : k + 1], second[k : k + 1]) for k, x in enumerate(own))
    freedom = len(kinds) * (len(PAIRS) - 1)
    inside = 0.0
    for table in runs:
        for index in chosen:
            pooled = table[index].sum(axis=0)
            share = table[index] / table[index].sum(axis=1, keepdims=True) / (pooled / pooled.sum())
            inside += 2 * float((table[index] * np.log(np.where(table[index] > 0, share, 1.0))).sum())
    between = shift_ratio(best, np.array(slopes), *runs)
    return {
        "one_distribution": {
            "likelihood_ratio": sig(shift_ratio(0.0, slope, first, second)),
            "freedom": freedom,
        },
        "with_a_common_shift": {
            "likelihood_ratio": sig(shift_ratio(best, slope, first, second)),
            "freedom": freedom - 1,
            "shift": sig(best),
        },
        "with_a_shift_for_each_setting": {
            "likelihood_ratio": sig(separate),
            "freedom": freedom - len(kinds),
            "shifts": {name: sig(x) for name, x in zip(kinds, own, strict=True)},
        },
        "scatter_of_single_runs": {
            "between_jobs_with_the_common_shift": {
                "likelihood_ratio": sig(between),
                "freedom": len(names) * (len(PAIRS) - 1) - 1,
            },
            "inside_a_job": {
                "likelihood_ratio": sig(inside),
                "freedom": len(jobs) * (len(names) - len(kinds)) * (len(PAIRS) - 1),
            },
        },
    }


def visibility_record(jobs: Sequence[Job], settings: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The visibility of each job, its scatter over the 16 target iterations, and the shift between the jobs. The fits
    take 50 to 58 ms on the build host and stay serial."""
    tables = [laws(job, settings) for job in jobs]
    rows, values, errors = [], [], []
    for table in tables:
        value, error = visibility(table)
        single = [visibility([row]) for row in table]
        scatter = sum(((v - value) / e) ** 2 for v, e in single)
        inflated = error * math.sqrt(max(1.0, scatter / (len(single) - 1)))
        rows.append({"visibility": sig(value), "scatter_chi2": sig(scatter), "freedom": len(single) - 1})
        values.append(value)
        errors.append(inflated)
    separate = sum(negative_log_likelihood(v, table) for v, table in zip(values, tables, strict=True))
    joint = [row for table in tables for row in table]
    common = negative_log_likelihood(visibility(joint)[0], joint)
    return {
        "jobs": rows,
        "shift": sig(values[1] - values[0]),
        "shift_error_with_scatter": sig(math.hypot(*errors)),
        "likelihood_ratio_of_the_shift": sig(2 * (common - separate)),
    }


def build_result() -> dict[str, Any]:
    first, repeat = (Job(path) for path in PREDECESSOR)
    manifest = [json.loads((RESULTS / path / "cases.json").read_bytes())["settings"] for path in PREDECESSOR]
    kinds = [
        [s["role"] if s["role"] == "predecessor" else f"{s['block']} {s['route']}" for s in settings]
        for settings in manifest
    ]
    require(kinds[0] == kinds[1] and len(kinds[0]) == 32, "both jobs run one schedule of 32 settings")
    roles = [s["role"] for s in manifest[0]]
    one, two = [Job(path) for path in ONE_PHOTON], [Job(path) for path in TWO_PHOTON]
    jobs = (first, repeat, *one, *two)
    filtered = [job.two_clicks_only() for job in two]
    return {
        "dark_count_model": {
            "predecessor_jobs_fitted": window_fit((first, repeat), 2),
            "one_photon_held_out": {
                "fit": window_fit(one, 1),
                "window_ns_by_mode": window_by_mode(one[:2], one[2:], 1),
            },
            "two_photon_held_out": {
                "window_ns_by_mode": window_by_mode(two[:2], two[2:], 2),
                "window_ns_by_mode_two_clicks_only": window_by_mode(filtered[:2], filtered[2:], 2),
            },
        },
        "difference": split((first, repeat), roles),
        "inputs": {
            f"{job.path}/{name}": hashlib.sha256(data).hexdigest() for job in jobs for name, data in job.files.items()
        },
        "jobs": {
            job.path: {
                "samples": job.samples(),
                "sentinel_clicks": [job.clicks(mode) for mode in SENTINELS],
                "reported_dark_rates": job.dark[4:],
                "transmittance": sig(job.transmittance),
            }
            for job in jobs
        },
        "exact_repeats_inside_a_job": {job.path: exact_repeats(job, manifest[0]) for job in (first, repeat)},
        "intermittence": {
            "clicks_modes_8_to_10": {
                job.path: {"by_iteration": [int(c) for c in series(job, DARK_MODES)[0]]}
                | intermittence(*series(job, DARK_MODES))
                | {"dispersion_by_mode": {str(m): intermittence(*series(job, (m,)))["dispersion"] for m in DARK_MODES}}
                for job in jobs
            },
            "cold_predecessors": {job.path: cold_predecessors(job, manifest[0]) for job in (first, repeat)},
            "same_settings_two_jobs": setting_correlation(one[:2]),
            "target_level_in_the_repeat": target_level(repeat, manifest[0]),
            "targets_by_predecessor": {job.path: targets_by_predecessor(job, manifest[0]) for job in (first, repeat)},
            "clicks_per_million_shots": {job.path: role_ratio(job, manifest[0]) for job in (first, repeat)},
            "swapped_roles": {
                job.path: {"from_the_step": swapped_roles(job, STEP), "whole_job": swapped_roles(job, 0)}
                for job in (first, repeat)
            },
        },
        "repeats_inside_a_job": {job.path: repeats(job, kinds[0]) for job in (first, repeat)},
        "target_settings_pooled": pooled_settings((first, repeat), manifest[0]),
        "visibility": visibility_record((first, repeat), manifest[0])
        | {"by_setting": {job.path: setting_visibility(job, manifest[0]) for job in (first, repeat)}},
    }


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    """D1 to D5 of dark-count-predictions.md and B1 to B3 of burst-predictions.md."""
    bursts = result["intermittence"]["clicks_modes_8_to_10"]
    october = [bursts[path] for path in (*ONE_PHOTON[:2], *TWO_PHOTON[:2])]
    november = [bursts[path] for path in (*ONE_PHOTON[2:], *TWO_PHOTON[2:])]
    model = result["dark_count_model"]
    fit = model["one_photon_held_out"]["fit"]
    one = model["one_photon_held_out"]["window_ns_by_mode"].values()
    two = list(model["two_photon_held_out"]["window_ns_by_mode"].values())
    mean = sum(two) / len(two)
    return {
        "B1": all(row["dispersion"] >= 2 for row in october),
        "B2": all(row["dispersion"] < 1.5 for row in november),
        "B3": all(row["persistence"] >= 0.2 for row in october),
        "D1": 1.6 <= fit["window_ns"] <= 3.2,
        "D2": fit["deviance_without_dark_counts"] - fit["deviance"] >= 100,
        "D3": all(abs(w / FITTED_WINDOW_NS - 1) <= 0.3 for w in one),
        "D4": all(0.6 <= w <= 3.6 for w in two),
        "D5": all(abs(w / mean - 1) <= 0.25 for w in two),
    }


VERDICTS = {"B1": True, "B2": False, "B3": False, "D1": False, "D2": True, "D3": False, "D4": False, "D5": True}


def validate(result: dict[str, Any]) -> None:
    require(result["verdicts"] == VERDICTS == verdicts(result), "B1, D2 and D5 hold; the others fail")
    fitted = result["dark_count_model"]["predecessor_jobs_fitted"]
    require(2.3 < fitted["window_ns"] < 2.5 and fitted["deviance"] < 14.1, "one window fits the eight unrouted modes")
    require(fitted["deviance_without_dark_counts"] > 150, "without dark counts the unrouted modes do not fit")
    difference = result["difference"]
    require(difference["sentinel"]["freedom"] == 32 and difference["sentinel"]["chi2"] > 300, "the unrouted part")
    quiet = difference["predecessor focal"]
    require(quiet["chi2"] < 1.5 * quiet["freedom"], "the predecessor settings agree on the routed modes")
    shift = result["visibility"]
    target = difference["target focal"]
    require(target["freedom"] == 80 and 160 < target["chi2"] < 190, "the target runs differ between the jobs")
    scatter = result["target_settings_pooled"]["scatter_of_single_runs"]
    outer, inner = scatter["between_jobs_with_the_common_shift"], scatter["inside_a_job"]
    require((outer["freedom"], inner["freedom"]) == (79, 120), "degrees of freedom of the scatter of single runs")
    between, inside = (row["likelihood_ratio"] / row["freedom"] for row in (outer, inner))
    require(inside > 1.5, "the runs of one setting scatter by more than counting noise inside a job")
    require(abs(between / inside - 1) < 0.15, "after the common shift the jobs differ as much as runs inside a job")
    exact = [row["target"] for row in result["exact_repeats_inside_a_job"].values()]
    same = sum(row["chi2"] for row in exact) / sum(row["freedom"] for row in exact)
    require(same > 1.5, "the scatter stays when the predecessor is the same")
    bursts = result["intermittence"]
    cold = bursts["cold_predecessors"][PREDECESSOR[0]]
    unsteady, steady = (cold[name]["dispersion"] for name in ("modes 8 to 10", "modes 4 to 7"))
    require(unsteady > 10 and steady < 3, "one circuit, two states of modes 8 to 10")
    require(abs(bursts["same_settings_two_jobs"]["spearman"]) < 0.4, "the swings do not follow the setting")
    shots = bursts["clicks_per_million_shots"]
    even = [shots[PREDECESSOR[0]]["before"], shots[PREDECESSOR[0]]["after"], shots[PREDECESSOR[1]]["before"]]
    require(all(abs(row["ratio"] - 1) < 2 * row["error"] for row in even), "one rate per shot for both roles")
    kinds = [bursts["targets_by_predecessor"][path] for path in PREDECESSOR]
    require(kinds[0]["hot"] > 1.5 * max(kinds[0]["cold"], kinds[0]["wrapped"]), "job 00: more clicks after hot ones")
    require(max(kinds[1].values()) < 1.1 * min(kinds[1].values()), "job 01: the three kinds agree within 10 %")
    late = shots[PREDECESSOR[1]]["after"]
    require(late["ratio"] - 1 > 4 * late["error"], "late in the repeat the target settings click more per shot")
    swapped = {path: bursts["swapped_roles"][path] for path in PREDECESSOR}
    require(all(row["p"] > 0.5 for row in swapped[PREDECESSOR[0]].values()), "job 00: the roles may trade places")
    trade = swapped[PREDECESSOR[1]]
    require(trade["from_the_step"]["p"] < 0.005, "job 01 from the step on: the roles may not trade places")
    require(0.01 < trade["whole_job"]["p"] < 0.05, "job 01 as a whole: weaker evidence")
    level = bursts["target_level_in_the_repeat"]
    step, trend = level["step"], level["trend"]
    require(step["deviance"] < 24 and trend["deviance"] > 36, "one step fits the target clicks and a trend does not")
    require(step["first_late_target_iteration"] == STEP + 1, "the best cut lies between target iterations 9 and 11")
    held = result["dark_count_model"]["two_photon_held_out"]["window_ns_by_mode_two_clicks_only"]
    require(all(0.6 <= w <= 3.6 for w in held.values()), "D4 holds on samples of exactly two clicks")
    chi2 = [row["chi2"] for row in shift["by_setting"].values()]
    require(
        min(chi2) > 11.3, "in neither job does one visibility fit the four settings, at 1 % on 3 degrees of freedom"
    )
    pooled = result["target_settings_pooled"]
    one_law, shifted = pooled["one_distribution"], pooled["with_a_common_shift"]
    require(one_law["likelihood_ratio"] > 3 * one_law["freedom"], "the target settings differ between the jobs")
    gain = one_law["likelihood_ratio"] - shifted["likelihood_ratio"]
    require(abs(shift["likelihood_ratio_of_the_shift"] - gain) < 1, "two routes to the likelihood ratio of the shift")
    require(shifted["likelihood_ratio"] < 1.5 * shifted["freedom"], "one shift takes up most of the difference")
    own = pooled["with_a_shift_for_each_setting"]
    require([row["freedom"] for row in (one_law, shifted, own)] == [20, 19, 16], "degrees of freedom of the three fits")
    require(abs(shifted["shift"] - shift["shift"]) < 1e-3, "the pooled fit and the ideal law give one mean shift")
    require(
        shifted["likelihood_ratio"] - own["likelihood_ratio"] > 7.8, "the settings shift by different amounts, at 5 %"
    )
    by_route = [[x for name, x in own["shifts"].items() if name.endswith(f" {route}")] for route in ("LaLb", "Lab")]
    require(
        max(by_route[0]) < -0.008 and -0.008 < min(by_route[1]) and max(by_route[1]) < 0, "the route LaLb shifts more"
    )
    for path in TWO_PHOTON[2:]:
        by_mode = bursts["clicks_modes_8_to_10"][path]["dispersion_by_mode"]
        require(
            by_mode["8"] > 5 and by_mode["9"] < 3 and by_mode["10"] < 3,
            "in the November CZ jobs mode 8 alone is dispersed",
        )
    require(shift["shift"] < 0 and abs(shift["shift"]) > 2 * shift["shift_error_with_scatter"], "the visibility falls")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def self_test() -> None:
    """Each control pairs a property of the true input with a mutant on which it fails."""
    require(pearson([[50, 50], [50, 50]]) == (0.0, 1), "equal rows have chi-square 0")
    require(pearson([[90, 10], [10, 90]])[0] > 100, "unequal rows are reported")
    require(pearson([[50, 50, 1], [50, 50, 2]])[1] <= 2, "a sparse column is pooled")
    require(abs(golden(lambda x: (x - 0.3) ** 2, 0.0, 1.0) - 0.3) < 1e-6, "golden section finds a minimum")
    require(abs(leakage([30, 60], [1000, 2000], [0.01, 0.01]) - 0.02) < 1e-9, "the leakage of two equal rates")
    require(leakage([1], [1000], [0.01]) == 0.0, "a leakage never falls below 0")
    first, repeat = (Job(path) for path in PREDECESSOR)
    fitted = window_fit((first, repeat), 2)
    swapped = Job(PREDECESSOR[0]), Job(PREDECESSOR[1])
    swapped[0].dark, swapped[1].dark = repeat.dark, first.dark
    require(window_fit(swapped, 2)["window_ns"] < 1e-3, "dark rates of the other job give no window")
    rolled = Job(PREDECESSOR[0]), Job(PREDECESSOR[1])
    for job in rolled:
        job.dark = job.dark[:4] + job.dark[7:] + job.dark[4:7]
    require(window_fit(rolled, 2)["deviance"] > 10 * fitted["deviance"], "dark rates of other modes do not fit")
    blocks = np.array(([5.0] * 5 + [45.0] * 5) * 4)
    stretch = intermittence(blocks, np.full(40, 1000.0))
    mixed = intermittence(np.array([5.0, 45.0] * 20), np.full(40, 1000.0))
    require(stretch["dispersion"] > 10 and stretch["persistence"] > 0.5, "stretches are dispersed and persistent")
    require(mixed["dispersion"] > 10 and mixed["persistence"] < -0.5, "an alternation is dispersed and not persistent")
    slope = np.array([[0.2, -0.1, -0.1]])
    law = np.array([[0.2, 0.3, 0.5]])
    moved = 5000 * (law + 0.1 * slope)
    require(shift_ratio(0.1, slope, 1000 * law, moved) < 1e-9, "counts at the shifted law have likelihood ratio 0")
    require(shift_ratio(0.0, slope, 1000 * law, moved) > 1, "without the shift they do not")
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
        return
    result = build_result()
    result["verdicts"] = verdicts(result)
    validate(result)
    text = serialize(result)
    if arguments.out is not None:
        arguments.out.write_text(text, encoding="utf-8")
        return
    require(arguments.check.read_text(encoding="utf-8") == text, "the recomputed record differs from the file")
    print("record reproduced")


if __name__ == "__main__":
    main()
