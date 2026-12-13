# ED138 calibration and recovery protocol

**Design only. The blind search stays closed.** Freeze the
[parameters](ed138-calibration.toml) and the analysis implementation
before extracting new field photometry. The five ED138 fields already
have measured outcomes. Only the designated new fields test calibration
prospectively. This protocol cannot recover either historical forecast.

## Question and predictions

The [bounded refit](support-refit.md) restores support in sectors 93
and 104. Both miss the forward cut. Sector 12 fails reversal even with
a large forward contrast. Han et al. (arXiv:2610.40106v1, pp. 1-2)
use TICA images, individual effective point-spread functions (ePSFs),
inverse-variance weighting and twenty injections per sector. Here
SPOC three-hour bins hold the acquisition fixed. This experiment
isolates template and weighting changes. TICA and native-cadence
comparisons require a separate design.

For exploratory retrospective checks, predict that weighting reduces the absolute sector 12 reversal and
that bin-specific templates increase the sector 93 and 104 forward
contrasts, averaged over the other factor on common support. A tie
or the opposite sign refutes that prediction for that sector. Predict
that the primary arm satisfies every calibration and recovery gate.
A failed gate refutes that joint prediction. Missing data withhold
judgment. Report every failure even if another arm passes.

## Freeze inputs before scoring

1. Verify the four file digests in the parameter record and all 38
   original inputs. Replay the earlier method first. Require the ten
   partial contrasts within 0.0001 of the unrounded scores recomputed
   from refit-contrasts.tsv. Preserve the old detector exclusions.
2. Use the same camera, CCD, sector and crop dimensions as the refit.
   For each sector translate the crop by integer multiples of 180
   detector pixels in both axes, excluding (0,0). Retain fully illuminated
   crops on the same CCD outside the original tiles and all previously
   studied fields. Exclude overlaps using archive footprints before
   downloading flux. Use synthetic detector tracks for the null fields.
   Translate the uncorrected original detector path by the crop
   displacement and apply only the destination registration shift.
   This preserves detector motion without claiming a sky ephemeris
   for a fictitious object.
3. Count Gaia DR3 sources with G from 10 through 18 in each footprint.
   Keep positive densities within a factor of two of the original.
   Rank by absolute log density ratio, then increasing detector column
   and row of the lower left pixel. Select the first four disjoint
   eligible fields. Commit the complete candidate table, exclusion
   reasons, selected physical coordinates, catalog queries, counts and
   hashes before opening their light curves. Never replace a failed
   field after selection. Fewer than four fields withhold the sector.
4. Retain acquisition identifiers, checksums, timing headers, observer,
   coordinate units, calibration versions, quality cuts and mask counts.
   Verify overlaps and the science boundary on the final crop. Reject
   a persistent zero pixel or nonfinite binned image. Retain the original
   quality-zero cut and 80000 electrons/s saturation cut with seven
   vertical neighbors above and below.

## Independent registration and timing

Use TESS-centered Horizons ICRF coordinates. Convert sexagesimal RA
from hours and decimal RA from degrees according to each response.
Reconstruct observer midpoint TDB from the FITS reference epoch,
time scale, exposure convention and barycentric correction. Remove a
correction only when the headers establish its application and sign.
Reject ambiguous clocks. Compare linearly interpolated hourly target-direction unit
vectors, normalized before projection, with direct Horizons samples at
every accepted exposure in both directions. Withhold if
any projected discrepancy exceeds 0.05 pixel. Average projected
positions over accepted exposures. Reflect observer time about the
midpoint of the first and last accepted exposure times before
projecting the reverse path. Keep data fixed.

