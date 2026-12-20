# Prediction: a minimum background-sample rule and a sized variance floor (MATH-411)

Committed before any run of the rule.

## Mechanism

`gls_matched_patch` estimates each pixel's background variance as (1.4826 MAD)^2 of the samples 1.5 to T_MAX days
away and accepts a pixel with one finite sample on each side. The ratio (1.4826 MAD)^2 / sigma^2 of n Gaussian samples
has a first percentile of 0.0002 at n = 2, 0.0039 at n = 4, 0.035 at n = 8 and 0.16 at n = 20 (deterministic lattice
design of 200,000 draws per n, run on the compute workstation). Beside an orbit gap one side holds few samples, the
estimate can fall far below the truth, and the bin takes a weight it has not earned. The relative floor of 1e-6 of the
patch's median variance never binds.

## Change

- A pixel needs at least 4 finite background samples on each side (`min_side_samples = 4`), so at least 8 in all.
- The floor rises to 0.1 of the patch's median positive variance. With 8 samples a pixel whose true variance equals
  the patch median falls below 0.1 of it in about 5 percent of draws (quantile 0.101), so the floor caps one pixel's
  weight at ten times the median pixel's while it rarely binds on a pixel of typical variance.

Runs write `gls-gap.npz` (5.0 day lags) and `gls-gap-tmax3.npz` (3.0 day lags) beside the retained files.

## Inputs

2010 WD81 sectors 19, 59 and 73 (retained inputs of tno2_forced_recovery.py) and ED138 sectors 39 and 66 (the
conditional-controls inputs), at 5.0 day lags, and sectors 19, 73 and 66 at 3.0 day lags: the eight runs of
[gls-robust/spent.tsv](gls-robust/spent.tsv), scored by `gls_forced_recovery.py robust` and `contrib`.

## Baseline (retained runs, IVW)

| Run | null scatter | forward | reverse | top-5 share sum of the scored track |
|---|---|---|---|---|
| ED138 39, 5.0 d | 3.143 | 10.076 | -1.204 | |
| ED138 66, 5.0 d | 5.186 | 8.631 | 0.579 | |
| ED138 66, 3.0 d | 2.402 | 20.517 | 4.055 | reverse 7.634 (one bin at -2.855 d carries 5.503) |
| WD81 19, 5.0 d | 3.916 | 5.171 | 0.037 | forward 2.424 |
| WD81 59, 5.0 d | 12.328 | 2.489 | 0.890 | |
| WD81 73, 5.0 d | 4.195 | 3.358 | -0.485 | forward 3.801 |
| WD81 19, 3.0 d | 4.922 | 4.506 | 0.508 | forward 2.777 |
| WD81 73, 3.0 d | 3.967 | 4.487 | -0.093 | forward 4.736 |

## Predictions

- GV-1 (the gap bin). The ED138 sector 66 reverse at 3.0 day lags calibrates inside (-3, 3), and its bin at -2.855 d
  carries a share below 1.5 or drops out.
- GV-2 (sector 73 shares). The forward top-5 share sum of sector 73 falls below 2.5 at 5.0 days and below 3.0 at 3.0
  days; sector 19, whose largest gap (1.6 days) sits inside the 1.5 day exclusion band, moves by less than 20 percent.
- GV-3 (null scatter). The IVW offset null scatter falls by at least 20 percent in at least 4 of the 8 runs.
- GV-4 (signal kept). ED138 sectors 39 and 66 at 5.0 days calibrate above 3 forward with the reverse inside (-3, 3);
  the 2010 WD81 forward scores of sectors 19 and 73 at 5.0 days fall by no more than 1.0.
- GV-5 (regression). The new unit tests of the rule fail on the parent commit's `gls_photometry.py` and pass on the
  change.

## What counts against

- GV-1 fails when the reverse stays at or above 3: the gap bin's weight does not come from a small-sample variance.
- GV-2 fails when sector 73's shares stay concentrated: its post-gap bins hold their weight through another route.
- GV-3 fails in fewer than 4 runs: the understated formal error does not come from small-sample variances.
- GV-4 fails when a control loses its detection or 2010 WD81 loses more than 1.0: the rule discards signal-bearing
  bins along with the defective ones.
