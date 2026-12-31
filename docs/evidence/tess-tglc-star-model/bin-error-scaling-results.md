# Results: scaling is not shown to stay the best outside the CCD that chose it

Scored against [PREDICTIONS-bin-error-scaling.md](PREDICTIONS-bin-error-scaling.md), committed with
[bin_error_scaling.py](bin_error_scaling.py) at 3263af82e (2026-12-30T18:20:21Z); the records follow in a later commit.
Records: [bin-error-scaling/](bin-error-scaling/). Evidence class: measured on retained arrays, scored against a
committed prediction. Every passage marked exploratory was made after the run and carries no verdict. The script has
since gained input checks and two exploratory commands; the treatments, statistics and verdict rule are unchanged, and
the records of the run replay byte for byte.

## Verdict

**Undecided.** All three fields read "tie", so no field separates scaling from the other treatments by the committed
rule, and none shows another treatment beating it. The prediction said "holds": it fails.

The contrast C = F sqrt(sum 1/var) / s is the S/N that a constant source adds to a track, over the offset scatter s.
Each cell gives the offset median, the offset scatter in brackets and C over that of "none".

| Treatment | 2010 WD81 sector 73 | ED138 sector 39 | ED138 sector 66 |
|---|---|---|---|
| none | -0.81 (3.85) 1 | -1.26 (2.63) 1 | -0.85 (5.32) 1 |
| drop | -0.70 (3.97) 0.89 | -1.49 (3.16) 0.82 | 0.43 (3.76) 1.37 |
| scaled | -0.88 (2.15) 1.51 | -0.30 (2.30) 0.95 | -0.37 (2.29) 1.66 |
| shifted (control) | -0.84 (3.60) 0.96 | -0.80 (2.62) 0.86 | -0.01 (3.34) 1.19 |

Log contrast ratios, with their jackknife standard errors:

| Ratio | sector 73 | ED138 39 | ED138 66 |
|---|---|---|---|
| scaled / none | 0.41 +- 0.25 (tie) | -0.05 +- 0.31 (tie) | 0.51 +- 0.24 (wins) |
| scaled / drop | 0.53 +- 0.25 (wins) | 0.16 +- 0.42 (tie) | 0.20 +- 0.27 (tie) |
| scaled / shifted | 0.45 +- 0.22 (wins, at the bound) | 0.11 +- 0.31 (tie) | 0.33 +- 0.30 (tie) |
| drop / none | -0.12 +- 0.11 (tie) | -0.20 +- 0.17 (tie) | 0.31 +- 0.20 (tie) |

## Predictions

| Prediction | sector 73 | ED138 39 | ED138 66 |
|---|---|---|---|
| scatter, drop | 3.97 in 3.0 to 4.3: holds | 3.16 outside 2.3 to 2.9: **fails** | 3.76 in 3.0 to 4.8: holds |
| scatter, scaled | 2.15 in 1.2 to 2.4: holds | 2.30 outside 1.4 to 2.2: **fails** | 2.29 in 1.8 to 3.0: holds |
| scatter, shifted | 3.60 in 3.0 to 5.0: holds | 2.62 in 2.0 to 3.2: holds | 3.34 outside 4.0 to 6.5: **fails** |
| contrast, drop | 0.89 in 0.85 to 1.10: holds | 0.82 outside 0.90 to 1.15: **fails** | 1.37 in 1.05 to 1.7: holds |
| contrast, scaled | 1.51 in 1.4 to 2.8: holds | 0.95 outside 1.05 to 1.7: **fails** | 1.66 in 1.5 to 2.8: holds |
| contrast, shifted | 0.96 in 0.6 to 1.05: holds | 0.86 in 0.7 to 1.15: holds | 1.19 outside 0.6 to 1.05: **fails** |
| field verdict | "best" predicted, "tie": **fails** | "tie": holds | "best" predicted, "tie": **fails** |
| offset median under 2 | holds | holds | holds |

## Reading

