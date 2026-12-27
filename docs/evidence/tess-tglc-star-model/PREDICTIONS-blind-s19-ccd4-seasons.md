# Predictions: the CCD 4 body in other seasons of ZTF

Written before any image of these seasons was fetched and before their number was known. Code: [blind_s19_ccd4_seasons.py](blind_s19_ccd4_seasons.py). The source it follows: [results of 2019 and 2020](blind-s19-ccd4-ztf-stack-results.md).

## Question

A chance alignment or a subtraction fault of 2019 and 2020 has no reason to stand, a year earlier or later, where one bound orbit puts it. A body has to.

## Orbits

[orbits.tsv.gz](blind-s19-ccd4/seasons/orbits.tsv.gz) holds 2,000 bound orbits (barycentric place and velocity at BTJD 1828.6, au and au/day), drawn from 6,000 samples of exp(S^2 / 2) on the retained ZTF maps, S divided by its null spread of 1.14, with the TESS track as a 3 arcsec constraint.
The two halves of the chain agree within 0.03 standard deviations. Exploratory reading of the sample: semimajor axis 39.1 to 40.0 au, eccentricity 0.10 to 0.16, inclination 16.79 to 16.81 degrees, perihelion 33.5 to 35.3 au (95 percent). The place in the
neighboring seasons is a strip with standard deviations of about 20 by 1.5 arcsec. The attraction of single planets is left out; Neptune, then about 90 degrees away on the sky, moves the place by less than 1 arcsec in 520 days.

## Test

- **Images.** Every g and r difference image of ZTF that holds the predicted place, from 520 to 225 days before and after BTJD 1828.6.
- **Statistic.** S of the sum over both seasons, the largest over the 2,000 orbits. No other freedom.
- **Null.** The same orbits moved by one constant vector of a 9 by 9 grid of 48 arcsec. A vector counts only if no orbit of the sample then follows the unmoved track of another within 10 arcsec in both seasons.
- **Order.** The null cells and the injected bodies (r = 22.0 and 22.4, one in each null cell, on a random orbit of the sample) are committed with the home cell withheld. Then the home cell is opened once.
- **Seeds.** 30726 for the orbit sampler and 61605 for the injected bodies, values 2 and 3 of `docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json`.

## Reading

| Home cell | Reading |
|---|---|
| S above every null cell, tail p at or below 0.001, and S of each season at least 2.5 on the same orbit | confirmed in other seasons |
| S above every null cell, another condition fails | above the null, not confirmed |
| otherwise, with at least 90 percent of the injected bodies at r = 22.0 recovered | the source of 2019 and 2020 is not a body on a bound orbit of this sample |
| otherwise, with fewer recovered | no verdict: the images are too few or too shallow |

## Predictions

| Item | Prediction | What counts against it |
|---|---|---|
| D-1 (power) | at least 90 percent of the injected bodies at r = 22.0 exceed the largest null cell | fewer |
| D-2 (the body) | confirmed in other seasons | any other row of the table above, D-1 holding |
| D-3 (brightness) | the flux of the best orbit, in units of r = 22.5, lies within 25 percent of 1.46, its value in 2019 and 2020 | a flux outside 1.10 to 1.83 |
| D-4 (orbit) | the best orbit has a semimajor axis of 39.0 to 40.1 au | outside |

D-4 follows from the sample almost by construction and tests the code more than the body.
