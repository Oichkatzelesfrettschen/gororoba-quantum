# Kingston selector errors after two X gates

IBM job dcgf1easm80s73ds37m0 completes 288 circuits at 16384 shots
each on December 15, 2026 UTC. The final charge is 151 seconds
against 150 expected and a 190-second ceiling. The submitted circuit
archive matches the [written case](../2026-12-14T232048.482721Z/CASE.md).
The minimum prepared-bit success is 14802/16384 and minimum assignment
contrast between prepared words 15 and 0 is 14447/16384. This endpoint
check leaves spectator-specific contrasts untested. Both pass. All circuits share one calibration
and one reported execution window. The window leaves chronology unresolved.

## Primary decisions

Each arm contributes 524288 selector outcomes per view. Count flips of
the selector, including simultaneous flips of a data bit. Each row gives
the two mirror contributions and the exact number of sign assignments
at least as extreme out of 65536. The two-sided cutoff is 0.0125.

| View and contrast | First | Mirror | Total | Extreme | Sharp null |
|---|---:|---:|---:|---:|---|
| Isolated XX minus idle | 470 | 234 | 704 | 426 | reject |
| Joint XX minus idle | 373 | 289 | 662 | 162 | reject |
| Isolated idle minus baseline | 48 | −104 | −56 | 51706 | retain |
| Joint idle minus baseline | −257 | −127 | −384 | 1608 | retain |

Under assignment-blind execution and absence of carryover under the
sharp null, exchanging XX and matched idle changes the response in
both target contexts. The observed increases are 0.1343 and 0.1263
percentage points. The two tests share a job. A schedule that depends on the assigned
arm or a persistent effect on the next circuit can invalidate both tests.
The shared window leaves both possibilities open. They measure the drive
sequence including state excursions. They leave individual physical
mechanisms unresolved. Failure to reject the idle contrast leaves
duration effects possible.

## Magnitude and interpretation

The separate simultaneous intervals have radius 1916 counts for rates
and signed asymmetries. All include zero. A conditional randomization
test of a sharp null and a conservative interval for a mean difference
address different claims. The shot bounds assume independence. Across
192 target control registers, lag-one correlations range from −0.0169
to 0.0215. A small lag-one range does not establish independence.

The [count report](echo.json) gives baseline, idle and XX errors of
30086, 30030 and 30734 in isolation, and 30437, 30053 and 30715 jointly.
The joint comparator gives 2474, 2403 and 2448. The comparator's matched
difference is 45. Co-measurement and the absence of an equivalence
test limit any inference about spillover.

An exploratory split of the matched excess by prepared selector
zero and one gives 489 + 215 in isolation and 283 + 379 jointly.
Both sums are positive while their signed differences change sign.
The common rate increase therefore coexists with differing observed
asymmetries. The intervals leave a context interaction unresolved.

The total XX minus baseline equals the matched difference plus the
idle increment. For the joint target, 662 − 384 = 278. The earlier
[context acquisition](../2026-12-14T172745.680044Z/rates.json) gives
2457 excess errors per 262144 versus 139 per 262144 here. The smaller total here
accompanies different calibration, preparation barriers and assignment.
The two jobs do not identify which change explains the difference.

## Computational phase controls

In (phase, factor) order (−i, +1), (−i, −1), (+i, +1), (+i, −1),
the signed cell totals are −1560, −1535, −1234 and −1084.
Negative-phase D is −25 ± 3319, positive-phase D is −150 ± 3319 and
their difference is 125 ± 4693, all over 393216. All three intervals
include zero. These observations leave persistence unresolved. They
measure computational scores and supply no rotated coherence estimate.

## Exploratory error channels

The [joint counts](partition.json) partition each prepared word by
selector error, any error on the other three target bits and comparator
selector error, in that order. A missing comparator occupies index zero.
The isolated excess splits into 607 with intact target data and 97 with
a data error. Jointly the split is 623 and 39. The joint selector excess
also splits into 654 without and eight with comparator selector errors.
Each split conserves the marginal. The splits overlap each other.

For one circuit of n = 16384 shots let A and B count two specified bit
errors and C count their coincidence. Under random matching at fixed
margins the expected coincidence count is AB/n. Sum C − AB/n within
word and copy. Joint XX gives 107 simultaneous selector errors on wires
58 and 77. Pooling first predicts 143.41. Conditioning predicts 109.55.
The centered residual changes from −36.41 to −2.55. Shared preparation
explains much of the apparent deficit arithmetically. The joint schedule
always prepares identical words on both tiles. It cannot separate
independently varied spectator inputs.

The target pair on wires 51 and 58 behaves differently. A parity error
requires exactly one flip, so the observed count is A + B − 2C.
Replacing C by AB/n changes that count by 2(C − AB/n). A double flip
therefore counts against both individual bits and preserves parity.
For an ideal prepared sign s the empirical signed response differs from
the product prediction by 4s(C − AB/n)/n. The phase score averages
Walsh masks 5 (51, 58) and 9 (51, 52), so each term enters with half
this coefficient. Opposite prepared signs can cancel.

