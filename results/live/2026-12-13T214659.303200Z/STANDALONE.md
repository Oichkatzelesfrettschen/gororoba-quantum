# Kingston standalone Gram transfer

**Void on assignment health.** Job dcfh52dorb1c738v77p0 completes on ibm_kingston. The [case](../2026-12-13T200335.964588Z/CASE.md) requires every physical wire to reach a contrast of at least 410 counts. Qubit 124 reaches 378. The primary inference remains open. The analysis retains every placement.

## Measurement and custody

The [submitted record](record.json) binds 34 static circuits, 512 shots each and 16 simultaneous four-qubit placements. The [collection](collect.json) holds the final 3-second charge against 5 seconds expected and a 10-second ceiling. The 17,408 circuit shots provide 278,528 four-bit observations. The [acquisition index](raw/dcfh52dorb1c738v77p0/acquisition-index.json) binds the raw publications. The compiled QPY digest matches the reviewed program. The archive reader admits every publication, its register order, histogram and within-circuit calibration flag.

## Failed control

Replica 2 uses logical order 125, 117, 124, 126. Its low selector maps to qubit 124. The [zero preparation](raw/dcfh52dorb1c738v77p0/pub_32.json) records 57 ones on this bit. The [one preparation](raw/dcfh52dorb1c738v77p0/pub_33.json) records 77 zeros. The signed difference is 435 − 57 = 378, or 73.83%. The minimum on the other 63 wires is 451. The first-moment totals all pass, spanning 3,755 to 4,335 out of 8,192.

The two control circuits give a mean error of 134/1,024 = 13.09%. Both execution calibration records list 1.953125% readout error. This corresponds to 20 expected errors across both controls if the calibrated marginal rates transfer. The observed excess is 114 errors. It occurs across both preparations and all eight stored blocks of 64 words per preparation. Neither the control circuits nor the stored ordering separates preparation, readout, drift and simultaneous execution effects. Both earlier transfer jobs omit qubit 124.

## Observed signs

On all 256 site-pattern pairs the original rule, agreement and conditional vote give strictly correct signs. Minimum signed scores are 112, 120 and 150 respectively. The smallest numbers of word substitutions sufficient to defeat agreement and vote separately are 30 and 75. The two rules have zero deferrals and zero wrong joint acceptances. These measurements describe a void acquisition. Dropping the failed placement after observing it would change the case.

Reproduce the primary score from the quantum repository root with the pinned interpreter and the retained directories.

```sh
"$PYTHON" scripts/gram_standalone_report.py results/live/2026-12-13T214659.303200Z results/live/2026-12-13T200335.964588Z
```
