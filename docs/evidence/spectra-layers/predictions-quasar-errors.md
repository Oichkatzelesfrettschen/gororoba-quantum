# Predictions: the stated redshift error of quasars

Written before any catalog row or file of the fresh pairs is read. `quasar_pairs.py` holds the rules and is committed with this
file. `select` and `fetch` refuse to run unless both are in HEAD as they stand. The 297 pairs and the offsets and science quasars
of the earlier runs are open and serve development only.

## What fails in the present error

On the 150 test pairs 53.3 percent lie within one stated error ([README](README.md)). Three parts add up to that.

- **Two templates.** 4 of 19 pairs whose spectra take different quasar templates lie within one error, and 11 of 36 over both halves.
  The part that two templates do not share is the error of each template's zero point, 12 to 96 km/s. The scatter of a quasar
  against its template, 97.1 km/s (`scatter_kms` of [sky-calibration.json](sky-calibration.json)), is measured there and enters no error.
  On one spectrum, the velocities of templates spDR2-029 and spDR2-032 differ with a robust spread of 143 km/s (824 opened spectra).
- **The law.** The constants are those of the largest likelihood of a normal law with a tenth of the pairs five times as wide.
  The stated error is its core width, and that law puts 63.0 percent within it, not 68.
- **One half is low.** On one-template pairs the present error holds 87 of 130 calibration pairs and 76 of 131 test pairs,
  62.5 percent of the two together.

## The model

A spectrum states two parts from its own scan.

- The part that differs between two spectra of a quasar is 1.84 x scan error x sqrt(misfit). The misfit is the chi-square per
  degree of freedom of cubic plus best quasar template over the pixels that the template covers. A template that does not fit makes
  the curvature of chi-square too small an error by that root.
- The part that two spectra share when one template fits both is the template's offset error and 97.1 km/s in quadrature. It enters a
  pair difference only when the templates differ.

97.1 comes from the offsets set and is not fitted to pairs. 1.84 is the least factor that puts 68.27 percent of the 297 opened
pair differences within one stated error. The redshift, its offset and the class rule do not change. The stated error is a
68 percent half width. It is not the sigma of a normal law: about 89 percent of pairs lie within two of them, where a normal law has 95.

Three comparators stand beside it, on the same pairs: `old`, the present error; `inflated`, 2.48 x scan error with the present
shared part, which is a bigger constant and nothing else; `constant`, 2.23 x scan error with the new shared part, which leaves out
the misfit alone. 2.48 and 2.23 are solved as 1.84 is.

## Where the model is uneven

One-template opened pairs within one stated error, percent, from `one_template_strata` of the `develop` record. A pair's misfit
is the geometric mean of those of its two spectra; its gain is the lower chi-square gain of the two.

| Cut | Pairs | new | old | constant | Median miss, km/s |
| --- | --- | --- | --- | --- | --- |
| misfit under 1.18 | 59 | 58 | 58 | 64 | 70 |
| misfit 1.18 to 1.335 | 59 | 70 | 63 | 73 | 66 |
| misfit 1.335 to 1.72 | 73 | 78 | 73 | 77 | 46 |
| misfit 1.72 and above | 70 | 73 | 56 | 61 | 21 |
| redshift under 0.8 | 74 | 84 | 74 | 78 | 15 |
| redshift 0.8 to 1.6 | 91 | 66 | 62 | 67 | 75 |
| redshift 1.6 to 2.4 | 67 | 60 | 52 | 61 | 67 |
| redshift 2.4 and above | 29 | 72 | 59 | 69 | 39 |
| lower signal under 4 | 32 | 69 | 63 | 69 | 59 |
| lower signal 4 to 8 | 79 | 67 | 61 | 67 | 57 |
| lower signal 8 to 16 | 118 | 72 | 64 | 72 | 35 |
| lower signal 16 and above | 32 | 72 | 59 | 63 | 22 |
| gain under 1500 | 33 | 58 | 55 | 58 | 79 |
| gain 1500 to 4000 | 103 | 67 | 58 | 69 | 70 |
| gain 4000 and above | 125 | 76 | 68 | 72 | 21 |

- `new` holds least where the misfit is near 1 and where the gain is low. There its part is about the old one,
  1.84 x sqrt(1.1) against 1.9, and the misses are the largest. So sqrt(misfit) is not the whole dependence of the error on a
  spectrum: the total comes to 68 with low-misfit pairs under it and high-misfit pairs over it.
- The miss falls as signal and gain rise, and every model states a smaller error there.
- Below z = 0.8, where [O III] and H-beta are in the band, the median miss is 15 km/s. From 0.8 to 2.4, where the strong lines are
  broad, it is 67 to 75. No term of the model reads which lines are in the band.

## Choice among candidates

`quasar_pairs.py develop` gives these from the opened pairs, with five folds by the hash of the object. The rule was fixed before the
scores: the largest held-out log likelihood under the law above, with 62 to 74 percent within one error and at least 83 within two,
and more constants only for a gain above 2. Coverage is that of the 68 percent half width of the law.

