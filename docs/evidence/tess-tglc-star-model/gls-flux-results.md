# Results: a flux unit shared by the 2010 WD81 sectors

Scored against [PREDICTIONS-flux-unit.md](PREDICTIONS-flux-unit.md), committed with the change at d4284163d before any
normalized run. Runs: `gls_forced_recovery.py tno2 OUT SECTOR` at d4284163d on the compute workstation for sectors
19, 59 and 73 (sector 19 under a 2 GB cap, 418 s; sectors 59 and 73 under the workstation lease), then `robust` and
`fluxcombine` over the three `gls-flux.npz`. Tables: [gls-flux/robust.tsv](gls-flux/robust.tsv) and
[gls-flux/combine.tsv](gls-flux/combine.tsv).

## Measurements

| Sector | forward IVW amplitude | predicted (quarter of amplitude times grid sum) | IVW calibrated | Huber calibrated |
|---|---|---|---|---|
| 19 | 0.932 +- 0.047 | 0.93 | 5.150 (was 5.171) | 9.766 (was 9.889) |
| 59 | 1.071 +- 0.060 | 1.07 | 2.486 (was 2.489) | 6.023 (was 5.889) |
| 73 | 0.872 +- 0.067 | 0.87 | 3.368 (was 3.358) | 5.375 (was 5.417) |

The amplitude errors are the formal IVW errors; the calibrated errors of `fluxcombine` multiply them by the offset
scatter.

| Combination | amplitude | calibrated score | sqrt(sum z^2) | ratio | chi-square (2 dof) |
|---|---|---|---|---|---|
| IVW, normalized | 0.990 +- 0.151 | 6.533 | 6.637 | 0.984 | 1.368 |
| Huber, normalized | 1.027 +- 0.081 | 12.661 | 12.671 | 0.999 | 0.255 |
| IVW, unnormalized (`gls.npz`, contrast) | 4.26e-6 +- 9.5e-7 | 4.480 | 6.648 | 0.674 | 24.129 |
| Huber, unnormalized (contrast) | 1.97e-6 +- 2.6e-7 | 7.590 | 12.720 | 0.597 | 104.195 |

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| FU-1: each amplitude within 10 percent of 0.93, 1.07, 0.87 | within 0.3 percent in all three | holds |
| FU-2: each calibrated score moves by less than 0.3 | largest move 0.134 (Huber, sector 59) | holds |
| FU-3: chi-square below 5.99 and combined at least 0.9 of sqrt(sum z^2), both estimators | 1.368 and 0.984 (IVW); 0.255 and 0.999 (Huber) | holds |
| FU-4: the regression test fails on the parent and passes on the change | 1 failed, 11 passed on the parent's `gls_photometry.py`; 12 passed on d4284163d | holds |

## Reading

Scaling each bin's sampled ePSF to unit response turns the amplitude into the source flux inside the 11 by 11
footprint, and the three sectors then agree on one flux, 1.03 +- 0.08 in the cube's unit under the Huber estimate. The
sector scores barely move, since the scale changes only with subpixel phase along a track. The unnormalized contrast
shows what the defect did: the same bins combined in grid units disagree with chi-square 24 and 104, and their
combined score falls to 0.67 and 0.60 of the quadrature sum.

The combination rule (offset-corrected amplitude, error the offset scatter times the formal error, inverse-variance
mean) was written before any normalized amplitude existed, but with the per-sector Huber and IVW scores of the same
spent sectors in view: the prediction itself computes sqrt(sum z^2) = 12.73 and 6.65 from them. The combined scores
12.66 (Huber) and 6.53 (IVW) therefore restate the spent per-sector scores and are no test of the rule. The run's
result is the agreement of the three fluxes (chi-square 0.26 and 1.37 on 2 degrees of freedom). A test of the rule
needs a sector no estimator has scored. The retained records hold none for ED138 or 2010 WD81. The footprint census
([tess-footprint-census.tsv](tess-footprint-census.tsv), sectors 1 to 113) lists ED138 in sectors 12, 39, 66, 93 and
104 and 2010 WD81 in sectors 19, 59 and 73. GLS scores exist for ED138 sectors 12, 39, 66 and 104; sector 93 has no
GLS score, since its 140 pixel square leaves the science pixels, but the matched cleaner has scored it on a smaller
square. Sector 86 places 2010 WD81 at columns 2102 to 2126, beyond science column 2092, so no fetch route gives it
science pixels; the TESScut request for that sector answered "Missing sector information for input target" (the
probe of tno2_forced_recovery.py).

Evidence class: measured on retained inputs, scored against a committed prediction.
