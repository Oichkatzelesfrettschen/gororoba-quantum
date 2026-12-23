# Wide record: fused scorer timing units, predictions

Each prediction below was written and timestamped in the session's scratch record before the run it governs and is
committed here verbatim with its outcome; the timestamps are UTC. The runs before prediction 1 (a six-chunk profile of
the narrow null pass) were exploratory. The retained outputs come from reruns of the committed script (see
[the results](blind-s19-ccd3-wide-fused-scorer.md)). Each outcome quotes the run its prediction governed, and the
retained reruns differ by run-to-run scatter: prediction 2 read 237, 237 and 215 ns with floors of 1.3, 1.7 and 1.9 ns,
where the retained merged.json reads 221, 228 and 229 ns and 1.0, 1.7 and 1.9 ns.

## Prediction 1: the merged scorer on the wide strips (written 2026-12-23T16:40:28.964Z)

Inputs: wide World (four FFI strips, real geometry), slab 3 members admitted and tested in both sectors (up to 65,536),
deterministic synthetic images (sin/cos of the flat index, no seed), 1,001 shifts taken at a fixed stride from
valid_offsets, the merged scorer at a69b617d9 (sector_scores, loo_normalize, joint, nanmax_cols), RTX 4090 Laptop.

Control: the narrow family on the same device: 184 ns a member a realization in the exploratory profile (6 chunks),
211 ns from the shard-0 wall time (8,398 s over 3.98e7 members x 1,001 columns).

Prediction: the wide strips cost 150 to 400 ns a member a realization at 1,001 realizations, with the per-member
track cost under 15 percent of the total; the census unit 1.7086e-6 s is then 4 to 11 times too large.

Against: a measured cost at or above 1.0e-6 s a member a realization leaves the census unit standing within a factor
of two, and the census verdict needs no revision from the unit.

## Outcome of the slab 3 unit (2026-12-23T16:44:34.047Z)

Measured 263 ns a member a realization (22,826 members, slab 3, one partial chunk; scores 151, loo 43, joint and max
33, tracks 35). Inside the predicted band; tracks 13.5 percent.

## Prediction 2: per-slab timing and the fused floor (written 2026-12-23T16:44:34.047Z)

Inputs: slabs 1 to 5, up to one full chunk (32,768 members tested in both sectors) each, the same synthetic images
and shifts. Floor: one image read per member-realization per sector (bin 0 of the rounded track), the leave-one-out
normalization, J and the column maxima computed in torch on the device, no host copy, tracks excluded.

Prediction: each slab's merged-scorer cost lies at 200 to 350 ns; the member-weighted mean lies within 20 percent of
263 ns. The fused floor lies at or below 2 ns a member a realization.

Against: a slab above 500 ns, or a floor above 10 ns (then no decomposition reaches 12.5 ns on these GPUs).

## Outcome of prediction 2 (2026-12-23T16:49:42.460Z)

Slabs 2 to 4 (10,565, 32,768 and 27,461 members): 237, 237 and 215 ns, inside 200 to 350. Floor 1.3, 1.7 and
1.9 ns, at or below 2. Slab 1 drew no both-sector member from 700,000 Halton points; slab 5 drew one, so neither slab
has a unit. The first attempt was killed by its own 4 GB cap in slab 3 and rerun at 10 GB with 700,000 points.

## Prediction 3: fused CUDA gather (written 2026-12-23T16:49:42.460Z)

Inputs: gather.cu (one thread a member, 32 shifts a thread, base indices bins-major, float2 images, __ldg), sm_89,
nvcc 13.5; members of one lattice block about an admitted seed, in key order, one chunk per slab 2 to 4; the same
synthetic images and 1,001 shifts; LOO, J and maxima in torch on the device.

Prediction: the kernel costs 3 to 15 ns a member a realization over both sectors; the largest absolute difference from
the merged gather scorer's raw scores over 2,048 members and 41 columns lies at or below 1e-4, with identical NaN
masks.

Against: a kernel cost at or above 40 ns (then the bin sum itself, at about 357 reads a member a realization, cannot
meet 12.5 ns without fewer reads), or a NaN-mask mismatch.

## Outcome of prediction 3 (2026-12-23T16:51:57.687Z)

