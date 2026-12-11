"""The pathion endpoint audit reads the optimizer's own binary64 vector, and a planted exact crossing stops it."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/a5-quartic-maximum"))

import quartic_endpoints as endpoints  # noqa: E402


def _optimizer_result(scale: float) -> SimpleNamespace:
    """A converged result at scale times the integer witness, with the objective the audit recomputes."""
    x = scale * endpoints.search.WITNESS.astype(np.float64)
    left = np.asarray(endpoints.search.left_mult_matrix(endpoints.search.DIM, x.tolist()))
    gram = left.T @ left
    value = float(np.trace(gram @ gram) / np.dot(x, x) ** 2)
    return SimpleNamespace(x=x, fun=-value, status=0)


def _row(monkeypatch: pytest.MonkeyPatch, result: SimpleNamespace) -> dict[str, Any]:
    monkeypatch.setattr(endpoints, "minimize", lambda *_args, **_kwargs: result)
    # A threshold below 88 sends every endpoint through the exact audit.
    monkeypatch.setattr(endpoints, "TOLERANCE", -1.0)
    row: dict[str, Any] = endpoints.endpoint_row(("sphere", 0, result.x))
    return row


def test_the_exact_audit_reads_the_unnormalized_optimizer_vector(monkeypatch: pytest.MonkeyPatch) -> None:
    result = _optimizer_result(3.0)
    seen: list[np.ndarray] = []
    audit = endpoints.adjudicate

    def spy(endpoint: np.ndarray, measured: float, bound: int = 88) -> dict[str, Any] | None:
        seen.append(np.array(endpoint, copy=True))
        return audit(endpoint, measured, bound)

    monkeypatch.setattr(endpoints, "adjudicate", spy)
    row = _row(monkeypatch, result)
    if len(seen) != 1 or not np.array_equal(seen[0], result.x):
        raise AssertionError(f"the audit read {seen}, not the optimizer's vector")
    exact = row["exact_overshoot_check"]
    if exact is None or Fraction(exact["quotient"]) != 88 or exact["exceeds_bound"]:
        raise AssertionError(exact)


def test_a_planted_exact_crossing_stops_the_endpoint_row(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(endpoints.search, "exact_value", lambda _coordinates: Fraction(89))
    with pytest.raises(ArithmeticError, match="exact quotient exceeds 88"):
        _row(monkeypatch, _optimizer_result(3.0))
