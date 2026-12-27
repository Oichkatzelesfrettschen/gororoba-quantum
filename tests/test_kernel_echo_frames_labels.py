"""Scatter of the sign contrast between labels (scripts/kernel_echo_frames_labels.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import kernel_echo_frames_labels as labels  # noqa: E402

RUN = ROOT / "results/live/2026-12-26T055754.280399Z"


def test_the_excess_is_the_variance_beyond_the_shots() -> None:
    draws = np.random.default_rng(5)
    shots = np.full((400, 64), 512)
    for spread in (0.0, 0.3):
        p = (1 + 0.3 * (1 + spread * draws.normal(size=shots.shape))) / 2
        right = draws.binomial(shots, p)
        found = labels.excess((2 * right - shots) / shots, shots).mean()
        if found != pytest.approx(spread**2, abs=0.01):
            raise AssertionError((spread, found))


@pytest.mark.parametrize(
    ("ratios", "outcome"),
    [
        ([6.0] * 8, "frames average the shifts"),
        ([6.0] * 6 + [0.9] * 2, "open"),
        ([2.0] * 8, "open"),
        ([1.0] * 8, "frames do not average the shifts"),
    ],
)
def test_verdicts(ratios: list[float], outcome: str) -> None:
    if labels.verdict(np.array(ratios)) != outcome:
        raise AssertionError(outcome)


def test_the_first_job_replays() -> None:
    if labels.analyze(RUN) != json.loads((RUN / "labels.json").read_text(encoding="utf-8")):
        raise AssertionError("labels.json differs from its replay")
