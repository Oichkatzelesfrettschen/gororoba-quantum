"""Separate the causes behind two readings of RESULT.md: the gain of the vector form and the shape of the tracks.

mechanism_checks.py arithmetic|tracks [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import throughput as tp  # noqa: E402
import under_load as ul  # noqa: E402


def horner_by_epoch() -> Any:
    """Horner's rule in the loop order of the plain form: all five steps of one epoch before the next epoch."""
    import numba

    c0, c1, c2, c3, c4, c5, c6, c7 = ul.COS
    s0, s1, s2, s3, s4, s5, s6, s7 = ul.SIN

    @numba.njit(parallel=True, nogil=True, error_model="numpy")
    def solve(r: np.ndarray, v: np.ndarray, t: np.ndarray, gm: float) -> np.ndarray:
        out = np.empty((len(r), len(t), 3))
        sm = math.sqrt(gm)
        for i in numba.prange(len(r)):
            x, y, w = r[i]
            a, b, d = v[i]
            size = math.sqrt(x * x + y * y + w * w)
            alpha, sigma = 2.0 / size - (a * a + b * b + d * d) / gm, (x * a + y * b + w * d) / sm
            beta = 1.0 - alpha * size
            for j in range(len(t)):
                h = sm * t[j] / size
                q = c = s = 0.0
                for k in range(6):
                    q = h * h
                    z = alpha * q
                    c = ((((((c7 * z + c6) * z + c5) * z + c4) * z + c3) * z + c2) * z + c1) * z + c0
                    s = ((((((s7 * z + s6) * z + s5) * z + s4) * z + s3) * z + s2) * z + s1) * z + s0
                    if k == 5:
                        break
                    f = sigma * q * c + beta * q * h * s + size * h - sm * t[j]
                    h -= f / (sigma * h * (1.0 - z * s) + beta * q * c + size)
                f, g = 1.0 - q * c / size, t[j] - q * h * s / sm
                out[i, j, 0], out[i, j, 1], out[i, j, 2] = f * x + g * a, f * y + g * b, f * w + g * d
        return out

    return solve


def arithmetic() -> dict[str, Any]:
    import numba

    r, v, t = tp.members(10000)
    forms = {
        "plain": tp.numba_solver(),
        "horner_by_epoch": horner_by_epoch(),
        "horner_inner_epochs": ul.vector_solver(),
    }
    want = forms["plain"](r[:500], v[:500], t, tp.pm.GM_SUN)
    numba.set_num_threads(1)
    out: dict[str, Any] = {"pressure": ul.pressure()}
    for name, solve in forms.items():
        got, rates = solve(r[:500], v[:500], t, tp.pm.GM_SUN), []
        for _ in range(7):
            begin = time.perf_counter()
            solve(r, v, t, tp.pm.GM_SUN)
            rates.append(len(r) * tp.EPOCHS / (time.perf_counter() - begin))
        out[name] = {"solves_per_s_1_thread": statistics.median(rates), "error_px": tp.error_px(got, want)}
        try:
            text = solve.inspect_asm(solve.signatures[0])
        except AttributeError, RuntimeError:
            continue
        wide = len(re.findall(r"v(?:mul|fn?m(?:add|sub)\d+)pd\s", text))
        out[name]["packed"], out[name]["scalar"] = wide, len(re.findall(r"v(?:mul|fn?m(?:add|sub)\d+)sd\s", text))
    return out


def tracks() -> dict[str, Any]:
    """Does a polynomial of the four box coordinates give the tracks, with and without the motion of the Earth?"""
    from astropy.coordinates import get_body_barycentric
    from astropy.time import Time

    r, v, t = tp.members(8000)
    n, east, north = tp.pm.basis(*tp.pm.FIELD)
    offset = r - np.array([0.2, 0.9, 0.38])
    distance = offset @ n
    x = np.stack([1 / distance, v @ east, v @ north, v @ n], 1)
    x = (x - x.mean(0)) / x.std(0)
    linear = np.column_stack([np.ones(len(x)), x])
    square = np.column_stack([linear, *(x[:, i] * x[:, j] for i in range(4) for j in range(i, 4))])
    cube = np.column_stack(
        [square, *(x[:, i] * x[:, j] * x[:, k] for i in range(4) for j in range(i, 4) for k in range(j, 4))]
    )
    solve = ul.vector_solver()
    p = solve(r, v, t, tp.pm.GM_SUN)
    when = Time(2458800.0 + t, format="jd", scale="tdb")
    earth = (get_body_barycentric("earth", when) - get_body_barycentric("sun", when)).xyz.to_value("au").T
    out: dict[str, Any] = {}
    for name, seen in (("heliocentric", p), ("from_the_earth", p - earth)):
        y = np.concatenate([seen @ east / (seen @ n), seen @ north / (seen @ n)], 1) / tp.pm.PIXEL
        row: dict[str, Any] = {"largest_spread_px": float(np.abs(y - y.mean(0)).max())}
        for degree, a in (("linear", linear), ("quadratic", square), ("cubic", cube)):
            fit = np.linalg.lstsq(a[:6000], y[:6000], rcond=None)[0]
            row[f"{degree}_error_px"] = float(np.abs(a[6000:] @ fit - y[6000:]).max())
        centered = y - y.mean(0)
        for cut in (1e-3, 1e-1):
            basis = np.linalg.svd(centered[:6000], full_matrices=False)[2]
            rest = centered[6000:]
            row[f"rank_both_axes_{cut}"] = next(
                k for k in range(1, 60) if np.abs(rest - rest @ basis[:k].T @ basis[:k]).max() < cut
            )
        out[name] = row
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes = {"arithmetic": arithmetic, "tracks": tracks}
    parser.add_argument("mode", choices=modes)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(modes[args.mode](), indent=1, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
