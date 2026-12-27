# Prediction record: the reader at the sector 19 candidates of Rice and Laughlin 2020

Written 2026-12-27T02:27Z, before the first TESScut pixel request. The commit time of this file precedes every
`requested_utc` in `tables/provenance.tsv`.

## Inputs

- The published rows: `tables/published.tsv`, the sector 19 rows (numbers 7 to 17) of table 2 of Rice and
  Laughlin 2020 (arXiv:2010.13791v4), a poly and a PCA row per candidate. The poly row carries every verdict
  and the set statistic. A PCA row whose place or distance differs (8, 9, 10, 14) gets a score and a level.
- Pixels: one 84 x 84 px MAST TESScut tile of sector 19 per candidate, centered on the sky midpoint of the
  reflex track (no intrinsic velocity) that ends at the published place (`tables/plan.tsv`).
- Spacecraft: JPL Horizons hourly vectors of TESS. Stars: one Gaia DR3 cone per tile.
- Script: `rice_laughlin_forced.py`; offline checks: `tests/test_tess_rice_laughlin_forced.py`.

## Reader

The stage 3 reader of `blind_search_ccd.py`: the star model of the tile (`gpu_residual`), the V4 background
(`stage3_background`, 15 px box, three-day window), the matched filter of the fitted ePSF, the Huber score
images, and the score (robust stacked sum less the null mean, over the null standard deviation).

- Track family: tracks of `velocity_grid` (linear velocity inside the escape disk, plus parallax) at the two
  trial distances 30 au x 1.1^k that bracket the published distance, ending within 2 px of the published
  place (13 integer pixels at most) at BTJD 1838.92. The PCA row of candidate 9 at 202.8 au takes k = 20
  and 21 (201.8 and 222 au).
- Forced score S: the largest score over the members of the family with coverage of half the bins or more.
- Null: per pixel, 24 tracks drawn from the trial set of k = 0 to 20 by the engine's seed
  `NULL_TRACK_SEED`, pooled over 50 px. The script computes it in NumPy and records its difference from
  `empirical_null` on the card.

## Controls, reach and verdicts

- Forward controls: the same members translated by multiples of 8 px across the track of the published
  velocity, where every stacked pixel of the family stays 12 px or more inside the tile. When fewer than three
  translates pass, the rule applies to the track of the published velocity alone, and the record names which
  rule held.
- Reversed controls: the family built on the time-reversed axis (the engine's reversal), scored on the
  reversed residual at the place and at each translate.
- A control keeps the members that S took on its axis. A translate at which a member lacks coverage is
  dropped and counted.
- Level: (b + 1) / (K + 1), K the controls and b the controls at or above S.
- Published velocity: the member of the velocity grid at the published distance whose displacement from the
  first bin to the epoch is nearest (shift_x, shift_y) under either sign.
- Reach: at each surviving forward translate, one source of the published flux, 0.91 x
  10^(-0.4 (V - 21.27)) e/s, moving at the published velocity and distance, enters the binned calibrated
  cube before the star model, one source per fit. Reach is the share of these whose family score exceeds every
  uninjected control except the forward control at the same translate.
- Verdict: "cannot reach" when reach is under 0.5 (or no control exists); else "confirms" when b = 0; else
  "contradicts" when reach is 0.8 or more and S lies below the median of the controls; else "undecided".
- Set statistic: over the candidates with reach 0.5 or more, the mean mid-rank of S among its own controls,
  scaled to (0, 1), with the exact two-sided p (distance of the mean from 1/2) under independent ranks,
  uniform over 1 to K + 1.

## Injection medians and expected scores

Median search score of the 16 (15 at factor 0.65) camera 1 CCD 3 injections at 80 au, by factor of
0.91 e/s (`rice_laughlin_forced.py medians`, from
`../background-box-size/tables/injections-grid7-b15.tsv`): 0.55: 6.59; 0.65: 7.12; 0.75: 8.40;
0.85: 8.99. Least-squares line: 1.83 + 8.49 x factor. Expected S is that line at the published magnitude;
it extrapolates beyond 80 au everywhere the distance differs from 80 au, and outside factors 0.55 to 0.85 for
candidates 7, 8, 14, 16 and 17. The forced family is smaller than the blind search's, and the camera and
field differ.

| Number | Distance (au) | V | Factor | Expected S |
|---|---|---|---|---|
| 7 | 106.7 | 20.74 | 1.63 | 15.7 |
| 8 | 107.1 | 22.02 | 0.50 | 6.1 |
| 9 | 201.7 | 21.77 | 0.63 | 7.2 |
| 10 | 91.5 | 21.89 | 0.57 | 6.6 |
| 11 | 162.1 | 21.92 | 0.55 | 6.5 |
| 12 | 126.0 | 21.85 | 0.59 | 6.8 |
| 13 | 98.0 | 21.96 | 0.53 | 6.3 |
| 14 | 81.8 | 22.23 | 0.41 | 5.3 |
| 15 | 119.9 | 21.91 | 0.56 | 6.5 |
| 16 | 91.7 | 22.04 | 0.49 | 6.0 |
| 17 | 85.6 | 22.20 | 0.43 | 5.4 |

## Predictions

- P1. Of the candidates with reach 0.5 or more, at most two are "confirms". Four or more count against it.
  Basis: each was found blind at 3.0 to 7.1 sigma by a search that states reliable recovery only to V 21, none
  has a designation, and the stage 3 reader at V 21.9 and 80 au scores a median near 6.6.
- P2. The two-sided p of the set statistic exceeds 0.05. A p below 0.01 with the published places ranking
  high counts against it and says the published list holds real sources as a set.
- P3. Candidates 9 and 11 (201.7 and 162.1 au, 0.8 to 1.0 px per day) are "cannot reach": the three-day
  window of V4 removes most of a source that moves under 3 px in the window. A reach of 0.8 or more at either
  counts against it.
- P4 (control). At candidates 10, 13, 14, 16 and 17, inside 100 au, reach is 0.8 or more. A lower reach at
  three or more counts against the depth the injection table states and voids every "contradicts" verdict.

## Exploratory run before this record

The reader ran on retained binned camera 1 CCD 3 data of sector 19, at a place of no candidate, to test
the 84 px star model and time it: 26 s without injections and about 130 s with six, 2.0 GiB of card
memory, and a largest difference of 1e-7 between the NumPy and card null maps. Six injections at 90 au scored
10.9 to 13.2 at V 20.0 and 2.9 to 7.1 at V 21.9, against controls of 1.4 to 3.6. The predictions and
thresholds stand as written before that run.

## What the record cannot show

The published magnitudes come from the authors' own flux calibration, and the TESS band is not V. A tile of
84 px gives about 6 forward controls at most and about 13 controls in all, so the smallest level is about
1/14 and one candidate's level alone decides little. Translated and reversed controls are not exactly
exchangeable with the published place. A "contradicts" verdict concerns a source of the published flux on
this family of tracks in these pixels.
