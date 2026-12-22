# Tuna-17 bracketed drive-context test and its single-drive stage (draft case)

Status: draft. Nothing is approved and nothing is submitted, the QX twin included; no generator exists. A written case with
its generator, circuits, tests and twin follows only after the owner reads this draft. The case follows the crosstalk arm
of the [interleaved characterization](tuna17-interleaved-characterization-2026-11-20.md) and its
[case](../../../results/quantum_inspire/cases/characterization_interleaved_tuna_17/CASE.md) ("Follow-up"). It is separate from the
single-qubit arm of [issue 941](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/issues/941), whose scope is
eight ladder failures and q1 at three pulse counts and two delays.

## Question

The crosstalk arm flags 29 of 98 contrasts on 15 qubits: a qubit reads differently when only its coupler class is driven
than when all 17 qubits are driven. Do those differences return under repetition, and does each qubit that shows one read
differently again when it is driven alone?

## What the retained data show

[circuit_repeats.json](../../evidence/qi-tuna17-interleaved-rounds/circuit_repeats.json), from `circuit_repeats.py` beside it, is
exploratory: it was computed after the flags were read.

- The all-17 circuit at 128 pulses ran in two batches 78.0 s apart with identical bytes. The two readings differ beyond
  the flag threshold of 3.49 on 15 of 17 qubits, with a root mean square difference of 0.140. The flag's job-level sigma is
  0.0034 on 14 qubits and at most 0.0055. It comes from readout anchors, which hold no ladder.
- Of the 13 contrasts flagged at 128 pulses (12 class contrasts and q2 of the q1/q2 pair), 12 are smaller than the repeat
  difference of the same qubit. The exception is q1, at 0.0375 against 0.0370.
- Repeated delay circuits of the interleaved arm, 191 to 729 s apart, differ by 0.039 to 0.105 (root mean square over
  qubits) at 0.5, 1 and 2 times T, by 0.013 to 0.014 at 4 T, and by 0.004 to 0.008 at 8 and 12 T.

Three limits keep this short of a refutation. Each registered contrast compares jobs of one batch, about 8 to 20 s apart,
and no batch repeats a driven circuit. Both repeated jobs ran third in their batches after different circuits, so elapsed
time and job history are confounded. The 256-pulse and T1 conditions have no repeat: q15 moves by 0.002 between the
128-pulse repeats and by 0.38 in its 256-pulse contrast (raw P(1); 0.41 after readout normalization). The flags are
therefore unresolved between drive context and job-to-job scatter.

Two further readings of the same batches ([readout_context.json](../../evidence/qi-tuna17-interleaved-rounds/readout_context.json), from
`readout_context.py` beside it) bound two rival explanations:

- Readout of the neighbors alone: with the other class prepared in 1 right before readout, a qubit prepared in 0 moves by at
  most 0.020 (q15). The preparing pulses run in that circuit too, so the figure bounds both effects together. Each of the 27 flags is at least 3.4 times the shift of its qubit. The batch holds no circuit with every
  qubit in 1, so the shift of a qubit prepared in 1 stays unmeasured.
- Job order: queue order and finish order agree in all 30 batches of the series, and each job enters the queue 0.03 to
  0.24 s after the previous one finishes.

## Why a simulation cannot answer it

A noise simulation takes the scatter between jobs and any drive-context term as inputs and returns them. The retained
series holds no batch with a repeated driven circuit, so neither quantity can be separated from it.

## Stage 1: bracketed contrasts

Four conditions, which hold 27 of the 29 flags: the `X90` ladder at 128 and 256 pulses, and T1 waits of 250 and 1,000 cycles
(5 and 20 us). Each condition runs with class A = {0, 4, 5, 6, 10, 11, 12, 16} and with class B' = {1, 3, 7, 8, 9, 13, 14, 15}.
The circuits are the retained texts, unchanged. The two flags left out are q15 at 32 pulses and q2 in the q1/q2 pair.

A batch holds three jobs, two of one drive context and one of the other: four batches [all, class, all] and four
[class, all, class] for each condition and class, in an order drawn at generation from a retained QRNG draw. Every batch thus
carries its contrast and a repeat of one driven circuit.

