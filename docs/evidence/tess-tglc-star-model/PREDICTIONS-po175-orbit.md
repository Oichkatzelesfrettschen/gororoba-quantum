# Prediction record: 2018 PO175 measured in Pan-STARRS1, and its orbit with and without those places

Written before this work fetches any Minor Planet Center observation, Gaia star, Pan-STARRS1 catalog row or new JPL ephemeris. The images are
already opened, so nothing here is blind with respect to the body's presence.

## Known before this record

- The stack of 2010 to 2014 reads S = 24 to 26, 1.82 arcsec from the JPL track at 2010.0 ([results](po175-ps1-stack-results.md)).
- Free places by season on the 0.25 arcsec grid, east of the track 1.50, 1.25, 0.75, 0.75, 0.50 and north 0.50, 0.25, 0.50, 0.25, 0.25
  arcsec ([detection.md](blind-s19-ccd3/ps1-stack/falsification/detection.md), section 4).
- Uncalibrated-budget magnitudes g 23.15, r 22.12, i 21.82, z 21.39
  ([magnitude-scale.md](blind-s19-ccd3/ps1-stack/falsification/magnitude-scale.md), section 5).
- The control 2007 XV50 reads an offset of (-0.50, 0.50) arcsec at 2010.0 in the same code.
- Exploratory, from the exposure times alone: `po175_ps1_stack.track` splines topocentric places at 0h UT of each day, while the exposures are
  taken at 05h to 15h UT. The missing diurnal parallax computed from the site geometry is, on average, 0.21 arcsec north and -0.11 arcsec east
  for 2018 PO175 (at 39.6 au), and 0.14 and -0.10 arcsec for 2007 XV50 (at 45.9 au).

The new quantities are the calibrated brightness with a full error budget, places by season below the grid with tested errors, the Gaia
tie of the images, and the orbit.

## Method, fixed now

- **Reference track.** JPL Horizons at F51, asked for each exposure time itself.
- **Seasons.** The five apparitions, split at 1 July of 2011, 2012, 2013 and 2014.
- **Kernel.** A round Gaussian of the median width of the stars of that exposure (3 stars or more; otherwise the median of its filter).
- **Place.** The largest S of the season's stack within 3 arcsec of the reference track, refined by a paraboloid through its neighbors.
- **Stated error** per axis: k sqrt(2) s / S, with s the weighted Gaussian sigma of the season's kernels. The factor k is the 68th
  percentile of |recovered - planted| / (sqrt(2) s / S) on a calibration set of injected bodies and is then fixed.
- **Injections.** One body in each of the 48 null cells for each season, at the magnitudes above, with a Moffat (beta 3) profile of the
  exposure's star width, placed uniformly within 1.5 arcsec of the cell center. Calibration set: seed
  `qrng:docs/evidence/anu_qrng/draw-2026-12-28T174545Z.json#0` (value 5593). Test set: `#1` (value 36581).
- **Astrometric zero.** Gaia DR3 stars with proper motion carried to each exposure, centroided through the same map code. The season offset
  is the mean over exposures with the body's weights. It is subtracted from the body's place and its standard error added in quadrature.
- **Brightness.** Each exposure is scaled by its Pan-STARRS1 DR2 stars of 15.5 to 20.3 mag (`ps1_star_calibration`). The stars are split in
  two halves by `#2` of the draw (value 10745): one half calibrates, the other checks.
- **ZTF input.** The published Minor Planet Center positions of the designation (station I41), not places read here. Weight per axis: the
  reported rms, floored at 0.10 arcsec, and 0.30 arcsec where no rms is reported. Errors are not rescaled by chi-square.
- **PS1 input.** The five season places, Gaia corrected, at their weighted mean times.
- **Fitters.** A: the leapfrog with astropy planet places of `blind_s19_ccd4_astrometry.integrate`. B: REBOUND through `second_fit.system` and
  `second_fit.places`. Elements are barycentric and ecliptic.

## Predictions and what counts against them

