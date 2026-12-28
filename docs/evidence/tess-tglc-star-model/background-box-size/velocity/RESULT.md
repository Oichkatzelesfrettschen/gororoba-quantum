# Five-pixel sensitivity to signed eastward motion

[Signed bank extension and follow-up controls](SIGNED.md)

The blind search recovers **299 of 512** moving plants along their
paths at the frozen five-pixel reversal cuts. Of those, **92** win
in a different distance shell. The geometry requires at least 20
of these 92 misassignments. The other 72 admit a path in the correct
shell before deduplication and score selection. These data measure
conditional sensitivity. Keep the 15-pixel default. The 5% probability
of any false detection per CCD across all search choices remains
unqualified.

## Blind recovery

Each row contains 64 sites. Rates are arcseconds per day in local east.
Gains and losses compare strict hits with the zero-motion injections
at those exact sites. Wrong means wrong_strict in the summary. The
wrong_midpoint column includes the one extra wrong-shell peak at +18.

| Camera / CCD | Rate | Midpoint | Strict | Wrong | Zero | Gains | Losses |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 / 4 | −18 | 18 | 18 | 11 | 16 | 7 | 5 |
| 1 / 4 | −6 | 22 | 22 | 11 | 20 | 7 | 5 |
| 1 / 4 | +6 | 20 | 20 | 4 | 20 | 4 | 4 |
| 1 / 4 | +18 | 13 | 13 | 8 | 17 | 3 | 7 |
| 3 / 2 | −18 | 60 | 60 | 17 | 61 | 2 | 3 |
| 3 / 2 | −6 | 62 | 62 | 14 | 60 | 3 | 1 |
| 3 / 2 | +6 | 62 | 62 | 9 | 60 | 2 | 0 |
| 3 / 2 | +18 | 43 | 42 | 18 | 62 | 1 | 21 |

The two cuts are 7.5205 and 7.1591. The unplanted forward lists
have zero hits at the 512 sites. The moving lists omit a nearby
peak at 32 and 15 sites respectively. They remain in the denominator.

* The speed prediction holds on both detectors. At absolute rates
  6 and 18, strict hits fall from 42 to 31 and from 124 to 102 out
  of 128. The second prediction fails on camera 1 CCD 4 by equality.
  Midpoint and path counts agree at both speeds. On camera 3 CCD 2
  they disagree once at +18. At column 1965, row 473, the peak
  scores 8.6364 but stays within two pixels in only 161 of 163 bins.
  Its worst error is 2.0305 pixels. Even the best available bank
  cannot pass the full path rule there.
* Equal totals on camera 1 CCD 4 hide 21 gains and 21 losses. Of 16
  sites without a geometric match, four were zero-motion hits. On
  camera 3 CCD 2 all 22 such sites were zero-motion hits. Removing
  those 22 leaves 226 moving versus 221 zero-motion hits on the
  remaining 234 sites. This decomposition locates the missing
  coverage. Conditioning on coverage changes the population.
* The strict counts by increasing flux factor are 3, 10, 22, 38 and
  52, 57, 58, 59. By increasing distance they are 15, 19, 21, 18
  and 60, 63, 58, 45. Each marginal cell contains 64 injections.
  The individual rows support joint comparisons with four sites per
  factor, distance and signed rate. Sites share cores, exposures
  and calibration. Independent binomial errors would require more
  assumptions.
* Among wrong-shell hits, even the two endpoints rule out a true-shell
  match for 5 of 34 and 14 of 58. Checking the full arc raises the
  second count to 15. All 94 strict recoveries outside the nominal
  speed disk shift inverse distance in the compensating direction
  predicted by the linear model below. This diagnostic follows the
  original design and uses the same trials. It supplies no independent
  confirmation of an object's distance.

## Why motion can change the inferred distance

For unit line of sight n, local east vector e, midpoint distance d and
intrinsic east rate μ in radians per day, the sight line follows

    normalize(d n + (t − t0) d μ e − (p(t) − p(t0))).

Here p is the TESS position in au. The rates measure residual motion.
They exclude the apparent reflex motion of the observer. At first order,
matching a trial at distance D requires a transverse angular velocity
μ e + u (1/D − 1/d), with u the observer velocity projected on the sky.
The squared norm changes from μ² by

    2 μ (e · u) (1/D − 1/d) + |u|² (1/D − 1/d)².

