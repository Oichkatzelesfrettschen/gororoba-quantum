"""Offline covariance-cone REML and conditional slope-contrast calibration.

The retained acquisition reader supplies the fixed design and shot covariance.
Candidate certificates check first-order stationarity. The bootstrap retains
numerical failures as possible exceedances.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import kernel_echo_frames_crossed as crossed
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize
from scipy.stats import beta

from parallel import ordered_map

Objective = Callable[[np.ndarray], tuple[float, np.ndarray]]
STATIONARITY = 1e-4
AGREEMENT = 1e-5
LOWER_CANDIDATE_GAP = 1e-6


def matrix(values: np.ndarray) -> np.ndarray:
    return np.array([[values[0], values[-1]], [values[-1], values[1]]])


def project(values: np.ndarray) -> np.ndarray:
    eigenvalues, eigenvectors = np.linalg.eigh(matrix(values))
    block = (eigenvectors * np.maximum(eigenvalues, 0)) @ eigenvectors.T
    projected = np.maximum(values, 0)
    projected[0], projected[1], projected[-1] = block[0, 0], block[1, 1], block[0, 1]
    return projected


def frobenius_score(score: np.ndarray) -> np.ndarray:
    gradient = score.copy()
    gradient[-1] /= 2
    return gradient


def certificate(values: np.ndarray, score: np.ndarray) -> tuple[float, float, float]:
    direction = frobenius_score(score)
    dual = matrix(direction)
    violation = max(0.0, -float(np.linalg.eigvalsh(dual)[0]), -float(np.min(score[2:-1])))
    complement = max(abs(float(np.sum(matrix(values) * dual))), float(np.max(np.abs(values[2:-1] * score[2:-1]))))
    residual = float(np.max(np.abs(values - project(values - direction))))
    return violation, complement, residual


def problem(indices: np.ndarray, outcome: np.ndarray, known: np.ndarray, slopes: bool) -> tuple[Objective, np.ndarray]:
    _, kernels = crossed.covariance_kernels(indices, correlated_placement=True, placement_echo=slopes)
    _, echo, form = indices.T
    random = form >= crossed.family.COPIES
    design = np.column_stack((np.ones(len(indices)), echo, random, echo * random))
    identity = np.eye(len(indices))

    def objective(values: np.ndarray) -> tuple[float, np.ndarray]:
        covariance = known + np.einsum("i,ijk->jk", values, kernels)
        lower = cho_factor(covariance, lower=True)
        weighted = cho_solve(lower, design)
        information = cho_factor(design.T @ weighted, lower=True)
        coefficients = cho_solve(information, weighted.T @ outcome)
        residual = outcome - design @ coefficients
        solved = cho_solve(lower, residual)
        projection = cho_solve(lower, identity) - weighted @ cho_solve(information, weighted.T)
        likelihood = np.log(np.diag(lower[0])).sum() + np.log(np.diag(information[0])).sum() + residual @ solved / 2
        score = np.einsum("ijk,jk->i", kernels, projection - np.outer(solved, solved)) / 2
        return float(likelihood), score

    return objective, kernels


@dataclass(frozen=True)
class Candidate:
    method: str
    status: int
    values: list[float]
    objective: float
    dual: float
    complement: float
    projected_step: float

    @property
    def certified(self) -> bool:
        residuals = (self.dual, self.complement, self.projected_step)
        return bool(np.isfinite([self.objective, *self.values, *residuals]).all() and max(residuals) < STATIONARITY)


def assess(objective: Objective, values: np.ndarray, method: str, status: int) -> Candidate:
    likelihood, score = objective(values)
    return Candidate(method, status, values.tolist(), likelihood, *certificate(values, score))


def determinant(values: np.ndarray) -> float:
    return float(values[0] * values[1] - values[-1] ** 2)


def determinant_score(values: np.ndarray) -> np.ndarray:
    derivative = np.zeros_like(values)
    derivative[0], derivative[1], derivative[-1] = values[1], values[0], -2 * values[-1]
    return derivative


def minimize_constrained(objective: Objective, start: np.ndarray, method: str) -> Candidate:
    def evaluate(values: np.ndarray) -> tuple[float, np.ndarray]:
        try:
            return objective(values)
        except np.linalg.LinAlgError:
            distance = values - project(values)
            metric_distance = distance.copy()
            metric_distance[-1] *= 2
            return float(1e6 + distance @ metric_distance), 2 * metric_distance

    result = minimize(
        evaluate,
        start,
        method="SLSQP",
        jac=True,
        bounds=[(0, None)] * (len(start) - 1) + [(None, None)],
        constraints=({"type": "ineq", "fun": determinant, "jac": determinant_score},),
        options={"ftol": 1e-12, "maxiter": 500},
    )
    return assess(objective, project(result.x), method, int(result.status))


def recover(objective: Objective, start: np.ndarray) -> Candidate:
    values = start.copy()
    likelihood, score = objective(values)
    step = 0.001
    for iteration in range(3001):
        if max(certificate(values, score)) < STATIONARITY or iteration == 3000:
            break
        direction = frobenius_score(score)
        for _ in range(45):
            trial = project(values - step * direction)
            movement = trial - values
            updated, derivative = objective(trial)
            if updated <= likelihood + 1e-4 * (score @ movement):
                break
            step *= 0.5
        else:
            break
        curvature = float(movement @ (derivative - score))
        norm_squared = float(movement @ movement + movement[-1] ** 2)
        step = float(np.clip(norm_squared / curvature, 1e-8, 1.0)) if curvature > 0 else min(2 * step, 1.0)
        values, likelihood, score = trial, updated, derivative
    return assess(objective, values, "projected", iteration)


def selected(candidates: list[Candidate]) -> Candidate | None:
    certified = [candidate for candidate in candidates if candidate.certified]
    if not certified:
        return None
    best = min(certified, key=lambda candidate: candidate.objective)
    spread = max(candidate.objective for candidate in certified) - best.objective
    gap = best.objective - min(candidate.objective for candidate in candidates)
    return best if spread <= AGREEMENT and gap <= LOWER_CANDIDATE_GAP else None


def fit(objective: Objective, slopes: bool, null: np.ndarray | None = None) -> list[Candidate]:
    initial = ([0.7, 0.1, 0.1, 0.07], [0.1, 0.4, 0.2, 0.25], [0.2, 0.05, 0.03, 0.13])
    extra = [0.02, 0.05] if slopes else []
    starts = [np.array([*base, *extra, cross]) for base, cross in zip(initial, (0.1, -0.1, 0), strict=True)]
    if null is not None:
        starts.append(embed(null))
    candidates = [minimize_constrained(objective, start, "slsqp") for start in starts]
    if selected(candidates) is None:
        anchor = min(candidates, key=lambda candidate: candidate.objective)
        projected = recover(objective, np.array(anchor.values))
        candidates.extend((projected, minimize_constrained(objective, np.array(projected.values), "refined")))
    return candidates


def embed(values: np.ndarray) -> np.ndarray:
    return np.r_[values[:-1], 0.0, 0.0, values[-1]]


def contrast(indices: np.ndarray, outcome: np.ndarray, known: np.ndarray) -> dict[str, Any]:
    null_objective, _ = problem(indices, outcome, known, False)
    null = fit(null_objective, False)
    baseline = selected(null)
    source = baseline if baseline is not None else min(null, key=lambda candidate: candidate.objective)
    alt_objective, _ = problem(indices, outcome, known, True)
    alternative = fit(alt_objective, True, np.array(source.values))
    fitted = selected(alternative)
    error = abs(alt_objective(embed(np.array(source.values)))[0] - source.objective)
    gain, upper_gain = None, None
    if baseline is not None and fitted is not None and error < 1e-8:
        candidate_gain = 2 * (baseline.objective - fitted.objective)
        if candidate_gain >= -1e-7:
            gain = max(0.0, candidate_gain)
            upper_gain = 2 * (max(item.objective for item in null if item.certified) - fitted.objective)
    return {
        "gain": gain,
        "upper_gain": None if upper_gain is None else max(0.0, upper_gain),
        "embedding_error": error,
        "null": [asdict(item) | {"certified": item.certified} for item in null],
        "alternative": [asdict(item) | {"certified": item.certified} for item in alternative],
        "null_components": None if baseline is None else baseline.values,
    }


def draw_fit(task: tuple[np.ndarray, np.ndarray, np.ndarray]) -> dict[str, Any]:
    try:
        return contrast(*task)
    except (np.linalg.LinAlgError, ValueError) as error:
        return {"gain": None, "upper_gain": None, "numerical_failure": str(error)}


def calibrate(
    indices: np.ndarray, values: np.ndarray, known: np.ndarray, draws: int, seed: int, stress: bool
) -> dict[str, Any]:
    observed = contrast(indices, values, known)
    report: dict[str, Any] = {"schema": "kernel-echo-frames-covariance-cone-v1", "observed": observed, "scenarios": {}}
    if not draws:
        return report
    threshold = observed["gain"]
    if threshold is None:
        raise ValueError("observed slope contrast is unresolved")
    _, kernels = problem(indices, values, known, False)
    nuisance = np.einsum("i,ijk->jk", observed["null_components"], kernels)
    normals = np.random.default_rng(seed).standard_normal((draws, len(indices)))
    scenarios = [("matched", known, known)]
    if stress:
        scenarios.extend(
            [
                ("half_generation", known * 0.5, known),
                ("double_generation", known * 2, known),
                ("diagonal_fit", known, np.diag(np.diag(known))),
            ]
        )
    for name, generation, fitting in scenarios:
        outcomes = normals @ np.linalg.cholesky(nuisance + generation).T
        rows = ordered_map(draw_fit, [(indices, outcome, fitting) for outcome in outcomes], min_items=2)
        unresolved = sum(row["upper_gain"] is None for row in rows)
        exceeding = sum(row["upper_gain"] is not None and row["upper_gain"] >= threshold for row in rows)
        worst = unresolved + exceeding
        report["scenarios"][name] = {
            "draws": draws,
            "seed": seed,
            "unresolved": unresolved,
            "possible_exceedances": worst,
            "upper_95": 1.0 if worst == draws else float(beta.ppf(0.95, worst + 1, draws - worst)),
            "rows": rows,
        }
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", nargs="?", type=Path, default=crossed.RUN)
    parser.add_argument("--draws", type=int, default=0)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    if args.draws < 0 or (args.draws > 0 and (args.seed is None or args.seed < 0)) or (args.stress and not args.draws):
        parser.error("use a positive draw count and nonnegative seed for simulation or stress")
    head, group = json.loads((args.run / "collect.json").read_bytes())
    indices, values, known = crossed.observations(args.run, head, group)
    result = calibrate(indices, values, known, args.draws, args.seed or 0, args.stress)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
