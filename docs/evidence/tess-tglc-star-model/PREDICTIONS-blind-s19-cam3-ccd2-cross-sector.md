# Prediction record: the camera 3 CCD 2 forward peak in TESS sector 20

Written before any sector 20 pixel is requested. Revised twice, both times before any request: after the first
outside reader showed that the first method (a family search against five null draws) does not fit a family that
stays one bundle of tracks, and after the second reader showed an exclusion narrower than the bundle and an
outcome list with gaps. The earlier texts are in this file's history.

The peak is the forward maximum of the blind search of sector 19 camera 3 CCD 2 at raw column 213, row 1966,
trial distance 77.812 au, tangential heliocentric velocity (-3.172789e-04, 6.345577e-04) au/day east and north. It
stands above the reversed maximum of that CCD at the four background box sizes read (score 6.994 at 15 px;
[background-box-size/RESULT.md](background-box-size/RESULT.md),
[admission-b15.tsv](background-box-size/tables-cam3-ccd2/admission-b15.tsv)), and the census of catalogued bodies
is empty at its place ([blind-s19-cam3-ccd2/known-bodies.tsv](blind-s19-cam3-ccd2/known-bodies.tsv)). Three
retained facts keep the prior of a body low: the chance expectation of a larger forward peak on that CCD is 0.59 at
15 px; the last third of the first orbit carries the score (share 0.304 against a 95th percentile of 0.228,
[segment-share-peaks.tsv](orbit-split-contrast/tables/segment-share-peaks.tsv)); and the reversed maximum of the
peak's core, 6.29, lies 6.7 px away at (216, 1960)
([reverse-core-maxima-b15.tsv](background-box-size/tables-cam3-ccd2/reverse-core-maxima-b15.tsv)).

## Family and footprint

The 25-day arc fixes the sky rate against TESS and leaves the distance open: at 78 au the rate is almost all
parallax, and the curvature that separates 78 au from 104 au is under one pixel over the sector. The family
therefore keeps the peak's mean sky rate against TESS over the sector 19 bins at every distance (the tangential
velocity at distance d is (d / d0) v + (1 - d / d0) w, with w the mean velocity of TESS, 0.0174 au/day), with
offsets of half a grid step on each axis and every bound radial velocity. Under that rule every tangential offset
of the family is bound from 67.21 to 89.80 au, and the family spans 67.3 to 89.7 au; some offset is bound from
65.46 to 92.07 au (`blind_s19_cross_data.py bound`, a scan from 38.9 to 155.6 au in steps of 0.058 au). Outside
this read: the two slices between those intervals, an unbound body, and a body whose sector 19 rate differs from
the peak's by more than half a grid step.

| Sector | Camera, CCD | Grid points on the CCD | Columns, rows over the sector (one-based) |
|---|---|---|---|
| 19 | 3, 2 | 16,875 of 17,500 (one daily time lies outside the sector's pointing table) | 184.9 to 238.9, 1962.0 to 1966.6 |
| 20 | 3, 4 | 17,500 of 17,500 | 1738.8 to 1798.7, 1877.6 to 1888.3 |

The rows come from `blind_s19_cross_data.py extent` (625 rows of a five-point grid on each axis of the family's
unit cube, daily times over each sector, tess-point 0.9.5.post1). The sector 20 cutout is the box of columns 1738 to
1799 and rows 1877 to 1889 with 32 pixels of margin: columns 1706 to 1831, rows 1845 to 1921, 126 by 77 pixels,
taken in one TESScut request. Sector 20 follows sector 19 directly, so the family stays one bundle: on that grid
the members cross the same 60 columns, and their spread on one day grows from 1.0 columns and 1.5 rows on the first
day to 3.5 columns and 9.7 rows on the last. The grid and the daily times sample the family; the result states
the share of the dense family's members with a track on the cutout at every bin, and the others are unread.

## Expected signal

The sector 19 search ran the star-model pipeline on the whole CCD; the cutout read runs the stage 3 background and
a Gaussian kernel of sigma 0.8 px on calibrated pixels, a less sensitive detector. Two scales place the peak's
flux:

- The CCD pipeline's injections at 80 au and 15 px give median peak scores of 8.72 at 0.50 e/s, 9.32 at 0.59,
  10.17 at 0.68 and 9.93 at 0.77 e/s (16 each;
  [injections-grid7-b15.tsv](background-box-size/tables-cam3-ccd2/injections-grid7-b15.tsv)), and 13 of the 16 at
  0.50 e/s exceed the peak's 6.994: about 0.40 e/s by proportion. A peak selected as the maximum of its CCD
  carries a positive noise draw (the matched-copy flux of WD81 ran 1.57 times its photometric flux in the sector 19
  camera 1 study), which gives about 0.26 e/s.
- The cutout read of the rehearsal below scores 2.0 to 2.2 without a source, 3.7 at 0.26 e/s, 4.9 at 0.40, 5.8 at
  0.50 and 7.7 at 0.72 e/s (medians of 16), and reads the peak's own sector 19 place at 3.78, rank p 0.006 among
  2,280 places. That place was selected on the same pixels, so the reading calibrates the detector and tests
  nothing; it matches an injection of 0.26 e/s.

## Method

- Data: one TESScut cutout of the box above, QUALITY 0 frames binned to 3 hours, background, matched filter, Huber
  score and random-path normalization as `blind_s19_cross_search.py` applies them, the scorer of the
  [camera 1 CCD 4 record](PREDICTIONS-blind-s19-candidate-cross-sector.md).
- Trials: the dense family of `blind_s19_cross_data.py family --candidate=cam3-ccd2-0,7`. The tool refines the
  family until a neighboring member lies within 1 px at every sector 20 bin, saves every member with a track and
  records the count that meets the rule; the result states that count. A member without such a neighbor marks a
  gap, which lowers the power of the read and leaves the rank as it is.
- Statistic (`blind_s19_cross_search.py forced`): S is the largest forced score over the family's members at the
  family's own place. A member's forced score is the normalized robust score of its integer shift sequence, the
  largest over the 3 by 3 pixels about its midpoint pixel; a midpoint on the border of the cutout has no score.
- Null: the same statistic with the whole bundle moved by every integer offset up to 24 px on each axis, outside
  an exclusion (Chebyshev) of 5 px plus the largest spread of the members' stacked pixels in one bin on one axis,
  so that a placement left in the null reads no pixel of the family's place in the same bin. The spread is about 10 px in sector 20 (the last day's 9.7 rows), which leaves about 1,300 of the 2,401
  places. The rank is p = (1 + places at or above S) / (1 + places with a score). The read takes no random draw.
  hypothesis: the family's place is exchangeable with the other places of the cutout under the null. The places
  share one background fit, neighboring places share pixels, and the normalization pools over a box of 101 px,
  wider than the cutout's 77 rows, so it is close to one scale for the whole cutout. p is therefore the rank of
  one place among correlated places of one cutout, a screen and not a calibrated false-alarm probability; the
  uninjected places of the power run are its one check on this cutout.
