# Kingston selector acquisition review

## Scope and independent replay

The T3 review fixes ce6af9f4f after acquisition commit 50cac938a.
The brief supplies the written predictions, data tables, estimator
and calibration values. The readers challenge normalization, custody,
post-selection, common timing and alternative explanations.

The acting check reconstructs signs directly from the measured words.
For joint computational readout the four sums in phase and factor order
are 82, −143, −127 and −36. The first difference is 225 and the
second is −91. Their difference is 316. The rotated sums over four
blocks are 55574, 55662, 61676, 61996 and 56682 for the isolated target,
joint target, joint comparator, isolated comparator and read target.
Independent XOR counting agrees with the marginal replay on every
prepared word. The provider comparison covers all 128 submitted
circuits and the raw replay checks every word against its histogram.

## Interpretation

Muse challenges selection, drift and calibration transfer. Absolute
error changes follow inspection of the cells. Their tail calculation
applies to a fixed comparison family and supplies sensitivity only.
The calibration-only gap misses by 857 counts on the isolated target.
The earlier job changes several conditions. Two signs cannot identify
a calibration law. The exploratory stored-order lag coefficients on
wire 58 range from −0.01305 to 0.02404 across 64 target and joint
preparations including the pulse variants. The counts in context.json
give each coefficient as numerator divided by the square root of
denominator_squared. Small lag correlations leave slow drift possible.

Neon high identifies the missing baseline arms and a weak relative
interpretation of the absolute margin. The replay adds both baselines,
requires single-replica rows, checks shapes, probabilities and the
collection digest, and tests all projections. The read arm loses 1591
errors relative to the target baseline. The five-point interval rule
can admit complete cancellation of a two-point asymmetry. The four
percent gate screens backend calibration. The measured-bit rule tests
a separate quantity. The raw report already retains selector adjacency.

Vibe GLM Flash challenges the selector radius. Its proposed 768 counts
uses the wrong scale. The squared radius in the reported numerator
units is 2 × (1/4) × 9 × 131072² / 16384 = 4718592. Upward rounding
gives 2173 and comparison of two disjoint arms gives 3072. Replaying
the registered command reproduces both. The phase interaction uses
the difference of simple effects and the coefficient divides it by four.

Savant challenges transfer, order and multiplicity. The added table
distinguishes rotated totals by block. The 12 exploratory intervals
address aggregate changes. The 32 positive word changes are observations
without individual significance claims. A target-local schedule shift
remains compatible with the comparator. Interleaved calibration and
duration-matched controls with timing records would discriminate
narrower mechanisms. The current data leave the cause open.
