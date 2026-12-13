# Independent Kingston Gram transfer

A single new acquisition tests the [standalone prediction](../../../docs/evidence/gram-pattern-contrast/README.md).
Both parity rules classify every second moment correctly on every placement.
A 512-shot prefix of an 8,192-shot job shares its long exposure and controls.
A separate short job tests a new acquisition under concurrent errors and fresh
calibration that Aer cannot observe. The device and layouts can recur.

## Design

The [dry plan](record.json) uses the default Open Plan and 16 simultaneous
four-qubit placements. Each of 34 static circuits receives exactly 512 shots.
The 16 first moments, 16 second moments and two assignment circuits use all
64 qubits. These counts describe the dry plan. The binding plan adapts the width
to calibration and retains every placement. The plan omits the isolated arm and makes no packing-effect claim.
The [ANU draw](../../../docs/evidence/anu_qrng/draw-2026-12-13T200237Z.json)
assigns indices 0 and 1 to compilation and simulation respectively.
The hardware generates the measured words.

Require at least eight disjoint replicas at half the best placement score.
Exclude qubits 0 through 4 and 16 plus calibration exclusions. Keep one
transpiler candidate, three joint candidates and three simulation threads.
Use a 20 microsecond delay with twirling and decoupling off. The estimate
adds 2 seconds to 512 times the sum of delays and scheduled gate bounds
at 4 ns per tick. The plan gives 2.391237632 seconds. Expect 5 seconds,
cap the job and total at 10 seconds and reserve another 20 from 347 at
planning. The guard requires 1.36 times the model to fit the expectation.
These are planning bounds. Preserve the actual settled usage separately.

## Decision

1. Require the complete register archive and stable calibration during each
   circuit. On every placement require all four assignment contrasts at least
   0.8 and the mean of all 16 first moments in [0.4, 0.6]. A single health
   failure voids the entire test. Keep every site. Missing data void the test.
2. On each placement and pattern let N = 512 and W denote signed Walsh
   counts. Score agreement by 2 W12 − N and vote by (W12 − W15)/2.
   Positive selects aligned. Negative selects misaligned. A tie or wrong
   sign for either rule anywhere refutes joint transfer on valid data.
   Retain the original 8 n00 − 3 N baseline and consensus deferrals as
   descriptive outcomes. Never replace a failed comparison with consensus.
3. Report one job outcome and every site and pattern score. Shared shots
   and calibration couple outcomes. Success describes this exposure only.
   It establishes neither population reliability nor decoder superiority.
4. Require separate owner approval before a single guarded wrapper attempt.
   Stop on any refusal or uncertain send. Recover existing records only.
   Preserve raw words, timing and charges. Never retry a submission.

## Planning flags

Run from gororoba_quantum with the pinned interpreter for a fresh dry plan.

```sh
"$PYTHON" live_run.py --out ../results/live --groups pathion_gram_transfer --backends ibm_kingston --shots 512 --rep-delay 0.00002 --max-execution-seconds 10 --max-total-execution-seconds 10 --reserve-seconds 20 --min-remaining-seconds 20 --exclude-qubits ibm_kingston:0-4,16 --replica-floor 0.5 --no-isolated-reference --seeds 1 --simulation-threads 3 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-13T200237Z.json#0 --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-13T200237Z.json#1
```

## Offline readout

After approval, collection and charge reconciliation, run
`python3 scripts/gram_standalone_report.py RUN CASE` from the root with
the pinned interpreter and the two record directories. Treat a rejected
record as void. Each assignment entry is a signed count over 512 shots.
Each first-moment total has denominator 8192. Each pattern reports the
three unadjusted scores, the label sign and vote abstentions.

For each assignment circuit record any-bit errors in each four-bit word.
For sites i and j the matrix stores N times their coincident error count
minus the product of the two marginal counts. Divide by N(N−1) for sample
covariance. Divide late minus early by 256 for the change in error fraction
between stored halves. These exploratory diagnostics measure association
and order sensitivity. Stored position lacks a wall-clock interpretation.
Shared fluctuations and context dependence can produce similar values.
