# Kingston selector history and matched phase contrasts

The owner approves the case at 8bc684655.

> Approve one guarded attempt after green checks and merge. Stop on any failed gate or uncertain send.

 One default IBM Open Plan job requests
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

Count each shot vector once. For independent vectors across shots
and circuits, allow arbitrary within-shot dependence. Coverage concerns
the sampled schedule and holds unconditionally before any health filter.
The filter suppresses claims and gives no conditional coverage guarantee.
Use radius sqrt(2 t sum(w²)/16384), rounded upward in numerator units.
Set t = 5 for joint D(−i) and joint interaction and t = 9 for the other
63 intervals. The union bound is 4 exp(−5) + 126 exp(−9) < 0.05.
Squared norms are 2 for a simple effect, 4 for interaction and 1/4 for
each averaged score. Differences between disjoint circuits add the norms.

The interaction radius is 810/16384. A historical-sized gap reduced by
20 percent still exceeds that threshold at its expected value. This
comparison measures sensitivity, not power. A selector or product
difference has radius 0.0234375. Call it small only if its interval
lies inside (−0.05, 0.05), under one third of the historical parity gap.
The measurement pattern requires a positive read-minus-target selector
interval and small joint-minus-read and paired-minus-reference selector
differences. A missing condition leaves the pattern unsupported.
Even a match admits scheduling effects.

For a fixed exposure and predictable circuit weights the same bound
also covers the average of sequential conditional means. Subtract
each score's expectation given the past. Its conditional range has
width at most 2|w|/16384. Iterating Hoeffding's exponential bound
gives log moment bound λ² sum(w²)/(2 × 16384). This target follows
drift. It gives no fixed device parameter under serial dependence.
The prior job reports one common timing window across its circuits.
Tied windows cannot identify order or support a drift regression.

## Admission and replay

Reject changed native programs, wire order, seeds, backend, account,
budget or exposure. Earlier planning exposes context-dependent native
synthesis. Symmetric barriers after two-wire operations preserve the
matched projections in the archived program. Matching gates leaves
physical timing free.
The timing estimate uses the compiled Target critical path including
measurement. The allowance covers modeled overhead, with residual
scheduler and reset time uncertain. All XX entries follow baseline
entries in the submitted list. A block shift can imitate history.
Record selector adjacency per preparation as an exploratory diagnostic.
Require placement score at least 0.65, readout error at most 0.04, compiled ideal validation, forecast endpoint
contrasts at least 0.90, mixed-word bit success at least 0.75 and
forecast signed products at least 0.50.
Use fresh backend health and quota checks at submission. Reject incomplete
custody, a calibration change during shots or histogram disagreement.
Require one recorded calibration across the job. Any measured endpoint
contrast below 0.80 in any of eight tables, or a prepared-bit success
rate below 0.75 for any bit and any word, voids
directional interpretation. Also require the idle spectator word to be
zero on at least 75 percent of shots in every read circuit. Assess the registered family before exploring
additional contrasts.

```sh
case_dir=results/live/2026-12-14T171115.137081Z
"$PYTHON" scripts/gram_context_check.py "$case_dir" --plan
"$PYTHON" scripts/gram_context_check.py "$case_dir" --report "$RUN"
```

The report requires an approved case and a collected job. The dry
record and its compiled archive contain planning evidence only.

## Exact dry invocation

Use the pinned interpreter from the package directory with the
default account. The approved wrapper uses these same arguments.

```sh
"$PYTHON" live_run.py --out ../results/live --groups pathion_gram_context --backends ibm_kingston --shots 16384 --rep-delay 0.00002 --max-execution-seconds 90 --max-total-execution-seconds 90 --reserve-seconds 30 --min-remaining-seconds 30 --pin-layout ibm_kingston:51,50,58,52,65,64,77,66 --max-replicas 1 --no-isolated-reference --seeds 1 --simulation-threads 3 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-14T163805Z.json#0 --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-14T163805Z.json#1
```

## Cost and sensitivity checks

The [earlier pricing comparison](../2026-11-29T063605.864320Z/CASE.md)
gives 23/16.9 as the basis for 1.36. The reserve stays outside the
90-second cap. Admission requires at least 120 seconds remaining.
The historical interaction is a difference of differences, 4988/65536.
Dividing both the estimate and its radius by four gives the regression
coefficient comparison. At 80 percent transfer the contrast is 0.06089
against 0.04944. A context difference of interactions needs more than
0.09375 to resolve direction. The job can miss a change of historical
size between contexts.

The dry simulation gives 441 ± 810 counts for joint interaction,
95 ± 573 for joint D(−i) and −1560 ± 2173 for the isolated selector
term. All three include zero. They describe the planning noise model.
The hardware test asks whether the earlier excess survives that model's
failure to reproduce it. The experiment can return three unresolved
directions even when every control passes.
