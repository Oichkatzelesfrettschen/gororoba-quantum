# Search calibration and the adjacent sector

The historical grid rotates flux and distance together inside each core. Their index difference is constant
there. The replacement crosses the two rotations independently. Require every site to see all 16 cells in
separate copies at each motion and phase. Test against an equal rotation that visits only four.

The error budget is 0.05 per detector. Rank a peak against the maximum of each complete control search,
including every core, shell, trajectory, filter and selection step. Count ties against the peak and add one
to numerator and denominator. Reject an incomplete family or fewer than 19 controls. Aim for 199.
Exchangeability under the complete null remains a physical assumption. A single reversed pass cannot
qualify it. Use the old Gumbel fits only to explore sensitivity to a stricter threshold. Expect fewer listed
recoveries at each size than at the old median maximum. Check against the retained three detectors.

For the narrow cross-sector recovery test, the two-pixel limit applies at each covered epoch. A two-cell
cut on lattice axes loses valid tracks. Compare a reduced-epoch scan followed by all epochs with exhaustive
enumeration including one best match beyond two cells. The earlier exploratory replay at 0.91 electrons
per second predicts two of 16 at p at most 0.01. At 0.45 and 0.68 expect fewer than twelve at each flux.
Any loss of a previously eligible member or lower maximum on identical inputs refutes the repair.

For the camera 3 peak, freeze the first adjacent-sector read before looking at its flux. Project the
sector 19 tangent motion with heliocentric TESS vectors. Keep the 86 stress trajectories within two
nominal pixels at all 194 bins. These vary distance, transverse motion and radial speed. Use sector 18,
which gives the smaller projected envelope. Reserve sector 20. Use the quality-zero images in three-hour
bins, subtract a temporal median 1.5 to 3 days away with four samples per side, then subtract a square
median of width 5, 7, 9 or 15 without column subtraction. Use a Gaussian of sigma 0.8 pixel and the
Huber score. Maximize jointly over the four widths and 86 paths. Compare with the same maximum translated
by integer multiples of four pixels, at least eight pixels away, keeping full kernel support on each
track. Count ties against the peak. Treat this rank as descriptive because translated tracks overlap.
Require at least 19 translations and positive scores in both spacecraft orbits on the winning track.
Test the scorer first with separate artificial sources of 1 and 5 electrons per second on displaced
nominal tracks. Require the brighter plants to beat the unplanted controls on their own tracks.
Expect the target to fall below the upper 5 percent of control maxima. An exceedance with both orbits
positive motivates independent follow-up. A miss constrains only the tested flux, coverage and motion.
Neither outcome establishes identity. A detector-wide claim still requires full-search calibration.

Run the bounded tests with pytest on the TESS cross-sector and selection modules. Keep the first read
and any revised analysis separate.

## Coverage amendment before scoring

The sector 18 cutout starts at raw column -35. The first 36 columns lack flux in all 1,103 quality-zero
frames. With science columns starting at 45, only indices 80 through 95 are science pixels. The predicted
centers span indices 18.82 to 82.56. The five-pixel kernel radius rules out full support. The finite-pixel
guard halted before scoring. Use the reserved sector 20 under the same rule. Its 96 by 96 cutout starts at
raw (1719, 1833) with finite pixels throughout the 1,183 quality-zero frames. Test the path margins first.

## Distance-dependent noise

At 7 pixels the outer shell contributes over 40 of 64 reversed core maxima on each of the
three inspected detectors. Slow motion can keep a trial on pixels with correlated errors.
For two widths, V4b7 and V4 (15 pixels), compare three searches with the same tracks.
Keep the historical pooled scale unchanged. Append -shell to estimate a separate mean and
scale in each shell. Append -balanced to pool exactly the same controls across shells.
Take the middle index in each of 24 equal rank intervals per shell, or every trial for
a smaller shell. Pool over real pixels within 50 pixels on each axis for both new variants.
The matched control isolates stratification from the different sampling and edge rules.

Predict fewer outer-shell reversed winners under -shell than under -balanced at both widths.
Reject that prediction on either tie or increase. Compare the reversed maximum, the forward
peaks above it and recoveries of 256 faint plants on CCD 3, and check known bodies. Repeat
with white noise before cleaning to test the temporal filter alone. Real-image excess beyond
that control would implicate other noise. Keep both variants experimental. All choices used
for detection enter the whole-detector calibration.

For the implementation check, construct a pixel whose raw maximum lies in a high-variance
shell. Its normalized winner must change, with the track, raw value, orbit scores and share
all moving together. Keep the separate raw and plain rows intact. Require a missing shell
to stop estimation, a missing pixel to lose eligibility and ties to favor the first shell.
Run pytest on tests/test_tess_blind_search_ccd.py.

## Frame weighting and orbit boundaries

A matched-filter frame contributes numerator F and precision W. Write s for the robust
frame scale of F / sqrt(W). Under independent frame errors with variance multiplier s²,
the precision becomes W / s² and the plain numerator F / s². The clipped score already
standardizes its argument by s. Multiply only its amplitude by 1 / s. An undefined scale
carries zero precision. The search and its controls must use the same transformed arrays.

On V4 and its box widths, append -weighted and -closed independently in that order before
the optional null suffix. For -closed apply the three-day window separately on each side
of the largest time gap. Keep the two-sided support rule and the original exposure count
in the coverage denominator. The whole-sector pixel variance still pools both orbits.
Changing one orbit must leave the other orbit's temporal residual unchanged.

