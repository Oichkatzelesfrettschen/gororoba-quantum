# Counts and reflectance records

Two record types sit beside the optical and radio ones: `gororoba_quantum/spectra/counts.py` for X-ray counts and
`gororoba_quantum/spectra/reflectance.py` for small-body reflectance. The
[predictions](predictions.md) precede the code. `record_types.py` plants spectra and writes `record.json`, the source of
every number here: 500 trials for each arm, seed value 1 of the draw the predictions name. All of it is simulated; it
checks the stated errors on the planted model and measures no instrument.

```sh
"$PYTHON" docs/evidence/spectra-record-types/record_types.py --check docs/evidence/spectra-record-types/record.json
```

## Counts

A record requires counts, channel energy bounds, exposure, background counts and the background scale (source over
background, exposure times area). Passing `None` for both background values states that none was measured, and the fit
then uses the Cash statistic; with a background it uses the W statistic. No response matrix is applied: energies are
channel energies and flux is counts per second in channel space. The line is a Gaussian whose width the caller states
and the fit holds fixed, over a linear continuum.

| Item | Measured (`record.json`) | Prediction | Verdict |
| --- | --- | --- | --- |
| C1 coverage of line energy, line flux | 0.656, 0.652 | 0.55 to 0.80 each | held |
| C2 scale declared twice the planted one: flux coverage, flux bias | 0.014, -6.9e-3 counts/s | below 0.55, below -3e-3 | held |
| C3 continuum bias at 6.4 keV: Gaussian chi-square, W statistic | -25.8 percent, -0.4 percent | below -10, within 5 | held |

The wrong background scale also refuses 43 of 500 fits (`counts.w_wrong_scale.refused`). A bias averages the fits
that are not refused; a coverage counts a refused fit as not covered.

## Reflectance

A record requires wavelength, reflectance, error, the normalization wavelength and the name of the solar analog. The
slope is percent per 1000 Angstrom of the fitted line's value at the normalization wavelength. The band is one Gaussian
absorption times a straight continuum, fitted together.

| Item | Measured (`record.json`) | Prediction | Verdict |
| --- | --- | --- | --- |
| R1 coverage of slope, depth, center | 0.682, 0.696, 0.706 | 0.55 to 0.80 each | held |
| R2 normalization declared at 7000 Angstrom: slope coverage, mean slope | 0.0, 12.25 | below 0.10, below 13 | held |
| R3 solar division skipped: slope coverage, mean slope | 0.0, -2.99 | 0, below 5 | held |

The true slope is 15 percent per 1000 Angstrom. The solar-like shape of R3 is a 5772 K Planck curve, a stand-in.

## Stated errors against scatter

The median stated error over the standard deviation of the measured values (`*_median_error` over `*_spread`, or
`median_error` over `spread`, in `record.json`). The tests compute the same ratios on 200 draws of seed value 2.

| Quantity | Record, 500 trials | Tests, 200 trials |
| --- | --- | --- |
| line energy | 0.87 | 0.849 |
| line flux | 0.98 | 1.030 |
| band depth | 1.02 | 0.954 |
| band center | 1.02 | 0.992 |
| slope | 1.00 | 1.056 |

E1 predicts 0.85 to 1.15 and fails for line energy in the tests: the stated energy error runs 13 to 15 percent small.
E2 predicts that errors times 1.25 or 0.8 leave the range. It fails for line energy, where a factor 1.25 stays inside,
and holds for the other four. A test keeps the energy case as an expected failure. The cause is not examined.

## One public file

(19) Fortuna from the second phase of the Small Main-belt Asteroid Spectroscopic Survey (Bus and Binzel), NASA Planetary
Data System, DOI
10.26033/fj1d-vb37 (the archive's citation). A web search summary reports that the US data catalog labels the data set US
government public domain; the catalog entry does not load here, and the archive's resource page and bundle description
state no license. The survey divided it by the solar analog HD 28099, as
the row for this spectrum in the bundle's parameter table (`ccd_spectra_param_table_tab`, sha256
`62b5ea59d52e41bfd7d6d7faba014557608ce3ca6f4cc4835cb48b3d9816eb71`) states; the bundle description names it
Hyades 64. `public_reflectance.py` reads the downloaded file, which stays outside the repository, and
writes `public.json` with the file's sha256.

| Quantity | Measured (`public.json`) | Prediction P1 |
| --- | --- | --- |
| band center | 6903 +- 29 Angstrom | 6700 to 7400 |
| band depth | 0.041 +- 0.003 | 0.01 to 0.08 |
| slope | 0.75 +- 0.03 percent per 1000 Angstrom | -3 to 3 |

P1 holds. The errors are formal: they assume independent points and the Gaussian and straight-line model. This is one
spectrum against wide ranges, not an independent measurement of the asteroid. The bundle description states a step of 0.0025 micron and a
resolution near 0.007 micron, so neighboring points are correlated and the errors are too small by an unmeasured
factor. No public X-ray counts file is read (not run): three web searches find no file that carries counts with channel
energies under stated terms.

## Limits

- No response matrix, no grouping of channels and one line of fixed width.
- Line energy, band depth and band center have coverage checks and no planted defect of their own.
- A development look on seed value 0 (exploratory) refused every band fit, because the rank test compared columns of
  very different size. The rank test was repaired before the recorded run. The code and the record share one commit,
  so the history does not show that order. The look draws seed value 0, the record seed value 1.
- The W statistic is biased where background channels hold almost no counts; the planted background region expects 10
  or more in every channel, so this record does not test that regime.
- Tests reach these refusals: unconstrained line, fewer than 6 channels, fewer than 3 points, fewer than 8 points,
  guess outside the window and no absorption. No test reaches the others: a fit that does not converge, an energy or
  band at the edge of its range, a statistic without a minimum, an unconstrained band and a slope line that is not
  positive.
- A record counts the input points it leaves out (`dropped`); the public file loses none (`public.json`).
- The reflectance errors are taken as given, and the normalization level's own error scales no quantity measured here.
- One band, assumed Gaussian; the slope ranges are the caller's and leave the band out.
