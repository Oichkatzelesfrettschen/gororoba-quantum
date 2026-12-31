"""Time the orbit solver and the Holm check of the TESS record in several forms, with their errors.

    throughput.py holm-statsmodels|holm|kepler|matrix|record-run [--out FILE] [--pair-threads N]

PREDICTIONS.md beside this file states the claim and the thresholds. Card modes run under the shared card lock.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "propagator-models"))
import propagator_models as pm  # noqa: E402

ALPHA = 0.05
EPOCHS = 400
THREADS = 6
ROUNDS = 15
MEMBER_STEPS = np.array([0.8566748838545, 0.733891856627, 0.6287067210378, 0.5385972572236])
KERNEL = """
template <typename T> __device__ __forceinline__ void stumpff(T z, T &c, T &s) {
  c = T(1.0 / 20922789888000.0); s = T(1.0 / 355687428096000.0);
  const T cf[7] = {T(-1.0/87178291200.0), T(1.0/479001600.0), T(-1.0/3628800.0), T(1.0/40320.0),
                   T(-1.0/720.0), T(1.0/24.0), T(-0.5)};
  const T sf[7] = {T(-1.0/1307674368000.0), T(1.0/6227020800.0), T(-1.0/39916800.0), T(1.0/362880.0),
                   T(-1.0/5040.0), T(1.0/120.0), T(-1.0/6.0)};
  c = -c; s = -s;
  for (int k = 0; k < 7; ++k) { c = c * z - cf[k]; s = s * z - sf[k]; }
}
template <typename T> __global__ void solve(const T *r, const T *v, const T *t, T *out, long n, long m, double gmd) {
  long id = blockIdx.x * (long)blockDim.x + threadIdx.x;
  long total = n * m;
  const T gm = T(gmd), sm = sqrt(gm);
  for (; id < total; id += (long)gridDim.x * blockDim.x) {
    long i = id / m, j = id % m;
    T x = r[3*i], y = r[3*i+1], w = r[3*i+2], a = v[3*i], b = v[3*i+1], d = v[3*i+2];
    T size = sqrt(x*x + y*y + w*w), alpha = T(2) / size - (a*a + b*b + d*d) / gm, sigma = (x*a + y*b + w*d) / sm;
    T target = sm * t[j], chi = target / size, c, s, beta = T(1) - alpha * size;
    for (int k = 0; k < 5; ++k) {
      T z = alpha * chi * chi; stumpff<T>(z, c, s);
      T f = sigma * chi * chi * c + beta * chi * chi * chi * s + size * chi - target;
      chi -= f / (sigma * chi * (T(1) - z * s) + beta * chi * chi * c + size);
    }
    stumpff<T>(alpha * chi * chi, c, s);
    T f = T(1) - chi * chi * c / size, g = t[j] - chi * chi * chi * s / sm;
    out[3*id] = f*x + g*a; out[3*id+1] = f*y + g*b; out[3*id+2] = f*w + g*d;
  }
}
"""


def median_time(call: Callable[[], Any], repeats: int = 3) -> tuple[float, float]:
    """Seconds of the first call and the median of the later ones."""
    begin = time.perf_counter()
    call()
    first, later = time.perf_counter() - begin, []
    for _ in range(repeats):
        begin = time.perf_counter()
        call()
        later.append(time.perf_counter() - begin)
    return first, statistics.median(later)


def families(count: int = 3000, size: int = 12) -> np.ndarray:
    """Fixed p-values with ties, zeros and values at the thresholds; no random draw is needed for a timing."""
    grid = np.modf(np.arange(1, count * size + 1) * 0.6180339887498949)[0].reshape(count, size) ** 4
    grid[::7, 3], grid[::11, 5], grid[::5, 1] = 0.0, ALPHA / size, 0.01
    return grid


def holm_batch(p: np.ndarray, alpha: float = ALPHA) -> np.ndarray:
    order = np.argsort(p, axis=1, kind="stable")
    passed = np.take_along_axis(p, order, 1) <= alpha / np.arange(p.shape[1], 0, -1)
    out = np.empty_like(passed)
    np.put_along_axis(out, order, np.logical_and.accumulate(passed, axis=1), 1)
    return out


def holm() -> dict[str, Any]:
    sys.path.insert(0, str(pm.ROOT / "gororoba_quantum"))
    import et_statistics

    p = families()
    lists = p.tolist()
    loop = [et_statistics.holm(row, ALPHA) for row in lists]
    if not np.array_equal(np.array(loop), holm_batch(p)):
        raise ValueError("the batched Holm differs from the retained function")
    return {
        "families": len(p),
        "retained_function_s": median_time(lambda: [et_statistics.holm(row, ALPHA) for row in lists])[1],
        "numpy_batch_s": median_time(lambda: holm_batch(p))[1],
    }


def holm_statsmodels() -> dict[str, Any]:
    from statsmodels.stats.multitest import multipletests

    p = families()[:60]
    got = np.array([multipletests(row, ALPHA, method="holm")[0] for row in p])
    if not np.array_equal(got, holm_batch(p)):
        raise ValueError("statsmodels and the batched Holm differ")
    seconds = median_time(lambda: [multipletests(row, ALPHA, method="holm") for row in p])[1]
    return {"families_timed": len(p), "seconds_per_family": seconds / len(p)}


def members(count: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """States spread over the CCD 4 box by a fixed sequence, and epochs through sectors 59 and 73."""
    c = 2 * np.modf(np.arange(1, count + 1)[:, None] * MEMBER_STEPS)[0] - 1
    n, east, north = pm.basis(*pm.FIELD)
    distance = 33.075 + 1.575 * c[:, :1]
    step = pm.PIXEL * distance / 24.97
    r = np.array([0.2, 0.9, 0.38]) + distance * n
    v = (3.498489e-3 + 0.5 * c[:, 1:2] * step) * east + (1.345573e-4 + 0.5 * c[:, 2:3] * step) * north
    room = 2 * pm.GM_SUN / np.linalg.norm(r, axis=1) - (v * v).sum(1)
    v = v + (0.9 * c[:, 3] * np.sqrt(np.maximum(room, 0)))[:, None] * n
    t = np.concatenate([np.linspace(1081.4, 1108.0, EPOCHS // 2), np.linspace(1457.0, 1483.9, EPOCHS // 2)])
    return r, v, t


def numba_solver() -> Callable[..., np.ndarray]:
    import numba

    @numba.njit(parallel=True, nogil=True, cache=False)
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
                        tc *= -z / ((2 * m + 3) * (2 * m + 4))
                        ts *= -z / ((2 * m + 4) * (2 * m + 5))
                    if k == 5:
                        break
                    f = sigma * chi * chi * c + beta * chi**3 * s + size * chi - target
                    chi -= f / (sigma * chi * (1.0 - z * s) + beta * chi * chi * c + size)
                f, g = 1.0 - chi * chi * c / size, t[j] - chi**3 * s / sm
                out[i, j, 0], out[i, j, 1], out[i, j, 2] = f * x + g * a, f * y + g * b, f * w + g * d
        return out

    numba.set_num_threads(min(THREADS, numba.get_num_threads()))
    return solve


def error_px(got: np.ndarray, want: np.ndarray) -> float:
    return float((np.linalg.norm(got - want, axis=-1) / np.linalg.norm(want, axis=-1)).max() / pm.PIXEL)


def kepler(pair_threads: int = THREADS) -> dict[str, Any]:
    import cupy as cp

    retained = pm.functions(pm.TESS / "blind_s19_cross_data.py", ("stumpff", "kepler"), {"GM_SUN": pm.GM_SUN})["kepler"]
    small, large = 2000, 60000
    r, v, t = members(large)
    chunk = 500

    def by_numpy(count: int) -> np.ndarray:
        return np.concatenate([retained(r[i : i + chunk], v[i : i + chunk], t) for i in range(0, count, chunk)])

    want = by_numpy(small)
    rows: dict[str, dict[str, float]] = {}

    def record(name: str, count: int, call: Callable[[], Any], got: np.ndarray) -> None:
        first, later = median_time(call)
        rows[name] = {
            "solves_per_s": count * EPOCHS / later,
            "first_call_extra_s": first - later,
            "error_px": error_px(got, want),
        }

    record("numpy_1_thread", small, lambda: by_numpy(small), want)
    solve = numba_solver()
    warm = solve(r[:small], v[:small], t, pm.GM_SUN)
    import numba

    for threads in sorted({1, 6, 12, pair_threads}):
        numba.set_num_threads(threads)
        record(f"numba_{threads}_threads", large, lambda: solve(r, v, t, pm.GM_SUN), warm)
    module = cp.RawModule(code=KERNEL, name_expressions=["solve<double>", "solve<float>"], options=("-std=c++17",))

    def on_card(kind: str, count: int) -> tuple[Callable[[], Any], Any]:
        dtype = np.float64 if kind == "double" else np.float32
        rc, vc, tc = (cp.asarray(x, dtype=dtype) for x in (r[:count], v[:count], t))
        out = cp.empty((count, EPOCHS, 3), dtype=dtype)
        kernel = module.get_function(f"solve<{kind}>")
        total = count * EPOCHS
        grid = min((total + 255) // 256, 65536)

        def call() -> None:
            kernel((grid,), (256,), (rc, vc, tc, out, np.int64(count), np.int64(EPOCHS), np.float64(pm.GM_SUN)))
            cp.cuda.get_current_stream().synchronize()

        return call, out

    for kind in ("double", "float"):
        call, out = on_card(kind, large)
        call()
        record(f"cuda_{kind}", large, call, cp.asnumpy(out[:small]).astype(float))
    # CPU and card on one double-precision job, split by their measured rates; the card's part stays on the card.
    numba.set_num_threads(THREADS)
    card, host = rows["cuda_double"]["solves_per_s"], rows[f"numba_{pair_threads}_threads"]["solves_per_s"]
    share = card / (card + host)
    cut = int(large * share)
    call, out = on_card("double", cut)

    used: list[int] = []
    card_part: list[float] = []

    def host_part() -> None:
        # Numba keeps the thread limit per calling thread, so the limit set above does not reach this one.
        numba.set_num_threads(pair_threads)
        used.append(numba.get_num_threads())
        solve(r[cut:], v[cut:], t, pm.GM_SUN)

    def both() -> None:
        worker = threading.Thread(target=host_part)
        worker.start()
        begin = time.perf_counter()
        call()
        card_part.append(time.perf_counter() - begin)
        worker.join()

    both()
    record(f"cuda_double_and_numba_{pair_threads}", large, both, cp.asnumpy(out[:small]))
    # The card alone and the pair in turn on the same members, so both meet the same clock of the card.
    alone, _ = on_card("double", large)
    alone(), both()
    turns: dict[str, list[float]] = {"card_alone_s": [], "pair_s": []}
    card_part.clear()
    for _ in range(ROUNDS):
        for name, run in (("card_alone_s", alone), ("pair_s", both)):
            begin = time.perf_counter()
            run()
            turns[name].append(time.perf_counter() - begin)
    if set(used) != {pair_threads}:
        raise RuntimeError(f"the processor part ran on {sorted(set(used))} threads")
    return {
        "rows": rows,
        "card_share": share,
        "combined_threads": pair_threads,
        "in_turn": {**turns, "card_part_of_pair_s": card_part},
        "load": os.getloadavg()[0],
    }


def matrix() -> dict[str, Any]:
    """The tracks as coefficients times a basis over the epochs, multiplied on the card at three precisions."""
    import torch

    r, v, t = members(200000)
    solve = numba_solver()
    n, east, north = pm.basis(*pm.FIELD)

    def tracks(a: int, b: int) -> np.ndarray:
        p = solve(r[a:b], v[a:b], t, pm.GM_SUN)
        return np.concatenate([p @ east / (p @ n), p @ north / (p @ n)], 1) / pm.PIXEL

    sample = tracks(0, 4000)
    center = sample.mean(0)
    basis = np.linalg.svd(sample - center, full_matrices=False)[2]
    fresh = tracks(4000, 8000) - center
    rank = next(k for k in range(1, 40) if np.abs(fresh - fresh @ basis[:k].T @ basis[:k]).max() < 1e-3)
    full = np.concatenate([tracks(a, a + 20000) for a in range(0, len(r), 20000)]) - center
    coefficients, basis = full @ basis[:rank].T, basis[:rank]
    out: dict[str, Any] = {"rank_for_0.001_px": rank, "largest_offset_px": float(np.abs(full).max())}
    for name, dtype in (("double", torch.float64), ("single", torch.float32), ("half", torch.float16)):
        a = torch.as_tensor(coefficients, dtype=dtype, device="cuda")
        b = torch.as_tensor(basis, dtype=dtype, device="cuda")
        target = torch.empty((len(a), 2 * EPOCHS), dtype=dtype, device="cuda")

        def call(a: Any = a, b: Any = b, target: Any = target) -> None:
            torch.matmul(a, b, out=target)
            torch.cuda.synchronize()

        seconds = median_time(call, 9)[1]
        got = target[:8000].double().cpu().numpy()
        out[name] = {"values_per_s": target.numel() / seconds, "error_px": float(np.abs(got - full[:8000]).max())}
        del a, b, target
    return out


def record_run() -> dict[str, Any]:
    """Wall seconds of the record run of ../propagator-models for 1, 3 and 6 workers, in turn, three times."""
    kernel = os.environ["DE440S"]
    folder = HERE.parent / "propagator-models"
    seen: dict[str, list[float]] = {"1": [], "3": [], "6": []}
    for _ in range(3):
        for workers, times in seen.items():
            with tempfile.TemporaryDirectory() as scratch:
                out = Path(scratch, "out.json")
                command = [sys.executable, str(folder / "propagator_models.py"), "run", "--kernel", kernel]
                command += ["--horizons", str(folder / "horizons"), "--out", str(out)]
                begin = time.perf_counter()
                subprocess.run(
                    command, check=True, capture_output=True, env={**os.environ, "GOROROBA_WORKERS": workers}
                )
                times.append(time.perf_counter() - begin)
                if out.read_bytes() != (folder / "propagator-models.json").read_bytes():
                    raise ValueError("the record run gives other bytes")
    return {"seconds": seen, "medians": {k: statistics.median(x) for k, x in seen.items()}, "load": os.getloadavg()[0]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes = {
        "holm-statsmodels": holm_statsmodels,
        "holm": holm,
        "kepler": kepler,
        "matrix": matrix,
        "record-run": record_run,
    }
    parser.add_argument("mode", choices=modes)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--pair-threads", type=int, default=THREADS, help="threads of the processor part (kepler)")
    args = parser.parse_args()
    got = kepler(args.pair_threads) if args.mode == "kepler" else modes[args.mode]()
    text = json.dumps(got, indent=1, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
