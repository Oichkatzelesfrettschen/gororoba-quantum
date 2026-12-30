"""Separate the causes behind two readings of RESULT.md: the gain of the vector form and the shape of the tracks.

mechanism_checks.py arithmetic|tracks|cube [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import throughput as tp  # noqa: E402
import under_load as ul  # noqa: E402


def constants_by_epoch() -> Any:
    """The plain form with the divisions of its series replaced by products with constants."""
    import numba

    down_c = tuple(1.0 / ((2 * m + 3) * (2 * m + 4)) for m in range(8))
    down_s = tuple(1.0 / ((2 * m + 4) * (2 * m + 5)) for m in range(8))

    @numba.njit(parallel=True, nogil=True)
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
                target = sm * t[j]
                chi = target / size
                c = s = 0.0
                for k in range(6):
                    z = alpha * chi * chi
                    c, s, tc, ts = 0.0, 0.0, 0.5, 1.0 / 6.0
                    for m in range(8):
                        c += tc
                        s += ts
                        tc *= -z * down_c[m]
                        ts *= -z * down_s[m]
                    if k == 5:
                        break
                    f = sigma * chi * chi * c + beta * chi**3 * s + size * chi - target
                    chi -= f / (sigma * chi * (1.0 - z * s) + beta * chi * chi * c + size)
                f, g = 1.0 - chi * chi * c / size, t[j] - chi**3 * s / sm
                out[i, j, 0], out[i, j, 1], out[i, j, 2] = f * x + g * a, f * y + g * b, f * w + g * d
        return out

    return solve


def cube() -> dict[str, Any]:
    """Processor time of the retained NumPy solver, of its source with cubes as products, and of the cubes alone."""
    path = tp.pm.TESS / "blind_s19_cross_data.py"
    retained = tp.pm.functions(path, ("stumpff", "kepler"), {"GM_SUN": tp.pm.GM_SUN})["kepler"]
    source = path.read_text()
    if source.count("chi**3") != 3:
        raise ValueError("the retained solver no longer holds three cubes")
    with tempfile.TemporaryDirectory() as folder:
        changed_path = Path(folder, "changed.py")
        changed_path.write_text(source.replace("chi**3", "(chi * chi * chi)"))
        changed = tp.pm.functions(changed_path, ("stumpff", "kepler"), {"GM_SUN": tp.pm.GM_SUN})["kepler"]
    r, v, t = tp.members(250)
    chi = math.sqrt(tp.pm.GM_SUN) * t[None, :] / np.linalg.norm(r, axis=1)[:, None]

    def timed(call: Any) -> float:
        call()
        times = []
        for _ in range(41):
            begin = time.process_time()
            call()
            times.append(time.process_time() - begin)
        return 1e3 * statistics.median(times)

    out = {
        "pressure": ul.pressure(),
        "retained_ms": timed(lambda: retained(r, v, t)),
        "cubes_as_products_ms": timed(lambda: changed(r, v, t)),
        "seven_powers_ms": timed(lambda: [chi**3 for _ in range(7)]),
        "seven_products_ms": timed(lambda: [chi * chi * chi for _ in range(7)]),
        "error_px": tp.error_px(changed(r, v, t), retained(r, v, t)),
    }
    return out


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
        "constants_by_epoch": constants_by_epoch(),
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
    """Polynomials of the box coordinates, and of 1/distance with three velocities, against the tracks."""
    from astropy.coordinates import get_body_barycentric
    from astropy.time import Time

    r, v, t = tp.members(8000)
    n, east, north = tp.pm.basis(*tp.pm.FIELD)
    offset = r - np.array([0.2, 0.9, 0.38])
    distance = offset @ n
    states = np.stack([1 / distance, v @ east, v @ north, v @ n], 1)
    raw = 2 * np.modf(np.arange(1, 8001)[:, None] * tp.MEMBER_STEPS)[0] - 1

    def powers(x: np.ndarray) -> dict[str, np.ndarray]:
        x = (x - x.mean(0)) / x.std(0)
        linear = np.column_stack([np.ones(len(x)), x])
        two = [x[:, i] * x[:, j] for i in range(4) for j in range(i, 4)]
        three = [x[:, i] * x[:, j] * x[:, k] for i in range(4) for j in range(i, 4) for k in range(j, 4)]
        square = np.column_stack([linear, *two])
        return {"linear": linear, "quadratic": square, "cubic": np.column_stack([square, *three])}

    solve = ul.vector_solver()
    p = solve(r, v, t, tp.pm.GM_SUN)
    when = Time(tp.pm.BTJD + tp.pm.T0 + t, format="jd", scale="tdb")
    earth = (get_body_barycentric("earth", when) - get_body_barycentric("sun", when)).xyz.to_value("au").T
    out: dict[str, Any] = {}
    for name, seen in (("heliocentric", p), ("from_the_earth", p - earth)):
        y = np.concatenate([seen @ east / (seen @ n), seen @ north / (seen @ n)], 1) / tp.pm.PIXEL
        row: dict[str, Any] = {"largest_spread_px": float(np.abs(y - y.mean(0)).max())}
        for coordinates, terms in (("box", powers(raw)), ("states", powers(states))):
            for degree, a in terms.items():
                fit = np.linalg.lstsq(a[:6000], y[:6000], rcond=None)[0]
                row[f"{coordinates}_{degree}_error_px"] = float(np.abs(a[6000:] @ fit - y[6000:]).max())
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
    modes = {"arithmetic": arithmetic, "tracks": tracks, "cube": cube}
    parser.add_argument("mode", choices=modes)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(modes[args.mode](), indent=1, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
