# 2018 PO175 in TESS: the joint score grows with sector 19, and the map rule disagrees with the orbit

Record: [PREDICTIONS-po175-sector-joint.md](PREDICTIONS-po175-sector-joint.md), committed and pushed before the sector
19 track score and the position maps of this analysis were read.  Its list of what was already open includes the
largest reversed core maximum (7.167), the 50th reversed peak (6.09) and an integer map of sector 86 over offsets of
4 px, with its largest value 2.78 at (0, +4) px against 2.00 on the track.  The sector 86 predictions therefore
follow a reading of that sector's offsets.  Code: [po175_sector.py](po175_sector.py).  All images were opened data.
Numbers come from [blind-s19-ccd3/po175-sector/](blind-s19-ccd3/po175-sector/) unless another file is linked.

## Outcome

- Sector 19 raises the margin of the joint score over its controls when the controls carry the maximization over one
  search core.
- The registered map rule localizes the body in sectors 59 and 86 and not in sector 73.
- The sector 59 position lies 87 arcsec from the JPL orbit (13.6 E, 86.0 N).  Reading made after the verdicts: the
  orbit's observed arc does not allow that offset, so the rule passed a peak that is not the body, and no later epoch
  gives a position to trust.

## Part A: the joint score

The three registered scores and counts reproduce ([reproduce.tsv](blind-s19-ccd3/po175-sector/reproduce.tsv)).  J is
the sum of standardized scores over the square root of their number.  D is the margin of the target over the mean of
64 controls in their standard deviations.  The values are in [joint.json](blind-s19-ccd3/po175-sector/joint.json).
Sectors 59 and 73 alone give J = 3.85, D = 3.51, largest control 2.79.

| Version | Sector 19 target | J | Largest control | D | Controls at or above, of 64 and of 4096 |
|---|---|---:|---:|---:|---|
| core (primary) | 7.66 | 7.56 | 5.68 | 4.48 | 0, 0 |
| backgrounds | 8.50 | 8.05 | 5.91 | 4.59 | 0, 0 |
| detector | 7.66 | 7.56 | 6.41 | 3.82 | 0, 0 |
| unselected controls | 7.66 | 7.56 | 1.96 | 6.79 | 0, 0 |
| unselected (JPL track) | 3.80 | 5.34 | 1.96 | 4.79 | 0, 0 |

- The sign of the growth in the core and backgrounds rows was nearly fixed before the run: 7.66 and 8.50 each exceed
  the largest reversed maximum of their version, which was already opened.  The size of the growth was the open part.
- With maximized controls the gap to the closest control rises from 1.06 to 1.88 in J (core) and to 1.15 when every
  control takes the largest reversed maximum of the detector.
- Part of the rise in D comes from the narrow spread of maxima: the 64 V4 reversed core maxima have median 6.09 and
  standard deviation 0.31, against 1 for a fixed track.  The control spread falls from 1.10 to 0.90.
- Unmaximized controls give D = 6.79 for the same target.  That is the size of the unfair comparison.
- No version covers the choice of camera and CCD, the vetting, or the choice of the body, which this peak made.  The
  detector row is one value and not a distribution over whole-detector searches.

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

### Why sector 59's verdict is not a position of the body

- The Minor Planet Center observations retained here run from 2018-08-12 to 2025-07-30
  ([mpc-observations.tsv](blind-s19-ccd3/ztf-stack/mpc-observations.tsv)), so all three epochs lie inside the observed
  arc, and the track of the ZTF stack stays within 1.80 arcsec of the JPL Horizons track over its 100 days from 2019
  October to 2020 January ([compare.txt](blind-s19-ccd3/ztf-stack/compare.txt)).  Inference: an 86 arcsec offset in
  2022 is not an orbit error.  No orbit covariance is retained here.
- The calibration is conditional on a source: it measures how far a planted source's peak lands from the source.  It
  says nothing about a peak that no source made.  The strength rule admits such a peak at about 4 in 65 per sector if
  the displaced maps are exchangeable with the target's, and they overlap one another.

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

## Open

- A localization rule needs a measured false-localization rate, from maps without a source that do not overlap, or a
  second-epoch agreement requirement.  Either needs its own record.
- The choice of the body by its sector 19 peak stays outside every control here.

## Replay

```sh
S=docs/evidence/tess-tglc-star-model
"$PYTHON" $S/po175_sector.py check --out $S/blind-s19-ccd3/po175-sector
```

`reproduce`, `joint`, `localize` and `explore` need the retained Horizons answers, the sector 86 bins, the wide
strips and the binned sector 19 camera 1 CCD 3 cube (sha256 in joint.json), none of which this repository holds.
