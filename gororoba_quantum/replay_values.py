"""Verify computed JSON with exact structural fields and an explicit numeric tolerance."""

from __future__ import annotations

import math
from typing import Any


def require_replay(observed: Any, expected: Any, *, float_tolerance: float, path: str = "$") -> None:
    if not math.isfinite(float_tolerance) or float_tolerance < 0.0:
        raise ValueError("replay tolerance must be finite and nonnegative")
    if isinstance(observed, dict) and isinstance(expected, dict) and observed.keys() == expected.keys():
        for key in observed:
            require_replay(observed[key], expected[key], float_tolerance=float_tolerance, path=f"{path}.{key}")
        return
    if isinstance(observed, list) and isinstance(expected, list) and len(observed) == len(expected):
        for index, (after, before) in enumerate(zip(observed, expected, strict=True)):
            require_replay(after, before, float_tolerance=float_tolerance, path=f"{path}[{index}]")
        return
    if isinstance(observed, float) and isinstance(expected, float):
        if (
            math.isfinite(observed)
            and math.isfinite(expected)
            and math.isclose(observed, expected, rel_tol=float_tolerance, abs_tol=float_tolerance)
        ):
            return
    elif type(observed) is type(expected) and not isinstance(observed, (dict, list)) and observed == expected:
        return
    raise ValueError(f"retained replay differs at {path}")
