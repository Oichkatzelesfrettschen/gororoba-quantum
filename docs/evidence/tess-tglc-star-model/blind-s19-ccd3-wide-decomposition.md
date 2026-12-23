# Wide cross-sector score: first-principles cost decomposition (design note, proposed)

Status: proposed. The wide record is closed at the narrow null (owner, 2026-12-23); this note scores no family. It
decomposes the measured cost of a wide score into the computations that are irreducible and the overhead that is not,
names a candidate mechanism for each removable term with its falsifier and cheapest test, and orders the tests. A later
wide score needs its own prediction record; every candidate here enters one as a hypothesis.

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

Counts from the census (2.76e11 admitted points, about 1.15e12 exact tests, 2.05e11 members tested in either later
sector); units from the slab 3 median box on the RTX 4090 Laptop GPU at 4d0127509.

| Term | Count | Unit | Seconds | Irreducible part |
|---|---|---|---|---|
| Box splitting (host) | 1.15e12 tests | 1.62 us | 1.87e6 | none: it locates the admitted set, which an analytic bound can give |
| Admission tests | 1.15e12 | 0.51 us | 5.9e5 | one sector 19 track per admitted point; the excess tests are 3.2 per admitted point |
| Strip tracks, four strips | 2.76e11 | 1.75 us | 4.8e5 | two tracks per member (one strip per sector), at interpolation cost |
| Gather kernel | 2.05e11 x 1,001 | 0.39 ns | 8.0e4 | the reads |
| Leave-one-out and maxima | 2.05e11 x 1,001 | 2.14 ns | 4.4e5 | two running sums and one maximum per member per column |

Serial total 3.46e6 s, about 22 days on both GPUs; device terms 1.59e6 s, about 10 days. The terms independent of the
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

## Candidates

Each candidate states its mechanism, the unit it predicts, the falsifier and the cheapest test. None has run.

### C1. Row-interval enumeration on the device (removes box splitting)

Mechanism. Under the affine sector 19 model the admitted region of each prefilter bin is an ellipse-bounded slab, and
their intersection is convex, so along any lattice row (one lattice coordinate free, the others fixed) the candidates
form one interval. Per row the interval follows from one quadratic inequality per prefilter bin, widened by the
prefilter slack; exact tests run only inside the widened interval. The member count shows the lattice on slabs 1 to 4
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

Mechanism. Consecutive members of a row differ by one generator column, and the track is a smooth function of the
parameters. Exact Kepler and projection at anchors every K members of a row and cubic interpolation of each bin's pixel
position between anchors replace a Kepler solve and a SIP inverse per member per bin with a few multiply-adds.

Prediction. At K = 16 the interpolated pixel positions agree with geometry.cu within 1e-6 px, the rounded pixels agree
everywhere on the slab 3 median box, and the per-member admission and track units fall at least tenfold (0.51 and 1.75
us to at most 0.05 and 0.18 us). Falsifier: a rounding change on the median box at K = 16, or an error above 1e-5 px.
Cheapest test: the slab 3 median box of the e2e unit with an interpolating track stage against geometry.cu, keys and
rounded pixels compared.

### C3. Reachable-strip tracks (halves the track count)

Mechanism. A member is tested in one strip per sector, and the strip follows from its sector 19 position and velocity
before any later-sector track. Tracking only the reachable strip halves the four-strip work.

Prediction. The strip-track unit falls from 1.75 us to at most 1.0 us with identical keys. Falsifier: a member whose
reachable strip the rule misassigns (a key change). Cheapest test: the e2e median boxes of slabs 1 and 3.

### C4. Fused normalization and maxima (cuts the 2.14 ns term)

Mechanism. The leave-one-out mean and variance of column r follow from the member's sum and sum of squares over the
null columns minus column r's own terms, so one pass that keeps two running sums per member, then a second pass over the member's 1,001 values held in
registers or shared memory, gives every Z and the per-realization maximum without writing the members x 1,001 matrix
to memory. Today the step runs as separate torch operations over that matrix. At the measured copy rate its 2.14 ns a
member a realization moves about 1,100 bytes per matrix element, against 8 for one write and one read of a float32
value, so the step is bound by its implementation (many passes and launches), not by memory traffic. Shifted sums
(subtract a per-member reference before squaring) keep the float32 variance accurate (Chan, Golub and LeVeque 1983,
doi:10.1080/00031305.1983.10483115).

Prediction. Leave-one-out with maxima falls from 2.14 ns to at most 0.3 ns a member a realization, and the J maxima
agree with the torch path within 1e-6 on the narrow replay. Falsifier: a difference above 1e-5, or a unit above 0.6 ns.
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

## Combined projection (inference)

If C1 (no host term, tests at the census's 1.15e12), C2 (tenfold geometry units), C3 and C4 all hold at their
predicted units, the device terms read about 5.9e4 s for admission (1.15e12 at 0.05 us), 2.8e4 s for tracks (2.76e11 at
0.1 us), and 1.4e5 s for scoring (2.05e14 member-realizations at 0.39 plus 0.3 ns), about 2.3e5 s, or 1.5 days on both
GPUs at the census count (a combined rate of 1.83 RTX 4090 Laptop equivalents). Each factor is a prediction above;
the product carries every one of their failures.

## Order of tests

1. C4, the fused normalization: the largest device term after C1, testable on the existing dense block and narrow
   replay.
2. C1, row intervals: removes the largest term, testable on the retained census sample.
3. C2, interpolated geometry.
4. C3, reachable strips.
5. C5 and C6: each changes the family or the statistic, so each needs its own record.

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
- Parker and Kavelaars (PASP 122, 549, 2010, doi:10.1086/652424): optimized shift-vector grids for long arcs (C8).
- Zackay and Ofek (arXiv:1411.5373): shared partial sums for a regular offset-by-slope family (the Fast Dispersion
  Measure Transform). The census bounds pattern sharing at a gain of 1.14 to 7.9 and the gather is 2 to 3 percent of
  the total, so shared partial sums act on a small term.
- Besag and Clifford (Biometrika 78, 301, 1991, doi:10.1093/biomet/78.2.301): sequential Monte Carlo p-values (C6).
- Fincke and Pohst (1985) and Chan, Golub and LeVeque (1983): C1 and C4.

Libraries already in the workspace cover every candidate: the nvcc kernels of the fused units (C1 to C4), torch, cupy,
numba and triton; islpy (MIT) scans polytopes for C1. No library replaces C2's interpolation or C4's epilogue, which
are a few dozen lines of CUDA each. Among the works opened, none shares work across a separate 1,001-column
leave-one-out null or admits members through an orbit lattice.

## Adversarial read

Pending.
