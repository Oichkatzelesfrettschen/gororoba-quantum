"""A tolerant numerical replay preserves exact typed fields and rejects nonfinite estimates."""

# ruff: noqa: S101

import pytest

from replay_values import require_replay


def test_replay_retains_shape_and_exact_types() -> None:
    reference = {"count": 1, "estimate": 0.5, "flag": True, "levels": [2, 3]}
    require_replay(reference | {"estimate": 0.50000001}, reference, float_tolerance=1e-6)
    for key, value in (
        ("count", 1.0),
        ("flag", 1),
        ("levels", [2]),
        ("estimate", float("nan")),
        ("estimate", float("inf")),
        ("estimate", 0.6),
    ):
        with pytest.raises(ValueError, match=key):
            require_replay(reference | {key: value}, reference, float_tolerance=1e-6)
