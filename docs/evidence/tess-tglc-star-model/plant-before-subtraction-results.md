# A source planted before the star subtraction, sector 59: record of the runs

The predictions and the rule are those of [PREDICTIONS-plant-before-subtraction.md](PREDICTIONS-plant-before-subtraction.md).

**The star model takes 1.2 to 1.3 percent of the source at the median, and up to a third on single tracks. The choice between scaling the bin errors and
dropping the bins after the gap stays undecided, as with the source planted after the subtraction.**

## The first run fails its control, and no verdict is read

The run of 2026-12-31T08:00Z to 09:55Z fails PB-0. The bare table departs from the retained one by up to 3.07 formal errors, on the
same bins, where 0.01 is allowed; the median departure is 0.012. Its frames planted before the subtraction were not read. The two control tables of that run are
kept ([first-run-control.json](plant-before-subtraction/first-run-control.json)).

**Cause: the first of the four tiles was cut one column away.** The run took its tile centers from the WCS of one full frame, the
retained run from a probe cutout. The centers differ by under one arcsecond. `read_field` takes the WCS of the square from tile 0
alone. On the far field tile 0 starts at column 1099, and at 1100 in the cutout that replays the retained table. On the read square, where the
original tile survives, it starts at 939 in place of 940, and the two WCS place the same pixels up to 0.0034 pixels apart. Bin times and
median levels are equal in both.

| Change to the inputs of the far field | Largest departure, formal errors |
|---|---|
| none | 3.0657 |
| star cone about the center of the probe plan | 3.0657 |
| the same, and tile 0 cut at the center of the probe plan | 0.000003 |

The star cone was the first suspect and is refuted: another cone leaves the departure as it was to the last digit.

## What the second run changes

Written 2026-12-31T10:11:49Z, before the second run starts. The folder takes its plan and cone from `tno2_forced_recovery.plan` on the retained
ephemeris, and its tile 0 from that plan. The other three tiles, the script, the predictions and every threshold stay. PB-0 is read first again.

## The second run holds its control, and the verdict is read

The run of 2026-12-31T10:51Z to 12:35Z meets PB-0: both tables equal the retained ones within 0.000003 formal errors, their variances within a part of 0.000003, on the same
bins. The script of the run printed the departure beside a verdict and divided the variances by formal errors too. Since the
review the command refuses a file that misses the control, and it reads amplitudes in formal errors and variances as a part of themselves. Under either form the first run
reads 3.07 or 3.08 and the second under 0.000005.

| Rule | Recovered fraction, 0.91 e/s | 10 to 90 percent of the tracks | Recovered fraction, 9.1 e/s | S/N over scatter, 0.91 e/s | The same, planted after |
|---|---|---|---|---|---|
| none | 0.988 +- 0.001 | 0.920 to 0.995 | 0.988 +- 0.002 | 3.07 | 3.17 |
| drop | 0.987 +- 0.002 | 0.915 to 0.994 | 0.987 +- 0.002 | 6.48 | 6.72 |
| scaled | 0.988 +- 0.002 | 0.905 to 0.995 | 0.988 +- 0.002 | 8.36 | 8.69 |

The log ratio of "scaled" over "none" is 1.00 +- 0.24, a win; that of "scaled" over "drop" is 0.26 +- 0.19, a tie. The verdict is "undecided,
scaled leads".

| Id | Outcome | Reading |
|---|---|---|
| PB-0 | fails in the first run, holds in the second | 3.07 and 0.000003 formal errors |
| PB-1, 0.90 to 1.00 | holds | 0.987 to 0.988 |
| PB-2, rules within 0.03 | holds | 0.0012 |
| PB-3, scaled, drop, none; a win over none | holds | the order and the win |
| PB-4, "tie" with drop | holds | 0.26 +- 0.19 |
| PB-5, fluxes within 0.02 | holds | 0.0006 or less |

## The loss on single tracks (exploratory)

