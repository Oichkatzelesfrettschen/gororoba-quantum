# Three-plane INT8 modular product on the GPU: prediction

Recorded 2026-12-21T05:50:41Z, before any run, at gororoba-quantum main c97000202, as the first phase of the GPU reduce route (the product).
The owner chose a successor module (2026-12-21), so `modular_echelon.py` and `modular_echelon_compact.py` keep their
pinned bytes and the new product lives in `gororoba_quantum/modular_echelon_gpu.py`.

Mechanism. `DeviceArithmetic` splits each balanced residue into two base-256 digits and runs four INT8 products. The
successor splits v = 128 h + l (h = floor(v / 128) and l = v - 128 h, moved to h + 1 and l - 128 when h + l > 127),
so h, l and s = h + l fit in INT8 for every |v| <= 16256, that is every p <= 32,513, and runs three products HH, LL,
SS with the cross term SS - HH - LL. An exhaustive check of the split (derivation, before this record) holds on all
32,507 balanced residues of p = 32,507 and fails on 118 residues of p = 32,749, so the successor refuses p > 32,513.

Inputs and control (compute workstation, RTX 4090 Laptop GPU, 16 GiB; torch 2.14.1 and CuPy 14.2.0 as the design
note pins, installed through uv): the four-product `DeviceArithmetic.matmul` of the same prime on the same operands.

Predicted:
- P1, exactness: the three-plane product equals the exact integer product mod p for p in {3, 7, 251, 32,507} on random
  operands, on operands whose entries are all (p - 1) / 2 or all (p + 1) / 2 (the extreme balanced digits), at inner
  dimensions 1, 17, 65,536 (one chunk) and 70,001 (two chunks); and `DeviceArithmetic3.rref` equals
  `rref_flint` on random low-rank matrices.
- P2, guard: p = 32,749 is refused, and p = 32,507 is accepted.
- P3, speed: on 8192 x 8192 by 8192 x 8192 residues at p = 32,507, best of five after a warm-up, the four-product time
  divided by the three-plane time lies in [1.15, 1.40]. The INT8 GEMM work falls by a quarter, while the split writes
  three planes in place of two.

Counts against: any product or rref that differs from the exact value (a correctness failure, which stops the
module's use), a ratio below 1.10 (the three-plane form does not pay on this device), or a ratio above 1.45 (the
control is slower than its GEMM count explains, which would point at the measurement).
