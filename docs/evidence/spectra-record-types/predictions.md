# Predictions for the counts and reflectance records

Written before `gororoba_quantum/spectra/counts.py` and `reflectance.py` exist, before any planted draw and before any
search for a public file. A changed prediction is an addendum below, never an edit.

## Seeds and shared rules

The seeds come from `docs/evidence/anu_qrng/draw-2026-12-28T183353Z.json`: value 0 for development looks, which are exploratory; value 1 for
the retained record; value 2 for the tests. The record draws 500 trials for each arm (binomial scatter about 2 points);
tests draw 200. Coverage is the share of all trials with |measured - truth| at most one stated error; a refused fit
counts as not covered.

## Counts

Estimators: the source model in a channel is exposure times the integral over the channel of a linear continuum plus a
Gaussian line of a width the caller states and holds fixed. Free parameters are the line energy, the line flux
(counts/s) and the two continuum coefficients. The statistic is the W statistic: the background rate of each channel is
profiled out of the two Poisson likelihoods. With no background it is the Cash statistic. Errors come from the Hessian
of the statistic (covariance twice its inverse). No response matrix is applied, so energies are channel energies and
flux is counts per second in channel space.

Planted setup: 60 channels of 0.05 keV from 5 to 8 keV, exposure 10000 s, continuum 8e-3 counts/s/keV (4 counts per
channel), line at 6.4 keV with sigma 0.15 keV and flux 6e-3 counts/s (60 counts). Background scale 0.2 (source over
background, exposure times area). The expected background in the source region is 2 counts per channel plus a Gaussian
bump of 60 counts at 6.4 keV with the line's sigma, so the background region expects five times as much.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| C1 | Coverage of line energy and of line flux each in [0.55, 0.80] | either outside |
| C2 (planted defect: scale declared 0.4) | flux coverage below 0.55 and mean flux bias below -3e-3 counts/s (half the line) | coverage at least 0.55, or bias above -3e-3 |
| C3 (planted defect: Gaussian chi-square, variance max(counts + scale^2 background counts, 1), on background-subtracted counts, same draws) | mean continuum level at 6.4 keV biased low by more than 10 percent, while the W fit's is within 5 percent | Gaussian bias within 10 percent, or W bias beyond 5 percent |

## Reflectance

Estimators: the record holds object flux over solar-analog flux, scaled to 1 at a stated wavelength. Slope: a weighted
straight line `a + b (wavelength - normalization wavelength)` over stated ranges; the slope is `1e5 b / a`, percent per
1000 Angstrom of the fitted value at the normalization wavelength. Band: a straight continuum times
`1 - depth exp(-(wavelength - center)^2 / (2 width^2))`, all five parameters fitted by weighted least squares.

Planted setup: 4400 to 9200 Angstrom in 50 Angstrom steps (97 points), normalization at 5500 Angstrom, slope 15 percent
per 1000 Angstrom, one Gaussian band with depth 0.05, center 7000 Angstrom and sigma 500 Angstrom, Gaussian noise of
0.01 per point. Slope ranges: 4400 to 5500 and 8500 to 9200 Angstrom. The solar-like shape is a Planck curve at
5772 K, which is a stand-in and no solar spectrum.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| R1 | Coverage of slope, band depth and band center each in [0.55, 0.80] | any outside |
| R2 (planted defect: normalization declared at 7000 Angstrom) | slope coverage below 0.10, mean slope below 13 percent per 1000 Angstrom | either fails |
| R3 (planted defect: solar division skipped) | slope coverage 0 and mean slope below the truth by more than 10 percent per 1000 Angstrom | either fails |

## Public files

One public X-ray counts file and one public reflectance file are optional. A source and a numeric expectation are named
in an addendum, pushed before any download; a file not read is listed as not run.
