# Kingston standalone Gram transfer

**Void on assignment health.** Job dcfh52dorb1c738v77p0 completes on ibm_kingston. The [case](../2026-12-13T200335.964588Z/CASE.md) requires every physical wire to reach a contrast of at least 410 counts. Qubit 124 reaches 378. The primary inference remains open. The analysis retains every placement.

## Measurement and custody

The [submitted record](record.json) binds 34 static circuits, 512 shots each and 16 simultaneous four-qubit placements. The [collection](collect.json) holds the final 3-second charge against 5 seconds expected and a 10-second ceiling. The 17,408 circuit shots provide 278,528 four-bit observations. The [acquisition index](raw/dcfh52dorb1c738v77p0/acquisition-index.json) binds the raw publications. The compiled QPY digest matches the reviewed program. The archive reader admits every publication, its register order, histogram and within-circuit calibration flag.

The [binding plan](../2026-12-13T214518.500248Z/record.json) owns both seed references for the execution. The [consumption marker](../2026-12-13T214518.500248Z/approval-consumed.json) names the execution timestamp. These directories record one submission. The report's `status` gives the decision. The `parity` field describes only the signs, including when `status` is `void`.

## Failed control

Replica 2 uses logical order 125, 117, 124, 126. Its low selector maps to qubit 124. The [zero preparation](raw/dcfh52dorb1c738v77p0/pub_32.json) records 57 ones on this bit. The [one preparation](raw/dcfh52dorb1c738v77p0/pub_33.json) records 77 zeros. The signed difference is 435 − 57 = 378, or 73.83%. The minimum on the other 63 wires is 451. The first-moment totals all pass, spanning 3,755 to 4,335 out of 8,192.

The two control circuits give a mean error of 134/1,024 = 13.09%. The [execution calibration](../../../docs/evidence/calibration/history/ibm_kingston/20261213T1309520800.json) lists a measurement error of 0.01953125 for qubit 124 under `instructions.measure` (1.953125%). This corresponds to 20 expected errors across both controls if the calibrated marginal rates transfer. The observed excess is 114 errors. It occurs across both preparations and all eight stored blocks of 64 words per preparation. Neither the control circuits nor the stored ordering separates preparation, readout, drift and simultaneous execution effects. Both earlier transfer jobs omit qubit 124.

## Observed signs

On all 256 site-pattern pairs the original rule, agreement and conditional vote give strictly correct signs. The minimum signed score is 112 for the original rule, 120 for agreement and 150 for vote. A substitution moves agreement by at most four and vote by at most two. The smallest numbers of word substitutions sufficient to defeat agreement and vote separately are 30 and 75. The two rules have zero deferrals and zero wrong joint acceptances. These measurements describe a void acquisition. Dropping the failed placement after observing it would change the case.

Reproduce the primary score from the quantum repository root with the pinned interpreter and the retained directories.

```sh
"$PYTHON" scripts/gram_standalone_report.py results/live/2026-12-13T214659.303200Z results/live/2026-12-13T200335.964588Z
```

## Exploratory calibration replay

The [simulation record](../../../docs/evidence/ghost_runs/result.chain/0005.json)
contains 25 calibration snapshots for this acquisition. For each snapshot
and each placement, average the 16 recorded total variation distances
between measured and simulated histograms separately for the first
(`_p1`) and second (`_p2`) moments. Exclude the two assignment controls
from both averages. The execution snapshot gives the largest first-moment
mean on replica 6 (0.10547) and the largest second-moment mean on replica 2
(0.14600). The same two placements lead their respective rankings on all
25 snapshots. Each comparison reuses the same hardware observations.
The rankings test sensitivity to the calibration choice. They leave
causation and independent transfer open.

The first-moment count on replica 6 for `gt32_e1pe10_x5` is 203,
split into 105 and 98 across stored halves. That individual pattern
crosses the individual diagnostic lower limit of 207 (256 minus 49) while the pooled control passes.
This descriptive screen covers 256 counts and carries no familywise significance claim. The warning and the failed assignment control occur on different replicas.
Neither changes the all-wire requirement.
