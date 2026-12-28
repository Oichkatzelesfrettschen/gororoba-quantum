# Results: 2018 PO175 measured in Pan-STARRS1, and its orbit with and without those places

Record: [PREDICTIONS-po175-orbit.md](PREDICTIONS-po175-orbit.md), committed and pushed before any Minor Planet Center observation, Gaia star, catalog row
or new JPL ephemeris was fetched. The images were already opened, so nothing here is blind to the body's presence. Code:
[po175_orbit_data.py](po175_orbit_data.py) (catalogs and ephemeris), [po175_orbit_stack.py](po175_orbit_stack.py) (places and brightness) and
[po175_orbit_fit.py](po175_orbit_fit.py) (orbits). Tables: [blind-s19-ccd3/po175-orbit/](blind-s19-ccd3/po175-orbit/).

The values here are those of a repair made with the first values known, under the record's last addendum. The times were TAI read as UTC, a season
took the time of one exposure, the tie error left out the scatter between exposures and the plate check counted stars of a stacked image more than
once. The first run's tables are in [before-repair/](blind-s19-ccd3/po175-orbit/before-repair/), and
[repair.tsv](blind-s19-ccd3/po175-orbit/repair.tsv) sets the values of seven of them beside the values now.

Pan-STARRS1 gives five places of 2018 PO175, 2010 to 2014, that agree with the orbit of the published ZTF places within that orbit's error (chi-square
8.8 on 10). With them the errors of the eccentricity, inclination and node shrink by factors of 5.1, 4.7 and 3.4, and that of the semimajor axis by
1.31. The factors assume that the Pan-STARRS1 place errors are right and that the ZTF positions are independent. Neither is shown, so the factors are
not upper bounds. The error floor that the first run's control asked for lowers them to 4.5, 3.3, 2.8 and 1.19. ZTF errors shared within a night
raise them to 6.1, 6.3, 3.9 and 1.57 (`derived.tsv`). The offset in declination has two causes: the earlier track left out the diurnal parallax, and
the images' own coordinates are off from Gaia.

## The repair: first and present values

| Quantity | First | Now |
|---|---|---|
| East, north of JPL, 2010 (arcsec) | 1.762, 0.071 | 1.745, 0.065 |
| 2011 | 1.368, -0.077 | 1.351, -0.077 |
| 2012 | 1.294, 0.188 | 1.270, 0.174 |
| 2013 | 0.900, -0.072 | 0.870, -0.077 |
| 2014 | 0.726, -0.091 | 0.694, -0.095 |
| MJD of the five places | 55516.484, 55861.579, 56291.390, 56618.505, 57004.434 | 55521.513, 55863.532, 56289.091, 56617.565, 57005.843 |
| Error factor of the injections | 1.329 | 1.299 |
| Gaia tie error per axis, 2018 PO175 | 0.001 to 0.007 | 0.004 to 0.021 |
| Error ratios a, e, i, node | 1.295, 4.97, 4.69, 3.45 | 1.309, 5.13, 4.67, 3.43 |
| e | 0.1093846 +- 0.0000161 | 0.1093839 +- 0.0000155 |
| ZTF predicts PS1, chi-square on 10 | 8.6 | 8.8 |
| Control about zero, 2010 to 2014, chi-square on 10 | 33.3 | 9.7 |
| Control offset, 2014 east | 0.183 | 0.023 |
| Stars of the stacked images, two bodies | 385, 305 | 170, 103 |

The first values of `places.tsv`, `derived.tsv`, `summary.json`, `plate.tsv`, `photometry.tsv`, `north.tsv` and `north-models.tsv` are in
[before-repair/](blind-s19-ccd3/po175-orbit/before-repair/).

