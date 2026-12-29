# Results: block nulls hold their level, and the offset scatter sits at the segment edges

Scored against [PREDICTIONS-bin-order.md](PREDICTIONS-bin-order.md), committed with [bin_order.py](bin_order.py) at
d09dcb203 (2026-12-29, 02:04 UTC) before `bin_order.py heldout` read ED138 sectors 12 and 104. The first
`spent.json` is the file of d09dcb203 and the first `heldout.json` that of 005acd3b6; the calibration table of the
prediction quotes the first `spent.json`. Records:
[bin-order/spent.json](bin-order/spent.json) (five spent fields, exploratory),
[bin-order/heldout.json](bin-order/heldout.json) (the two sectors) and
[bin-order/edges.json](bin-order/edges.json) (the seven fields and ten runs of the spent fields under other
settings, written after the held-out run, exploratory). The script enumerates or convolves every null and draws no
random number.

The records were written again after a reader of the first version found three defects in the script: an exchange
tail that could fall below the truth beside a cell boundary or below the pool, a tolerance of the sign tail wide
enough to count sign vectors short of the track's sum, and bins that a track lacks entering medians as zeros. A second reader found two stale values in this page and a chance rate that counted runs across gaps. In
`heldout.json` one printed value moved (the exchange p of sector 12, from 1.8e-6 to 1.9e-6) and each window gained
its part inside the segment. In `spent.json` the sign false alarms moved from 5 to 6 in sector 59 and from 5 to 4
in ED138 sector 39, with five tail values in the last digit. No verdict changed.

## Held-out sectors, blocks of 8 bins

| Quantity | Sector 12 | Sector 104 |
|---|---:|---:|
| bins, segments | 123; 61, 8, 54 | 164; 88, 76 |
| blocks | 14 | 20 |
| single-bin scatter over null | 1.89 | 1.62 |
| block scatter over null | 0.93 | 1.09 |
| false alarms: sign, exchange (of 84), contrast (of 42) | 2, 5, 3 | 7, 6, 7 |
| exchange null, forward z and p | 3.94, 1.9e-6 | 13.73, at the floor of 1e-12 |
| sign null, forward z and p | 2.64, 3.7e-4 | 2.18, 2.9e-6 |
| contrast z and p | 2.41, 1.8e-4 | 2.11, 4.8e-6 |
| reverse upper p: sign, exchange | 0.83, 0.90 | 0.77, 0.71 |
| leading component: share, largest bins at an edge | 0.358, 10 of 10 | 0.692, 7 of 10 |
| offset scatter with and without the component | 5.65, 3.68 | 4.63, 3.60 |
| forward score with and without the component | 4.56, 6.36 | 15.62, 10.68 |
| common part of the ten bins after each gap; control range | -0.98 and -1.02; -0.31 to 1.35 | -0.02; -0.34 to 0.33 |
| the same inside the segment after the gap | -0.70 (8 bins) and -1.02 | -0.02 |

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
under the sign null (median 5) and 4 to 9 of 84 under the exchange null (median 5), against an expected 4.2: up to
2.1 times the nominal level. The contrast gives 2 to 7 of 42 pairs against 2.1, up to 3.3 times nominal, in sector
104. Single-bin signs understate the offset scatter 1.62 to 2.39 times; blocks of 8 bins bring the ratio to 0.93 to
1.20.

The sign tails list every sign vector, and a sum within 1e-12 of the L1 norm of the track's sum counts as reaching
it. The counts carry the level, and the assumptions behind the nulls do not hold exactly. The sign null takes block
sums as symmetric about zero and the exchange null takes blocks as independent. The reader measured correlations of
up to 0.56 between the blocks of a field across its tracks and skewed block sums (reader's figures, not replayed
here). The pairs (k, k + 42) of the contrast share pixels with their neighbors.

The Walsh high-sequency statistic of [gls-walsh-results.md](gls-walsh-results.md) reads the bin order and is not
scored here; the permutation statement covers the inverse-variance and Huber scores.

The sign null and the contrast do not rank detections. A source enters its own null variance, z is bounded by the
square root of the block count, and their z stays between 2.1 and 3.8 for scores from 2.5 to 15.6. Their p reads
how many blocks agree in sign.

The exchange z restates the published calibration and adds no evidence on the forward track. Both subtract a
center of the 84 offset sums from the track's sum; the published score divides by the scatter of those sums and the
exchange z by the root of their summed block variances. Their ratio, 0.77 to 1.15 in the seven fields, measures the
covariance between blocks of the offset tracks, and BO-2 tested that ratio. The new quantity of the exchange null is
its tail p.

## Order of the 2010 WD81 scores (spent fields, exploratory)

| Reading | Sector 19 | Sector 59 | Sector 73 | Order |
|---|---:|---:|---:|---|
| published inverse-variance score | 5.17 | 2.49 | 3.36 | 19, 73, 59 |
| exchange z | 3.99 | 2.25 | 3.24 | 19, 73, 59 |
| sign z | 3.79 | 2.19 | 2.32 | 19, 73, 59 |
| contrast z | 3.70 | 2.88 | 2.75 | 19, 59, 73 |
| score without the leading component | 9.70 | 3.91 | 5.74 | 19, 73, 59 |
| score from the bins away from an edge | 11.83 | 7.79 | 6.72 | 19, 59, 73 |

The forward scores keep their order (19, 73, 59) under the sign null and the exchange null. Under the contrast
sectors 59 and 73 change places (2.88 against 2.75), as they do under the Huber estimate. The exchange p is 0.0094, 0.011 and 0.0021: the block
distributions of the offset tracks have heavy tails, so p falls more slowly than z suggests.

