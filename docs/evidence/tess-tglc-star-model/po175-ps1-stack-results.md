# Results: 2018 PO175 stands in Pan-STARRS1 images of 2010 to 2015

Record: [PREDICTIONS-po175-ps1-stack.md](PREDICTIONS-po175-ps1-stack.md), committed before any Pan-STARRS1 pixel was fetched. Code: [po175_ps1_stack.py](po175_ps1_stack.py). The control, the null and the injections were
committed with the target's home cell withheld (7f3276929); the cell was then opened once. Seed of the injections: `qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json#1` (value 63631).

A second ground telescope holds the body that the blind search of TESS sector 19 found, at the place its orbit gives, three to eight years before the first observation that orbit uses.

## Registered reading

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| P-1 (control) | 2007 XV50 exceeds its largest null cell | S = 41.66 against 5.12, 0.71 arcsec from the track at 2010.0 | holds |
| P-2 (power) | at least 43 of 48 at r = 21.9 | 48 of 48 at 21.9, 22.4 and 22.9 | holds |
| P-3 (the body) | above every null cell, S at least 10 | S = 24.01 against 5.81 (48 cells), 1.82 arcsec from the track at 2010.0, where the orbit's 1-sigma error is 2.49 | holds |
| P-4 (color) | g - r between 0.5 and 0.9 | 23.40 - 22.32 = 1.08 | fails: redder |

## Corrected reading

A review after the opening found three defects of the code, and the corrected run was made with the answer known. (1) The sky level of an exposure was taken with its static sources, which lowers every S. (2) The stacked images are stored on
an asinh scale and were read without the inverse. (3) Of two warps of one exposure the first was kept, not the fuller. [corrected/](blind-s19-ccd3/ps1-stack/corrected/) holds the outputs; no verdict changes.

| Quantity | Registered | Corrected |
|---|---|---|
| 2018 PO175, home cell against the largest null cell | 24.01 against 5.81 | 26.09 against 6.63 |
| 2007 XV50, the same | 41.66 against 5.12 | 40.88 against 6.55 |
| Injected bodies recovered at 21.9, 22.4, 22.9 | 48, 48, 48 of 48 | 48, 48, 48 of 48 |
| S before and from MJD 56078 (27 exposures each) | 20.70, 12.78 | 22.08, 14.35 |
| g, r, i, z | 23.40, 22.32, 22.03, 21.62 | 23.37, 22.23, 21.95, 21.58 |
| g - r | 1.08 | 1.14 +- 0.25 |

- **S is not in units of its standard deviation.** Over the offsets of the null cells it has mean -0.12 and spread 1.32, since resampling correlates neighboring pixels. The verdicts rest on the null cells, which carry that spread. The error of g - r
  includes it; the errors printed in the output files do not. The control has mean 0.34 and spread 1.40.
- **Color.** The section below widens this to 1.0 +- 0.3. 1.14 +- 0.25 agrees with the ZTF stack's 1.0 +- 0.2 ([results](blind-s19-ccd3-ztf-stack-results.md)), and the predicted upper edge of 0.9 lies one standard error below it. The published ZTF magnitudes
  ([mpc-observations.tsv](blind-s19-ccd3/ztf-stack/mpc-observations.tsv)) give 0.67 +- 0.10 from the mean of each filter. Hypothesis: a list of single detections near the limit keeps the bright g readings, which makes that color too blue; the stacks read
  every image.
- **Brightness.** The magnitudes are uncalibrated: a round Gaussian of the survey's median seeing stands in for each exposure's PSF. A comparison with stars of the same cutouts would calibrate them and is made below.

## Attempts to refute it

Two independent readers attacked the record with their own code; their reports and tables are in [falsification/](blind-s19-ccd3/ps1-stack/falsification/).

| Attack | Measured | Outcome |
|---|---|---|
| The printed magnitudes leave out the assumed color, so g - r is 1.79 | sources of known magnitude in 48 places read 0.05 to 0.06 faint in all four filters; the claim needs -0.65 in g | refuted |
| A star or a few exposures make the signal | S = 17.5 without the 10 strongest exposures; the largest night holds 10.9 percent | refuted |
| The null cells are not like the home cell | 3,000 reorderings of the nights reach at most 7.70 | refuted |
| The free offset makes the signal | at zero offset S = 8.77, against 2.62 for the largest null | refuted |
| The offset is a chance place | by season it is 1.50, 1.25, 0.75, 0.75 and 0.50 arcsec east; the orbit's error predicts 1.53, 1.27, 1.00, 0.80 and 0.63 | supports the body |
| 54 exposures carry it | 44 have weight at the body, on 22 nights | corrected here |
| g - r is 1.14 +- 0.25 | four g exposures carry 74 percent of the g signal; weights from the stars of each exposure give 0.96 to 1.03 | weakened to 1.0 +- 0.3 |

A color of 1.0 +- 0.3 does not separate the ZTF stack's 1.0 from the 0.67 of the published detections, and the hypothesis on detections near the limit has no support left from it. The later half reads S = 14.35 where a constant flux predicts 16.0 to 17.1; that
gap is unexplained. The assumed Gaussian is narrower than the star images, and the injected bodies share it, so the
0.05 to 0.06 of the first row is no test of the brightness. Weighted as the stack weights its exposures, stars of the same cutouts give g 23.15, r 22.12, i 21.82 and z 21.39 and
g - r = 1.03 ([magnitude-scale.md](blind-s19-ccd3/ps1-stack/falsification/magnitude-scale.md), section 5, the shrunk row). An unweighted median over all warps ([star-calibration.tsv](blind-s19-ccd3/ps1-stack/star-calibration.tsv)) counts some exposures twice and others that hold no signal, and is superseded by that table.

## What it settles

Every published observation of 2018 PO175 is from ZTF, and the stack that identified the TESS peak reads ZTF as well. Pan-STARRS1 shares neither telescope, site, camera nor years with them, so the body no longer rests on one survey.
The track searched is the ZTF orbit's own, carried back three to eight years, and it held to within its stated error; no orbit is fitted to the Pan-STARRS1 images, so they confirm that orbit and do not measure one independently.
The link between the body and the TESS peak stays the position match of 2019: 2.82 arcsec at the middle of the sector and at most 6.09.

## Data

The Solar System Object Image Search lists 98 warps of the body in g, r, i and z, which are 76 exposures. 54 of them give a map, and 44 carry weight at the body's position; the warps of the others hold no usable data about the track. The archive's cutout service answered every
request with an error, so whole images were read and cut here; [po175-manifest.tsv](blind-s19-ccd3/ps1-stack/po175-manifest.tsv) and [xv50-manifest.tsv](blind-s19-ccd3/ps1-stack/xv50-manifest.tsv) give URL, size and sha256 of each.
[ps1-stack/](blind-s19-ccd3/ps1-stack/) also holds the exposure lists, every cell table and the printed readings before and after opening. The orbit's error at each date comes from the Minor Planet Center's covariance and is
retained as the constants of the code.
