#!/usr/bin/env python3
"""Per-clock rate of 8-bit integer and FP16 products at two sizes, one inside and one outside the L2 cache.

Usage: blind_s19_ccd3_int8_residency.py --out FILE [--sizes 2048 8192] [--seconds 2] [--runs 5]
Every row repeats one product for about the given time between two CUDA events; nvidia-smi samples the SM clock."""

from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
from pathlib import Path

SMI = ["nvidia-smi", "--query-gpu=clocks.sm", "--format=csv,noheader,nounits", "-i", "0", "-lms", "10"]


def row(torch, name: str, n: int, fn, seconds: float, runs: int) -> dict:
    def timed(reps: int) -> float:
        start, end = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        start.record()
        for _ in range(reps):
            fn()
        end.record()
        torch.cuda.synchronize()
        return start.elapsed_time(end) * 1e-3

    timed(20)
    reps = max(1, round(seconds / (timed(50) / 50)))
    sampler = subprocess.Popen(SMI, stdout=subprocess.PIPE, text=True)
    try:
        spans = sorted(timed(reps) for _ in range(runs))
    finally:
        sampler.terminate()
        text, _ = sampler.communicate(timeout=10)
    clocks = [float(v) for v in text.split() if v.replace(".", "", 1).isdigit()]
    if not clocks:
        raise RuntimeError("nvidia-smi gave no clock sample")
    sms = torch.cuda.get_device_properties(0).multi_processor_count
    clock, ops = statistics.median(clocks), 2.0 * n**3 * reps
    scale = ops / (sms * clock * 1e6)
    return {
        "op": name,
        "n": n,
        "reps": reps,
        "runs": runs,
        "seconds": spans,
        "sm_clock_mhz_median": clock,
        "sm_clock_mhz_range": [min(clocks), max(clocks)],
        "sm_clock_samples": len(clocks),
        "per_sm_per_clock": scale / statistics.median(spans),
        "per_sm_per_clock_range": [scale / spans[-1], scale / spans[0]],
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--sizes", type=int, nargs="+", default=[2048, 8192])
    parser.add_argument("--seconds", type=float, default=2.0)
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args(argv)
    import torch

    device, rows = torch.device("cuda"), []
    for n in args.sizes:
        a, b = (torch.randint(-64, 64, (n, n), device=device, dtype=torch.int8) for _ in range(2))
        rows.append(row(torch, "int8", n, lambda a=a, b=b: torch._int_mm(a, b), args.seconds, args.runs))
        a, b = a.to(torch.float16), b.to(torch.float16)
        rows.append(row(torch, "fp16", n, lambda a=a, b=b: torch.mm(a, b), args.seconds, args.runs))
    result = {
        "device": torch.cuda.get_device_name(),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "rows": rows,
    }
    args.out.write_text(json.dumps(result, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
