# Kingston selector response in two contexts

IBM job `dcg2eblorb1c73901fa0` returns all 128 circuits at 16,384
shots each for 68 billed seconds. The [approved case](../2026-12-14T171115.137081Z/CASE.md)
predicts positive isolated selector asymmetry, positive joint D(−i)
and a positive joint phase interaction. The first prediction reverses.
Both phase predictions remain unresolved.

## Admission

The [registered replay](context.json) verifies the approved archive,
physical wiring, control pulses, submission, receipt settings, collected
histograms and individual register digests. The collection reports one
calibration and a common timing window. The lowest endpoint difference
is 14671/16384. The minimum prepared-bit success is 15367/16384 and
the minimum idle spectator zero-word rate is 16152/16384. All pass.
The intervals cover 65 comparisons jointly under the shot model in the
case. They concern the sampled schedule. Health filtering supplies no
additional conditional guarantee.

## Registered contrasts

| Estimand | Estimate | Bounds in numerator units |
|---|---:|---:|
| Target selector alone | −2900/131072 | −5073 to −727 |
| Joint target D(−i) | 225/16384 | −348 to 798 |
| Joint target D(+i) | −91/16384 | −859 to 677 |
| Joint interaction | 316/16384 | −494 to 1126 |
| Joint minus isolated interaction | 164/16384 | −1372 to 1700 |
| Joint minus isolated selector | 384/131072 | −2688 to 3456 |
| Joint minus isolated product | 460/131072 | −2612 to 3532 |
| Read minus isolated selector | 1098/131072 | −1974 to 4170 |
| Joint minus read selector | −714/131072 | −3786 to 2358 |
| Paired minus reference selector | 140/131072 | −2932 to 3212 |

The read increment plus the drive increment recovers the total
selector change, 1098 − 714 = 384. Shared arms correlate these
differences. All 12 selector and product change intervals fit inside
(−0.05, 0.05). The registered measurement pattern requires a positive
read increment and remains unsupported. The small-change decision
covers asymmetries on these tiles. It leaves total error and wider
packing open.
The absolute five-point margin exceeds the observed target asymmetry.
Even cancellation of the isolated asymmetry can satisfy the criterion.
The result gives no relative preservation guarantee.

The joint factor and interaction coefficients are respectively
(225 − 91)/65536 and (225 + 91)/65536 under the registered phase coding.
The four-block rotated mean remains positive in every view. The joint
target gives 55662 ± 1087 over 65536.
The four joint signed totals are 13302, 14146, 14096 and 14118,
each over 16384 shots. The first two use −i and the last two use +i.
Within each phase the positive factorization comes first. The registered
interaction is four times the regression coefficient.
Modulation of the computational score remains unresolved.

## Why the direction changes

On the isolated target, selector-only errors number 5332 for prepared
zero and 6782 for one. The selector contribution is 2(5332 − 6782).
Data-only errors add 2(1546 − 1519) = 54, giving product asymmetry
−2846/131072. Flips of both bits preserve parity.

Including both flips gives 5486 versus 6983 selector errors.
The [collection](collect.json) reports calibration probabilities
0.010009765625 and 0.014892578125 for wire 58. These predict 1312
and 1952 errors at this exposure. The observed marginal gap is −1497
against a calibration-only prediction of −640. The direction agrees
while the absolute errors exceed both predictions. The [earlier run](../../../docs/evidence/gram-context/README.md)
has the opposite direction in both calibration and observation.
Calibration, synthesis and packing all change between jobs. The
comparison weakens a fixed positive wire bias and leaves the physical
cause open.
The four-percent admission threshold applies to the calibration field.
Measured preparation errors have a separate health rule.

## Exploratory error rates

The [marginal replay](rates.json) follows inspection of the registered
cells. It counts a selector error even when the data bit also flips.
Let e0 and e1 denote selector error rates conditional on the prepared
selector. Their average measures total error. Their difference measures
asymmetry. Adding the same error to both classes cancels in the
difference. A decoder that tracks only the disparity misses this loss.

| Selector | Baseline errors | Two extra X gates | Change per 262144 |
|---|---:|---:|---:|
| Target alone | 12469 | 14216 | +1747 |
| Joint target | 11664 | 14121 | +2457 |
| Joint comparator | 1893 | 1871 | −22 |
| Target with idle spectator measured | 10878 | unavailable | unavailable |
| Comparator alone | 1823 | unavailable | unavailable |

The read baseline has 1591 fewer selector errors than the isolated
target. This shift rivals the XX increment. The study lacks XX matches
for read and reference. The 12 exploratory intervals cover only the
three views with both pulse conditions.

Every prepared word shows an increase on wire 58 in both contexts.
The isolated increases range from 48 to 197 per 16384 and joint
increases from 76 to 209. The comparator receives the same preparation
without the added pulses. Its stability weakens a uniform two-tile
shift. The paired samples share shots.

For each of 12 bit comparisons the signed score has magnitude one
and weight magnitude 1/32 across 32 circuits. The squared norm 1/32
gives an upward-rounded radius of 1355 counts at t = 7. The fixed-family
tail sum is 24 exp(−7). These sensitivity intervals follow data selection.
They cannot confirm a pulse mechanism. The submitted XX block follows
the baseline block. A target-local drift or extra duration can produce
the same pattern. A fresh test crosses XX with equal-duration idle on
the selector and repeats both under balanced ordering with recorded
timing. A matched idle shift as large as XX challenges a pulse-specific
interpretation. The present acquisition supplies one schedule.

## Reproduction

Run with the pinned interpreter from the repository root.

```sh
case_dir=results/live/2026-12-14T171115.137081Z
run=results/live/2026-12-14T172745.680044Z
"$PYTHON" scripts/gram_context_check.py "$case_dir" --report "$run" | diff - "$run/context.json"
"$PYTHON" scripts/gram_selector_rates.py "$case_dir" "$run" | diff - "$run/rates.json"
```
