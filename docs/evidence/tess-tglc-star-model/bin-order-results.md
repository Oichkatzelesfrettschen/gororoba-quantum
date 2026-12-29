# Results: block nulls hold their level, and the offset scatter sits at the segment edges

Scored against [PREDICTIONS-bin-order.md](PREDICTIONS-bin-order.md), committed with [bin_order.py](bin_order.py) at
d09dcb203 (2026-12-29, 02:04 UTC) before `bin_order.py heldout` read ED138 sectors 12 and 104. Records:
[bin-order/spent.json](bin-order/spent.json) (five spent fields, exploratory),
[bin-order/heldout.json](bin-order/heldout.json) (the two sectors, written once) and
[bin-order/edges.json](bin-order/edges.json) (all seven fields, written after the held-out run, exploratory). The
script enumerates or convolves every null and draws no random number.

## Held-out sectors, blocks of 8 bins

| Quantity | Sector 12 | Sector 104 |
|---|---:|---:|
| bins, segments | 123; 61, 8, 54 | 164; 88, 76 |
| blocks | 14 | 20 |
| single-bin scatter over null | 1.89 | 1.62 |
| block scatter over null | 0.93 | 1.09 |
| false alarms: sign, exchange (of 84), contrast (of 42) | 2, 5, 3 | 7, 6, 7 |
| exchange null, forward z and p | 3.94, 1.8e-6 | 13.73, below 1e-12 |
| sign null, forward z and p | 2.64, 3.7e-4 | 2.18, 2.9e-6 |
| contrast z and p | 2.41, 1.8e-4 | 2.11, 4.8e-6 |
| reverse upper p: sign, exchange | 0.83, 0.90 | 0.77, 0.71 |
| leading component: share, largest bins at an edge | 0.358, 10 of 10 | 0.692, 7 of 10 |
| offset scatter with and without the component | 5.65, 3.68 | 4.63, 3.60 |
| forward score with and without the component | 4.56, 6.36 | 15.62, 10.68 |
| common part of the ten bins after each gap; control range | -0.98 and -1.02; -0.31 to 1.35 | -0.02; -0.34 to 0.33 |

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| BO-1: ratios in 1.8 to 2.6 and 0.9 to 1.3; false alarms at most 9, 9 and 5 | sector 12 inside every limit; sector 104 has a single-bin ratio of 1.62 and 7 contrast pairs | holds in sector 12, fails in sector 104 |
| BO-2: exchange z in 3.2 to 5.5 (p at most 0.02) and 10.9 to 18.7 (p at most 1e-6) | 3.94 and 13.73 | holds |
| BO-3: sign z in 2.0 to 3.8 (p at most 0.01) and 2.8 to 4.5 (p at most 0.001) | 2.64; 2.18 with p 2.9e-6 | holds in sector 12, fails in sector 104 on z |
| BO-4: contrast z in 2.4 to 4.0, p at most 0.005 | 2.41; 2.11 with p 4.8e-6 | holds in sector 12, fails in sector 104 on z |
| BO-5: reverse upper p at least 0.05 under both nulls | 0.71 to 0.90 | holds |
| Exchange z of sector 104 above sector 12 | 13.73 above 3.94 | holds |
| EC-1: at least 7 of the 10 largest bins at an edge | 10 and 7 | holds |
| EC-2: offset scatter falls by 25 and 15 percent; sector 12 forward at least 5.0 | 35 and 22 percent; 6.36 | holds |
| EC-3: no window after a gap with a common part outside its controls and of size 1.0 | sector 12, second gap: -1.02 against -0.31 to 1.35 | fails in sector 12 |
| Share of a bias | neither sector has a bias | no test |

## False-alarm level of the nulls

Over the seven fields at blocks of 8 bins, the offset tracks with a two-sided p at or below 0.05 number 2 to 9 of 84
under the sign null (median 5) and 4 to 9 of 84 under the exchange null (median 5), against an expected 4.2. The
contrast gives 2 to 7 of 42 pairs against 2.1. Both block nulls run near twice their nominal level at worst. Single-bin signs understate the offset scatter 1.62 to 2.39 times; blocks of 8 bins bring the
ratio to 0.93 to 1.20.

The sign null and the contrast do not rank detections. A source enters its own null variance, z is bounded by the
square root of the block count, and their z stays between 2.1 and 3.8 for scores from 2.5 to 15.6. Their p reads
how many blocks agree in sign. The exchange null ranks: its z is 0.77 to 1.15 of the published score in all seven
fields.

## Order of the 2010 WD81 scores (spent fields, exploratory)

| Reading | Sector 19 | Sector 59 | Sector 73 | Order |
|---|---:|---:|---:|---|
| published inverse-variance score | 5.17 | 2.49 | 3.36 | 19, 73, 59 |
| exchange z | 3.99 | 2.25 | 3.24 | 19, 73, 59 |
| sign z | 3.79 | 2.19 | 2.32 | 19, 73, 59 |
| contrast z | 3.70 | 2.88 | 2.75 | 19, 59, 73 |
| score without the leading component | 9.70 | 3.91 | 5.74 | 19, 73, 59 |
| score from the bins away from an edge | 11.83 | 7.79 | 6.72 | 19, 59, 73 |

