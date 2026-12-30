# Wide cross-sector record: fused scorer timing units

Predictions: [PREDICTIONS-blind-s19-ccd3-wide-fused-scorer.md](PREDICTIONS-blind-s19-ccd3-wide-fused-scorer.md), each
timestamped before the run it governs. Script: [blind_s19_ccd3_wide_fused_unit.py](blind_s19_ccd3_wide_fused_unit.py),
with the kernels [gather.cu](wide-fused-unit/gather.cu), [project.cu](wide-fused-unit/project.cu) and
[geometry.cu](wide-fused-unit/geometry.cu). Retained outputs: [merged](blind-s19-ccd3-wide-fused-merged.json),
[dense](blind-s19-ccd3-wide-fused-dense.json), [e2e](blind-s19-ccd3-wide-fused-e2e.json),
[geometry](blind-s19-ccd3-wide-fused-geometry.json), [narrow](blind-s19-ccd3-wide-fused-narrow.json), and the four
geometry e2e boxes (blind-s19-ccd3-wide-fused-e2e-geometry-*.json), their reruns after the leave-one-out timer fix
(blind-s19-ccd3-wide-fused-e2e-rerun-*.json) and the read-rate unit. Every run
used the workstation RTX 4090 Laptop GPU, nvcc 13.5 at sm_89, and synthetic images (sin and cos of the flat index) except
the narrow replay, which uses the real V2k30 images.

## Result

- The census cost unit, 1.7086e-6 s a member a realization, is the merged scorer at 11 columns: scratch timing of 17,108
  members over 10 shifts and the data column, so the per-member track cost (about 20 us) was spread over 11 columns
  where the null spreads it over 1,001 (the figure is the census record's; its timing run was scratch and is not
  retained). At 1,001 columns the merged scorer costs 221 to
  229 ns on slabs 2 to 4 ([merged](blind-s19-ccd3-wide-fused-merged.json)), and 211 ns from the
  retained narrow shard-0 wall time (8,398 s over 3.98e7 members and 1,001 columns). The census verdict is corrected in
  [its record](blind-s19-ccd3-wide-pattern-census-results.md#correction-of-the-cost-unit).
- A fused pipeline cuts the per-realization work to 2.54 us a tested member (gather kernel, float64
  leave-one-out, J and maxima on the device; [rerun](blind-s19-ccd3-wide-fused-e2e-rerun-base.json)), 81 times under the merged scorer's 206 us (slab 3: gather, host LOO and maxima
  at 1,001 columns). Its gather kernel costs 0.57 to 0.60 ns a
  member a realization on dense lattice blocks, 0.39 ns in the end-to-end box and 0.57 ns in the narrow family's own order, against 141 to 144 ns
  for the merged torch gather.
- The fused replay of the retained narrow null on real images reproduces it: all 1,000 J maxima within
  2.6e-6 of null-maxima.tsv, S59 and S73 at each maximum within 1e-3 in all 1,000, and the data
  maximum J = 4.514085 at slab 0 row 46,088,278, in 1587 s on one GPU against 18,486 GPU-seconds for the
  merged scorer's two shards.
- Host box splitting and per-member geometry now set the cost. geometry.cu evaluates TorchTracker's node Kepler solution, interpolation and
  TAN plus SIP map with zero rounding changes on sector 19 and all four strips and identical admission decisions, at
  0.47 us a sector 19 track and 0.31 to 0.36 us a strip track, 12 to 15 times under TorchTracker. The same holds on
  slabs 1, 2, 4 and 5 (blind-s19-ccd3-wide-fused-geometry-slab*.json); the largest difference on slab 1, 2.6e-7 px,
  lies about 2e6 px off the strip, and within the strip margin every difference is at most 7.2e-12 px.
- Projection (inference from measured units and the census counts): 1.15e12 exact admission tests, 2.76e11 admitted
  members tracked on four strips and 2.05e11 tested members scored. Run as measured, with host box splitting and the
  device stages one after another, the score takes 3.46e6 RTX 4090 seconds, about 22 days on the two GPUs
  if the RTX 4070 Ti keeps the merged scorer's rate ratio (0.83). With box splitting taken off the GPU's critical path,
  the device stages alone take 1.59e6 s, about 10 days. Both miss the wide record's 7-day line.
  Host box splitting (1.87e6 CPU-seconds) is the largest single term.

## Decision

