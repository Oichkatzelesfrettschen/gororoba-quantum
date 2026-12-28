# Whole-detector spatial phase controls

The retained ANU record `draw-2026-12-27T032429Z.json` supplies index 1,
value `94`, to one NumPy PCG64 stream. Camera 3 CCD 2 precedes camera 1
CCD 4. Each detector uses one white control and nineteen phase fields.
The simulation conditions on the observed spatial cross spectra. The
experimental unit is a whole detector across both spacecraft orbits.

Camera 1 CCD 3 uses a separate stream from the same record at index 2,
value `34424`. The same control and draw counts apply.

## What the simulations test

All three detectors reject the spatial phase model as a calibration for
the sky. On every detector the observed standardized pixel tail exceeds
all 19 simulations. Near missing pixels the direction reverses on camera 1
CCD 3. A time correlation test alone would miss both failures.

Each detector has 2,048 by 2,048 pixels. The data have 189, 190 and 194
three-hour bins for camera 1 CCDs 3 and 4 and camera 3 CCD 2, respectively.
Keep the epochs, gap, missing pixels, per-pixel means and root mean square
deviations of the residual mosaic. Center and scale each valid time series.
Set missing and constant pixels to zero for the Fourier transform.

For a draw, take the real two-dimensional Fourier transform of one independent
standard normal image. Divide each complex coefficient by its magnitude,
set the constant mode to one and call the resulting phase field U. Multiply
each standardized frame spectrum X_t by this same U. The inverse transform
gives a randomized field. Restore the mask. For the saved first draw,
restore the original scale and mean as well.

Before restoring the mask, the cross spectrum at each frequency satisfies
`(U X_t) conjugate(U X_s) = X_t conjugate(X_s)`. Parseval therefore
preserves the complete time Gram matrix and all circular spatial cross
correlations in exact arithmetic. Edges of the actual image do not wrap.
The equality need not survive the mask, scale restoration or nonlinear
cleaning. The draws are independent conditional on the measured spectra.
They share the sky's power, including power from real movers.

The independent white control has a new image per epoch. It loses the
lag-one correlation on all three detectors. In the original phase run,
float32 dot products miss the tolerance of 0.0001 times mean frame energy
in 93 comparisons of frame power and adjacent-frame inner products.
Replaying every miss with matching phase hashes reproduces every float32
value. Float64 accumulation reduces the largest discrepancy to 0.00000731.
The observed five most energetic frames hold 43.1%, 51.2% and 56.7%
of total standardized energy, respectively.

## Observed and simulated diagnostics

The [field diagnostics](whole-ccd/phase.tsv) use two digits for camera
and CCD. The pixel tail is the median over every eighth epoch of the
99.9th percentile of absolute standardized values on a four-pixel spatial
stride. The mask tail uses every valid pixel within two four-neighbor
dilation steps of a missing pixel. The core statistic measures the
standard deviation across 64 cores of each core's time-averaged spatial
root mean square on those epochs.

| Camera and CCD | Observed pixel tail | Range of 19 | Observed mask tail | Range of 19 | Observed core spread | Largest simulated spread |
|---|---:|---:|---:|---:|---:|---:|
| 1 / 3 | 2.760 | 2.397–2.425 | 2.234 | 2.334–2.466 | 0.0614 | 0.0088 |
| 1 / 4 | 2.346 | 1.955–1.985 | 2.358 | 1.885–2.034 | 0.1022 | 0.0099 |
| 3 / 2 | 2.380 | 1.793–1.816 | 2.244 | 1.757–1.851 | 0.0909 | 0.0182 |

The prediction that camera 1 CCD 3 would exceed all draws in both tails
fails at the mask. Camera 3 CCD 2 has a four-track maximum of 10.838,
above the simulated range of 8.272–9.798. Camera 1 CCD 4 lies inside
its range while still failing both pixel tests. A maximum can agree for
the wrong background.

The four-track diagnostic uses the field center to construct nearest-pixel
parallax displacements at 33, 45, 60 and 80 au with zero intrinsic velocity.
Apply each displacement to every detector position without wrapping.
Sum standardized values along each path and divide by the square root of
its valid count. Require 80% support. The reduction retains all 256
core-by-distance maxima per draw. The statistic omits the blind engine's
PSF, temporal cleaning, robust scoring, full velocity grid and selection
over filters. It supplies no discovery probability.

## Exposure loss at the orbit gap

The [time-window comparison](whole-ccd/window.tsv) samples 4,096 pixels,
one every 32 rows and columns from offset 16. For each time window,
standardize the supported residuals of each pixel again. Four bins
immediately before the gap carry 59.0%, 68.8% and 67.2% of the energy
under the open window. Closing the window separately within each orbit
changes the count of epochs with any support from 145 to 127, 146 to
128 and 163 to 132. It removes those four bins on every detector.

