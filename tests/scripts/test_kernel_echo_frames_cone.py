"""Bounded checks of covariance-cone REML."""

# ruff: noqa: S101

from types import SimpleNamespace
from typing import Any

import kernel_echo_frames_cone as cone
import numpy as np
import pytest


def test_cone_certificate_exposes_off_diagonal_descent() -> None:
    point = np.array([0.0, 1.0, 0.0, 0.0, 0.0])
    score = np.array([1.0, 0.0, 0.0, 0.0, -2.0])
    descent = np.array([0.01, 1.0, 0.0, 0.0, 0.1])
    assert np.linalg.eigvalsh(cone.matrix(descent))[0] > -1e-15
    assert score @ (descent - point) < 0
    dual, complement, step = cone.certificate(point, score)
    np.testing.assert_allclose(dual, (np.sqrt(5) - 1) / 2, rtol=1e-12)
    assert complement == 1 and step > 0
    assert cone.certificate(point, np.array([1.0, 0.0, 1.0, 1.0, 0.0])) == (0, 0, 0)


def test_candidate_selection_keeps_recovery_disagreement() -> None:
    values = [0.0, 1.0, 0.0, 0.0, 0.0]
    accepted = cone.Candidate("slsqp", 8, values, 10.0, 0, 0, 0)
    same_objective = cone.Candidate("projected", 0, values, 10.000002, 0, 0, 0, origin=1)
    disagreement = cone.Candidate("projected", 0, values, 10.0000188, 0, 0, 0, origin=1)
    lower_uncertified = cone.Candidate("refined", 0, values, 9.99, 1, 0, 0)
    assert cone.selected([accepted, same_objective]) is accepted
    assert cone.selected([accepted]) is None
    assert cone.selected([accepted, disagreement]) is None
    assert cone.selected([accepted, same_objective, lower_uncertified]) is None
    invalid = cone.Candidate("slsqp", -1, [], float("nan"), 0, 0, 0)
    assert cone.selected([invalid, accepted, same_objective]) is accepted
    assert cone.selected([accepted, same_objective, invalid]) is accepted


def synthetic() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    indices = np.array([(p, e, f) for p in range(3) for e in (0, 1, 2) for f in (0, 8, 9)])
    known = np.eye(len(indices)) * 0.2
    outcome = np.sin(np.arange(len(indices)))
    return indices, outcome, known


def test_null_embedding_and_mean_invariance() -> None:
    indices, outcome, known = synthetic()
    base = np.array([0.3, 0.4, 0.08, 0.05, -0.15])
    objective, _ = cone.problem(indices, outcome, known, False)
    alternative, _ = cone.problem(indices, outcome, known, True)
    expected, _ = objective(base)
    np.testing.assert_allclose(alternative(cone.embed(base))[0], expected, rtol=1e-12)
    shifted, _ = cone.problem(indices, outcome + 2.0 * indices[:, 1] - 3.0, known, False)
    np.testing.assert_allclose(shifted(base)[0], expected, rtol=1e-12)


def test_nonfinite_and_infeasible_certificate_controls() -> None:
    point = np.array([0.0, 1.0, 0.0, 0.0, 0.0])
    for bad in (np.inf, np.nan):
        with pytest.raises(FloatingPointError, match="nonfinite"):
            cone.certificate(point, np.array([0.0, 0.0, bad, 0.0, 0.0]))
    infeasible = cone.Candidate("slsqp", 0, [1.0, 1.0, -5e-5, 0.0, 1.00005], 1.0, 0.0, 0.0, 0.0)
    assert not infeasible.certified
    invalid = cone.Candidate("slsqp", 0, point.tolist(), 1.0, -1.0, 0.0, 0.0)
    assert not invalid.certified
    cancellation = cone.certificate(np.array([10.0, 5e-5, 0.0, 0.0, 0.0]), np.array([-5e-5, 10.0, 0.0, 0.0, 0.0]))
    assert cancellation[1] > cone.STATIONARITY


