#!/usr/bin/env python3
"""Measured peak rate of each ALU class of the local GPU: SIMT chains (alu_rates.cu) and tensor-core matrix products.

The SIMT part builds wide-fused-unit/alu_rates.cu with nvcc and runs it; each class (FP32, FP64, FP16x2 and BF16x2 FMA,
INT32 multiply-add, the SFU sine) runs CHAINS register chains a thread, calibrated to about --target seconds a run,
median of --runs. The tensor part times torch matrix products (FP16, BF16, TF32, FP32 without TF32, FP64, INT8 by
torch._int_mm and FP8 e4m3 by torch._scaled_mm where the device has them), median of --runs after a warm-up. The SM
clock, its maximum, power and temperature are read by nvidia-smi before and after, since a laptop GPU's clock moves
with heat. The whole suite takes about a minute.
"""

from __future__ import annotations

import argparse
import json
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "wide-fused-unit" / "alu_rates.cu"


def smi() -> dict[str, str]:
    fields = "clocks.sm,clocks.max.sm,clocks.mem,power.draw,temperature.gpu"
    out = subprocess.run(
        ["nvidia-smi", f"--query-gpu={fields}", "--format=csv,noheader,nounits", "-i", "0"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return dict(zip(fields.split(","), (v.strip() for v in out.split(",")), strict=True))


SIMT = ("fp32_fma", "fp32_fma_reg", "fp64_fma", "fp16x2_fma", "bf16x2_fma", "int32_imad", "sfu_sin")
# Operations per SM per clock at compute capability 8.9: results per clock per SM from the CUDA C++ Programming Guide
# 12.6, table "Throughput of Native Arithmetic Instructions", times the operations of one result (an FMA is two flops).
# BF16 has no row there. The measured rate over SMs x sampled clock is compared with it.
SM89_PER_CLOCK = {
    "fp32_fma": 128 * 2,
    "fp32_fma_reg": 128 * 2,
    "fp64_fma": 2 * 2,
    "fp16x2_fma": 128 * 2,
    "int32_imad": 64,
    "sfu_sin": 16,
}


SAMPLE_MS = 50


def smi_clock_cmd() -> list[str]:
    return ["nvidia-smi", "--query-gpu=clocks.sm", "--format=csv,noheader,nounits", "-i", "0", "-lms", str(SAMPLE_MS)]


def sampled_clock(cmd: list[str]) -> tuple[str, list[float]]:
    """Run cmd while nvidia-smi samples the SM clock every SAMPLE_MS ms; (stdout, MHz samples)."""
    smi_cmd = smi_clock_cmd()
    sampler = subprocess.Popen(smi_cmd, stdout=subprocess.PIPE, text=True)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    finally:
        sampler.terminate()
        samples, _ = sampler.communicate(timeout=10)
    return out, [float(v) for v in samples.split() if v.replace(".", "", 1).isdigit()]


def simt(nvcc: str, target: float, runs: int) -> list[dict]:
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "alu_rates"
        subprocess.run(
            [nvcc, "-O3", "-arch=native", "-allow-unsupported-compiler", "-o", str(exe), str(SOURCE)], check=True
        )
        for name in SIMT:
            out, mhz = sampled_clock([str(exe), str(target), str(runs), name])
            lines = [json.loads(line) for line in out.splitlines() if line.strip()]
            head, row = lines[0], lines[1]
            # The upper half of the samples falls inside the timed runs (the calibration and spin come first).
            busy = sorted(mhz)[len(mhz) // 2 :] or mhz
            row["sm_clock_mhz_median"] = statistics.median(busy) if busy else None
            row["sm_clock_samples"] = len(mhz)
            if row["sm_clock_mhz_median"]:
                row["per_sm_per_clock"] = row["per_s_median"] / (head["sms"] * row["sm_clock_mhz_median"] * 1e6)
                row["sm89_documented_per_clock"] = SM89_PER_CLOCK.get(name)
            rows.append(row)
    return rows


def tensor(runs: int, int8_reps: int = 20) -> list[dict]:
    import torch

    dev = torch.device("cuda")
    rows = []

    sms = torch.cuda.get_device_properties(0).multi_processor_count
    smi_cmd = smi_clock_cmd()

    def timed(name, unit, ops, fn):
        try:
            fn()
        except (RuntimeError, TypeError, AttributeError, ImportError) as err:
            rows.append({"op": name, "unavailable": str(err).splitlines()[0][:200]})
            return
        torch.cuda.synchronize()
        sampler = subprocess.Popen(smi_cmd, stdout=subprocess.PIPE, text=True)
        s = []
        try:
            for _ in range(runs):
                e0, e1 = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
                e0.record()
                fn()
                e1.record()
                torch.cuda.synchronize()
                s.append(e0.elapsed_time(e1) * 1e-3)
        finally:
            sampler.terminate()
            samples, _ = sampler.communicate(timeout=10)
        mhz = [float(v) for v in samples.split() if v.replace(".", "", 1).isdigit()]
        s.sort()
        med = statistics.median(s)
        clock = statistics.median(mhz) if mhz else None
        rows.append(
            {"op": name, "unit": unit, "per_s_median": ops / med, "per_s_min": ops / s[-1], "per_s_max": ops / s[0]}
            | {"seconds_median": med, "runs": runs, "sm_clock_mhz_median": clock, "sm_clock_samples": len(mhz)}
            | ({"per_sm_per_clock": ops / med / (sms * clock * 1e6)} if clock else {})
        )

    def mm(dtype, n, reps, tf32=False):
        a, b = torch.randn(n, n, device=dev).to(dtype), torch.randn(n, n, device=dev).to(dtype)

        def fn():
            torch.backends.cuda.matmul.allow_tf32 = tf32
            for _ in range(reps):
                torch.mm(a, b)

        return fn, 2.0 * n**3 * reps

    for name, dtype, n, reps, tf32 in (
        ("tensor_fp16", torch.float16, 8192, 20, False),
        ("tensor_bf16", torch.bfloat16, 8192, 20, False),
        ("tensor_tf32", torch.float32, 8192, 10, True),
        ("matmul_fp32", torch.float32, 8192, 4, False),
        ("matmul_fp64", torch.float64, 4096, 1, False),
    ):
        fn, ops = mm(dtype, n, reps, tf32)
        timed(name, "flop", ops, fn)
    torch.backends.cuda.matmul.allow_tf32 = False

    def fp16_accumulate(n=8192, reps=20):
        # cuBLAS gemmEx with FP16 inputs and output and CUBLAS_COMPUTE_16F (64); torch.mm accumulates FP16 in FP32.
        import cupy as cp
        import numpy as np
        from cupy.cuda import cublas

        h = cp.cuda.device.get_cublas_handle()
        a = cp.random.standard_normal((n, n), dtype=cp.float32).astype(cp.float16)
        b = cp.random.standard_normal((n, n), dtype=cp.float32).astype(cp.float16)
        c = cp.empty((n, n), dtype=cp.float16)
        alpha, beta = np.array(1.0, np.float16), np.array(0.0, np.float16)

        def fn():
            for _ in range(reps):
                cublas.gemmEx(
                    h, 0, 0, n, n, n, alpha.ctypes.data, a.data.ptr, 2, n, b.data.ptr, 2, n, beta.ctypes.data,
                    c.data.ptr, 2, n, 64, -1,
                )  # fmt: skip

        return fn, 2.0 * n**3 * reps

    try:
        fn16, ops16 = fp16_accumulate()
        timed("tensor_fp16_acc16", "flop", ops16, fn16)
    except ImportError as err:
        rows.append({"op": "tensor_fp16_acc16", "unavailable": str(err)[:200]})

    n = 8192
    ai = torch.randint(-64, 64, (n, n), device=dev, dtype=torch.int8)
    bi = torch.randint(-64, 64, (n, n), device=dev, dtype=torch.int8)

    def int8_products():
        # Each product is dropped as the next starts, so one output stays resident, as in the floating-point rows.
        for _ in range(int8_reps):
            torch._int_mm(ai, bi)

    timed("tensor_int8", "op", 2.0 * n**3 * int8_reps, int8_products)
    if hasattr(torch, "float8_e4m3fn"):
        a8 = torch.randn(n, n, device=dev).to(torch.float8_e4m3fn)
        b8 = torch.randn(n, n, device=dev).to(torch.float8_e4m3fn).t()
        one = torch.ones((), device=dev)

        def fp8_products():
            for _ in range(20):
                torch._scaled_mm(a8, b8, scale_a=one, scale_b=one, out_dtype=torch.bfloat16)

        timed("tensor_fp8_e4m3", "flop", 2.0 * n**3 * 20, fp8_products)
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--target", type=float, default=0.25, help="seconds of one timed SIMT run")
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--int8-reps", type=int, default=20, help="8-bit integer products in one timed tensor run")
    ap.add_argument("--nvcc", default=shutil.which("nvcc") or "/opt/cuda/bin/nvcc")
    ap.add_argument("--sample-ms", type=int, default=50, help="nvidia-smi SM clock sampling interval")
    a = ap.parse_args(argv)
    if a.sample_ms < 1:
        ap.error("--sample-ms must be positive")
    global SAMPLE_MS
    SAMPLE_MS = a.sample_ms
    if a.out.exists():
        ap.error(f"{a.out} exists")
    import torch

    started = time.time()
    before = smi()
    rows = simt(a.nvcc, a.target, a.runs)
    rows += tensor(a.runs, a.int8_reps)
    after = smi()
    record = {
        "device": torch.cuda.get_device_name(),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "source": "wide-fused-unit/alu_rates.cu",
        "sample_ms": SAMPLE_MS,
        "nvidia_smi_before": before,
        "nvidia_smi_after": after,
        "rates": rows,
        "seconds": round(time.time() - started, 1),
    }
    a.out.write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
