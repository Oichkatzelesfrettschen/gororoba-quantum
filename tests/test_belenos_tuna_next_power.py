"""Independent checks of docs/evidence/belenos-tuna-next/power.py: known limits, a matrix solution and drawn jobs."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import qrng_seeds  # noqa: E402

SPEC = importlib.util.spec_from_file_location("next_power", ROOT / "docs/evidence/belenos-tuna-next/power.py")
if SPEC is None or SPEC.loader is None:
    raise ImportError("power.py")
power = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(power)
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#910"


def require(condition: object, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_no_loss_gives_the_false_positive_of_the_rule() -> None:
    for offset in power.OFFSETS:
        require(abs(power.power(0.0, offset, False) - math.erfc(3 / math.sqrt(2))) < 1e-12, f"{offset}")


def test_equal_gates_lose_their_sum_in_the_mean_over_phases() -> None:
    phases = 2 * np.pi * (np.arange(720) + 0.5) / 720
    for n in (1, 2, 4, 8, 16):
        mean = np.mean([power.lost(n, 1e-6, float(t)) for t in phases]) / power.held(n)
        require(abs(mean - n * 1e-6) < 1e-12, f"{n}: {mean}")


def test_the_power_is_the_share_of_drawn_jobs() -> None:
    draws = np.random.default_rng(qrng_seeds.resolve(DRAW)[0])
    n = np.array(power.DEPTHS, dtype=float)
    fit = np.linalg.pinv(np.column_stack([n, np.ones(len(n))]))[0]
    none = power.P11 * np.exp(-n * power.GATE_US / power.T1_US)
    for rate, offset, shares in ((0.007, 0.03, 4), (0.007, 0.03, 2), (0.003, 0.015, 4)):
        slopes = []
        for law in (none * (1 - rate) ** n, none):
            law = law[None, None, :]
            moved = law + np.repeat(draws.normal(0, offset, (4000, shares, len(n))), 4 // shares, axis=1)
            moved[:, :, 0] = law[:, :, 0]  # the point at zero gates is one circuit in both arms and cancels
            shot = draws.normal(0, np.sqrt(law * (1 - law) / power.SHOTS), moved.shape)
            shot[:, :, 0] = 0
            slopes.append((moved + shot).mean(1) @ fit)
        found = float(np.mean(np.abs(slopes[1] - slopes[0]) > 3 * power.standard_error(offset, shares)))
        want = power.power(rate, offset, False, shares)
        require(abs(found - want) < 0.04, f"{rate}, {offset}, {shares}: drawn {found:.3f}, stated {want:.3f}")
