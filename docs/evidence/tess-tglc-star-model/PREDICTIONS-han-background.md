# Prediction: the Han et al. (2026) background on the stage 3 selection data

Committed before any of its variants runs, and before the results of
[PREDICTIONS-decorrelated-background.md](PREDICTIONS-decorrelated-background.md) are read; that record keeps its
bytes and its decision rule, and the variants below join its comparison under the same data and metric.

## Prior work

T. Han, J. Audenaert, A. Shporer, D. Muthukrishna and G. R. Ricker, "Eleven Trans-Neptunian Objects and Eight Candidates
Discovered by TESS", arXiv 2611.18452v1 (CC BY 4.0), Section 2.1 to 2.3, search the TESS archive with the same star
model (TGLC) and 3 hr bins, and then: subtract from each pixel its temporal median over the bins 1.5 to 3 days earlier
and later; apply spatial high-pass filtering and column-median subtraction; weight by inverse variance; discard bins
dominated by scattered light; and normalize the S/N by the scatter of random paths in the field, then within 50
pixels (local S/N, typically 0.84 of the field value). Their Table 2 lists TESS TNO-2 (2010 WD81 in this repository's
[forced recovery](tno2-forced-recovery.md)) in sector 19, camera 1 CCD 4, found blind at local S/N 10.1 with flux
0.81 +- 0.08 e/s at r = 57.8 au.

The paper names no kernel size for the spatial high-pass; the sizes below are this record's choice.

## Variants (each followed by the stage 2 matched filter and Huber score)

- V4: the residual of `clean_cube` with a window of 1.5 to 3 days, then per bin the median of each column of the
  square subtracted, then a 15 by 15 pixel box median subtracted, then the per-pixel variance of the selection record.
- V4w: V4 with the stage 2 window of 1.5 to 5 days (isolates the window change).

## Data, metric and decision

The cores, injections, null and metric of the decorrelated-background record, unchanged: cores 4,1, 1,6, 6,6 and 3,3,
time-reversed, 16 injected tracks per core at 1.43 e/s, the fixed-trial null at 40 and 80 au, the median injected
significance (forced - m) / s. The selection rule of that record applies over the union of its variants and these.

## Predictions

- PH-1: V4 has fixed-trial width s of at most 1.5 on every core.
- PH-2: V4's metric is at least 1.4 times V0's.
- PH-3: V4w differs from V4 by less than 10 percent in metric (the window length is a second-order term).

## Regression check (not blind)

2010 WD81's forced score on its Horizons track in core 1,6 under the selected variant, normalized by the forward
fixed-trial scatter of its own core, against Han's local S/N of 10.1. The forward cube and WD81's score have been seen,
so the check informs and decides nothing.
