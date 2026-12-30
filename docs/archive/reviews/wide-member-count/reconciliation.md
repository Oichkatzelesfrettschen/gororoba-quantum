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
| P5. Shared-memory tiled gather with sorted offsets | deferred: the gather carries 2 percent of today's serial sum but a fifth to a third of the combined projection, so it is step 6 of the note's test order, after C4 and C11 |
| P6. Importance-sampled member count | boundary: the reported errors already sit at 0.5 to 5 percent of each slab |

## Owner-chosen further readers on head f1a2f6440: OpenCode Go beam-contributor (free) and deepseek-v4.1-flash (Go paid)

| Finding | Reader | Disposition | Evidence and fix |
|---|---|---|---|
| Gather unit applied to tested members at the e2e box's sector mix | DeepSeek F1 | survives, fixed | The box's 810,000 members split 623,497 both and 186,503 one-sector (e2e rerun JSON); the census's 2.05e11 hold 43 percent both. Per tested sector-member the gather is 0.22 ns, 6.5e4 s over 2.94e11, not 8.0e4; serial total 3.45e6 s |
| Leave-one-out unit is per member over both sectors and every chunk row | DeepSeek F1 | survives as a stated assumption | `loo_device` runs on all chunk rows; the box held no untested member, so the count of 2.05e11 assumes untested members drop before the step, now stated in the table |
| C2 predicted 0.18 us below the retained 0.42 us setup; C3's 1.0 us below 0.67 + 0.42 | DeepSeek F2 | survives, fixed | C2 predicts geometry at most 0.13 us (track unit 0.55); C3 geometry at most 0.67 us (track unit 1.1) |
| C3 understates the gain by skipping untested members (3.76 times) | DeepSeek F3 | not adopted, untested | Testedness depends on the track against the strip margin, so C3's prediction claims the half alone; a pre-track rule with a guard band could also drop members far off every strip, an open variant without a measured share |
| All-coarse branch returns the sample count, not one point | DeepSeek F4 | survives, fixed | `float(k)` became `float(k > 0)`; `tests/test_tess_blind_s19_ccd3_wide_member_count.py` fails before (10 against 1) and passes after; every retained slab has fine axes, so no retained number moves |
| C4's 0.3 ns sits above the 0.06 ns traffic floor | DeepSeek F5 | survives, clarified | The floor and the room the bound leaves are stated |
| Four empty corner planes of slab 5 left out of the bound; "six linear bounds" | DeepSeek F6 | survives, fixed | Twelve planes, 3.2e6, 0.09 percent; twelve half-spaces |
| The 0.83 two-GPU ratio is unverified | DeepSeek F7 | refuted | The narrow null shards ran 8,398 s and 10,088 s on 1,216 and 1,215 chunks (`blind-s19-ccd3-cross-sector-results.md`); now cited |
| Holman, Payne and Pal and Rice and Laughlin unverified | DeepSeek F7, Beam F5 | refuted | The parent opened both arXiv records (1910.06383, 2010.13791) before the first commit |
| Library availability unverified | Beam F1 | survives, fixed | cupy and numba appear in the python-libraries ledger; triton and islpy do not and are named as new dependencies |
| The copy rate is a float32 rate | Beam F2 | refuted | `copy_` moves bytes; the rate in bytes a second does not depend on the element type of a contiguous copy |
| The projection is stated as derived | Beam F3 | boundary | The section heading says inference, and the unmeasured two-GPU ratio and row scan are named; the new projection keeps both |
| plane_values assumes the lattice origin at the cube center | Beam F4 | refuted | The script maps n to u as `n @ G.T`, so n = 0 is u = 0, the cube center, by construction (`Lattice.unit` does the same) |
| 1.15e12 exact tests is a sampled estimate | Beam F6 | survives, fixed | Stated as the census's sampled estimate |

The projection after these fixes: 3.2e5 to 3.4e5 s (2.0 to 2.2 days on both GPUs), 2.0e5 to 2.3e5 s (1.3 to 1.4 days) with C11.

| Proposal | Reader | Disposition |
|---|---|---|
| Progressive bin-subset admission | DeepSeek P1 | boundary: the early exit of C11, with the probe-bin order an open variant |
| Deduplicated warp gather | DeepSeek P2, Beam P2 (texture) | deferred: step 6 of the note's test order, after C4 and C11, where the gather holds a fifth to a third of the projection |
| Reachable-strip queues skipping untested members | DeepSeek P3 | not adopted, untested, as F3 |
| Epilogue at the traffic floor | DeepSeek P4 | adopted as the floor sentence of C4 |
| Interval or block enumeration in place of C1's row scan | DeepSeek P5, Beam P5 | boundary: the row scan is named as outside the sums; its cost is unmeasured |
| Producer and consumer warps, CUDA graphs | Beam P1, P6 | boundary: inside C11's persistent kernel |
| Column-major leave-one-out | Beam P3 | refuted: the epilogue of C4 already avoids the members x 1,001 matrix |
| Host splitting over 12 threads | Beam P4 | boundary: in the fused record (1.8 days over 12 threads) |

## Advisor, last, on head 579d27ed4

