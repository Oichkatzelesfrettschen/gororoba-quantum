# Predictions for the radio-line record

Written before `gororoba_quantum/spectra/radio.py` exists, before any planted draw and before any search for an
observed spectrum. A changed prediction is an addendum below, never an edit.

## Estimators

- Noise: a degree-1 baseline and the channel noise come from the channels outside the velocity window that the caller
  gives. At least 64 such channels are required, else the line is refused.
- Correlation: the autocorrelation of the line-free residuals at lags 1 to 8 forms the channel correlation matrix R.
  Each estimator is linear in the channels, or linearized, with weights w; its variance is sigma^2 w'Rw, never below
  sigma^2 w'w. The forced arm sets R to the identity (noise factor 1).
- Integrated flux: sum of baseline-subtracted flux times the channel width over the window, with the baseline error.
- Centroid: flux-weighted mean velocity over the window.
- Midpoint and width of the 50 percent crossings: a straight line fitted to each outer flank between 15 and 85 percent
  of the peak, crossed at 50 percent of the peak.

## Items 1 and 2

Planted setup: HI rest frequency, 5 km/s channels, 512 channels, unit channel noise, peak of 10 noise units, a line
window wholly containing the line. Profiles: a Gaussian and a double-horned profile, both symmetric. Correlated noise is
a 4-channel boxcar of white noise scaled to unit variance, whose true noise factor is 2. N = 500 draws for each profile
and arm (binomial scatter about 2 points). Seed: value 1 of the draw
`docs/evidence/anu_qrng/draw-2026-12-28T174219Z.json`; development looks use value 0 and are exploratory; tests use
value 2. Coverage is the share of draws with |measured - truth| at most one stated error.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| 1a | Correlated noise, factor estimated: coverage of flux, centroid and midpoint, for both profiles, each in [0.55, 0.80] | any of the six outside |
| 1b (control) | Same draws, factor forced to 1: coverage of flux and centroid, both profiles, each below 0.55 (expected near 0.38 = erf(1/(2 sqrt 2))) | any of the four at 0.55 or above |
| 1c (control) | White noise, factor estimated: median flux noise factor in [0.9, 1.15] and coverage of flux and centroid in [0.55, 0.80] | outside either |
| 2a | The same frequencies read as optical and as radio velocity differ by v_opt v_rad / c, about 82 km/s at v_opt = 5000 km/s, more than 3 stated midpoint errors; a test against that closed form catches the swap | difference below 3 errors, or off the closed form by 0.1 km/s |
| 2b | A spectrum declared LSRK and converted to barycentric moves by the LSRK solar motion projected on the line of sight, about 20 km/s at RA 271, Dec +30, more than 3 stated midpoint errors; a test against that projection catches the swap | difference below 3 errors, or off the projection by 0.2 km/s |

## Item 3, rule fixed before the search

One public HI 21 cm single-dish spectrum of a galaxy with a catalogued velocity, downloadable without login, whose
source states velocity convention and frame. The galaxy is chosen from the catalog and file listings, before any look at
its spectrum, preferring one with a velocity from a second telescope. An addendum names the file, the catalog value, its
convention, its frame and the numeric tolerance, and is pushed before the spectrum is downloaded. The compared
estimator is the one that matches the catalog's definition. The allowed difference is
2 sqrt(sigma_measured^2 + sigma_catalog^2), after both values are in one convention and frame.

## Addendum: the galaxy, before its spectrum is downloaded

Catalogs read so far: the Northern HIPASS Catalog (VizieR VIII/89 from the CfA mirror, Wong et al. 2006; sha256
`e0ef72a46e5cc1cf2ba92d33c927363e28354ac013702e4f90cbcfa4eb4b6802`) and the ALFALFA alpha.100 table
(`a100.code12.table2.190808.csv`; sha256 `a029d2786d0c41098777f1c2a17d2a4c993d1654a5144618b7998a537d6bdcd6`). No
spectrum has been downloaded or plotted.

Selection from the two catalogs alone: northern HIPASS sources with quality 1, not confused, not extended, one
unambiguous 50 percent velocity above 1000 km/s and exactly one high-quality ALFALFA source within 3 arcmin (297
sources); the one with the highest HIPASS peak flux. It is HIPASS J0249+02 (ALFALFA AGC 2302, catalog name 389-024).

- Spectrum: the HIPASS spectrum server of the Australia Telescope National Facility,
  `https://www.parkes.atnf.csiro.au/cgi-bin/multi/release/`, at RA 02 49 06.4, Dec +02 08 27, frequency axis, no
  Hanning smoothing. The nearest pixel of its 8 arcmin grid is served. Its help page states: barycentric frame,
  optical (cz) velocity, 13.2 km/s channels, resolution 18 km/s; users acknowledge the facility and cite Barnes et al.
  2001 (MNRAS 322, 486).
- Channels used: optical velocity 300 to 4000 km/s, which leaves out Galactic HI. Line window: the Northern HIPASS
  profile limits, 1047.8 to 1167.3 km/s. Record: optical convention, barycentric frame.
- Northern HIPASS velocity (midpoint of the 50 percent width, optical cz, barycentric): 1104.7 km/s. The catalog states
  no error per source, so sigma_catalog is half a channel, 6.6 km/s. It comes from the same survey data as the spectrum,
  so agreement checks the code and is no independent measurement.
- ALFALFA velocity (Arecibo, profile midpoint, optical cz, heliocentric): 1104 km/s, sigma_catalog 1 km/s (half of its
  width error, 2 km/s). This is an independent measurement by a second telescope. Heliocentric and barycentric differ by
  about 0.01 km/s, which is neglected.
- Prediction 3: the measured 50 percent midpoint lies within 2 sqrt(sigma_measured^2 + 6.6^2) of 1104.7 km/s and within
  2 sqrt(sigma_measured^2 + 1^2) of 1104 km/s. A refusal, or either difference beyond its bound, counts against it.
- Flux and width are reported beside the catalog values and carry no prediction, since the served pixel is off the
  source.

## Addendum: repair of the planted velocity, after the first record

Known at this point: the first record is read, and an outside review of the branch states a cause in `planted.py`. The
script evaluates the flux of the convention swap on velocities that are uniform in the optical convention and then
replaces the frequencies by a uniform axis, which moves the planted peak by about -5 km/s. The repair evaluates the
flux at the velocities of the uniform frequencies. Items 2a and 2b, their bounds, the seed (value 1) and both readings
of 2a stand. The rerun is a repair with the answer partly known, not a new test.

The error of a masked channel at a window edge takes the same weights as its value. With no prediction, `planted.json`
adds correlated noise from a 12-channel boxcar, whose correlation reaches past the 8 lags the estimator reads.
