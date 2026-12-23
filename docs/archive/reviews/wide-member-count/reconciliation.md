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

## Second reader: OpenCode Go, subq-savant-1.4-free#high, on head 419217951

The reader had no shell and could not open the workspace guide; it read the files through its file tools.

| Finding | Disposition | Evidence and fix |
|---|---|---|
| F1. The continuum over plane ratio measures a thin admitted band, so the covering gap is expected | survives, fixed | Ratio 0.29 to 0.48 lattice-unit area on slabs 1 to 4; slab 5's planes (1, 0) and (-1, 0) hold 95,122 and 95,026 in-cube samples and admit none. The open item and the decomposition's scope now state the gap as expected and the covering count as unmeasured; the reader's 2.4 to 3.4 times more members is not adopted, since a finer lattice changes the per-point density and the count can move either way |
| F2. The C11 projection sum is 2.3e5 to 2.7e5 s | survives, fixed | 5.75e4 + 2.76e4 + 1.42e5 to 1.85e5; now 1.4 to 1.7 days |
| F3. Plane and continuum runs use different Halton point sets | refuted | Each estimate stands against an independent reference (plane against census draws, continuum against sizing.json), within its error; nesting would correlate the two, not remove a bias |
| F4. 4 KiB per member is a float32 size | survives, fixed | Both sizes and their per-SM member counts stated |
| F5. Zero-admit planes report zero error; "conservative" unsupported | survives, fixed | Rule-of-three bound of the eight empty slab 5 planes (2.2e6, 0.06 percent) added; the docstring states the error as the independent-point error, Halton gain unproven |
| F6. "Census count" names two numbers | survives, fixed | The results name admitted points (2.76e11) and members tested (2.05e11) |
| F7. Slab 6 lies outside every total | survives, fixed | Scope sentence with sizing.json's 5.4e9 |
| F8. Parker and Kavelaars citation unverified | refuted for identity, fixed for detail | doi:10.1086/652424 resolves to the paper (PASP, 2010) through OpenAlex; the volume and page, taken unverified from the survey, are dropped |

| Proposal | Disposition |
|---|---|
| P1. Overlap host and device | boundary: already in the fused record and the note (device terms 1.59e6 s, about 10 days) |
| P2. Tensor Chebyshev surrogate per tile | adopted as the tensor variant of C2 |
| P3. Clip the enumeration box to the cube's integer planes | boundary: `enumerate_slab` drops boxes outside the cube before splitting them; the gain is unmeasured and C1 replaces the recursion |
| P4. Bracket the exact admission by bisection | adopted as the variant of C9 |
| P5. Shared-memory tiled gather with sorted offsets | boundary: an open variant of the gather, which carries 2 to 3 percent of the total |
| P6. Importance-sampled member count | boundary: the reported errors already sit at 0.5 to 5 percent of each slab |