## Reading

**One bin carries a third of the sector 104 score.** The failures of BO-1, BO-3 and BO-4 in sector 104 share a
cause, read after the run. The last bin before the orbit gap holds 25.78 of the forward track's raw S/N of 72.23 and
0.666 of the squares of the offset shares. Without that bin the single-bin ratio is 2.16, the sign z 3.74, the
contrast z 3.57 and the contrast false alarms 5 of 42, each inside its predicted range (`edges.json`,
`heaviest_offset_bin`). The sign z of a sum that one block dominates is near 2 whatever the other blocks do, while
its p stays near the floor because nearly every block is positive. The forward track loads the leading component at
25.94 against a spread of 2.97 over the offset tracks. This answers the question that
[gls-robust-results.md](gls-robust-results.md) leaves open under RB-5b: the Huber score (13.17) lies below the
inverse-variance score (15.62) because it holds that bin down (two readers find a Huber weight of 0.0079 for it, and
13.99 against 13.46 for the two scores without the bin; neither is replayed here).

A first reading, that the bin has fewer than four background samples on one side, is contradicted: 28 bin times lie
1.5 to 5.0 days before it and 21 after it. Bin times are not valid background samples of each pixel, so a `gls-gap`
run of sector 104 is the test. Its S/N is 207.6 on the forward track and reaches 153.8 on the offset tracks
(median magnitude 9.7; `edges.json`, `bin_snr`), so the residual of that bin is large across the patch. hypothesis: a residual of the whole
frame at the end of the orbit. Falsifier: the star-subtracted frames at that time show no excess over their
neighbors; the test needs the cutouts.

**The offset scatter sits at the segment edges.** In all seven fields the leading singular component of the offset
shares lies beside the start or the end of a segment: 0.949 to 1.000 of its squares fall in the bins within 12 of an
edge, which are 27 to 46 percent of the bins. It is a run of about ten bins in six fields and one bin in sector 104
(0.96 of the squares). The count that EC-1 fixed is the weaker reading: 8, 10, 10, 10 and 9
of the 10 largest bins in the spent fields, 10 and 7 in the held-out ones, where a run of ten bins inside one
segment holds seven edge bins by chance at 0.25 of the positions in sector 12 and 0.16 in sector 104. The edge bins hold 0.78 to 1.05 of the
variance of the offset S/N (above 1 in sector 12, where the sums of edge bins and of the rest correlate negatively);
the variance of the remaining bins is 1.37 to 5.94 against 16.8 to 183.7 for all bins. The four-sample rule and the
3.0 day lag limit leave it in place: the edge bins hold 0.77 to 0.96 and 0.62 to 0.92 of the variance in the ten
runs under those settings, and sector 59 keeps its component. One component is the largest part and not the whole:
without it the edge bins still hold 0.36 to 0.89 of the variance that remains. Sector 59 is the case where the loadings of that component have a mean far from zero (the offset
median moves from -12.71 to -0.02 without it). In the other six fields the loadings average near zero and the
component widens the scatter alone.

**After a gap the common part leaves its control range in four fields of seven.** It reads -12.71 (sector 59),
-0.53 (ED138 66), -0.98 and -1.02 (ED138 12) and +0.19 against controls of -0.46 to 0.15 (sector 73); it stays
inside the controls in sectors 19, 39 and 104. EC-3 predicted none in the held-out
sectors and fails by 0.02 on its size limit, at the second gap. The first window of sector 12 follows a segment of 8
bins and takes 2 bins of the next; inside its segment it reads -0.70. Read after the run, the failure of EC-3 agrees
with the gap-distance reading on a sector whose bins were unread, at a twelfth of the size of sector 59; a failed
prediction is no test of the reading it now seems to favor.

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
additions here are its place at the segment edges and its mean loading as the bias of sector 59 (-4.96 against a
spread of 4.96, with the profile's largest entry taken positive). Both settings above keep the minimum lag of 1.5
days, so neither tests the hypothesis; a run with a shorter minimum lag does.

A second explanation fits EC-1 as well. An edge bin lies within 12 bins of an edge, which is the minimum lag of 1.5
days, so its background on that side comes from across the gap or does not exist. The heaviest offset bin has 2, 3,
9 and 6 bin times in the lags on one side in sector 73 and in ED138 sectors 39, 66 and 12 (28 on the other), and 28
and 28, 28 and 28, and 28 and 21 in sectors 19, 59 and 104 (`edges.json`, `bin_times_in_the_lags`). The edge excess
can therefore be a one-sided background of the fit, a transient of the instrument, or both by field, and EC-1 does
not separate them.

## Limits

- Sectors 12 and 104 had published scores and track tables before this record, and an outside reader had computed
  per-bin medians of both. The thresholds used none of the reader's numbers.
- EC-1 holds at its limit in sector 104 (7 of 10), where one bin holds the component and the other largest bins
  carry almost none of it. Random runs of ten bins pass EC-1 in both sectors at about 0.04 (0.25 times 0.16). The
  share of the component's squares in edge bins was defined after the run.
- A loading has the sign of its singular vector; the script takes the profile's largest entry as positive. The
  prediction record quotes -4.96 for sector 59 under the same convention.
- Printed values are rounded to two or three digits. The reader names two values that lie within 2e-4 of a rounding
  boundary, so a different linear-algebra library may move a last digit and fail `--check`.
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

Review record: [reconciliation](../../archive/reviews/bin-order/reconciliation.md) and its
[brief](../../archive/reviews/bin-order/brief.md).

Evidence class: measured on retained arrays; the held-out sectors scored against a committed prediction, the rest
exploratory.
