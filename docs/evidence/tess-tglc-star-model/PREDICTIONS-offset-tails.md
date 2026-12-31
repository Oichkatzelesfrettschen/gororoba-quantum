# Predictions: per-bin error scaling and the tails of the offset scores on two held-out arrays

[bin-error-scaling-results.md](bin-error-scaling-results.md) leaves the hypothesis that "scaled" shortens the tails of
the offset S/N, which a scatter built on the median distance does not register. It names the test: the arrays
`gls-bins/ed138-12-gls.npz` and `gls-bins/ed138-104-gls.npz`. This record and `heldout` of
[offset_scatter_calibration.py](offset_scatter_calibration.py) are committed before either array is scored by it.
Treatments, contrast, blocks and the rule of two errors are those of
[PREDICTIONS-bin-error-scaling.md](PREDICTIONS-bin-error-scaling.md).

## What the error is worth

[offset-scatter-calibration/calibrate.json](offset-scatter-calibration/calibrate.json) draws 400 normal arrays for each
of the three scored fields, with the field's formal variances, missing bins, scatter per bin, track correlation at lags 1
and 4 and correlation of adjacent bins. The log ratio of an endless number of tracks is known there.

| Scatter | Root mean square jackknife error over the true standard deviation | Rate beyond two errors of the truth | Mean bias of the log ratio |
|---|---|---|---|
| median distance | 1.29 to 1.60 | 0.015 to 0.058 | -0.05 to 0.02 |
| standard deviation | 0.94 to 1.11 | 0.083 to 0.152 | -0.04 to 0.01 |

The jackknife error of the standard deviation is right to 11 percent, and its rate beyond two errors is near the 0.092
of Student's distribution with six degrees of freedom. The contrast below uses this scatter. The model is normal, so
it does not say how the error behaves on longer tails.

## Known before

- Published on the pages of this directory: offset scatters without a remedy of 5.65 (sector 12) and 4.63 (sector
  104), median distance; forward scores of 4.57 and 15.62; Huber scores of 6.68 and 13.17; a common offset component that
  a single bin carries in sector 104 and that sits on 7 to 10 edge bins.
- Read for this record: bin times, finite masks and segments. Sector 12 holds 123 bins in segments of 61, 8 and 54;
  sector 104 holds 164 in segments of 88 and 76. Every track holds every bin.
- Not computed before the commit: any scaled, dropped or shifted score, kurtosis, percentile or contrast of the two.
- These arrays have no four-sample rule, unlike the three scored fields ("gls" against "gls-gap").

## Statistic and rule

Each array reads four parts, "scaled" against "none" unless said otherwise.

1. The kurtosis of the 84 offset S/N is lower.
2. The 95th percentile of the distance from the median, over the median-distance scatter, is lower.
3. The contrast with the standard deviation as scatter exceeds that of "drop", and that of the median over every nonzero
   shift of the control. Each reads "wins", "tie" or "loses" at two jackknife errors.
4. The mean size of the jackknife bias over the ratios of "scaled" to "none", "drop" and the shifts is smaller with the
   standard deviation than with the median distance.

An array **fails** when part 1, 2 or 4 has the wrong order or a contrast of part 3 loses. It **holds** when both
contrasts win, and is **undecided** otherwise. The hypothesis is refuted when an array fails and stands when both
hold. Part 4 is weak: on the normal arrays the bias estimate scatters by 0.21 to 0.31 with the median distance and by
0.005 to 0.07 with the standard deviation, so the order it asks for is expected without the hypothesis.

## Predictions

| Quantity | sector 12 | sector 104 |
|---|---|---|
| kurtosis, none | 3.0 to 7.0 | 3.0 to 8.0 |
| kurtosis, scaled | 2.2 to 3.3 | 2.2 to 3.3 |
| log contrast scaled / none | 0.4 to 1.1 | 0.3 to 1.0 |
| log contrast scaled / drop | 0.1 to 0.7 | 0.3 to 1.0 |
| log contrast scaled / shifts | 0.4 to 1.2 | 0.3 to 1.0 |
| jackknife error of these | 0.08 to 0.22 | 0.08 to 0.22 |
| verdict | holds | holds |

The gain over "drop" is larger in sector 104, whose heavy bin sits before the gap, where "drop" does not reach. Each
interval and each verdict is scored on its own.

## Run

```sh
cd docs/evidence/tess-tglc-star-model
R=offset-scatter-calibration
"$PYTHON" -B offset_scatter_calibration.py --self-test
"$PYTHON" -B offset_scatter_calibration.py calibrate --check $R/calibrate.json
for F in ed138-12-gls ed138-104-gls; do "$PYTHON" -B offset_scatter_calibration.py heldout $F --out $R/$F.json; done
```