| Repair item | Expected | Measured | Verdict |
|---|---|---|---|
| R-1 (places) | each PO175 offset moves -0.035 to -0.010 east, -0.025 to 0.005 north | east -0.032 to -0.017, north -0.014 to 0.000 | holds |
| R-2 (errors) | growth of 10 percent or less, fall of 0.002 or less | 2012 falls by 0.003 and 0.002, with the lower error factor | **fails** |
| R-3 (orbit) | moves under 0.3 ZTF error; ratios e 4.6 to 5.0, i 4.3 to 4.7, node 3.1 to 3.5, a 1.25 to 1.30 | no element moves by 0.3 (`repair.tsv`); e 5.13, i 4.67, node 3.43, a 1.309 | **fails** (e, a) |
| R-4 (season epoch) | mean of orbit less JPL within 0.01 of its value at the epoch | 2010 -0.022 east, 0.012 north; 2011 0.013 north (`drift.tsv`) | **fails** |
| R-5 (ZTF by night) | ratios rise; major axis 1.8 to 2.3 | 6.08, 6.28, 3.89; 2.04 | holds |
| R-6 (within a night) | residual correlation -0.2 to 0.5 | -0.29 east, -0.30 north (32 pairs, 20 nights) | **fails** |
| R-7 (plate) | image medians move by 0.01 or less | 0.002 or less | holds |
| R-8 (readings) | O-1 to O-11 keep their verdicts | O-9 changes | **fails** |

## Registered readings

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| O-1 (reference) | exact-time track less daily spline 0.21 +- 0.03 north, -0.11 +- 0.03 east | 0.204 and -0.085 over the 54 exposures (`exposures.tsv`) | holds |
| O-2 (errors) | 55 to 80 percent of test misses within the stated error | 67.3 percent of 480 (east 65.4, north 69.2; `summary.json`) | holds |
| O-3 (control) | 2007 XV50 within 0.25 of JPL per axis in the mean | east 0.00, north 0.16; without the weak 2009 season 0.00 and 0.02 | holds |
| O-4 (astrometric zero) | every season's Gaia offset below 0.10 | east -0.25 to -0.15, north 0.15 to 0.21 | **fails** |
| O-5 (brightness) | each band within 0.2 mag of the old values; check stars within 0.05 | r differs by 0.21; i check stars read 0.055 | **fails** |
| O-6 (places) | every season S of 5 or more; mean north offset -0.10 to 0.35 | smallest S 7.34; unweighted mean of the five, -0.002 | holds |
| O-7 (ZTF alone) | chi-square per degree of freedom 0.3 to 2.0; major axis at 2010.0 1.2 to 5 | 84.4 on 86; 1.36 (by 0.20) | holds |
| O-8 (ZTF predicts PS1) | p above 0.01 | chi-square 8.8 on 10, p 0.55 | holds |
| O-9 (joint orbit) | p above 0.01; error of a shrinks by 1.3 or more; no element moves over 2 ZTF errors | p 0.56; factor 1.309; largest move 1.7 (e) | holds; **fails** in the first run (1.295) |
| O-10 (two fitters, which share the residual, the solver and the covariance, so a check of the motion and light-time code) | every element within 1 sigma | largest difference 0.02 sigma | holds |
| O-11 (declination) | parallax 0.21, the rest after the tie below 0.25, residuals pass | parallax 0.17 to 0.24 by apparition, 0.204 over the exposures (`north.tsv`, `derived.tsv`; no band is registered for it); rest, weighted by inverse variance, -0.010 +- 0.030; joint fit passes | holds |

O-9 passes by 0.009. With the first run's error factor the ratio of a is 1.302, and with its control floor 1.19 (`derived.tsv`). The reading does not
carry the claim that Pan-STARRS1 sharpens a by 1.3.

Offsets are in arcsec, east and north.

## Places by season

