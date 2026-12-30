# Predictions: a constant annulus residual as the cause of the sector 59 offset bias

Committed with [annulus_residual.py](annulus_residual.py) before any annulus or core value of a 2010 WD81 patch is
computed.

## What is already known

The test is not blind to the following. On the retained per-bin amplitudes the sector 59 offset S/N median is
-12.71 under the inverse-variance mean and -0.25 under the Huber estimate
([detector-falsification.md](detector-falsification.md)). The Huber location estimate is shift-equivariant, so this
reading already disfavors a shift common to all bins. The retained tables of the current estimator (`gls-gap.npz`),
read to size the prediction, give these medians over the 84 offset tracks:

| Sector | offset IVW amplitude | offset IVW S/N | forward amplitude | sha256 of `gls-gap.npz` (first 16) |
|---|---:|---:|---:|---|
| 19 | -0.028 | -0.51 | 0.964 | 69bfd53a12a1c763 |
| 59 | -0.818 | -13.11 | 0.988 | 3f39de9289278165 |
| 73 | -0.075 | -0.81 | 1.051 | eac4ff107637aa74 |

## Observable

For each fitted bin the patch is the array the estimator fits, star-subtracted flux less the per-pixel temporal
median. The annulus is its valid pixels farther than 3 pixels from the track position, the core those within 3. A
track's residual b is the median over its bins of the annulus median, in the cube's flux unit per pixel, and a
sector's value is the median of b over the 84 offset tracks.

## What a level can and cannot do

The amplitude is linear in the patch, and the fitted intercept makes its pixel weights sum to zero. A residual equal
on core and annulus, of either sign, therefore leaves the amplitude unchanged exactly: the annulus median alone
cannot carry the bias. An annulus level carries it only as a pedestal over a core that does not share it, and then
the amplitude shifts by -h b, where h is the estimator's response to a unit core indicator (h above 1 for a compact
kernel). The sign of b under the hypothesis is positive, opposite to the bias.

## Predictions under the constant-residual hypothesis

With h the sector median of each offset track's median response, the script's measured value:

- AR-1: sector 59 has b = +0.818 / h within a factor of two, a value in [0.41 / h, 1.64 / h] (between 0.04 and 1.1
  for h from 1.5 to 10).
- AR-2: removing each bin's annulus median from its annulus pixels leaves a sector 59 offset IVW S/N median of
  magnitude below 6.6, half of 13.11.
- AR-3 (controls): sectors 19 and 73 have |b| below a quarter of the sector 59 prediction 0.818 / h.

The hypothesis is refuted when AR-1 fails (a wrong sign or a size outside the interval) or AR-2 fails. AR-2 holding
with AR-1 failing places the bias on an annulus level that varies between bins, which is not a constant residual.
AR-3 failing means the annulus level does not separate sector 59 from the unbiased sectors.

## Control

The recomputed amplitudes and variances of every track match the retained `gls-gap.npz` to a relative 1e-6, and the
run stops otherwise.

## Command

`annulus_residual.py measure OUT SECTOR DEST` for sectors 19, 59 and 73, from a checkout of the commit that adds
this file, over the inputs listed in [tno2-forced-inputs.tsv](tno2-forced-inputs.tsv).
