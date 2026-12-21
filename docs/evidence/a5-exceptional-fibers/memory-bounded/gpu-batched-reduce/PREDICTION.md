# GPU closure products in engine v18: prediction

Recorded 2026-12-21, before any timed run of v18, at branch head d2e606ad6 plus this record.

Mechanism under test: `fiber_rank_v18.py --reduce-device gpu` replaces the two host products of the v17 batched closure,
the reduction of a batch against the basis panels and the panel rebuild after an insertion, with the three-plane INT8
product of `modular_echelon_gpu.GpuBatchedEchelon`. The residual echelon step (`rref_blocked`) and the panel bookkeeping
stay on the host. Each product uploads its operands as int32 and downloads the result, so every batch moves the whole
basis to the device once; `reduce_upload_bytes` in the record counts that traffic.

Observation that sets the size of the gain: at N = 16 the v17 closure of 1,944.1 s splits as reduce 1,148.9 s, rebuild
242.3 s, residual RREF 332.4 s and 220.5 s outside the three stages
(`../w8-nm-d5-n16-v17/README.md`); at N = 12 the 57.6 s closure splits as 17.7 s, 4.5 s, 18.1 s and 17.3 s
(`../w8-nm-d4-n12-v17-blocked/blocked-b8t1w.json`). The device can remove at most the reduce and rebuild shares.

Inputs: w8-nm.sing (p = 32009, sha256 585a946d...), the GPU venv on the compute workstation (Python 3.13, torch
2.14.1+cu130, CuPy 14.2.0, NumPy 2.5.5, SciPy 1.18.1, python-flint 0.9.0), RTX 4090 Laptop GPU (16 GiB), each run
under `a5-run --lease workstation`, launched only when no other process holds device memory.

- N = 12, d = 4: `--quotient --stream-products --echelon compact --chunk 64 --reduce-batch 2048 --residual-rref
  blocked`, 1 worker, 8 BLAS threads, 12 GB cap; first `--reduce-device cpu` (control), then `--reduce-device gpu`.
- N = 16, d = 5: v17's recorded acceptance command (`../w8-nm-d5-n16-v17/README.md`, k2 receipt sha256 6e464db6...,
  `--operator-cache-gb 6 --max-gb 12 --dense-tables-gb 0`), 4 workers, 2 OpenBLAS threads, 16 GB cap, with
  `--reduce-device gpu`.

Controls: the N = 12 cpu run of the same engine, venv and session; at N = 16 the retained v17 record (same host,
older venv, so its time is a reference, not a same-session control).

Predicted:
- P1 exactness: every rank equals the retained records: r_12 = 1,644 with rank_W 2772/2729/2757/2757 and r_N
  425/415/402/402; r_16 = 4116 with rank_W 15364/15264/15315/15315 and r_N 1017/1005/1047/1047.
- P2 N = 12 time: gpu closure at most 45 s, and below the cpu control's closure.
- P3 N = 16 time: gpu closure at most 700 s against v17's 1,944.1 s, assuming the device takes reduce and rebuild from
  1,391 s to about 150 s (products near 10 times faster plus an upload of the basis per batch).
- P4 memory: peak RSS at N = 16 at most 8 GiB (v17: 4.91 GiB).

Counts against: any rank that differs stops the device route (P1). A gpu closure at or above the cpu control at N = 12,
or at or above 1,944 s at N = 16, refutes the gain. A closure between 700 s and 1,944 s at N = 16 refutes P3 and leaves
a smaller gain to explain through the stage split and `reduce_upload_bytes`.
