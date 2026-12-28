# 2018 PO175 in TESS: the joint score with sector 19, and a position at three later epochs

This record precedes the readings it names.  The images are opened data, so it registers an analysis of opened data.
The script is [po175_sector.py](po175_sector.py).

## Opened before this record

- Sectors 59, 73 and 86 on the JPL track score 2.0255, 1.7030 and 1.9980.  Of 64 displaced tracks, 0, 1 and 0 score
  at least as high.  The script reproduces the three scores and counts
  ([reproduce.tsv](blind-s19-ccd3/po175-sector/reproduce.tsv)).  The mean and standard deviation of the displaced
  scores are 0.1602 and 0.7021 (sector 59), 0.0692 and 0.5863 (sector 73), 0.6742 and 0.6632 (sector 86).
- In sector 86, 22 bins near the time reflection of the track hold 74 percent of the numerator.  The other 80 reflected
  bins score -0.0103.  An integer map of sector 86 over offsets of 4 px has been read: its largest value is 2.78 at
  (0, +4) px, against 2.00 on the track.
- Sector 19: the peak's snr 7.657 under V4 and 8.50 under V2k30, the largest V4 reversed core maximum 7.167, the shell
  thresholds, the level 6.09 of the 50th reversed peak, and two reversed rows of core 0,0 (5.98, 5.88).
- No map of sector 59 or 73 over position offsets has been read.  No sector 19 score on the JPL track has been read.

## Part A: the joint score

Common scale.  In sectors 59 and 73 a score S becomes z = (S - m) / s, with m and s the mean and sample standard
deviation of that sector's 64 displaced scores.  The sector 19 search snr is already a score less the mean, over the
standard deviation, of fixed tracks at nearby pixels, so it enters as z19 unchanged.  J2 = (z59 + z73) / sqrt(2) and
J3 = (z19 + z59 + z73) / sqrt(3).  The margin of a target over its controls is D = (J - mean Jc) / sd Jc.  The joint
score grows if D3 exceeds D2 and no control reaches the target's J3.

Controls with the selection.  Control i takes sectors 59 and 73 at displaced offset i, the same offset in both, and
takes z19 from the reversed-time search: the rank 1 snr of core i in row-major order
([V4/peaks-reverse.tsv.gz](blind-s19-ccd3/V4/peaks-reverse.tsv.gz)).  That value is a maximum over the core's pixels,
trial distances and velocities, as the target's is.  All 64 x 64 pairings are counted as well.  No random seed enters.

| Version | Target z19 | Control z19 | What it represents |
|---|---|---|---|
| core (primary) | 7.657 | V4 reversed maximum of core i | pixels, distances, velocities of one core |
| backgrounds | largest of the four variants at core 5,7 | largest of the four reversed maxima of core i | the above and the choice of background |
| detector | 7.657 | 7.167, the largest of the 64 reversed maxima, for every control | a bound for the choice among cores; one draw, not a distribution |
| unselected controls | 7.657 | sector 19 displaced track i, never maximized | the unfair comparison |
| unselected | sector 19 on the JPL track | sector 19 displaced track i | no search anywhere |

The unselected rows score sector 19 with the filter of sectors 59 and 73 on a crop of the 3-hour binned camera 1
CCD 3 cube around the JPL track, with the same 64 offsets, standardized the same way.

Not represented by any version: the choice of camera and CCD among those searched, the choice of this core after the
whole detector was read (the detector row bounds it with one value), the vetting, and the choice of the body itself,
which the sector 19 peak made.

Predictions.

- A-1. D2 lies between 3.4 and 4.4.
- A-2. The 64 V4 reversed core maxima have median 5.8 to 6.3 and standard deviation 0.25 to 0.55.
- A-3 (core).  D3 lies between 4.2 and 5.6, above D2, and no control reaches J3.  D3 at or below D2 refutes the growth.
- A-4 (backgrounds).  D3 exceeds D2 and no control reaches J3.
- A-5 (detector).  D3 exceeds D2 by 0.1 to 0.8.  The sign follows from values already opened, since 7.657 exceeds
  7.167, so this row is a calculation more than a test.
- A-6 (unselected).  Sector 19 on the JPL track has z19 of 4 to 8, and J3 exceeds all 64 controls.  The flux of 0.60
  to 0.75 e/s that the search read sets this range.

## Part B: a position at sectors 59, 73 and 86

Each sector is read apart.  A map is the registered statistic at JPL track + c + g, for g on a grid of -5 to 5 px in
steps of 0.25 px along x and y, around a center c.  A map's bins are the registered bins whose footprint stays 5 px
inside the image at every g.  Scores are standardized with the sector's m and s.

- Peak and error.  The peak is the largest z on the grid.  The position is the centroid of the grid points within 2 px
  of the peak with z above 0, weighted by exp((z^2 - zmax^2) / 2).  Sigma is the weighted rms distance from the
  centroid, at least 0.25 px.
- Displaced maps.  64 centers c: in sectors 59 and 73 the displaced offsets (8 to 32 px on each axis), in sector 86
  its 64 registered offsets (2 to 8 columns, 8 to 20 rows).
- Edge rule.  A peak with x or y beyond 4 px does not localize.
- Strength rule.  A peak that 4 or more of the 64 displaced maps reach does not localize.
- Plants.  A Gaussian source of 0.8 px sigma, 0.68 or 1.36 e/s, at JPL track + c + d, one source per copy of the cube.
  Set A takes k = 1 to 64 and set B k = 65 to 128, with c the displaced center (k - 1) mod 64 and
  d = 6 frac(k (0.7548776662466927, 0.5698402909980532)) - 3 px.  The sequence is fixed and draws no seed.  A plant's
  map is centered at c and obeys the same edge and strength rules.
- Calibration.  K is the 68th percentile of |position - d| / sigma over the localized set A plants of both fluxes.
  The stated radius of a map is K sigma.  Coverage is the share of localized set B plants within their radius.  An
  error counts as calibrated with at least 16 localized plants in each set and coverage from 0.55 to 0.80.
- Verdict.  A sector localizes the body if its peak passes both rules and its error is calibrated.  It then states the
  offset from the JPL track.  Otherwise the epoch does not localize.
- Bound.  q05 is the 5th percentile, over all 128 plants of one flux, of z at the planted position.  Positions of the
  target's map with z below q05 are excluded for a source of that flux.  The bound is the excluded share of the grid.

Predictions.

- B-1. Share of the 128 plants that pass both rules.  At 0.68 e/s: sector 59 0.4 to 0.95, sector 73 at most 0.4,
  sector 86 at most 0.4.  At 1.36 e/s: sector 59 at least 0.8, sectors 73 and 86 at least 0.4.
- B-2. Set B coverage lies in 0.55 to 0.80 in each sector.
- B-3. No sector localizes the target.  Each sector that localizes refutes this for that sector.
- B-4. A sector that does localize puts its offset within two stated radii of the JPL track.  A larger offset refutes
  it.

## Cost

The filter takes 12 s on a sector 59 crop, almost all in the per-pixel background clean.  A plant recleans only the
pixels it touches, about 2 s.  768 plants come to about 25 minutes on one worker.  A run past 40 minutes stops and
reports the unit cost.
