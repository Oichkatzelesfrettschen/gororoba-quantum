# Predictions: the place of the CCD 4 body in each season from 2021 to 2025

Written with the list of images and their depths in hand and before any of their pixels was fetched. Code: [blind_s19_ccd4_astrometry.py](blind_s19_ccd4_astrometry.py). The body: [results of three seasons and Pan-STARRS1](blind-s19-ccd4-seasons-results.md).

## Track and places

The track is the median orbit of [the three-season sample](blind-s19-ccd4/seasons/orbits-three-seasons.tsv.gz) with the pull of the four giant planets, refitted to 2018 to 2021; the pull moves the place by 0.16 arcsec at the end of 2026. The errors are the sample's standard deviations along the long and short axis.
The expected S is that of a source of r = 22.2 and g - r = 0.65 from the archive's depths; the three opened seasons read 1.16, 1.63 and 1.32 times that value.

| Season | Images | Nights | Mean BTJD | RA | Dec | Long, short error (arcsec) | Expected S |
|---|---|---|---|---|---|---|---|
| 2021 | 133 | 51 | 2566.74 | 81.13033 | 39.75051 | 0.24, 0.06 | 9.2 |
| 2022 | 228 | 87 | 2893.92 | 84.63879 | 39.64639 | 0.64, 0.08 | 13.3 |
| 2023 | 161 | 68 | 3274.08 | 86.65525 | 39.55739 | 1.12, 0.10 | 10.8 |
| 2024 | 124 | 70 | 3639.23 | 89.05932 | 39.37909 | 1.76, 0.13 | 10.1 |
| 2025 | 130 | 69 | 3952.10 | 92.19402 | 38.86307 | 2.57, 0.14 | 9.4 |

## Test

- **Stack.** Each season is one stack on the track, each night's numerator and weight divided by the square of its measured spread where that exceeds 1. A reading is the largest S within 10 arcsec, its place by a parabola through the neighboring pixels.
- **Null.** The 80 other cells of a 9 by 9 grid of 48 arcsec in the same stack, read the same way.
- **Position error.** 80 bodies of r = 22.2, one in each of those cells at a random place within 8 arcsec, are put into the images. The error on each axis is the root mean square of place read less place planted, over the bodies above the largest null cell, times the ratio of their median S to the S of the body.
- **Order.** Null cells and injected bodies of all five seasons are committed with the home cells withheld. Each home cell is then opened once.
- **Seed.** 48301, value 11 of `docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json`.

## Predictions

| Item | Prediction | What counts against it |
|---|---|---|
| G-1 (power) | in each season at least 90 percent of the injected bodies exceed the largest null cell | fewer in any season |
| G-2 (the body) | in each season the home cell exceeds the largest null cell | any season that does not, G-1 holding there |
| G-3 (place) | the offset from the track, weighed by the sample's covariance plus the position error squared, gives chi-square at or below 9.21 in each season (2 degrees of freedom) and 23.2 over all five (10) | a larger value |
| G-4 (brightness) | the weighted mean r of the five seasons lies between 21.9 and 22.4 | outside |
| G-5 (orbit) | with these places the semimajor axis stays within 39.383 to 39.401 au | outside |
| G-6 (color and drift) | the r and g places of a season, and those of its halves, agree within three standard errors | a larger difference |

The weakest is G-3 in 2025, where the track's error is 2.6 arcsec and rests on one orbit sample whose repaired sampler widened it by 12 percent.

## Amendment: the track that Pan-STARRS1 also allows

Written after an outside reader found that the best Pan-STARRS1 orbit runs beside the ZTF track, with part of the new images fetched, none of them made into a map and no cell read. The places above come from ZTF of 2018 to 2021 alone. [A grid of orbits](blind-s19-ccd4/astrometry/pan_starrs_tie.py) over the sample's two widest directions, weighed by the Pan-STARRS1 images of 2010 to 2014 with no free offset, gives a sharper place against the same track:

| Season | East (arcsec) | North (arcsec) | Error along the track |
|---|---|---|---|
| 2021 | -0.24 | -0.02 | 0.02 |
| 2022 | -0.74 | 0.00 | 0.08 |
| 2023 | -1.29 | 0.04 | 0.10 |
| 2024 | -2.04 | 0.14 | 0.14 |
| 2025 | -2.97 | 0.37 | 0.20 |

- **G-7 (one body in both surveys).** The five measured offsets agree with this table better than with zero: their chi-square against the table is the smaller one, and at or below 23.2 with the position error, the table's error and 0.15 arcsec for the frames of the two surveys added in squares. A larger chi-square, or one that prefers zero, counts against it.
- **G-3** stays as written.

The stack, the cells, the bodies and the order of opening are unchanged.

## What the injected bodies cannot show

- **Color.** They carry no differential refraction. An outside reader puts that at 0.3 to 0.9 arcsec between extreme colors; the body's g - r of 0.67 is ordinary, and G-6 reads the difference between the filters directly.
- **Star image.** They share the archive's image of a point source with the search.
- **Reference.** The reference image may hold a trace of the body, and its stars carry proper motions, near 0.03 arcsec over the seven years.
- **Known body.** 2018 PO175, read by the same code against its catalog orbit, is the control for all three; it is run beside the opening and has no part in the tests above.

A place from a season's stack is not an observation of one night. Whether the Minor Planet Center takes such places is open, and nothing is sent.
