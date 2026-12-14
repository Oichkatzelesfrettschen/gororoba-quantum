# Kingston selector history and matched phase contrasts

Approval remains pending. One default IBM Open Plan job requests
128 static circuits × 16,384 shots = 2,097,152 shots at 20 µs repetition
delay. The timing model uses two seconds plus the sum of delay and
scheduled gate bounds at 4 ns per tick over every shot. The dry plan
gives 48.813 seconds. A factor of 1.36 gives 66.39 seconds. Budget
70 expected seconds, 90 capped in total, 30 reserved from 327 at
planning. A fresh read supersedes that balance. Stop after one attempt,
on any failed check or uncertain send.

## Discriminating observations

The [earlier measurements](../../../docs/evidence/gram-context/README.md)
localize an error to selector-dependent response on physical wire 58.
Aer checks the compiled law and screens the forecast. It cannot measure
the actual concurrent drive, state history or acquisition drift on these
two tiles. The job tests three directional predictions.

1. The isolated target retains positive selector-only asymmetry.
   A negative interval contradicts persistence. A positive one shows
   that concurrent operation of the second tile is unnecessary here.
2. Joint target D(−i) is positive.
3. Joint target D(−i) − D(+i) is positive. A negative interval
   contradicts the corresponding prediction. Intervals touching zero
   leave direction unresolved. Transfer concerns these placements and
   compilation only. The historical eight-tile average can differ.

## Physical controls

Target bits 0 through 3 map to 51, 50, 58, 52. Comparator bits map
to 65, 64, 77, 66. Each tile receives four aligned imaginary blocks
crossing phase and factorization in computational and rotated bases,
plus all 16 basis preparations. Four contexts give 96 circuits.

| Arm | Recorded word | Intervention |
|---|---|---|
| target | target | target alone |
| reference | comparator | comparator alone |
| read | low target, high spectator | measure idle spectator with target |
| joint | low target, high comparator | drive and measure both on the same task |

Paired denotes the high marginal of joint. Another 32 circuits repeat
all target and joint preparations with two separated X gates on 58
before preparation. Compare joint minus target, read minus target,
joint minus read and paired minus reference. Compare each pulse variant
with its own baseline. The first two spectator increments sum to the
total joint shift. Shared arms make these comparisons dependent.
The read increment tests adding measurement and its scheduling.
The joint-minus-read increment includes spectator state and drive.
An XX shift challenges a history-invariant response and includes extra
duration. A shift in any comparison admits drift as an alternative.
IBM execution order remains unspecified. An unconstrained additive
drift can reproduce every measured gap. Unique attribution to readout,
a pulse defect or crosstalk requires stronger controls.

## Fixed inference

Use the sign conventions and exclusive error counts in the linked
replay. The rotated statistic averages four sign-corrected mask-5
products. Each of five views contributes D(−i), D(+i), their difference
and rotated mean. Each of seven preparation tables contributes selector,
data and product asymmetries. Four context differences use selector,
product, rotated, D(−i) and interaction. The two pulse differences use
selector and product. This fixes 20 + 21 + 20 + 4 = 65 intervals.

Count each shot vector once. Assume independent vectors across shots
and circuits, allowing within-shot dependence. The target is the average
expectation over the sampled schedule. Use the two-sided Hoeffding
radius sqrt(16 sum(w²)/16384), rounded upward in numerator units.
The union bound is 130 exp(−8) < 0.05. Squared norms are 2 for a simple
effect, 4 for interaction and 1/4 for each averaged score. Differences
between disjoint circuit sets add the norms. Interaction needs a gap
above 0.0625 for positive separation. A selector or product difference
has radius about 0.0221. Call that difference small only if the entire
interval lies inside (−0.05, 0.05), under one third of the historical
target parity gap. Dependence across shots invalidates this coverage.

## Admission and replay

Reject changed native programs, wire order, seeds, backend, account,
budget or exposure. Earlier planning exposes context-dependent native
synthesis. Symmetric barriers after two-wire operations preserve the
matched projections in the archived program. Matching gates leaves
physical timing free. Require placement score at least 0.65, readout
error at most 0.04, compiled ideal validation, forecast endpoint
contrasts at least 0.90 and forecast signed products at least 0.50.
Use fresh backend health and quota checks at submission. Reject incomplete
custody, a calibration change during shots or histogram disagreement.
Any measured endpoint contrast below 0.80 in the seven tables voids
directional interpretation. Assess the registered family before exploring
additional contrasts.

```sh
case_dir=results/live/2026-12-14T164516.620863Z
"$PYTHON" scripts/gram_context_check.py "$case_dir" --plan
"$PYTHON" scripts/gram_context_check.py "$case_dir" --report "$RUN"
```

The report requires an approved case and a collected job. The dry
record and its compiled archive contain planning evidence only.
