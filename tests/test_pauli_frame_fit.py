"""The verdict on the held-out reading, and the fit on exact outcome laws."""

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import pauli_frame_fit as fitting  # noqa: E402
import pauli_frames as frames  # noqa: E402

from gram_decoder import require  # noqa: E402


def row(predicted: float, total: float, chi: float = 1.0) -> dict[str, Any]:
    return {"predicted": predicted, "se": 0.05, "chi": chi, "total": total}


@pytest.mark.parametrize(
    ("measured", "coherent", "name"),
    [
        (4.75, 4.70, "explained"),
        (3.25, 3.30, "explained"),
        (4.75, 4.00, "not explained"),
        (4.75, 3.30, "not explained"),
        (4.10, 4.00, "nothing to explain"),
        (5.50, 4.90, "partly explained"),
    ],
)
def test_the_verdict_follows_the_held_out_reading(measured: float, coherent: float, name: str) -> None:
    found = fitting.verdict(measured, 0.1, row(coherent, 900.0), row(coherent, 899.0))
    require(found == {"verdict": name, "leakage": False, "complete": True}, f"{found} is {name}")


def test_leakage_must_earn_its_parameters() -> None:
    found = fitting.verdict(4.75, 0.1, row(4.0, 950.0), row(4.7, 900.0))
    require(found["leakage"] and found["verdict"] == "explained", "the larger model carries the reading")
    poor = fitting.verdict(4.75, 0.1, row(4.7, 1900.0, 2.0), row(4.7, 1899.0, 2.0))
    require(not poor["leakage"] and not poor["complete"], "a poor fit is named incomplete")


@pytest.mark.audit
def test_the_fit_recovers_planted_errors_from_exact_laws() -> None:
    device, draws = model.Device(fitting.CASE), np.random.default_rng(5)
    keys = fitting.keys_of(fitting.OPERAND)
    circuits = [frames.frame(device.circuits[k], device.patch, draws) for _ in range(6) for k in keys]
    x = np.zeros(len(fitting.PRIOR))
    x[4:13], x[13], x[model.PARAMETERS :] = 0.05 * draws.normal(size=9), 0.7, 0.04
    counts = [1e6 * fitting.law(device, c, x) for c in circuits]
    found = fitting.fit(device, circuits, counts, fitting.WITH_LEAKAGE)
    require(np.abs(found["x"] - x)[4:13].max() < 2e-3, "the phases return")
    require(np.abs(found["x"] - x)[model.PARAMETERS :].max() < 4e-3, "the leakages return")
