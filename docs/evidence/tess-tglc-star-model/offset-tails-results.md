# Results: scaling gains contrast on two held-out arrays, and the bias part of the hypothesis is refuted

Scored against [PREDICTIONS-offset-tails.md](PREDICTIONS-offset-tails.md), committed with
[offset_scatter_calibration.py](offset_scatter_calibration.py) at 10f883a10 (2026-12-31T02:23:59Z). Records:
[offset-scatter-calibration/](offset-scatter-calibration/). Evidence class: measured on retained arrays, scored against
a committed prediction; the calibration is synthetic. Two things came after the verdicts and touch neither the rule nor
the records of the two arrays: a correction of the true ratios in `calibrate.json`, which changed its bias and rate
columns and left its error ratios as they were, and the exploratory record `explore.json`.

## Verdict

**Refuted as stated.** ED138 sector 104 holds and sector 12 fails, and one failure refutes the hypothesis by the
committed rule. Sector 12 fails in part 4 alone: the jackknife bias of the contrast is larger with the standard
deviation than with the median distance.

| Part | sector 12 | sector 104 |
|---|---|---|
| 1. kurtosis, none to scaled | 2.95 to 2.25: lower | 3.94 to 2.80: lower |
| 2. 95th percentile over scatter, none to scaled | 2.30 to 1.55: lower | 2.58 to 1.94: lower |
| 3. log contrast, scaled over drop | 0.48 +- 0.15: wins | 0.71 +- 0.20: wins |
| 3. log contrast, scaled over the median of all shifts | 1.08 +- 0.26: wins | 0.72 +- 0.21: wins |
| 4. mean size of the bias, median distance against standard deviation | 0.17 against 0.25: **wrong order** | 0.32 against 0.07 |
| verdict | **fails** | holds |

## Predictions

| Quantity | sector 12 | sector 104 |
|---|---|---|
| kurtosis, none | 2.95 outside 3.0 to 7.0: **fails** | 3.94 in 3.0 to 8.0: holds |
| kurtosis, scaled | 2.25 in 2.2 to 3.3: holds | 2.80 in 2.2 to 3.3: holds |
| log contrast scaled / none | 0.99 in 0.4 to 1.1: holds | 0.69 in 0.3 to 1.0: holds |
| log contrast scaled / drop | 0.48 in 0.1 to 0.7: holds | 0.71 in 0.3 to 1.0: holds |
| log contrast scaled / shifts | 1.08 in 0.4 to 1.2: holds | 0.72 in 0.3 to 1.0: holds |
| jackknife error of these | 0.26, 0.15, 0.26, two of them above 0.08 to 0.22: **fails** | 0.18 to 0.21: holds |
| verdict | "holds" predicted: **fails** | "holds" predicted: holds |

## Reading

- **Scaling wins its contrast in both arrays.** With the standard deviation as scatter it beats no remedy, "drop" and the
  shifted control at two errors in both. The offset standard deviation falls from 6.25 to 1.58 in sector 12 and from
  5.79 to 2.15 in sector 104.
- **The shorter tails are measured in both arrays,** in each of the two measures.
- **The bias does not belong to the median distance.** In sector 12 the estimate is -0.27 to -0.20 with the standard
  deviation.
- **The bias of sector 12 comes from the scale factors (exploratory).** The factors of a side come from the tracks of the
  other side, and leaving a block out takes up to 12 of those 42 tracks away. With the factors held at their full-set
  values the three estimates fall to -0.05 to -0.04, with the half turn as the shifted control in place of the median of
  all shifts. Normal arrays with the shape of sector 12 give a mean of -0.09 over the
  three ratios with a scatter of 0.07, and none of 400 reaches the measured -0.26. So the mechanism is measured, and
  normal noise with the modeled correlations does not explain its size.
- **The bias of the published ratios is not explained by the modeled normal noise (exploratory).** The three ratios of
  "scaled" in the three scored fields read 0.16 to 0.53 with the median distance. On normal arrays each of these
  estimates scatters by 0.25 to 0.31 around a mean of -0.04 to 0.00. The mean over the three ratios of a field is reached in 11, 4 and 4 percent of the arrays (sectors 39, 66 and
  73). Taken as independent fields that is 0.0002 jointly, for a quantity chosen after it was seen, in a model without the
  properties listed under Limits. Two of the fields are of one body. The cause is open.
- **"drop" gains in sector 12 and not in sector 104** (0.51 +- 0.16 and -0.02 +- 0.03). The heavy bin of
  sector 104 sits before the gap, where "drop" does not reach.

## What the calibration adds to the published verdict

The registered rule on 2010 WD81 sector 73 and ED138 sectors 39 and 66 read "undecided" with the median distance. Its
jackknife error is 1.29 to 1.60 times the true standard deviation on arrays that match those fields, so its ties are
conservative: 2 to 6 percent of the arrays leave the truth by more than two errors. With the error divided by its
factor 9 to 12 percent do, as expected of an error from seven blocks (9 percent for Student's t with six degrees of
freedom). The factors needed for a win were 1.21 in sector 73 and 1.79 in sector 66. The first lies below the
measured range and the second above it, so a corrected error gives one "best" field, and the overall verdict
stays "undecided". The corrected error also takes "drop" over no remedy in sector 66 across two errors (0.31 +- 0.20 to
+- 0.15), a ratio outside the rule. The registered verdict stands.

## Limits

- The calibration draws normal noise with a second-order autoregression across the tracks and a first-order one across
  the bins. It matches the track correlation at lags 1 and 4 to 0.05 and takes the scatter of each bin as true. It
  says nothing about longer tails.
- The arrays differ from the measured ones in four further ways. The scatter of one side is 0.65 to 1.74 times that of
  the other. Giving each side its own scatter moves the error over the true deviation to 1.26 to 1.67 with the median
  distance and to 0.92 to 1.23 with the standard deviation. The other three are not modeled: at lag 4 single bins
  correlate by -0.02 to -0.12 and their sum by up to -0.43, so tracks and bins do not separate and few bins hold a
  common offset component; at lags 8, 10 and 12 the measured correlation is up to 0.19, 0.24 and 0.22 in size and up to
  0.28 from that of the arrays; and bins have medians other than zero, which may also couple the two sides.
- The calibration covers the registered half-turn control. The control of the held-out rule, the median over all shifts,
  has no calibration of its own.
- The endless-track ratio takes the median depth of the 84 tracks over the scatter of the mixture of their normal laws.
- Both arrays belong to one body, and other studies of this directory had read them. They have no four-sample rule.
- The contrast is that of a source of the fit's own kernel at fixed pixel variance and background. It does not meet the
  star model.
- Computed with Python 3.14 and NumPy on one AMD Ryzen 5 5600X3D host. No other processor has replayed the records.

## Replay

```sh
cd docs/evidence/tess-tglc-star-model
R=offset-scatter-calibration
"$PYTHON" -B offset_scatter_calibration.py --self-test
"$PYTHON" -B offset_scatter_calibration.py calibrate --check $R/calibrate.json
"$PYTHON" -B offset_scatter_calibration.py explore --check $R/explore.json
for F in ed138-12-gls ed138-104-gls; do "$PYTHON" -B offset_scatter_calibration.py heldout $F --check $R/$F.json; done
```

The calibration takes 3.5 minutes of processor time and the exploratory record 11, or 35 s and 1 min 49 s with six workers.