A negative first term is necessary to reduce the required angular speed.
The trial speed limit also changes with D. Curvature, discretization
and pointing matter. The sign alone cannot establish an orbit.
Use a straight-line least-squares fit to p over all bins for the sign
diagnostic. At 18 arcseconds per day, d times the angular rate exceeds
the bank's escape speed at d + 1 au for d of 45, 60 and 80 au.
The injected 45, 60 and 80 au distances fall between bank samples.
The disk comparison evaluates the continuous bound at the input distance.

### Which paths can the bank represent?

For each core, project the unpruned trial bank with its own WCS and
round each trial displacement to integer pixels. At each plant require
a **single** midpoint offset from the 13 lattice points in a disk
of radius two pixels. First test the two endpoints of its eligible arc.
Test all intervening eligible times for each survivor. Retain existence
per shell. Early exit within a shell after a match preserves existence.
Ignoring deduplication and mask failures gives an upper bound on the
attainable path count. A geometric pass grants neither signal nor
a place among the reported peaks.

| Camera / CCD | Rate (arcsec/day) | Endpoints in true shell | Full arc in true shell | Full arc in any shell |
|---|---:|---:|---:|---:|
| 1 / 4 | −18 | 48 | 48 | 64 |
| 1 / 4 | −6 | 64 | 64 | 64 |
| 1 / 4 | +6 | 64 | 64 | 64 |
| 1 / 4 | +18 | 50 | 48 | 48 |
| 3 / 2 | −18 | 48 | 48 | 62 |
| 3 / 2 | −6 | 64 | 64 | 64 |
| 3 / 2 | +6 | 64 | 64 | 64 |
| 3 / 2 | +18 | 50 | 42 | 44 |

Each row has 64 sites. At 80 au **all 32** +18 plants lack a path
in the whole bank. At −18 the bank can match 30 of 32, all outside
the planted shell. On camera 3 CCD 2 another six +18 plants at 60 au
lack a true-shell path, including four without any path. A deeper image
alone cannot recover those missing trajectories under the strict rule.
A [sign reversal](swapped.tsv) at exactly the same sites tests the
placement explanation. Across both assignments the same 64 fast
80 au sites admit 60 westward paths and zero eastward paths. Every
admissible westward path there uses a different shell. This second
calculation uses geometry only. It adds zero image injections.
At 60 au the reversed assignment changes the exclusions. On camera 3
CCD 2 seven eastward and one westward site lack a path in their
planted shell, with five and one respectively missing any path.

A discriminating next test adds a bank in apparent angular velocity
on held-out sites, scores all choices in the same null trials and
rotates the signs through identical sites. Opposite signs in this
experiment occupy different pixels.

## Measurement rules

The [prediction](PREDICTIONS.md) precedes the moving searches. Number
the cores c = 16a + 4b + h, with each digit between 0 and 3. At offset
m the rate, factor and distance indices are a + m, b + m and h + m
modulo four. For any fixed m this is a permutation of all 64 triples.
Each detector therefore has four trials per cell, one at each offset.
The assignment ties the within-core location at a given rate to the
core row group. Neither a randomized motion effect nor a population
average follows from a difference between rates.

Each detector uses 64 cores. The two zero-rate peak tables on core
(0, 0) match their originals byte for byte before each search. All
512 old control sites also reproduce under path reconstruction. The
five-pixel pass changes only the injected trajectories. Each flux is
0.91 electrons per second times 0.55, 0.65, 0.75 or 0.85. Each core
contributes its 200 highest listed SNR peaks. Choose the highest
within two pixels of the planted midpoint. Retain missing listings
as misses. Check the full-CCD reversed maximum against the retained
threshold and require a strict excess in the printed scores.

For a path hit require at least one eligible bin and separation at
most two pixels throughout. Reconstruct the winner from its printed
velocity components and distance by unique lookup in the original
bank. Use the rounded path at the peak position. Compare with the
continuous injected track at epochs with at least four neighbors on
each side between 1.5 and 3 days and a rounded plant center at least
five pixels inside the padded tile. These are time and geometry
conditions. They do not assert a finite measurement at every pixel.
The `n` column in [sites.tsv](sites.tsv) counts comparison epochs
and is zero for unlisted peaks. In [geometry.tsv](geometry.tsv) it
counts eligible epochs even when the peak is missing.

## Whole-detector controls

[The phase experiment](../spatial-phase.md) preserves the temporal
Gram matrix before remasking. That identity constrains second moments.
It does not constrain the local extremes of a nonlinear search.
The [retained maxima](maxima.tsv) list camera and CCD, image label
and 64 core maxima in the source array's flattened order. Take the
maximum over four diagnostic tracks per core. Compare the observed
image with 19 conditional phase fields. Hold the white control apart.
Check each field's extrema, median and rank against [the original
diagnostics](../whole-ccd/phase.tsv).

