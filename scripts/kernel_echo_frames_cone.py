"""Offline covariance-cone REML and conditional slope-contrast calibration.

The retained acquisition reader supplies the fixed design and shot covariance.
Candidate certificates check first-order stationarity in normalized outcome
units. The gain envelope ranges over retained numerical candidates. The
conditional bootstrap counts failed fits as possible exceedances.
"""

from __future__ import annotations

import argparse
import hashlib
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
from qrng_seeds import add_seed_argument, seed_record

Objective = Callable[[np.ndarray], tuple[float, np.ndarray]]
Observations = tuple[np.ndarray, np.ndarray, np.ndarray]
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


def primal_violation(values: np.ndarray) -> float:
    return max(0.0, -float(np.linalg.eigvalsh(matrix(values))[0]), -float(np.min(values[2:-1])))


def admissible_point(values: np.ndarray) -> bool:
    if len(values) not in (5, 7) or not np.isfinite(values).all():
        return False
    tolerance = 64 * np.finfo(float).eps * max(1.0, float(np.max(np.abs(values))))
    return bool(primal_violation(values) <= tolerance)


def certificate(values: np.ndarray, score: np.ndarray) -> tuple[float, float, float]:
    if not np.isfinite(values).all() or not np.isfinite(score).all():
        raise FloatingPointError("nonfinite covariance parameters or score")
    direction = frobenius_score(score)
    dual = matrix(direction)
    violation = max(0.0, -float(np.linalg.eigvalsh(dual)[0]), -float(np.min(score[2:-1])))
    complement = max(float(np.linalg.norm(matrix(values) @ dual)), float(np.max(np.abs(values[2:-1] * score[2:-1]))))
    movement = values - project(values - direction)
    residual = max(float(np.linalg.norm(matrix(movement))), float(np.max(np.abs(movement[2:-1]))))
    return violation, complement, residual


def validate_inputs(indices: np.ndarray, outcome: np.ndarray, known: np.ndarray) -> None:
    size = outcome.size
    if outcome.shape != (size,) or indices.shape != (size, 3) or known.shape != (size, size) or size < 4:
        raise ValueError("expected one outcome and design row per shot covariance coordinate")
    if not np.issubdtype(indices.dtype, np.integer) or np.any(indices < 0):
        raise ValueError("design coordinates must be nonnegative integers")
    if not np.isfinite(outcome).all() or not np.isfinite(known).all():
        raise ValueError("outcomes and shot covariance must be finite")
    if not np.array_equal(known, known.T):
        raise ValueError("shot covariance must be symmetric")
    magnitude = float(np.max(np.abs(known)))
    if magnitude:
        scaled = known / magnitude
        tolerance = 64 * np.finfo(float).eps * float(np.linalg.norm(scaled, ord=np.inf))
        if np.linalg.eigvalsh(scaled)[0] < -tolerance:
            raise ValueError("shot covariance must be positive semidefinite")
    design = fixed_design(indices)
    if np.linalg.matrix_rank(design) < design.shape[1]:
        raise ValueError("fixed-effect design must have full column rank")


def fixed_design(indices: np.ndarray) -> np.ndarray:
    _, echo, form = indices.T
    random = form >= crossed.family.COPIES
    return np.column_stack((np.ones(len(indices)), echo, random, echo * random))


