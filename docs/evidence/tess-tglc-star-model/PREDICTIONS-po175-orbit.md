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

## Addendum, 2026-12-28, a repair of the times, the season epoch, the tie error and the plate counts

This is a repair with the answer known. The places, the orbits and their tables are read, and a later reading of them reports the defects below and
their rough effects: the image times are TAI, moving them moves e by about -0.07 of its ZTF-only error, adding the scatter between exposures to
the tie gives error ratios near 4.9, 4.2 and 3.2 for e, i and the node, and weighting the ZTF positions by night raises those ratios. It is written
before any new JPL ephemeris is fetched and before any value is recomputed. No item O-1 to O-11 changes.

Known before this addendum (exploratory looks at opened data):

- The [PS1 FAQ](https://outerspace.stsci.edu/display/PANSTARRS/PS1+FAQ+-+Frequently+asked+questions), "PS1 Timing": the times of the warp headers and
  of the catalog are TAI, the header's `MJD-OBS` is the start of the exposure, and the catalog's detection time is the middle.
- In all 216 warp cutouts of the two bodies, the exposure list's `mjd` is the header's `MJD-OBS` plus half of `EXPTIME`, to 0.004 s. So it is the
  middle of the exposure in TAI. `MJD-OBS` less the time in the image name is near 34 s before 2012-07-01 and near 35 s after it.

The rules, fixed now:

- **Time.** UTC is astropy's conversion of the list's `mjd` from TAI, at the middle of the exposure. JPL is asked at that UTC time, its answer must
  name its times UT, and every time that a fitter reads is UTC. The script stops when a header does not give the list's time to 0.01 s.
- **Season epoch.** The mean UTC time of the season's exposures, weighted as the stack weights them (q squared times the weight at the peak). JPL is
  asked at that time, and the season's offset is added to that place. No nearest exposure is used.
- **Tie error.** Over the exposures with 3 stars or more, with weights w, offsets m, errors e and tie t = sum(w m) / W: the formal error is
  sqrt(sum(w^2 e^2)) / W and the error from the scatter is sqrt(n / (n - 1) sum(w^2 (m - t)^2)) / W. The season uses the larger. With one such
  exposure it uses the formal one. The share of the season's weight with no tie is stated, and the star count takes only the exposures of the tie.
- **Plate check.** Each star of each image file of the archive enters once.
- **Sensitivity, exploratory.** The orbit fits are repeated with each ZTF error multiplied by the square root of the number of ZTF positions of its
  night, and the correlation of the ZTF-only residuals within a night is read.

| Item | Expected | Against it |
|---|---|---|
| R-1 (places) | each PO175 offset after the tie moves by -0.035 to -0.010 arcsec east and -0.025 to 0.005 north | a season outside |
| R-2 (errors) | each PO175 season error per axis grows by 10 percent or less, or falls by 0.002 arcsec or less | a season outside |
| R-3 (orbit) | no element of the joint fit moves by 0.3 of its ZTF-only error; ratios e 4.6 to 5.0, i 4.3 to 4.7, node 3.1 to 3.5, a 1.25 to 1.30 | any outside |
| R-4 (season epoch) | the weighted mean of (joint orbit less JPL) over a PO175 season's exposures differs from its value at the epoch by 0.01 arcsec or less per axis | a season above |
| R-5 (ZTF by night) | the ratios of e, i and the node rise, and the ZTF-only major axis at 2010.0 grows to 1.8 to 2.3 arcsec | a ratio that falls, or an axis outside |
| R-6 (within a night) | the pair correlation of the ZTF-only residuals within a night lies between -0.2 and 0.5 on each axis | outside |
| R-7 (plate) | each image median of `plate.tsv` moves by 0.01 arcsec or less | a larger move |
| R-8 (readings) | O-1 to O-11 keep their verdicts; O-9 still fails on the ratio of a | a verdict that changes |

A departure is reported as it is, and no rule changes after the values are read.