At 7 pixels on the first sixteen cores in row-major order of sector 19 camera 1 CCD 3,
predict that weighting alone increases the median paired forced score of the faint grid
relative to baseline. Closing alone loses support. Reject each prediction on a tie or
reversal. Compare the reversed maximum and listed recoveries in all four conditions.
Record the number of sites losing support separately. A local improvement still requires
the full-detector false-alarm and known-object checks before adoption.

Run pytest on both blind search modules. Check the scaling identity, the zero-scale case,
the boundary perturbation, and unique output folders. The adjacent-sector cutout supplied
an exploratory comparison and cannot independently qualify the rule.

## Cutout transfer at two distances

The known-track score comparison on two later-sector strips motivates a separate amplitude
test. Fix four sites each on strips 59-1-4 and 73-1-3. Use the central column of the
local PO175 crop and rows displaced by -32, -16, 16 and 32 from its central row.
Give each site a separate image copy and a common cutout for both distances. Generate the
paths at 40 and 80 au with the same central direction, zero residual velocity and the
cached TESS heliocentric positions. Require 12 pixels of margin around each rounded center.
Use the three-hour centers with empty bins removed, without new frames or orbit fitting.

Inject one electron per second with the existing 0.8 pixel Gaussian. Let K denote the
actual added image. For each filter, project the difference of planted and unplanted
residuals onto K and divide by its squared norm on common supported bins. The identity
operator must give one. Compare V2k30 with the three-day temporal median and a 5, 7, 9
or 15 pixel box median without column subtraction. The 7 pixel box is primary. Predict
the median paired 80 to 40 ratio is at least 0.90 separately on each strip. A miss on
either rejects that transfer prediction. Report the two amplitudes alongside the ratio.
Require finite values and a positive denominator for every comparison. Compare the
patch computation with a full-image spatial median on a finite deterministic fixture.

The test concerns added Gaussian light over the measured backgrounds at eight sites.
The absolute flux response, residual noise and discovery power each require a separate
check. The old default stays in place pending those checks.

## Additional controls on the known 2018 PO175 track

The first local score on the two wide strips and twenty displaced tracks per strip is
already known. The following test is conditional on those measurements. Fix 64 further
translations, the Cartesian product of offsets ±8, ±16, ±24 and ±32 pixels along both
axes. All differ from the earlier pure row offsets. The translated tracks overlap each
other in space and time. A rank here is descriptive. Keep the earlier integer samples,
60 pixel context, Gaussian filter and 30 temporal modes. Require at least half of the
nonempty bins at all positions and report the scores of both spacecraft orbits separately.

The [initial flux estimate](PREDICTIONS-blind-s19-ccd3-cross-sector.md) suggests 0.60 to
0.75 electrons per second before selection bias. At 0.68, multiplying by the mean response
at the two earlier one electron sites predicts score increments 2.65 and 1.05 in sectors
59 and 73. Test this linear approximation on the new translations with one source per
copy at four preselected corners (±32 along both axes) per sector. Reject the approximate
transfer if a sector's median increment differs by more than 30 percent. Also predict
at most three of 64 offset sums at least as high as the known-track sum. Do not add the
sector 19 peak statistic to these differently normalized scores. An out-of-sample gain
in evidence needs a common noise model with the selection of that peak included.

## Known-track test in sector 86

The earlier wide strips give positive scores in both sectors. Before requesting sector 86
images, fix one prediction for this new epoch of 2018 PO175. Use six-hour JPL Horizons
astrometric directions seen from TESS and center a 96 by 64 pixel TESScut at December 5,
2024 at 00 UTC. Verify the target identity, sector, camera 1 and CCD 4, the time bracket,
and the science pixels. If the service rejects that size, reduce the height to 56 pixels.
Keep finite quality-zero exposures in three-hour bins starting at the first good exposure.
Interpolate the direction at each mean time, subtracting the supplied barycentric correction
from the image clock before converting to UTC. Use the cutout WCS and nearest pixel. Record
the fraction of bins retained. A cutout can contain only part of the arc.

Use offsets from the Cartesian product of ±2, ±4, ±6, ±8 columns and ±8, ±12, ±16,
±20 rows. Use the same bins on every track. Require the entire 11 by 11 footprint at
every center and exclude any bin with zero weight at any center. Require at least half
the bins overall and ten retained bins on either side of the largest gap. Use V2k30 on
the full binned image before sampling, with the same Gaussian and Huber score as for 59
and 73. Freeze the common support on the unplanted image. Require 0.68 electron per
second Gaussian additions at each of the four outer corners on separate copies to
increase their own score. Check support and plants before reading the target statistic.

Predict a positive score in both halves and at most six displaced scores at least as
high as the whole score. Either violation fails the prediction. A failed coverage or
plant check withholds the comparison. The offsets overlap, and this diagnostic on a
known track cannot calibrate a blind search. Keep this epoch separate from sector 19.

### Sector 86 coverage amendment

The 96 by 64 pixel test withholds its score. The track reaches column -3.32 in local
zero-based coordinates. Only nine of 42 bins after the gap fit all 65 footprints.
The two sides retain 91 and 9 bins. The support check stops before the plant or score
readout. Keep the failed test and the requirement of ten bins per side.

Before inspecting the target, extend the lower-column side with one 64 by 68 pixel tile
centered on the original left edge at (79.36760731, 39.62680241) degrees. Align by raw
detector coordinates and cadence number. Require the same quality flags, spacecraft
times within one second, finite pixels and identical flux in the overlap. Use the first
tile's clock, bins, WCS and rows. Refit V2k30 on the wider rectangle and repeat the
original rule unchanged. The extra columns should restore at least ten bins after the
gap. Changing the rectangle can change its fitted temporal modes. The two footprints
sample a single epoch.
