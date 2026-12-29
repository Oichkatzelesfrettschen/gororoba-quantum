# 2018 PO175 in TESS: a noise maximum also raises the joint score, and the map rule disagrees with the orbit

Record: [PREDICTIONS-po175-sector-joint.md](PREDICTIONS-po175-sector-joint.md), committed and pushed before the sector
19 track score and the position maps of this analysis were read.  Its list of what was already open includes the
largest reversed core maximum (7.167), the 50th reversed peak (6.09) and an integer map of sector 86 over offsets of
4 px, with its largest value 2.78 at (0, +4) px against 2.00 on the track.  The sector 86 predictions therefore
follow a reading of that sector's offsets.  Code: [po175_sector.py](po175_sector.py).  All images were opened data.
Numbers come from [blind-s19-ccd3/po175-sector/](blind-s19-ccd3/po175-sector/) unless another file is linked.

## Outcome

- Sector 19 raises the margin D of the joint score over its single-core controls from 3.51 to 4.48.  A noise value in
  its place, the largest reversed core maximum of the detector (7.167), gives 4.17 and passes the same growth rule, as
  do 27 of the 64 reversed core maxima.  The growth is therefore no evidence for the body.
- What survives is narrower: under the V4 background the sector 19 value (7.66) exceeds the largest of 64 reversed core
  maxima by 0.49, which is 0.32 in D.  That is one background and one reversed search.  Two of the other three
  backgrounds put the same forward peak below their own largest reversed maximum (V4k3 7.25 against 7.83, V4k10 7.15
  against 8.21).
- The registered map rule accepts a peak in sectors 59 and 86 and none in sector 73.
- The sector 59 position lies 87 arcsec from the orbit fitted to the ZTF places, about 1560 times that orbit's error.
  The rule passed a peak that is not the body.  The sector 86 position lies 27 arcsec from the orbit, hundreds of the
  orbit's errors and 1.6 of its own stated radii, so it measures nothing the orbit does not already know better.  No
  later sector gives a position to trust.

The noise readings, the orbit distances, the displaced-map counts and the wider check are a repair after an outside
review, made with the answers known (the addendum of the record).  All are exploratory.  The registered verdicts stand.

## Part A: the joint score

The three registered scores and counts reproduce ([reproduce.tsv](blind-s19-ccd3/po175-sector/reproduce.tsv)).  J is
the sum of standardized scores over the square root of their number.  D is the margin of the target over the mean of
the controls in their standard deviations.  The values are in [joint.json](blind-s19-ccd3/po175-sector/joint.json).
Sectors 59 and 73 alone give J = 3.85, D = 3.51, largest control 2.79.  "64" pairs sector 19 control i with displaced
offset i; "4096" pairs every sector 19 control with every offset.  "Noise D" is D over the 64 pairs with the sector 19
target replaced by the largest reversed value that the row's controls draw on.

| Version | Selection the row's controls carry | Sector 19 target | J | Largest control, 64 / 4096 | D, 64 / 4096 | At or above J | Noise value | Noise D |
|---|---|---:|---:|---|---|---:|---:|---:|
| core (primary) | pixels, distances and velocities of one core, V4 | 7.66 | 7.56 | 5.68 / 6.41 | 4.48 / 4.44 | 0 | 7.17 | 4.17 |
| backgrounds | one core, and the best of four backgrounds | 8.50 | 8.05 | 5.91 / 7.15 | 4.59 / 4.60 | 0 | 8.44 | 4.56 |
| detector | the best of 64 cores, V4, as one constant value | 7.66 | 7.56 | 6.41 / 6.41 | 3.82 / 3.82 | 0 | 7.17 | 3.51 |
| backgrounds and detector (added after the reading) | the best of 64 cores and four backgrounds, as one constant value | 8.50 | 8.05 | 7.15 / 7.15 | 3.54 / 3.54 | 0 | 8.44 | 3.51 |
| unselected controls | none; the target carries the search | 7.66 | 7.56 | 1.96 / 3.26 | 6.79 / 7.15 | 0 | 7.17 | 6.53 |
| unselected (JPL track) | none, on either side | 3.80 | 5.34 | 1.96 / 3.26 | 4.79 / 5.04 | 0 | | |