def test_validate_covariance_structure() -> None:
    indices, outcome, known = synthetic()
    with pytest.raises(ValueError, match="shot covariance coordinate"):
        cone.contrast(indices, outcome, np.diag(known))
    asymmetric = known.copy()
    asymmetric[0, 1] = 0.2
    with pytest.raises(ValueError, match="symmetric"):
        cone.draw_fit((indices, outcome, asymmetric))
    with pytest.raises(ValueError, match="positive semidefinite"):
        cone.contrast(indices, outcome, -known)
    with pytest.raises(ValueError, match="positive semidefinite"):
        cone.contrast(indices, outcome, -1e-20 * known)
    with pytest.raises(ValueError, match="nonnegative integers"):
        cone.contrast(indices.astype(float), outcome, known)


def test_reml_score_and_end_to_end_fit() -> None:
    indices, outcome, known = synthetic()
    base = np.array([0.3, 0.4, 0.08, 0.05, -0.15])
    objective, _ = cone.problem(indices, outcome, known, False)
    step = 1e-6 * np.eye(len(base))
    finite_score = [(objective(base + change)[0] - objective(base - change)[0]) / 2e-6 for change in step]
    np.testing.assert_allclose(objective(base)[1], finite_score, atol=1e-7)
    result = cone.contrast(indices, outcome, known)
    assert result["lower_gain"] <= result["gain"] <= result["upper_gain"]
    assert result["embedding_error"] < 1e-8
    assert any(candidate["method"] == "embedded" for candidate in result["alternative"])


def test_singular_trial_does_not_poison_another_start() -> None:
    point = np.array([1.0, 1.0, 0.3, 0.1, 0.0])

    def objective(values: np.ndarray) -> tuple[float, np.ndarray]:
        if values[3] < 0.05:
            raise np.linalg.LinAlgError("singular test covariance")
        residual = values - point * 0.9
        return float(residual @ residual), 2 * residual

    failed = cone.minimize_constrained(objective, np.zeros_like(point), "slsqp", 0)
    assert failed.objective is None and failed.failure is not None
    recovered = cone.recover(objective, point, 1)
    assert recovered.certified
    np.testing.assert_allclose(recovered.values, point * 0.9, atol=1e-4)


def test_scenario_uses_its_observed_threshold_and_counts_failures(monkeypatch: pytest.MonkeyPatch) -> None:
    indices, outcome, known = synthetic()
    known[0, 1] = known[1, 0] = 0.04

    def contrast(_: np.ndarray, __: np.ndarray, covariance: np.ndarray) -> dict[str, Any]:
        threshold = 2.0 if covariance[0, 1] else 1.0
        return {"lower_gain": threshold, "null_components": [0.3, 0.4, 0.08, 0.05, -0.15]}

    monkeypatch.setattr(cone, "contrast", contrast)
    monkeypatch.setattr(cone.np.random, "default_rng", lambda _: SimpleNamespace(standard_normal=np.zeros))
    monkeypatch.setattr(cone, "ordered_map", lambda *args, **kwargs: [{"upper_gain": None}, {"upper_gain": 1.5}])
    scenarios = cone.calibrate(indices, outcome, known, 2, 7, True)["scenarios"]
    assert scenarios["matched"]["observed_threshold"] == 2.0
    assert scenarios["matched"]["possible_exceedances"] == 1
    assert scenarios["diagonal_fit"]["observed_threshold"] == 1.0
    assert scenarios["diagonal_fit"]["possible_exceedances"] == 2
    assert scenarios["diagonal_fit"]["upper_95"] == 1.0


@pytest.mark.parametrize("scale", [1e-4, 1e4])
def test_slope_contrast_is_invariant_to_outcome_units(scale: float) -> None:
    indices, outcome, known = synthetic()
    baseline = cone.contrast(indices, outcome, known)
    scaled = cone.contrast(indices, scale * outcome, scale**2 * known)
    assert baseline["gain"] is not None and scaled["gain"] is not None
    np.testing.assert_allclose(scaled["gain"], baseline["gain"], atol=1e-7)
    np.testing.assert_allclose(np.array(scaled["null_components"]) / scale**2, baseline["null_components"], atol=1e-5)
