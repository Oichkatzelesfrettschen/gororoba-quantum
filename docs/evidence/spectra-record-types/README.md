# Counts and reflectance records

Two record types sit beside the optical and radio ones: `gororoba_quantum/spectra/counts.py` for X-ray counts and
`gororoba_quantum/spectra/reflectance.py` for small-body reflectance. The
[predictions](predictions.md) precede the code. `record_types.py` plants spectra, 500 trials for each arm, and writes
two records: `record.json` (items C1 to C3, R1 to R3 and E1, seed value 1 of the draw the predictions name first) and
`pull.json` (items W1 to W3, C4, R4 and R5, the seed of the last addendum). All of it is simulated; it checks the stated
errors on the planted model and measures no instrument.

A later repair refuses a count fit that predicts a negative count in a channel. `record.json` is replayed under that
rule: the arm with the wrong background scale changes, and no verdict changes.

```sh
"$PYTHON" docs/evidence/spectra-record-types/record_types.py --check docs/evidence/spectra-record-types/record.json
"$PYTHON" docs/evidence/spectra-record-types/record_types.py --pull --check docs/evidence/spectra-record-types/pull.json
"$PYTHON" docs/evidence/spectra-record-types/energy_scatter.py --check docs/evidence/spectra-record-types/energy-scatter.json
```

## Counts

A record requires counts, channel energy bounds, exposure, background counts and the background scale (source over
background, exposure times area). Passing `None` for both background values states that none was measured, and the fit
then uses the Cash statistic; with a background it uses the W statistic. No response matrix is applied: energies are
channel energies and flux is counts per second in channel space. The line is a Gaussian whose width the caller states
and the fit holds fixed, over a linear continuum. A line flux can be negative. A fit whose line and continuum together
give a negative count in any channel is refused.

| Item | Measured (`record.json`) | Prediction | Verdict |
| --- | --- | --- | --- |
| C1 coverage of line energy, line flux | 0.656, 0.652 | 0.55 to 0.80 each | held |
| C2 scale declared twice the planted one: flux coverage, flux bias | 0.010, -4.7e-3 counts/s | below 0.55, below -3e-3 | held |
| C3 continuum bias at 6.4 keV: Gaussian chi-square, W statistic | -25.8 percent, -0.4 percent | below -10, within 5 | held |

The wrong background scale also refuses 189 of 500 fits, 162 of them for a negative count (`refused` and
`refused_negative` in `counts.w_wrong_scale`); the correct scale refuses none. A bias averages the fits that are not
refused; a coverage counts a refused fit as not covered.

## Reflectance

A record requires wavelength, reflectance, error, the normalization wavelength and the name of the solar analog. The
slope is percent per 1000 Angstrom of the fitted line's value at the normalization wavelength. The band is one Gaussian
absorption times a straight continuum, fitted together; a continuum that is not positive is refused. `from_fluxes`
divides by an analog flux and adds its error to the object's in quadrature, point by point. The planted analog is exact.

| Item | Measured (`record.json`) | Prediction | Verdict |
| --- | --- | --- | --- |
| R1 coverage of slope, depth, center | 0.682, 0.696, 0.706 | 0.55 to 0.80 each | held |
| R2 normalization declared at 7000 Angstrom: slope coverage, mean slope | 0.0, 12.25 | below 0.10, below 13 | held |
| R3 solar division skipped: slope coverage, mean slope | 0.0, -2.99 | 0, below 5 | held |

The true slope is 15 percent per 1000 Angstrom. The solar-like shape of R3 is a 5772 K Planck curve, a stand-in.

## Stated errors against scatter

The median stated error over the standard deviation of the measured values (`*_median_error` over `*_spread`, or
`median_error` over `spread`, in `record.json`), over 500 trials.

| Quantity | Ratio |
| --- | --- |
| line energy | 0.87 |
| line flux | 0.98 |
| band depth | 1.02 |
| band center | 1.02 |
| slope | 1.00 |

E1 predicts 0.85 to 1.15 and fails for line energy on the 200 draws of the tests, where
`test_the_stated_energy_error_matches_the_scatter` is an expected failure. E1 stays failed. E2 predicts that errors
times 1.25 or 0.8 leave the range. It fails for line energy, where a factor 1.25 stays inside, and holds for the other
four.

