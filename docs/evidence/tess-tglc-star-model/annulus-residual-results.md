# Results: the annulus residual does not carry the sector 59 offset bias

Scored against [PREDICTIONS-annulus-residual.md](PREDICTIONS-annulus-residual.md), committed with
[annulus_residual.py](annulus_residual.py) at 393f8f809 before any annulus or core value was computed. The run used
237b06338, which adds one blank line to the script, on the compute workstation (2026-12-22, 21:03 to 21:15 UTC, under
`a5-run` with a 16 GB cap and 8 workers). In all three sectors the recomputed amplitudes and variances equal the
retained `gls-gap.npz` with a relative difference of 0. The test is not blind to the reading listed under "What is
already known" in the predictions.

## Measurements

Tables, one row per track: [annulus-19.tsv](annulus-residual/annulus-19.tsv),
[annulus-59.tsv](annulus-residual/annulus-59.tsv), [annulus-73.tsv](annulus-residual/annulus-73.tsv). The values
below are medians over the 84 offset tracks; b and h are in the predictions' notation.

| Sector | offset amplitude | h | b predicted | b measured | core median | offset S/N, before and after removing the annulus level |
|---|---:|---:|---:|---:|---:|---|
| 19 | -0.028 | 5.58 | (control, below 0.031) | +0.023 | +0.018 | -0.51 to -13.55 |
| 59 | -0.818 | 6.52 | +0.125 (0.063 to 0.251) | +0.022 | +0.034 | -13.11 to -24.38 |
| 73 | -0.075 | 6.07 | (control, below 0.031) | -0.086 | -0.123 | -0.81 to -22.90 |

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| AR-1: sector 59 b within a factor of two of +0.818 / h | +0.022, 0.18 of the predicted 0.125 | fails |
| AR-2: removing the annulus level halves the sector 59 offset S/N magnitude | the magnitude rises from 13.11 to 24.38 | fails |
| AR-3: sectors 19 and 73 have absolute b below 0.031 | 0.023 and 0.086 | fails for sector 73 |

The constant-residual hypothesis is refuted for the pedestal form, the one form in which an annulus level reaches the
amplitude; a level common to core and annulus cancels in the fit by construction.

## Reading

Sector 59 has the same median annulus level as the unbiased sector 19, so the level does not mark the biased sector.
Removing each bin's annulus level moves the median offset amplitude by -0.65, -0.84 and -1.81 in sectors 19, 59 and
73. The shift is h times the level under inverse-variance weights, so that weighted level is negative in every sector
and offsets part of the sector 59 bias where the hypothesis needs it to supply the bias. The removal also drives the
unbiased sectors to large negative S/N, so it is a diagnostic and no correction.

The cause of the sector 59 offset bias stays open. Hypothesis: it sits in a minority of bins that the Huber estimate
down-weights (offset median -0.25 against -12.71 under the inverse-variance mean in the earlier retained bins). A
test names those bins' property (variance, gap distance or core excess) before reading it.

Evidence class: measured on retained inputs, scored against a committed prediction.