Propagate Gaia DR3 positions to the observation epoch using both
proper motions. Use G 10 to 14 stars with finite motions, at least
four pixels inside the crop and at least four pixels from any other
G <= 14 star. Match unique mutual nearest unsaturated maxima within
three pixels in the temporal median. Centroid a 3 by 3 patch with
nonnegative weights above the median of its surrounding 5 by 5 ring.
Reject zero total weight and contaminated patches. Exclude every star
within six pixels of either target path. Split by the low bit of
SHA-256 of each decimal Gaia source ID (ASCII, without whitespace).
Use even hashes to
fit a translation by coordinate medians, then measure errors on odd-hash
IDs. Require 30 matches in each split and five check stars per quadrant
about the crop center. Withhold above a median error of 0.5 pixel or
a 90th percentile of one pixel on check stars. Record unmatched counts
and both residual maps. Apply the training translation to source and
track coordinates alike. Never recenter on the moving-source score.

## Common-support factorial comparison

Fit the stars and plane as in the bounded refit. In each arm use
the same residual cube. The replay above uses the old support.
M0 below uses the new common support and can differ from the replay. Use either its median ePSF grid or the
bin's own fitted grid. Sample each at the same subpixel position.
Normalize each sampled 11 by 11 template to unit sum on the entire
aperture before masking. Reject nonpositive sums. The coefficient
then measures aperture flux. A mask never rescales the flux unit.

Keep a pixel only with three finite background samples on each side
1.5 to 3 days away, outside radius three of the trial path at those
times. Subtract the pooled median. Require a finite current value,
60 valid pixels and at least half of the full centered energy for
both templates. Intersect masks across arms. For valid template
values k, use h = k - mean(k), D = sum(h squared), and
a = sum(h times image) / D. Reject nonpositive D. The intercept
is mean(image) - a times mean(k).

For each pixel estimate its noise scale from the allowed temporal
background samples as 1.4826 times their median absolute deviation.
Exclude pixels with nonpositive or nonfinite scale before all support
tests. For weights use the median template in every arm. Propagate
the diagonal variances as V = sum(h squared times scale squared) / D
squared. For a target and offset pair, weight each shared bin by
1 / (V_target + V_offset) or by one. Apply the same weight to both
members of that difference. Current target amplitude never sets its
weight. This variance proxy omits covariance and uncertainty in the
temporal median. Record the bin-to-median D ratio and independently propagated
bin-template variance for each fit. Shared proxy weights isolate
template changes. The empirical controls test their adequacy.
Effective size measures weight concentration only. Neighboring
offsets share pixels and temporal samples.

Use the original 42 linearly spaced offsets from 8 through 48 pixels
on each side of the endpoint chord. Within each direction intersect
available bins for target and both signs of an offset, across all four
arms. Require 50 common bins and effective sample size
(sum weights) squared / sum(weights squared) at least 30 for both
signs in every arm. Drop both signs on failure. Require 20 surviving
pairs. Record rejection counts by reason, bin identifiers, effective
sample sizes, weight maxima and all unrounded amplitudes.

For each surviving signed offset form the weighted mean target-minus-offset difference.
Divide the median across all surviving signed offsets by 1.4826 times their median absolute
deviation. Reject nonfinite inputs or zero dispersion. Denote the
four scores by M0, B0, M1, B1 for median and bin templates at equal
and inverse-variance weights. Report the template effect
((B0-M0)+(B1-M1))/2, weight effect ((M1-M0)+(B1-B0))/2 and
interaction (B1-B0)-(M1-M0). Use ((|M1|-|M0|)+(|B1|-|B0|))/2 < 0 for the reversal
prediction. Report raw scores as well. B1 alone governs recovery.

## Frozen calibration and decision

Measure both directions of the translated track on each unmodified
new field. The primary arm must have absolute contrast below three
in both directions in all 20 fields. Record all exceedances. These
correlated checks cannot calibrate Gaussian significance.

In each new field inject one moving source per independent copy of
the original exposures at signed normal offsets -24, -12, 0, 12 and
24 pixels. Repeat at 0.5, 1 and 2 electrons/s. This gives 20 tracks
per sector per level and 300 injected copies overall. Define the
positive normal by rotating the forward endpoint displacement 90
degrees counterclockwise in (column, row) and normalizing it.
Reject a zero chord. Keep the same normal for reversal.

