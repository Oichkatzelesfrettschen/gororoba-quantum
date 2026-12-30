# Layered analyzer of one optical spectrum

`gororoba_quantum/spectra/` reads one spectrum and answers in layers: record (`record.py`), continuum with error
(`continuum.py`), signed redshift by template scan (`redshift.py`), line table with error and null rate
(`lines.py`) and class or "undecided" (`classify.py`). `calibration.py` turns a fit into the redshift and error to
report. Five runs measure it, each on files no earlier run had read:

| Run | Question | Rules | Answers |
| --- | --- | --- | --- |
| held-out set | class and redshift of bright, clean spectra | [predictions.md](predictions.md), [selection.json](selection.json) | [held_out.json](held_out.json) |
| fresh checks | real sky, one offset a template | addendum there, [fresh-selection.json](fresh-selection.json) | [fresh-checks.json](fresh-checks.json) |
| sky and repeats | good pixels, thresholds, low signal, errors | [predictions-sky-and-repeats.md](predictions-sky-and-repeats.md), [catalog-rows.tsv](catalog-rows.tsv) | [sky-and-repeats.json](sky-and-repeats.json) |
| flagged sky | thresholds without the sky fibers that the survey flags | last addendum there, [unflagged-rows.tsv](unflagged-rows.tsv) | [unflagged-sky.json](unflagged-sky.json) |
| quasar pairs | the stated error of a quasar redshift | [predictions-quasar-errors.md](predictions-quasar-errors.md), [quasar-pairs-rows.tsv](quasar-pairs-rows.tsv) | [quasar-pairs.json](quasar-pairs.json) |

The first two ran with a mask that drops every flagged pixel, one threshold of 24 and the bare scan error.
`scripts/spectra_sdss.py` passes that mask and threshold by name, so both records stay those of the earlier rules. The third run
set the mask of the present analyzer and the errors of stars and galaxies, the fourth its thresholds, and the fifth the quasar error.

## The stated error of a quasar

The third run put 53.3 percent of quasar pairs within one stated error, where 68 are expected. Two causes are known. The
stated error was the core width of a law with wide tails, which holds 63 percent by construction. And a scatter was measured and left out: a
quasar lies 97.1 km/s from its best template (`scatter_kms`), and no error carried it. That second cause touches the one pair in ten whose two spectra take
different templates, and every comparison of one spectrum with an outside redshift. The error in use is now 2.23 times the scan error, with 97.1 km/s and the template's offset error in
quadrature for the part that spectra with one template share.

`quasar_pairs.py` read 400 pairs that no run had read. The predictions were pushed first, then the catalog rows, and the files were read once;
395 pairs count, two have an undecided member and three another class. `new` multiplies the scan error by the root of the template's misfit,
`constant` leaves the misfit out, `inflated` is a bigger constant without the 97.1 km/s, and `old` is the error of the third run.

| Model | Within one error | Within two | One template, of 356 | Two templates, of 39 | Median error, km/s | Log likelihood |
| --- | --- | --- | --- | --- | --- | --- |
| `old` | 56.5 percent | 79.5 | 58.7 | 35.9 | 65.9 | -2430.7 |
| `inflated` | 64.1 | 85.6 | 66.3 | 43.6 | 85.4 | -2414.1 |
| `new` | 63.0 | 86.8 | 63.5 | 59.0 | 79.4 | -2403.5 |
| `constant`, in use | 62.3 | 85.8 | 62.6 | 59.0 | 80.1 | -2402.3 |

