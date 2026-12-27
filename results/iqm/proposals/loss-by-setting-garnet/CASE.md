# What makes the center of a Garnet star lose its excitation beside CZ gates?

Status: proposal. The free mock comes first. A job on Garnet waits for the owner's approval of the digest of a build on the live calibration set.

## Where the question comes from

- In the circuits of 2026-12-25, with pulses between the gates and three couplers, a CZ that finds QB8 in 1 costs it about 0.05, and a fixed share of 0.136 of the shots is lost beside that ([record](../../../../docs/evidence/iqm-garnet-shared-errors/README.md)).
- Four CZ in a row on one coupler, without pulses, cost 0.02 a gate on 2026-12-27. Both fits expect twice the error seen.
- So the number of gates is not all that counts, and the retained shots cannot separate the pulses, the couplers and the first gate: no circuit on basis states has fewer than four gates.
- One star has been read this way. Whether another star does the same is open.

## Design

One job of 100 circuits, 4,000 shots each: 50 circuits, then the same in reverse order (`scripts/iqm_loss_setting_case.py`). **Two stars play at the same time**: QB13, QB3, QB8, QB9 around QB8, and the best star around QB16 that shares no coupler with it, QB11, QB15, QB16, QB17 on the present set. All qubits stand in 1 at every gate. The center ends in 0 or in 1.

| Setting | Cycles | Name |
|---|---|---|
| nothing | 0, three circuits | zero |
| one coupler, gates alone | 1, 2, 4, 8, 16 | bare |
| one coupler, two half turns on all qubits before each gate | 1 (three circuits), 2 (two), 4, 8, 16 | pulsed |
| three couplers in turn, gates alone and with the half turns | 8, 16 | bare, pulsed |
| the half turns with waits for gates | 4, 16 | idle |
| waits alone, as long as a cycle with pulses | 4, 16 | rest |
| one star at work, the other at rest | 16, three couplers with half turns | first, second |

Bare, pulsed, idle and rest form a square: gates or none, pulses or none.

The two half turns differ in phase by 0 or π, by one sequence of a complementary pair for each end, so the mean of both ends holds the rate of a small loss that keeps its phase. Bare trains have no such protection: there, equal losses add up or cancel.

## Rule, for each star

The excess of a setting is its wrong share of the center less that without gates, over the span of the reading. Its loss is −log(1 − excess), in which independent losses add. **From each contrast the value of the published errors is taken off** (PRX, CZ, T1, T2 and readout of the calibration set, by the exact simulation of the same circuits).

| Contrast | Formula | Published, QB8 and QB16 | Least size |
|---|---|---:|---:|
| gates | bare less its time, at 4 and 16 | 0.046, 0.012 | 0.05 |
| pulses | idle less rest, at 4 and 16 | 0.063, −0.007 | 0.05 |
| **pulses beside a gate** | pulsed less bare, idle and time counted twice, at 4 and 16 | −0.009, 0.000 | 0.05 |
| first gate | line through pulsed at 1, 2, 4 and 8, read at 0 | 0.002, 0.000 | 0.03 |
| couplers | three less one, at 8 and 16 | −0.005, 0.011 | 0.05 |

**Present**: beyond the published value by more than the least size and by more than 3 errors. **Absent**: 3 errors below twice the least size. Undecided otherwise. The error grants every circuit an offset of 0.02 that its copy shares; circuits of one kind scattered by 0.012 on 2026-12-27, and the coupler circuits of 2026-12-25 by 0.022 about their fit. A star whose reading spans less than 0.6 in the job is void.

## Prediction

**On QB8, pulses beside a gate: present.** Trains with pulses lost 0.05 a gate and bare gates 0.02, on two days; if the pulses are the reason, pulses and gates together cost more than the sum of both apart.

**What counts against it.** Absent, in a job that is not void. Then the two days, the three couplers or the frames made the difference, and the contrast of the couplers tells whether they did.

The other contrasts and the second star carry no prediction.

## Reading the outcome

| Verdicts present | Reading |
|---|---|
| gates alone | a loss at every gate beyond the published one |
| gates and pulses beside a gate | either the pulses raise the loss at a gate, or equal bare gates cancel a loss that keeps its phase. The bare circuits at 1, 2, 4 and 8 gates tell: a loss that cancels does not grow evenly there |
| first gate | a loss that comes early: at the first gate, or one that saturates within about three gates. The design does not separate these two |
| pulses | the half turns cost more than published, with or without a gate |
| couplers | the other two leaves cost more than QB13 does. On 2026-12-25 they cost less (0.012 and 0.036 against 0.048), so a positive value speaks for the switching of couplers |
| the same on both stars | a property of the chip or its control; on QB8 alone, one of that qubit |

## Power

Share of 400 simulated jobs in which all five verdicts are those planted, on top of the published errors of QB8:

| Planted | Offset 0.015 | 0.02 | 0.03 |
|---|---:|---:|---:|
| the published errors alone | 1.00 | 1.00 | 0.94 |
| 0.02 at each gate | 1.00 | 0.99 | 0.96 |
| 0.015 a gate and 0.14 at the first | 0.99 | 0.96 | 0.86 |
| 0.015 a gate and 0.03 more with pulses beside it | 1.00 | 0.99 | 0.90 |
| 0.015 a gate and 0.03 more with three couplers | 1.00 | 1.00 | 0.97 |
| 0.015 a gate and 0.03 from the pulses | 1.00 | 1.00 | 0.94 |
| a loss of 0.04 a gate that cancels in bare trains | 0.87 | 0.83 | 0.72 |

## Limits

- The published errors are those of the set and not of the hour. A contrast that moves by drift of the pulse errors reads as "pulses".
- The four qubits of a star all stand in 1; the state of the leaves is not varied. Level 2 is not read.
- The joint errors of all eight qubits, within and between the stars, are reported without a verdict.
- The second star is chosen by its gates, and QB11 has a readout that leaks (0.25). The verdicts use its center alone.

## Cost and guards

- Expected runtime about 6 s or 3 credits, ceiling 6.5 of the 13 credits that expire on 2027-01-01.
- The builder refuses a set with a readout contrast below 0.80 for a center or 0.85 for a leaf. No pulse to level 2 is played, so the set of 2026-12-27 passes.
- The [free mock](../../runs) takes the circuits; its bits are random and test the path alone.
- One submission. No repeat without a new approval.
