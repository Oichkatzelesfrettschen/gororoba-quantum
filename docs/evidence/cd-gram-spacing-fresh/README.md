# Fresh Gram cohorts, cyclic donors, and Kingston covariance

## Fresh support comparison

[Predictions](predictions.md) were timestamped before the free ANU draw at 2026-12-27 17:45:22 UTC.
The prediction file has SHA-256 `fe794bf9f863938a45d97fcfd58e256df9f2b55deaaeea2334004e18124ef812`. The run uses 16 words
from that receipt and the original Gram-moment root policy. All 2,000 fresh ratios are defined and
the fresh and original cohorts share zero support keys. The [record](../../../results/research/cd-gram-spacing-fresh/result.json)
retains the sampled supports, exact polynomial structure flags and floating-point root ratios.

| Dimension | Fresh mean | Fresh standard error | Original mean | Fresh minus original, 97.5% Welch interval |
|---:|---:|---:|---:|---:|
| 128 | 0.571450 | 0.001853 | 0.565569 | 0.005880 [−0.002884, 0.014645] |
| 256 | 0.577334 | 0.001357 | 0.572658 | 0.004676 [−0.001370, 0.010722] |

Both point differences are positive and both intervals cross zero. The fresh 128-dimensional mean
lies 0.005550 below the rounded exploratory reference and misses the predicted margin. The
256-dimensional mean lies 0.002666 below its reference and meets the prediction. The new observations
are consistent with sampling variation, and their intervals also admit cohort effects of the
previously observed size. The rounded exploratory means lack the original per-support data and standard
errors needed for a formal three-way comparison. An equivalence claim requires a specified tolerance
and a design with enough precision to test it.

## Cyclic donor uncertainty

Each contrast at index i reads base samples i and i+1. The independent-fold contrast also reads i+2.
Under the independent base-stream model, two contrast rows can covary only when their donor index
sets intersect. The circular products at disjoint lags estimate the squared marginal mean. Subtract
that estimate from the overlapping-lag products to estimate each covariance. For m overlapping lags
in each direction, the variance of the average equals the variance at lag zero plus twice the sum of
the m positive-lag covariances, divided by the number of rows. The estimator can be negative when
sampling variation dominates that sum. Such a case reports an undefined standard error.

Before the replay, the prediction requires the positive border effect to exceed twice its
overlap-adjusted error at all three levels. The [record](border-uncertainty.json) reproduces all nine
predecessor means and unadjusted errors. The border contrasts are 0.007814, 0.009735, and 0.007682,
with adjusted errors 0.001512, 0.001563, and 0.001574. The predicted separation holds. The independent
fold contrasts range from −0.000047 to 0.001118 with errors from 0.001622 to 0.002121. Their point effects
stay below one adjusted error. These are sample estimates from an overlap model, with no calibrated
confidence interval for the recursively nested comparison.

The retained predecessor's dense half-unit removal lowers the dense means by 0.051133, 0.049444,
and 0.049932 across the three levels. The full dense means already fall below their DIII controls.
Removal therefore widens the deficit. Half-unit presence alone cannot explain the deficit as a
mechanism that depresses the dense ratio. Structured dependence in the remaining coefficients and
interactions across recursion levels remain open.

## Kingston placement sensitivity

The [record](kingston-sensitivity.json) fits the same 120 outcomes, known shot covariance and fixed
effects under four placement models. The shared term adds a constant covariance across all observations
of one placement. The echo term adds a centered linear echo slope shared within placement. Both are
positive semidefinite covariance components with nonnegative fitted variances.

| Added covariance | Twice the REML objective improvement | Fixed-form specific variance | Random-form specific variance |
|---|---:|---:|---:|
| Restricted reference | 0 | 0.613681 | 0.013051 |
| Shared placement intercept | 0.6712 | 0.484846 | 0 |
| Placement-by-echo slope | 15.8796 | 0.629134 | 0.016302 |
| Both | 16.7329 | 0.479267 | 0 |

Before fitting, the prediction requires all three extensions to keep the fixed-form specific variance
above the random-form specific variance. All three do. The slope fits a source of covariance that the
shared intercept alone captures weakly. The two single-term likelihood gains fall on the same sides
of both the 2.706 boundary and 3.841 interior cutoffs. These cutoffs are asymptotic reference points.
Five placements and nuisance estimates on the boundary leave finite-sample calibration open. The
single published timing window still precludes a matched time-series drift estimate.

The original crossed placement replay remains byte identical. The review tests synthetic support,
alignment, and ring controls. Historical projections run through the on-demand gate commands.