- **The point estimates favor scaling over "drop" in all three fields, and over "none" in two.** In ED138 sector 39
  its contrast is 0.95 of that of "none": the offset scatter falls to 0.88 and the raised errors cost the source a
  factor of 0.83 in S/N. In sectors 73 and 66 the cost is 0.84 and 0.71 and the scatter falls to 0.56 and 0.43.
- **The control does not reach scaling in any field**, and it beats it nowhere. Only in sector 73 is the difference
  two standard errors.
- **The registered control of sector 66 is aliased** (exploratory). Its tie keeps this field from
  "best", since "scaled" beats "none" there and no treatment lies above it. An aliased control makes that tie weak
  evidence against scaling; the section on that control gives the measurement. The registered verdict stands.
- **Sector 73 has something to gain despite its low background after the gap.** "drop" leaves its scatter where it was
  and "scaled" cuts it to 0.56. This agrees with the published edge reading, that its excess sits at the sector start.
  The contrast over "none" stays at 1.7 standard errors.
- **Seven blocks resolve little.** A log ratio needs 0.45 to 0.84 to pass two standard errors in the comparisons with
  "scaled", a contrast ratio of 1.6 to 2.3. The rule of the prediction record reads that as "tie", not as equality.
  The 84 tracks of one field hold few independent readings; more fields, not more resampling, would decide this.

## Exploratory: the shifted control of sector 66

Numbers of this section and the next two come from [bin-error-scaling/explore.json](bin-error-scaling/explore.json).

The prediction record compares only the windows at the start and after the gap. A shift of 68 in 136 bins also puts the
factors of bins 125 to 135, the sector end, on bins 57 to 67, and those of bins 0 to 3 on bins 68 to 71. Bins 57 to 71
follow the gap. The square roots of the factors moved there run from 1.08 to 2.64 over the three groups of tracks,
against 2.83 to 6.36 for the true ones. A factor on the variance divides a bin's weight, so a square root of 1.7
leaves about a third of the weight.

- Over all 135 nonzero shifts the offset scatter has a median of 4.19, and the contrast over "none" a median of 0.95.
  The registered shift gives 3.34.
- The shifts that give 3.34 or less are 1 to 12, 17, 18, 21, 68, 69 and 126 to 135. Apart from 68 and 69, each lies
  within 21 bins of the zero shift.
- With the moved factors set to one on bins 57 to 66, the scatter at shift 68 is 4.49. On bins 57 to 71 it is 4.72,
  and the contrast over "none" is 0.89.
- At the quarter shifts, 34 and 102, the log ratio of "scaled" over "shifted" is 0.52 +- 0.18 and 0.75 +- 0.30. These
  two shifts were chosen after the verdicts.

## Exploratory: what linearity in the flux assumes

The prediction record says that "The amplitude of a bin is linear in the pixels, so a source of constant flux F adds F
to the amplitude of each bin and leaves its variance" and that "The identity is exact for a source of the fit's own
kernel". These sentences hold only at fixed pixel variance and background. The photometry estimates both from pixels that the source's wings reach. On the planted source of
sector 59 (F = 0.91, no remedy, 14280 offset bins):

- every offset bin changes its variance, by at most 2.0 percent;
- in 521 bins the change of amplitude is more than 0.01 from F, and the largest departure is 3.91;
- the factors of "scaled" recomputed while every track carries its own source differ from those without a source by up
  to 113 percent, on the factors that one side of the path lends the other.

The calibration of the prediction record applies the factors of the bare tracks to both, so it does not test that last
step. Its median of 1.000 over the tracks stands. The contrast is a statement about the fit at fixed weights, not a
prediction of the S/N that a source in the pixels reaches.

## Exploratory: the jackknife error on synthetic tracks