Each season is one stack of the images matched with the width of their own stars. The offset is from JPL at each exposure's own time, after the Gaia
tie. The time is the mean UTC time of the season's exposures with the stack's weights, and RA and Dec are JPL's place at that time with the offset
added. The error is 1.30 sqrt(2) s / S (s the Gaussian sigma of the season's images) with the tie error in quadrature. The factor is the 0.6827
quantile of the misses of 240 injected bodies in units of sqrt(2) s / S, and 240 others test it. `exposures.tsv` lists 54 exposures of 2018 PO175
that give a map. The 44 counted below hold data at the season's place, and the other 10 have weight zero there. "No tie" is the share of the
season's weight on exposures with fewer than 3 Gaia stars; their offsets take the tie of the others.

| Apparition | MJD (UTC) | Images with data | S | RA (deg) | Dec (deg) | East, north of JPL | Error east, north | No tie |
|---|---|---|---|---|---|---|---|---|
| 2010-11 | 55521.51298 | 11 | 16.79 | 54.33725096 | 38.04512406 | 1.75, 0.07 | 0.047, 0.050 | 0.29 |
| 2011-12 | 55863.53215 | 12 | 14.04 | 56.64799120 | 38.40064733 | 1.35, -0.08 | 0.056, 0.055 | 0.11 |
| 2012-13 | 56289.09069 | 7 | 7.34 | 56.91741073 | 38.36086916 | 1.27, 0.17 | 0.118, 0.119 | 0.00 |
| 2013-14 | 56617.56481 | 8 | 10.22 | 59.57226739 | 38.84086978 | 0.87, -0.08 | 0.081, 0.080 | 0.09 |
| 2014-15 | 57005.84295 | 6 | 9.70 | 60.75963837 | 38.94132824 | 0.69, -0.10 | 0.090, 0.091 | 0.12 |

The east offsets fall from 1.75 to 0.69 toward the years of the published places. The orbit fitted here to the published ZTF places alone sits
near JPL: the Pan-STARRS1 places lie 1.73 to 0.63 arcsec east of it, against its east error of 1.08 to 0.45 (`ztf-predicts-ps1.tsv`). The five
misses are correlated through the orbit. With its full prediction covariance, of which that table holds only the diagonal errors, they pass at
chi-square 8.8 on 10 (`chi2_all`).

The orbit that fits both sets moves against JPL within a season, by up to 0.21 arcsec east and 0.12 north over the exposures with weight
(`drift.tsv`). The mean time cancels a linear motion. The curve that remains is up to 0.022 arcsec (2010 east, 0.47 of that error). A joint fit
with each place less that term moves no element by more than 0.26 of its joint error and reads chi-square 94.1 (`derived.tsv`, exploratory). The
places above keep the registered method and do not take the term.

## The control against its stated errors

2007 XV50 is the one test of the place errors on a real body, and it was not registered as such (`derived.tsv`). Its offsets from JPL over 2010 to 2014
give chi-square 9.7 on 10 about zero, so this run asks for no error floor there. With the weak 2009 season the figure is 29.6 on 12, and the floor
is 0.165 arcsec. The first run read 33 and 53, with 18 of the 33 from the east value of 2014, where the paraboloid stopped at its one-step limit.

That change does not show that the errors are right. The 2014 track moved by about 0.02 arcsec with the time scale, and the measured place moved by
0.16 (`repair.tsv`). An exploratory look shows a flat, irregular top in that stack, where the paraboloid through 3 by 3 values is not stable. The
injected bodies do not show this. The first run's floor of 0.069 arcsec therefore stays as a stated case: it gives error ratios of 4.5, 3.3 and 2.8
for e, i and the node and 1.19 for a.

The control's ties rest on less weight than the target's: the share with no tie is 0.93 in 2009, 0.34 in 2010, 0.95 in 2011 and 0.81 in 2013. In
2013 the two tied exposures differ, and the east error of the tie is 0.161 arcsec (`places.tsv`).

## Brightness

| Band | Magnitude | Noise | Star zero point | Both | Night jackknife | Check stars (median, number) |
|---|---|---|---|---|---|---|
| g | 23.044 | 0.213 | 0.116 | 0.243 | 0.317 | -0.004, 14 |
| r | 21.906 | 0.093 | 0.094 | 0.132 | 0.084 | -0.018, 7 |
| i | 21.625 | 0.105 | 0.048 | 0.115 | 0.094 | 0.055, 13 |
| z | 21.217 | 0.088 | 0.031 | 0.093 | 0.075 | -0.002, 26 |

g - r = 1.14 +- 0.28, r - i = 0.28 +- 0.18, i - z = 0.41 +- 0.15. The noise is the spread of 48 bodies injected at the old magnitudes and read the same
way; their median reads -0.00 to 0.04 faint. The zero point is the scatter of the exposures' star losses. No error is included for the catalog's own
zero point. The night jackknife of g exceeds its noise error.

All four bands read brighter than the values of section 5 of [magnitude-scale.md](blind-s19-ccd3/ps1-stack/falsification/magnitude-scale.md), 23.15,
22.12, 21.82 and 21.39. The matched-filter column of
[star-calibration.tsv](blind-s19-ccd3/ps1-stack/star-calibration.tsv), the same catalog's stars, applied to the corrected stack's magnitudes
([results](po175-ps1-stack-results.md)) gives 23.19, 22.01, 21.71 and 21.27, within 0.15 of these. Section 5 compared the stars with a 3 arcsec aperture instead, but the aperture column of
that table reads within 0.05 of the catalog, so the aperture alone does not explain the gap. Its cause is not established.

## Orbit

Barycentric ecliptic elements at JD 2458828.6, fitter A (`orbit.tsv`). Both fitters take that epoch in UTC, and JPL's column takes the same number in
TDB, 69 s earlier, which moves the mean anomaly by less than the printed digits. Fitter A also steps in UTC as if it were uniform, over 3 s of leap
seconds from 2010 to 2025. ZTF is the 46 published positions of station I41 alone, weighted by their reported rms (0.18 arcsec or more on each axis,
`mpc-observations.tsv`); no season place read here from ZTF enters. PS1 adds the five places above. Errors are not rescaled.

| Element | ZTF | ZTF and PS1 | Change | Error ratio | JPL |
|---|---|---|---|---|---|
| a (au) | 41.39397 +- 0.00279 | 41.39677 +- 0.00213 | +0.00281 | 1.31 | 41.39475 |
| e | 0.109249 +- 0.000080 | 0.109384 +- 0.000016 | +0.000135 | 5.1 | 0.109265 |
| i (deg) | 17.756498 +- 0.000069 | 17.756451 +- 0.000015 | -0.000047 | 4.7 | 17.756545 |
| node (deg) | 325.92160 +- 0.00066 | 325.92208 +- 0.00019 | +0.00048 | 3.4 | 325.92119 |
| argument of perihelion (deg) | 190.344 +- 0.025 | 190.339 +- 0.020 | -0.005 | 1.30 | 190.339 |
| mean anomaly (deg) | 289.336 +- 0.025 | 289.355 +- 0.020 | +0.019 | 1.26 | 289.343 |
| perihelion (au) | 36.8717 +- 0.0032 | 36.8686 +- 0.0016 | -0.0031 | 2.0 | 36.8717 |

| Data | Places | Chi-square, degrees of freedom | p |
|---|---|---|---|
| ZTF | 46 | 84.4, 86 | 0.53 |
| ZTF and PS1 | 51 | 93.2, 96 (ZTF 88.3, PS1 4.8) | 0.56 |

Fitter B (REBOUND) gives the same chi-squares to 0.05 and every element within 0.02 sigma. The two differ in the motion, the planets, the light
time and the code that places the telescopes. They share the residual, the start, scipy's least squares, the covariance, the conversion to
elements, the table of observations and astropy's place of the Earth, so their agreement does not test those; the covariance has no independent check.
Two checks bypass part of the shared code: `a.seasons.elements` returns fitter A's a, e, i and q to six figures, and JPL's elements, fetched
after the fits and no registered test, lie within 0.7 of a ZTF-only error of the ZTF-only fit. JPL's orbit rests on the same ZTF positions. The changes,
ratios and differences are in `derived.tsv`.

**ZTF by night, exploratory.** With each ZTF error times the square root of the number of positions of its night, the ratios are 1.57, 6.1, 6.3 and
3.9 for a, e, i and the node, and the ZTF-only ellipse at 2010.0 is 2.04 by 0.31 arcsec. The residuals of the ZTF-only fit do not show the positive
correlation that this weighting assumes: the pair correlation within a night is -0.29 east and -0.30 north over 32 pairs of 20 nights.

## The offset in declination

North offsets by apparition, arcsec (`north.tsv`). The first column is against the earlier daily-spline track.

| Apparition | Against the daily track | Exact track less daily | Image coordinates (Gaia) | Rest |
|---|---|---|---|---|
| 2010-11 | 0.437 | 0.195 | 0.177 | 0.065 +- 0.050 |
| 2011-12 | 0.296 | 0.212 | 0.161 | -0.077 +- 0.055 |
| 2012-13 | 0.497 | 0.169 | 0.154 | 0.174 +- 0.119 |
| 2013-14 | 0.310 | 0.237 | 0.150 | -0.077 +- 0.080 |
| 2014-15 | 0.331 | 0.221 | 0.205 | -0.095 +- 0.091 |

- **Diurnal parallax.** `po175_ps1_stack.track` splines topocentric places at 0h UT, and the exposures are taken at 05h to 15h UT. The exact-time track
  differs from that spline by the amount the site geometry gives. The second column also holds the 34 or 35 s by which that track's TAI argument is
  late, which is that time at the north and east rates of `places.tsv`. The earlier records keep their bytes; their offsets hold both terms.
- **A plate offset.** The stars move with the body. Stars fitted on the raw pixels of the warps sit -0.16 east, 0.17 north of Gaia in this field and
  -0.19, 0.17 about 2007 XV50; on the stacked images -0.15, 0.16 and -0.18, 0.17. The DR2 catalog places of the same survey sit within 0.002
  (`plate.tsv`, read after the opening). The offset belongs to the coordinates of the images and not to the stack code.
- **A wrong orbit** is not needed: the control shows the same two terms (`places.tsv`, 2007 XV50: the exact track less the daily one, the negative of
  `spline_north`, 0.12 to 0.15; `gaia_north` 0.06 to 0.25), the rest is -0.010 +- 0.030, and the ZTF orbit agrees with JPL in north within its error
  (`north.tsv`).
- **Timing or light time** shifts a body along its motion in proportion to its north rate, -0.07 to -1.11 arcsec an hour across the apparitions. Read on
  the offsets against the daily track, one time error gives chi-square 38 on 4 and one constant 5.5 (`north-models.tsv`). On the rest, the time error is
  -0.02 +- 0.06 hours.

## Limits

- One place an apparition, on one reference orbit. The stack and the injected bodies hold the offset constant within a season; the smear of a
  moving offset is in neither S nor the error factor. The motion of 2007 XV50 against JPL within a season is not measured.
- The tie error per axis is 0.004 to 0.021 arcsec for the five places of 2018 PO175 and up to 0.161 for 2007 XV50 (`places.tsv`). Exposures of one
  season share stars, so an error common to them is in neither of its terms. A change of the image offset over an arcminute, or between the stars and
  a faint red body, is not tested.
- The ZTF-only orbit's 1-sigma major axis at 2010.0 is 1.36 arcsec; the Minor Planet Center covariance read for the earlier record gives 2.49. Weighting the ZTF positions by night gives 2.04
  (exploratory, above), so the weights are one candidate; the cause is not established.
- The exposure list's time is the middle of the exposure in TAI: in the 122 exposures of `exposures.tsv` it is the header's `MJD-OBS` plus half of
  `EXPTIME` (the script stops otherwise), and the [PS1 FAQ](https://outerspace.stsci.edu/display/PANSTARRS/PS1+FAQ+-+Frequently+asked+questions) states
  the header's time in TAI. The orbit uses its UTC.
- The record does not fix the star cuts of the Gaia tie and the kernel width, and nothing retained shows whether they are set before a look at the
  data (the record's addendum lists them). The effect of other cut values is not tested.
- The injected bodies are constant in brightness, and each season's error factor is the same.
- 27 of the 54 exposures have fewer than 3 stars for a width and take the median of their filter.
- The control's 2009 season (3 images, S 4.7) sits 0.83 arcsec north.
- Nothing was sent to the Minor Planet Center.

## Data

[inputs.tsv](blind-s19-ccd3/po175-orbit/inputs.tsv) gives the size and sha256 of each catalog and ephemeris answer; the images are those of
[po175-manifest.tsv](blind-s19-ccd3/ps1-stack/po175-manifest.tsv) and [xv50-manifest.tsv](blind-s19-ccd3/ps1-stack/xv50-manifest.tsv).
[mpc-observations.tsv](blind-s19-ccd3/po175-orbit/mpc-observations.tsv) holds the published positions used. The repair fetched JPL's places at the
UTC times (`po175-exact.json`, `xv50-exact.json`) and at the season epochs (`-epochs.json`) and no other answer; the other six have the first
run's digests.
