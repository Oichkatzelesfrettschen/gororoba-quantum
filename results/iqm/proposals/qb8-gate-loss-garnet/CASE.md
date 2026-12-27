# What does a CZ cost QB8 while it is in 1?

Status: proposal. Nothing is sent. The case is built on the calibration set of 2026-12-25 and is rebuilt on the live set before a job. The job waits for the owner's approval of the digest of that build.

## Where the question comes from

In the coupler check of 2026-12-25, Z-basis circuits that should read alike scatter by 0.03 to 0.05 on QB8, the center of the first Garnet star. The 32 circuits differ in their Pauli frames, so QB8 spends a different number of gates in 1. Lines through the retained counts (exploratory: found by looking, after several other readings of the same data) give the wrong share that one CZ adds:

| CZ with | QB8 reads wrong, gate finds it in 1 | The leaf reads wrong, both in 1 | The leaf reads wrong, QB8 alone in 1 |
|---|---:|---:|---:|
| QB13 | 0.023 ± 0.002 | 0.023 ± 0.004 | −0.002 ± 0.003 |
| QB3 | 0.007 ± 0.002 | 0.021 ± 0.005 | 0.002 ± 0.005 |
| QB9 | 0.017 ± 0.002 | 0.027 ± 0.009 | −0.013 ± 0.007 |

- The first column averages over the state of the leaf. Split by it, the cost with both in 1 and with QB8 alone in 1 is 0.031 and 0.019 (QB13), 0.024 and 0.012 (QB9), 0.008 and 0.010 (QB3), each ± 0.003 to 0.005.
- **A gate that finds QB8 in 0 costs it nothing that shows:** 0.001 ± 0.001.
- T1 of QB8 (23 microseconds) gives 0.003 over the 72 ns of a gate and its pulses.
- **The leaf does not gain what QB8 loses.** An exchange of the excitation would make the leaf read 1 for 0 when QB8 alone is in 1.
- This line takes up 0.93 of the variance, the difference between short and long trains included. A line of equal size that sees the leaf and the final bits but not the state before the gate takes up 0.86, and one that treats the leaves alike 0.81. In those circuits the number of pulses and the duration grow with the number of gates, so the data cannot tell a cost of the gate from one of the time or the pulses.

The [record of the center dropout](../../../../docs/evidence/iqm-garnet-center-dropout/README.md) names a fit in which QB8 leaves its two levels at the gates, and says that fresh shots have to test it.

## Design

One job of 94 circuits, 4,000 shots each: 47 circuits in two blocks, the second in reverse order, so a linear drift cancels in every mean (`scripts/iqm_gate_loss_case.py`). Every train has 16 cycles and is read as it stands and after a half turn of QB8 (swap01).

| Circuits a block | What | Tells |
|---:|---|---|
| 24 | **trains**: QB8 starts in 1; a cycle is two half turns of QB8 and a CZ with one leaf, which is in 0 or in 1; two sign sequences, a and b | the rates |
| 4 | **idle trains**: the same pulses, and a wait of 40 ns in place of the CZ | time and pulses, subtracted from the rates |
| 6 | **bare trains**: 16 CZ without pulses, leaf in 1 | how a leak adds up or cancels in a plain train |
| 6 | trains with QB8 starting in 0, leaf in 1 | heating, and what a leaf in 1 loses alone |
| 7 | starts in 0, in 1 (twice), and in level 2 | the reading of the three levels |

### Why two sign sequences

A CZ that leaks does so with a fixed phase, so the leaks of equal gates add up or cancel. A train of equal gates can show 16 times the rate or nothing. Two half turns multiply level 1 by +1 or −1 and leave level 2 alone. With the sign s_k before gate k and the unknown phase t of one cycle, a small leak r a gate puts r·|Σ s_k e^{ikt}|² into level 2.

The sequences a and b are a complementary pair (Golay). Their two sums add to 2·16 at every t, so **the mean of both trains holds 16 r whatever the phase**, the same as for a leak without phase. Random signs would reach this only as a mean over many draws: in the simulation a leak of 0.020 was then found in 0.08 of the jobs, against 1.00 with the pair. The difference between a and b shows whether the leak keeps its phase.

## Estimate

A half turn exchanges the readings r0 and r1 and keeps r2:

- as it stands: y = p0 r0 + p1 r1 + p2 r2
- after the half turn: y' = p0 r1 + p1 r0 + p2 r2