| Item | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| V, `new` within one error | 61 to 76 percent | 63.0 | holds |
| W, within two | 84 to 93 | 86.8 | holds |
| X, one template | 62 to 78 | 63.5 | holds |
| Y, two templates | 40 to 80 | 59.0 of 39 pairs | holds |
| Z, `old`, the control | 51 to 66, two templates at most 50 | 56.5 and 35.9 | holds |
| AA, `new` minus `old` | at least 5 points | 6.6 | holds |
| AB, median error of `new` | 70 to 100 km/s, below `inflated` | 79.4 against 85.4 | holds |
| AC, log likelihood, `new` minus `inflated` | above 0 | 10.6 | holds |
| AD, `new` minus `constant` | above 0 | -1.2 | fails |
| AE, one spectrum within one error of the survey | `new` 57 to 76, `old` under 40, `inflated` under 50 | 67.6, 35.8, 43.2 | holds |
| AF, misfit under 1.335 | 52 to 76 | 62.3 | holds |
| AG, misfit 1.335 and above | 65 to 85 | 64.4 | fails |

- The misfit adds nothing on fresh pairs, so by the rule written before the run the analyzer takes `constant`. `quasar_pairs.py ship` derives
  `calibration.json` from the retained evaluation, and a test holds the two together.
- The goal of 55 to 80 percent is met. The share sits low in it: 62.3 percent has a standard error of 2.4 points, so 68 is
  2.4 of them away, and the constant fitted to 297 pairs carries its own error. The stated error is probably still a few percent too small.
- `old` reaches 56.5 percent here and would meet that goal too. What tells the models apart is the pairs of two templates (14 of 39
  against 23), the likelihood, and single spectra against the survey (35.8 percent against 68.2).
- 85.8 percent lie within two errors, where a normal law has 95. The error is a 68 percent half width and no normal sigma.
- The class, the redshift and the thresholds are unchanged.

## Thresholds without flagged sky fibers

The analyzer needs a gain in chi-square of 48.8 for a star, 136.7 for a galaxy and 154.5 for a quasar
(`gororoba_quantum/spectra/calibration.json`, which holds the thresholds of [unflagged-calibration.json](unflagged-calibration.json) and the quasar error above). The third run had set 163.3, 178.9 and
213.5 on 4000 sky fibers, 7 of which carry the survey's flag for a bad sky fiber.