The median hides a tail. Under plain errors 7 of the 84 tracks keep under 0.90 of the source, all at offsets of -9 to -19 pixels, and the
lowest keeps 0.70; under scaled errors the lowest keeps 0.67, and one more, at +41, falls under 0.90. The same tracks lose as much at ten times
the flux, so the loss is a fixed fraction.

**The star model takes it in the wings of bright stars.** `fit_psf` divides each pixel by its flux to the power 1.4. A faint pixel in the outer
part of a bright star's box then has a large weight beside a large model coefficient, and the model bends to whatever lies on it. The leverage of a
pixel, the diagonal of the hat matrix of that fit, measures this ([tail.json](plant-before-subtraction/tail.json), one frame):

| Mean leverage under the center of the patch | Fits | Median part of the source left |
|---|---|---|
| under 0.02 | 12,168 | 0.995 |
| 0.02 to 0.1 | 1,453 | 0.94 |
| 0.1 to 0.3 | 430 | 0.71 |
| 0.3 or more | 229 | 0.48 |

The seven lowest tracks cross the 11 pixel box of the brightest star, of TESS magnitude 8.2 at an offset of -14.2. Inside it they keep 0.22 to 0.54 of the
source, outside it 0.99 or more.

The same linear fit predicts the part left at each place, without a free parameter: the source less what the fit takes of it, read at equal pixel weights.

| Predicted part left | Fits | Predicted, median | Measured, median |
|---|---|---|---|
| under 0.6 | 172 | 0.52 | 0.46 |
| 0.6 to 0.8 | 267 | 0.71 | 0.59 |
| 0.8 to 0.95 | 646 | 0.93 | 0.89 |
| 0.95 or more | 13,195 | 0.998 | 0.995 |

The bins are cut on the prediction, and the leverage and the prediction rest on the same fit, so they are one line of evidence. The two rank together at 0.76, and the medians
of the measured loss are at least as large as predicted, so the fit accounts for most of the loss. It takes somewhat more than predicted. The run weights the pixels of a patch by
their noise and its background changes from bin to bin, and the prediction does neither.

The offset tracks begin 8 pixels from this field's path, so no planted source meets the nearest of the 20 brightest stars to it, of magnitude 8.5 at an offset of 1.8: the closest track passes 6.2 pixels from that star, outside the 11 pixel box. The path is the body's track moved by 160 columns and -20 rows; the body itself crosses the read square. A flux limit from one track on this field needs the loss at the stars it crosses.

## Limits of the result

- The limits fixed beforehand hold: one field, one gap, one kernel, and no smear over the three hours of a bin.
- The tracks lie 0.98 rows apart under 11-row patches, so the 84 fractions are not independent; the errors come from blocks of 12.
- The body's own track lies on the read square and is not planted, so the loss where the body sits is not measured.
- The leverage and the prediction are those of the middle frame without a source; both change with the background.
- The power 1.4 is the default of `fit_cube` in this repository, which every study here passes. Another power moves the leverage and was not tried.

## Record

```sh
cd docs/evidence/tess-tglc-star-model
"$PYTHON" -B plant_before_subtraction.py --self-test
"$PYTHON" -B plant_before_subtraction.py verdict plant-before-subtraction/plants-far1.npz --check plant-before-subtraction/verdict.json
"$PYTHON" -B plant_before_subtraction.py tail plant-before-subtraction/plants-far1.npz plant-before-subtraction/leverage.npz \
  --check plant-before-subtraction/tail.json
"$PYTHON" -B plant_before_subtraction.py control plant-before-subtraction/first-run-control.npz \
  --check plant-before-subtraction/first-run-control.json
```

[inputs.tsv](plant-before-subtraction/inputs.tsv) gives the digests of the inputs of the second run. `leverage FOLDER NPZ` made
`leverage.npz` from them. The probe cutout, the plan and the star cone were made again and have other digests than those of
[strap-or-scatter/inputs.tsv](strap-or-scatter/inputs.tsv), and the table replays from them.
