# Wide cross-sector record: fused scorer timing units

Predictions: [PREDICTIONS-blind-s19-ccd3-wide-fused-scorer.md](PREDICTIONS-blind-s19-ccd3-wide-fused-scorer.md), each
timestamped before the run it governs. Script: [blind_s19_ccd3_wide_fused_unit.py](blind_s19_ccd3_wide_fused_unit.py),
with the kernels [gather.cu](wide-fused-unit/gather.cu), [project.cu](wide-fused-unit/project.cu) and
[geometry.cu](wide-fused-unit/geometry.cu). Retained outputs: [merged](blind-s19-ccd3-wide-fused-merged.json),
[dense](blind-s19-ccd3-wide-fused-dense.json), [e2e](blind-s19-ccd3-wide-fused-e2e.json),
[geometry](blind-s19-ccd3-wide-fused-geometry.json) and [narrow](blind-s19-ccd3-wide-fused-narrow.json). Every run
used the workstation RTX 4090 Laptop GPU, nvcc 13.5 at sm_89, and synthetic images (sin and cos of the flat index) except
the narrow replay, which uses the real V2k30 images.

## Result

- The census cost unit, 1.7086e-6 s a member a realization, is the merged scorer at 11 columns: scratch timing of 17,108
  members over 10 shifts and the data column, so the per-member track cost (about 20 us) was spread over 11 columns
  where the null spreads it over 1,001. At 1,001 columns the merged scorer costs 221 to
  229 ns on slabs 2 to 4 ([merged](blind-s19-ccd3-wide-fused-merged.json)), and 211 ns from the
  retained narrow shard-0 wall time (8,398 s over 3.98e7 members and 1,001 columns). The census verdict is corrected in
  [its record](blind-s19-ccd3-wide-pattern-census-results.md#correction-of-the-cost-unit).
- A fused pipeline cuts the per-realization work to 1.91 us a tested member (gather kernel, float64
  leave-one-out, J and maxima on the device), 108 times under the merged scorer's 206 us (slab 3: gather, host LOO and maxima
  at 1,001 columns). Its gather kernel costs 0.52 ns a
  member a realization in the narrow family's own enumeration order, against 141 to 144 ns for the merged torch gather.
- The fused replay of the retained narrow null on real images reproduces it: all 1,000 J maxima within
  2.6e-6 of null-maxima.tsv, S59 and S73 at each maximum within 1e-3 in all 1,000, and the data
  maximum J = 4.514085 at slab 0 row 46,088,278, in 1587 s on one GPU against 18,486 GPU-seconds for the
  merged scorer's two shards.
- Per-member geometry now sets the cost. geometry.cu evaluates TorchTracker's node Kepler solution, interpolation and
  TAN plus SIP map with zero rounding changes on sector 19 and all four strips and identical admission decisions, at
  0.47 us a sector 19 track and 0.31 to 0.36 us a strip track, 12 to 15 times under TorchTracker.
- Projection (inference from the measured units and the census counts): 1.15e12 exact admission tests, 2.76e11 admitted
  members tracked on four strips and 2.05e11 tested members scored take 1.29e+6 RTX 4090 seconds, about
  8.2 days on the two GPUs if the RTX 4070 Ti keeps the merged scorer's rate ratio (0.83). The wide
  record's 7-day line is missed by about 1.2 times on the measured units.

## Mechanism

The census bound counts shared work only between members whose shift-normalized rounded patterns are identical. In
lattice-key order, adjacent members' tracks lie within LATTICE_STEP_PX = 0.7 px of each other at every bin, so the 32
members of a warp read the same or neighboring pixels for each shift and bin, and the cache serves the reuse without
identity. The kernel issues 357 float2 reads a member a realization on the narrow strips, 6.9e11 reads a second at
0.52 ns; scattered 32-byte reads at the card's documented 576 GB/s would allow about 1.8e10 a second, so nearly every read hits
cache (inference from throughput; Nsight Compute not run).