On [common support](whole-ccd/support.tsv) the two temporal residuals
agree exactly on both camera 1 detectors. On camera 3 they differ in
4,092 of 540,144 pixel-times, all in one epoch. The loss of exposure
explains most of the change in concentration. Compare forced and blind
recovery at equal coverage before attributing a gain to cleaner images.

The survey decision requires a 5% chance of any false detection per CCD.
Freeze a single maximum across all cores, shells, velocity banks, widths,
combinations and selectable decisions. With B exchangeable whole-search
controls, the conservative rank is (1 + number at least as large) / (B + 1).
Nineteen controls resolve 5% only at the largest order statistic. The
phase draws fail the distribution checks and cannot enter this rank.
Test a spatially varying model against separate blank fields and against
mixed scenes with catalogued movers before estimating survey depth.

## Do the winners follow the same path?

The [camera 3 trajectory comparisons](whole-ccd/paths.tsv) reconstruct
the printed distance and two tangent velocities against the original
bank. The second row of each pair restricts the comparison to the
163 epochs with enough samples on both sides of the temporal window.
The five-pixel winner near (213, 1966) moves two pixels at the midpoint,
from a 77.812 au template to one at 103.568 au. Its path shares 19
integer positions with the seven-pixel winner. Only 90 stay within two
pixels. The largest separation reaches 6.08 pixels on supported epochs.

At (1685, 942), all 194 integer positions agree at five and seven pixels.
Both filters see the same images. A separate sector 20 search tests this
94.153 au template. The tangent model retains 141 of the sampled paths
within two nominal pixels over the discovery interval. It uses the
measured observer trajectory, a constant velocity, distances 55 to
220 au among survivors, and three radial velocities. This set tests a
range of predictions and supplies no orbit probability.

The MAST sector lookup returns camera 3 CCD 1 for sector 20. The sector
18 query returns no detector at the predicted center. The sector 20
96 by 96 cutout at (112.381097, +80.966716) degrees passes its archive
check and covers 200 time bins. Its SHA-256 is
`4f535071ac73330c5301c7894259b27c72dc0533b59918da74c8ca7610e53e28`.
Both control sites respond positively to injected sources at all four
widths. The largest full-arc score over the 141 paths and four widths
is 3.388 at nine pixels. The orbit scores are 1.290 and 3.373. Of 117
translated searches, 97 reach at least that maximum. The nominal track
has a negative second-orbit score at every width. Sector 20 gives no
confirmation. The offsets overlap and the two positive controls do not
measure completeness at this body's unknown flux.

## Projection and arithmetic checks

The [replay summary](whole-ccd/verification.json) separates the
failed float32 comparisons by detector from their higher-precision
rechecks. The same summary counts forward and reversed velocity banks.
A direct inverse projection of a flattened batch changes integer paths
when some trajectories require more iterations than others. The opt-in
`--batch-wcs` route keeps the convergence test local to each trajectory.
All 384 ordered banks agree with the original scalar route on these
detectors. A new WCS needs its own check. The blind passes retain the
scalar route throughout.

## Five-pixel blind recovery

The scalar forward, reverse and faint grid7 searches cover all 64 cores
of each of the two remaining detectors. Each mode retains 200 ranked
peaks per statistic and per shell in each core. The peak coordinates,
rank sequences, shell maxima and float32 robust and plain maps agree
with the tables. The seven-pixel control repeats both reversed maxima
and all eight injected scores on core (0, 0). The separate sixteen-core
five-pixel pilot of camera 1 CCD 4 agrees on all 16 maxima and all 64
scores, including missing peaks.

| Camera and CCD | Reverse maximum | Recovered above that maximum | Above the injected shell's maximum | Missing listed peak | Same shell among single-threshold hits |
|---|---:|---:|---:|---:|---:|
| 1 / 4 | 7.5205 | 73 / 256 | 136 / 256 | 29 | 52 / 73 |
| 3 / 2 | 7.1591 | 243 / 256 | 247 / 256 | 0 | 192 / 243 |

The [distance comparison](whole-ccd/migration.tsv) tests the peak
selected within two pixels of the planted midpoint against the original
unrounded, zero-residual-velocity trajectory. Count epochs that have
enough temporal neighbors and can accommodate the 11 by 11 injection
stamp. This geometric criterion does not guarantee useful photometry
at every epoch. None of the corresponding unplanted forward sites
exceeds the single reversal. All 316 midpoint hits clear the orbit
balance test and stay within two pixels at every eligible epoch. The
prediction that at least one would leave this corridor fails. The
worst separation is 1.813 pixels.

The selected distance falls in an adjacent shell for 72 of those hits.
For short arcs the apparent angular velocity is approximately the
transverse relative velocity divided by distance. A change of distance
can be offset by a change in transverse velocity. The recovered shell
is therefore a noisy observation of the true shell. Forward-model
the joint response of distance, flux and rate before interpreting
shell counts as sky density. The present grid samples one intrinsic
velocity and associates distance with location.

