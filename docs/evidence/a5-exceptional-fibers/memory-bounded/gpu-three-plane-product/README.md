# Three-plane INT8 modular product on the GPU: outcome

Prediction: [PREDICTION.md](PREDICTION.md), committed at c192e7d1b before any run. Run on 2026-12-21: the benchmark at 00859cc57
and the tests at 618012f9d, which changes only a test; raw outputs in [receipts/](receipts/) on the compute workstation:
NVIDIA GeForce RTX 4090 Laptop GPU (16 GiB, driver 621.47), Python 3.13.18, torch 2.14.1+cu130, CuPy 14.2.0,
python-flint 0.9.0, installed through uv from wheels.

| Claim | Predicted | Measured | Verdict |
|---|---|---|---|
| P1 exactness | products equal the exact integer product mod p; rref equals FLINT | `tests/test_modular_echelon_gpu.py`: 24 passed, none skipped (products for p in {3, 7, 251, 32,507} at k in {1, 17, 65,536, 70,001}, random and extreme operands; rref against `rref_flint` on three low-rank shapes at p = 251 and 32,507). `tests/test_modular_echelon.py` on the same device: all pass, 48 in both files | held |
| P2 guard | 32,749 refused, 32,507 accepted | 32,507 accepted; 32,531 (the smallest prime above 32,513), 32,749, 2 and 9 refused | held |
| P3 speed | four-product / three-plane time in [1.15, 1.40] at n = 8192 | 0.07591 s / 0.06014 s = 1.262 (best of 5); exploratory n = 16384: 0.71785 s / 0.5577 s = 1.287 (best of 3); both bit-equal to the four-product result | held |

Test defect found and fixed before the verdict: the first guard test accepted `THREE_PLANE_PMAX` = 32,513 itself,
which is composite (13 × 41 × 61), so `check_modulus` refused it. The prediction names 32,507; the test now checks
32,507 and 32,531 (618012f9d).

Mechanism of the gain: the GEMM count falls from four to three (a 1.33 bound), and the split kernel writes three planes
in place of two, so the measured 1.26 to 1.29 sits under the GEMM bound by the extra plane traffic.

Scope: the product alone. Elimination inherits `DeviceArithmetic` unchanged, and the fiber-rank reduce route
(`fiber_rank_v18.py`) is the next phase of the route.

Commands (workstation, worktree of this branch):

```sh
V=~/venvs/modular-echelon-gpu
"$V/bin/python" -m pytest -q -p no:cacheprovider -n 0 tests/test_modular_echelon_gpu.py tests/test_modular_echelon.py
PYTHONPATH=gororoba_quantum "$V/bin/python" scripts/bench_three_plane_product.py
PYTHONPATH=gororoba_quantum "$V/bin/python" scripts/bench_three_plane_product.py --n 16384 --reps 3
```