| Item | Prediction | Against it |
|---|---|---|
| O-1 (reference) | JPL at exposure times less the daily spline is 0.21 +- 0.03 arcsec north and -0.11 +- 0.03 east on average | either differs by more |
| O-2 (errors) | on the test set, 55 to 80 percent of per-axis misses lie within the stated error | outside that range |
| O-3 (control) | 2007 XV50, by the same code, lies within 0.25 arcsec of JPL on each axis in the mean of its seasons, after the Gaia tie | a larger mean |
| O-4 (astrometric zero) | each season's Gaia offset is below 0.10 arcsec on each axis, so a plate offset does not explain the declination offset | a north offset of 0.15 arcsec or more |
| O-5 (brightness) | g, r, i, z within 0.2 mag of 23.15, 22.12, 21.82, 21.39; the check stars' median error is within 0.05 mag in each filter | either limit passed |
| O-6 (places) | every season reads S of 5 or more; after the Gaia tie the mean north offset from the exact-time track lies in -0.10 to 0.35 arcsec | a season below 5, or the mean outside |
| O-7 (ZTF alone) | chi-square per degree of freedom 0.3 to 2.0; the 1-sigma major axis at 2010.0 is 1.2 to 5 arcsec | either outside |
| O-8 (ZTF predicts PS1) | the five places agree with the ZTF-only orbit within both errors: chi-square on 10, p above 0.01 | p below 0.001 |
| O-9 (joint orbit) | chi-square p above 0.01; the error of a shrinks by 1.3 or more; no element moves by more than 2 of its ZTF-only errors | any of the three fails |
| O-10 (two fitters) | every element of A and B agrees within 1 sigma, in both fits | a difference above 1 sigma |
| O-11 (declination) | diurnal parallax gives 0.21 arcsec of the measured north offset; the rest, after the Gaia tie, is below 0.25 arcsec in the season mean, within the orbit's and the places' errors, and the joint fit leaves north residuals that pass chi-square at p 0.01 | a rest of 0.25 arcsec or more, or residuals that fail |

Tests that separate the causes of the north offset: a plate offset moves the Gaia stars with the body; a wrong orbit changes with the arc,
is absorbed by the joint fit with an acceptable chi-square and is absent in the control; a timing or light-time error shifts the body along
its motion in proportion to its sky rate, so it needs a time error of offset / north rate that changes sign where the north rate does.

## Limits

The season places share one reference orbit and one catalog. The kernel is round. Injected bodies are constant in brightness.

## Addendum, 2026-12-28, after the places and the fits were read

Departures of the code from the record. No prediction above changes.

- A season's place takes the exact-time track of the exposure nearest the weighted mean time, not of that time itself.
- A filter with no exposure of 3 stars or more takes the median width of the other filters (in the control only).
- Fitters A and B differ in motion, planets, light time and telescope places. They share the residual, start, least squares, covariance and
  element conversion, so "two fitters" covers the first four only.
- Added after the opening and tied to no prediction: `plate.tsv`, the JPL elements, the daily-track time-error models, the control's chi-square
  and the joint fit with an error floor.

## Addendum, 2026-12-28, the error quantile and the star cuts

No prediction above changes, and no value is recomputed.

- The factor k is the 0.6827 quantile, the share within one standard deviation of a normal distribution, where the record says 68th percentile.
- The record does not fix these cuts. Nothing retained shows whether they are set before or after a look at the data.
  - Kernel width: Pan-STARRS1 DR2 point sources of 15.5 to 19.5 mag, a measured width between 0.6 and 3.0 arcsec.
  - Gaia tie: g of 15.0 to 19.5, RUWE below 1.4, no other star of the Gaia answer within 5 arcsec, a measured offset below 0.6 arcsec, and 3
    such stars for an exposure to enter a season's tie.
- The cuts of `plate.tsv` are set after the opening, as the table is: g of 15.5 to 18.5, a fitted center within 3 pixels of its start on each
  axis, a fitted sigma of 0.8 to 5 pixels, and a catalog match within 0.6 arcsec.
