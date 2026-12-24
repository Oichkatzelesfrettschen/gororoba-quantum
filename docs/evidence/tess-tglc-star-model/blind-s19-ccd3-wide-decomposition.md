# Wide cross-sector score: first-principles cost decomposition (design note, proposed)

Status: proposed. The wide record is closed at the narrow null (owner, 2026-12-23); this note scores no family. It
decomposes the measured cost of a wide score into the computations that are irreducible and the overhead that is not,
names a candidate mechanism for each removable term with its falsifier and cheapest test, and orders the tests. A later
wide score needs its own prediction record; every candidate here enters one as a hypothesis.

Counts are those of the lattice as built on slabs 1 to 5; the sector 19 covering of that lattice is open (the member
count's open item), and a covering family may hold more or fewer members.

Inputs: [the fused scorer units](blind-s19-ccd3-wide-fused-scorer.md), [the census](blind-s19-ccd3-wide-pattern-census-results.md)
and [the member count](blind-s19-ccd3-wide-member-count-results.md).

## The computation

For member m (a lattice point of the six-parameter family) and column r (the data column and 1,000 null offsets), the
score of sector s is S_s(m, r) = sum over bins b of w_b I_b(p_b(m) + d_r), a weighted sum of 150 to 200 three-hour
binned images read at the member's rounded track pixel p_b(m) shifted by the offset d_r. Each column is normalized per
member by the mean and variance of the other null columns (leave-one-out), the two sectors combine into J, and each
realization keeps the maximum of J over the family. Four stages produce it:

1. Enumeration: find the lattice points whose sector 19 track lies within 1 px of the reference track at every bin.
2. Admission geometry: the exact sector 19 track of each candidate (Kepler propagation, TESS offset, TAN and SIP).
3. Strip geometry: the sector 59 and 73 tracks of each admitted member.
4. Scoring: the gathers, the normalization, J and the maxima.

## Measured cost at the census count

Counts from the census (2.76e11 admitted points, an estimated 1.15e12 exact tests from its sampled tests per admitted
point, 2.05e11 members tested in either later sector, 8.86e10 of them in both, so 2.94e11 tested sector-members);
units from the slab 3 median box on the RTX 4090 Laptop GPU at 4d0127509.

| Term | Count | Unit | Seconds | Irreducible part |
|---|---|---|---|---|
| Box splitting (host) | 1.15e12 tests | 1.62 us | 1.87e6 | none: it locates the admitted set, which an analytic bound can give |
| Admission tests | 1.15e12 | 0.51 us | 5.9e5 | one sector 19 track per admitted point; the excess tests are 3.2 per admitted point |
| Strip tracks, four strips | 2.76e11 | 1.75 us | 4.8e5 | two tracks per member (one strip per sector), at interpolation cost; 1.33 us is the bare geometry.cu sum and 0.42 us the state setup, chunking and base-index construction around it |
| Gather kernel | 2.94e11 tested sector-members x 1,001 | 0.22 ns | 6.5e4 | the reads (0.39 ns a member in the e2e box, whose 810,000 members are 77 percent tested in both sectors against the census's 43 percent; 0.57 to 0.60 ns a member on the dense block, all tested in both) |
| Leave-one-out and maxima | 2.05e11 x 1,001 | 2.14 ns | 4.4e5 | two running sums and one maximum per member per column; 2.14 ns is the [e2e rerun base](blind-s19-ccd3-wide-fused-e2e-rerun-base.json) unit (2.12 on the slab 3 median rerun). The timed step runs both sectors over every member of its chunk; the count assumes members tested in neither sector drop before it (the e2e box holds none, so the drop is untimed), and as timed over all 2.76e11 admitted members the term reads 5.9e5 s |

Serial total 3.45e6 s with that drop (the fused record's 3.46e6 took the gather at the e2e box's sector mix), about 22
days on both GPUs, and 3.60e6 s as timed; device terms 1.58e6 s, about 10 days. The terms independent of the
column count (enumeration, admission, tracks: 2.94e6 s) carry 85 percent of the serial total, so a cut in realizations
alone moves the wall by at most 15 percent.

## GPU structure (measured, [device properties and copy rates](blind-s19-ccd3-wide-decomposition-gpus.json))

| Device | SMs | L2 | Shared memory per SM | Threads per SM | Memory bus | Copy rate (read plus write) |
|---|---|---|---|---|---|---|
| RTX 4090 Laptop GPU | 76 | 64 MiB | 100 KiB | 1,536 | 256 bit | 5.19e11 B/s |
| RTX 4070 Ti | 60 | 48 MiB | 100 KiB | 1,536 | 192 bit | 4.24e11 B/s |

Properties from `torch.cuda.get_device_properties`; the copy rate is the median of ten 1 GiB float32 `copy_` calls
(torch 2.15.0, CUDA 13.5).

The gather kernel's 6.2e11 reads a second stand 143 times above the measured scattered rate (4.35e9 a second) on the
same GPU (inference: L2 and L1 reuse across the 1,001 shifts of one member and across neighboring members; Nsight
Compute not run). One strip bin holds 280,466 to 815,104 pixels; in the gather's 8-byte (float2) layout that is 2.2 to
6.5 MB, so the 64 MiB L2 holds 10 to 30 bins of one strip at a time.

## ALU rates and the geometry profile (measured, [ALU rates](blind-s19-ccd3-gpu-alu-rates.json))

Each SIMT class ran eight register chains a thread, one class a process, while nvidia-smi sampled the SM clock every
50 ms; the two GPUs agree per SM clock within 1 percent on every class. Operations per SM per clock, RTX 4090 Laptop,
against the documented 8.9 rate (CUDA C++ Programming Guide 12.6, "Throughput of Native Arithmetic Instructions"):

| Class | Measured | Documented | Note |
|---|---|---|---|
| FP32 FFMA, register operands | 231 | 256 | ncu: 3.66 FMA warp instructions a cycle, issue 98.8 percent; the rest is loop control |
| FP32 FFMA, constant-bank operand | 197 | 256 | ncu: 3.12, issue 92.7 percent |
| FP16x2 and BF16x2 HFMA2 | 245 | 256 | 128 results a clock, two flops each |
| FP64 DFMA | 3.3 | 4 | 1/70 of FP32 here; the guide's ratio is 64:1 |
| INT32 IMAD | 62.6 | 64 | multiply-adds |
| SFU sine | 15.4 | 16 | |
| FP16 and BF16 tensor, FP32 accumulate | 494 | | flops; 490 on the 4070 Ti |
| FP16 tensor, FP16 accumulate | 969 | | 4070 Ti only (cuBLAS gemmEx, CUBLAS_COMPUTE_16F) |
| TF32 tensor | 257 | | |
| FP8 e4m3 tensor | 990 | | 971 on the 4070 Ti |

Under load the RTX 4090 Laptop holds 2.1 to 2.4 GHz on the SIMT rows and the FP16, BF16 and TF32 tensor rows, and
samples 1.71 GHz on the FP32 matrix product and 1.59 GHz on INT8; the 4070 Ti holds 2.4 to 2.85 GHz. A per-second rate
therefore misleads by up to a third, and the per-clock column is the one that compares across GPUs. Per clock the two
agree within 4 percent on every tensor row but INT8, which reads 460 on the RTX 4090 Laptop against 371 on the 4070 Ti;
that row's sampled clock is in doubt and its per-clock figure is open.

Nsight Compute on the two geometry.cu kernels during a member-count plane (RTX 4070 Ti; the workstation refuses counter
access): kepler_nodes keeps the FP64 pipe 89.5 percent busy with 9.3 of 32 lanes active a warp, and interp_project
88.5 percent with all 32. The geometry is FP64-pipe bound, so a float32 formulation (C10) moves its work to a class 70
times faster. kepler_nodes runs a fixed six Newton steps over a fixed eight-term Stumpff series, yet executes 9.34 threads
a warp instruction, with 12 percent of its branch targets divergent; its SASS holds 36 FP64 reciprocal seeds
(MUFU.RCP64H) and 39 subroutine calls, the compiler's sequences for FP64 division and square root (C12).

The member count's admission through geometry.cu (`--geometry`) keeps every count identical and runs the wide count in
2.3 s, against 7.8 s through the eager TorchTracker kernels with the track reduced on the device; slab 5 falls from 4.0 s
to 0.6 s, and its kernels from 37,583 to 5,777, busy 0.30 s of a 1.15 s span. The same counts took 38.2 s and slab 5 26 s
before the member count's Halton fix and the device reduction. The admission oracle is TorchTracker: on 50,000 slab 3 points it and the host
per-bin Kepler path (track_numpy) admit the same 4,673 points, with a largest pixel gap of 3.3e-7 px.

## Candidates

Each candidate states its mechanism, the unit it predicts, the falsifier and the cheapest test. None has run.

### C1. Row-interval enumeration on the device (removes box splitting)

Mechanism. Under the affine sector 19 model the admitted region of each prefilter bin is an ellipse-bounded slab, and
their intersection is convex, so along any lattice row (one lattice coordinate free, the others fixed) the candidates
form one interval. Per row the interval follows from one quadratic inequality per prefilter bin, widened by the
prefilter slack, intersected with the twelve half-spaces of the unit cube (the census's |u| <= 1 + 1e-12); exact tests
run only inside it. Slab 6 stays out until its prefilter model is taken about a feasible point (the census's open item).
A thread per row start over the bounding box wastes most threads (slab 1: 1,317 x 3,350 x 734 = 3.2e9 starts in the box),
so a coarse tile pass first discards tiles whose zonotope support bound already misses the radius. The member count shows the lattice on slabs 1 to 4
holds one plane along axes 4 and 5, so rows run along axis 0 (2,541 to 17,803 planes) over a 3-dimensional set of row
starts on those slabs. One GPU thread per row replaces the recursive host splitting. The widened interval holds exactly the cells that
pass the census's single-cell affine prefilter, so the exact tests stay at the census's prefilter passes (2.0 to 11.9
per admitted point by slab, 4.2 overall); a tighter model (second order, or affine about each sub-box's own center)
is what would cut them, and it is a separate test. The enumeration is a lattice-point scan of a convex body, the
setting of Fincke and Pohst's ellipsoid enumeration (Math. Comp. 44, 463, 1985, doi:10.1090/S0025-5718-1985-0777278-8);
`enumerate_slab`'s box test could also take the exact support function of the box's image (a zonotope) in place of its
interval bound, which is never looser.

Prediction. The host term vanishes, and the row intervals reproduce the census's prefilter passes on slab 3. Falsifier:
any census prefilter pass of slab 3 outside its row's interval, or an interval cell the single-cell prefilter rejects.
Cheapest test: the slab 3 census draws replayed against the row intervals of the same lattice, on one GPU, in minutes.

### C2. Interpolated geometry along rows (cuts admission and track units)

The 0.42 us of state setup, chunking and base-index construction around the bare kernel stays unless the stage runs
inside one kernel (C11); C2 and C3 act on the 1.33 us geometry sum.

Mechanism. Consecutive members of a row differ by one generator column, and the track is a smooth function of the
parameters. Exact Kepler and projection at anchors every K members of a row and cubic interpolation of each bin's pixel
position between anchors replace a Kepler solve and a SIP inverse per member per bin with a few multiply-adds.

A tensor variant interpolates over a 4-dimensional tile of the plane: at L members a side and degree p it needs exact
geometry at (p + 1)^4 anchors per L^4 members (625 per 4,096 at L = 8, p = 4).

Prediction. At K = 16 the interpolated pixel positions agree with geometry.cu within 1e-6 px, the rounded pixels agree
everywhere on the slab 3 median box, and the per-member geometry falls at least tenfold: admission from 0.51 to at most
0.05 us, and the 1.33 us strip geometry to at most 0.13 us, so the track unit with its 0.42 us setup reads at most 0.55
us. Falsifier: a rounding change on the median box at K = 16, or an error above 1e-5 px.
Cheapest test: the slab 3 median box of the e2e unit with an interpolating track stage against geometry.cu, keys and
rounded pixels compared.

### C3. Reachable-strip tracks (halves the track count)

Mechanism. A member is tested in one strip per sector, and the strip follows from its sector 19 position and velocity
before any later-sector track. Tracking only the reachable strip halves the four-strip work.

Prediction. The strip geometry falls from 1.33 us to at most 0.67 us (the track unit with its setup from 1.75 to at most
1.1 us) with identical keys. A member tested in neither sector (7.1e10 of 2.76e11) is known only from its track, since
testedness depends on the strip margin, so C3 claims the half alone. Falsifier: a member whose
reachable strip the rule misassigns (a key change). Cheapest test: the e2e median boxes of slabs 1 and 3.

### C4. Fused normalization and maxima (cuts the 2.14 ns term)

Mechanism. The leave-one-out mean and variance of column r follow from the member's sum and sum of squares over the
null columns minus column r's own terms, so one pass that keeps two running sums per member, then a second pass over the member's 1,001 values held in
registers or shared memory, gives every Z and the per-realization maximum without writing the members x 1,001 matrix
to memory. Today the step runs as separate torch operations over that matrix. The timed step runs `loo_device` in float64 for both
sectors, then J and three maxima. At the measured copy rate its 2.14 ns a member a realization moves about 1,100 bytes,
against 32 for one write and one read of a float64 value in each of two sectors, about 35 times more, so the step is
bound by its implementation (passes and launches), not by memory traffic. One thread cannot hold a member's 1,001
values in registers (255 registers a thread), so the epilogue takes one warp per member (32 columns a thread, sums by
warp shuffle) or shared memory per member (4 KiB in float32, 8 KiB in float64: 25 or 12 members per SM at 100 KiB). Shifted sums
(subtract a per-member reference before squaring) keep the float32 variance accurate (Chan, Golub and LeVeque 1983,
doi:10.1080/00031305.1983.10483115).

Prediction. Leave-one-out with maxima falls from 2.14 ns to at most 0.3 ns a member a realization, and the J maxima
agree with the torch path within 1e-6 on the narrow replay. The traffic floor, 32 B at the copy rate, is 0.06 ns; the
0.3 ns bound leaves room for the two passes and the reductions, and a result under 0.1 ns puts the epilogue at that
floor. Falsifier: a difference above 1e-5, or a unit above 0.6 ns.
Cheapest test: the dense lattice block of the gather unit with the fused epilogue, then the narrow null replay (1,587 s
today).

### C5. Locally adapted lattice steps (shrinks the member count)

Mechanism. `cs.generators` sets each step by the largest track response over the center and the 64 half-width corners
of the slab cube, so the step is the worst case over the slab. In sub-boxes where the response is smaller a coarser
local lattice still keeps the later-sector tracks within the lattice step, and the member count falls by the product
over the fine axes of the local over the global step.

Prediction (hypothesis). The response varies across a slab by at least 1.3 along each of the four fine axes, so local
steps cut the member count at least 2.5-fold. Falsifier: a response ratio below 1.1 on every fine axis of slab 3.
Cheapest test: the Jacobian of `cs.generators` at 1,000 Halton points of slab 3, its per-axis distribution against
the corner maximum. A changed lattice changes the family, so a gain here needs a new covering check and a new record.

### C6. Fewer null columns (cuts the column-dependent terms)

Mechanism. A sequential Monte Carlo p-value (stop after h null maxima exceed the data maximum) needs about h over p
realizations for a noise-like result, and the narrow result's p of 0.985 would stop after about h. The normalization
uses the null columns themselves, so the column count also sets the normalization noise.

Prediction. The gain reaches at most the 15 percent the column-dependent terms carry today, and up to about half the
wall once C1 to C4 remove the other terms. Falsifier: injection power at 100 columns more than 10 percent below power at
1,000 on the narrow injections. Cheapest test: the narrow injections rescored at 100 columns.

### C7. Detect per sector, then link (a different statistic)

Mechanism. Han et al. (arXiv:2611.18452) search each TESS sector alone over about 11,500 velocities, normalize each
path's signal-to-noise by random paths within 50 px, and link detections across sectors by Lambert's problem against
a time-reversed control. The per-sector search avoids the six-parameter lattice and the per-member orbit; the joint
two-sector coherence is given up, so a body below each sector's threshold is lost.

Prediction (hypothesis). Not a cost cut of this statistic: a different record with its own power. Falsifier for its
use here: its single-sector threshold at core 5,7 lies above the injected fluxes the narrow record recovers. Cheapest
test: the narrow record's sector 59 and 73 injections scored by a single-sector path search.

### C8. A denser covering lattice (hypothesis)

Mechanism. On slabs 1 to 4 the fine lattice is 4-dimensional and rectangular in the response basis. A lattice of lower
covering thickness covers the same region with fewer points; in two dimensions a hexagonal grid needs at least 20 percent
fewer trial vectors than a square one (Parker and Kavelaars, arXiv:1004.3287). The covering here is a worst-bin pixel
bound, not a Euclidean ball, so the gain is unmeasured and may be none. Cheapest test: the covering radius of the A4*
lattice against the present one under the record's worst-bin metric, on slab 3 test orbits.

### C9. Local affine prefilter per tile (cuts the exact-test excess)

Mechanism. The prefilter is affine about the slab center with 0.5 px of slack over 16 bins, and the exact tests run
2.0 to 11.9 per admitted point by slab (1.15e12 in all, 5.8e11 of them on slab 1 by its ratio). An affine model about
each tile's own center needs less slack, so fewer rejected cells reach the exact test.

A variant brackets the exact admission along each row by bisection from the affine interval's ends, then confirms
interior points once; it needs the exact admitted set to be one interval per row.

Prediction (hypothesis). Tests per admitted point fall below 2 on slab 1 and below 1.5 elsewhere, with no admitted
census draw lost. Falsifier: slab 1 stays above 3, or a census admitted draw fails the local prefilter. Cheapest test:
the census draws of slab 1 under tile-centered models.

### C10. Single-precision geometry with a double-precision guard band (cuts admission and track units)

Mechanism. geometry.cu runs in float64. On both cards a float64 matrix product runs at 0.0235 of the float32 rate
(measured, [device file](blind-s19-ccd3-wide-decomposition-gpus.json)), so a float32 Kepler and projection, with a
float64 rerun only for members whose admission distance lies within a guard band of 1 px or whose pixel coordinate
lies within a guard of a rounding boundary, can raise the geometry throughput many times over. Float32 carries about
7 significant digits: at 36 au a relative error of 6e-8 is about 6e-4 px at the TESS plate scale (inference), so the
guard must exceed that and the rounding guard sets the fallback fraction (a guard g flags about 4g of a member's bins).

Prediction (hypothesis). Admission decisions and rounded pixels equal geometry.cu's on the slab 1 and slab 3 boxes, the
fallback stays under 5 percent of members, and the geometry units fall at least fourfold. Falsifier: any changed
decision or rounded pixel, or a speedup under 4. Cheapest test: a float32 build of geometry.cu with the guard on those
boxes.

### C11. One persistent kernel from row to maxima (cuts setup and traffic)

Mechanism. Today each stage writes its tensors (parameters, tracks, base indices, the members x 1,001 matrix) to
device memory between launches from Python. A persistent kernel whose warps take rows from a global queue (76 SMs of
1,536 threads hold 3,648 resident warps on the RTX 4090 Laptop) can run the interval, the admission (stopping a member
at its first bin past 1 px, since 3.2 of every 4.2 tested cells fail), the reachable-strip tracks, the gathers and the
epilogue of C4 without leaving registers and shared memory.

Prediction (hypothesis). The 0.42 us setup term vanishes and rejected cells cost under half an admitted cell's test.
Falsifier: early exit saves under a factor 2 on rejected cells of the slab 3 edge box. Cheapest test: the admission
loop with early exit on that box against geometry.cu.

### C12. Division-free Kepler nodes (cuts kepler_nodes pipe time)

Measured (RTX 4070 Ti, Nsight Compute and cuobjdump of the b99de3a48 build). kepler_nodes has no data-dependent loop:
six Newton steps, each over an eight-term Stumpff series whose sixteen divisions a call are by compile-time constants.
Sm_89 has no FP64 divide instruction; the compiler emits a reciprocal seed, Newton refinement and a range test that
calls a slow-path subroutine per lane. The kernel executes 9.34 threads a warp instruction and 12.2 percent of its
branch targets diverge.

Mechanism (hypothesis). Lanes that take the division slow path run long sequences while their warp's other lanes
wait; zero numerators at the reference node (dt = 0) are one candidate trigger. Multiplying by precomputed reciprocals
of the Stumpff denominators removes those divisions and their range tests, and changes each term by at most an ulp.

Prediction (hypothesis). Threads a warp instruction rise above 24 and kepler_nodes time falls at least twofold, with
every admission decision and rounded pixel equal to geometry.cu's on the slab 1 and slab 3 boxes. Falsifier: a changed
decision or rounded pixel, or a speedup under 1.5. Cheapest test: the geometry unit
(`blind_s19_ccd3_wide_fused_unit.py geometry`) on those boxes, under a minute each, with Nsight Compute's
SourceCounters section naming the divergent lines first.

## Combined projection (inference)

If C1 (no host term, tests at the census's estimated 1.15e12), C2 (tenfold geometry), C3 (half the strip geometry) and
C4 hold at their predicted units, untested members drop before scoring, and the 0.42 us setup stays, the device terms
read about 5.8e4 s for admission (1.15e12 at 0.05 us), 1.35e5 s for tracks (2.76e11 at 0.07 plus 0.42 us), and 1.3e5 to
1.5e5 s for scoring (gathers over 2.94e14 tested sector-member realizations at 0.22 to 0.30 ns, and the epilogue over
2.05e14 member-realizations at 0.3 ns), about 3.2e5 to 3.4e5 s, or 2.0 to 2.2 days on both GPUs. With C11 removing the
setup term, about 2.0e5 to 2.3e5 s, or 1.3 to 1.4 days. The row scan of C1 is left out of both sums. The two-GPU rate of
1.83 RTX 4090 Laptop equivalents is the narrow null's measured ratio (0.83: 8,398 s against 10,088 s for shards of 1,216
and 1,215 chunks, [cross-sector results](blind-s19-ccd3-cross-sector-results.md)), unmeasured for the fused kernels.
Each factor is a prediction above; the product carries every one of their failures.

## Order of tests

Each test is one on-device unit of 1 to 10 minutes on one GPU, with its prediction written before the run; a unit that
would take longer runs on a fixed shard whose falsifier scales with it.

1. C4, the fused normalization: the dense block, then a quarter shard of the narrow replay (the whole replay takes
   1,587 s, outside the window) against null-maxima.tsv.
2. C1, row intervals: removes the largest term, testable on the retained census draws.
3. C10, single-precision geometry: one build flag and a guard, testable on the retained boxes. Its acceptance is equal
   decisions and rounded pixels; the bitwise test of the device admission guards the float64 port alone.
4. C12, division-free Kepler nodes, on the same boxes.
5. C2, interpolated geometry, then C3, reachable strips, and C9, tile-centered prefilters.
6. C11, the persistent kernel, once its parts pass.
7. The gather: after C4 and C11 it holds a fifth to a third of the projection (6.5e4 to 8.8e4 s of 2.0e5 to 3.4e5),
   so the shared-tile, deduplicated and texture variants the readers proposed come next, each against the dense block.
   The note's gather units (0.22 ns in the cost table, 0.39 ns on the e2e box, 0.57 to 0.60 ns on the dense block)
   are not yet one unit, and the L2 reuse behind them is inference until an Nsight Compute pass on the dense block.
8. C5 to C8: each changes the family or the statistic, so each needs its own record.

Results of C12, C10, C1, the gather profile and the 8-bit integer clock, against predictions committed before the runs,
are in [blind-s19-ccd3-wide-geometry-units-results.md](blind-s19-ccd3-wide-geometry-units-results.md): C1 passes,
C12 meets its speedup and misses its instruction-width and seed bounds, C10 is falsified at a 1.7 to 3.4-fold speedup, the
gather is L2-resident and latency-bound rather than issue-bound, and the streamed 8-bit clock comparison is falsified at
25 percent between the two cards.

## Prior work

A literature and library survey (raw report in the ignored review directory) read the following; each record here was
opened before citing.

- KBMOD (Whidden et al., AJ 157, 119, 2019, doi:10.3847/1538-3881/aafd2d): GPU shift-and-stack over linear pixel tracks
  with blocks of adjacent trajectories over precomputed likelihood images and a likelihood threshold. The threshold
  prunes members early, which a null that needs every member at every column cannot use; adjacent-trajectory blocks
  are the reuse the gather kernel already shows.
- Han et al. (arXiv:2611.18452, 2026): the per-sector search and Lambert linking of C7.
- Rice and Laughlin (arXiv:2010.13791) and Holman, Payne and Pal (arXiv:1910.06383): TESS shift-stacking with shifts
  shared per distance bin, so no per-member orbit arises.
- Bernstein and Khushalani (AJ 120, 3323, 2000, doi:10.1086/316868): the track as inertial motion plus a gravity
  perturbation, the smooth parameter dependence C2 relies on.
- Parker and Kavelaars (PASP, 2010, doi:10.1086/652424, arXiv:1004.3287): optimized shift-vector grids for long arcs (C8).
- Zackay and Ofek (arXiv:1411.5373): shared partial sums for a regular offset-by-slope family (the Fast Dispersion
  Measure Transform). The census bounds pattern sharing at a gain of 1.14 to 7.9 and the gather is 2 to 3 percent of
  the total, so shared partial sums act on a small term.
- Besag and Clifford (Biometrika 78, 301, 1991, doi:10.1093/biomet/78.2.301): sequential Monte Carlo p-values (C6).
- Fincke and Pohst (1985) and Chan, Golub and LeVeque (1983): C1 and C4.

The workspace already holds the nvcc kernels of the fused units (C1 to C4), torch, and cupy and numba (python-libraries
ledger); triton and islpy (MIT, polytope scans for C1) would be new dependencies. No library replaces C2's interpolation or C4's epilogue, which
are a few dozen lines of CUDA each. Among the works opened, none shares work across a separate 1,001-column
leave-one-out null or admits members through an orbit lattice.

## Adversarial read

An agy (Gemini Neon, low) read of this note and the member count found four defects, each fixed above: the 0.42 us
track setup that C2 and C3 leave in place, the cube bounds missing from C1's interval, a one-sector float32
baseline in C4's traffic comparison (now two-sector float64, 32 bytes), and a projection that took the lower gather unit
and the fused rate of the second GPU for granted. It proposed C9, C10 and C11 and the tile pass of C1; the float64
rate it stated from memory was replaced by the measured 0.0235. A second read (OpenCode Go, Savant, free) on the
fixed head found the C11 sum off by its own units, the float64 shared-memory size, and the thin admitted band behind
the covering gap; it proposed the tensor variant of C2 and the bisection variant of C9. Two further reads chosen by the
owner (OpenCode Go beam-contributor, free, and deepseek-v4.1-flash) found the gather unit taken at the e2e box's sector
mix (77 percent tested in both sectors against the census's 43), C2 and C3 unit predictions below the retained setup,
an all-coarse plane counted once per sample in the member-count script, and four empty planes left out of the slab 5
bound; the projection above carries those fixes. The reconciliation is in
[the review record](../../archive/reviews/wide-member-count/reconciliation.md).
