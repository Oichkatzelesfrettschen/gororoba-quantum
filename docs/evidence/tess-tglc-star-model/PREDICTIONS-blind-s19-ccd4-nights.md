# Predictions: the CCD 4 body on single nights

An unregistered look on 2026-12-27 read S at the body's predicted place, one pixel a night, on the 310 ZTF nights of 2021 to 2025 and the 18 Pan-STARRS1 nights: four and two nights reach 5 (median of the ZTF nights 1.67). It corrects the sentence "no single night shows the body" of [the season results](blind-s19-ccd4-astrometry-results.md). No place on those nights, no null cell of any night and no single-night value of the ZTF seasons 2018-2019 and 2020-2021 had been read. A table of the 48 nights of 2019-2020 has been in the repository since the discovery ([nights.tsv](blind-s19-ccd4/ztf-stack/nights.tsv)), on an earlier orbit. Code: [blind_s19_ccd4_nights.py](blind_s19_ccd4_nights.py).

## The six nights

Every image is read on the orbit of eight seasons; the motion is that of the orbit.

| Survey | Day | Images | Span (hours) | Motion (arcsec) | S of the look | Orbit's error (arcsec) |
|---|---|---|---|---|---|---|
| ZTF | BTJD 2801.99 | 5 | 0.24 | 0.78 | 7.23 | 0.11 by 0.09 |
| ZTF | BTJD 2906.84 | 5 | 2.58 | 8.50 | 5.39 | 0.08 by 0.05 |
| ZTF | BTJD 3061.66 | 4 | 0.11 | 0.37 | 5.53 | 0.25 by 0.11 |
| ZTF | BTJD 3168.99 | 5 | 0.24 | 0.79 | 5.88 | 0.10 by 0.09 |
| Pan-STARRS1 | MJD 56624 | 8 | 4.56 | 16.55 | 6.24 | 0.93 by 0.22 |
| Pan-STARRS1 | MJD 56994 | 3 | 0.83 | 3.03 | 5.15 | 0.73 by 0.18 |

## Test

- **Reading.** The largest S within 3 arcsec of the place, divided by the spread of S over the null cells' middles where that exceeds 1, and its place by a parabola.
- **Null.** In the same night's maps, 80 cells of 48 arcsec for ZTF and the covered cells of a 10 arcsec grid for Pan-STARRS1, moved with the body and read the same way.
- **Error.** A body in each cell, within 1.5 arcsec of its middle, with the flux that gives the S of the look. The error on an axis is the root mean square of place read less place planted, over the bodies above the largest null cell; the orbit's error is added in squares.
- **Held still.** On the two nights longer than two hours the same images are summed at fixed places on the sky, and the largest S over the whole path and 3 arcsec around it is read. That search has more places than the moving one, which works against the prediction.
- **Order.** Null cells and planted bodies are committed with the body's readings withheld, which are then opened once.
- **Seed.** 57698, value 13 of `docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json`.

## Predictions

| Item | Prediction | What counts against it |
|---|---|---|
| N-1 (the nights) | on at least 5 of the 6 nights the body's reading exceeds the largest null cell of its night | fewer |
| N-2 (chance) | over the 310 nights of 2021 to 2025 a null cell's middle reaches 5 on at most 0.1 nights in the mean, and none on more than 2 | more |
| N-3 (place) | the offset from the orbit gives chi-square at or below 9.21 on each night (2 degrees of freedom) and 26.2 over the six (12) | a larger value |
| N-4 (motion) | on both long nights S along the motion exceeds the largest S held still by at least 1 | either night that does not |
| N-5 (fresh nights) | over the nights of 2018 to 2021 the body reaches 5 on 1 to 9 nights, and its median S is at least 1.2 | outside |

N-1 is weak evidence on its own, since the six nights were chosen by their S. N-2 to N-5 carry the test. The weakest is N-4 on BTJD 2906.84, where five images in two filters share an S near 5.

For Pan-STARRS1 the season results already hold the offset of the whole stack, 0.50 and 0.25 arcsec, so N-3 is less fresh there.

Nothing is sent to the Minor Planet Center.
