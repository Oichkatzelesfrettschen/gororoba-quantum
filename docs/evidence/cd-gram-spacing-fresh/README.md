# Fresh Gram cohorts, cyclic donors, and Kingston covariance

## Fresh support comparison

[Predictions](predictions.md) were timestamped before the free ANU draw at 2026-12-27 17:45:22 UTC.
The prediction file has SHA-256 `fe794bf9f863938a45d97fcfd58e256df9f2b55deaaeea2334004e18124ef812`. The run uses 16 words
from that receipt and the original Gram-moment root policy. All 2,000 fresh ratios are defined and
the fresh and original cohorts share zero support keys. The producer checks the first and last original support at each level against its stored nanounit ratio. The [record](../../../results/research/cd-gram-spacing-fresh/result.json)
retains the sampled supports, exact polynomial structure flags and floating-point root ratios.

| Dimension | Fresh mean | Fresh standard error | Original mean | Fresh minus original, 97.5% Welch interval |
|---:|---:|---:|---:|---:|
| 128 | 0.571450 | 0.001853 | 0.565569 | 0.005880 [−0.002884, 0.014645] |
| 256 | 0.577334 | 0.001357 | 0.572658 | 0.004676 [−0.001370, 0.010722] |

Both point differences are positive and both nominal intervals cross zero. The original cohort was
selected for follow-up after its low mean was observed. The Welch intervals describe sampling
precision under an unselected two-sample comparison. They do not establish post-selection coverage.
The original cohort contributes 77% and 75% of the estimated difference variance. Even with an
arbitrarily large fresh sample, its standard error alone gives approximate 97.5% half-widths
of 0.0077 and 0.0052 for the existing comparison. More fresh supports alone cannot guarantee
equivalence at a margin of 0.005. The fresh 128-dimensional mean
lies 0.005550 below the rounded exploratory reference and misses the predicted margin. The
256-dimensional mean lies 0.002666 below its reference and meets that level's prediction.
The joint prediction fails at dimension 128. The two generators target the same uniform support
distribution and share the exact root calculation. A persistent difference would call for testing
the input stream, sampler, or historical producer before attributing it to a population change.
At dimension 256, the independent retained matched-root cohort gives 0.579596, about one
combined standard error above the fresh mean. The rounded exploratory means lack the original per-support data and standard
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

The descriptive check compares each border effect to twice its overlap-adjusted error. The [record](border-uncertainty.json) reproduces all nine
predecessor means and unadjusted errors. The border contrasts are 0.007814, 0.009735, and 0.007682,
with adjusted errors 0.001512, 0.001563, and 0.001574. All three border effects clear that descriptive threshold. The independent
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
effects under four placement models. The correlated intercept model factors the two-form covariance
as a Cholesky product. The fixed and random preparations may have unequal marginal variances and
positive or negative covariance. The echo alternative fits a separate centered slope variance for
each form. Intercept–slope covariance would require more placement replication to estimate reliably.

| Added covariance | Twice the REML objective improvement | Fixed-form intercept variance | Random-form intercept variance |
|---|---:|---:|---:|
| Restricted reference | 0 | 0.613681 | 0.013051 |
| Correlated placement intercepts | 3.5030 | 0.616695 | 0.024639 |
| Separate placement-by-echo slopes | 48.1042 | 0.658002 | 0.025674 |
| Both | 52.2476 | 0.659603 | 0.024600 |

The joint fit estimates intercept covariance of 0.12738 and correlation near one. The correlated-intercept-only fit also reaches the rank-one boundary at the retained precision. Its fitted echo-slope variances are 2.24561
for fixed preparation and 0.00991 for random frames. The original equal-loading sensitivity model
restricted both effects and substantially reduced the likelihood gains. The revised comparisons
retain the observed fixed-versus-random intercept ordering and test all nested objective relations.
The two-variance slope comparison and correlated intercept fit have different null constraints.
Treat their likelihood gains as descriptive with five placements. Finite-sample interval calibration
and a matched time series remain open. The current job publishes one timing window.

The sensitivity replay verifies its restricted fit against the digest-bound crossed predecessor. The review tests synthetic support,
alignment, and ring controls. Historical projections run through the on-demand gate commands.