| Stage | Batches | Jobs | Shots per job | Shots | Expected execution | Credits |
|---|---|---|---|---|---|---|
| 1, bracketed contrasts | 64 | 192 | 2,048 | 393,216 | 710.1 s | 0 |
| 2, single drive, at most six flags | 48 | 144 | 2,048 | 294,912 | 530.7 s plus waits | 0 |

Seconds follow the model of the predecessor (2.6 s per job, 0.53 ms per shot and the wait). The backend is Tuna-17 (type 7). At
the predecessor's pace of about 70 s per batch, stage 1 spans about 75 minutes.

The 256-pulse condition runs first and can be approved alone: 16 batches, 48 jobs, 98,304 shots, 176.9 s. It holds the two
largest retained contrasts (q15 and q4) and gives the first scatter within a batch. The levels below stay those of 27 flags
whether or not the other three conditions follow.

Shots are a quarter of the predecessor's because scatter sets the error: the largest binomial standard error at 2,048 shots
is 0.011, against a repeat difference of 0.140.

### Statistics

- Contrast of a batch: each adjacent difference is the class reading minus the all-17 reading in raw P(1), whichever of the two
  ran first. When the single job runs between the other two, the contrast is the mean of its two differences, and a linear
  drift cancels. When it runs first or last, the contrast is its one adjacent difference, and a linear drift enters with the
  sign of the order. The executed order comes from `finished_at` and must agree with `queued_at`; a batch where the two differ
  has no known order and is void. 4 of the 8 retained crosstalk batches ran out of their listed order, so no batch is dropped
  for that alone.
- Drift: the eight contrasts of a flag are fitted by least squares with two terms, the effect and a drift per job slot. The
  drift regressor is 0 for a bracketed batch, +1 when the class job follows its all-17 neighbor and -1 when it precedes
  it. The fit needs a regressor that varies over the eight batches. If every batch is bracketed the drift term is dropped,
  which leaves 7 degrees of freedom and a critical value of 4.269. If all eight carry the same nonzero sign, effect and
  drift cannot be told apart and the flag is `unresolved`. The record also gives the mean of the bracketed batches alone.
- Scatter of a batch: the difference between its two jobs of one circuit. Per condition, Q is the mean square of this
  difference over batches and qubits, divided by the variance the retained flag assumes (binomial plus twice the flag sigma
  squared).
- Per flag: a one-sided t test of the fitted effect against zero, in the sign of the retained raw P(1) contrast (`sizing.rows` of
  the record), at 0.05 / 27. The critical value is that of the fit: 4.597 at 6 degrees of freedom with the drift term, 4.269
  at 7 without it.

### Decision rule

Per flag, in this order:

1. `unresolved`: effect and drift are collinear, so the fit does not separate them.
2. `reproduced`: t reaches the critical value of its fit in the retained sign.
3. `bounded`: with the effect multiplied by the retained sign, its one-sided 95 percent upper limit is below half the size of
   the retained contrast.
4. `unresolved`: none of these.

For the series:

- One or more `reproduced`: stage 2 is proposed for those flags, at most six, the largest t first.
- None `reproduced` and at least 14 of 27 `bounded`: the flags read as job-to-job scatter and stage 2 is not proposed.
- Otherwise the question stays open, and the measured scatter sizes any later design.

With the 256-pulse condition alone, its 6 flags get their labels and the first rule applies to them. The second rule needs all
27, so a pilot without a `reproduced` flag leaves the series open.

The all-17 circuit changes the neighbors' drive and their state at readout together, so a `reproduced` flag names
drive-and-readout context until the readout control below separates them.

### Readout control

Four batches of three jobs, two for each class, read the neighbors' state without a ladder in the same session as the
256-pulse condition: [class in 1, all 17 in 1, class in 1] for a qubit in 1, and [none in 1, other class in 1, none in 1] for a
qubit in 0. The retained shifts of 2026-11-20 size the control and enter no verdict. They add 12 jobs, 24,576 shots and about 44 s
at 0 credits, which the table above leaves out: 204 jobs, 417,792 shots and 754.3 s with stage 1, or 60 jobs, 122,880 shots and
221.1 s with the 256-pulse condition alone.

