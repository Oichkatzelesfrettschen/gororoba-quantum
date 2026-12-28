# Layered analyzer of one optical spectrum: first slice

`gororoba_quantum/spectra/` reads one spectrum and answers in layers: record (`record.py`), continuum with error
(`continuum.py`), signed redshift by template scan (`redshift.py`), line table with error and null rate
(`lines.py`) and class or "undecided" (`classify.py`). [predictions.md](predictions.md) fixes the acceptance items,
[selection.json](selection.json) the spectra, and [held_out.json](held_out.json) holds every held-out answer.

## Result on the held-out set

Code and thresholds were committed before the held-out files were fetched, and the code of `deec5eaf5`
produced `held_out.json`; the set was read once. Later repairs of the line, continuum and masking code change none of its
numbers; its missing errors are now null, since JSON has no NaN.

| Item | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| A, class | at least 51 of 60 | 57 of 60 (star 18/20, galaxy 20/20, quasar 19/20) | holds |
| B, redshift within 0.003 (1 + z) | at least 51 of 60 | 60 of 60 | holds |
| C, noise-only spectra classified | at most 4 of 200 | 0 of 200 | holds |
| D, three mutants | each caught | each caught, on synthetic spectra in `tests/gororoba_quantum/test_spectra.py` | holds |
| E, injected -500 to 500 km/s in stars | median error below 30 km/s, signs right | median 1.4 km/s, 0 wrong signs | holds |

The noise threshold is 24 (predicted between 20 and 60): 5 of 1000 development noise spectra are classified at it,
the 0.5 percent the rule allows ([calibration.json](calibration.json)).
Development agreement is 30 of 30 for class and redshift.

The three class misses, none reported as "undecided":

| Reference | Plate, MJD, fiber | Answer | Margin in chi-square |
| --- | --- | --- | --- |
| star | 2520, 54584, 483 | galaxy at z = -0.0001 | 38 |
| star | 984, 52442, 417 | galaxy at z = -0.00004 | 25 |
| quasar | 1459, 53117, 274 | galaxy at the reference redshift | 437 |

## Fresh checks: empty sky, and one velocity offset a template

`fresh_checks.py` read 290 files no earlier run had read, with the predictions committed first
(`fresh-selection.json`, `fresh-checks.json`).

| Item | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| F, empty-sky fibers given a class | more than 4 of 200, probably 20 to 150 | 13 of 200: 9 quasar, 4 galaxy | holds, below the probable range |
| G, star velocities with the template's offset taken off | difference halved, below 5 stated errors | 41.4 to 5.1 km/s; 7.0 to 1.4 errors (39 stars) | holds |
| H, the same for galaxies | below 2 stated errors | 20.1 to 8.5 km/s; 2.5 to 0.8 errors (24 galaxies) | holds |

- The threshold of 24 is right for independent noise and too low for real sky: 13 fibers get a class where the
  rule meant 1. All 13 are among the 171 fibers with most pixels good; 29 fibers have fewer than 2,500 good pixels of
  about 3,830, and none of those gets a class. The gain in chi-square is below 70 for 11 of the 13, and 175 and 284 for
  two quasar answers, which may be faint real sources in the fiber. A class with a gain under about 70 needs a second look.
- The stated redshift errors were too small because each SDSS DR2 template carries its own velocity zero point, from
  -42 to 127 km/s among the nine measured. With it removed, the median distance is 1.4 errors for stars and
  0.8 for galaxies; right Gaussian errors give 0.67 against an
  independent reference. The reference reads the same pixels, so noise common to both cancels and the true shortfall is at
  least this large for stars; repeat exposures would measure it. Each offset
  is the median of 2 to 11 spectra, so its own error adds to that. The offsets are in `fresh-checks.json`; the analyzer does not apply them. Of the fresh stars, 19 of the 58 classed right fit a
  template with no measured offset.
- Class was right for 58 of 60 fresh stars and 30 of 30 galaxies.
- Two files, sky fiber 2367-53763-331 and star 641-52199-261, keep no pixel under the reader's mask, and the scan stopped
  with an error on them. It now leaves such a spectrum "undecided", and the star counts as a class miss. `held_out.json`
  is the same with this change.
- The mask is too strict. The reader drops each pixel with any SDSS flag, warnings among them, though the inverse variance
  is above zero. In `fresh-checks.json`, 40 of 290 files keep fewer than 2,500 pixels, and star 641-52199-261 loses all of
  its 3,823. In the files read by hand, one whole arm carried MANYBADCOLUMNS; that reading is not retained here. Dropping fewer pixels changes the spectra
  the threshold was set on, so it needs new files and a new prediction.
- For the rule of 1 in 200, the empty fibers ask for a threshold of 68 without the two strongest, and 175 with them. The
  strongest, 2424-54448-177, lies at z 0.119, where the SDSS catalog gives 0.115. Correlated pixels alone would raise the
  threshold to between 30 and 68, by one reader's simulation, which is not retained here.

## Limits

- The SDSS pipeline reads the same pixels, so A and B check the code and are no independent measurement.
- Every spectrum comes from the legacy program with `zwarning = 0`, which leaves out the hard cases.
- The redshift error is the statistical curvature of chi-square alone and leaves out the template offsets above. The median distance from
  the reference is 12 errors for stars and about 3.5 for galaxies and quasars. Median absolute velocity differences
  are 45 km/s (stars), 21 km/s (galaxies) and 112 km/s (quasars, largest 473 km/s).
- E keeps the template that fitted the unshifted star best, so it does not test the choice of a template.
- E measures shifted minus unshifted velocity, so template zero points cancel; it is no test of absolute velocity.
  The two spectra of a pair share one noise realization, and the 0 km/s point of each star is zero to rounding (3e-10 km/s) by construction.
  The shift results were computed again after the variance of an interpolated flux was corrected.
- C uses independent Gaussian noise from the inverse variances: no sky residuals and no correlated noise.
- The galaxy and quasar template headers carry no vacuum flag; the analyzer takes them as vacuum, and the galaxy
  offset of 21 km/s is well below the 80 km/s of an air grid. The quasar offset, 112 km/s, is not, so an air grid is not
  excluded for the quasar templates.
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
