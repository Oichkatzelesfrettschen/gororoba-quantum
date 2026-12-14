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

The default mode plans only. The runner resolves draw paths from the
repository root and output paths from the working directory. Keep the
same allocated pair for the binding reproduction. Use the repository
[wrapper](../../../scripts/approved_run.sh) with one attempt and the
exact check command from [the contract](case_meta.json) only after
approval. The wrapper supplies RUN. The planning check precedes the
mandatory pre-send refresh and the receipt check.

## Offline readout

After approval, collection and charge reconciliation, run
`"$PYTHON" scripts/gram_standalone_report.py RUN CASE` from the root with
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

The [label function](../../../gororoba_quantum/pathion_gram_moment_tower.py)
sets the sign before scoring. A vote abstains on equal data and reference
bits. Consensus defers a tie or split sign. Each executed member must have
a false calibration-change flag during its shots. This check leaves drift
between circuits unresolved. The first-moment gate averages patterns
within a site. Opposite errors across patterns can cancel, so retain
individual counts without changing the prespecified eligibility test.

## Sensitivity and limits

Report health and the observed parity outcome separately even on a void
job. Record first moments by pattern, scores on each stored half and
the minimum number of arbitrary word replacements needed to turn a
strict correct result into a tie or an error. These exploratory checks
leave the primary decision unchanged.

Let s be the true label sign. For agreement the distance is
max(0, ceil(s A / 4)). Equal and opposite selectors contribute 1 and
−3 respectively. Replacing a favorable word reduces the signed margin
by four. For vote the contributions are 1, 0 and −1. The distance is
max(0, ceil(s V / 2)). A positive margin has enough favorable words
to attain the bound by replacing each with an opposite word.

The [offline replay](../../../scripts/gram_substitution_distances.py)
reports the minimum distance for each rule in stored batches of 512.
Rows follow the original manifest and the retained prefix job.

| Job | Batches | Agreement | Vote |
|---|---:|---:|---:|
| dc65flmq4uuc73ab3qtg | 3840 | 30 | 67 |
| dcepuo7amn1s73arumlg | 3840 | 54 | 70 |
| dc65eodhdvas73brvcng | 4096 | 50 | 62 |
| dc65f72nj2vs73dmanjg | 3840 | 35 | 21 |
| dcf43alorb1c738ulo5g | 4352 | 64 | 69 |

These are sensitivity counts on five long jobs. They provide no bound
on the probability of a change in calibration. Even an illustrative
independent error probability of 0.001 per pattern and site gives only
1 − 0.999^256, about 22.6%, for seeing any failure at the planned width.
The shared exposure prevents treating that calculation as measured power.

The [historical pricing comparison](../2026-11-29T063605.864320Z/CASE.md)
supplies 1.36 from one billed-to-modeled ratio. The two-second term
models fixed overhead. A short job can have a different billing ratio.

The [review record](../../../docs/archive/reviews/gram-standalone-transfer/record.md)
documents the control challenges and their disposition. Set
`GOROROBA_WORKERS=3` for ordered placement and archive replay or
`GOROROBA_WORKERS=1` for the serial check.

## Owner approval

> approved

The owner approves one guarded attempt for this standalone case on the
default Open Plan. The wrapper uses one attempt and the exact contract
check. Stop on any refusal or uncertain send. Recover and analyze only
the matching job. The approval covers 34 circuits at 512 shots, a 20 µs
delay, at least eight placements, 5 seconds expected, a 10-second ceiling
and a 20-second reserve.
