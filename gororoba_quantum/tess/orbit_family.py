"""The orbits of a family that no earlier one covers, by a compiled loop that stops at the first cover.

cover() makes the choice of Geometry.family in blind_s19_ccd3_ztf_stack.py: an orbit is left out when a kept one follows
its path within a tolerance after a small shift and a small rate. That form compares each orbit with every kept one over
all times, although the answer is yes or no. Here a comparison ends at the first time that fails and an orbit at its
first cover, the latest kept orbit asked first. For 1,602 orbits at 333 times it takes 0.06 s against 17 s. Without
Numba the same loop runs interpreted, for small cases alone.
"""

from __future__ import annotations

import contextlib
import importlib
from typing import Any

import numpy as np

numba: Any = None
with contextlib.suppress(ImportError):
    numba = importlib.import_module("numba")


def _loop(paths: Any, solve: Any, days: Any, offset: float, rate: float, tolerance: float) -> Any:
    count, times = paths.shape[0], paths.shape[1]
    kept = np.empty(count, np.int64)
    held = 0
    for i in range(count):
        covered = False
        for j in range(held - 1, -1, -1):
            q = kept[j]
            covered = True
            for k in range(2):
                a = 0.0
                b = 0.0
                for t in range(times):
                    gap = paths[i, t, k] - paths[q, t, k]
                    a += solve[0, t] * gap
                    b += solve[1, t] * gap
                covered = abs(a) <= offset and abs(b) <= rate
                t = 0
                while covered and t < times:
                    covered = abs(paths[i, t, k] - paths[q, t, k] - (a + days[t] * b)) <= tolerance
                    t += 1
                if not covered:
                    break
            if covered:
                break
        if not covered:
            kept[held] = i
            held += 1
    return kept[:held].copy()


_compiled = _loop if numba is None else numba.njit(cache=True)(_loop)


def cover(paths: np.ndarray, days: np.ndarray, offset: float, rate: float, tolerance: float) -> np.ndarray:
    """The indices of the orbits kept, in order; paths is [orbit, time, axis] in arcsec, days the times from the epoch.

    offset and rate bound the shift in arcsec and the rate in arcsec a day that the search takes up by itself."""
    if paths.ndim != 3 or not len(days) or paths.shape[1:] != (len(days), 2):
        raise ValueError(f"paths {paths.shape} do not fit {len(days)} times and two axes")
    solve = np.linalg.pinv(np.stack([np.ones_like(days), days], 1))
    kept: np.ndarray = _compiled(
        np.ascontiguousarray(paths, np.float64), np.ascontiguousarray(solve), days, offset, rate, tolerance
    )
    return kept