Kernel 0.47, 0.45 and 0.48 ns a member a realization (slabs 2 to 4; 6,561, 6,561 and 4,374 members of a dense
half-width-4 lattice box). Largest difference from the merged gather scorer 5.7e-7, 4.1e-6, 7.6e-6; NaN masks
identical. The prediction missed low by a factor of six: the band assumed scattered reads, and a dense lattice block
puts a warp's 32 members on shared cache lines, the best case for locality. The fused pass outside tracks cost 4.6 to
6.5 ns at these small chunks; tracks over four strips 14 to 16 ns.

## Prediction 4: fused replay of the retained narrow null (written 2026-12-23T16:51:57.687Z)

Inputs: the narrow family (79,629,356 members, enumeration order), real V2k30 images, the 1,000 retained offset pairs
of null-offsets.tsv plus the data column, the fused kernel, LOO in float64 on the device, one RTX 4090 pass.
Control: null-maxima.tsv and score.json of the merged scorer (seed 200802Z#514, two shards).

Prediction: all 1,000 J maxima agree with null-maxima.tsv within 1e-4; S59 and S73 at the J maximum agree within 1e-3
in at least 990 realizations (a near-tie can move the argmax); the data J maximum reads 4.514085 within 1e-4; the
wall time, image build included, lies under 2,500 s.

Against: any J maximum off by more than 1e-3, or a wall time above 8,398 s (shard 0 of the merged scorer alone).

## Outcome of prediction 4 (2026-12-23T17:19:36.894Z)

All 1,000 J maxima agree with null-maxima.tsv (largest difference 2.6e-6); S59 and S73 at the J maximum agree within
1e-3 in all 1,000; data J 4.514085 at slab 0 row 46,088,278. Wall 1,614 s on one RTX 4090 (images 14 s, tracks
1,468 s, kernel 41.7 s, LOO and maxima 85 s), against 18,486 GPU-seconds for the merged scorer's two shards. The
kernel costs 0.52 ns a member a realization in real enumeration order, so the dense-box figure holds.

## Exploratory: fused projection (2026-12-23T17:21:52.591Z)

project.cu (TAN by dot products, SIP from power tables, float64 in registers) against TorchTracker on 32,768 narrow
members: largest difference 5.2e-12 px, zero rounding changes over 11.7 million positions; 0.034 s against 0.194 s
(59-1-4) and 0.019 s against 0.148 s (73-1-3), 1.6 us a member over both strips. Stage profile of TorchTracker: the
projection took 92 percent (178 of 194 ms), Kepler 9 ms, interpolation 8 ms.

## Prediction 5: wide enumeration rate (written 2026-12-23T17:21:52.591Z)

Inputs: enumerate_slab on slab 3 of the wide record, restricted to a lattice sub-box of 30 cells a side about an
admitted both-sector seed, merged code, one RTX 4090; admit() wrapped by a timer.

Prediction: 40,000 to 120,000 admitted members a second, with admit() above 60 percent of the time (so the fused
projection lifts the rate by at least 2.5 times).

Against: admit() below 30 percent (the numpy box splitting then sets the rate, and the projection kernel does not move
it).

## Outcome of prediction 5 (2026-12-23T17:23:16.993Z)

810,000 admitted members of a 30-cell sub-box of slab 3 (every cell that reached the exact test passed it: the
admitted set fills 30^4 cells, one cell thick along two lattice directions) in 10.2 s: 79,350 a second, admit()
86.7 percent (10.9 us a point on 158 sector 19 bins), box splitting 1.35 s (1.7 us a member).

## Prediction 6: end-to-end fused unit on the wide sub-box (written 2026-12-23T17:23:16.993Z)

Inputs: the same sub-box (slab 3, 30 cells a side); TorchTracker.tracks replaced by Kepler and interpolation in torch
plus project.cu; strip codes, base indices, the gather kernel, float64 LOO, J and the S59only and S73only maxima on the
device; synthetic images; 1,001 columns; one RTX 4090.

Prediction: 5 to 12 ns a member a realization over admitted members, enumeration included; the fused tracks agree with
the merged tracks (zero rounding changes on a 4,096-member sample of every strip and of sector 19).

Against: above 20 ns (the projected two-GPU wall then exceeds 7 days at 1.0e11 admitted members), or any rounding
change.

## Outcome of prediction 6 (2026-12-23T17:24:17.568Z)

12.8 ns a member a realization over 810,000 admitted members (623,497 tested in both sectors, 186,503 in sector 59
only): enumeration 7.2, tracks over four strips 3.7, kernel 0.36, LOO and maxima 1.5. The prediction missed high by
0.8 ns; the against-line (20 ns) holds. Zero rounding changes against the merged tracks on sector 19 and all four
strips (largest difference 5.1e-12 px). At 1.0e11 admitted members the two-GPU wall reads about 8 days. Admission
moved only from 10.9 to about 5.6 us a point: admit() copies the 158-bin sector 19 track to the host and takes the
norm in numpy.

## Prediction 7: admission on the device (written 2026-12-23T17:24:17.568Z)

Inputs: the same box; admit() replaced by the fused sector 19 track and the ADMIT_PX test on the device, only the
boolean copied back. Control: the merged enumerate_slab on the same box (keys compared).

Prediction: identical admitted keys; enumeration at 2 to 4 ns a member a realization; end-to-end at 7 to 10 ns.

Against: any key difference, or enumeration above 5 ns.

## Outcome of prediction 7 (entered 2026-12-23T18:18:49.389Z, after the run)

The scratch log missed this entry at run time; the figures come from that run's printed output and from the committed
rerun. Scratch run: enumeration 2.3 ns, end to end 8.47 ns a member a realization, keys identical. Committed rerun
(blind-s19-ccd3-wide-fused-e2e.json): enumeration 2.71 ns, end to end 8.98 ns, keys identical. Hit on both bands.

## Correction to the projection of prediction 7 (2026-12-23T18:00:59.953Z)

The 5.4-day figure, stated in the session report after prediction 7 and absent from this log, used sizing.json's 1.0e11
admitted members. The census counts 2.76e11 admitted lattice points and
2.05e11 members tested in either sector, and its sampler applies the same affine prefilter as enumerate_slab's
single-cell test, with exact admission tests at 11.9, 2.53, 2.01, 2.00 and 4.01 times the admitted count in slabs 1 to
5: about 1.15e12 tests. At the measured units the two-GPU wall reads about 15 days; per-member geometry (admission
tests and strip tracks) sets 83 percent of it.

## Prediction 8: fused geometry kernel (written 2026-12-23T18:00:59.953Z)

Inputs: geometry.cu (Kepler at the nodes, then interpolation, TESS offset and TAN plus SIP in one thread a member and
bin; admission as a per-member atomic maximum), 32,768 slab 3 Halton points, sector 19 and the four strips, against
TorchTracker.tracks and admit().

Prediction: zero rounding changes on every sky; identical admission decisions; 0.05 to 0.3 us a member a strip and
0.05 to 0.3 us an admission test (TorchTracker reads 4 to 6 us a member a strip).

Against: any rounding change or admission difference, or above 1 us an admission test (admission alone then exceeds
13 days on one GPU at 1.15e12 tests).

## Outcome of prediction 8 (2026-12-23T18:01:44.678Z)

Zero rounding changes on sector 19 and all four strips (largest difference 7.6e-12 px); admission decisions identical
(3,068 of 32,768 admitted). Fused 0.47 us a member on sector 19 (158 bins) against 6.87 merged; 0.36, 0.36, 0.31 and
0.31 us on the strips against 5.56, 5.21, 3.85 and 3.84; 0.46 us an admission test. Missed high against the 0.05 to
0.3 band; the against-line (1 us) holds.

## Prediction 9: geometry.cu inside enumeration, median and edge boxes (written 2026-12-23T18:12:31.298Z)

Inputs: e2e --geometry (admission and strip tracks through geometry.cu, box splitting on the host as merged), boxes of
30 cells a side in slabs 1 and 3, one about the median admitted Halton seed and one about the admitted seed whose
sector 19 track comes closest to ADMIT_PX (the admission edge); synthetic images, 1,001 columns, one RTX 4090; host and
device time separated, the stages running one after another as in every earlier unit.

Prediction: exact tests per admitted member at 1.0 to 1.5 in the median boxes and 1.5 to 15 in the edge boxes; host box
splitting at 1.2 to 2.5 us an exact test; device admission at 0.3 to 0.6 us a test; identical keys against the merged
enumerator in every box.

Against: host box splitting above 4 us a test (then the host term alone exceeds 50 days of one thread at 1.15e12 tests,
and the projection needs a device enumerator before it means anything), or a key difference.

## Outcome of prediction 9 (2026-12-23T18:18:17.746Z)

| Box | Exact tests | Admitted | Tests per admitted | Host us a test | Device us a test | Keys identical |
|---|---|---|---|---|---|---|
| slab 1 median | 810,000 | 764,976 | 1.06 | 1.67 | 0.49 | true |
| slab 1 edge | 638,547 | 0 | unbounded | 1.48 | 0.51 | true |
| slab 3 median | 810,000 | 810,000 | 1.00 | 1.62 | 0.48 | true |
| slab 3 edge | 810,000 | 375,632 | 2.16 | 1.58 | 0.48 | true |

Median boxes hit (1.06 and 1.00). The slab 3 edge box hits (2.16); the slab 1 edge box misses: its 638,547 tests admit
none, since the lattice point nearest the edge seed and its box fall outside admission. Host splitting (1.58 to 1.67
us) and device admission (0.48 to 0.51 us) hit; keys are identical in all four; the against-line is not met. A box ratio
depends on where the box sits, so the slab-wide ratio stays the census sampler's.

## Note on the correction to prediction 7 (2026-12-23T18:41:39.965Z)

The 15-day and 83-percent figures of that correction used TorchTracker's geometry units and no host term. The
results record's projection, from outcome 9's units, supersedes them: 3.46e6 s serial (about 22 days on both GPUs),
with host box splitting the largest term at 1.87e6 s and admission plus strip tracks at 1.20e6 s (35 percent).

## Prediction 10: geometry.cu on slabs 1, 2, 4 and 5 (written 2026-12-23T18:41:39.965Z)

Inputs: the geometry subcommand at the fixed head (flag reset per call, exponent bounds), 32,768 Halton points of each
of slabs 1, 2, 4 and 5, sector 19 and the four strips, against TorchTracker.tracks and admit().

Prediction: zero rounding changes on every sky of every slab, largest difference under 1e-10 px, identical admission
decisions, and 0.25 to 0.6 us a member a strip.

Against: any rounding change or admission difference on any slab.

## Outcome of prediction 10 (2026-12-23T18:44:09.764Z)

Zero rounding changes on every sky of slabs 1, 2, 4 and 5, and identical admission decisions (40, 1,439, 3,062 and
2,058 of 32,768 admitted); 0.31 to 0.49 us a member a strip. The largest-difference band misses on slab 1: 1.6e-10 px on
59-1-4 and 2.6e-7 px on 73-1-4, every other sky at most 1.1e-11 px. An exploratory probe (scratch, output in this
entry) places both maxima at positions far off the strip, (13,492, -2,694) and (1,875,366, -1,633,361) px, where the
tangent-plane map is steep; over positions within STRIP_MARGIN of the strips (40,076 and 1,363,261 of them) the largest
differences are 5.8e-12 and 7.2e-12 px, and the scorer masks positions outside its strip. The against-line is not met.

## Prediction 11: device read rates and the e2e units after the timer fix (written 2026-12-23T20:03:43.111Z)

Inputs: the reads subcommand (index_select of 2^26 8-byte values from a 2 GiB float64 array, scattered by an odd
multiplier mod 2^28, and the same indices sorted), and the five e2e runs repeated after the fix that times each
sector's leave-one-out step under rest (e2e slab 3 median without geometry.cu; e2e --geometry on the four boxes).

Prediction: scattered reads at 5e9 to 4e10 a second and sorted reads at least 3 times faster; in the slab 3 median box
through geometry.cu the strip-track unit falls by 0.2 to 0.8 us an admitted member and rest rises by about the same,
with the serial projection within 10 percent of 3.46e6 s.

Against: scattered reads above 2e11 a second (the gather kernel's 6.2e11 a second would then sit within 3 times of
uncached reads, and the cache reading would need a profiler).

## Outcome of prediction 11 (2026-12-23T20:06:57.735Z)

Scattered reads 4.35e9 a second, a miss below the 5e9 band; sorted reads 1.69e10, 3.9 times faster (hit).
The against-line is not met: the gather kernel's 6.2e11 reads a second is 143 times the scattered rate. In the slab 3
median box the strip-track unit fell from 2.34 to 1.75 us and scoring rose from 1.90 to 2.52 us (hit); the
serial projection reads 3.46e6 s against 3.46e6 (hit). Keys are identical in all five runs, and the geometry.cu track
checks of the four boxes show zero rounding changes (at most 1.2e-8 px on slab 1, 6.9e-12 px on slab 3).
