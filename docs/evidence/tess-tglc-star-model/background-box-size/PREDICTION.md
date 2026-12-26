# Prediction records: the box size of the stage 3 box median

The V4 background of [blind_search_ccd.py](../blind_search_ccd.py) subtracts, after the side medians and the column median, the median of a
15 by 15 pixel box about every pixel. These records ask whether a smaller box finds more slow bodies. Each was written with its UTC time
in a working record outside this repository before the run it names, and none was committed to this repository before its run: their order in time rests
on that record, not on the history of this file. They are reproduced with their numbers unchanged. Sector 19, camera 1.

## 1. 11 by 11 on the known slow bodies (2026-12-25T15:09:04Z)

Run: [known_body_scores.py](../known_body_scores.py) score on CCD 3 and CCD 4 with the box at 11 by 11, judged against the retained 15 by
15 scores. Control first: the 15 by 15 box through the same run-time replacement returns two bodies' retained scores to 1e-6.

Estimate: for a point kernel of 8 effective pixels the flux kept falls from 0.964 to 0.934 while the background error it removes is worth
about +0.02 in log score, against +0.048 measured on trailed asteroids.

- Predicted: the judge's verdict is undecided; the mean change of z over the usable bodies lies within 0.25; the median log ratio of the
  forced scores of the bright bodies lies within 0.03.
- Counts against the estimate: a verdict of better or worse, or a bright-body median log ratio beyond 0.05.

## 2. Full search at 11 by 11 on CCDs 3 and 4 (2026-12-25T16:34:05Z)

Run: search3 forward, reverse and grid7 on the 64 cores of CCD 3, forward and reverse on CCD 4, then admit3. Retained at 15 by 15:
thresholds 7.167 (CCD 3) and 7.268 (CCD 4); four finds at 8.353, 12.625, 11.150 and 10.188; grid7 on CCD 3 recovers 252 of 256 by the
threshold.

- Predicted: thresholds within 0.30 of the 15 by 15 values; the four finds stay found, each forward peak higher by 0.0 to 0.8; grid7
  recovers 252 to 256, with a mean paired change of the injected peak score of +0.05 to +0.50; no new forward peak above a threshold.
- Counts against: a threshold higher by more than 0.30 without a matching rise of the finds, a lost find, or a mean paired change at or
  below zero.

## 3. 13 by 13 and 9 by 9 on the known slow bodies (2026-12-25T22:43:56Z)

Seen beforehand: records 1 and 2 (11 against 15: +0.31 in mean z, bright +0.67, faint +0.02).

- Predicted: (a) 13 against 15: mean change of z +0.08 to +0.22, bright +0.2 to +0.5. (b) 9 against 15: all +0.30 to +0.60, bright +0.7 to
  +1.3, faint -0.05 to +0.15. (c) The all-body mean orders 9 above 11 above 13 above 15. (d) No bright body falls from 11 to 9 by more
  than 0.15 in z.
- Counts against: (a) or (b) outside its range; 9 at or under 11; a bright body falling by more than 0.15.

## 4. 7 by 7 and 5 by 5 on the known slow bodies (2026-12-26T00:23:46Z)

Mechanism assumed: the gain comes from background structure under about 10 pixels; the median of n pixels adds 1.25 / sqrt(n) of a
pixel's noise, and a profile 1.9 pixels wide fills near half of a 5 by 5 box, where the median starts to carry source flux.

- Predicted: (a) 7 against 15: all +0.55 to +0.95, bright +1.2 to +2.0. (b) 5 below 7 on the bright mean. (c) At 7 at most two bright
  bodies fall against 9, none by more than 0.3.
- Counts against: 7 at or under +0.53; 5 above 7; three or more bright bodies falling, or one by more than 0.3.
- Limit stated beforehand: the forced z measures a body against the null of its own core, while the search threshold is the largest of
  all reversed peaks; the size is confirmed by a full search.

## 5. Faint injections through the blind search at five sizes (2026-12-26T03:34:55Z)

Run: search3 forward, reverse and grid7 on the 64 cores of CCD 3 at 15, 9, 7 and 5 pixels, and grid7 alone at 11 (its other passes
exist from record 2), with the grid7 factors 0.55, 0.65, 0.75 and 0.85 of 0.91 e/s in place of 1, 1.5, 2 and 3; the 256 places and
distances are the retained ones, 64 tracks a factor. The runs replaced the box half-width and the factors at run time, before the
variant names existed; [background_box_size.py](background_box_size.py) faint with a named variant is the same computation
([RESULT.md](RESULT.md), "The named variants").
Recovery is counted by admit3 against each size's own reversed-pass threshold R.

Control that can fail: the 15 by 15 passes reproduce R = 7.167 and the forward peaks 8.353 and 7.657 to 0.001.

- Predicted: (a) recovered at 15: 112 of 256 (95 to 130), by factor near 6, 19, 35 and 51 of 64. (b) R within -3 to +6 percent of 7.167
  at 9, 7 and 5. (c) Mean paired change of the grid peak score against 15: +3, +6.5, +9 and +11 percent at 11, 9, 7 and 5, each within
  2.5 points. (d) Recovered against 15: +6 to +16 at 11, +14 to +32 at 9, +20 to +45 at 7, +10 to +50 at 5. (e) The find at (1988, 713)
  stays found at every size, and no forward peak above R appears at a place absent at 15.
- Counts against a smaller box: the control failing; the best size recovering under 16 more than 15 (two binomial standard deviations);
  R rising by more than the grid scores at a size; a new forward peak above R at 7 or 5 that is not a catalogued body.
- Decision rule fixed here: the size with the largest recovered count, a larger box within 8 of it preferred.

## 6. Catalog check of the new peaks at 7 by 7 (2026-12-26T08:12Z)

Reason: the peak at (1433, 1998) is absent from the census of 2026-12-21 and carries a catalogued orbit since 2026-12-22, so a census
match is dated. Input: JPL sb_ident, geocentric, 2019-12-11 12:00 UT, asteroids, V to 24, half-width 0.05 degree, at the sky places of
five peak pixels.

- Controls that can fail: the query at (1433, 1998) returns 2018 PO175 within 60 arcsec, and the query at (1988, 713) returns 470443
  (2007 XV50) within 60 arcsec.
- Predicted: no body slower than 12 arcsec per hour within 60 arcsec of the three peaks new at 7 by 7 (probability 0.8 each).

## 7. Pixel variance of the CCD corner under a small box (2026-12-26T09:12:32Z)

Reason: the forward peaks (105, 271) and (154, 137) and the reversed peak (62, 345), which a 7 or 5 pixel box raises, lie in cores
(0, 1) and (0, 0). Claim under test: the pixel variance falls faster there than elsewhere when the box shrinks, which would raise snr
in both passes. Run: the forward cube of each of the 64 cores of CCD 3 without injection through stage3_background under V4, V4b7 and
V4b5; per core, the median over its pixels of variance(V4bN) / variance(V4). The run is not part of
[background_box_size.py](background_box_size.py), and its ratios are not retained.

- Control that can fail: the ratio is below 1 in every core, and a second V4 call returns the same variance map.
- Predicted if the claim holds: at 7 by 7 both cores are among the 4 lowest of 64, and (0, 1) is lowest or second lowest at 5 by 5.
  Stated beforehand: probability 0.4 that this holds, since the reversed maximum of core (0, 1) rises by 34 percent, more than a
  variance ratio is likely to explain; a residual with time structure along particular tracks is the rival.
- Counts against the claim: both cores inside the middle 80 percent of the 64 ratios at 7 by 7.
