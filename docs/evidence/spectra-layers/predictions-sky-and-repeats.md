# Predictions: good pixels, thresholds on empty sky and redshift errors

Written before any file or catalog row named here is read. `sky_and_repeats.py` holds every rule below as code and
is committed with this file. The 380 files of the two earlier runs are open, so they serve development only.

## What is fixed now

- **Mask.** A pixel is dropped for a fatal bit in the `and_mask` (NOPLUG, FULLREJECT, NOSKY, NODATA, COMBINEREJ), for
  BADSKYCHI or REDMONSTER in the `or_mask` with two neighbors on each side, or for an inverse variance of zero.
  Every other bit warns and keeps its pixel, BRIGHTSKY among them ([mask-development.json](mask-development.json)).
- **Decision.** The class with the largest gain in chi-square answers if that gain reaches the threshold of that class
  and beats the second class by 9. A best class under its own threshold leaves the spectrum undecided.
- **Sky.** 4000 calibration and 1000 test sky fibers of the legacy program, in hash order of `specObjID` from the rows
  with `specObjID % 5 = 0`. Plates divisible by 3 serve the test alone, so no plate serves both. A fiber is
  dropped when the photometric catalog holds a primary object within 10 arcsec, whatever its brightness, or holds none within
  60 arcsec, which reads as missing imaging. No fiber is removed after its spectrum is read.
- **Thresholds.** For each class, the least value that gives the class to at most 2 of the 4000 calibration fibers, and
  never under 24. The limit of the test is 5 of 1000. If the classes win separate fibers, the count above the third
  largest value of each follows a negative binomial law, with 2.2 expected and a 4 percent chance of more than 5.
- **Science files.** `zwarning = 0`, primary spectra, none read before. Low signal is `snMedian` under 3 a pixel and
  ordinary is 3 or more. For the test, 100 of each class at each level; for the template offsets, 400 stars, 100 galaxies and
  100 quasars of ordinary signal, with the 180 earlier science files. If the catalog holds fewer, all of them serve.
- **Offsets.** The median velocity difference from the survey of each template with 3 or more spectra. Its error is
  1.2533 S / sqrt(n), with S the larger of the template's own and the class's pooled scatter. A template
  without an offset keeps its redshift and adds the root mean square offset of its class to the error.
- **Pairs.** Two legacy spectra of one photometric object, within 1 arcsec, on different plates or dates, with `zwarning
  = 0` and one survey class; one pair an object, different plates first, then hash order. Of the ranked pairs, every
  second one tests: 200 star, 200 galaxy and 150 quasar pairs in each half, fewer if the catalog holds fewer.
- **Error model.** Error squared is (scale x scan error)^2 + floor^2 + (offset error)^2, scale and floor by class. The
  calibration pairs fix both by the largest likelihood of a normal law with a tenth of the pairs five times as wide. The offset
  error leaves the difference of two spectra that share a template. A pair with an undecided member, another class or no
  scan error is counted apart.

## Order

1. This file and the code are committed and pushed; then the catalog rows are read and committed.
2. The calibration files are read, and `calibration.json` of the analyzer is committed and pushed. Until then it holds
   provisional values from the development files.
3. The test files are read once.

## Predictions

| Item | Prediction | Counts against it |
| --- | --- | --- |
| I, share of the new test files with under 2,500 good pixels | from 8 to 20 percent under the old mask to at most 1 percent | a share that does not fall, or stays above 1 percent |
| J, test sky fibers given a class | at most 5 of 1000 | 6 or more |
| K, ordinary signal, class right | at least 85 of 100 stars, 95 of 100 galaxies, 80 of 100 quasars; redshift within 0.003 (1 + z) for as many | fewer |
| L, low signal, class right | stars 30 to 80, galaxies 40 to 90, quasars 20 to 70 of 100; most misses undecided, at most 5 of 100 of each class given another class | a count outside its range, or more than 5 |
| M, star pairs of the test half within one combined error | 55 to 80 percent | outside |
| N, the same for galaxy pairs | 55 to 80 percent | outside |
| O, the same for quasar pairs | 55 to 80 percent, reported whatever it is | outside |
| P, scan errors alone, without offset and floor, on the star pairs | under 50 percent within one error | 50 percent or more, which would show that the old errors were fair |

A perfect error model puts 68 percent of the differences within one error; with 200 pairs it leaves the window of M in fewer
than one of a thousand runs.

## Expected weak points

- The catalog rule removed none of the strongest development fibers, so faint uncatalogued sources raise the
  thresholds; the quasar one may pass 100, which costs faint quasars.
- The survey's class and redshift come from the same pixels, and `zwarning = 0` keeps the spectra it was sure of.
- Two spectra of one object share its mismatch with a template. Their difference tests the error that changes between
  observations and not the absolute velocity.
