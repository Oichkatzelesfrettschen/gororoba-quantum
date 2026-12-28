# Fresh Gram moment support comparison

The original retained record contains 300 supports at each level. The exploratory comparison reports
means of 0.577 at level 7 and 0.580 at level 8 on 1,000 earlier supports per level in
`docs/evidence/cd-gram-moment-levels/predictions.md`. The rounded exploratory means serve as descriptive
references because that note gives neither the exact samples nor their standard errors.

Draw 1,000 independent uniformly sampled supports of size 14 at level 7 and 1,000 of size 16 at level 8.
Take eight uint16 values for each level from one fresh free QRNG receipt. Seed independent PCG64 streams
with those 128-bit word sequences. Sample without replacement inside each support and with replacement
across draws. Retain every support and apply the original exact Gram characteristic polynomial radical and
all-real-root policy. Each support contributes one ratio or one explicit undefined outcome.

The prediction is that both fresh means exceed the retained 300-support means and lie within 0.005 of
their corresponding exploratory means. Either fresh result outside that interval, or a nonpositive fresh
minus retained difference, falsifies the prediction. Compute the fresh and retained means and their sample
standard errors. Compare fresh minus retained using Welch intervals at 97.5% per level for the two planned
comparisons. Label positive and negative intervals by their sign and intervals crossing zero inconclusive.
An interval containing zero does not establish equality. Treat a support shared with the older retained
sample as an identity check, and report the number of such overlaps before drawing inference.

The original support list and its stored nanounit ratios provide the control. An unbound source digest,
a regenerated support of the wrong size, an out-of-range index, or a changed ratio on a shared support
invalidates the comparison. A second run on the same receipt must reproduce the record.
