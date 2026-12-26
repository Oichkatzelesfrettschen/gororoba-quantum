# Prediction record: the CCD 3 core 5,7 peak in ground-based ZTF images

Written before any ZTF pixel is fetched. The image metadata, the JPL ephemerides and the retained sector 19 tables were read for the design.

The peak of TESS sector 19 at raw (1433, 1998) is neither confirmed nor excluded. The cross-sector test has no power at its brightness
([blind-s19-ccd3-cross-sector-results.md](blind-s19-ccd3-cross-sector-results.md): 0 of 16 injected bodies at 0.68 e/s recovered at p 0.01). Public
images of the Zwicky Transient Facility from the same weeks are deeper for a slow body once stacked along its motion, and near the sector the motion
is known.

## What sector 19 fixes

- **The track.** T0 is BTJD 1828.6. The peak's sky track is [track.tsv](blind-s19-ccd3/vetting/track.tsv).
- **Its error.** Of the grid7 injections recovered under V4 and V4k3 at a score of 9 or less, the recovered track stays within 20.3 arcsec of the
  injected one over the sector in 95 percent (28 bodies, largest 22.2). Those bodies sit on grid nodes; a node lies up to 7.4 arcsec from an
  arbitrary track at the ends. The search radius is 24 arcsec.
- **The transfer.** 2007 XV50, found by the same search at score 8.35, has a peak track within 10.6 arcsec of its JPL track seen from TESS.
- **Not the distance.** Refitted at another distance, the orbit follows the track to 0.6 arcsec at 36.3 au, 1.3 at 39 au and 8.4 at 55 au. It is
  unbound below 36 au and nearly circular at 39 to 40 au. The statement that the peak moves at 0.97 of the escape speed holds for the trial distance of
  36.3 au alone, so it is no argument against a body.

## Family

Bound two-body orbits from 36 au to 60 au whose refit follows the track to 10.5 arcsec, with every bound radial velocity; about each refit, an offset
at T0 within 24 arcsec and a rate offset of up to 24 arcsec in 12.5 days on each axis. Positions are computed for Palomar, with the Sun's pull as a constant
acceleration over the window.

## Images and score

- **Images.** ZTF difference images (science minus reference) in g and r, exposures within 50 days of T0, `infobits` below 33554432 (the archive's
  usability cut), whose quadrant holds the orbit at 39 au and T0's best position. The metadata count for the orbit at 36.3 au is 98 on 43 nights.
- **Score.** Each image is matched with its own difference PSF and divided by the local noise in blocks of 32 pixels; a pixel beyond 4 of that noise on
  either side is set to zero. Images combine with the weights that are best for one magnitude, with g - r = 0.65. S is the sum over its own standard
  deviation, so it has unit variance on empty sky.
- **Search value.** The largest S over the family, for one cell of positions (a disc of 24 arcsec).

## Null

- **Offset null:** the same search in other cells of the same images, moved by at least 72 arcsec, on a square lattice of 72 arcsec out to 5 arcmin.
- **Reversed null:** the same with the curvature of each orbit (Earth's motion, distance and radial velocity) taken with the opposite sign, which no body on
  the family follows; the target cell counts there.
- The offset null is reported against the offset as a diagnostic, since the null of sectors 59 and 73 rises with it.

## Order of work

1. The positive control: the field of 2007 XV50, with the family built from its TESS peak by the same code.
2. On the target's images: both nulls and the injections, with the target cell of the forward search withheld.
3. Amendments, if any, committed with their reason.
4. The target cell, once.

## Injections

64 bodies at each of r = 21.0, 21.4, 21.8 and 22.2, with random orbits of the family, in null cells of the target's images, added to the difference images
with each image's own PSF and zero point before the matched filter. A body counts as recovered when the largest S within 3 arcsec of its path exceeds the largest offset-null cell.
The seed is index 0 of [draw-2026-12-25T234530Z.json](../anu_qrng/draw-2026-12-25T234530Z.json).

The peak's 0.60 to 0.75 e/s are V 21.8 to 21.56 on the record's scale (0.95 e/s at V 21.3), and r 21.55 to 21.3 with V - r = 0.25. The colors are
assumed: a redder body is brighter in r at the same TESS flux.

## Predictions

- **Z-1 (power):** at least 58 of 64 recovered at r = 21.4 and at least 32 of 64 at r = 21.8. Against it: fewer, which leaves the test a bound at the magnitude it reaches.
- **Z-2 (the peak):** the target cell stays at or below the largest offset-null cell. This is the noise prediction: one peak per CCD at this score
  is expected 0.03 times by the fitted tail, and several CCDs and backgrounds were searched.
- **Z-3 (control):** 2007 XV50 (V 21.37) exceeds the largest null cell of its field, within 3 arcsec of its JPL position at T0.
- **Discovery standard, against Z-2:** the target cell exceeds every cell of both nulls, its p from an exponential tail fitted to the null cells is at or below
  0.001, the halves before and after T0 each reach S of 2.5 on the best orbit, and the stacked stamp is a point source in width (within 25 percent of the stacked
  PSF). The position then goes to the minor-planet services for a known body before any claim.
- **Between them:** above every offset cell and short of the standard, reported as a follow-up target.
- **Bound:** with Z-2 holding, the faintest magnitude at which at least 58 of 64 injections are recovered. If that is r = 21.55 or fainter, a body of the
  peak's estimated brightness on the family is excluded at that completeness; the peak then closes as not a body of the family.
- **Void:** Z-3 failing voids the target's reading until its cause is found.

## Amendments before any search score

2026-12-26, after the images arrived and the control's filter maps were built and their noise read, and before any search over the family ran:

- An image counts when it covers any part of the searched area. The first rule asked for weight at the center, and rounding decided ten images that
  cover the area beside it.
- A noise block needs half of its pixels valid. A mostly empty block at an image's edge gave one image 21 times the median weight.
- On the control's images S scatters by 1.14 where independent pixel noise gives 1.00. The null cells carry the same scatter, so the thresholds stand as written.

## Limits

The difference images subtract a reference built from earlier images; a body that moves 75 arcsec a day leaves no trace in it. The field lies 4.7 degrees
from the galactic plane, so subtraction residuals of stars are expected; the injections measure their cost. Orbits beyond 60 au and
unbound ones are not searched. A variable body can be fainter in ZTF than in TESS.