[bin-error-scaling/jackknife-calibration.json](bin-error-scaling/jackknife-calibration.json) draws 400 arrays of 86
tracks and 120 bins per case, with normal noise, a first-order autoregression across the tracks and,
where loud, ten bins of 12 times the scatter. It compares the mean jackknife error with the standard deviation of the
log ratio over the arrays, for the four ratios. The seed is value 50002, index 3 of the retained QRNG draw
`docs/evidence/anu_qrng/draw-2026-12-28T183353Z.json`, listed in `docs/evidence/qrng_seeds/allocations.json`.

| Track correlation | Loud windows | Mean error over standard deviation | Rate beyond two errors of the mean |
|---|---|---|---|
| 0 | none | 1.56 to 1.92 | 0.007 to 0.030 |
| 0.6 | none | 1.48 to 2.22 | 0.000 to 0.025 |
| 0.6 | bins 20 and 60 | 1.18 to 1.31 | 0.040 to 0.065 |
| 0.85 | bins 20 and 60 | 1.12 to 1.18 | 0.048 to 0.068 |

In these cases the error is too large, by a factor of 1.12 to 2.22. The measured rate beyond two errors is 0.000
to 0.068. For independent normal blocks the reference would be Student's distribution with six degrees of freedom,
which lies beyond two errors at a rate of 0.092, against 0.046 for the normal. The blocks here are neither, so the rule
of two errors has no nominal rate. If the fields share the sign of this error, the registered ties are conservative:
2010 WD81 sector 73 reads 0.41 +- 0.25 for "scaled" over "none". The verdict depends on that error. If the true
errors are smaller by a common factor k, sector 73 reads "best" from k = 1.21, sector 66 from k = 1.79, and the overall
verdict becomes "holds" from 1.79. That lies inside the synthetic range and above its loud cases, 1.12 to 1.31. The mean jackknife bias of the synthetic log ratios lies within
0.032 of zero. The model does not match the fields: the offset S/N of neighboring tracks without a remedy correlates at
0.58 to 0.66 at lag 1 and -0.43 to -0.26 at lag 4. The prediction record quotes 0.71 to 0.95 between neighbors;
[strap or scatter results](strap-or-scatter-results.md) gives that range for window scores, a different quantity. A
first-order autoregression has no negative correlation. The calibration does not rescore a field.

## Exploratory: offset tails under scaling

hypothesis: "scaled" shortens the tails of the offset S/N, which a scatter built on the median distance from the median
does not register, and the positive jackknife bias of the registered ratios belongs to that scale.

| Field | Kurtosis, none to scaled | 95th percentile over scatter, none to scaled | Log contrast ratio scaled / none, standard deviation as scatter |
|---|---|---|---|
| 2010 WD81 sector 73 | 6.17 to 2.73 | 2.23 to 1.95 | 0.58 +- 0.15 |
| ED138 sector 39 | 4.53 to 2.78 | 2.58 to 1.95 | 0.16 +- 0.15 |
| ED138 sector 66 | 2.96 to 2.53 | 1.98 to 1.66 | 0.69 +- 0.17 |

The percentile is that of the distance of the offset S/N from its median. With the standard deviation as the scatter,
the jackknife bias of the nine comparisons with "scaled" runs from -0.16 to 0.00, against 0.16 to 0.53 with the median
distance. Read by the registered rule, these ratios would call sectors 73 and 66 "best" and sector 39 "tie", which is
"holds" in place of "undecided". No synthetic case calibrates the jackknife error of this scatter, and the scatter was
chosen after the verdicts, so none is read as a win.

Falsifier: on held-out arrays, "scaled" does not lower the kurtosis or the 95th percentile against "none", or its
contrast with the standard deviation as scatter does not exceed that of "drop" and of the median over all shifts of the
control, or the jackknife bias there is no smaller with the standard deviation than with the median distance. The kurtosis,
the percentile and the bias compare as numbers. The contrast is read by the rule of two errors, `against` in the script,
and `shifted_row` takes the standard deviation as its spread. Held-out test, not run: `gls-bins/ed138-12-gls.npz` and `gls-bins/ed138-104-gls.npz`, with the prediction
committed before either is scored. Other studies of this directory have read both arrays, so they are held out from
this statistic only. Outcome, 2026-12-31: [offset tails results](offset-tails-results.md). The tails shorten and the
contrast wins in both arrays; the part on the bias fails in sector 12, which refutes the hypothesis as stated. The same
page calibrates the jackknife error at the measured correlations of lags 1 and 4.

