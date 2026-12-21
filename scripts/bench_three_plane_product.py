"""Time the four-product and three-plane INT8 modular GEMMs on one CUDA device (PREDICTION.md, P3)."""

from __future__ import annotations

import argparse
import json
import platform
import time
from collections.abc import Callable

import numpy as np
import torch

import modular_echelon as me
import modular_echelon_gpu as mg


def best_of(fn: Callable[[], object], reps: int) -> float:
    fn()
    torch.cuda.synchronize()
    times = []
    for _ in range(reps):
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        fn()
        torch.cuda.synchronize()
        times.append(time.perf_counter() - t0)
    return min(times)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--p", type=int, default=32507)
    ap.add_argument("--n", type=int, default=8192)
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--seed", type=int, default=48017)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    x = torch.as_tensor(rng.integers(0, args.p, (args.n, args.n), dtype=np.int32), device="cuda")
    y = torch.as_tensor(rng.integers(0, args.p, (args.n, args.n), dtype=np.int32), device="cuda")
    four, three = me.DeviceArithmetic.get(args.p), mg.DeviceArithmetic3.get(args.p)
    equal = bool(torch.equal(four.matmul(x, y), three.matmul(x, y)))
    t4 = best_of(lambda: four.matmul(x, y), args.reps)
    t3 = best_of(lambda: three.matmul(x, y), args.reps)
    print(
        json.dumps(
            {
                "device": torch.cuda.get_device_name(0),
                "torch": torch.__version__,
                "python": platform.python_version(),
                "p": args.p,
                "n": args.n,
                "reps": args.reps,
                "equal": equal,
                "four_s": round(t4, 5),
                "three_s": round(t3, 5),
                "ratio": round(t4 / t3, 4),
            }
        )
    )


if __name__ == "__main__":
    main()
