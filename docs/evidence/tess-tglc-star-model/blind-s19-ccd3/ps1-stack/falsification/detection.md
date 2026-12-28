# 2018 PO175 in Pan-STARRS1: attempt to break the detection

Own reduction: reduce.py (maps), common.py, a0.py (reproduction, variants), a1.py (static source), a2.py (null, radius, offset),
a3.py (stack flux at the track, stations). Printed tables: a0.out, a1.out, a2.out, a3.out, a4.py/a4.out, a5.py/a5.out; per-exposure.tsv. The module was not imported. Seed 16219 (night scramble).

## Reproduction (measured)
S 26.09 at (1.75, 0.50), null max 6.63, r 22.19. 54 exposures give a map; only 44 have weight at the body's position
(9 of the other 10 have no weight there with or without the static mask, 1 is masked).
Local sky: 26.08 / 6.84. No static mask: 25.59 / 13.47. 2-sigma static mask: 16.25 / 6.67 (28 exposures). First warp: 26.21 / 6.95.

The reduction follows the module's method, so the match checks the code; the method is tested by the local-sky, no-mask and
stack-subtracted variants. The 2-sigma mask lowers S to 16.25 because it masks the position in 16 more exposures (the body's own
imprint in its stacks reaches that level: median stack S 1.4, largest 5.7); it was not traced exposure by exposure.

## The weakening, in numbers
54 exposures are 44 with weight, on 22 nights. Significance in noise units is 15 to 21 by estimator: night jackknife of the flux with the
assumed colors 15.2, with per-filter fluxes 20.6; S over the fixed-offset null spread 16.5; over the document's spread 19.8. Table: per-exposure.tsv.

## 1. Static source: fails
22 nights with weight; largest night share of the numerator 10.9 percent; 41 of 44 exposures positive.
Without the strongest 1, 3, 5, 10 exposures: 25.11, 23.31, 21.67, 17.52 (null max 6.3 to 7.3). Without the strongest 10 nights: 10.69 (null 7.17).
Seasons alone (S): 16.78, 14.40, 6.77, 10.21, 9.34 (free rescan); searched positions run RA 53.1 to 61.0 deg, several degrees apart.
Stack subtracted exposure by exposure: 22.93 (null 6.95).
The stack holds flux at the track: 0.161 against null cells -0.037 +- 0.039, 12 percent of the warp flux 1.332. The body's own
share expected in its stacks (same-night, same-filter exposure time over stack exposure time) is 10 percent, without outlier
rejection. Inference: most or all of it is the body itself. The subtracted S is lower by construction and is not independent support.

Subsets against their own null maxima (free rescan):

| Subset | S | null max |
|---|---|---|
| g / r / i / z | 6.73 / 14.53 / 13.53 / 17.21 | 10.70 / 4.89 / 9.12 / 6.38 |
| seasons 2010.9 to 2015.0 | 16.78 / 14.40 / 6.77 / 10.21 / 9.34 | 9.86 / 5.32 / 4.83 / 5.03 / 7.95 |

g alone does not exceed its disk-scan null (6.73 against 10.70). At the all-filter position it is 6.29 against 2.88, so the g
flux of the color row rests on the position fixed by the other filters. Season 2015.0 clears its null by 1.4 only.

## 2. Null: fails
Home weight 406 against null 332 to 475 (median 394); exposures with weight 44 against 35 to 49.
Night scramble, 3000 draws: median 3.42, 99 percent 5.97, max 7.70.
Time shift along each exposure's own sky motion, 0.2 to 1 d both ways: largest 4.79; the same exposures unshifted 14.6 to 25.3.
Literal other-night swap: only 3 exposures fit the 120 arcsec cutouts (4.08 against 8.13); it cannot decide.

## 3. Search radius: fails
S(0,0) 8.77 against zero-offset null max 2.62 (sd 0.97). Radius 1, 2, 7.5: 19.20, 26.09, 26.09; null max 4.01, 4.52, 6.63.
S >= 0.5 of peak only in E 0.5..2.75, N -0.5..1.5; farther than 3 arcsec from the peak (12 arcsec disk) max 4.05.

## 4. Offset: fails (it supports the orbit)
Scaled vector 26.09; constant vector 22.17; declination only 9.72 constant, 9.74 scaled; RA only 19.36, 22.94.
Free unscaled position by season 2010.9, 2011.8, 2013.0, 2013.9, 2015.0:
E 1.50, 1.25, 0.75, 0.75, 0.50 (scaled vector predicts 1.53, 1.27, 1.00, 0.80, 0.63); N 0.50, 0.25, 0.50, 0.25, 0.25.
Measured: the offset lies close to the line of motion, east of the track (motion is westward), and shrinks as the orbit error does.
Weaker part: from MJD 56078 flux is r 22.38 against 22.07 before; S 14.35 where constant flux predicts 17.05; season 2013.0 has 5.67 against 9.18.
With one flux per filter the expectations are 16.01 (second half) and 7.88 (season 2013.0), so the filter mix explains part;
chi-square about constant flux falls from 136 (43 dof, 75 expected) to 106 (40 dof, 70 expected). The rest is not decided.
Night jackknife with per-filter fluxes: amplitude / error 20.6.

## 5. Circularity: fails as far as testable
All 46 MPC observations are ZTF (I41), 2018-08 to 2025-07. Exposures lost for no data are lost on pixel coverage, not on flux.
The null cells use the same exposure list. No way found for the list to put light on a path that moves with the track.
Not tested (no network): the Horizons track, the image search and the error constants.

## What to change
"54 of them give a map; the warps of the others hold no usable data about the track." should add:
"Only 44 of the 54 carry weight at the body's position, and S rests on those."
