# Selector errors and phase contrasts on Kingston

The [registered interpretation](../../../results/live/2026-12-14T050020.279895Z/RETENTION.md)
leaves the two factorization contrasts, their interaction and the packing
anchor unresolved. The [replay](result.json) uses those same shots.
Its choices follow inspection of the data. The intervals describe
sensitivity to a stronger sampling model. Selection prevents a fresh
confirmatory reading.

## What changes the product

Split each prepared word by the selector bit, then classify the XOR
of preparation and observation on mask 5. The four disjoint counts
are clean A, data only D, selector only S and both B. Corrected parity
sums to A − D − S + B = N − 2(D + S). Two flips restore the product.
The marginal error sum therefore needs a subtraction of twice B.

| Placement 6, wire 58 | A | D | S | B |
|---|---:|---:|---:|---:|
| Prepared zero | 57192 | 948 | 7148 | 248 |
| Prepared one | 62487 | 1074 | 1908 | 67 |

The one-minus-zero parity gap is (10480 − 252)/65536. Selector-only
errors contribute more than the net gap because data-only errors
partly cancel them. The double-error count changes by 181 and contributes
zero directly. The selector term localizes an observed discrepancy.
Preparation, relaxation, readout, simultaneous operation and drift remain
compatible with it.

## What changes the interaction

Let Wk be the sign of the parity on bit mask k. Average (W5 + W9)/2
within each packed shot across eight placements. At aligned phase z,
D(z) subtracts the negative factorization mean from the positive one.
With phase −i coded +1 and factorization coded ±1, the factor coefficient
is (4595 − 393)/(4 × 65536) and the interaction coefficient is
(4595 + 393)/(4 × 65536). This is the two-factor Hadamard transform.

| Contrast | Numerator | Simultaneous bounds | Denominator |
|---|---:|---:|---:|
| D(−i) | 4595 | 1198 to 7992 | 65536 |
| D(+i) | −393 | −3790 to 3004 | 65536 |
| D(−i) − D(+i) | 4988 | 185 to 9791 | 65536 |
| Packed minus isolated anchor | 4 | −421 to 429 | 8192 |

For independent shot vectors within and across circuits, each bounded
score in [−1,1] gives a two-sided Hoeffding radius
sqrt(2 t sum(w²) / 8192) for a weighted sum of circuit means.
Each vector counts once even when all eight placements agree. Direct
weights give squared norms 2, 2, 4 and 2. Each control split uses
16 means with weights ±1/8 on a signed score, hence norm squared 1/4.
Rounding each radius upward in numerator units and using t = 5.5 for
four contrasts and t = 9 for 32 control terms costs at most
8 exp(−5.5) + 64 exp(−9) < 0.05 for a fixed family.
Only 185 counts separate the interaction interval from zero.
An adverse shift of 185/65536 removes that separation. The anchor
allows changes of roughly five percentage points in either direction.

## Reproduction and proof boundary

Run from the repository root with the pinned interpreter.

```sh
"$PYTHON" scripts/gram_context_replay.py results/live/2026-12-14T050020.279895Z | diff - docs/evidence/gram-context/result.json
```

The replay binds the raw archive to the registered interpretation.
The integer identities and drift countermodel live in gororoba-math,
`lean/GororobaMath/KernelMap/GramContext.lean`, commit
`8a9922d29056ea477416784f09e5a7f4f1646154`, SHA256
`218a70e124db85c966e9c8570c5dc406043aea51e57c22db32bd52c3dffe2a55`.
Lean checks the two-bit partition and algebra. Sampling assumptions and device behavior
require independent evidence. The [paired experiment](../../../results/live/2026-12-14T164516.620863Z/CASE.md)
tests transfer to two specific placements under changed synthesis.

## Stored-order persistence

For each prepared word and site let a,b,c,d count neighboring selector
error pairs 00,01,10,11. The lag-one coefficient has numerator ad − bc
and denominator squared (a+b)(a+c)(b+d)(c+d). A zero denominator
means undefined. The replay retains both integers, total errors and d.

Across 16 preparations the largest absolute coefficient on wire 58
is 0.0285 for word 8 (1,015 errors, 151 adjacent pairs). The exploratory
screen 4/sqrt(8192) = 0.04419 flags just one of 128 series. Wire 134
at word 2 has 17 errors and one adjacent pair, giving 0.0569.
Under uniform permutation of 17 error locations the expected adjacent
count is 17 × 16 / 8192. A single pair can dominate this screen.
This diagnostic weakens the large positive stored-lag hypothesis on
wire 58. It supplies neither an independence test nor device chronology.

## A calibration-only explanation

All 16 preparation records in the [collection](../../../results/live/2026-12-14T050020.279895Z/collect.json)
give wire 58 probabilities P(1|0) = 0.0283203125 and P(0|1) = 0.013671875.
A fixed channel at those point estimates predicts 1856 and 896 selector
errors per 65536 preparations of each class. Including double flips,
the observed counts are 7148 + 248 = 7396 and 1908 + 67 = 1975.
The excess asymmetry beyond the calibration prediction is therefore
5421 − 960 = 4461 counts. This comparison concerns marginal errors.
The exclusive contribution to parity omits the double flips.
Calibration uncertainty and time variation remain outside this point
comparison. A preparation-dependent channel can fit all rows exactly
and needs held-out states or contexts to test transfer.