The detector rows hold 64 distinct pairs.  The first reading counted each of them 64 times in the detector row and gave
D = 3.85 over 4096, because repeated values shrink the sample standard deviation; it now reads 3.82.

- **Noise also grows the score.**  Under the core controls D with sector 19 equals D without it at a sector 19 value of
  6.13, near the median of the reversed core maxima (6.09).  Every value above that passes the growth rule
  (`noise_in_core_controls`).  The narrow spread of maxima causes this: the 64 V4 reversed core maxima have standard
  deviation 0.31, against 1 for a fixed track, so the control spread falls from 1.10 to 0.90.
- **Against a constant the growth is the excess alone.**  In the detector row, D3 - D2 is exactly
  (z19 - 7.167) / sd(c59 + c73).  A noise maximum at 7.167 gives D3 = D2.
- The sign of the growth in the core and backgrounds rows was nearly fixed before the run: 7.66 and 8.50 each exceed
  the largest reversed maximum of their version, which was already opened.
- The gap to the closest control rises from 1.06 to 1.88 in J over the 64 core pairs, and only to 1.15 over all 4096
  pairs.  The 1.88 depends on which core is paired with which offset.
- Unmaximized controls give D = 6.79 for the same target.  That is the size of the unfair comparison.
- J mixes two scales.  The search value of sector 19 is a score less the mean of fixed tracks at nearby pixels, over
  their standard deviation.  z59 and z73 are the registered filter over displaced tracks.  On that filter sector 19
  reads 3.80 on the JPL track.
- No version covers the choice of camera and CCD, the vetting, the choice of the body, which this peak made, or the
  choice of V4 as the primary background.  V4 was selected by injection recovery (189 of 192 tracks, against 188 for
  V4k3 and 184 for V4k10) in the [record](blind-s19-ccd3-variants-results.md) that also reports the four forward
  values, and that record does not separate V4 from V4k3.

| Prediction | Measured | Verdict |
|---|---|---|
| A-1: D2 in 3.4 to 4.4 | 3.51 | holds |
| A-2: reversed maxima median 5.8 to 6.3, sd 0.25 to 0.55 | 6.09, 0.31 | holds |
| A-3: D3 in 4.2 to 5.6, above D2, no control reaches J3 | 4.48, 0 | holds |
| A-4: backgrounds, D3 above D2, no control reaches J3 | 4.59, 0 | holds |
| A-5: detector, D3 above D2 by 0.1 to 0.8 | 0.32 | holds, a calculation from opened values |
| A-6: sector 19 on the JPL track, z of 4 to 8, J3 above all controls | 3.80; J3 5.34 above all | fails on z |

## Part B: positions at sectors 59, 73 and 86

[localize.json](blind-s19-ccd3/po175-sector/localize.json) holds each verdict, with
[target-maps.tsv.gz](blind-s19-ccd3/po175-sector/target-maps.tsv.gz),
[displaced-maps.tsv](blind-s19-ccd3/po175-sector/displaced-maps.tsv) and
[plants.tsv](blind-s19-ccd3/po175-sector/plants.tsv) (768 planted sources).

One rule is an addition to the registered text: a map's bins also require nonzero weight at every grid point.  It takes
the target map of sector 59 from 201 bins to 171 and of sector 73 from 156 to 104, and leaves sector 86 at 111.  It
changes no raw score on the grids of the target maps and the displaced maps
(`weight_requirement` in [explore.json](blind-s19-ccd3/po175-sector/explore.json), computed after the verdicts).  Plant
maps share those centers, and planting adds flux to finite pixels only, so the same holds for them (inference; the
plants were not rerun without the rule).

| Sector | Peak z (on track) | Displaced maps at or above | Position (x, y), px | Stated radius, px | Coverage | Registered verdict |
|---|---|---:|---|---:|---:|---|
| 59 | 4.48 (2.66) | 0 of 64 | 1.10, 3.98 (13.6 arcsec E, 86.0 arcsec N) | 0.37 | 0.69 | localized |
| 73 | 3.18 (2.79) | 24 of 64 | 0.44, -0.22 | 0.79 | 0.69 | not localized |
| 86 | 3.49 (2.00) | 2 of 64 | -0.57, -1.23 (1.35 px from the track) | 0.83 | 0.72 | localized |

