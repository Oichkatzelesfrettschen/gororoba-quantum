# Results: 2018 PO175 measured in Pan-STARRS1, and its orbit with and without those places

Record: [PREDICTIONS-po175-orbit.md](PREDICTIONS-po175-orbit.md), committed and pushed before any Minor Planet Center observation, Gaia star, catalog row
or new JPL ephemeris was fetched. The images were already opened, so nothing here is blind to the body's presence. Code:
[po175_orbit_data.py](po175_orbit_data.py) (catalogs and ephemeris), [po175_orbit_stack.py](po175_orbit_stack.py) (places and brightness) and
[po175_orbit_fit.py](po175_orbit_fit.py) (orbits). Tables: [blind-s19-ccd3/po175-orbit/](blind-s19-ccd3/po175-orbit/).

Pan-STARRS1 gives five places of 2018 PO175, 2010 to 2014, that agree with the orbit of the published ZTF places within that orbit's error (chi-square
8.6 on 10). With them the errors of the eccentricity, inclination and node shrink by factors of 5.0, 4.7 and 3.4, and that of the semimajor axis by
1.29. The control's offsets are larger than their stated errors allow, so these factors are upper bounds. The offset in
declination has two causes: the earlier track left out the diurnal parallax, and the images' own coordinates are off from Gaia.

## Registered readings

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| O-1 (reference) | exact-time track less daily spline 0.21 +- 0.03 north, -0.11 +- 0.03 east | 0.199 and -0.106 over the 54 exposures (`exposures.tsv`) | holds |
| O-2 (errors) | 55 to 80 percent of test misses within the stated error | 67.7 percent of 480 (east 65.8, north 69.6; `summary.json`) | holds |
| O-3 (control) | 2007 XV50 within 0.25 of JPL per axis in the mean | east 0.06, north 0.17; without the weak 2009 season 0.04 and 0.04 | holds |
| O-4 (astrometric zero) | every season's Gaia offset below 0.10 | east -0.25 to -0.15, north 0.15 to 0.21 | **fails** |
| O-5 (brightness) | each band within 0.2 mag of the old values; check stars within 0.05 | r differs by 0.21; i check stars read 0.055 | **fails** |
| O-6 (places) | every season S of 5 or more; mean north offset -0.10 to 0.35 | smallest S 7.26; mean 0.004 | holds |
| O-7 (ZTF alone) | chi-square per degree of freedom 0.3 to 2.0; major axis at 2010.0 1.2 to 5 | 84.4 on 86; 1.36 (by 0.20) | holds |
| O-8 (ZTF predicts PS1) | p above 0.01 | chi-square 8.6 on 10, p 0.57 | holds |
| O-9 (joint orbit) | p above 0.01; error of a shrinks by 1.3 or more; no element moves over 2 ZTF errors | p 0.57; factor 1.29; largest move 1.7 (e) | **fails** (the shrink of a) |
| O-10 (two fitters) | every element within 1 sigma | largest difference 0.02 sigma | holds |
| O-11 (declination) | parallax 0.21, the rest after the tie below 0.25, residuals pass | parallax 0.16 to 0.23 by apparition, 0.199 over the exposures (`north.tsv`, `derived.tsv`; no band is registered for it); rest -0.002 +- 0.030; joint fit passes | holds |

Offsets are in arcsec, east and north.

## Places by season

