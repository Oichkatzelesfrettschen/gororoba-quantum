# Layered analyzer of one optical spectrum: first slice

`gororoba_quantum/spectra/` reads one spectrum and answers in layers: record (`record.py`), continuum with error
(`continuum.py`), signed redshift by template scan (`redshift.py`), line table with error and null rate
(`lines.py`) and class or "undecided" (`classify.py`). [predictions.md](predictions.md) fixes the acceptance items,
[selection.json](selection.json) the spectra, and [held_out.json](held_out.json) holds every held-out answer.

## Result on the held-out set

Code and thresholds were committed before the held-out files were fetched, and `deec5eaf5` produced
`held_out.json`; the set was read once.

| Item | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| A, class | at least 51 of 60 | 57 of 60 (star 18/20, galaxy 20/20, quasar 19/20) | holds |
| B, redshift within 0.003 (1 + z) | at least 51 of 60 | 60 of 60 | holds |
| C, noise-only spectra classified | at most 4 of 200 | 0 of 200 | holds |
| D, three mutants | each caught | each caught, on synthetic spectra in `tests/gororoba_quantum/test_spectra.py` | holds |
| E, injected -500 to 500 km/s in stars | median error below 30 km/s, signs right | median 1.3 km/s, 0 wrong signs | holds |

The noise threshold is 24 (predicted between 20 and 60): 5 of 1000 development noise spectra are classified at it,
the 0.5 percent the rule allows.
Development agreement is 30 of 30 for class and redshift.

The three class misses, none reported as "undecided":

| Reference | Plate, MJD, fiber | Answer | Margin in chi-square |
| --- | --- | --- | --- |
| star | 2520, 54584, 483 | galaxy at z = -0.0001 | 38 |
| star | 984, 52442, 417 | galaxy at z = -0.00004 | 25 |
| quasar | 1459, 53117, 274 | galaxy at the reference redshift | 437 |

## Limits

- The SDSS pipeline reads the same pixels, so A and B check the code and are no independent measurement.
- Every spectrum comes from the legacy program with `zwarning = 0`, which leaves out the hard cases.
- The redshift error is the statistical curvature of chi-square alone and is far too small. The median distance from
  the reference is 12 errors for stars and about 3.5 for galaxies and quasars. Median absolute velocity differences
  are 45 km/s (stars), 21 km/s (galaxies) and 112 km/s (quasars, largest 473 km/s).
- E measures shifted minus unshifted velocity, so template zero points cancel; it is no test of absolute velocity.
  The two spectra of a pair share one noise realization, and the 0 km/s point of each star is exact by construction.
- C uses independent Gaussian noise from the inverse variances: no sky residuals and no correlated noise.
- The galaxy and quasar template headers carry no vacuum flag; the analyzer takes them as vacuum, and the galaxy
  offset of 21 km/s is well below the 80 km/s of an air grid.
- Trial redshifts are bounded: stars |z| <= 0.004, galaxies -0.01 to 1.2, quasars 0.03 to 5.
- The line windows are fixed in velocity (600 km/s, quasars 3000 km/s), so blends such as [O II] 3725 and 3727 are
  counted in both rows. The null rate compares a line with line-free windows of the same spectrum.
- The line table and continuum layers have a synthetic test and no acceptance item. A guard against a negative
  rounding residue in the continuum error was added after the held-out run; no item reads that layer.

## Libraries and hand-written parts

specutils reads the SDSS files and converts air and vacuum wavelengths; astropy supplies units and FITS tables;
NumPy and SciPy supply the FFT correlation, filters and linear algebra. Hand-written:

- the template scan, because `specutils.analysis.template_correlate` correlates fluxes without inverse variances,
  masks or a polynomial nuisance term and returns no chi-square;
- the running-median continuum error, because specutils' continuum fit returns no error;
- the line flux with side-band covariance and the control-window null rate, which need both in one estimator;
- the class rule and its "undecided" refusal.

Line wavelengths (`lines.tsv`) are the vacuum values of the SDSS DR17 `SPZLINE` table.

## Other objects in the record layer

| Object | Holds today | Why | Next step |
| --- | --- | --- | --- |
| Optical f_lambda with inverse variance (SDSS legacy) | yes | the tested case | run BOSS spectra, not tried here |
| Optical surveys on a linear wavelength grid | after resampling | the record demands 1e-4 dex | move the grid check into the redshift layer |
| Reflectance of small bodies | no | flux unit is fixed to f_lambda, and the ratio to a solar analog is not recorded | a dimensionless flux with the analog named |
| X-ray | no | counts with a response matrix and Poisson errors | a counts record carrying the mission response files |
| Radio lines | no | frequency axis, rest frequency and LSRK frame | a spectral axis through `astropy.coordinates.SpectralCoord` |
| Pulsars | no | time series and folded profiles, not spectra | a separate time-domain record |

## Rerun

specutils is not among the pins; the tests skip without it. `SITE` and `DATA` are directories outside the checkout.

```sh
uv pip install --target "$SITE" --python "$PYTHON" specutils
export PYTHONPATH="$SITE" OMP_NUM_THREADS=1 GOROROBA_WORKERS=2
"$PYTHON" scripts/spectra_sdss.py fetch --data "$DATA" --split held_out
"$PYTHON" scripts/spectra_sdss.py evaluate --data "$DATA" --out held_out.json
```

The run used Python 3.14.7, specutils 2.5.0, astropy 8.0.3, NumPy 2.5.4 and SciPy 1.18.1. The downloads take about
21 MB.