Build a separate empirical template per exposure from calibrated
images before temporal subtraction. Use separate template stars
with G from 14 exclusive to 16 inclusive, complete finite
unsaturated 15 by 15 patches, without another
G <= 18 neighbor within 11 pixels or any trial center within 15 pixels.
Subtract the median of the outer square excluding the central 11 by 11.
Measure each per-exposure centroid with the registration patch rule. Translate
each sky-subtracted star directly to the desired fractional phase in
one operation. Use separable Lanczos-3 interpolation with kernel
sinc(x) sinc(x/3) for |x| < 3 and zero elsewhere, with sinc(x) =
sin(pi x)/(pi x) and sinc(0) = 1. Read a full 19 by 19 input patch
and reject masked support. Normalize each shifted 11 by 11 patch
by its positive net sum. Require at least five stars. Take their
pixelwise median, floor negatives at zero and renormalize to unit
sum. Require finite
positive normalization and complete placement. Add flux times this
patch before binning, masking, fitting and subtraction. Replay all
steps on each copy with the original astrometric solution. A missing
template or clipped placement invalidates the track. The injection
tests attenuation under this empirical shape and adds no shot noise.

For each forward injection require the center and both eight-pixel
normal controls to pass the common pixel and bin rules in both copies.
The eight-pixel controls deliberately measure overlap as well
as processing leakage. Also report both signs at 16 pixels where
available as a disjoint diagnostic. Temporal self-subtraction
outside radius three contributes to the measured loss.
Intersect valid pixels between copies at each location before fitting and use the same bins and
original center inverse variances for all three weighted means.
Require at least 50 bins and effective size at least 30. At each
position divide the weighted mean of injected minus original B1
amplitudes by injected flux. The central ratio measures response.
Leakage is the larger absolute control ratio. Require finite ratios.
In each sector at each level require 18 of 20 usable tracks, median
response in [0.90, 1.10] and median leakage at most 0.05 over all
usable tracks. Record every exclusion and both signed control ratios.

Use midpoint medians and nearest-rank 90th percentiles. Require
complete registration, timing, replay, null and injection gates
together. In each of the five target sectors require supported B1
forward strictly above three and absolute reverse strictly below
three. Equality fails either strict cut. Record failed gates even
when other checks lack support. Withhold acceptance on any failure,
missing required measurement or unverified input. Retain the arm,
field, sector, direction, support, input and code hashes, software
versions, scores, effects, injections and gate decisions in a signed-off
run manifest with machine-readable tables. Freeze all exclusions
before scoring. A change after inspection requires fresh calibration
fields. Even a complete pass only qualifies the method for a separately
registered blind test. The historical verdict stays unresolved.

## Reporting and sensitivity checks

Report prospective field calibration and exploratory five-sector
recovery separately. Both veto progression. A tie means exact equality
of the unrounded computed values. The signed predictions describe
numerical changes and carry no claim about population significance.
Record full-aperture and masked D with each mean taken over its own
support. Compare weighted results with bin-specific variances on the
same support as a sensitivity diagnostic. Keep B1 as specified above.

Apply the saturation mask to any pixel reaching the cut in any accepted
exposure of the bin and dilate vertically by seven pixels each way.
Cross-match all offset apertures with Gaia and report the sensitivity
of the original scores to dropping both signs of every pair containing
a G <= 14 source in either aperture at any shared bin. Report inadequate
support explicitly. Keep the main offset grid fixed. Compute the offset
dispersion only on uninjected images. Injected copies contribute only
to paired response and leakage. Report minima, maxima, nearest-rank
10th and 90th percentiles and counts outside the median limits for
individual tracks. The median gate makes no per-track guarantee.