| Camera / CCD | Field rank | Unique high cores | Unique low cores | Outside | Other images | Outside rank |
|---|---:|---:|---:|---:|---:|---:|
| 1 / 3 | 2 | 10 | 2 | 12 | 2–10 | 1 |
| 1 / 4 | 7 | 5 | 5 | 10 | 4–10 | 2 |
| 3 / 2 | 1 | 10 | 3 | 13 | 1–10 | 1 |

Rank one means largest among 20, counting ties against the image.
At each core count an image only if it beats or falls below every
other image strictly. Apply that rule symmetrically to all images.
The spatial extension follows inspection of the old global diagnostics.
The two most extreme counts exceed all simulated counts as predicted.
Camera 1 CCD 4 ties a simulation despite an ordinary global maximum.
The cores share backgrounds. The simulations share the measured sky.
These are descriptive checks. They cannot provide independent skies
or a 5% joint false-alarm threshold for a full blind scan.

## Sector 20 mask replay

The [existing protocol](../../PREDICTIONS-blind-s19-cam3-ccd2-sector20-masked.md)
replays on the pinned cutout. Masking at 1,000 electrons per second
with two pixels of growth removes 939 of 9,702 pixels. The source
cube, time, family and masked cube match the pinned digests. All
18 compared files match byte for byte, including the 12 injection
tables. The forced forward rank is 0.135567 and the reversed rank
is 0.047982 against 0.005. These are local place ranks.

| Flux (e/s) | Ring before → after masking | Gains / losses | Clear before → after masking | Gains / losses |
|---|---:|---:|---:|---:|
| 0 | 0 → 0 | 0 / 0 | 0 → 0 | 0 / 0 |
| 0.26 | 5 → 4 | 2 / 3 | 5 → 7 | 4 / 2 |
| 0.40 | 10 → 11 | 3 / 2 | 14 → 13 | 0 / 1 |
| 0.50 | 12 → 16 | 4 / 0 | 15 → 15 | 0 / 0 |

Each column compares 16 matched members and coordinates at injection
rank ≤ 0.01. The unmasked ring comes from the earlier retained series.
Moving from the ring to clear positions at 0.26 gains two and loses
two unmasked, gains five and loses two masked. Moving changes the
background sampled. Masking changes the score map even at clear sites.
The best recovery of seven falls short of the required twelve.
The [original conclusion](../../blind-s19-cam3-ccd2-sector20-masked-results.md)
stands. The read cannot exclude the source at the target flux.
A replay adds reproducibility. Independent positions remain necessary.

## Replay

Run in the background-box-size directory with its parent and the
repository's gororoba_quantum on PYTHONPATH. ORIGINAL holds c14
and c32 with binned, stage2 and their previous five-pixel lists.
PHASE holds sim13, sim14 and sim32 with draws.jsonl. MOVING is an
existing output directory with fresh field names. The blind run
uses the fused backend with floating point fusion disabled in Triton.
A score run requires the input mosaics. The three summary commands
on retained files need neither mosaics nor a GPU.

```sh
set -eu
PYTHON=${PYTHON:-python3}
export TRITON_DEFAULT_FP_FUSION=0
export GOROROBA_WORKERS=3 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for field in 14 32
do
    "$PYTHON" velocity_search.py "$field" "$ORIGINAL/c$field" "$MOVING/c$field"
done
"$PYTHON" velocity_controls.py "$MOVING/maxima.tsv" --extract "$PHASE"
"$PYTHON" velocity_geometry.py "$ORIGINAL" "$MOVING/geometry.tsv" --workers 3
"$PYTHON" velocity_geometry.py "$ORIGINAL" "$MOVING/swapped.tsv" --workers 3 --flip
"$PYTHON" velocity_recovery.py "$MOVING/sites.tsv" --extract "$ORIGINAL" "$MOVING" --geometry "$MOVING/geometry.tsv"
"$PYTHON" velocity_controls.py velocity/maxima.tsv
"$PYTHON" velocity_recovery.py velocity/sites.tsv --geometry velocity/geometry.tsv
"$PYTHON" velocity_mask.py
```

The two searches use the same code. The committed driver additionally
restores the process settings after use and rejects a rate map on
non-grid modes before loading the mosaic. The spatial ranks, paired
mask changes, sign test and geometry checks are exploratory. No
threshold or bank changes follow from these tests.
