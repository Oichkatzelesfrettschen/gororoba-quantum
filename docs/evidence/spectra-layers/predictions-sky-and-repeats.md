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

## Addendum: sky fibers that the survey flags

Written after the run above, and before any file or catalog row that it names is read. `unflagged_sky.py` holds its rules. The
predictions above stand as they are, and the first thresholds and answers stay on record in
[sky-calibration.json](sky-calibration.json) and [sky-and-repeats.json](sky-and-repeats.json).

**The flag.** Bit 7 of the pixel masks, BADSKYFIBER, reads "Sky fiber shows extreme residuals" in the survey's
[bit table](https://www.sdss4.org/dr17/algorithms/bitmasks/). The reduction code sets it in
[extract_object.pro](https://github.com/sdss/idlspec2d/blob/master/pro/spec2d/extract_object.pro) for fibers of its sky list alone, when the
median squared residual after sky subtraction exceeds twice the variance, and then subtracts the sky again without them. So the survey judges the
fiber unfit to serve as sky; the bit does not say why. The code read is the present master branch, not the
version that reduced these plates.

**What was known.**

- Of 5,200 sky files read, 7 carry the bit in the `or_mask` and 2 of those in the `and_mask`; all 7 are calibration
  fibers. None of 3,580 other files carries it ([file-facts.tsv](file-facts.tsv)).
- The calibration fibers without it give the thresholds 48.8 for a star, 136.7 for a galaxy and 154.5 for a quasar, against 163.3, 178.9 and 213.5. With only
  the `and_mask` read, the quasar threshold stays at 213.5.
- The lower thresholds give a class to 5 of the first 1000 test fibers, where the old ones give 2. That count sits on the
  limit, so a failed test is a real possibility.
- On the first low-signal files they name 98 stars, 96 galaxies and 88 quasars right, against 86, 90 and 85, and
  give 7 quasars another class, against 6.
- A count by plate shows 1806 legacy plates with sky fibers. 36 of them, with 1152 sky fibers, hold no file read so far.

**Rules.**

- A sky fiber leaves the calibration if any pixel of its `or_mask` carries the bit. The coadded spectrum still holds the
  exposure that was judged bad, so one exposure is enough. Nothing else about the spectrum counts.
- A calibration fiber within 2 arcsec of a fiber of the first test leaves too; there is one.
- The threshold rule is unchanged: at most 2 calibration fibers for each class, never under 24. The result is
  `unflagged-calibration.json`. Offsets, scale and floor keep their values, since the repeat pairs tested those.
- Fresh sky: every sky fiber of the 36 plates that passes the earlier catalog rule, without the one in five by `specObjID`, which would leave too few.
  A fiber within 2 arcsec of an earlier sky fiber is dropped, and one fiber a position stays. Flagged fibers stay in the set and are counted.
- Fresh low signal: the next 100 of each class in the hash order of the first selection, whose first 100 must come back.
  No object read before serves again.
- The new thresholds enter the analyzer only if the fresh fibers given a class are at most 0.005 of the fibers without the flag, and also at
  most 0.005 of all fibers. Otherwise the first ones stay.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| Q, legacy sky fibers with the bit, in the catalog's `anyOrMask` | 0.05 to 0.3 percent; none among other fibers; the column agrees with every file read | outside, any other fiber, or one file that differs |
| R, fresh sky fibers given a class by the new thresholds | at most 0.005 of those without the flag and of all; about 2.4 expected of 1,077 | more, which keeps the first thresholds |
| S, fresh low signal, class right by the new thresholds | at least 92 stars, 89 galaxies and 80 quasars of 100 | fewer in a class |
| T, fresh low signal, another class | at most 3 stars, 3 galaxies and 12 quasars | more in a class |
| U, right classes gained over the first thresholds | at least 8 of 300 | fewer |

If each class wins its own fibers and fibers are independent, R fails by chance in 6 of 100 runs. Fibers of one plate share its
sky subtraction, and 36 plates are few, so the true chance is larger by an amount not known here.
