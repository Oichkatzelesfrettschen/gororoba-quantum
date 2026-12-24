"""The PRX rule of IQM's compiler: exact without an error, folded and split into SX pulses as iqm-pulse does it."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402

from gram_decoder import require  # noqa: E402

ANGLES = (0.0, 0.4, -0.4, math.pi / 2, -math.pi / 2, 2.2, -2.2, math.pi, -math.pi)


def distance(a: model.Array, b: model.Array) -> float:
    """Distance of two one-qubit gates up to a global phase."""
    return float(1 - abs(np.trace(a.conj().T @ b)) / 2)


@pytest.mark.parametrize("rule", sorted(model.RULES))
@pytest.mark.parametrize("angle", ANGLES)
def test_a_rule_without_an_error_is_the_gate(rule: str, angle: float) -> None:
    ideal = model.rz(1.1) @ model.rx(angle) @ model.rz(-1.1)
    require(distance(model.RULES[rule](angle, 1.1, 0.0), ideal) < 1e-12, "the decomposition is exact")


def test_an_error_enters_as_the_compiler_plays_the_pulses() -> None:
    error, pulse = 0.02, math.pi / 2 * 1.02
    for angle, turn in ((math.pi / 2, pulse), (-math.pi / 2, -pulse), (math.pi, 2 * pulse)):
        require(
            distance(model.compiler_prx(angle, 0.0, error), model.rx(turn)) < 1e-12, "one or two pulses of one phase"
        )
    near = model.compiler_prx(math.pi / 2 + 1e-5, 0.0, error)
    require(distance(near, model.rx(pulse)) < 1e-12, "the tolerance of the compiler's comparison is NumPy's")
    require(
        distance(model.approved_prx(-math.pi / 2, 0.0, error), model.rx(-pulse)) > 1e-5, "the approved rule differs"
    )
