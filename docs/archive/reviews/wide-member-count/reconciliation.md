# Review reconciliation: wide member count and cost decomposition

Reader: agy, gemini-4-neon-low, sandboxed, on the brief beside this file, at commit 7d3c005b0. The run exited 5 because
another session's worktree creation wrote branch tracking entries to the shared git config during it; the state file
shows those entries alone. Raw report in the ignored local review directory.

## Findings against the targets

| Finding | Disposition | Evidence and fix |
|---|---|---|
| A1. The projection drops the 0.42 us of track setup that C2 and C3 leave | survives, fixed | The fused record separates 1.75 us into the bare 1.33 us and setup; the table splits the unit, C2 names it, C11 targets it, and the projection carries it |
| A2. C1's interval omits the six unit-cube bounds; slab 6 has no finite model | survives, fixed | `sample_slab` tests `(uu.abs() <= 1.0 + 1e-12)` before the prefilter; C1 now intersects those bounds and names slab 6 |
| A3. C4's traffic baseline is one float32 sector, not two float64 sectors; one thread cannot hold 1,001 values | survives, fixed | `loo_device` runs per sector in float64; the comparison is now 1,100 against 32 bytes (35 times), and the layout is one warp or 4 KiB of shared memory per member |
| A4. The projection takes the 0.39 ns gather unit, leaves C1's device scan out and assumes the 1.83 rate | survives, fixed | The projection carries 0.39 to 0.60 ns, states the row scan as left out and the rate as the merged scorer's measured ratio |
| A5. K1, K2 hold; K6 holds except Han et al. unverified | K1, K2 confirmed; K6 refuted for Han | The parent opened arXiv:2611.18452: about 11,500 velocities, local S/N from random paths within 50 px, H200, time-reversed control, Lambert linking |

## Proposals

| Proposal | Disposition |
|---|---|
| P1. Persistent kernel from row to maxima, early-exit admission | adopted as C11 (hypothesis, with its falsifier) |
| P2. Tile pass before the row starts | adopted into C1 |
| P3. Tile-centered affine prefilter | adopted as C9 |
| P4. Bin-outer gather and warp-per-member epilogue | the epilogue joins C4; the bin-outer order is an open variant of the gather, below the 2 to 3 percent the gather carries |
| P5. Float32 geometry with a float64 guard | adopted as C10; the 1:64 rate it stated from memory replaced by the measured 0.0235 matrix-product ratio on both cards |