The forward scores keep their order under both block nulls. The exchange p is 0.0093, 0.011 and 0.0020: the block
distributions of the offset tracks have heavy tails, so p falls more slowly than z suggests.

## Reading

**One bin carries a third of the sector 104 score.** The failures of BO-1, BO-3 and BO-4 in sector 104 share a
cause, read after the run. The last bin before the orbit gap holds 25.78 of the forward track's raw S/N of 72.23, and
its neighbor 3.38. The sign z of a sum that one block dominates is near 2 whatever the other blocks do, while p
stays at 3 of 2^20 sign vectors because nearly every block is positive. The forward track loads the leading
component at -25.94 against a spread of 2.97 over the offset tracks. This answers the question that
[gls-robust-results.md](gls-robust-results.md) leaves open under RB-5b: the Huber score (13.17) lies below the
inverse-variance score (15.62) because it holds that bin down. hypothesis: the bin has fewer than four background
samples on one side, the defect that [gls-gap-results.md](gls-gap-results.md) removes from ED138 sector 66.
Falsifier: a `gls-gap` run of sector 104 keeps the bin with its weight.

**The offset scatter sits at the segment edges.** In all seven fields the leading singular component of the offset
shares is a run of bins beside the start or the end of a segment: 8, 10, 10, 10 and 9 of its 10 largest bins in the
spent fields, 10 and 7 in the held-out ones. The bins within 12 of an edge are 27 to 46 percent of the bins and hold
0.78 to 1.05 of the variance of the offset S/N; the variance of the remaining bins is 1.37 to 5.94 against 16.8 to
183.7 for all bins. Sector 59 is the case where the loadings of that component have a mean far from zero (the offset
median moves from -12.71 to -0.02 without it). In the other six fields the loadings average near zero and the
component widens the scatter alone.

**After a gap the common part is negative where it is not zero.** It reads -12.71 (sector 59), -0.53 (ED138 66),
-0.98 and -1.02 (ED138 12) and within 0.2 of zero in the other four fields. EC-3 predicted none in the held-out
sectors and fails by 0.02 on its size limit. The failure supports the gap-distance reading on a sector whose bins
were unread, at a twelfth of the size of sector 59.

**Scores from the bins away from an edge** (written after the run, exploratory): 11.83, 7.79 and 6.72 for 2010 WD81
in sectors 19, 59 and 73, against 5.17, 2.49 and 3.36 from all bins and 9.89, 5.89 and 5.42 under Huber. Han et
al. (arXiv:2611.18452) publish 10.1 to 10.3, 9.7 to 10.6 and 8.8 to 9.5. ED138 gives 12.85, 12.86, 3.29 and 11.78 in
sectors 39, 66, 12 and 104. Sector 12 falls from 4.56 to 3.29: 18.70 of its forward S/N of 26.36 lies in edge bins,
which are 46 percent of its bins, and its reverse track holds -7.47 there. The edge cut was fixed before the
held-out run and this score was defined after it, so no detection is claimed from it.

hypothesis (from the predictions, EC-1 holds): the background of the GLS fit takes its samples at lags of 1.5 to 5.0
days, so a residual that changes within a day passes into the amplitudes; near a segment edge the star model leaves
a residual image for about a day, and each track crosses it with its own loading. The component is one time profile
times one loading per track, which is the form of a cotrending basis vector over an ensemble of light curves. The
additions here are its place at the segment edges and its mean loading as the bias of sector 59.

## Limits

- Sectors 12 and 104 had published scores and track tables before this record, and an outside reader had computed
  per-bin medians of both. The thresholds used none of the reader's numbers.
- EC-1 holds at its limit in sector 104 (7 of 10), and edge bins are 46 percent of the bins of sector 12, where a
  run of ten bins lands at an edge by chance about half the time.
- The share of a bias has no test: no retained field outside sector 59 has an offset bias. The pixel cause of the
  edge residual (pointing, scattered light or the star model) needs the cutouts and is not read here.
- The offset tracks overlap in pixels, so the false-alarm counts are correlated and their binomial band is too
  narrow.
- A score that drops the component or the edge bins is a new estimator. A choice between estimators after the scores
  are seen inflates the chosen one; a test needs a prediction on sectors that no GLS run has read.
- Prior work to read, identifiers resolved in OpenAlex and pages not opened: ensemble detrending of light curves
  (doi:10.1111/j.1365-2966.2004.08585.x, doi:10.1086/667697), block resampling of dependent series
  (doi:10.1214/aos/1176347265) and sign flipping within exchangeability blocks (doi:10.1016/j.neuroimage.2014.01.060).

## Replay

```sh
"$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py --self-test
"$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py spent --check
"$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py heldout --check
"$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py edges --check
```

Evidence class: measured on retained arrays; the held-out sectors scored against a committed prediction, the rest
exploratory.
