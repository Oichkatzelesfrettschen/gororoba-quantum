# Predictions: the CCD 4 body in Pan-STARRS1, 2009 to 2014

Written before any Pan-STARRS1 image of the body's track was fetched. Known: the SSOIS image search of the CADC lists 131 warps in all filters on the track. Code: [blind_s19_ccd4_ps1_stack.py](blind_s19_ccd4_ps1_stack.py), with the image reader and filter of
[po175_ps1_stack.py](po175_ps1_stack.py). The body: [three seasons of ZTF](blind-s19-ccd4/seasons/three-season-fit.txt).

## Test

- **Track.** 200 orbits of the sample that three ZTF seasons allow ([orbits-three-seasons.tsv.gz](blind-s19-ccd4/seasons/orbits-three-seasons.tsv.gz)). Their spread in 2010 is 6.4 by 0.2 arcsec (one standard deviation). The four giant planets move the place by 0.25 arcsec in 2010 after a refit, by an
  exploratory integration, so two-body motion about the barycenter suffices. A further offset of at most 1.5 arcsec at 2010.0, shrinking to zero in 2019, covers that and the plate errors.
- **Statistic.** S over all g, r, i and z exposures, the largest over 200 orbits and 29 offsets.
- **Null.** The same trials moved by a constant vector of a 7 by 7 grid of 10 arcsec, where no orbit then follows another's track within 5 arcsec.
- **Order.** Null cells and injected bodies (one in each null cell at r = 22.2 and at 22.7) are committed with the home cell withheld; the home cell is opened once.
- **Seed.** 43811, value 8 of `docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json`.

## Predictions

| Item | Prediction | What counts against it |
|---|---|---|
| E-1 (power) | at least 90 percent of the injected bodies at r = 22.2 exceed the largest null cell | fewer |
| E-2 (the body) | above every null cell, tail p at or below 0.001, both halves of the exposures at S = 2.5 or more | another reading, E-1 holding |
| E-3 (brightness) | r between 21.9 and 22.7 on the uncalibrated scale | outside |
| E-4 (color) | g - r between 0.2 and 1.2 | outside |

If E-1 holds and E-2 fails, the orbit or the reading of the three ZTF seasons is wrong.
