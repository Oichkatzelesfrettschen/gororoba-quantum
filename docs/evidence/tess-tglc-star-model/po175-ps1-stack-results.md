# Results: 2018 PO175 stands in Pan-STARRS1 images of 2010 to 2015

Record: [PREDICTIONS-po175-ps1-stack.md](PREDICTIONS-po175-ps1-stack.md), committed before any Pan-STARRS1 pixel was fetched. Code: [po175_ps1_stack.py](po175_ps1_stack.py). The control, the null and the injections were
committed with the target's home cell withheld (7f3276929); the cell was then opened once. Seed of the injections: `qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json#1`.

A second ground telescope holds the body that the blind search of TESS sector 19 found, at the place its orbit gives, three to eight years before the first observation that orbit uses.

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| P-1 (control) | 2007 XV50 exceeds its largest null cell | S = 41.66 against 5.12, 0.71 arcsec from the track at 2010.0 | holds |
| P-2 (power) | at least 43 of 48 at r = 21.9 | 48 of 48 at 21.9, 22.4 and 22.9 | holds |
| P-3 (the body) | above every null cell, S at least 10 | S = 24.01 against 5.81 (48 cells), 1.82 arcsec from the track at 2010.0, where the orbit's 1-sigma error is 2.49 | holds |
| P-4 (color) | g - r between 0.5 and 0.9 | 1.08 +- 0.20 | fails: redder |

- **Both halves.** S is 20.70 in the 27 exposures before MJD 56078 and 12.78 in the 27 after.
- **All four filters.** g 23.40 +- 0.18 (S 6.11), r 22.32 +- 0.09 (12.53), i 22.03 +- 0.09 (11.87), z 21.62 +- 0.07 (16.41).
- **Color.** g - r agrees with the ZTF stack's 1.0 +- 0.2 ([results](blind-s19-ccd3-ztf-stack-results.md)). The 46 published ZTF magnitudes give 0.69 +- 0.08 in a joint fit (exploratory). Hypothesis: a list of single
  detections near the limit keeps the bright g readings, which makes the color too blue; the stacks read every image.
- **Brightness.** The magnitudes are uncalibrated. The round Gaussian stands in for the PSF and loses light, so the r value reads faint against the ZTF stack's 21.9 +- 0.1. The loss is not measured.

## What it settles

Every published observation of 2018 PO175 is from ZTF, and the stack that identified the TESS peak reads ZTF as well. Pan-STARRS1 shares neither telescope, site, camera nor years with them, so the body and its orbit now rest on two
independent ground surveys. The link between that body and the TESS peak stays the position match of 2019: 2.82 arcsec at the middle of the sector and at most 6.09.

## Data

The Solar System Object Image Search lists 98 warps of the body in g, r, i and z, which are 76 exposures. 54 of them give a map, and the 22 warps of the others hold no usable data there. At the track itself 45 exposures are read; a static source or a gap covers it in the other 9. The archive's cutout
service answered every request with an error, so whole images were read and cut here; [po175-manifest.tsv](blind-s19-ccd3/ps1-stack/po175-manifest.tsv) and [xv50-manifest.tsv](blind-s19-ccd3/ps1-stack/xv50-manifest.tsv) give URL, size
and sha256 of each. [ps1-stack/](blind-s19-ccd3/ps1-stack/) also holds the exposure lists, every cell table and the printed readings before and after opening.