The sector 59 grid peak sits at y = 4.0, exactly the edge limit: the registered rule admits it, and a peak one grid
step further would fail.  Sector 86 retains no WCS, so its offset has no sky direction.  At the sector 86 position the 22 close bins score 3.94 and the other bins 1.57 (raw).

| Prediction | Measured | Verdict |
|---|---|---|
| B-1 at 0.68 e/s: 59 0.4 to 0.95, 73 and 86 at most 0.4 | 0.66, 0.20, 0.27 | holds |
| B-1 at 1.36 e/s: 59 at least 0.8, 73 and 86 at least 0.4 | 1.00, 0.70, 0.74 | holds |
| B-2: coverage 0.55 to 0.80 | 0.69, 0.69, 0.72 | holds |
| B-3: no sector localizes | 59 and 86 localize | fails |
| B-4: a localized offset within two radii of the JPL track | 59: 4.12 px against 0.73; 86: 1.35 px against 1.66 | 59 fails, 86 holds |

The stated radius pools both plant fluxes, and most localized plants of sectors 73 and 86 are at 1.36 e/s.  The sector
19 search reads the body at 0.60 to 0.75 e/s, a selected peak and so biased high
([ZTF stack results](blind-s19-ccd3-ztf-stack-results.md)), which makes 0.68 e/s the nearer planted flux.  No flux is
measured here at sectors 59, 73 or 86.  Coverage of set B by flux, with the localized count
([explore.json](blind-s19-ccd3/po175-sector/explore.json), read after the verdicts):

| Sector | 0.68 e/s | 1.36 e/s |
|---|---|---|
| 59 | 0.61 (33) | 0.73 (64) |
| 73 | 0.50 (10) | 0.74 (42) |
| 86 | 0.55 (20) | 0.79 (47) |

The registered coverage test pools the two fluxes, and sector 73 passes it (0.69).  At 0.68 e/s alone its coverage is
0.50 on 10 plants, outside 0.55 to 0.80: the pass does not show that the radius holds for a source of that flux.

### Distance of the positions from the orbit

The Minor Planet Center observations retained here run from 2018-08-12 to 2025-07-30
([mpc-observations.tsv](blind-s19-ccd3/po175-orbit/mpc-observations.tsv)), so all three epochs lie inside the observed
arc.  [orbit-distance.json](blind-s19-ccd3/po175-sector/orbit-distance.json)
([po175_sector_orbit.py](po175_sector_orbit.py)) projects the covariance of the fit to those ZTF places alone at the
middle bin of each sector.  The offset is from the fitted place; the orbit and the JPL track differ there by under
0.1 arcsec.

| Sector | Orbit place 1-sigma, arcsec | Offset from the orbit, arcsec | In orbit errors | Position radius, arcsec | Offset in radii |
|---|---|---:|---:|---:|---:|
| 59 | 0.080 by 0.056 | 87.1 | 1559 | 7.8 | 11.2 |
| 86 | 0.121 by 0.090 | 27.4 | at least 227 | 16.8 | 1.6 |

Sector 86 retains no WCS, so its offset has no sky direction: the figure is the offset length over the major axis, a
lower bound, with 20.3 arcsec a pixel read from the track and its Horizons table
([geometry.json](blind-s19-ccd3/po175-sector/geometry.json)).  Fitter B gives the same figures, and the fit with the
Pan-STARRS1 places a smaller error.  The covariance takes the reported errors as independent and does not rescale them;
axes ten times as large leave sector 59 more than 150 errors out.

- Sector 59: the offset is not the orbit's error and not the map's.  The peak is not the body.
- Sector 86: the position lies within two of its own radii of the orbit.  Its radius is more than 100 times the orbit's
  error, so this agreement is coarse: B-4 holds there in that sense alone, and the position adds nothing to the orbit.
- The calibration is conditional on a source: it measures how far a planted source's peak lands from the source.  It
  says nothing about a peak that no source made.
- A displaced map passes both rules 2, 3 and 2 times in 64 in sectors 59, 73 and 86, when each is ranked against the
  other 63 ([displaced-reading.json](blind-s19-ccd3/po175-sector/displaced-reading.json)); 30, 26 and 32 of the maps
  peak beyond the edge limit.  These maps are not independent: each shares pixels with a median of 5 others in sectors
  59 and 73 and 18 in sector 86, and 4, 4 and 16 of them share pixels with the target map.  The counts are not a measured
  false-localization rate.

