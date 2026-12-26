# Results: 2018 PO175 stands in Pan-STARRS1 images of 2010 to 2015

Record: [PREDICTIONS-po175-ps1-stack.md](PREDICTIONS-po175-ps1-stack.md), committed before any Pan-STARRS1 pixel was fetched. Code: [po175_ps1_stack.py](po175_ps1_stack.py). The control, the null and the injections were
committed with the target's home cell withheld (7f3276929); the cell was then opened once. Seed of the injections: `qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json#1`.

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
  includes it; the errors printed in the output files do not.
- **Color.** 1.14 +- 0.25 agrees with the ZTF stack's 1.0 +- 0.2 ([results](blind-s19-ccd3-ztf-stack-results.md)), and the predicted upper edge of 0.9 lies one standard error below it. The published ZTF magnitudes
  ([mpc-observations.tsv](blind-s19-ccd3/ztf-stack/mpc-observations.tsv)) give 0.67 +- 0.10 from the mean of each filter. Hypothesis: a list of single detections near the limit keeps the bright g readings, which makes that color too blue; the stacks read
  every image.
- **Brightness.** The magnitudes are uncalibrated: a round Gaussian of the survey's median seeing stands in for each exposure's PSF. A comparison with stars of the same cutouts would calibrate them and is not made here.

## What it settles

Every published observation of 2018 PO175 is from ZTF, and the stack that identified the TESS peak reads ZTF as well. Pan-STARRS1 shares neither telescope, site, camera nor years with them, so the body no longer rests on one survey.
The track searched is the ZTF orbit's own, carried back three to eight years, and it held to within its stated error; no orbit is fitted to the Pan-STARRS1 images, so they confirm that orbit and do not measure one independently.
The link between the body and the TESS peak stays the position match of 2019: 2.82 arcsec at the middle of the sector and at most 6.09.

## Data

The Solar System Object Image Search lists 98 warps of the body in g, r, i and z, which are 76 exposures. 54 of them give a map; the warps of the others hold no usable data about the track. The archive's cutout service answered every
request with an error, so whole images were read and cut here; [po175-manifest.tsv](blind-s19-ccd3/ps1-stack/po175-manifest.tsv) and [xv50-manifest.tsv](blind-s19-ccd3/ps1-stack/xv50-manifest.tsv) give URL, size and sha256 of each.
[ps1-stack/](blind-s19-ccd3/ps1-stack/) also holds the exposure lists, every cell table and the printed readings before and after opening. The orbit's error at each date comes from the Minor Planet Center's covariance and is
retained as the constants of the code.