TorchTracker's cost was the sky-to-pixel map: six SIP iterations over 12 terms run as about 400 elementwise float64
passes over arrays of 6.6 million positions (92 percent of a strip track in the stage profile). One thread a position
keeps every intermediate in registers; the dot-product form of the gnomonic projection equals the trigonometric form.

## Measurements

| Unit | Predicted | Measured |
|---|---|---|
| Merged scorer, wide slabs 2 to 4, 1,001 columns | 200 to 350 ns | 221, 228, 229 ns (slab 1: no both-sector member in 700,000 Halton points; slab 5: one) |
| Device floor (one read, LOO, J, maxima) | at most 2 ns | 1.0, 1.7, 1.9 ns |
| Gather kernel, dense lattice block | 3 to 15 ns, difference at most 1e-4 | 0.60 to 0.58 ns; largest difference 7.6e-6; NaN masks equal |
| Narrow null replay, real images | J maxima within 1e-4, under 2,500 s | 2.6e-6, 1587 s |
| Enumeration, merged, slab 3 sub-box of 30 cells | 40,000 to 120,000 a second | 79,350 a second, admit() 87 percent |
| End to end, device admission, 810,000 members | 7 to 10 ns, identical keys | 9.0 ns; keys identical |
| geometry.cu against TorchTracker | 0.05 to 0.3 us a member a strip, no rounding change | 0.31 to 0.47 us; no rounding change |

The end-to-end unit splits as enumeration 2.7, tracks 4.4 (project.cu, four
strips), kernel 0.39, and LOO with maxima 1.5 ns a member a realization. Its sub-box sits on the
admitted sheet (every cell that reached the exact test passed it), so it does not show the exact-test excess of a whole
slab.

## Projection

The census gives per-slab admitted lattice points (5.35e10, 1.14e11, 7.81e10, 2.64e10 and 3.76e9 for slabs 1 to 5) and
its sampler's prefilter passes over admitted points (11.9, 2.53, 2.01, 2.00 and 4.01). The sampler applies the same
affine prefilter as enumerate_slab's single-cell test, so the exact admission tests number about 1.15e12.

| Term | Count | Unit (RTX 4090) | Seconds |
|---|---|---|---|
| Admission tests (geometry.cu) | 1.15e12 | 0.46 us | 5.30e+5 |
| Strip tracks, four strips (geometry.cu) | 2.76e11 | 1.33 us | 3.67e+5 |
| Scoring, 1,001 columns | 2.05e11 | 1.91 us | 3.92e+5 |
| Box splitting (numpy, host) | 1.15e12 | 1.67 us | 1.92e+6 host seconds |

The device terms sum to 1.29e+6 s, 14.9 days on one RTX 4090 and about 8.2 days on both
GPUs. The host term runs beside them across processes: 1.92e+6 CPU-seconds over 12 threads on the two
hosts is about 1.9 days. At sizing.json's member count (about a third of the census count) the
device terms fall to about 3 days on both GPUs.

## Open items before any wide score

- The wide prediction record registers the pattern-stack scorer as its only route; a fused gather route needs an
  amendment there, with this record's narrow replay as the largest-difference check, before any score.
- Reductions not yet measured: tracking each member on the strips it can reach (two of four), the leave-one-out step and
  maxima in one kernel (1.52 us of the 1.91 us scoring term), the admission kernel's Kepler pass, and box splitting on
  the device. Each needs its own unit before the projection counts it.
- The RTX 4070 Ti's rate on the fused pipeline is unmeasured; 0.83 is the merged scorer's ratio.
- Member count: the census and sizing.json disagree by 1.0 to 3.5 times per slab (pool row MATH-479), and the projection
  scales with it.
- Storage: a streamed score keeps no family on disk (2.05e11 members of 6 float64 parameters is 9.8 TB) and needs a
  top-K record of the data column in place of per-member arrays (2.5 TB).
- Slab 6 stays out (the prefilter model is NaN there; MATH-478).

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
