"""Crossed placement and frame analysis of the retained Kingston echo job.

The raw shots provide the delta-method sampling covariance across placements.
REML fits placement variance separately by preparation form, then frame and
residual variance. Conditional fixed-effect intervals are descriptive.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

import kernel_echo_frames_placements as baseline
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import brentq, minimize
from scipy.stats import chi2, norm

from parallel import ordered_map

RUN = Path("results/live/2026-12-26T055754.280399Z")
family, rule = baseline.family, baseline.rule
COMPONENTS = ("placement_fixed", "placement_random", "frame", "additional_residual")


def read_shots(run: Path, group: dict[str, Any], labels: set[str], shots: int) -> dict[str, np.ndarray]:
    job = group["job_id"]
    if re.fullmatch("[a-z0-9]+", job) is None:
        raise ValueError("invalid retained job identity")
    root = run.resolve(strict=True) / "raw" / job
    if root.resolve(strict=True) != root:
        raise ValueError("raw acquisition path is redirected")
    index = json.loads((root / "acquisition-index.json").read_bytes())
    if index["job_id"] != job:
        raise ValueError("acquisition index belongs to a different job")
    names = {group["executed"][label]["pub"]: label for label in labels}
    if len(names) != len(labels):
        raise ValueError("a packed publication labels multiple compared circuits")
    selected = {}
    wires = family.selector_wires()
    for filename, digest in index["files"].items():
        if re.fullmatch(r"pub_[0-9]+\.json", filename) is None:
            continue
        path = root / filename
        if path.resolve(strict=True) != path:
            raise ValueError("raw publication path is redirected")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"raw digest mismatch: {filename}")
        pub = json.loads(raw)
        label = names.get(pub["pub_name"])
        if label is None:
            continue
        key = next(k for k in rule.KEYS if label.startswith("-".join(k) + "-"))
        wire = wires[key]
        registers = pub["registers"]
        expected = [f"g0_r{replica}_c" for replica in range(len(group["measured"][label]))]
        if set(registers) != set(expected) or label in selected:
            raise ValueError("packed placement registration is ambiguous")
        rows = []
        for name in expected:
            register = registers[name]
            words = register["bitstrings"]
            if register["num_shots"] != shots or len(words) != shots or register["num_bits"] <= wire:
                raise ValueError("packed register exposure mismatch")
            rows.append([int(word[-1 - wire] == "0") for word in words])
        selected[label] = np.asarray(rows, dtype=float)
    if set(selected) != labels:
        raise ValueError("retained raw publications do not cover the requested circuits")
    return selected


def observations(run: Path, head: dict[str, Any], group: dict[str, Any]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if reasons := rule.custody(head, group["executed"]):
        raise ValueError(f"invalid retained job: {reasons}")
    labels = {family.label(*key, echo, form) for key in rule.KEYS for echo in family.ECHOES for form in rule.FORMS}
    counts = rule.collected(group, {c.name for c in family.circuits()})
    retained_shares, shots = rule.shares(counts)
    shares = np.asarray(retained_shares)
    packed = read_shots(run, group, labels, int(shots))
    indices: list[tuple[int, int, int]] = []
    outcomes: list[float] = []
    covariance: list[np.ndarray] = []
    for echo_index, echo in enumerate(family.ECHOES):
        for form_index, form in enumerate(rule.FORMS):
            values = [packed[family.label(*key, echo, form)] for key in rule.KEYS]
            rates = np.stack([value.mean(axis=1) for value in values], axis=1)
            if not np.allclose(rates, shares[:, echo_index, form_index], atol=1e-12, rtol=0):
                raise ValueError("raw packed selector shares differ from retained marginal counts")
            cplx, real = rates[:, 1] - rates[:, 0], rates[:, 3] - rates[:, 2]
            total = cplx + real
            if np.any(total <= 0):
                raise ValueError("kernel ratio is undefined for a nonpositive contrast sum")
            slope = 16 / (total * total)
            jacobian = slope[:, None] * np.stack([-real, real, cplx, -cplx], axis=1)
            shot_covariance = sum(
                (
                    np.cov(value, ddof=1) * np.outer(jacobian[:, k], jacobian[:, k]) / shots
                    for k, value in enumerate(values)
                ),
                np.zeros((len(counts), len(counts))),
            )
            covariance.append(shot_covariance)
            indices.extend((p, echo_index, form_index) for p in range(len(counts)))
            outcomes.extend(8 + 8 * (cplx - real) / total)
    from scipy.linalg import block_diag

    return np.asarray(indices), np.asarray(outcomes), np.asarray(block_diag(*covariance))


def fit(
    indices: np.ndarray,
    y: np.ndarray,
    known: np.ndarray,
    *,
    profile: bool = False,
    shared_placement: bool = False,
    placement_echo: bool = False,
    diagnostics: bool = False,
) -> dict[str, Any]:
    place, echo, form = indices.T
    random = form >= family.COPIES
    x = np.column_stack([np.ones(len(y)), echo, random, echo * random])
    same_place = place[:, None] == place
    same_frame = (form[:, None] == form) & random[:, None] & random
    component_names = list(COMPONENTS)
    kernels = [
        same_place & ~random[:, None] & ~random,
        same_place & random[:, None] & random,
        same_frame,
        np.eye(len(y), dtype=bool),
    ]
    if shared_placement:
        component_names.append("shared_placement")
        kernels.append(same_place)
    if placement_echo:
        centered_echo = echo - float(np.mean(echo))
        component_names.append("placement_echo")
        kernels.append(same_place * np.outer(centered_echo, centered_echo))
    matrices = np.asarray(kernels, dtype=float)

    def likelihood(parameters: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
        cov = known + np.einsum("i,ijk->jk", parameters, matrices)
        lower = cho_factor(cov, lower=True)
        weighted_x = cho_solve(lower, x)
        information = cho_factor(x.T @ weighted_x, lower=True)
        beta = cho_solve(information, weighted_x.T @ y)
        residual = y - x @ beta
        objective = (
            np.log(np.diag(lower[0])).sum()
            + np.log(np.diag(information[0])).sum()
            + float(residual @ cho_solve(lower, residual)) / 2
        )
        return float(objective), beta, cho_solve(information, np.eye(x.shape[1]))

    def objective(parameters: np.ndarray) -> float:
        return likelihood(parameters)[0]

    bounds = [(0, None)] * len(matrices)
    starts = ([0.5, 0.1, 0.1, 0.05], [0.1, 0.5, 0.01, 0.2], [1.0, 1.0, 0.5, 0.5], [0.01, 0.01, 0.01, 0.01])
    extension = len(component_names) - len(COMPONENTS)
    result = minimize(objective, starts[0] + [0.0] * extension, bounds=bounds)
    if not result.success:
        raise ValueError(f"crossed REML fit failed: {result.message}")
    for start in starts[1:]:
        probe = minimize(objective, start + [0.1] * extension, bounds=bounds)
        if not probe.success or abs(probe.fun - result.fun) > 1e-6:
            raise ValueError("crossed REML starts disagree on the attained likelihood")

    _, beta, beta_cov = likelihood(result.x)
    limits = float(norm.ppf(0.975)) * np.sqrt(np.diag(beta_cov))
    cutoff = float(result.fun + chi2.ppf(0.95, 1) / 2)

    def interval(index: int, component: str) -> list[float]:
        free = np.arange(len(component_names)) != index

        def loss(fixed: float) -> float:
            parameters = result.x.copy()
            parameters[index] = fixed

            def profile_objective(remaining: np.ndarray) -> float:
                parameters[free] = remaining
                return likelihood(parameters)[0]

            solution = minimize(profile_objective, result.x[free], bounds=[(0, None)] * int(free.sum()))
            if not solution.success:
                raise ValueError(f"variance profile failed for {component}: {solution.message}")
            return float(solution.fun) - cutoff

        estimate = float(result.x[index])
        lower = 0.0 if loss(0) <= 0 else brentq(loss, 0, estimate)
        upper = max(1.0, 2 * estimate)
        for _ in range(16):
            if loss(upper) >= 0:
                break
            upper *= 2
        else:
            raise ValueError(f"variance profile did not reach its cutoff for {component}")
        return [round(lower, 7), round(brentq(loss, estimate, upper), 7)]

    profiled = {name: interval(index, name) for index, name in enumerate(component_names)} if profile else {}
    report = {
        "variance": dict(zip(component_names, np.round(result.x, 7).tolist(), strict=True)),
        "variance_profile_intervals_nominal": profiled,
        "fixed_effect_names": ["intercept", "echo", "random_frames", "echo_by_random_frames"],
        "fixed_effects": np.round(beta, 7).tolist(),
        "conditional_intervals": np.round(np.column_stack([beta - limits, beta + limits]), 7).tolist(),
    }
    if diagnostics:
        report["negative_restricted_log_likelihood"] = round(float(result.fun), 10)
    return report


def refit_without_placement(item: tuple[int, np.ndarray, np.ndarray, np.ndarray]) -> tuple[str, dict[str, float]]:
    place, indices, values, known = item
    retained = indices[:, 0] != place
    model = fit(indices[retained], values[retained], known[np.ix_(retained, retained)])
    return str(place), model["variance"]


def report(run: Path) -> dict[str, Any]:
    replay = baseline.report(run)
    if json.loads((run / "placements.json").read_bytes()) != replay:
        raise ValueError("retained placements report differs from replay")
    head, group = json.loads((run / "collect.json").read_bytes())
    indices, values, known = observations(run, head, group)
    model = fit(indices, values, known, profile=True)
    refits = [(int(place), indices, values, known) for place in np.unique(indices[:, 0])]
    leaving = dict(ordered_map(refit_without_placement, refits, min_items=2))
    windows = {(item["start"], item["stop"]) for item in group["executed"].values()}
    completed = {window for window in windows if all(window)}
    return {
        "schema": "kernel-echo-frames-crossed-v1",
        "source_sha256": {
            name: hashlib.sha256((run / name).read_bytes()).hexdigest()
            for name in ("collect.json", "placements.json", f"raw/{group['job_id']}/acquisition-index.json")
        },
        "retained_placement_replay": replay["cells"],
        "observations": len(values),
        "sampling_unit": "one packed shot vector per circuit acquisition",
        "fit": model,
        "leave_one_placement_out": leaving,
        "drift_eligibility": {
            "published_windows": len(completed),
            "spectral_analysis": "ineligible",
            "reason": "shot-array order does not establish physical execution time or repeated time bins",
            "tool": "pyGSTi stability analysis",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", nargs="?", type=Path, default=RUN)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(report(args.run), indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            raise SystemExit("crossed-placement record differs")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