Each season is one stack of the images matched with the width of their own stars. The offset is from JPL at the exposure's own time, after the Gaia
tie. MJD, RA and Dec are those of the exposure nearest the weighted mean time, with the offset added to its JPL place. The error is
1.33 sqrt(2) s / S (s the Gaussian sigma of the season's images). The factor is the 0.6827 quantile of the misses of 240 injected bodies in
units of sqrt(2) s / S, and 240 others test it. `exposures.tsv` lists 54 exposures of 2018 PO175 that give a map. The 44 counted below hold data
at the season's place, and the other 10 have weight zero there.

| Apparition | MJD | Images with data | S | RA (deg) | Dec (deg) | East, north of JPL | Error per axis |
|---|---|---|---|---|---|---|---|
| 2010-11 | 55516.48378 | 11 | 16.76 | 54.46695544 | 38.06849217 | 1.76, 0.07 | 0.048 |
| 2011-12 | 55861.57936 | 12 | 14.04 | 56.69350949 | 38.40229338 | 1.37, -0.08 | 0.057 |
| 2012-13 | 56291.39045 | 7 | 7.26 | 56.87279452 | 38.34211539 | 1.29, 0.19 | 0.121 |
| 2013-14 | 56618.50503 | 8 | 10.25 | 59.54745568 | 38.83716799 | 0.90, -0.07 | 0.081 |
| 2014-15 | 57004.43395 | 6 | 9.72 | 60.79471303 | 38.95036881 | 0.73, -0.09 | 0.091 |

The east offsets fall from 1.76 to 0.73 toward the years of the published places. The orbit fitted here to the published ZTF places alone sits
near JPL: the Pan-STARRS1 places lie 1.74 to 0.66 arcsec east of it, against its east error of 1.08 to 0.44 (`ztf-predicts-ps1.tsv`). The five
misses are correlated through the orbit. With its full prediction covariance, of which that table holds only the diagonal errors, they pass at
chi-square 8.6 on 10 (`chi2_all`).

## The control against its stated errors

2007 XV50 is the one test of the place errors on a real body, and it was not registered as such (`derived.tsv`). Its offsets from JPL over 2010 to 2014
give chi-square 33 on 10 about zero, 18 of it from the east value of 2014, where the paraboloid stops at its one-step limit. With the weak 2009
season the figure is 53 on 12. Either the injected bodies understate the error of a real place or JPL's places of XV50 are off; this work does not
separate them. A floor of 0.069 arcsec in quadrature brings 2010 to 2014 to chi-square 10. With that floor on the five places of 2018 PO175 the joint
fit reads a = 41.39620 au and e = 0.109378, and the error ratios are 4.5, 3.3 and 2.8 for e, i and the node and 1.19 for a.

## Brightness

| Band | Magnitude | Noise | Star zero point | Both | Night jackknife | Check stars (median, number) |
|---|---|---|---|---|---|---|
| g | 23.05 | 0.21 | 0.12 | 0.24 | 0.33 | -0.004, 14 |
| r | 21.91 | 0.09 | 0.09 | 0.13 | 0.08 | -0.018, 7 |
| i | 21.63 | 0.10 | 0.05 | 0.11 | 0.09 | 0.055, 13 |
| z | 21.22 | 0.09 | 0.03 | 0.09 | 0.08 | -0.002, 26 |

g - r = 1.14 +- 0.27, r - i = 0.28 +- 0.18, i - z = 0.41 +- 0.15. The noise is the spread of 48 bodies injected at the old magnitudes and read the same
way; their median reads 0.00 to 0.03 faint. The zero point is the scatter of the exposures' star losses. No error is included for the catalog's own
zero point. The night jackknife of g exceeds its noise error.

All four bands read brighter than the values of section 5 of [magnitude-scale.md](blind-s19-ccd3/ps1-stack/falsification/magnitude-scale.md), 23.15,
22.12, 21.82 and 21.39. The matched-filter column of
[star-calibration.tsv](blind-s19-ccd3/ps1-stack/star-calibration.tsv), the same catalog's stars, applied to the corrected stack's magnitudes
([results](po175-ps1-stack-results.md)) gives 23.19, 22.01, 21.71 and 21.27, within 0.14 of these. Section 5 compared the stars with a 3 arcsec aperture instead, but the aperture column of
that table reads within 0.05 of the catalog, so the aperture alone does not explain the gap. Its cause is not established.

## Orbit

Barycentric ecliptic elements at JD 2458828.6, fitter A (`orbit.tsv`). ZTF is the 46 published positions of station I41 alone, weighted by their
reported rms (0.18 arcsec or more on each axis, `mpc-observations.tsv`); no season place read here from ZTF enters. PS1 adds the five places
above. Errors are not rescaled.

| Element | ZTF | ZTF and PS1 | Change | Error ratio | JPL |
|---|---|---|---|---|---|
| a (au) | 41.39397 +- 0.00279 | 41.39683 +- 0.00216 | +0.00287 | 1.29 | 41.39475 |
| e | 0.109249 +- 0.000080 | 0.109385 +- 0.000016 | +0.000135 | 5.0 | 0.109265 |
| i (deg) | 17.756498 +- 0.000069 | 17.756452 +- 0.000015 | -0.000046 | 4.7 | 17.756545 |
| node (deg) | 325.92160 +- 0.00066 | 325.92206 +- 0.00019 | +0.00046 | 3.4 | 325.92119 |
| argument of perihelion (deg) | 190.344 +- 0.025 | 190.339 +- 0.020 | -0.005 | 1.29 | 190.339 |
| mean anomaly (deg) | 289.336 +- 0.025 | 289.355 +- 0.020 | +0.019 | 1.25 | 289.343 |
| perihelion (au) | 36.8717 +- 0.0032 | 36.8687 +- 0.0016 | -0.0030 | 2.0 | 36.8717 |

| Data | Places | Chi-square, degrees of freedom | p |
|---|---|---|---|
| ZTF | 46 | 84.4, 86 | 0.53 |
| ZTF and PS1 | 51 | 93.1, 96 (ZTF 88.3, PS1 4.8) | 0.57 |

Fitter B (REBOUND) gives the same chi-squares to 0.05 and every element within 0.02 sigma. The two differ in the motion, the planets, the light
time and the code that places the telescopes. They share the residual, the start, scipy's least squares, the covariance, the conversion to
elements, the table of observations and astropy's place of the Earth, so their agreement does not test those; the covariance has no independent check.
Two checks bypass part of the shared code: `a.seasons.elements` returns fitter A's a, e, i and q to six figures, and JPL's elements, fetched
after the fits and no registered test, lie within 0.7 of a ZTF-only error of the ZTF-only fit. JPL's orbit rests on the same ZTF positions. The changes,
ratios and differences are in `derived.tsv`.

## The offset in declination

North offsets by apparition, arcsec (`north.tsv`). The first column is against the earlier daily-spline track.

| Apparition | Against the daily track | Diurnal parallax | Image coordinates (Gaia) | Rest |
|---|---|---|---|---|
| 2010-11 | 0.439 | 0.191 | 0.177 | 0.071 +- 0.048 |
| 2011-12 | 0.295 | 0.211 | 0.161 | -0.077 +- 0.057 |
| 2012-13 | 0.500 | 0.158 | 0.154 | 0.188 +- 0.121 |
| 2013-14 | 0.310 | 0.232 | 0.150 | -0.072 +- 0.081 |
| 2014-15 | 0.326 | 0.212 | 0.205 | -0.091 +- 0.091 |

- **Diurnal parallax.** `po175_ps1_stack.track` splines topocentric places at 0h UT, and the exposures are taken at 05h to 15h UT. The exact-time track
  differs from that spline by the amount the site geometry gives. The earlier records keep their bytes; their offsets hold this term.
- **A plate offset.** The stars move with the body. Stars fitted on the raw pixels of the warps and of the stacked images sit -0.16 east, 0.17 north of
  Gaia in this field, and -0.19, 0.17 about 2007 XV50, while the DR2 catalog places of the same survey sit within 0.002 (`plate.tsv`, read after the
  opening). The offset belongs to the coordinates of the images and not to the stack code.
- **A wrong orbit** is not needed: the control shows the same two terms (`places.tsv`, 2007 XV50: diurnal parallax, the negative of
  `spline_north`, 0.12 to 0.15; `gaia_north` 0.06 to 0.25), the rest is -0.002 +- 0.030, and the ZTF orbit agrees with JPL in north within its error
  (`north.tsv`).
- **Timing or light time** shifts a body along its motion in proportion to its north rate, -0.07 to -1.11 arcsec an hour across the apparitions. Read on
  the offsets against the daily track, one time error gives chi-square 38 on 4 and one constant 5.7 (`north-models.tsv`). On the rest, the time error is
  -0.03 +- 0.06 hours.

## Limits

- One place an apparition, on one reference orbit; the body moves against it by less than the error within a season (not tested).
- The Gaia tie's formal error per axis is 0.001 to 0.007 arcsec for the five places of 2018 PO175 and 0.002 to 0.020 for 2007 XV50
  (`places.tsv`). A change of the image offset over an arcminute, or between the stars and a faint red body, is not tested, and no floor for it is
  in the place errors.
- The ZTF-only orbit's 1-sigma major axis at 2010.0 is 1.36 arcsec; the Minor Planet Center covariance read for the earlier record gives 2.49. The cause of the difference is not tested; the weights are one candidate.
- The image times are taken as UTC. Whether they are TAI is not established here; the difference moves a place by up to 0.03 arcsec along the track.
- The record does not fix the star cuts of the Gaia tie and the kernel width, and nothing retained shows whether they are set before a look at the
  data (the record's addendum lists them). The effect of other cut values is not tested.
- The injected bodies are constant in brightness, and each season's error factor is the same.
- 27 of the 54 exposures have fewer than 3 stars for a width and take the median of their filter.
- The control's 2009 season (3 images, S 4.7) sits 0.83 arcsec north.
- Nothing was sent to the Minor Planet Center.

## Data

[inputs.tsv](blind-s19-ccd3/po175-orbit/inputs.tsv) gives the size and sha256 of each catalog and ephemeris answer; the images are those of
[po175-manifest.tsv](blind-s19-ccd3/ps1-stack/po175-manifest.tsv) and [xv50-manifest.tsv](blind-s19-ccd3/ps1-stack/xv50-manifest.tsv).
[mpc-observations.tsv](blind-s19-ccd3/po175-orbit/mpc-observations.tsv) holds the published positions used.
