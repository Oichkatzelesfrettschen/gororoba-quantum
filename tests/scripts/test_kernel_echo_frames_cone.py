"""Bounded checks of covariance-cone REML."""

# ruff: noqa: S101

import kernel_echo_frames_cone as cone
import numpy as np


def test_cone_certificate_exposes_off_diagonal_descent() -> None:
    point = np.array([0.0, 1.0, 0.0, 0.0, 0.0])
    score = np.array([1.0, 0.0, 0.0, 0.0, -2.0])
    descent = np.array([0.01, 1.0, 0.0, 0.0, 0.1])
    assert np.linalg.eigvalsh(cone.matrix(descent))[0] > -1e-15
    assert score @ (descent - point) < 0
    dual, complement, step = cone.certificate(point, score)
    np.testing.assert_allclose(dual, (np.sqrt(5) - 1) / 2, rtol=1e-12)
    assert complement == 0 and step > 0
    assert cone.certificate(point, np.array([1.0, 0.0, 1.0, 1.0, 0.0])) == (0, 0, 0)


def test_candidate_selection_keeps_recovery_disagreement() -> None:
    values = [0.0, 1.0, 0.0, 0.0, 0.0]
    accepted = cone.Candidate("slsqp", 8, values, 10.0, 0, 0, 0)
    same_objective = cone.Candidate("projected", 0, values, 10.000002, 0, 0, 0)
    disagreement = cone.Candidate("projected", 0, values, 10.0000188, 0, 0, 0)
    lower_uncertified = cone.Candidate("refined", 0, values, 9.99, 1, 0, 0)
    assert cone.selected([accepted, same_objective]) is accepted
    assert cone.selected([accepted, disagreement]) is None
    assert cone.selected([accepted, lower_uncertified]) is None


def test_null_embedding_and_mean_invariance() -> None:
    indices = np.array([(p, e, f) for p in range(3) for e in (0, 1, 2) for f in (0, 8)])
    known = np.eye(len(indices)) * 0.2
    outcome = np.random.default_rng(10).standard_normal(len(indices))
    base = np.array([0.3, 0.4, 0.08, 0.05, -0.15])
    objective, _ = cone.problem(indices, outcome, known, False)
    alternative, _ = cone.problem(indices, outcome, known, True)
    expected, _ = objective(base)
    np.testing.assert_allclose(alternative(cone.embed(base))[0], expected, rtol=1e-12)
    shifted, _ = cone.problem(indices, outcome + 2.0 * indices[:, 1] - 3.0, known, False)
    np.testing.assert_allclose(shifted(base)[0], expected, rtol=1e-12)
