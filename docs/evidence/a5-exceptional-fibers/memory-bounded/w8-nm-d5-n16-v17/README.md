# W8 N=16 d=5 acceptance of engine v17

Prediction: [PREDICTION.md](PREDICTION.md), recorded 2026-12-20T05:39:50Z before the run. Run 05:40:16Z to
06:31:23Z on the compute workstation through `a5-run v17-n16 16 --lease workstation` (16 GB cap), engine sha256
prefix 827fb147faf900c2, `--reduce-batch 2048 --residual-rref blocked`, 4 workers and 2 OpenBLAS threads; exit 0.
`w8-nm-d5-n16-v17.json` is the record and `w8-nm-d5-n16-v17.err` its progress log.

| Quantity | Prediction | v14 control (`../w8-n16-acceptance.json`) | v17 |
|---|---|---|---|
| r_16 | 4116 | 4116 | 4116 |
| rank_W per block | equal to v14 | 15364 / 15264 / 15315 / 15315 | 15364 / 15264 / 15315 / 15315 |
| r_N per block | equal to v14 | 1017 / 1005 / 1047 / 1047 | 1017 / 1005 / 1047 / 1047 |
| closure seconds | at most 4,500 | 5,579 | 1,944.1 |
| total seconds | - | 7,218 | 3,065.4 |
| peak RSS | at most 8 GiB | 5.03 GiB sampled | 4.91 GiB (a5-run, 5,144,500 kB) |

Every prediction held. The closure took 0.35 of v14's time (2.87 times faster), against 0.60 at N = 12; the
closure split as reduce 1,148.9 s, residual RREF 332.4 s and rebuild 242.3 s over 379 batches and 76,764 residual
rows, and reached its fixed point in 4 rounds (frontiers 8,255 to 18 to 1 to 0 on block 0). The 265 linear-algebra
checks passed.

Scope: one prime, one case, as v14. The v14 control ran on the build host and v17 on the workstation, so the
speed ratio mixes the engine change with the host difference; the ranks are host-independent.