## Pull width

A pull is (estimate - truth) / stated error, and its width is the standard deviation over the fits that do not refuse.
It divides each draw by that draw's own error.

| Item | Measured (`pull.json`) | Prediction | Verdict |
| --- | --- | --- | --- |
| W1 width of line energy, line flux, slope, band depth, band center | 1.03, 0.99, 1.01, 0.94, 1.07 | 0.90 to 1.10 each | held |
| W2 Cash statistic: coverage of energy, flux; width of energy, flux | 0.674, 0.694; 1.03, 0.97 | 0.55 to 0.80; 0.90 to 1.10 | held |
| W3 errors times 1.25: the seven widths | 0.75 to 0.85 | each leaves 0.90 to 1.10 | held |
| W3 errors times 0.8: the seven widths | 1.18 to 1.34 | each leaves 0.90 to 1.10 | held |
| C4 channel bounds declared 0.1 keV high: energy coverage, bias | 0.144, +0.100 keV | below 0.55, above +0.05 | held |
| R4 wavelengths declared 200 Angstrom high: center coverage, bias | 0.0, +201 Angstrom | below 0.55, above +100 | held |
| R5 stray light of 0.25: depth coverage, bias | 0.0, -0.0082 | below 0.55, below -0.005 | held |

W3 follows by arithmetic from a width inside its range, so it restates W1 and W2 and is no separate evidence.

On this seed the line-energy ratio of E1 is 0.845, below 0.85 again. With the spread taken as 1.4826 times the median
absolute deviation it is 0.92 (`energy_ratios`, no prediction). The pull width, 1.03, lies in the range of W1. The ratio
divides a median error by a standard deviation over draws whose errors differ, and the next section tests that cause.

## Why the line-energy ratio is below one

If each draw states its own right error, the variance of the energies is the mean of the squared errors, so the root mean
square of the errors is the number to hold against the scatter. The stated energy errors vary by 35 to 38 percent, and their
median lies below their root mean square. `energy_scatter.py` tests this on fresh draws against
[predictions](predictions-energy-and-file.md) committed before the draws existed (`energy-scatter.json`).

| Item | Measured | Prediction | Verdict |
| --- | --- | --- | --- |
| S1 root mean square of the errors over the scatter, 4000 draws and 2000 at four times the exposure | 1.017, 0.988 | 0.95 to 1.05 | held |
| S2 median error over the scatter | 0.882 | 0.82 to 0.90 | held |
| S3 the same at four times the exposure | 0.962 | 0.94 to 1.03, at least 0.06 above S2 | held |
| S4 error from the profile of the statistic, less the stated one, median ratios | 0.012 | at most 0.03 | held |
| S5 coverage | 0.677, 0.679 | 0.64 to 0.71 | held |
| S6 errors times 1.25 and 0.8: root-mean-square ratio | 1.27 and 0.81; 1.23 and 0.79 | outside 0.90 to 1.10 | held |

The stated errors are right on average at these exposures, and the code keeps them. They are not right for every draw. In the
quarter of draws with the smallest stated errors the root mean square is 0.93 of their scatter, and in the quarter with the largest 1.08 (`quarters_of_stated_error`). At four times the exposure the quarters read 0.97 to 1.02. The error from the profile of the statistic reads 1.07 of the scatter at the planted exposure, and
one of its 4000 values does not exist and is left out; S4 compares medians and does not test that tail. Without the six draws whose profile error exceeds 1.5
times the stated one, the ratio is 1.04; in the missing draw the statistic does not rise by one within eight stated errors (exploratory). The median lies within 15 percent of the scatter on these
draws, but the expected value sits near that line, and a new seed can fall on either side. E1 stays failed on its own draws. At half the exposure the
root-mean-square ratio is 0.88 (exploratory), so a fainter line states too small an error.

## One public file

(19) Fortuna from the second phase of the Small Main-belt Asteroid Spectroscopic Survey (Bus and Binzel), NASA Planetary
Data System, DOI 10.26033/fj1d-vb37 (the archive's citation). A web search summary reports that the US data catalog
labels the data set US government public domain; the catalog entry does not load here, and the archive's resource page
and bundle description state no license. The survey divided it by the solar analog
HD 28099, as the row for this spectrum in the bundle's parameter table (sha256
`62b5ea59d52e41bfd7d6d7faba014557608ce3ca6f4cc4835cb48b3d9816eb71`) states; the bundle description names it
Hyades 64. `public_reflectance.py` reads the downloaded file, which stays outside the repository, and
writes `public.json` with the file's sha256.