### Exploratory reading of the peaks

These ran after the verdicts ([explore.json](blind-s19-ccd3/po175-sector/explore.json)).

- The sector 59 peak is positive in both halves (raw 2.18 and 2.26), and its five largest bins hold 23 percent of the
  numerator.  It is not a few-bin event.
- The track run backwards in time, on the bins where it lies 11 px or more from the forward track, tests for
  structure that ignores the motion.  At the sector 59 peak the raw score falls from 3.12 forward to -0.17 backwards
  (156 bins).  At the sector 86 peak it falls from 1.57 to 0.41 (89 bins), but those bins leave out the close bins
  that hold most of that peak, so it says little about sector 86.
- Along the row of the sector 59 peak (x from -30 to 30 px) z peaks at x = 1 and 5 columns reach half of it; there is
  no ridge along the track.  The row also reads 2.69 elsewhere and swings from -2.3 to 4.5.
- Neither check rejects a moving source at the sector 59 peak, and neither separates it from a noise extreme.
- The same sky offset in sector 73 reads z = 0.54, and at most 1.55 within 1 px.  Sector 73 is weak (planted 0.68 e/s
  sources have median z 1.84 there), so this does not settle what the sector 59 feature is.  Its origin is open.

### Bounds

A position is excluded for a source of a given flux where the target's map reads below the 5th percentile of z at the
planted position (pointwise, not over the whole grid).  The shares are of the grid of 5 px on each side.

| Sector | q05 at 0.68 e/s | Excluded | q05 at 1.36 e/s | Excluded |
|---|---:|---:|---:|---:|
| 59 | 2.26 | 0.94 | 5.83 | 1.00 |
| 73 | 0.04 | 0.27 | 1.85 | 0.94 |
| 86 | 0.11 | 0.52 | 1.74 | 0.90 |

At 0.68 e/s no sector excludes the JPL track.  At 1.36 e/s sector 59 excludes it.

## Repair readings

The rules are the addendum of the record.

| Reading | Predicted | Measured | Verdict |
|---|---|---|---|
| R-1, noise maximum | core D 4.16 to 4.18; D3 = D2 at 6.0 to 6.2; 20 to 44 maxima pass; backgrounds D within 0.1 of 4.59 | 4.17; 6.13; 27; 4.56 | holds |
| R-2, repeated controls | detector D 3.82 over all pairs; no other version changes | 3.82; none changes | holds |
| R-3, the check | the record passes; a change of 0.001 fails | passes; fails | holds |
| R-4, false localization | 2, 3, 2; maxima within 1e-5 | 2, 3, 2; within the 1e-5 that the check allows | holds |
| R-5, orbit distance | major axis 0.06 to 0.10 and 0.09 to 0.15; orbit to JPL under 1; over 500 and 150 sigma | 0.080, 0.121; 0.03, 0.04; 1559, at least 227 | holds |

## Open

- A localization rule needs a measured false-localization rate, from maps without a source that do not overlap, or a
  second-epoch agreement requirement.  The rate is measured since: 4.0 percent in sector 59 and 3.6 in sector 73
  ([po175-map-null-results.md](po175-map-null-results.md)), where the sector 59 peak is read again and stays open.
- The choice of the body by its sector 19 peak stays outside every control here.
- The joint score needs a null of whole-detector searches over the four backgrounds, scored on one scale, on data that
  no search has read.  None is run here.

## Replay

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/po175_sector.py check --out $S/blind-s19-ccd3/po175-sector
"$PYTHON" $S/po175_sector_orbit.py $S/blind-s19-ccd3/po175-orbit $S/blind-s19-ccd3/po175-sector
```

`check` recomputes the joint numbers, every value of localize.json but `close_bins` (two scores read from the sector
86 cube), the displaced-map counts and the orbit distances from retained tables.
`reproduce`, `joint`, `localize`, `explore` and `peaks` need the retained Horizons answers, the sector 86 bins, the wide
strips and the binned sector 19 camera 1 CCD 3 cube (sha256 in joint.json), none of which this repository holds.