- Orientation: each control shift is the class reading minus the all-17 reading, like the fitted effect, and all three are multiplied by the
  sign of the retained contrast. The readout allowance of a qubit is the larger of its two oriented shifts, and 0 when both are negative.
- Reading: a `reproduced` flag reads "beyond the population readout shift" when its oriented effect exceeds that allowance by 3 standard
  errors of the difference, which combines the error of the fit with that of the shift. The two repeated readings of a control batch bound its
  scatter. Otherwise the flag keeps the name drive-and-readout context.
- Limit: the control prepares basis states. An imperfect `X90` ladder can leave coherence, and a readout with an off-diagonal response could
  shift such a state while both basis states stay put. The verdict therefore excludes a readout effect of populations and does not
  name the neighbors' drive as the cause. A ladder followed by a dephasing wait, in the same session, would test that remaining path.
- Prediction, recorded 2026-12-22: the shift of a qubit in 1 stays below 0.05 on every qubit. Falsifier: any qubit at 0.05 or more.

### Predictions, recorded 2026-12-22 before any run

- Q separates three readings of the scatter (`sizing.expected_q`): 1 when jobs of one batch do not scatter, 15 when the scatter
  grows with elapsed time as a random walk, and 94 when each job draws its own offset. The retained repeat spans 78 s, so it
  fixes none of the three at 8 to 16 s. Prediction: Q is at least 4 at both ladder conditions. Falsifier: Q at most 1.5 at both,
  which leaves the retained flag errors standing within a batch. Between 1.5 and 4 the scatter is real and smaller than both
  models, and the power table is computed again from the measured value.
- At most 9 of the 27 flags are `reproduced`. Falsifier of the scatter reading: 14 or more.
- q15 at 256 pulses is `reproduced`; its retained raw contrast of 0.38 is 2.7 times the root mean square repeat difference over the qubits
  at 128 pulses.

### Power

Two models of the scatter bracket the retained repeat. Both carry the 128-pulse value to every condition, which is an assumption
that stage 1 itself tests, and both take half the batches as bracketed and the others as balanced in drift sign. Every batch is
submitted bracketed; the half reflects the 4 of 8 retained batches that the service reordered.

| Scatter model | Standard deviation of a batch contrast | Contrast found with power 0.8 | Flags with power 0.8 or more |
|---|---|---|---|
| Random walk, scaled from 78 s to 8 s | 0.041 | 0.085 | 5 of 27 |
| Independent offset per job | 0.131 | 0.269 | 1 of 27 |

Under the second model a null series reads `unresolved` on most flags, and the useful result is the measured scatter. More
batches, and not more shots, would raise the power.

## Stage 2: single drive

Stage 2 is a separate approval. For each `reproduced` flag, eight batches repeat its condition as [all, alone, all] and
[alone, all, alone], four of each, where `alone` drives the flagged qubit only. The statistic is the same, and the family is the
flags carried over: at six flags the two-sided level per flag is 0.05 / 6.

- Prediction: the alone reading departs from the all-17 reading in the sign of the class contrast.
- Falsifier: the upper limit of rule 3 holds for the alone contrast, so removing the class partners removes the
  effect and the partners' drive carries it.

The first estimate of 3 jobs per flagged qubit (about 45 jobs) has no repeat of a driven circuit and could not separate a
drive effect from the scatter above.

## Admission

- The owner approves each stage and the QX twin separately.
- The device accepts jobs. Tuna-17 read offline on 2026-11-27, with the provider's disk fault open (issue 941), and again
  on 2026-12-22 from the public status dashboard.
- The submit gate, the account queue rule and the per-batch records are those of
  [tuna17-interleaved-submit-gate.md](tuna17-interleaved-submit-gate.md).
- The retained QRNG draw for the order is named in the written case.

## What each result changes

- Stage 1 either upholds the flagged reading per qubit, or narrows the claim
  `qi-tuna17-interleaved-characterization-verdicts` to job-to-job scatter. The count of 29 flags stands either way, as
  the outcome of the registered rule.
- The measured scatter within a batch sizes every later Tuna-17 contrast of driven circuits, including the arm of issue 941.
