"""Measure the orbit solver and a foreground task on a machine that other jobs keep busy.

    under_load.py numba|numpy|fluid|compiled [--out FILE]

PREDICTIONS-under-load.md beside this file states the thresholds. Other modes serve the runs themselves.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import resource
import statistics
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import throughput as tp  # noqa: E402

COS = [(-1) ** k / math.factorial(2 * k + 2) for k in range(8)]
SIN = [(-1) ** k / math.factorial(2 * k + 3) for k in range(8)]
SETTINGS: dict[str, list[str]] = {
    "as_started": [],
    "nice_19": ["nice", "-n", str(19 - os.nice(0))],
    "idle_weight_scope": ["systemd-run", "--user", "--scope", "--quiet", "-p", "CPUWeight=idle"],
}


def pressure() -> float:
    """Percent of the last 10 seconds in which some task waited for a processor."""
    return float(Path("/proc/pressure/cpu").read_text().split("avg10=")[1].split()[0])


def lean_kepler(r0: np.ndarray, v0: np.ndarray, dt: np.ndarray, gm: float = tp.pm.GM_SUN) -> np.ndarray:
    """The retained solver and its five Newton steps, in reused arrays, with no powers or divisions in the series."""
    sm = math.sqrt(gm)
    size = np.linalg.norm(r0, axis=1)[:, None]
    alpha = 2.0 / size - (v0 * v0).sum(1)[:, None] / gm
    sigma = (r0 * v0).sum(1)[:, None] / sm
    beta = 1.0 - alpha * size
    target = sm * dt[None, :]
    chi = target / size
    z, c, s, f, slope, w = (np.empty_like(chi) for _ in range(6))

    def series() -> None:
        np.multiply(chi, chi, out=w)
        np.multiply(w, alpha, out=z)
        c.fill(COS[7])
        s.fill(SIN[7])
        for k in range(6, -1, -1):
            np.multiply(c, z, out=c)
            np.add(c, COS[k], out=c)
            np.multiply(s, z, out=s)
            np.add(s, SIN[k], out=s)
        np.multiply(c, w, out=c)  # chi^2 c
        np.multiply(w, chi, out=w)
        np.multiply(z, s, out=slope)
        np.multiply(s, w, out=s)  # chi^3 s

    def residual() -> None:
        np.multiply(sigma, c, out=f)
        np.multiply(beta, s, out=w)
        np.add(f, w, out=f)
        np.multiply(size, chi, out=w)
        np.add(f, w, out=f)
        np.subtract(f, target, out=f)

    for _ in range(5):
        series()
        residual()
        np.subtract(1.0, slope, out=slope)
        np.multiply(slope, chi, out=slope)
        np.multiply(slope, sigma, out=slope)
        np.multiply(beta, c, out=w)
        np.add(slope, w, out=slope)
        np.add(slope, size, out=slope)
        np.divide(f, slope, out=f)
        np.subtract(chi, f, out=chi)
    series()
    residual()
    if float(np.abs(z).max()) > 4.0 or float(np.abs(f).max()) > 1e-9:
        raise ValueError("the series is out of range or the iteration did not converge")
    np.divide(c, size, out=c)
    np.subtract(1.0, c, out=c)
    np.divide(s, sm, out=s)
    np.subtract(dt[None, :], s, out=s)
    out = np.empty((*chi.shape, 3))
    for k in range(3):
        np.multiply(c, r0[:, k, None], out=w)
        np.multiply(s, v0[:, k, None], out=f)
        np.add(w, f, out=out[..., k])
    return out


def numpy_forms() -> dict[str, Any]:
    names, extra = ("stumpff", "kepler"), {"GM_SUN": tp.pm.GM_SUN}
    retained = tp.pm.functions(tp.pm.TESS / "blind_s19_cross_data.py", names, extra)["kepler"]
    r, v, t = tp.members(2000)
    want = retained(r, v, t)
    out: dict[str, Any] = {"pressure": pressure(), "error_px": tp.error_px(lean_kepler(r, v, t), want)}
    for block in (50, 250, 2000):
        for name, solve in (("retained", retained), ("lean", lean_kepler)):

            def call(solve: Callable[..., np.ndarray] = solve, block: int = block) -> None:
                for i in range(0, 2000, block):
                    solve(r[i : i + block], v[i : i + block], t)

            call()
            rates, cpu, faults = [], [], []
            for _ in range(5):
                before, begin = resource.getrusage(resource.RUSAGE_SELF), time.perf_counter()
                call()
                wall, after = time.perf_counter() - begin, resource.getrusage(resource.RUSAGE_SELF)
                rates.append(2000 * tp.EPOCHS / wall)
                cpu.append(after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime)
                faults.append(after.ru_minflt - before.ru_minflt)
            out[f"{name}_{block}"] = {
                "solves_per_s": statistics.median(rates),
                "solves_per_cpu_s": 2000 * tp.EPOCHS / statistics.median(cpu),
                "page_faults": statistics.median(faults),
            }
    return out


def numba_schedules() -> dict[str, Any]:
    import numba

    solve = tp.numba_solver()
    r, v, t = tp.members(60000)
    solve(r[:200], v[:200], t, tp.pm.GM_SUN)
    readings: dict[str, list[float]] = {}
    waits = [pressure()]
    for _ in range(7):
        for threads in (6, 12):
            numba.set_num_threads(threads)
            for name, size in (("equal_shares", 0), ("blocks_of_250", 250)):
                with numba.parallel_chunksize(size):
                    begin = time.perf_counter()
                    solve(r, v, t, tp.pm.GM_SUN)
                rate = 60000 * tp.EPOCHS / (time.perf_counter() - begin)
                readings.setdefault(f"{name}_{threads}", []).append(rate)
        waits.append(pressure())
    rates = {k: {"median": statistics.median(x), "lowest": min(x), "highest": max(x)} for k, x in readings.items()}
    return {"solves_per_s": rates, "pressure": waits}


def vector_solver() -> Callable[..., np.ndarray]:
    """The lean solver compiled with the epochs as the inner loop, which lets the compiler use the vector unit."""
    import numba

    c0, c1, c2, c3, c4, c5, c6, c7 = COS
    s0, s1, s2, s3, s4, s5, s6, s7 = SIN

    @numba.njit(parallel=True, nogil=True, error_model="numpy")
    def solve(r: np.ndarray, v: np.ndarray, t: np.ndarray, gm: float) -> np.ndarray:
        m = len(t)
        out = np.empty((len(r), m, 3))
        sm = math.sqrt(gm)
        for i in numba.prange(len(r)):
            x, y, w = r[i]
            a, b, d = v[i]
            size = math.sqrt(x * x + y * y + w * w)
            alpha, sigma = 2.0 / size - (a * a + b * b + d * d) / gm, (x * a + y * b + w * d) / sm
            beta = 1.0 - alpha * size
            chi = np.empty(m)
            for j in range(m):
                chi[j] = sm * t[j] / size
            for _ in range(5):
                for j in range(m):
                    h = chi[j]
                    q = h * h
                    z = alpha * q
                    c = ((((((c7 * z + c6) * z + c5) * z + c4) * z + c3) * z + c2) * z + c1) * z + c0
                    s = ((((((s7 * z + s6) * z + s5) * z + s4) * z + s3) * z + s2) * z + s1) * z + s0
                    f = sigma * q * c + beta * q * h * s + size * h - sm * t[j]
                    chi[j] = h - f / (sigma * h * (1.0 - z * s) + beta * q * c + size)
            for j in range(m):
                h = chi[j]
                q = h * h
                z = alpha * q
                c = ((((((c7 * z + c6) * z + c5) * z + c4) * z + c3) * z + c2) * z + c1) * z + c0
                s = ((((((s7 * z + s6) * z + s5) * z + s4) * z + s3) * z + s2) * z + s1) * z + s0
                f = 1.0 - q * c / size
                g = t[j] - q * h * s / sm
                out[i, j, 0] = f * x + g * a
                out[i, j, 1] = f * y + g * b
                out[i, j, 2] = f * w + g * d
        return out

    return solve


def compiled() -> dict[str, Any]:
    import numba

    r, v, t = tp.members(20000)
    plain, vector = tp.numba_solver(), vector_solver()
    want = plain(r[:2000], v[:2000], t, tp.pm.GM_SUN)
    out: dict[str, Any] = {
        "pressure": pressure(),
        "error_px": tp.error_px(vector(r[:2000], v[:2000], t, tp.pm.GM_SUN), want),
    }
    for threads in sorted({1, 6, min(12, os.cpu_count() or 1), min(16, os.cpu_count() or 1)}):
        numba.set_num_threads(threads)
        for name, solve in (("plain", plain), ("vector", vector)):
            rates = []
            for _ in range(7):
                with numba.parallel_chunksize(100):
                    begin = time.perf_counter()
                    solve(r, v, t, tp.pm.GM_SUN)
                rates.append(len(r) * tp.EPOCHS / (time.perf_counter() - begin))
            out[f"{name}_{threads}"] = {"solves_per_s": statistics.median(rates), "highest": max(rates)}
    return out


def batch(seconds: float) -> dict[str, float]:
    """Solve on 12 threads for some seconds and return the rate."""
    import numba

    solve = tp.numba_solver()
    r, v, t = tp.members(6000)
    numba.set_num_threads(min(12, os.cpu_count() or 1))
    solve(r[:200], v[:200], t, tp.pm.GM_SUN)
    print("ready", flush=True)
    done, begin = 0, time.perf_counter()
    while time.perf_counter() - begin < seconds:
        with numba.parallel_chunksize(100):
            solve(r, v, t, tp.pm.GM_SUN)
        done += len(r) * tp.EPOCHS
    return {"solves_per_s": done / (time.perf_counter() - begin)}


def foreground(seconds: float) -> dict[str, float]:
    """Wake every 16 ms, do about 2 ms of Python, and return how late each round finished."""
    late, mark, stop = [], time.perf_counter() + 0.016, time.perf_counter() + seconds
    while mark < stop:
        time.sleep(max(0.0, mark - time.perf_counter()))
        sum(i * i for i in range(30000))
        late.append((time.perf_counter() - mark) * 1e3)
        mark = max(mark + 0.016, time.perf_counter())
    late.sort()
    return {"median_ms": late[len(late) // 2], "p99_ms": late[int(0.99 * len(late))], "rounds": len(late)}


def fluid(rounds: int = 4) -> dict[str, Any]:
    me = [sys.executable, str(Path(__file__).resolve())]
    scope = ["systemd-run", "--user", "--scope", "--quiet", "nice", "-n", str(-os.nice(0))]
    seen: dict[str, dict[str, list[float]]] = {}

    def front() -> dict[str, float]:
        text = subprocess.run([*scope, *me, "foreground"], capture_output=True, text=True, check=True).stdout
        return json.loads(text)

    def keep(name: str, row: dict[str, float]) -> None:
        for key, value in row.items():
            seen.setdefault(name, {}).setdefault(key, []).append(value)

    for _ in range(rounds):
        keep("no_batch", {**front(), "pressure": pressure()})
        for name, prefix in SETTINGS.items():
            job = subprocess.Popen([*prefix, *me, "batch"], stdout=subprocess.PIPE, text=True)
            if job.stdout is None or job.stdout.readline().strip() != "ready":
                raise RuntimeError(f"the batch job of {name} did not start")
            row = front()
            text = job.communicate()[0]
            if job.returncode:
                raise RuntimeError(f"the batch job of {name} failed")
            keep(name, {**row, "batch_solves_per_s": json.loads(text)["solves_per_s"], "pressure": pressure()})
    medians = {n: {k: statistics.median(x) for k, x in row.items()} for n, row in seen.items()}
    return {"medians": medians, "readings": seen}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes: dict[str, Callable[[], Any]] = {
        "numba": numba_schedules,
        "numpy": numpy_forms,
        "fluid": fluid,
        "compiled": compiled,
        "batch": lambda: batch(11.0),
        "foreground": lambda: foreground(8.0),
    }
    parser.add_argument("mode", choices=modes)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = modes[args.mode]()
    if args.out:
        args.out.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