- Control: the same statistic and rank on the time-reversed cube, p_rev. A place that ranks high in both
  directions holds structure that does not move with the family.
- Power (`blind_s19_cross_search.py inject1`): 16 injections at each of 0.26, 0.40 and 0.50 e/s, and the same 16
  places read without injection. Each injection is one track in its own copy of the cube: the track of one of 16
  members evenly spaced by rank in the family file, moved to one of 16 places 16 px from the family's place, read
  by the same statistic and rank about that place. It counts as recovered at p at or below 0.01. The 16 members
  and their places are the same at every flux. The family file orders members by distance and holds its companion
  members, near copies of their parents, at its end, so the 16 sample neither radial velocity nor the family
  evenly. Each injection follows a member's track exactly; a body between members lies within 1 px of a member
  where the neighbor rule holds, a loss these injections do not measure. The rates are the power for 16 member
  tracks at 16 places, an upper estimate for a body elsewhere in the family.
- Rehearsal (exploratory, sector 19 pixels only, run before this revision): the read on two 77 by 126 stand-ins
  cut from the sector 19 cutout of camera 3 CCD 2 (its rows 5 to 81 and 85 to 161, at least 12 rows from the
  peak's row 173), the family's sector 19 tracks moved to their centers. Without injection the places read p 0.63 and 0.19 forward, 0.46 and 0.59
  reversed, and 0 and 1 of 16 displaced places reach p at or below 0.01. Recovered: 6 and 9 of 16 at 0.26 e/s, 15
  and 16 at 0.40, 16 and 16 at 0.50 and at 0.72 e/s. The sector 19 family is a single trial on those stand-ins,
  with an exclusion of 5 px and 2,280 places; in sector 20 the bundle takes the largest of more trials, which
  raises the score of every place, and sector 20 is another CCD. The rates carry over as an expectation only.

## Predictions

- Z-1 (power): at least 12 of 16 recovered at 0.40 e/s and at 0.50 e/s, between 3 and 13 of 16 at 0.26 e/s, and
  at most 2 of 16 places at p at or below 0.01 without injection. Against it: fewer than 12 of 16 at 0.40 e/s, in
  which case the cutout tests no body fainter than 0.50 e/s.
- Z-2 (the peak): p above 0.01. This is the noise prediction, from the three priors above. It says the peak is
  not seen; it excludes a body only at the fluxes that Z-1 shows the cutout recovers.
- Outcomes, the first that applies (`outcome` in `blind_s19_cross_search.py`, printed by `forced` after
  `inject1 DIR 0 16`):
  1. unread: the forward or the reversed rank is missing or not finite (the place has no score, or no place lies
     outside the exclusion), or 3 or more of the 16 uninjected places reach p at or below 0.01 (the rank is then
     not calibrated on this cutout).
  2. structure: p and p_rev are both at or below 0.01.
  3. survives: p is at or below 0.01 and p_rev is above it. The word names a screen passed: one sector at a rank
     of one in a hundred does not name a body. A surviving peak goes to the sectors that the family census lists
     next (25, 26, 40 and later) and to the star-model read of the whole sector 20 CCD.
  4. not seen: p is above 0.01. The result then states the recovery rate at each flux: a body at a flux recovered
     in at least 12 of 16 is excluded at that rate for the tracks injected, and at a flux recovered less often the
     read is undecided. At the rehearsal's rates a peak that is not seen excludes a body of 0.40 e/s and leaves one
     of 0.26 e/s, the flux the cutout read assigns the peak, open at about one chance in two.
- No outcome is reported outside the repository.
