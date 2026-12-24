# Wide geometry units: results against the committed predictions

Each unit below tests one prediction of [PREDICTIONS-blind-s19-ccd3-wide-geometry-units.md](PREDICTIONS-blind-s19-ccd3-wide-geometry-units.md),
committed at 271b3c75e before any run. The numbers come from
[blind-s19-ccd3-wide-geometry-units.json](blind-s19-ccd3-wide-geometry-units.json), measured 2026-12-24 between 05:07 and
05:56 UTC on the RTX 4070 Ti unless a row names the RTX 4090 Laptop GPU. Tools: CUDA 13.5 (nvcc V13.5.79), Nsight Compute
2026.4.1, torch 2.15.0. From about 05:15:50 UTC an unrelated Godot process loaded the RTX 4070 Ti at 56 to 99 percent of
its SMs. That load overlaps U3 and U4 but not U1 or U2, so U3 and U4 timings are upper bounds, and the first U5 run on that
card is void.

| Unit | Candidate | Verdict |
|---|---|---|
| U1 | C12, division-free Kepler nodes | speedup and equality met; threads a warp instruction (23.05 against more than 24) and reciprocal seeds (13 against at most 8) missed |
| U2 | C10, float32 geometry with a float64 guard | falsified: speedup 1.9 to 3.4, under 4; the track-mode guard is voided by one strip's float32 error above g |
| U3 | C1, device row intervals | met on the recorded box and on three added edge boxes |
| U4 | gather profile | met |
| U5 | 8-bit integer tensor clock | open: the RTX 4090 run is in; the RTX 4070 Ti run waits for the card to be free |

## U1. C12

Unrolling the Stumpff loop lets the compiler fold each reciprocal denominator to a constant, so the series runs without
FP64 division. Both builds hold 0 rounding changes against TorchTracker on every strip and on sector 19, and equal
admission decisions, on slabs 1 and 3 (32,768 Halton members each).

| Nsight Compute, member count slab 5 | baseline | C12 |
|---|---|---|
| `kepler_nodes` time (ms) | 14.63 | 3.84 |
| threads a warp instruction | 9.34 | 23.05 |
| warp instructions executed | 520,339,360 | 69,574,560 |
| divergent branch targets | 5,472,160 | 454,560 |
| FP64 pipe, percent of peak | 89.5 | 86.37 |
| `MUFU.RCP64H` in the SASS | 36 | 13 |
| `interp_project` time (ms) | 18.19 | 18.14 |

`kepler_nodes` falls 3.8-fold, past the predicted twofold. Executed warp instructions fall 7.5-fold and divergent branch
targets 12-fold, which supports the slow-path mechanism: the FP64 division's software path was the divergent work. The
kernel source still divides in the Newton step and the state setup (`f / slope` in each of six steps, `2 / r0n`,
`target / r0n`, `chi * chi * c / r0n` and the divisions by `gm` and `sm`), which accounts for the 13 remaining seeds
by count; the map from each seed to its source line was not traced. The prediction's bound of 8 undercounted them. The
geometry unit's admission time a member falls from 0.800 to 0.334 µs on slab 1 and from 0.483 to 0.330 µs on
slab 3; `interp_project`, unchanged, now holds most of the geometry time.

## U2. C10

| Slab | Admission decisions equal | Flagged | float32 largest error (px) | float64 µs a point | guarded µs a point | Speedup |
|---|---|---|---|---|---|---|
| 1 | yes | 0.03 % | 1.52e-3 | 0.580 | 0.172 | 3.37 |
| 3 | yes | 0.77 % | 1.88e-3 | 0.379 | 0.197 | 1.93 |

The float64 column is the C12 build, as the prediction names. Admission decisions stay equal, the flagged fraction stays
far under 5 percent and the float32 error stays under 0.003 px, but the speedup falls short of 4 on both slabs, which
meets the recorded falsifier. Hypothesis: the float32 path still reads float64 states, node times and the reference,
and the SIP iteration of `interp_project` runs as before; the decisive next check is Nsight Compute on
`kepler_nodes_f` and `interp_project_f` against their float64 versions.

Track mode (guard g = 0.01 px about each half-integer):

