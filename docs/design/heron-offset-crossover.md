# Separating gate frames from timing on a packed Heron kernel map

The [Kingston case](../../results/live/2026-11-30T074018.802086Z/CASE.md) leaves a missing control.
The gate arm and the ordinary XX arm share the routed input. Their decoupling schedules contain
59,028 and 15,101 pulses across the program. The observed change mixes both interventions.
The [complex map](../evidence/a5-complex-kernel-map/README.md) names this ambiguity in A5-632.
The proposed experiment measures the device response within one calibration. It confers no execution approval.

## Audit and predictions before the offline checks

| Question | Evidence and search | Prediction | Falsifier and check |
|---|---|---|---|
| Can the dense schedule carry a control? | The [gate program](../../results/live/2026-11-30T191214.401663Z/submitted-program.json) maps PUB names to parameterized circuits and Samplomatic programs. Inspection of UniformPauli shows identity at index zero. | Fixing every frame to identity preserves the input operator up to global phase on every six-wire region. A nonidentity frame changes angles and preserves that operator. | Compare each region with its input QPY at the same measurement order. Reject a relative Frobenius error above 0.0001, an extra operation outside the local region or a changed measurement. A planted terminal X must fail. |
| How many placements fit? | The [retained Target](../evidence/heron_platform/targets-v2.json) and the gate job's record give the physical graph and a fork with arm lengths 1, 2 and 2. | More than eight physically buffered forks fit Kingston after the corner and recorded quality cuts. | Enumerate embeddings, maximize disjoint sets separated by a physical edge gap and verify the packing. Eight or fewer refutes the prediction. A topology bound leaves the score floor and actual compilation open. |
| Can more shots buy a portable result? | [Paired readings](../../results/live/2026-11-30T074018.802086Z/readout.json), jobs 2 and 3, give eight differences. | At their observed scatter, even 26 independent tiles fall below 80% two-sided paired t power at a 0.015 shift and alpha 0.05. | Recompute scatter from the collections and solve the noncentral t model. Power at least 0.8 refutes the sizing claim. The old arms confound timing and frames, so this is a sensitivity calculation. |