**What the flag means.** BADSKYFIBER, bit 7 of the pixel masks, reads "Sky fiber shows extreme residuals" in the survey's
[bit table](https://www.sdss4.org/dr17/algorithms/bitmasks/). [extract_object.pro](https://github.com/sdss/idlspec2d/blob/master/pro/spec2d/extract_object.pro)
sets it for fibers of its sky list alone, when the median squared residual after sky subtraction exceeds twice the variance, and then
subtracts the sky again without them. That is the present master branch; the version that reduced these plates was not read. The flag
says that the survey refused the fiber as sky. It does not say whether a source, scattered light or a fault is the reason.

**How often.** In the DR17 catalog 85 of 62,127 legacy sky fibers carry it in any exposure, 44 in every exposure, and none of 1,170,513 other
legacy spectra does ([unflagged-counts.json](unflagged-counts.json)). That column agrees with the pixels of all 8,780 files read before
([file-facts.tsv](file-facts.tsv)): 7 of 4000 calibration fibers, 0 of the first 1000 test fibers, 0 of 200 development sky fibers, 0 of 3,580 science files. The flag therefore never
costs a science spectrum its class.

**Rule.** A fiber with the bit in any exposure leaves the calibration, whatever its spectrum looks like. So does the one calibration fiber at the
position of a test fiber. The rest of the rule is that of the third run, 2 fibers for each class, on 3992 fibers. The rule was
pushed at `9b65bf1d7` and the fresh catalog rows at `3a1cef887`, before any fresh file was read. The
thresholds without flagged fibers and their count on the first test were known by then. The commit of the answers, `845289fa7`, adds descriptive
counts to the script (the counts at a threshold of 24, the expected count, the chance of none and the repeat pairs under the new thresholds) and changes no
rule. Items Q to U hold.

| Item | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| Q, legacy sky fibers with the flag | 0.05 to 0.3 percent, no other fiber, catalog and files agree | 0.14 percent, 0 others, 0 files differ | holds |
| R, fresh sky fibers given a class | at most 0.005 of those without the flag and of all | 0 of 1098, and 0 of 1100 with the 2 flagged ones | holds, so the thresholds are in use |
| S, fresh low signal, class right, of 100 | at least 92 stars, 89 galaxies, 80 quasars | 97, 94, 86 | holds |
| T, fresh low signal, another class | at most 3, 3 and 12 | 1, 1, 10 | holds |
| U, right classes gained over the first thresholds, of 300 | at least 8 | 13 | holds |

What the exclusion does to the false rate, with each set counted without and with its flagged fibers:

| Sky fibers | First thresholds, without flagged | First, all | New, without flagged | New, all |
| --- | --- | --- | --- | --- |
| calibration, which sets the thresholds | 4 of 3993 | 6 of 4000 | 6 of 3993 | 9 of 4000 |
| first test, known before the rule | 2 of 1000 | 2 of 1000 | 5 of 1000 | 5 of 1000 |
| fresh test | 0 of 1098 | 0 of 1100 | 0 of 1098 | 0 of 1100 |

- Three of the 7 flagged calibration fibers get a class under the new thresholds, so the thresholds say little about a fiber that carries the flag.
- The first test sits on the limit of 5 in 1000 and the fresh test far below it; about 2.5 were expected there, and a count of 0 has a
  chance of 11 percent. The fresh fibers are as noisy as the calibration ones: at a threshold of 24, 112 of 1100 would get a class, against
  403 of 4000. Their largest gain is 141.0, against 2074.2. So R shows no excess of false answers, and does not measure a rate near zero.
- The fresh fibers come from 36 plates, all that were left without a file read. At 24, one plate holds 9 of its 112, so fibers of a plate are not
  independent, and the test is weaker than 1100 separate fibers.
- The fresh low-signal spectra are new files of new objects, but 299 of the 300 lie on plates read before. Items S, T and U test new spectra and
  no new plates.
- On the fresh low-signal files the first thresholds name 92 stars, 88 galaxies and 84 quasars right. The gain costs one more quasar called a star.
- This run left the scale, floor and offsets of the stated error as the third run set them.

## Good pixels, empty sky, low signal and repeat observations

This run used the first thresholds, kept in [sky-calibration.json](sky-calibration.json).

`sky_and_repeats.py` holds the rules. The predictions and the code were pushed at `acaafd14d`, the catalog rows at `4d2cbe18e`
and the calibration at `7de1e7043`, each before the next set of files was read. The test files were read once. The commit of their answers, `54e369dce`, also
adds one descriptive count to the script, `other_class_redshift_right`; its diff changes no rule.
Items I, J, K, M, N and P hold; L and O fail.

| Item | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| I, files under 2,500 good pixels | from 8 to 20 percent to at most 1 percent | from 296 to 0 of 2700 | holds |
| J, test sky fibers given a class | at most 5 of 1000 | 2 of 1000; 2 of 999 without the one at a calibration fiber's position | holds |
| K, ordinary signal, class right, of 100 | at least 85 stars, 95 galaxies, 80 quasars, redshift for as many | 94, 100, 99; redshift 94, 100, 97 | holds |
| L, low signal, class right, of 100 | 30 to 80 stars, 40 to 90 galaxies, 20 to 70 quasars; at most 5 of each given another class | 86, 90, 85; another class 0, 0, 6 | fails: more stars and quasars right than predicted, and one wrong class too many for quasars |
| M, star pairs within one combined error | 55 to 80 percent | 67.5 percent (131 of 194) | holds |
| N, galaxy pairs | 55 to 80 percent | 63.5 percent (127 of 200) | holds |
| O, quasar pairs | 55 to 80 percent | 53.3 percent (80 of 150) | fails, just under the window |
| P, scan error alone, star pairs | under 50 percent | 34.5 percent | holds |

**Mask.** Three facts from the survey fix it. The specutils loader reads the `and_mask`, the bits set in every exposure, and
masks a pixel for any of them. The [bit table](https://www.sdss4.org/dr17/algorithms/bitmasks/) says that the
survey already sets the inverse variance to zero where a condition is very bad, and marks FULLREJECT, NOSKY and NODATA as such.
The survey's `skymask.pro` ([idlspec2d](https://github.com/sdss/idlspec2d/blob/master/pro/spec1d/skymask.pro)) drops BADSKYCHI and REDMONSTER of
the `or_mask` with two neighbors on each side, and has its BRIGHTSKY line commented out. The reader follows
both, adds NOPLUG and COMBINEREJ, and keeps every pixel that only carries a warning.
In the 380 files read earlier ([mask-development.json](mask-development.json)):

- the noise of sky pixels with MANYBADCOLUMNS, BADTRACE, BADARC, BADFLAT or NEARBADPIXEL is 1.07 to 1.17 stated errors, so they
  measure what their errors say; pixels without a flag read 0.83;
- BRIGHTSKY pixels read 0.97. Dropping them recovers no more classes (16, 35 and 70 of 90 faint test spectra at three
  signal levels, against 17, 35 and 71 with them) and costs a file 191.5 pixels in the median, so they stay;
- the file counts the good pixels of each of the 26 bits that the table names. A bit with a count of 0 there, as BADSKYFIBER, was not tested on
  these files.

**First thresholds.** The gain in chi-square that a class needed is 163.3 for a star, 178.9 for a galaxy and 213.5 for a quasar
([sky-calibration.json](sky-calibration.json)). Each leaves its class to 2 of 4000 calibration fibers. They lie far above
the 24 of independent noise because some sky fibers hold real light: the strongest calibration fiber, 1835-54563-12, gains 2074 as a galaxy at z = 0.1045
(`fits-calibration.tsv`), though the catalog lists no object within 10 arcsec. It carries the survey's flag for a bad sky fiber, which this run did not read. No such fiber was taken out. At a threshold of 24, 112 of
the 1000 test fibers would get a class. The two that got one are 2646-54479-602, a galaxy at 0.757 with a gain of 525, and
879-52365-325, a quasar at 1.744 with 220. The catalog rule dropped 386 of 6250 fibers for a source and 18 for missing imaging
([selection-counts.json](selection-counts.json)).

**Low signal** means a survey signal-to-noise under 3 a pixel; the median is 2.0 for stars, 2.6 for galaxies and 2.5 for quasars.

| Class and signal | Right class | Undecided | Another class | Right redshift |
| --- | --- | --- | --- | --- |
| star, ordinary | 94 | 4 | 2 | 94 |
| star, low | 86 | 14 | 0 | 86 |
| galaxy, ordinary | 100 | 0 | 0 | 100 |
| galaxy, low | 90 | 10 | 0 | 89 |
| quasar, ordinary | 99 | 0 | 1 | 97 |
| quasar, low | 85 | 9 | 6 | 78 |

Each row counts 100 spectra. The survey's class and redshift are read from the same pixels, so this checks the code and is no independent
measurement. Five of the six faint quasars given another class are called galaxies at the survey's redshift.

**Errors.** A stated error adds three parts in quadrature: a scale times the scan error, a floor, and the error of the template's
offset. The scale and floor come from the calibration pairs.

| Class | Scale | Floor, km/s | Within one error, test pairs | One template | Two templates | Scan error alone | Survey's own errors |
| --- | --- | --- | --- | --- | --- | --- | --- |
| star | 1.7 | 1.5 | 67.5 percent | 121 of 174 | 10 of 20 | 34.5 percent | 53.1 percent |
| galaxy | 1.0 | 8.0 | 63.5 percent | 119 of 186 | 8 of 14 | 41.0 percent | 39.0 percent |
| quasar | 1.9 | 5.0 | 53.3 percent | 76 of 131 | 4 of 19 | 35.3 percent | 46.0 percent |

- 21 templates carry a measured offset, from 3 to 107 spectra each. A star fitted by another template
  keeps its raw redshift and adds 94 km/s to its error, a galaxy 17.9 and a quasar 96.1.
- Pairs that share a template cancel its offset, and most pairs do, so they test the scale and floor alone. The pairs of two templates
  test the offsets too, and are few; quasars fail there.
- Six star pairs of 200 are left out of the share: three with an undecided member and three with another class. Every galaxy and
  quasar pair counts.
- The tails are wider than a normal law, and widest for quasars: 87 percent of star pairs, 88 of galaxy pairs and 79 of quasar pairs lie within
  two errors, where 95 are expected.
- Under the new thresholds 197 star pairs count, and 133 of them lie within one error; the galaxy and quasar counts are unchanged. These pairs were read before.
- Against the survey's redshift, 40 percent of ordinary quasars lie within one stated error, and 72 percent of
  ordinary stars. Two spectra of one quasar share its mismatch with the template, so repeats miss that part, and the quasar error of this run is
  too small as an absolute error; the present one carries that part.

## Result on the held-out set

Code and thresholds were committed before the held-out files were fetched, and the code of `deec5eaf5`
produced `held_out.json`; the set was read once. Later repairs of the line, continuum and masking code change none of its
numbers; its missing errors are now null, since JSON has no NaN. The present `spectra_sdss.py evaluate` still gives the same
file.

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
(`fresh-selection.json`, `fresh-checks.json`). The code of `aa2dd7d92` made the retained `fresh-checks.json`, and
`fresh_checks.py evaluate` still gives the same file. The bullets describe that code; the run above replaces its mask,
threshold and errors.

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
  is the median of 2 to 11 spectra, so its own error adds to that. The offsets are in `fresh-checks.json`; that analyzer did not apply them. Of the
  fresh stars, 19 of the 58 classed right fit a template with no measured offset.
- Class was right for 58 of 60 fresh stars and 30 of 30 galaxies.
- Two files, sky fiber 2367-53763-331 and star 641-52199-261, keep no pixel under the reader's mask, and the scan stopped
  with an error on them. It now leaves such a spectrum "undecided", and the star counts as a class miss. `held_out.json`
  is the same with this change.
- The mask was too strict. That reader dropped each pixel with any SDSS flag, warnings among them, though the inverse variance
  is above zero. In `fresh-checks.json`, 40 of 290 files keep fewer than 2,500 pixels, and star 641-52199-261 loses all of
  its 3,823. In the files read by hand, one whole arm carried MANYBADCOLUMNS; that reading is not retained here. Dropping
  fewer pixels changes the spectra the threshold was set on, so the new mask got new files and a new prediction.
- For the rule of 1 in 200, the empty fibers ask for a threshold of 68 without the two strongest, and 175 with them. The
  strongest, 2424-54448-177, lies at z 0.119, where the SDSS catalog gives 0.115. Correlated pixels alone would raise the
  threshold to between 30 and 68, by one reader's simulation, which is not retained here.

## Limits

- The SDSS pipeline reads the same pixels, so A and B check the code and are no independent measurement.
- Every spectrum comes from the legacy program with `zwarning = 0`, which leaves out the hard cases.
- The redshift error in `held_out.json` is the statistical curvature of chi-square alone, without template offsets. The median distance from
  the reference is 12 errors for stars and about 3.5 for galaxies and quasars. Median absolute velocity differences
  are 45 km/s (stars), 21 km/s (galaxies) and 112 km/s (quasars, largest 473 km/s).
- E keeps the template that fitted the unshifted star best, so it does not test the choice of a template.
- E measures shifted minus unshifted velocity, so template zero points cancel; it is no test of absolute velocity.
  The two spectra of a pair share one noise realization, and the 0 km/s point of each star is zero to rounding (3e-10 km/s) by construction.
  The shift results were computed again after the variance of an interpolated flux was corrected.
- The thresholds hold for sky fibers of the legacy program and its plates that carry no BADSKYFIBER flag. They count real uncatalogued light as a false
  answer, so they are strict: a class refused for a small gain may still be right.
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

## Other objects

| Object | Holds today | How | Next step |
| --- | --- | --- | --- |
| Optical f_lambda with inverse variance (SDSS legacy) | yes | the tested case | run BOSS spectra, not tried here |
| Optical surveys on a linear wavelength grid | after resampling | the record demands 1e-4 dex | move the grid check into the redshift layer |
| Reflectance of small bodies | yes, in a record of its own | `reflectance.py` names the solar analog and the normalization wavelength ([record types](../spectra-record-types/README.md)) | see the limits there |
| X-ray | counts by channel, read from OGIP files; the response gives the channel energies alone | `ogip.py` reads the files, `counts.py` fits a line and a continuum with the W and Cash statistics ([record types](../spectra-record-types/README.md)) | fold the model through the response |
| Radio lines | yes, in a record of its own | `radio.py` requires rest frequency, velocity convention and frame ([radio lines](../spectra-radio/README.md)) | see the limits there |
| Pulsars | no | time series and folded profiles, not spectra | a separate time-domain record |

## Rerun

specutils is not among the pins; the tests skip without it. `SITE` and `DATA` are directories outside the checkout.

```sh
uv pip install --target "$SITE" --python "$PYTHON" specutils
export PYTHONPATH="$SITE" OMP_NUM_THREADS=1 GOROROBA_WORKERS=2
"$PYTHON" scripts/spectra_sdss.py fetch --data "$DATA" --split held_out
"$PYTHON" scripts/spectra_sdss.py evaluate --data "$DATA" --out held_out.json
```

For the sky and repeats run, whose files take 1.5 GB with the earlier ones:

```sh
STUDY=docs/evidence/spectra-layers/sky_and_repeats.py
for STAGE in calibration test; do
    "$PYTHON" "$STUDY" fetch --stage "$STAGE" --data "$DATA"
    "$PYTHON" "$STUDY" scan --stage "$STAGE" --data "$DATA"
done
"$PYTHON" "$STUDY" calibrate
"$PYTHON" "$STUDY" evaluate
```

`calibrate` and `evaluate` read `fits-calibration.tsv` and `fits-test.tsv` alone; a test replays both. `mask_development.py` writes
`mask-development.json`.

The run without flagged fibers needs those files for `facts` and 1,400 fresh ones:

```sh
STUDY=docs/evidence/spectra-layers/unflagged_sky.py
"$PYTHON" "$STUDY" facts --data "$DATA"
"$PYTHON" "$STUDY" calibrate
"$PYTHON" "$STUDY" fetch --data "$DATA"
"$PYTHON" "$STUDY" scan --data "$DATA"
"$PYTHON" "$STUDY" evaluate
"$PYTHON" "$STUDY" ship
```

`file-facts.tsv` gives the position and photometric object of every earlier file, science and offset sets among them, so a test can show from the
tables alone that no science object serves two sets; 13 science files name no object, and there the position decides. `fresh-facts.tsv`, from the action
`fresh-facts`, does the same for the fresh files. `calibrate` and `evaluate` read `file-facts.tsv` and `fits-unflagged.tsv`.

The quasar pairs need 800 files. The SDSS servers leave many connections unanswered; `fetch` skips the files it holds, so repeat it until it ends:

```sh
STUDY=docs/evidence/spectra-layers/quasar_pairs.py
until "$PYTHON" "$STUDY" fetch --data "$DATA"; do sleep 5; done
"$PYTHON" "$STUDY" scan --data "$DATA"
"$PYTHON" "$STUDY" evaluate
"$PYTHON" "$STUDY" ship
```

The first run used Python 3.14.7, specutils 2.5.0, astropy 8.0.3, NumPy 2.5.4 and SciPy 1.18.1. The downloads take about
21 MB.
