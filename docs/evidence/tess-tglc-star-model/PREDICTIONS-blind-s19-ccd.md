# Prediction: sector 19 blind search, stage 2 (the whole of camera 1 CCD 4)

Committed before the full-CCD residual cube exists and before any stage 2 search runs. Stage 1
([PREDICTIONS-blind-s19.md](PREDICTIONS-blind-s19.md), [blind-s19-results.md](blind-s19-results.md)) searched a
140-pixel square, 0.5 percent of the CCD.

## Inputs, measured before this record

- 1,155 calibrated full-frame images, 1,124 of them QUALITY 0, binned to 190 three-hour bins by
  `tess.ffi_field.bin_frames` in 30 s. At the stage 1 crop origin the binned square equals `read_field` of its TESScut
  tiles: equal bins, bin times within 2e-5 day, flux within 0.002 e/s, WCS positions within 0.68 arcsec.
- A star model per 140-pixel tile on a 15 by 15 grid (overlaps of 3 to 4 pixels), each with its Gaia DR3 cone of 0.67
  degrees and the stage 1 model (`gls_forced_recovery.residual`). The central tile holds 61,006 stars and took 124 s
  at 8 workers.
- Known bodies: JPL `sb_ident` (geocentric, 2019-12-11 12:00 UT, V to 24) lists 11,504 bodies in four boxes over the
  CCD ([blind-s19-ccd/sb-ident.json.gz](blind-s19-ccd/sb-ident.json.gz)); 24 move slower than 12 arcsec per hour.
  Horizons positions seen from TESS (centre 500@-95) at t0 = BTJD 1828.6360 put 12 of them on science pixels
  ([blind-s19-ccd/known-bodies.tsv](blind-s19-ccd/known-bodies.tsv)).
- Prior search: Rice and Laughlin (2020, arXiv 2010.13791) searched sectors 18 and 19 at 70 to 800 au, list no
  candidate on camera 1 of sector 19, and report reduced recovery there, where the Galactic plane crosses.

## Detector

- Mosaic: each pixel takes the tile whose centre is nearest.
- Squares: 64 cores of 256 by 256 pixels. Each core's square adds 80 pixels of margin along columns, the direction of
  the reflex motion (2010 WD81 moves 73 columns and 2 rows over the sector), and 24 along rows, clipped at the CCD
  edge.
- Per square: the line of sight n0 at the core centre, track offsets through the square's own WCS (the frame WCS
  sliced), the stage 1 grids (distances 30 to 100 au by factors of 1.1; velocity steps of 21 arcsec times distance over
  span inside the escape disk at distance plus 1 au), the robust Huber score stack beside the plain stack, support in at
  least half the bins, local peaks merged within 3 pixels, and peaks kept inside the core only.
- Cleaner: `clean_cube` with four samples on each side of a bin and a relative variance floor of 0.1, the background
  rule measured in [gls-gap-results.md](gls-gap-results.md); stage 1 used one sample and 1e-6.
- Stacking on the workstation GPU (PyTorch, float32), admitted only after it matches `shift_sum` on a test cube.
- Null: the same search with time reversed about t0, with `reversal_null_guard` at every core centre.

## Admission and vetting

- Candidate: a forward robust peak above R, the largest reversed robust peak over all 64 cores. Forward and reversed
  peaks are exchangeable under the null, so fewer than one null forward peak is expected above R. Each candidate also
  carries the count of reversed peaks above its value and a tail estimate from an exponential fit to the top 50
  reversed peaks.
- Orbit split: the candidate's robust track score in each TESS orbit (bins before and after the largest time gap) is
  at least half its expected share, T sqrt(W_orbit / W), and at least 2.
- Identification: a vetted candidate within 2 pixels at t0 of a body of the JPL list is a recovery, and otherwise a
  new candidate, reported with its track, distance, rate and a magnitude from the 2010 WD81 flux scale.

## Predictions

The predicted score is S = 13.72 x 10^(-0.4 (V - 21.271)), the stage 1 score of 2010 WD81 scaled by flux with the
Horizons magnitude V.

| Body | V | Distance (au) | Column, row at t0 | S |
|---|---|---|---|---|
| 84922 (2003 VS2) | 19.64 | 35.7 | 730.3, 711.8 | 61.7 |
| 19521 Chaos | 20.81 | 40.3 | 1220.1, 229.7 | 21.0 |
| 2010 WD81 | 21.27 | 56.9 | 430.8, 1735.2 | 13.7 |
| 2018 RW137 | 21.53 | 33.2 | 1359.5, 1539.6 | 10.8 |
| 143991 (2003 YO179) | 21.65 | 38.7 | 1990.2, 359.7 | 9.7 |
| 757460 (2003 UP292) | 21.88 | 27.9 | 115.4, 844.4 | 7.9 |
| 2024 XX49 | 22.32 | 31.1 | 144.6, 314.0 | 5.2 |

- KA-1: 2003 VS2, Chaos and 2010 WD81 each give a forward robust peak within 2 pixels of their t0 position, above R.
- KA-2: 2018 RW137 and 143991 each give a forward robust peak within 2 pixels, among the top 200 peaks of their core.
- KA-3: each recovered body scores within a factor of 2 of its S.
- KA-4: the bodies with V above 23 on the CCD (2000 YD2, 1998 WS31, 2004 TE282, 2004 TX357) give no peak above R
  within 2 pixels.
- NU-1: R lies between 10 and 16.
- IN-1: one injected cube holds 256 tracks, four per core at core offsets (64, 64), (192, 64), (64, 192) and
  (192, 192), with amplitudes 2, 1, 1 and 0.5 times that of 2010 WD81, distances cycling 35, 50, 70 and 90 au, and no
  tangential velocity. A track counts as recovered by a forward peak within 2 pixels of its t0 position above R.
  Recovery reaches at least 80 percent at 2x, 30 to 80 percent at 1x and at most 20 percent at 0.5x.
- Discovery: this record predicts no new object.

A miss of KA-1 refutes the detector's calibration across the CCD, and no new candidate is admitted until the miss has
a measured cause. A miss of any other line is a recorded deviation.