## Does retaining several shells recover the planted distance?

The [shell counts](whole-ccd/shell-support.tsv) use all four ranked
lists within two pixels of a plant. Select a shell if its largest local
score exceeds the cutoff. Compare the selected set with the plant only
after selection. The common cutoff is the largest reversed score anywhere
on the detector. The other rule uses each shell's own reversed maximum.

| Camera and CCD | Cutoff | Any shell | Several shells | Only the correct shell | Correct shell absent among hits |
|---|---|---:|---:|---:|---:|
| 1 / 4 | Common | 73 | 62 | 7 | 4 |
| 3 / 2 | Common | 243 | 238 | 3 | 2 |
| 1 / 4 | Per shell | 151 | 114 | 22 | 15 |
| 3 / 2 | Per shell | 249 | 244 | 3 | 2 |

At the common cutoff, 300 of 316 sites admit several shells. The largest
score agrees with the global peak list at every hit. The true shell stays
above threshold in 310 cases. Of the 72 winning shells that miss the
planted distance bin, 66 have a qualifying alternative in the right bin.
Unequal thresholds cannot explain this ambiguity. The same locations in
the unplanted forward images yield zero hits by either rule. Those
512 predefined locations do not test the maximum over an entire CCD.
Four separate reversal cutoffs have no joint false-alarm calibration.

The per-shell rule lists 400 of 512 sites. At 17 of them only incorrect shells
pass. Counting successes in the known planted shell gives 383 of 512, which
answers a different question from detecting a source at any distance.
Keep the competing templates for orbit follow-up. Multiple scores on
one arc share pixels and do not supply independent positions. A set of
qualifying shells has no calibrated probability of containing the truth.
A separate arc can test whether these alternatives predict distinct
positions and whether the correct one survives.

## Comparing widths and combinations

The [single-width estimates](whole-ccd/counts.tsv) fit a Gumbel law
to each set of 64 reverse maxima. Under the independent, identical
core model the maximum's quantile at upper probability p is
`location + scale * log(64 / -log(1-p))`. At p = 0.05, five pixels
lists 125, 49 and 223 of 256 on cameras and CCDs 1/3, 1/4 and 3/2.
The indicator requires a printed score more than 0.00055 above
threshold. Missing scores count as misses. The [cell intervals](whole-ccd/cells.tsv)
condition on those thresholds and use 16 planted sites per cell.

The [subset counts](whole-ccd/subsets.tsv) combine decisions on identical
sites. At the individual model cuts the union of four widths adds 0, 9
and 1 hits over the best single width on each field. Dividing 0.05
equally across four model tails gives 128, 38 and 221 hits, against
142, 49 and 228 for the best individual width. Those best widths were
identified after inspection. Equal division only addresses four
single-width tests under their fitted marginal models. Fusion before
selection and sequential filters need their own control maxima. Keep
the 15-pixel default until the full comparison qualifies.

The five-pixel CCD 4 search recovers the three catalogued objects.
Its additional listed peak at (769, 878) scores 7.746 below the modeled
8.0164 single-width cutoff. The independently followed CCD 4 position
at (117, 1901) instead scores 5.9190 in shell 1 and 6.2225 in shell 2.
Both miss their own reversal thresholds, 6.0493 and 6.3816. This
illustrates the cost of treating a nondetection at one width as evidence
against motion. All five camera 3 admissions also miss their single-width
model cutoff. The label in an admission file records a search outcome,
without establishing a discovery.

Run `whole_detector_counts.py` from an empty directory with the TESS
and background analysis modules on the Python import path. Compare
counts.tsv, cells.tsv and subsets.tsv byte for byte with whole-ccd.
The historical sensitivity script includes the 11-pixel controls
where available and both completed five-pixel fields.

## Which combinations can change the decision?

At a fixed track let M be the largest of the four standardized
scores and zero. The minimum, mean, maximum, median and root mean
square of positive parts on any subset are at most M. Each pair's
correlation matrix has equal diagonal entries. Adding the same ridge
to both keeps the vector of ones an eigenvector, so the normalized
generalized least squares weights are equal. The four triples and
the quadruple can have negative weights and exceed M. Thus the maximum
of the 70 score columns equals the maximum of M and those five signed
scores in exact arithmetic. If all four scores are negative the
one-sided combination supplies zero. A signed counterexample in
test_tess_selection.py rules out dropping the five scores in general.

This identity does not cover sequential backgrounds or separate
normalization of each choice. The optional training argument to
`ccd_ranks` freezes a mean and standard deviation for each shell,
bank and choice using the maximum across cores in each training CCD.
A common scale can change power. It cannot guarantee equal tails.
Use disjoint training and ranking CCDs and declare one rule before
inspection. Selecting the better of raw and scaled results requires
including both in a common calibration. Distinct labels and unequal
arrays alone cannot establish independent skies.