| Slab | Track | Rounding changes | Flagged (%) | float32 largest error, unflagged (px) | float64 µs a member | guarded µs a member |
|---|---|---|---|---|---|---|
| 1 | 19 | 0 | 99.83 | 2.21e-3 | 0.608 | 0.708 |
| 1 | 59-1-3 | 0 | 99.98 | 1.69e-3 | 0.565 | 0.732 |
| 1 | 59-1-4 | 0 | 99.95 | 2.42e-3 | 0.548 | 0.975 |
| 1 | 73-1-3 | 0 | 99.86 | 2.22e-3 | 0.501 | 0.707 |
| 1 | 73-1-4 | 0 | 99.85 | 1.79e-2 | 0.496 | 0.639 |
| 3 | 19 | 0 | 99.91 | 1.85e-3 | 0.560 | 0.726 |
| 3 | 59-1-3 | 0 | 99.98 | 1.40e-3 | 0.574 | 0.710 |
| 3 | 59-1-4 | 0 | 99.98 | 1.21e-3 | 0.576 | 0.513 |
| 3 | 73-1-3 | 0 | 99.87 | 1.74e-3 | 0.279 | 0.352 |
| 3 | 73-1-4 | 0 | 99.89 | 1.83e-3 | 0.305 | 0.371 |

A per-member guard flags nearly every member, since a member has hundreds of bins and each coordinate lies within g of a
half-integer with probability about 2g, so the guarded track path is slower than float64. On slab 1 strip 73-1-4 an
unflagged member carries a float32 error of 0.018 px, above g, which voids the guard for track mode; the float64 build's
own difference from TorchTracker on that strip is the largest of all strips (1.4e-7 px), so that geometry amplifies
rounding. A track-mode C10 needs a per-bin fallback and a guard set from a measured error bound.

## U3. C1

Device row intervals along lattice axis 0, after a tile pass of 5 row starts a side, against `enumerate_slab` on the
same lattice box. The recorded protocol is the median-centered box of 30 on slab 3. Every cell of that box passes the
prefilter, so no prefilter boundary falls inside it; the three edge-centered boxes were added after that result, under
the same prediction.

| Box | Census prefilter passes | Row candidates | Admitted | Sets identical | Host splitting (s) | Device rows (s) | Speedup |
|---|---|---|---|---|---|---|---|
| slab 3, 30, median | 810,000 | 810,000 | 810,000 | yes | 9.04 | 0.215 | 42.1 |
| slab 3, 30, edge | 810,000 | 810,000 | 375,632 | yes | 7.71 | 0.230 | 33.6 |
| slab 1, 30, edge | 638,547 | 638,761 | 0 | yes | 3.75 | 0.198 | 18.9 |
| slab 3, 60, edge | 11,960,091 | 11,960,300 | 6,211,316 | yes | 202.00 | 1.580 | 127.8 |

The pass sets and the admitted key sets are identical on every box, and the device enumeration takes under a tenth of
the host splitting on every box, as predicted. On the slab 1 and the 60-wide boxes the prefilter binds (the candidates
exceed the passes by the one-cell widening), so those two boxes test the interval arithmetic. The exact admission tests
stay at the census's prefilter passes, as the decomposition note states. The test `RowIntervals` checks the enumeration
against a brute-force scan of a random lattice on the CPU, and fails each of three mutants that drop cells (a narrower
low or high end, a wrong root).

## U4. Gather profile

Nsight Compute on three `gather_scores` launches of the dense block (slab 3, half-width 4):

| Metric | Range over the three launches |
|---|---|
| L2 sector hit rate | 95.91 to 96.42 % |
| L1 sector hit rate | 69.41 to 69.55 % |
| DRAM throughput, percent of peak | 3.83 to 6.2 % |
| issue active | 35.94 to 36.9 % |
| stalls on the long scoreboard, per active warp | 63.42 to 64.27 % |
| achieved occupancy (theoretical 25 %, register-limited to 3 blocks of 128) | 24.35 to 24.36 % |

The gather is L2-resident, as predicted. It is latency-bound rather than bandwidth-bound: most warp stalls wait on loads,
and the 96 accumulator registers of a 32-shift tile hold occupancy at 25 percent. Hypothesis for a next unit: 16 shifts a
tile doubles the resident warps and cuts the unit, with the L2 hit rate kept.

## U5. 8-bit integer tensor clock

On the RTX 4090 Laptop GPU, 120 products a timed run give 2.80 s a run with 276 clock samples, median
2122.5 MHz, and 292.4 operations per SM per clock. The earlier 460 came from a 0.4 s run whose sampled median
clock was 1,590 MHz, so the short run understated the clock. The prediction compares the two cards and stays open until the
RTX 4070 Ti runs the same long run on an idle card.
