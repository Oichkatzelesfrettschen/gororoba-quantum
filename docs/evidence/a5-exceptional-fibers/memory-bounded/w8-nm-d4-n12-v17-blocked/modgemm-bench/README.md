# Exact mod-p GEMM backends on the compute workstation

p = 32009, 2026-12-20, through `a5-run --lease workstation` at 16 GB or below. A benchmark agent wrote the files. Its
predictions (`predictions.txt`) are stamped 01:19:41Z (`predictions.stamp`), before the first timed run. Hardware:
a 32-thread Ryzen 9 7945HX with OpenBLAS 0.3.34, and an RTX 4090 Laptop GPU under WSL, torch 2.15, CUDA 13.5.
`modgemm_bench.py --seed 20261220` produced `results.txt`, `results.json` and `cases.jsonl`. 20261220 is a hand-picked
integer from before the script declared its flag through `qrng_seeds`; a rerun of these inputs passes `--seed
repro:20261220`, and a new run takes a QRNG seed (`docs/notes/qrng/README.md`).

Every backend reproduced the int64 reference on all four shapes, plus 8 worst-case inputs at the digit extremes.
Seconds with resident data:

| Backend | 2048x4096x1024 | 245x2500x5100 | 2048x2048x5100 | 8192^3 |
|---|---:|---:|---:|---:|
| int8 x4, B digits column-major (eager torch) | 0.0015 | 0.0027 | 0.0032 | 0.0450 |
| int8 fused, `DeviceArithmetic.mm` (modular_echelon.py) | 0.0015 | 0.0010 | 0.0035 | 0.0824 |
| fp16 limbs (fp32 output) | 0.0030 | 0.0055 | 0.0161 | 0.3790 |
| GPU float64 | 0.0279 | 0.0116 | 0.0701 | 1.7647 |
| CPU float64, 32 threads | 0.0409 | 0.0217 | 0.0899 | 1.8743 |
| CPU float64, 8 threads | 0.0415 | 0.0191 | 0.1075 | 2.4317 |

Outcomes:
- **A1 held:** int8 tensor cores are the fastest on the three large shapes, 26.9x to 41.6x the 32-thread CPU.
- **A2 failed:** GPU float64 also beats the CPU. The GEMM stages tie, and the CPU loses on NumPy's mod-p pass, which
  takes 7 to 24 percent of its time.
- **A3 held in part:** host-device copies are 83 percent of the GPU's end-to-end time on the skinny 245x2500x5100
  shape (5.9 ms), and the GPU still beats the CPU's 19.1 ms at its best thread count.
- **Exactness of fp16 and bf16 limbs:** exact only with `out_dtype=torch.float32`.
- **`DeviceArithmetic`:** stores B's digits row-major, so its four int8 products run near 60 TOPS against about
  300 TOPS for column-major digits. That gap is untested inside the module.

The agent's verdict "3-product int8 Karatsuba is infeasible at p = 32009" covers balanced digits only (minimum
digit-sum magnitude 177). The redundant base-128 split of `../prior-work-modular-gemm.md` keeps |h|, |l| and |h+l| at
or below 127. It was checked over all 32,009 centered residues, so a 3-product int8 form is open and untimed.
