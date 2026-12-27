# What makes the center of a Garnet star lose its excitation beside CZ gates?

Status: proposal. The free mock comes first. A job on Garnet waits for the owner's approval of the digest of a build on the live calibration set.

## Where the question comes from

- In the circuits of 2026-12-25, with pulses between the gates and three couplers, a CZ that finds QB8 in 1 costs it about 0.05, and a fixed share of 0.136 of the shots is lost beside that ([record](../../../../docs/evidence/iqm-garnet-shared-errors/README.md)).
- Four CZ in a row on one coupler, without pulses, cost 0.02 a gate on 2026-12-27. Both fits expect twice the error seen.
- So the number of gates is not all that counts, and the retained shots cannot separate the pulses, the couplers and the first gate: no circuit on basis states has fewer than four gates.
- One star has been read this way. Whether another star does the same is open.

## Design

One job of 100 circuits, 4,000 shots each: 50 circuits, then the same in reverse order (`scripts/iqm_loss_setting_case.py`). **Two stars play at the same time**: QB13, QB3, QB8, QB9 around QB8, and the best star around QB16 that shares no coupler with it, QB11, QB15, QB16, QB17 on the present set. All qubits stand in 1 at every gate. The center ends in 0 or in 1.

| Setting | Gates on the center | What it adds |
|---|---|---|
| nothing | 0, three times | the reading |
| one coupler, bare | 1 (twice), 2, 4, 8, 16 | the gate alone |
| one coupler, two half turns on all qubits before each gate | 1 (twice), 2, 4, 8, 16 | the pulses |
| three couplers in turn, bare | 8, 16 | the couplers |
| three couplers with the half turns | 8, 16 | both |
| the pulses with waits for gates | 0, in 4 and 16 cycles | pulses without a gate |
| waits alone | 0, in 4 and 16 cycles | T1 |
| one star with the other at rest | 4 bare; 16 with pulses and three couplers | crosstalk between the stars |

The two half turns differ in phase by 0 or π, by one sequence of a complementary pair for each end, so the mean of both ends holds the rate of a small loss that keeps its phase. The bare trains have no such protection: there, equal losses can add up or cancel.

## Rule, for each star

The excess of a setting is its wrong share of the center less that without gates, over the span of the reading: 0 is no loss, 1/2 a center that remembers nothing.

| Contrast | Formula | Least size |
|---|---|---:|
| first gate | line through the excess at 1, 2, 4 and 8 gates, read at 0 gates | 0.03 |
| pulses | with pulses less bare, at 8 and 16 gates | 0.05 |
| couplers | three less one, at 8 and 16 gates | 0.05 |
| gates | with pulses and gates less pulses and waits, at 4 and 16 | 0.05 |
| pulses without gates | pulses and waits less waits alone, at 4 and 16 | 0.05 |

**Present**: above the least size and above 3 errors. **Absent**: 3 errors below twice the least size. Undecided otherwise. The error grants every circuit an offset of 0.015 that its copy shares; circuits of one kind scattered by 0.012 on 2026-12-27. A star whose reading spans less than 0.6 in the job is void.

## Prediction

1. QB8: gates present, pulses present. The trains of the two days differ in this way, and three couplers without pulses would be the rival.
2. No prediction for the first gate, the couplers or the second star. The case is made to decide them.

**What counts against it.** Pulses absent on QB8, in a job that is not void, refutes the reading that the pulses between the gates raise the loss. Gates absent refutes a loss at the gate on that day.

## Power

Share of 400 simulated jobs in which the five verdicts are those planted, with the reading of the poor set of 2026-12-27:

| Planted | Offset 0.015 | 0.02 | 0.03 |
|---|---:|---:|---:|
| T1 alone | 1.00 | 0.98 | 0.85 |
| 0.02 at each gate | 1.00 | 0.99 | 0.89 |
| the same and 0.14 at the first gate | 1.00 | 0.98 | 0.92 |
| 0.015 a gate and 0.03 more with pulses beside a gate | 1.00 | 0.99 | 0.88 |
| 0.015 a gate and 0.03 more with three couplers | 1.00 | 0.98 | 0.90 |
| 0.015 a gate and 0.03 from the pulses alone | 0.98 | 0.96 | 0.80 |

An offset of 0.03 gives a false verdict in about one job of seven. The scatter between circuits of one cell is reported, so a job with such offsets shows them.

## Limits

- A mixture of causes gives several verdicts; the table plants one beside the loss at the gate.
- Pulses and time go together: a cycle with pulses lasts 104 ns and a bare one 40 ns. T1 of 23 microseconds makes 0.03 of the pulse contrast at 16 gates and 0.02 on average.
- The leaves stand in 1 and are not varied. All four qubits are read, and the joint errors within and between the stars are reported without a verdict.
- The second star has one or two leaves whose readout leaks. Its center reads well.
- A step at the first gate with a size below 0.1 stays undecided.

## Cost and guards

- Expected runtime about 6 s or 3 credits, ceiling 6.5 of the 13 credits that expire on 2027-01-01.
- The case plays no pulse to level 2, so a set with a contrast of 0.80 for a center and 0.85 for a leaf is enough.
- One submission. No repeat without a new approval.