| Candidate, part that differs | Within one, two errors, percent | Log likelihood | Median error, km/s |
| --- | --- | --- | --- |
| present error, not refitted | 58.6, 83.2 | -1817.6 | 69.9 |
| scan error x constant, floor (bigger constant) | 73.7, 90.9 | -1804.2 | 104.4 |
| the same, with 97.1 km/s for two templates | 74.1, 91.9 | -1800.2 | 102.3 |
| half width of the peak 25 below it | 78.1, 94.9 | -1803.3 | 109.1 |
| scan error and the chi-square weighted spread of the scan | 75.4, 93.9 | -1802.1 | 107.5 |
| scan error x sqrt(misfit) | 73.4, 91.6 | -1792.2 | 97.0 |
| scan error and the chi-square weighted spread over templates, added | 74.4, 91.9 | -1802.7 | 102.3 |
| that spread as the part for two templates, without 97.1 | 73.1, 90.6 | -1804.3 | 103.3 |

The two spread-over-templates rows test little: the spread is under 1 km/s for 84 percent of spectra, because one template wins
by a large gain, and the fit sets its factor to 0 where it is added.

The misfit candidate wins by that rule. Its constant was then set by the 68.27 percent share in place of the law's half width,
a change made after the scores, so these pairs do not test it. With every candidate set the same way the misfit one has the
smallest median error (83.6 km/s held out) and lies ahead of the bigger constant under all of the laws tried (the mixture, a
normal law, Student's t with 3 degrees of freedom). The choice is weak in two ways, both from the same record:

- Its held-out gain over the bigger constant, 12 in log likelihood, has a paired spread of 11, and is -4 without its five best
  pairs (`held_out_misfit_over_constant`).
- With the factor set by the share, the peak-width candidate lies 1.4 ahead of it under the mixture, and under Student's t with
  3 degrees of freedom the peak-width and scan-spread candidates lie about 20 ahead.

Without the 97.1 km/s the same rule for the factor holds 36 percent of the two-template pairs, with it 58, with 150 km/s 72.

## Fresh run

400 quasar pairs: the query and hash order of the first selection, whose 300 pairs must come back first, then the next pairs
whose object and both spectra serve no earlier run and whose position lies more than 2 arcsec from every earlier file. Legacy
program, `zwarning = 0`, both of class QSO. A pair with an undecided member, another class or no scan error is counted apart.
The two spectra of every opened pair lie on different plates; `quasar-pairs-counts.json` counts fresh pairs that share one.
The files are read once. The windows below are two standard errors: that of 400 new pairs and that of the constant, which 297
pairs fixed, in quadrature.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| V, pairs within one stated error | 61 to 76 percent | outside |
| W, within two stated errors | 84 to 93 percent | outside |
| X, one-template pairs within one | 62 to 78 percent | outside |
| Y, two-template pairs within one, about 48 pairs | 40 to 80 percent | outside; fewer than 30 pairs leaves it undecided |
| Z, `old` within one, the control | 51 to 66 percent in all, at most 50 for two templates | outside |
| AA, `new` minus `old`, share within one | at least 5 points | less |
| AB, median stated error of `new` | 70 to 100 km/s, and below that of `inflated` | outside, or not below |
| AC, log likelihood under the mixture, `new` minus `inflated` | above 0 | 0 or less |
| AD, the same, `new` minus `constant` | above 0 | 0 or less |
| AE, single spectra within one error of the survey redshift | `new` 57 to 76 percent, `old` below 40, `inflated` below 50 | outside |
| AF, one-template pairs of misfit under 1.335, within one | `new` 52 to 76 percent | outside |
| AG, the same at 1.335 and above | `new` 65 to 85 percent | outside |

- V and X can pass for a bigger constant too: `inflated` and `constant` are set to the same share. The model is told apart from them
  by Y, AB, AC, AD and AE.
- AC and AD are weak items (`new_over_each_comparator`). From the opened pairs AC expects +12 over 400 pairs with a spread of
  11, so it fails by chance about once in seven runs. AD expects +7 with a spread of 14, so it fails about three runs in ten.
- AF and AG hold the unevenness of the opened pairs, 64 and 76 percent. AF below 55 would mean that low-misfit quasars get too
  small an error, whatever the total says.
- AE is apart from the pairs. The survey's redshift comes from the same pixels with the survey's own templates, and two spectra of a
  pair are not independent. AE tests the shared part, which repeat pairs of one template cannot: it cancels in their difference.
  X tests the part that differs. Y tests both.
- A pass of V to AG does not show the error for a quasar of another survey, of BOSS spectra, or with `zwarning` set.

## Order

1. `quasar_pairs.py` and this file are committed.
2. `select` reads catalog rows; `quasar-pairs-rows.tsv` and `quasar-pairs-counts.json` are committed.
3. `fetch`, `scan` and `evaluate` run once: `quasar-pairs-fits.tsv` and `quasar-pairs.json`.

## Which error the analyzer takes

V and X are windows of `new`; for `constant` the same windows apply to its counts in `quasar-pairs.json`.

- `new` if V, X, AA, AD and AF hold.
- Else `constant` (2.23 x scan error, 97.1 km/s in the shared part) if its shares lie in the windows of V and X.
- Else the present error stays, and the question stays open.
- Y fails for both: the 97.1 km/s term is not taken as measured, and the two-template error stays open.
