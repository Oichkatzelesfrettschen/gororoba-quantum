# Prediction record: 2018 PO175 in Pan-STARRS1 images of 2010 to 2015

Written before any Pan-STARRS1 pixel is fetched. The exposure list of the Solar System Object Image Search, the JPL track and the Minor Planet Center covariance were read for the design.

The blind peak of TESS sector 19 at CCD 3 raw (1433, 1998) is 2018 PO175 ([results](blind-s19-ccd3-ztf-stack-results.md)). Every published observation of that body is from ZTF, and the image
stack that identified the peak reads ZTF as well. Pan-STARRS1 is another telescope at another site, and its images predate the first observation used by the orbit by three to eight years. The test asks
whether a body stands where the orbit places it.

## Inputs

- **Track.** JPL Horizons at Pan-STARRS1 (code F51), daily, interpolated to each exposure.
- **Its error.** The Minor Planet Center covariance (46 observations, 2018 to 2025) gives a 1-sigma major axis of 2.49 arcsec at 2010.0, 2.10 at 2011.1, 1.74 at 2012.0, 1.40 at 2013.0, 1.11 at 2014.0
  and 0.86 at 2015.1.
- **Images.** The single-exposure warps in g, r, i and z that the image search lists for the body: 25, 23, 30 and 20 warps. Neighboring sky cells overlap, so some warps
  hold the same exposure, and each exposure counts once; the distinct exposures are 18 in g, 22 in i, 17 in r, 19 in z. The 34 warps in y are left out as too shallow.
- **Family.** One offset vector at 2010.0 within 7.5 arcsec, scaled with the error above to each date.

## Score

Each cutout is 120 arcsec wide and centered on the track. A pixel is masked where the stacked image of the same filter shows a source, and where it lies beyond 5 of the local noise. The rest is matched with a
round Gaussian of the survey's median seeing (g 1.31, r 1.19, i 1.11, z 1.07 arcsec FWHM, Chambers et al. 2016, arXiv 1612.05560). Exposures combine with the weights that are best for the colors g - r = 0.65, r - i = 0.25 and
i - z = 0.10. S is the sum over its own standard deviation.

- **Null:** the same family centered in 48 other cells, on a square lattice of 16 arcsec that moves with the track.
- **Control:** (470443) 2007 XV50 (V 21.4), by the same code, read before the target.
- **Injections:** 48 bodies at each of r = 21.9, 22.4 and 22.9, one in each null cell, with offsets from index 1 of [draw-2026-12-26T190001Z.json](../anu_qrng/draw-2026-12-26T190001Z.json). A body
  counts as recovered when the largest S of its cell exceeds the largest null cell.
- The target's home cell is withheld until the control, the null and the injections are committed.

## Predictions

- **P-1 (control):** 2007 XV50 exceeds its largest null cell. Its failure voids the target's reading until the cause is found.
- **P-2 (power):** at least 43 of 48 recovered at r = 21.9.
- **P-3 (the body):** the home cell of 2018 PO175 exceeds the largest null cell, with S of at least 10.
- **P-4 (color):** its g - r lies between 0.5 and 0.9.
- **Against the identity:** with P-1 and P-2 holding, a home cell at or below the largest null cell. No body as bright as r = 21.9 then follows the published orbit, and the reading "2018 PO175" is withdrawn.

## Limits

The offsets follow one shape in time; an orbit error of another shape is not searched. The PSF is a model, which costs signal and creates none. A detection confirms the body and its orbit; its link to the TESS peak
stays the position match of 2019.
