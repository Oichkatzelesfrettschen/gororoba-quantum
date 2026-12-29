# Predictions: nulls that keep the bin order, and the leading component of the offset tracks

Committed with [bin_order.py](bin_order.py) and [bin-order/spent.json](bin-order/spent.json) before the script reads
the amplitudes or variances of ED138 sectors 12 and 104 (`gls-bins/ed138-12-gls.npz`, sha256 5ecb7ed7eaca6221, and
`gls-bins/ed138-104-gls.npz`, sha256 38a3b22328f4fcf6). The script loads those two files under the `heldout`
subcommand alone.

## What is already known

The two sectors are partly spent, and the test is not blind to the following.

- Their calibrated scores are published in [gls-robust-results.md](gls-robust-results.md): inverse-variance forward
  4.565 and 15.623, reverse -1.410 and -0.488, offset scatter 5.646 and 4.634; Huber forward 6.681 and 13.168.
- Their track tables (`gls-bins/ed138-12-gls.tsv`, `ed138-104-gls.tsv`) give 123 and 164 bins per track and an
  offset S/N median of 0.59 and -0.17. Neither sector has an offset bias.
- An outside reader of the sign-average record computed per-bin medians of both sectors and a high-sequency mean
  square of sector 104. Its report is not in this repository, and its numbers entered neither this record nor the
  thresholds below.
- Everything in [bin-order/spent.json](bin-order/spent.json) is exploratory: the five spent fields (2010 WD81 in
  sectors 19, 59 and 73, ED138 in sectors 39 and 66) were read freely, and the statistics, the block length and the
  thresholds below were chosen on them.

## Observable

For a track with bin amplitudes a and formal variances v, the share of a bin is c = a w / sqrt(sum w) with w = 1 / v.
The shares of a track sum to its inverse-variance S/N. Bins that no offset track holds are dropped. A segment is a
run of bins without a gap above 0.5 days, and a segment of n bins is cut into n // L blocks of nearly equal size (one
block when n is below L), so no block straddles a gap. L = 8 bins (one day) is the scored length, and L = 16 is
printed beside it.

A track's S/N is a sum over its bins, so a permutation of the bins of one track leaves it unchanged, under the
inverse-variance mean and under the Huber estimate alike. A null that keeps the bin order therefore acts on blocks
in one of three ways:

- Sign null. Each bin loses the median of the 84 offset tracks in that bin (an offset track is left out of its own
  median). The null flips the sign of each block sum B, and all 2^blocks sign vectors are enumerated. z = sum B /
  sqrt(sum B^2); p is the fraction of sign vectors whose sum reaches the track's.
- Exchange null. A composite track draws each block from one of the 84 offset tracks, independently. Its
  distribution is the convolution of the block distributions, computed on a grid of 0.005 with each value rounded
  toward the tail, so p is an upper bound. z uses the composite mean and variance.
- Contrast. The block sums of the forward track less those of the reverse track at the same bins, under the sign
  null. The 42 pairs of offset tracks (k, k + 42) give its false-alarm count.

The false-alarm count of a null is the number of offset tracks (of 84, own track left out of the pool or the median)
or offset pairs (of 42) with a two-sided p at or below 0.05. Under a null that holds its level the expected counts
are 4.2 and 2.1; the offset tracks overlap in pixels, so the binomial band understates the spread.

The leading component is the first right singular vector g of the 84 by bins matrix of offset shares. Its largest
bins are the 10 with the largest |g|. An edge bin lies within 12 bins (1.5 days) of the start or the end of a
segment. Removing the component replaces each track c by c - (c . g) g.

## Calibration on the spent fields (exploratory)

| Field | single-bin scatter over null | L = 8, sign, exchange, pairs: false alarms | forward z: sign, exchange, contrast | leading share | largest bins at an edge | offset scatter, with and without the component | forward score, with and without |
|---|---:|---|---|---:|---:|---|---|
| 2010 WD81, 19 | 2.10 | 9, 5, 3 | 3.79, 3.99, 3.70 | 0.684 | 8 | 3.92, 2.22 | 5.17, 9.70 |
| 2010 WD81, 59 | 2.39 | 5, 6, 4 | 2.19, 2.25, 2.88 | 0.867 | 10 | 12.33, 5.04 | 2.49, 3.91 |
| 2010 WD81, 73 | 2.26 | 5, 5, 3 | 2.32, 3.24, 2.75 | 0.337 | 10 | 4.20, 2.88 | 3.36, 5.74 |
| ED138, 39 | 2.05 | 5, 4, 2 | 3.32, 7.96, 3.28 | 0.347 | 10 | 3.14, 2.65 | 10.08, 11.33 |
| ED138, 66 | 2.33 | 5, 9, 3 | 3.10, 9.91, 2.96 | 0.304 | 9 | 5.19, 3.39 | 8.63, 13.41 |

