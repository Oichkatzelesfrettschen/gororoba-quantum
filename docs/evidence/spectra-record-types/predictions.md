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

## Addendum: the public reflectance file, before its download

Source: the second phase of the Small Main-belt Asteroid Spectroscopic Survey (SMASS II, Bus and Binzel), NASA
Planetary Data System data set `urn:nasa:pds:gbo.ast.smass2.spectra`, DOI 10.26033/fj1d-vb37, listed by the US data
catalog as US government public domain. Its spectra are divided by solar-analog stars and scaled to 1 at 5500
Angstrom. The object is chosen from memory of the literature before any file is listed or read: (19) Fortuna, which is
reported to carry the 7000 Angstrom band of hydrated silicates. Slope ranges are 4400 to 5500 and 8500 to 9200
Angstrom; the band window is 5500 to 9000 Angstrom with a starting center of 7000.

Prediction P1: the band is found with center 6700 to 7400 Angstrom and depth 0.01 to 0.08, and the slope lies between
-3 and +3 percent per 1000 Angstrom. A refusal or a value outside a range counts against it. The ranges are wide; this
checks the reader and the measurement on one real spectrum and is no independent measurement of the asteroid.

## Addendum: what the license statement rests on, after the download

The statement above that the US data catalog lists the data set as US government public domain comes from a web search
summary. The catalog entry itself does not load here, and the archive's resource page and bundle description state no
license. The bundle description confirms the division by solar analogs and the scaling to 1 at 0.55 micron. The file
stays outside the repository; only its sha256 and derived numbers are retained.

No public X-ray counts file is read (not run): three web searches find no file that carries counts with channel energies
under stated terms.

## Addendum: stated errors against the scatter of the estimates, before the ratios are computed

The coverage band 0.55 to 0.80 admits a stated error from about 0.77 to 1.28 times the true scatter. A second check
compares them directly: the median stated error over the standard deviation of the measured values, both over the fits
that do not refuse, for line energy, line flux (correct background scale), slope, band depth and band center. The draws
of seed values 1 and 2 are already open and their coverage known; no ratio is computed before this addendum.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| E1 | each of the five ratios in [0.85, 1.15], in the record (500 trials) and in the tests (200 trials) | any outside |
| E2 (planted defect: every stated error times 1.25, or times 0.8) | each of the five ratios leaves [0.85, 1.15] | any stays inside |

The standard deviation of 200 values scatters by about 5 percent, so the range is about three such steps each side.

## Addendum: repairs after an outside review, before this repository computes any pull width

Known at this point: an outside review of the branch read the record's seed (value 1). It reports a pull width near 1.06
for line energy, fits that predict a negative count in some channel, mostly in the wrong-scale arm, and Cash-arm
coverage inside 0.55 to 0.80 on seeds of its own. The draw named below does not exist yet.

New rules, chosen knowing that review:

- A count fit that predicts a negative count in any channel is refused.
- The band fit refuses a continuum that is not positive at both ends of the points it uses.
- `from_fluxes` takes the error of the solar-analog flux and adds it in quadrature.

A refusal counts as not covered, so C1 to C3 and E1 are read again on values 1 and 2. That is a replay, not a new test.
E1 stands as recorded.

A pull is (estimate - truth) / stated error, over the fits that do not refuse. Its width is the standard deviation
(ddof 1). New seeds come from an ANU draw made after this addendum is pushed: value 0 for the record (500 trials),
value 1 for the tests (200 trials). Code development draws only values already opened and is exploratory.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| W1 | pull width of line energy, line flux (W statistic, correct scale), slope, band depth and band center each in [0.90, 1.10] | any outside |
| W2 (Cash statistic: source counts only, no background) | coverage of line energy and line flux each in [0.55, 0.80], pull width of each in [0.90, 1.10] | any outside |
| W3 (planted defect: every stated error times 1.25, or times 0.8) | each of the seven widths leaves [0.90, 1.10] | any stays inside |
| C4 (planted defect: channel bounds declared 0.1 keV high) | energy coverage below 0.55 and mean energy bias above +0.05 keV | either fails |
| R4 (planted defect: wavelengths declared 200 Angstrom high) | band center coverage below 0.55 and mean center bias above +100 Angstrom | either fails |
| R5 (planted defect: 0.25 added to object over analog before normalization, as unsubtracted stray light) | band depth coverage below 0.55 and mean depth bias below -0.005 | either fails |

The tests (200 trials) take the range [0.85, 1.15], since a width of 200 values scatters by about 5 percent, and plant
error factors of 1.5 and 1/1.5. With no prediction, the record also gives the line-energy ratio of E1 beside the same
ratio with the spread taken as 1.4826 times the median absolute deviation.