| Quantity | Measured (`public.json`) | Prediction P1 |
| --- | --- | --- |
| band center | 6903 +- 29 Angstrom | 6700 to 7400 |
| band depth | 0.041 +- 0.003 | 0.01 to 0.08 |
| slope | 0.75 +- 0.03 percent per 1000 Angstrom | -3 to 3 |

P1 holds. The errors are formal: they assume independent points and the Gaussian and straight-line model. This is one
spectrum against wide ranges, not an independent measurement of the asteroid. The bundle description states a step of
0.0025 micron and a resolution near 0.007 micron, so neighboring points are correlated and the errors are too small by
an unmeasured factor.

## One public X-ray file

The Circinus galaxy, XMM-Newton observation 0111240101, pn camera. `gororoba_quantum/spectra/ogip.py` reads the source, background and
response files of the OGIP standard and hands channel counts, energy bounds, exposure and background scale to the
counts record. It refuses files whose channels differ or skip, spectra that are rates or have the background subtracted, a correction file, a bad channel
in the energy range and a missing scaling. The source file marks channels 0 to 60 as bad, far below the range used here. `public_counts.py`
checks the sha256 of the three files, which stay outside the repository, and writes `public-counts.json`.

| Quantity | Measured | Published |
| --- | --- | --- |
| iron K-alpha energy, rest frame | 6.3984 +- 0.0008 keV (counting error) | 6.400 +- 0.001 keV ([Arevalo et al. 2014](https://arxiv.org/abs/1406.3345)) |

| Item | Measured | Prediction | Verdict |
| --- | --- | --- | --- |
| F1 background scale | 0.7093 | 0.7093 | held |
| F2 miss against both errors and the 10 eV energy scale | -1.6 eV, inside | inside | held |
| F3 the same against the two counting errors alone | outside | outside | held |
| F4 energies declared 50 eV high | miss of 48 eV, outside | F2 fails | held |
| F5 groups of 2 and 8 channels, narrower window | energy moves by 0.03, 0.16 and 0.77 eV | under 5 eV each | held |
| F6 statistic over degrees of freedom | 152.9 / 65 = 2.35 | above 1.5 | held |

The line comes from 41,231 source counts and 974 background counts. The value agrees with the published one inside the energy scale, not inside the
counting errors, and a statistic of 2.35 a degree of freedom says that one Gaussian on a straight line is not the full
shape. The published value comes from the same exposure, so this checks the reader and the fit, not the galaxy. The 9 eV redshift is below what
the energy scale can show. The archive's policy page states a one-year proprietary period; the opened pages carry no license text.

## Limits

- No response matrix enters a fit, no grouping of channels and one line of fixed width.
- A fit whose lowest channel rate lies within the Hessian step (0.1 of a parameter error) of zero takes its errors
  across the floor of the statistic. The rule refuses only a rate that is not positive.
- A development look on seed value 0 (exploratory) refused every band fit, because the rank test compared columns of
  very different size. The rank test was repaired before the recorded run. The code and the record share one commit,
  so the history does not show that order. The look draws seed value 0, the record seed value 1.
- The W statistic is biased where background channels hold almost no counts; the planted background region expects 10
  or more in every channel, so this record does not test that regime.
- Tests reach these refusals: unconstrained line, fewer than 6 channels, fewer than 3 points, fewer than 8 points,
  guess outside the window, no absorption, a negative count and a continuum that is not positive. No test reaches the
  others: a fit that does not converge, an energy or band at the edge of its range, a statistic without a minimum, an
  unconstrained band and a slope line that is not positive.
- A record counts the input points it leaves out (`dropped`); the public file loses none (`public.json`).
- The reflectance errors are taken as given, an analog error that is correlated between points is not modeled, and the
  normalization level's own error scales no quantity measured here.
- One band, assumed Gaussian; the slope ranges are the caller's and leave the band out.