At L = 8 the scatter of the centered offset sums is 1.01 to 1.20 of the sign null's (0.94 to 1.05 at L = 16). The
exchange z is 0.77 to 1.15 of the published inverse-variance score. The sign and contrast z stay between 2.2 and 3.8
whatever the score, since a source enters its own null variance and z is bounded by the square root of the block
count.

In sector 59 the leading component holds 0.867 of the squares, all of it in the ten bins after the orbit gap, and its
loadings over the tracks have mean -4.96 against a spread of 4.96: the offset median goes from -12.71 to -0.02
without it. In the four fields without a bias the leading component also sits at a segment edge, with loadings near
zero in the mean, and it widens the scatter where sector 59 also shifts the median.

## Predictions

Block nulls (pool row on the order-keeping null), scored at L = 8 in each of the two sectors:

- BO-1, the nulls hold their level: the single-bin scatter over null lies in 1.8 to 2.6; the block value lies in 0.9
  to 1.3; the false-alarm counts are at most 9 of 84 for the sign null, at most 9 of 84 for the exchange null and at
  most 5 of 42 for the contrast. A count above its limit means that null does not hold its level in that field.
- BO-2, exchange null, forward: z in 3.2 to 5.5 with p at or below 0.02 in sector 12, and z in 10.9 to 18.7 with p
  at or below 1e-6 in sector 104 (0.7 to 1.2 of the published scores).
- BO-3, sign null, forward: z in 2.0 to 3.8 with p at or below 0.01 in sector 12, and z in 2.8 to 4.5 with p at or
  below 0.001 in sector 104.
- BO-4, contrast: z in 2.4 to 4.0 with p at or below 0.005 in both sectors.
- BO-5, reverse track: the upper p is at or above 0.05 under the sign null and under the exchange null in both
  sectors.
- The exchange z of sector 104 exceeds that of sector 12. The order of the two sectors under the sign null and the
  contrast is stated without a direction, since both saturate.

Leading component (pool row on the sector 59 offset bias). The property named is the distance of a bin from a
segment edge:

- EC-1: in each sector at least 7 of the 10 largest bins of the leading component are edge bins. Edge bins are 27
  to 43 percent of the bins of the spent fields. Against: fewer than 7 in either sector, which refutes the edge
  property as a general one and leaves the ten bins of sector 59 as a single case.
- EC-2: removing the component lowers the offset scatter by at least 25 percent in sector 12 (5.65 as published)
  and by at least 15 percent in sector 104 (4.63). The forward score of sector 12 without the component is at least
  5.0 (inverse-variance 4.565, Huber 6.681). The forward score of sector 104 is stated without a direction, since
  there the Huber estimate lies below the inverse-variance one.
- EC-3: no window of ten bins after a gap carries a common part both outside its control range and of magnitude at
  least 1.0, in either sector. In sector 59 the same reading gives -12.71 against controls of -0.12 to 0.24.
- Share of a bias: neither sector has an offset bias (medians 0.59 and -0.17), so the share of a bias that the
  component carries has no test here. Sector 59 gives 1.00 of -12.71, read before this record. EC-1 and EC-2 test
  the component on the scatter instead, and the results say so.

hypothesis: the background of the GLS fit takes its samples at lags of 1.5 to 5.0 days, so a residual that changes
within a day passes into the amplitudes. At the start or the end of a segment the pointing and the scattered light
settle within about a day, the star model of the sector leaves a residual image for that time, and every track
crosses it: one time profile times one loading per track. Falsifier: EC-1.

## Command

```sh
"$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py --self-test
"$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py spent --check
"$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py heldout
```

The `heldout` run writes `bin-order/heldout.json` once, from a checkout of the commit that adds this file. A
refuted prediction stays in the results with its numbers.