The Advisor reversed no result and asked for: the draft checks (contracts, lint, spelling and types pass), the new test's imports (numpy and the scorer module, which the scorer's own test already collects), the note's stale adversarial-read sums (rewritten), a digest grep of the edited records on main (no pin), the source of 2.14 ns (the e2e rerun base JSON, now cited), the as-timed leave-one-out term (5.9e5 s, 3.60e6 s total, now stated beside the drop assumption), the gather dispositions against the projection rather than today's sum (now deferred to step 6 of the test order), DeepSeek F3 (now not adopted, untested), and the PR body's scope (slabs 1 to 5, lattice as built).

## Hosted Codex round on head 8c4b44951

| Thread | Disposition | Fix |
|---|---|---|
| The plane loop regenerates the Halton points serially for every plane (AGENTS.md, parallel.py rule) | survives, fixed | The points do not depend on the plane, so the slab draws them once; `cs.halton` now runs digit by digit over every index at once (0.35 s for 400,000 points in four dimensions, against 2.3 s), and `tests/test_tess_blind_s19_ccd3_halton.py` holds its output byte-equal to the per-point loop at starts 0, 1 and 123457. Retained outputs do not change, since every plane received the same points before |
| The rule of three does not bound a fixed Halton sequence | survives, fixed | The 0.09 percent figure is labeled a heuristic scale under independent sampling, not a bound |
| plane_values builds the whole product before the limit check | survives, fixed | The plane total is computed from the range lengths and checked first; a test with 2,000,001 planes a side on three axes raises at once |

## RTX 4090 falsification council (owner goal of 2026-12-23), packet 68d33720db8de6ddd073daa5157f5714179fb1964325e81ffdb2504847d8a125

The owner withheld the merge for a falsification on the RTX 4090 and a council on the code, the GPU architecture and
the ALU rates. One packet (moment `plan`, 97,736 bytes, built from a public-only record of the work, attachments the
decomposition note, the goal record, the ALU rates, the geometry, projection and gather kernels and the admission code)
went to three seats, each in its own run: counsel (agy, gemini-4-neon-low), counsel (grok, grok-4.7 high, review
sandbox) and counsel (vibe, mistral-large-4-0, review sandbox in tmux). Raw reports stay in the ignored review
directory. The heads below are this branch's.

| Finding | Seats | Disposition |
|---|---|---|
| F1. Fuse admission: 37,583 eager float64 kernels remained after the device reduction | agy 4, vibe 4, grok 1 | fixed in b99de3a48: `--geometry` routes admission through geometry.cu; counts identical, wide 7.8 s to 2.3 s, slab 5 4.0 s to 0.6 s and its kernels 37,583 to 5,777 |
| F2. Name the exactness oracle: TorchTracker or the host per-bin Kepler path | vibe 1, grok 4 | checked: the oracle is TorchTracker (admit's host branch uses track_numpy); on 50,000 slab 3 points both admit the same 4,673, largest gap 3.3e-7 px, no rounding change; the note states it |
| F3. The 9 percent FFMA gap: clock and power dips (agy), or an issue loss to profile (vibe, grok) | agy 5, vibe 6, grok 3 | refuted for clock and power: ncu at a locked 2.61 GHz reads 3.66 FMA warp instructions a cycle at 98.8 percent issue, the rest loop control; agy's confound (unroll on one row) is true and the constant-bank comparison predates the unroll |
| F4. Tensor rows lack FP16 accumulation and a per-clock figure | vibe 2, vibe 3, grok 3 | fixed in 57e4b8f32: every tensor row samples the clock; FP16 accumulation reads 969 flops a clock, the FP8 rate and twice FP32 accumulation; per clock the two GPUs agree within 4 percent on every tensor row but INT8 (460 against 371), whose sampled clock is in doubt |
| F5. Assign an ALU by each term's limiter; is the geometry FP64 bound | grok 2, agy 1 | measured: kepler_nodes and interp_project hold the FP64 pipe at 89.5 and 88.5 percent; kepler_nodes executes 9.34 threads a warp instruction with fixed loop counts, and its SASS carries the FP64 division sequences; recorded as candidate C12 with its mechanism as a hypothesis |
| F6. C10 float32 geometry with a float64 guard, built with `--fmad=false` | agy 1, vibe 5, grok 5 | boundary: C10 stays a hypothesis, accepted on equal decisions and rounded pixels (the note's test order says so); whether the float32 build needs `--fmad=false` is undecided until C10 runs; the float64 geometry.cu, built with contraction, already keeps every decision and rounded pixel of TorchTracker on slabs 2 and 4 and every member count |
| F7. C1 row intervals on the device remove the largest term | agy 2, grok 2 | boundary: second in the test order, on the retained census draws |
| F8. The narrow replay of C4 takes 1,587 s, outside a 1 to 10 minute unit | agy 6, grok 6 | fixed: the order runs C4 on the dense block and a quarter shard first |
| F9. The gather's three units disagree and its L2 reuse is unmeasured | grok 7, vibe 6 | boundary: recorded in the test order; the Nsight Compute pass on the dense block is open |
| F10. The full census is no 1 to 10 minute run; the window applies to units | agy 3 | agreed and recorded |
| F11. Schedule C5 to C8 as their own records | vibe 7 (hypothesis) | no change: the order already says so |