So p2 = (y + y' − r0 − r1) / (2 r2 − r0 − r1), and p0 − p1 = (y' − y) / (r1 − r0). The start in 1 gives r1 and r0. The start in level 2 with both readings gives r2 and the share that `prx_12` moved, so a dead pulse voids the job instead of passing. A rate is the share after a train over 16, less that of the idle trains.

The error comes from the scatter between the two copies of all circuits, carried through these formulas. The trains with both qubits in 1 use their own scatter where it is larger, since a drift of the phase would move them alone.

## Rule

For each leaf and each of its states, falling to 0 and leaving the levels are **present** if the rate is at least 0.003 a gate and 4 errors above 0, **absent** if it stays 4 errors below 0.003, and undecided otherwise.

The job is void if the contrast of QB8 is below 0.80, if `prx_12` moves less than 0.5, or if 2 r2 − r0 − r1 is below 0.6.

## Prediction

1. With QB13 in 1, QB8 leaves its two levels: present.
2. With the leaf in 1, a gate with QB13 costs QB8 at least 0.003 more than one with QB3: present.
3. QB13 in 1 loses at least 0.003 a gate more while QB8 starts in 1 than while it starts in 0: present.

"Absent" on any of them refutes it. "Absent" on the first refutes the leaking fit for this pair. The second and third rest on the table above; the first rests on the fit alone.

## Power

One simulated job gives every pair another device. Share of 1,000 jobs with the right verdict, level 2 reading 1 in 0.92 of the shots; scatter is that of a circuit beyond its shots (0.013 to 0.018 between copies on 2026-12-27):

| Planted device | Verdict | Scatter 0 | 0.015 | 0.015, leaks keep their phase | 0.03 |
|---|---|---:|---:|---:|---:|
| falls at 0.015 | fall present | 1.00 | 1.00 | 1.00 | 1.00 |
| leaves at 0.020 | leak present | 1.00 | 1.00 | 1.00 | 1.00 |
| leaves at 0.024, comes back at 0.17 (without phase) | leak present | 1.00 | 0.95 | 1.00 | 0.24 |
| falls and leaves at 0.006 each | fall present, leak present | 1.00, 1.00 | 0.97, 0.64 | 0.92, 0.71 | 0.32, 0.05 |
| leaves at 0.005 | leak present | 1.00 | 0.50 | 0.54 | 0.05 |
| nothing beyond time and pulses | fall absent, leak absent | 1.00, 1.00 | 0.41, 0.11 | 0.46, 0.11 | 0.04, 0.01 |

The rest are undecided. Wrong verdicts stay at or below 0.002 for each entry. The readings 0.81 and 0.99 of level 2 stand in `prediction.json`; at 0.81 up to a fifth of the jobs is void.

**The job is made to find a loss of 0.01 and more. It seldom proves the absence of one.**

## Limits

- An offset that belongs to one circuit and repeats in both copies does not enter the error.
- The pair of sequences cancels the phase for a small leak. At 0.02 a gate, terms of the next order remain; the simulation holds them.
- The method takes the half turns to leave level 2 alone. A leak of the pulses themselves appears in the idle trains and is subtracted.
- Shots that start in level 2 and come back during a train lower the leak.
- A leaf in 1 relaxes by about 0.05 over a train, so its rates mix in that much of the other state. An exchange with a leaf in 0 counts as a fall; the gain of the leaf is reported beside it.
- A rate understates a loss that saturates or comes back.

## What the answer changes

- **Leaves:** a kernel circuit on this star is compiled so that QB8 meets QB13 in 1 less often, and the noise model gains a third level. If the leak keeps its phase, the signs of the frames can be chosen to cancel it.
- **Falls:** the noise model gains a damping that depends on the pair and its state.
- **Neither with any leaf:** the loss belongs to time and pulses, and the leaking fit is dropped.
- The rates by leaf tell which coupler to avoid in either case.

## Cost and guards

- Expected 6.1 s, about 3 credits (the last job of 88 circuits took 4 s and 2 credits); ceiling 6.5 of the 13 credits that expire on 2027-01-01.
- **The builder refuses a calibration set in which the heralded readout of QB8 has a contrast below 0.92 or a leakage above 0.05**, or that lacks one of the gates. The set of 2026-12-27 fails.
- Garnet has renewed its set about 02:40Z each day.
- The mock calibrates no pulse to level 2, so the case has no mock run.
- One submission. No repeat without a new approval.
