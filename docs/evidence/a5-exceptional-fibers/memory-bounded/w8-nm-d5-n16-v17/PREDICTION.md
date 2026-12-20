# W8 N=16 d=5 acceptance of engine v17: prediction

Recorded 2026-12-20T05:39:50Z, before the run, on the compute workstation (32 threads, WSL), at gororoba-quantum
main 080061b0b.

Inputs: the v14 acceptance case of `../w8-n16-acceptance.json` (header sha256 585a946d..., the same k2 receipt), run
with `fiber_rank_v17.py` and its defaults `--reduce-batch 2048 --residual-rref blocked`, every other argument as v14's
recorded command, 4 workers and 2 OpenBLAS threads as v14, through `a5-run --lease workstation` with a 16 GB cap
(v14 ran under MemoryMax=16G).

Control: v14 on the same case: r_16 = 4116, per-block rank_W 15364/15264/15315/15315 and r_N 1017/1005/1047/1047;
7,218 s total, 5,579 s closure, 5.03 GiB sampled peak RSS (on the build host, so host speeds differ).

Predicted:
- r_16 = 4116 and every per-block rank_W and r_N equal to v14's (the row space argument of PR 1312);
- closure at most 4,500 s, from the N = 12 ratio of 0.60 with margin for the inner tile cap COMPACT_INNER = 4096, which
  splits each reduce product at N = 16 (basis ranks near 15,300) into four inner tiles;
- peak RSS at most 8 GiB.

Counts against: any rank that differs (a correctness failure, which stops the engine's use), a closure above 5,579 s
(the speed claim fails at N = 16), or a peak above 12 GiB.
