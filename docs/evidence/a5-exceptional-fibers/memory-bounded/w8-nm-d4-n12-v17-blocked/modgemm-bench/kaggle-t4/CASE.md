# Exact mod-p GEMM backends on a Kaggle T4: case and prediction

Written 2026-12-20, before the push; the commit that adds this file precedes the kernel run.

## Case

- **Question.** Can a free Kaggle T4 session take the v17 reduce path's exact int8 products when the compute
  workstation is busy, and at what rate against the RTX 4090 Laptop and a 4-core Kaggle CPU?
- **Why a run.** The rates come from vendor peaks alone; T4 (sm_75) has int8 and fp16 tensor cores, no bf16 tensor
  cores and a 1/32-rate float64 unit, and `torch._int_mm` on sm_75 is unmeasured here.
- **What runs.** `kaggle_modes.py --seed repro:20261220` drives `modgemm_bench.py` (unchanged) through env, ref,
  cpu (4 threads), gpu, cupy when CuPy imports, and merge, on the same four shapes and inputs as `../results.txt`.
- **Substrate.** One private batch kernel on `NvidiaTeslaT4`, pushed through `scripts/kaggle_run.py` with
  `--timeout 7200`. Free tier under the standing approval for Kaggle sessions below 12 hours and the owner's
  2026-12-20 approval of short, non-overlapping Kaggle items; the account showed 0.0 of 30 GPU hours used and no
  running kernel before the push.
- **Cost.** Expected 30 to 60 minutes of one GPU session, at most 2 hours by the timeout; no credits. The driver
  gives all modes 5,400 s (`--budget`), leaving the rest of the 7,200 s timeout to the kernel's setup, and writes
  `modes.json` after every mode.
- **What leaves the machine.** The bench, this driver, `modular_echelon.py`, `qrng_seeds.py` and the QRNG adapter
  scripts it imports, and the kernel files `kaggle_run.py` always bundles: public repository code, no data.

## Prediction

Estimates from vendor peak figures (exploratory, not measured): T4 about 130 int8 TOPS, 65 fp16 TFLOPS and 0.25
float64 TFLOPS at a 70 W cap.

1. **Cross-host reference.** The `sha256_C` of each of the four int64 references equals the workstation's in
   `../results.json` (`references`).
2. **Exactness.** Every backend that runs reproduces the reference on all four shapes and on the 8 worst-case inputs.
   A backend that errors counts as not run, not as inexact.
3. **int8.** `gpu-int8x4-colB` takes 0.10 to 0.30 s on 8192^3 (workstation 0.0450 s).
4. **float64.** `gpu-f64` takes 4 to 8 s on 8192^3; `cpu-f64-blas` at 4 threads takes 10 to 30 s.
5. **bf16.** `gpu-bf16-limbs` errors or runs more than 5 times slower than `gpu-fp16-limbs` on 8192^3.

Counts against: any inexact result from a backend that ran (prediction 2; that is a correctness finding and stops
use of the backend on this substrate), a reference digest that differs (prediction 1), or a timing outside its range.

## Decision rule

The T4 serves as overflow for the int8 reduce path when `gpu-int8x4-colB` is exact and takes at most 0.5 s on
8192^3 (at least 1/11 of the workstation rate). Otherwise Kaggle serves only CPU-side overflow, or none when the
4-thread CPU is more than 10 times slower than the workstation's 32 threads (1.8743 s).
