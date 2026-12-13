"""Check independent endpoints, a quarter turn and discrete sign-test boundaries."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gororoba_quantum"))
import gram_controls as controls  # noqa: E402
import pathion_gram_moment_tower as tower  # noqa: E402


def test_phase() -> None:
    for b in tower.basis_blocks():
        base = tower.law(tower.moment_circuit(b, 2))
        actual = tower.law(controls.phase_circuit(b, 0.0))
        np.testing.assert_allclose(actual, base, rtol=0, atol=1e-12)
        middle = tower.law(controls.phase_circuit(b, np.pi / 4))
        opposite = tower.law(controls.phase_circuit(b, np.pi / 2))
        np.testing.assert_allclose(middle, (base + opposite) / 2, rtol=0, atol=1e-12)
        controls.require(tower.selectors_zero(middle) == pytest.approx(0.375), "control mismatch")
        controls.require(controls.phase_check(b) == 15, "control mismatch")
    with pytest.raises(ValueError):
        controls.phase_circuit(b, float("nan"))


def test_sign() -> None:
    model = controls.sign_model
    controls.require(model(1, 5, 2)["rejection"] == 0, "control mismatch")
    controls.require(model(1, 6, 2)["rejection"] == model(1, 6, -2)["rejection"] == 1, "control mismatch")
    # Six nonzero scores can reject only when all signs agree.
    controls.require(
        model(1, 6, 0)["rejection"] == pytest.approx(2 * ((256 - 70) / 512) ** 6, abs=1e-9), "control mismatch"
    )
    controls.require(model(512, 120, 0)["rejection"] <= 0.05, "control mismatch")
    controls.require(model(512, 120, 0.015)["rejection"] == model(512, 120, -0.015)["rejection"], "control mismatch")
    with pytest.raises(ValueError):
        model(0, 120, 0)
