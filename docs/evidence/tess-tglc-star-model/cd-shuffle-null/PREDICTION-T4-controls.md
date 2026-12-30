# Prediction: controls that separate the causes of the low shuffle maxima (written 2026-12-22T20:51:30Z, before any control score on the 56 cores is read)

The full T4 run finds the core maxima of the XOR-shuffled stacks below the reversed-pass maximum R_c on 0.714
(unsigned) and 0.723 (signed) of the comparisons, against 0.5 under exchangeability ([result](RESULT-T4-full.md)). The
mean of the paired differences is -0.10 to -0.24 over the eight unit and sign cases, -0.20 on average, with a
standard error near 0.05 each (computed for this record from the scores already read). This record fixes the controls
and their reading.

The searched cube holds 189 bins. The T4 records state 140; every count here is taken at 189. 145 bins carry a score
image (measured on cores 0,1, 5,2 and 7,3).

## Causes settled before the runs

**Stage order: excluded.** The reversed pass reverses the cube before the background stage, a shuffle acts after it. The
background of bin q uses the bins at 1.5 to 3.0 days from it and asks the same support of both sides. At the 189 bin
times the window masks of the reversed axis are the exact mirror of the forward ones, and the closest lag to a window
edge is 1.9e-7 days. The medians and the pixel variance do not depend on bin order. So the background of the reversed
cube is the reversed background on every core; on cores 0,1 and 5,2 the two agree bit for bit. The planned control
"one unit shuffled before the background stage" separates nothing between a shuffle and the reversed pass and is
dropped.

**Time axis: too small to run.** The reversed pass evaluates tracks at the mirrored times 2 t0 - t, a shuffle at the
forward times. The two axes differ by at most 0.084 days at every bin but one; bin 94, beside the orbit gap, differs by
1.44 days. Over 840 trial tracks at each of two cores the integer shifts differ by at most one pixel outside bin 94, on
about a quarter of the bins. The mode flip (finished images reversed on the forward axis) is therefore close to the
reversed pass itself, and it runs as an implementation check on the 8 diagonal cores, unscored.

**Unit 9 already isolates the reordering.** It loses no supported image, stage order is excluded and the axis difference
is small, and it runs low: -0.213 +- 0.053 (unsigned) and -0.192 +- 0.045 (signed). Lost images are not the cause for
that unit. What stays open is how much they add for the units that lose images, and which lags carry the shift.

## What each unit does to the images and lags

| Unit | Supported images lost | Pairs whose label lag differs from the true lag by more than 0.06 days | Pairs at most 0.5 days apart that keep their lag |
|---:|---:|---:|---:|
| reversed pass | 0 | 0 | 1 |
| 9 | 0 | 0.74 | 0.44 |
| 37 | 3 (bins 152, 154, 155) | 0.90 | 0.44 |
| 83 | 45 (bins 128 to 172) | 0.85 | 0.57 |
| 121 | 45 (the same) | 0.83 | 0.45 |
| 127 | 45 (the same) | 0.50 | 0.98 |

Unit 127 does not keep every lag, as the earlier records say. It reverses bins 0 to 127, so the orbit gap between
bins 94 and 95 falls at another place in the label order and half of the pairs carry a wrong lag. It keeps the short lags.

## Runs

V4 background, CCD 3, the 56 off-diagonal cores, one GPU, 224 runs:

- revd37 and revd121: the reversed pass without the original bins that units 37 and 121 leave empty. Units 83, 121 and
  127 leave the same bins empty. Dropping the bins of unit 9 removes no supported image, so that pass equals the
  reversed one.
- cd127 and cds127: unit 127, unsigned and signed. Their diagonal cores were scored by the pilot, these 56 cores were not.

Checks at the diagonal core 3,3 with the edited search, before the set: reverse and cd127 reproduce their retained peak
tables byte for byte, and revd9 reproduces the reversed one.

## Statistic and reading

The shift of a pass against a base is the mean over the 56 cores of its core maximum minus the base's, with the standard
error of that mean. For each unit u the shift splits exactly:

    (shuffle_u - R) = (shuffle_u - reversed pass without u's bins) + (reversed pass without u's bins - R).

The first term is the reordering, the second the lost images.

- carries: the shift is -0.10 or lower (half the mean shuffle shift) and at least 3 standard errors below 0.
- below half size: the shift minus 2 standard errors lies above -0.10.
- unresolved: otherwise.

At a standard error of 0.05, a true shift of -0.20 reads "carries" with probability 0.84 and "below half size" with
probability below 1e-4; a true shift of 0 reads "carries" with probability 0.001 and "below half size" with probability
0.5. At 0.035 the last value is 0.80. Reported beside each shift and unscored: the fraction of cores below the base (sd 0.067 under
independent exchangeable cores), ties, and the fractions on core rows 0 to 3 and 4 to 7 (sd 0.094).

## Predictions

1. Lost images: revd37 - R and revd121 - R do not carry. Against: revd121 - R carries.
2. Reordering: of the four shifts of cd83, cds83, cd121 and cds121 against revd121, at least three carry. Against: two
   or fewer carry. The shuffle scores in these differences are already read; revd121 is not.
3. Short lags: cd127 - revd121 reads "below half size", since the unit keeps the short lags. If it carries, the
   shift does not follow the short lags; the gap placement, long lags and any property common to all shuffles then stay
   unseparated. Neither outcome bears on prediction 2.
4. cds127 is not predicted. The sign also cancels static residuals, so a low cds127 beside an unshifted cd127 is read
   as that cancellation or as noise, not as a lag effect.

Every comparison against one base shares that base's draw at each core, so the readings are not independent tests. The claim
covers these units on this cube.
