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