## Exploratory: forward and reverse tracks of every gls-gap array

[bin-error-scaling/rescore.json](bin-error-scaling/rescore.json) adds 2010 WD81 sectors 19 and 59. Each cell gives the
S/N over the offset scatter, forward then reverse, without subtracting the offset median. The record also gives the
score less that median, which under "none" is the published calibrated score.

| Array | none | drop | scaled | shifted |
|---|---|---|---|---|
| 2010 WD81 sector 19 | 4.34, -0.19 | 4.19, -0.13 | 10.48, -0.79 | 5.03, -0.16 |
| 2010 WD81 sector 59 | 1.19, -0.11 | 5.19, 0.33 | 7.34, -0.34 | 2.47, -0.11 |
| 2010 WD81 sector 73 | 3.44, -0.22 | 2.70, -0.68 | 6.21, 0.85 | 3.14, -0.41 |
| ED138 sector 39 | 11.46, -1.87 | 9.53, -1.60 | 10.69, -1.03 | 10.64, -1.47 |
| ED138 sector 66 | 8.06, 0.53 | 12.34, 1.00 | 14.92, 1.33 | 9.94, 0.44 |

These are scores of bodies whose orbits are known, on arrays that had been scored before, so none is a detection. The
forward S/N of sector 73 is 13.35 under "scaled" against 13.26 under "none", while the depth of its offset tracks falls
to 0.84; in ED138 sector 39 the two fall alike (0.82 and 0.83). hypothesis: in sector 73 the raised errors sit on bins
that add little to the forward sum. A score ratio therefore mixes the noise with where the body's flux lies, and the
contrast above is the statistic that carries the verdict.

## Limits

- Three fields, two bodies, one instrument. The offset tracks overlap in pixels.
- The contrast is that of a source of the fit's own kernel with constant flux, at fixed pixel variance and background.
  It does not meet the star model.
- Blocks of 12 are not all adjacent: the fourth straddles the forward track.
- In all nine comparisons with "scaled", the mean of the seven replicates lies 0.03 to 0.09 above the full-sample
  log ratio, a jackknife bias estimate of 6 times that, 0.16 to 0.53, toward a smaller ratio. The record applies no
  bias correction. With the estimate subtracted, the log ratios become 0.00, -0.01 and -0.23 over "drop" and 0.25, -0.49
  and 0.05 over "none" (sectors 73, 39, 66), so the lead of scaling in the point estimates is no larger than this
  estimate. The next check draws synthetic tracks with the measured correlations at lags 1 and 4. The synthetic cases show no such bias, and with the standard deviation as scatter the estimate on the
  three fields is -0.16 to 0.00 (exploratory, above).
- The records were computed with Python 3.14.7 and NumPy 2.5.4 on an AMD Ryzen 5 5600X3D. No other processor has
  replayed them.
- The rule was fixed before the run; no threshold moved after it.

## Replay

```sh
cd docs/evidence/tess-tglc-star-model
R=bin-error-scaling
"$PYTHON" -B bin_error_scaling.py --self-test
"$PYTHON" -B bin_error_scaling.py calibrate --check $R/calibrate.json
for F in tno2-73-gls-gap ed138-39-gls-gap ed138-66-gls-gap; do "$PYTHON" -B bin_error_scaling.py field $F --check $R/$F.json; done
"$PYTHON" -B bin_error_scaling.py overall $R --check $R/overall.json
"$PYTHON" -B bin_error_scaling.py rescore --check $R/rescore.json
"$PYTHON" -B bin_error_scaling.py explore --check $R/explore.json
"$PYTHON" -B bin_error_scaling.py jackknife-calibration --check $R/jackknife-calibration.json
```
