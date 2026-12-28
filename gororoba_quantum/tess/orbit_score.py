"""Score many trial orbits against the stamps of many images: compiled, with the NumPy form as its reference.

Each image holds a numerator and a weight on a square grid, as cubic B-spline coefficients. A trial q moves the place in
image i by
change[i] @ q arcsec. The score is -max(T, 0)^2 / 2W with T and W summed over the images; an orbit that
puts an image outside its stamp is refused, since dropping the image could lower the cost of a wrong orbit.
"""

import contextlib
import importlib
import math
from typing import Any

import numpy as np

numba: Any = None
with contextlib.suppress(ImportError):
    numba = importlib.import_module("numba")

# Cost of a refused orbit: far above any other, and finite for line searches.
REFUSED = 1e9


def reference(change: Any, top: Any, weight: Any, trials: Any, step: float) -> Any:
    """The score of each trial, one trial at a time."""
    change, top, weight, trials = _checked(change, top, weight, trials, 2, step)
    middle, size = (top.shape[1] - 1) / 2, top.shape[1]
    index = np.arange(len(change))[:, None, None]
    out = np.empty(len(trials))
    for k, q in enumerate(trials):
        at = (change @ q)[:, ::-1] / step + middle
        if not ((at > 1) & (at < size - 2)).all():
            out[k] = REFUSED
            continue
        low = np.floor(at).astype(int)
        t = at - low
        w = np.stack([(1 - t) ** 3, 3 * t**3 - 6 * t**2 + 4, -3 * t**3 + 3 * t**2 + 3 * t + 1, t**3], -1) / 6
        rows, cols = (low[:, a, None] + np.arange(-1, 3) for a in (0, 1))
        both = w[:, 0, :, None] * w[:, 1, None, :]
        a, b = (float((m[index, rows[:, :, None], cols[:, None, :]] * both).sum()) for m in (top, weight))
        out[k] = -(max(a, 0.0) ** 2) / max(b, 1e-9) / 2
    return out


def _loop(change: Any, top: Any, weight: Any, trials: Any, step: float) -> Any:
    size = top.shape[1]
    middle = (size - 1) / 2
    out = np.empty(len(trials))
    for m in prange(len(trials)):
        a = 0.0
        b = 0.0
        seen = True
        for i in range(change.shape[0]):
            x = 0.0
            y = 0.0
            for k in range(change.shape[2]):
                x += change[i, 0, k] * trials[m, k]
                y += change[i, 1, k] * trials[m, k]
            x = x / step + middle
            y = y / step + middle
            if not (1 < x < size - 2 and 1 < y < size - 2):
                seen = False
                break
            ix = int(math.floor(x))
            iy = int(math.floor(y))
            s = x - ix
            t = y - iy
            across = ((1 - s) ** 3, 3 * s**3 - 6 * s * s + 4, -3 * s**3 + 3 * s * s + 3 * s + 1, s**3)
            down = ((1 - t) ** 3, 3 * t**3 - 6 * t * t + 4, -3 * t**3 + 3 * t * t + 3 * t + 1, t**3)
            for r in range(4):
                for c in range(4):
                    w = down[r] * across[c]
                    a += w * top[i, iy + r - 1, ix + c - 1]
                    b += w * weight[i, iy + r - 1, ix + c - 1]
        a /= 36
        b /= 36
        out[m] = -(max(a, 0.0) ** 2) / max(b, 1e-9) / 2 if seen else REFUSED
    return out


def _each(change: Any, top: Any, weight: Any, q: Any, step: float) -> Any:
    size = top.shape[1]
    middle = (size - 1) / 2
    out = np.zeros((2, change.shape[0]))
    for i in range(change.shape[0]):
        x = 0.0
        y = 0.0
        for k in range(change.shape[2]):
            x += change[i, 0, k] * q[k]
            y += change[i, 1, k] * q[k]
        x = x / step + middle
        y = y / step + middle
        if not (1 < x < size - 2 and 1 < y < size - 2):
            out[:, i] = np.nan
            continue
        ix = int(math.floor(x))
        iy = int(math.floor(y))
        s = x - ix
        t = y - iy
        across = ((1 - s) ** 3, 3 * s**3 - 6 * s * s + 4, -3 * s**3 + 3 * s * s + 3 * s + 1, s**3)
        down = ((1 - t) ** 3, 3 * t**3 - 6 * t * t + 4, -3 * t**3 + 3 * t * t + 3 * t + 1, t**3)
        for r in range(4):
            for c in range(4):
                w = down[r] * across[c] / 36
                out[0, i] += w * top[i, iy + r - 1, ix + c - 1]
                out[1, i] += w * weight[i, iy + r - 1, ix + c - 1]
    return out


prange = range if numba is None else numba.prange
_compiled: Any = None if numba is None else numba.njit(parallel=True, cache=False)(_loop)
_compiled_each: Any = None if numba is None else numba.njit(cache=False)(_each)


def _checked(change: Any, top: Any, weight: Any, trials: Any, axes: int, step: float) -> list[Any]:
    """The arrays as C-ordered float64; a wrong shape would let the compiled loop read past an array."""
    if not (math.isfinite(step) and step > 0):
        raise ValueError("the step of a stamp must be a positive number")
    out = [np.ascontiguousarray(v, dtype=np.float64) for v in (change, top, weight, trials)]
    images, size = out[1].shape[0], out[1].shape[-1]
    if out[1].shape != (images, size, size) or out[2].shape != out[1].shape:
        raise ValueError("top and weight must be stacks of square stamps of one size")
    if out[0].ndim != 3 or out[0].shape[:2] != (images, 2) or out[3].ndim != axes:
        raise ValueError("change must hold two rows an image, and trials one row a trial")
    if out[3].shape[-1] != out[0].shape[2]:
        raise ValueError("a trial must hold one value a column of change")
    return out


def score(change: Any, top: Any, weight: Any, trials: Any, step: float, threads: int = 1) -> Any:
    """The score of each trial on the given number of threads."""
    change, top, weight, trials = _checked(change, top, weight, trials, 2, step)
    if _compiled is None:
        return reference(change, top, weight, trials, step)
    before = numba.get_num_threads()
    numba.set_num_threads(max(1, min(threads, numba.config.NUMBA_NUM_THREADS)))
    try:
        return _compiled(change, top, weight, trials, step)
    finally:
        numba.set_num_threads(before)


def each_image(change: Any, top: Any, weight: Any, q: Any, step: float) -> Any:
    """Numerator and weight of every image at one trial's place, as two rows; NaN where the image's stamp ends."""
    work = _each if _compiled_each is None else _compiled_each
    change, top, weight, q = _checked(change, top, weight, q, 1, step)
    return work(change, top, weight, q, step)
