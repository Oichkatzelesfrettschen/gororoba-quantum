# Results: scaling gains contrast on two held-out arrays, and the bias part of the hypothesis is refuted

Scored against [PREDICTIONS-offset-tails.md](PREDICTIONS-offset-tails.md), committed with
[offset_scatter_calibration.py](offset_scatter_calibration.py) at 10f883a10 (2026-12-31T02:23:59Z). Records:
[offset-scatter-calibration/](offset-scatter-calibration/). Evidence class: measured on retained arrays, scored against
a committed prediction; the calibration is synthetic.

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
| jackknife error of these | 0.26, 0.15, 0.26 leave 0.08 to 0.22: **fails** | 0.18 to 0.21: holds |
| verdict | "holds" predicted: **fails** | "holds" predicted: holds |

## Reading

- **Scaling wins its contrast in both arrays.** With the standard deviation as scatter it beats no remedy, "drop" and the
  shifted control at two errors in both. The offset standard deviation falls from 6.25 to 1.58 in sector 12 and from
  5.79 to 2.15 in sector 104.
- **The shorter tails are measured in both arrays,** in each of the two measures.
- **The bias does not belong to the median distance.** In sector 12 the estimate is -0.27 to -0.20 with the standard
  deviation. On the normal arrays of the three scored fields it scatters by 0.036 to 0.068 for these ratios around a
  mean of -0.05 to -0.02. An estimate of -0.2 lies outside that. hypothesis: the scale factors of a side come from
  the few tracks of the other side, and leaving a block out changes them more in this array. The next check
  draws arrays with the shape of sector 12.
- **The bias of the published ratios is what noise gives.** The three scored fields read 0.16 to 0.53 with the median
  distance. On normal arrays that estimate scatters by 0.25 to 0.31 around a true bias of -0.05 to -0.02.
  The nine readings share their tracks within a field, so they are not nine independent signs.
- **"drop" gains in sector 12 and not in sector 104** (0.51 +- 0.16 and -0.02 +- 0.03). The heavy bin of
  sector 104 sits before the gap, where "drop" does not reach.

## What the calibration adds to the published verdict

The registered rule on 2010 WD81 sector 73 and ED138 sectors 39 and 66 read "undecided" with the median distance. Its
jackknife error is 1.29 to 1.60 times the true standard deviation on arrays that match those fields, so its ties are
conservative. The factors needed for a win were 1.21 in sector 73 and 1.79 in sector 66. The first lies below the
measured range and the second above it, so a corrected error gives one "best" field, and the overall verdict
stays "undecided". The registered verdict stands.

## Limits

- The calibration draws normal noise with a second-order autoregression across the tracks and a first-order one across
  the bins. It matches the track correlation at lags 1 and 4 to 0.05 and takes the scatter of each bin as true. It
  says nothing about longer tails, and it does not carry the common offset component that few bins hold.
- The endless-track ratio takes the median depth over the scatter of the median track.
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
for F in ed138-12-gls ed138-104-gls; do "$PYTHON" -B offset_scatter_calibration.py heldout $F --check $R/$F.json; done
```