| Context | Arm | Mask 5 errors | Product excess | Mask 9 errors | Product excess |
|---|---|---:|---:|---:|---:|
| Isolated | baseline | 36512 | 689.24 | 14936 | 76.02 |
| Isolated | idle | 36427 | 764.10 | 15008 | 73.03 |
| Isolated | XX | 37141 | 841.77 | 15050 | 93.01 |
| Joint | baseline | 36909 | 844.19 | 15039 | 110.56 |
| Joint | idle | 36408 | 749.76 | 14915 | 117.33 |
| Joint | XX | 37114 | 812.06 | 15032 | 104.11 |

Each row covers 524288 shots. Mask 5 already shows excess under baseline.
An explanation confined to the XX prefix misses that feature. The
contrast between contexts also depends on the observable. Mask 5 errors
increase by 714 and 706 against idle, versus 704 and 662 for the
selector. The control distribution includes preparation, evolution
and measurement. Applying its inverse to the phase circuits requires
separate evidence of channel transfer.

### Cross-copy falsifier

After inspecting both copies together, the exploratory forecast at
2026-12-15 16:49:04 UTC predicts a lower sum of squared count errors
for the directly measured mask 5 parity than for the product of bit
margins in both copy directions. Train on each word in one copy and
predict the same word in the other. Sum over 16 words, three arms and
two contexts. Divide the stored squared numerators by n².

| Mask | Direct either way | Product 0 to 1 | Product 1 to 0 |
|---|---:|---:|---:|
| 5 | 301795 | 473914.92 | 260033.48 |
| 9 | 125284 | 121275.04 | 129208.71 |

The reverse comparison refutes the forecast. Mask 5 counts in copy
zero exceed copy one by 106, 287 and 549 in isolation and 309, 254 and
368 jointly, in baseline, idle and XX order. A positive product bias
can compensate for a lower training count. Specifically, with direct
residual e = training − test and product offset b, the loss change
is 2eb + b². This identity separates the two effects without assigning
a time order. The comparisons reuse one acquisition and support a
diagnostic, with fresh validation required for decoder selection.

## Prior work and discriminating measurements

- [Nachman and Geller, p. 2](https://arxiv.org/abs/2104.04607v1)
  separate spectator sensitivity from measurement covariance.
  [Sarovar et al., pp. 17–18](https://arxiv.org/abs/1908.09855v3)
  motivate conditional tests. The centered counts implement a descriptive
  check. Independently randomizing the comparator word at fixed target
  would separate spectator sensitivity from common preparation.
- [Proctor et al., p. 7](https://doi.org/10.1038/s41467-020-19074-4)
  use time series to track drift. A common execution window leaves copy
  offsets unordered. Retain disjoint timestamps and repeat both arms
  inside each time block before testing time dependence.
- [Gross et al., Fig. 1](https://arxiv.org/abs/2404.12550v2) motivate
  decoupled amplification. Under identical X overrotation ε, k pairs
  give sin²(kε) error from zero. Independent binary flips of probability
  p per pair give [1 − (1 − 2p)^k]/2. Both fit a single small positive
  increment. At k = 2 the ideal small-error ratios approach four and
  two respectively. Compare several lengths with equal-duration idle,
  phase reversal and both prepared signs before fitting either model.
  Relaxation and correlated noise can change both ratios.

For a classical pre-preparation flip probability q followed by perfect
word preparation and fixed asymmetric assignment errors a and b,
the conditional errors are a + q(1 − a − b) and b + q(1 − a − b).
Their difference stays fixed. The prepared-sign split tests that
restriction only under a shared downstream channel. Binary readout
alone leaves residual excitation and population outside the two-level
space unresolved. A separate level-sensitive measurement tests those
alternatives. These follow-ups describe designs and consume zero shots.

### Additional checks on the controls

The endpoint comparison changes all four prepared bits. A separate
check differences the measured one-counts for words j and j + 2^k
with bit k initially clear. Both tiles change together for joint
controls. Across 576 comparisons the minimum is 14345/16384, wire 58,
joint baseline copy zero, words 3 and 7. The provider calibration
screen and the observed prepared-bit statistics measure different
quantities. The duration match binds compiled gates and delays. A
shared runtime window supplies no independent pulse timing trace.

Wire 58 records 1843 more errors in copy zero than copy one summed
across all six rows. In baseline copy zero the joint count exceeds
the isolated count by 348. In copy one it exceeds it by three.
The corresponding mask 9 differences (copy zero minus one) are
−82, −36, 42 in isolation and −171, −169, −14 jointly. Pooling both
directions gives mask 5 squared losses 603590 direct and 733948.40
product. Mask 9 gives 250568 and 250483.75. Direction matters even
when the pooled metric favors one model.

Weighting each product excess by the ideal sign before summation
gives the correction to the half-weighted score total for that mask.
In joint XX this gives 43.03 for mask 5 and 18.75 for mask 9,
or 61.78 over 524288 preparations together. This is a control
calculation. It supplies no correction for the unknown populations
in the phase circuits.