def normalize(indices: np.ndarray, outcome: np.ndarray, known: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    magnitude = max(float(np.max(np.abs(outcome))), float(np.sqrt(np.max(np.abs(np.diag(known))))))
    if magnitude == 0:
        raise ValueError("outcome and shot covariance have zero scale")
    scaled = outcome / magnitude
    design = fixed_design(indices)
    residual = scaled - design @ np.linalg.lstsq(design, scaled, rcond=None)[0]
    covariance = (known / magnitude) / magnitude
    relative = max(float(np.max(np.abs(residual))), float(np.sqrt(np.max(np.abs(np.diag(covariance))))))
    if relative == 0:
        raise ValueError("residual outcome and shot covariance have zero scale")
    return residual / relative, (covariance / relative) / relative, magnitude * relative


def problem(indices: np.ndarray, outcome: np.ndarray, known: np.ndarray, slopes: bool) -> tuple[Objective, np.ndarray]:
    _, kernels = crossed.covariance_kernels(indices, correlated_placement=True, placement_echo=slopes)
    design = fixed_design(indices)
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
    objective: float | None
    dual: float
    complement: float
    projected_step: float
    origin: int = 0
    failure: str | None = None

    @property
    def loss(self) -> float:
        return float("inf") if self.objective is None else self.objective

    @property
    def certified(self) -> bool:
        residuals = (self.dual, self.complement, self.projected_step)
        return bool(
            self.failure is None
            and np.isfinite([self.loss, *residuals]).all()
            and min(residuals) >= 0
            and max(residuals) < STATIONARITY
            and admissible_point(np.asarray(self.values))
        )


def assess(objective: Objective, values: np.ndarray, method: str, status: int, origin: int) -> Candidate:
    likelihood, score = objective(values)
    if not np.isfinite(likelihood):
        raise FloatingPointError("nonfinite covariance objective")
    return Candidate(method, status, values.tolist(), likelihood, *certificate(values, score), origin=origin)


def failed(method: str, origin: int, error: Exception) -> Candidate:
    return Candidate(method, -1, [], None, 0.0, 0.0, 0.0, origin=origin, failure=str(error))


def determinant(values: np.ndarray) -> float:
    return float(values[0] * values[1] - values[-1] ** 2)


def determinant_score(values: np.ndarray) -> np.ndarray:
    derivative = np.zeros_like(values)
    derivative[0], derivative[1], derivative[-1] = values[1], values[0], -2 * values[-1]
    return derivative


def minimize_constrained(objective: Objective, start: np.ndarray, method: str, origin: int) -> Candidate:
    try:
        initial, _ = objective(start)
        if not np.isfinite(initial):
            raise FloatingPointError("nonfinite start")
    except (np.linalg.LinAlgError, FloatingPointError) as error:
        return failed(method, origin, error)
    ceiling = initial + max(1.0, abs(initial))

    def evaluate(values: np.ndarray) -> tuple[float, np.ndarray]:
        if not np.isfinite(values).all():
            raise FloatingPointError("nonfinite SLSQP trial")
        try:
            likelihood, score = objective(values)
            if not np.isfinite(likelihood) or not np.isfinite(score).all():
                raise FloatingPointError("nonfinite SLSQP objective or score")
            return likelihood, score
        except np.linalg.LinAlgError:
            distance = values - start
            metric_distance = distance.copy()
            metric_distance[-1] *= 2
            return float(ceiling + distance @ metric_distance), 2 * metric_distance

    try:
        result = minimize(
            evaluate,
            start,
            method="SLSQP",
            jac=True,
            bounds=[(0, None)] * (len(start) - 1) + [(None, None)],
            constraints=({"type": "ineq", "fun": determinant, "jac": determinant_score},),
            options={"ftol": 1e-12, "maxiter": 500},
        )
        if not np.isfinite(result.x).all():
            raise FloatingPointError("nonfinite SLSQP result")
        return assess(objective, project(result.x), method, int(result.status), origin)
    except (np.linalg.LinAlgError, FloatingPointError) as error:
        return failed(method, origin, error)


def recover(objective: Objective, start: np.ndarray, origin: int) -> Candidate:
    values = start.copy()
    try:
        likelihood, score = objective(values)
        if not np.isfinite(likelihood) or not np.isfinite(score).all():
            raise FloatingPointError("nonfinite projected-descent start")
    except (np.linalg.LinAlgError, FloatingPointError) as error:
        return failed("projected", origin, error)
    step = 0.001
    status = 2
    for _ in range(3000):
        if max(certificate(values, score)) < STATIONARITY:
            status = 0
            break
        direction = frobenius_score(score)
        for _ in range(45):
            trial = project(values - step * direction)
            movement = trial - values
            try:
                updated, derivative = objective(trial)
                if (
                    np.isfinite(updated)
                    and np.isfinite(derivative).all()
                    and updated <= likelihood + 1e-4 * (score @ movement)
                ):
                    break
            except np.linalg.LinAlgError:
                pass
            step *= 0.5
        else:
            status = 1
            break
        curvature = float(movement @ (derivative - score))
        norm_squared = float(movement @ movement + movement[-1] ** 2)
        step = float(np.clip(norm_squared / curvature, 1e-8, 1.0)) if curvature > 0 else min(2 * step, 1.0)
        values, likelihood, score = trial, updated, derivative
    return assess(objective, values, "projected", status, origin)


def finite(candidates: list[Candidate]) -> list[Candidate]:
    return [candidate for candidate in candidates if np.isfinite(candidate.loss)]


def selected(candidates: list[Candidate]) -> Candidate | None:
    certified = [candidate for candidate in candidates if candidate.certified]
    if len({candidate.origin for candidate in certified if candidate.origin >= 0}) < 2:
        return None
    best = min(certified, key=lambda candidate: candidate.loss)
    spread = max(candidate.loss for candidate in certified) - best.loss
    gap = best.loss - min(candidate.loss for candidate in finite(candidates))
    return best if spread <= AGREEMENT and gap <= LOWER_CANDIDATE_GAP else None


def fit_start(task: tuple[Observations, bool, int, np.ndarray]) -> Candidate:
    data, slopes, origin, start = task
    objective, _ = problem(*data, slopes)
    return minimize_constrained(objective, start, "slsqp", origin)


def fit(data: Observations, slopes: bool, null: np.ndarray | None = None) -> list[Candidate]:
    initial = ([0.7, 0.1, 0.1, 0.07], [0.1, 0.4, 0.2, 0.25], [0.2, 0.05, 0.03, 0.13])
    extra = [0.02, 0.05] if slopes else []
    starts = [np.array([*base, *extra, cross]) for base, cross in zip(initial, (0.1, -0.1, 0), strict=True)]
    if null is not None:
        starts.append(embed(null))
    tasks = [(data, slopes, origin, start) for origin, start in enumerate(starts)]
    candidates = ordered_map(fit_start, tasks, min_items=2)
    objective, _ = problem(*data, slopes)
    if null is not None:
        candidates.append(assess(objective, starts[-1], "embedded", 0, -1))
    if selected(candidates) is None:
        for origin, start in enumerate(starts):
            estimate = candidates[origin]
            anchor = np.array(estimate.values) if np.isfinite(estimate.loss) else start
            projected = recover(objective, anchor, origin)
            candidates.append(projected)
            if np.isfinite(projected.loss) and not projected.certified:
                candidates.append(minimize_constrained(objective, np.array(projected.values), "refined", origin))
            if selected(candidates) is not None:
                break
    return candidates


def embed(values: np.ndarray) -> np.ndarray:
    return np.r_[values[:-1], 0.0, 0.0, values[-1]]


def contrast(indices: np.ndarray, outcome: np.ndarray, known: np.ndarray) -> dict[str, Any]:
    validate_inputs(indices, outcome, known)
    outcome, known, scale = normalize(indices, outcome, known)
    data = (indices, outcome, known)
    null = fit(data, False)
    baseline = selected(null)
    source = baseline
    if source is None and (evaluated := finite(null)):
        source = min(evaluated, key=lambda candidate: candidate.loss)
    alternative = fit(data, True, None if source is None else np.array(source.values))
    fitted = selected(alternative)
    error = (
        None
        if source is None
        else abs(next(item.loss for item in alternative if item.method == "embedded") - source.loss)
    )
    gain, lower_gain, upper_gain = None, None, None
    if baseline is not None and fitted is not None and error is not None and error < 1e-8:
        candidate_gain = 2 * (baseline.loss - fitted.loss)
        if candidate_gain >= -2 * LOWER_CANDIDATE_GAP:
            gain = max(0.0, candidate_gain)
            lower_gain = max(
                0.0,
                2
                * (min(item.loss for item in finite(null)) - max(item.loss for item in alternative if item.certified)),
            )
            upper_gain = max(0.0, 2 * (baseline.loss - min(item.loss for item in finite(alternative))))
    with np.errstate(over="raise", invalid="raise"):
        components = None if baseline is None else ((np.array(baseline.values) * scale) * scale).tolist()
    return {
        "gain": gain,
        "lower_gain": lower_gain,
        "upper_gain": upper_gain,
        "embedding_error": error,
        "outcome_scale": scale,
        "candidate_units": "normalized covariance",
        "null": [asdict(item) | {"certified": item.certified} for item in null],
        "alternative": [asdict(item) | {"certified": item.certified} for item in alternative],
        "null_components": components,
    }


def draw_fit(task: Observations) -> dict[str, Any]:
    try:
        return contrast(*task)
    except (np.linalg.LinAlgError, FloatingPointError) as error:
        return {"gain": None, "upper_gain": None, "numerical_failure": str(error)}


def calibrate(
    indices: np.ndarray, values: np.ndarray, known: np.ndarray, draws: int, seed: int | None, stress: bool
) -> dict[str, Any]:
    if draws < 0 or (draws and (seed is None or seed < 0)) or (not draws and (stress or seed is not None)):
        raise ValueError("simulation requires a positive count and a nonnegative seed")
    observed = contrast(indices, values, known)
    report: dict[str, Any] = {"schema": "kernel-echo-frames-covariance-cone-v1", "observed": observed, "scenarios": {}}
    if not draws:
        return report
    if observed["lower_gain"] is None:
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
    report["normal_vectors"] = "shared across scenarios"
    for name, generation, fitting in scenarios:
        observed_fitting = observed if fitting is known else contrast(indices, values, fitting)
        threshold = observed_fitting["lower_gain"]
        if threshold is None:
            raise ValueError(f"observed slope contrast is unresolved in {name}")
        outcomes = normals @ np.linalg.cholesky(nuisance + generation).T
        rows = ordered_map(draw_fit, [(indices, outcome, fitting) for outcome in outcomes], min_items=2)
        unresolved = sum(row["upper_gain"] is None for row in rows)
        exceeding = sum(row["upper_gain"] is not None and row["upper_gain"] >= threshold for row in rows)
        worst = unresolved + exceeding
        report["scenarios"][name] = {
            "draws": draws,
            "seed": seed,
            "observed_threshold": threshold,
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
    add_seed_argument(parser, "--seed")
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    if (
        args.draws < 0
        or (args.draws > 0 and (args.seed is None or args.seed < 0))
        or (not args.draws and (args.stress or args.seed is not None))
    ):
        parser.error("use a positive draw count and nonnegative seed for simulation or stress")
    head, group = json.loads((args.run / "collect.json").read_bytes())
    if json.loads((args.run / "placements.json").read_bytes()) != crossed.baseline.report(args.run):
        raise ValueError("retained placements report differs from replay")
    indices, values, known = crossed.observations(args.run, head, group)
    result = calibrate(indices, values, known, args.draws, args.seed, args.stress)
    result["source_sha256"] = {
        name: hashlib.sha256((args.run / name).read_bytes()).hexdigest()
        for name in ("collect.json", "placements.json", f"raw/{group['job_id']}/acquisition-index.json")
    }
    if args.draws:
        result["seed_source"] = seed_record(
            "scripts/kernel_echo_frames_cone.py", "--seed", group["job_id"], args.seed_source
        )
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    if result["observed"]["gain"] is None:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
