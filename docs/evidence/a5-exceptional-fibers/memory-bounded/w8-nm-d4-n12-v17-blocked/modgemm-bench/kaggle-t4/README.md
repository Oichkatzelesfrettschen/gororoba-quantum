# Exact mod-p GEMM backends on a Kaggle T4: outcome

Case and prediction: [CASE.md](CASE.md), committed before the push. Kernel `modgemm-t4-20261220` version 1 ran
06:17Z to about 06:40Z on 2026-12-20 (one Tesla T4 of two, 70 W cap, driver 580.178.04; 4 vCPUs of a 2.0 GHz Xeon;
Python 3.13.16, numpy 2.1.3, OpenBLAS 0.3.27 through scipy-openblas). The retained run is
[`results/kaggle/2026-12-20T061711Z-modgemm-t4-20261220/`](../../../../../../../results/kaggle/2026-12-20T061711Z-modgemm-t4-20261220/), with its collect receipt; the record files are under
`results/kaggle/2026-12-20T061711Z-modgemm-t4-20261220/output/output/repo/docs/evidence/a5-exceptional-fibers/memory-bounded/w8-nm-d4-n12-v17-blocked/modgemm-bench/kaggle-t4/` (`results.txt`, `results.json`, `cases.jsonl`, `ref/*.json`,
`modes.json`, and `smoke/`). Every mode of the smoke pass and of the full pass exited 0.

| Prediction | Predicted | Measured | Verdict |
|---|---|---|---|
| 1. Cross-host references | `sha256_A`, `sha256_B`, `sha256_C` equal the workstation's | equal on all four shapes | held |
| 2. Exactness | every backend that runs is exact | exact on all four shapes and all 8 worst cases | held |
| 3. `gpu-int8x4-colB`, 8192^3 | 0.10 to 0.30 s | 0.1938 s (workstation 0.0450) | held |
| 4. `gpu-f64`, 8192^3 | 4 to 8 s | 4.486 s | held |
| 4. `cpu-f64-blas`, 4 threads, 8192^3 | 10 to 30 s | 9.789 s | missed by 2 percent (faster) |
| 5. `gpu-bf16-limbs` | error, or more than 5x fp16 | error: bf16 GEMM with fp32 output needs compute capability 8.0 | held |

Seconds with resident data, 8192^3: int8 x4 with column-major B digits 0.194, the int8 Karatsuba hybrid 0.593,
int8 x4 row-major 0.614, `DeviceArithmetic` fused int8 (`modular_echelon.py`) 0.629, fp16 limbs 0.946, fp32 limbs
1.595, GPU float64 4.486, CPU float64 at 4 threads 9.789.

## Decision

By the rule in CASE.md the T4 serves as overflow for the int8 reduce path: column-major int8 is exact and takes
0.194 s on 8192^3, below 0.5 s, about 0.23 of the workstation's rate. The engine's own path, `DeviceArithmetic`,
keeps B's digits row-major and takes 0.629 s, above the bar; on the T4 column-major digits are 3.2 times faster
(on the workstation 1.8 times), so the T4 route needs the column-major layout inside the module first. The 4-thread
CPU is 5.2 times slower than the workstation's 32 threads (1.8743 s), within the CPU-overflow bound of 10.