The owner closed the wide record at the narrow null on 2026-12-23
([closure](PREDICTIONS-blind-s19-ccd3-cross-sector-wide.md#closure-at-the-narrow-null)); the units here carry forward to
the member count and a decomposition of the score's cost, and run no score.

## Mechanism

The census bound counts shared work only between members whose shift-normalized rounded patterns are identical. In
lattice-key order, adjacent members' tracks lie within LATTICE_STEP_PX = 0.7 px of each other at every bin, so the 32
members of a warp read the same or neighboring pixels for each shift and bin, and the cache serves the reuse without
identity. The kernel issues 357 float2 reads a member a realization on the narrow strips, 6.2e11 reads a second at
0.57 ns (45.6 s over 7.97e10 member-realizations in the narrow replay). On the same GPU, index_select reads scattered
8-byte values at 4.35e9 a second and sorted ones at 1.69e10 ([reads](blind-s19-ccd3-wide-fused-reads.json); each read also
loads an index and writes a value), so the kernel's rate is 143 times the measured scattered rate and nearly every
read must be served from cache (inference from the two measured rates; Nsight Compute not run).

TorchTracker's cost was the sky-to-pixel map: six SIP iterations over 12 terms run as about 400 elementwise float64
passes over arrays of 6.6 million positions (92 percent of a strip track in the stage profile). One thread a position
keeps every intermediate in registers; the dot-product form of the gnomonic projection equals the trigonometric form.

## Measurements

| Unit | Predicted | Measured |
|---|---|---|
| Merged scorer, wide slabs 2 to 4, 1,001 columns | 200 to 350 ns | 221, 228, 229 ns (slab 1: no both-sector member in 700,000 Halton points; slab 5: one) |
| Device floor (one read, LOO, J, maxima) | at most 2 ns | 1.0, 1.7, 1.9 ns |
| Gather kernel, dense lattice block | 3 to 15 ns, difference at most 1e-4 | 0.57 to 0.60 ns; largest difference 7.6e-6; NaN masks equal |
| Narrow null replay, real images | J maxima within 1e-4, under 2,500 s | 2.6e-6, 1587 s |
| Enumeration, merged, slab 3 sub-box of 30 cells | 40,000 to 120,000 a second | 79,350 a second, admit() 87 percent |
| End to end, device admission, 810,000 members | 7 to 10 ns, identical keys | 9.0 ns; keys identical |
| geometry.cu against TorchTracker | 0.05 to 0.3 us a member a strip, no rounding change | 0.31 to 0.47 us; no rounding change |
| e2e through geometry.cu, four boxes | host 1.2 to 2.5 us and device 0.3 to 0.6 us a test, identical keys | host 1.58 to 1.67, device 0.48 to 0.51 us; keys identical |
| Device reads, scattered and sorted | 5e9 to 4e10 a second, sorted 3 times faster | 4.35e9 and 1.69e10 a second |
| e2e after the leave-one-out timer fix | tracks down 0.2 to 0.8 us, projection within 10 percent | tracks 2.34 to 1.75 us, scoring 1.90 to 2.52 us; projection 3.46e6 s; keys identical |

The merged unit's track term covers all four strips where sector_scores tracks each member on its two, so it
overstates the merged scorer by about 8 to 13 ns (5 percent); the census correction keeps 229 ns, the conservative side.
The "floor" of prediction 2 reads bin 0 at every shift, so it performs at least the reads of a scorer that skips
uncovered bins: an upper bound on the least device cost, not a lower one. The track_checks field of the four
e2e-geometry outputs comes from project.cu, since the code at those commits ran the check before installing
geometry.cu (the reruns check geometry.cu: zero rounding changes, at most 1.2e-8 px on slab 1); geometry.cu's own checks are geometry.json and the per-slab geometry runs. The slab 1 edge output's
tests_per_admitted (638,547) is the test count over max(admitted, 1); the ratio is unbounded.

The end-to-end unit at 4d0127509, which times each sector's leave-one-out step under rest
([rerun](blind-s19-ccd3-wide-fused-e2e-rerun-base.json)), splits as enumeration 2.96, tracks 3.32 (project.cu, four strips),
kernel 0.39, and LOO with maxima 2.14 ns a member a realization (8.81 in all); the run of prediction 6
charged sector 59's leave-one-out step to the tracks term. Its sub-box sits on the
admitted sheet (every cell that reached the exact test passed it), so it does not show the exact-test excess of a whole
slab.

## Projection

The census gives per-slab admitted lattice points (5.35e10, 1.14e11, 7.81e10, 2.64e10 and 3.76e9 for slabs 1 to 5) and
its sampler's prefilter passes over admitted points (11.9, 2.53, 2.01, 2.00 and 4.01). The sampler applies the same
affine prefilter as enumerate_slab's single-cell test to near-unique uniform draws (a rate of 1e-5 to 2e-5 of the lattice
points), so the exact admission tests number about 1.15e12. The boxes of
[the geometry e2e units](blind-s19-ccd3-wide-fused-e2e-geometry-3-median.json) show why a box cannot replace that
count: 1.00 tests per admitted member about the median seed, 2.16 and unbounded (638,547 tests, none admitted) about edge
seeds. The units below come from the slab 3 median box through geometry.cu at 4d0127509
([rerun](blind-s19-ccd3-wide-fused-e2e-rerun-3-median.json)).

| Term | Count | Unit (RTX 4090) | Seconds |
|---|---|---|---|
| Box splitting (numpy, host) | 1.15e12 | 1.62 us | 1.87e6 |
| Admission tests (geometry.cu) | 1.15e12 | 0.51 us | 5.92e5 |
| Strip tracks, four strips | 2.76e11 | 1.75 us | 4.82e5 |
| Scoring, 1,001 columns | 2.05e11 | 2.52 us | 5.16e5 |

Serial, as every unit ran, the terms sum to 3.46e6 s: 40 days on one RTX 4090 and about 22 days on both
GPUs. The device terms alone sum to 1.59e6 s, about 10 days on both; reaching that needs box splitting
run beside the device work in other processes (1.87e6 CPU-seconds, about 1.8 days over 12 threads), which is
unmeasured. The strip-track unit inside enumeration (1.75 us) exceeds the bare kernel's four-strip sum (1.33 us) by the
state setup, chunking and base-index construction inside the tracks stage. At sizing.json's member count (about a third of the census count) every term falls
by about that factor. The two-GPU rate ratio, the host overlap, and run-to-run scatter (6 to 25 percent between reruns
of the same unit) are each unmeasured or unbounded at the scale of the projection.

## Open items before any wide score

- The wide prediction record registers the pattern-stack scorer as its only route; a fused gather route needs an
  amendment there, with this record's narrow replay as the largest-difference check, before any score.
- Reductions not yet measured: box splitting on the device or in parallel host processes (the largest term), tracking
  each member on the strips it can reach (two of four), the leave-one-out step and maxima in one kernel (1.5 us of the
  1.9 us scoring term), and the admission kernel's Kepler pass. Each needs its own unit before the projection counts it.
- The RTX 4070 Ti's rate on the fused pipeline is unmeasured; 0.83 is the merged scorer's ratio.
- Member count: the census and sizing.json disagree by 1.0 to 3.5 times per slab (the census record's family-size item), and the projection
  scales with it.
- Storage: a streamed score keeps no family on disk (2.05e11 members of 6 float64 parameters is 9.8 TB) and needs a
  top-K record of the data column in place of per-member arrays (2.5 TB).
- Slab 6 stays out (the prefilter model is NaN there; the census record's slab 6 item).

## Replay

S is the wide record's scratch root (the strip cubes and score/ beside them), B the binned sector 19 field and LIB the
directory of the three libraries built from wide-fused-unit/ by the nvcc line in the script's docstring.

| Output | Commit | Arguments |
|---|---|---|
| merged | 9a723c164 | `merged S B --out merged.json` |
| dense | 9a723c164 | `dense S B --lib LIB --out dense.json` |
| e2e | 9a723c164 | `e2e S B --lib LIB --out e2e.json` |
| narrow | 9a723c164 | `narrow S S/score/narrow blind-s19-ccd3/cross-sector/narrow/null-offsets.tsv --lib LIB --out narrow.json` |
| geometry | 05db50bb7 | `geometry S B --lib LIB --out geometry.json` |
| e2e-geometry-1-median, -3-median, -3-edge | 57f8e3615 | `e2e S B --lib LIB --geometry --slab N --seed median\|edge --out FILE` |
| geometry-slab1, -slab2, -slab4, -slab5 | 49b78f604 | `geometry S B --lib LIB --slab N --out FILE` |
| e2e-rerun-base | 4d0127509 | `e2e S B --lib LIB --slab 3 --center median --out FILE` |
| e2e-rerun-1-median, -1-edge, -3-median, -3-edge | 4d0127509 | `e2e S B --lib LIB --geometry --slab N --center median\|edge --out FILE` |
| reads | 4d0127509 | `reads --lib LIB --out FILE` |
| e2e-geometry-1-edge | 4089a93d9 | `e2e S B --lib LIB --geometry --slab 1 --seed edge --out FILE` |
