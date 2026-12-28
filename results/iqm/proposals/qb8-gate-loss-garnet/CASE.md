# What does a CZ cost QB8 while it is in 1?

**Not recommended for a run as built.** A review of the plan ([record](../../../../docs/archive/reviews/qb8-gate-loss-case/README.md), "Review of the plan") found that one train length cannot tell a loss at the start of a circuit from a loss at each gate, and that the simulated device "2026-12-25" loses about half of what the shots of that day show.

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

One job of 98 circuits, 4,000 shots each: 49 circuits in two blocks, the second in reverse order, so a linear drift cancels in every mean (`scripts/iqm_gate_loss_case.py`). Every train has 16 cycles. Each circuit is read as it stands and after a half turn of QB8 and its partner (swap01).

| Circuits a block | What | Tells |
|---:|---|---|
| 24 | **trains**: QB8 starts in 1; a cycle is two half turns of QB8 and of one leaf, at the same time, and a CZ of the two; the leaf starts in 0 or in 1; two sign sequences, a and b | the rates |
| 8 | **idle trains**: QB8 in 1, all leaves in 0 or all in 1; the same pulses, and a wait of 40 ns in place of the CZ | time and pulses, subtracted from the rates of the same state |
| 4 | trains with QB13 in 1 and QB8 starting in 0 | what QB13 loses without QB8 |
| 2 | a **bare train**: 16 CZ without pulses, QB8 and QB13 in 1 | how a loss adds up or cancels in a plain train |
| 11 | starts: all in 0; all in 1 and all in level 2, twice each; QB8 alone in 1 | the reading of the three levels |

### Why two sign sequences

A gate that moves a state does so with a fixed phase, so the losses of equal gates add up or cancel. A train of equal gates can show 16 times the rate or nothing. Two half turns before each gate can give the state before the loss a sign against the state after it. With the sign s_k before gate k and the unknown phase t of one cycle, a small loss of r a gate has moved r·|Σ s_k e^{ikt}|².

The sequences a and b are a complementary pair (Golay). Their two sums add to 2·16 at every t, so **the mean of both trains holds 16 r whatever the phase**, the same as for a loss without phase. Every way out of level 1 gets the signs:

| Way out | From, to (QB8, leaf) | Signs come from |
|---|---|---|
| leak of QB8 | (1, 1) → (2, 0) | half turns of QB8 that differ in phase by 0 or π |
| given to a leaf in 1 | (1, 1) → (0, 2) | the same on the leaf |
| given to a leaf in 0 | (1, 0) → (0, 1) | half turns of the leaf that differ in phase by 0 or π/2 |

A test runs the pulses of the job through two qutrits, for each way and four phases. Random signs would reach the rate only as a mean over many draws, since one draw moves a share that varies by about its own size.

## Estimate

A half turn exchanges the readings r0 and r1 and keeps r2:

- as it stands: y = p0 r0 + p1 r1 + p2 r2
- after the half turn: y' = p0 r1 + p1 r0 + p2 r2

So p2 = (y + y' − r0 − r1) / (2 r2 − r0 − r1), and p0 − p1 = (y' − y) / (r1 − r0), for QB8 and for the leaf. The starts in 1 give r1 and r0. The start in level 2 with both readings gives r2 and the share that `prx_12` moved, so a dead pulse voids the job instead of passing.

A rate is a share after a train over 16, less that of the idle trains. For each leaf in each state it reports:

- **leak**: QB8 ends in level 2
- **given**: the leaf ends one level higher
- **decay**: QB8 ends in 0 beyond what the leaf was given
- **out**, for a leaf in 1: leak and given together

The error has two parts, carried through these formulas: the scatter between the two copies of all circuits, and an offset of 0.02 fixed by circuit, which copies cannot show. Each block draws its own phases for the pulses, so what depends on them enters the first part. The coupler circuits of 2026-12-25 leave 0.022 beside the line above, shots, time and phases included.

## Rule

Each rate is **present** if it is at least 0.003 a gate and 3 errors above 0, **absent** if it stays 3 errors below 0.003, and undecided otherwise.

The job is void if the contrast of QB8 is below 0.80, if `prx_12` moves less than 0.5 of it, or if 2 r2 − r0 − r1 is below 0.6. A leaf that fails one of these leaves the rates that need it unread.

## Prediction

1. With QB13 in 1, the pair leaves its two levels (out): present.
2. With the leaf in 1, a gate with QB13 costs QB8 at least 0.003 more than one with QB3: present.
3. QB13 in 1 loses at least 0.003 a gate more while QB8 starts in 1 than while it starts in 0: present.

**What counts against them.** If the losses are those of 2026-12-25, each of the three reads present in at least 0.99 of the simulated jobs. If there are none, in at most 0.003, or 0.021 with an offset of 0.03. So a prediction that reads undecided or absent, in a job that is not void, speaks against losses of that size on the day of the job. The second and third rest on the table above. The first rests on the leaking fit alone: "present" on the decay with QB13 in 1 and not on out would refute that fit for this pair.

## Power

Share of 1,000 simulated jobs with the verdict "present"; level 2 reads 1 in 0.92 of the shots, circuits scatter by 0.015 between copies beyond the shots, and losses keep their phase:

| Planted device | Verdict | Offset 0.02 | Offset 0.03 |
|---|---|---:|---:|
| as on 2026-12-25, both in 1: leak and given 0.014 each with QB13 | leak, given, out | 0.93, 0.92, 1.00 | 0.86, 0.86, 0.99 |
| the same day, QB9: 0.0105 each | leak, given, out | 0.73, 0.76, 0.98 | 0.67, 0.69, 0.94 |
| the same day, QB3: 0.0025 each | leak, given, out | 0.02, 0.02, 0.05 | 0.06, 0.07, 0.11 |
| given 0.020, leaf in 1 | given, out | 1.00, 0.96 | 0.99, 0.89 |
| given 0.015, leaf in 0 | given | 1.00 | 1.00 |
| decay 0.015 | decay | 1.00 | 0.98 |
| leak 0.006 and decay 0.006 | leak, decay | 0.22, 0.10 | 0.31, 0.17 |
| **no loss** | any of the 21 verdicts present | **0.03** | **0.21** |

- The three predictions read present in 1.00, 1.00 and 1.00 of the jobs on the device of 2026-12-25 with an offset of 0.02, and in 0.99 or more with 0.03.
- **An offset of 0.03 breaks the control of false verdicts**: one job in five then shows a loss that is not there. A single "present" among the verdicts that no prediction names is a lead and no result.
- With level 2 reading 1 in 0.81, 0.17 of the jobs are void and the power falls by a third; see `prediction.json`.

**The job is made to find a loss of 0.01 and more and to name its way. It does not prove the absence of one.**

## Limits

- **The rates are lower bounds.** The pair of sequences cancels the phase for a small loss. Over all phases of two simulated qutrits, a single way of 0.02 a gate reads 0.75 to 0.90 of its rate (0.86 without phase), and two ways of 0.02 at once 0.49 to 0.92 each and 0.57 to 0.81 in sum. The simulation of the power holds this. The ratio of two ways is not to be read closely.
- Half turns with an angle error move levels 0 and 1; the idle trains carry the same pulses in the same state. They pulse four qubits at a time and the trains two.
- Pulses that leak are subtracted while the CZ loses nothing; beside a real loss they lower it.
- **Untested on Garnet:** a wait of 40 ns (the shortest in a retained run is 1.1 microseconds; the documentation promises at least the requested time), `prx_12` on the three leaves, and four of these pulses at once. A longer wait raises the idle loss and lowers the rates. The idle loss is reported beside T1, which gives 0.003 a cycle.
- Shots that start in level 2 and come back during a train lower the leak.
- The starts put four qubits in one level and the trains two of them. The start with QB8 alone in 1 measures this for level 1, and the analysis reports it. By the same review, crosstalk of the readout of 0.02 between the two would shift out by 0.003 a gate.
- A leaf in 1 relaxes by about 0.05 over a train, so its rates mix in that much of the other state.
- The job does not repeat the coupler circuits of 2026-12-25. It tests a cause of their scatter and not whether the scatter follows the circuit or the moment.

## What the answer changes

- **Leak or given:** a kernel circuit on this star is compiled so that QB8 meets that leaf in 1 less often, and the noise model gains the third level of the qubit named. If the loss keeps its phase, the signs of the frames can be chosen to cancel it.
- **Decay:** the noise model gains a damping that depends on the pair and its state.
- **All undecided:** the losses are below about 0.01 a gate, or this day differs from 2026-12-25.
- The rates by leaf tell which coupler to avoid in each case.

## Cost and guards

- Expected runtime 6.4 s, billed as 7 s or 3.5 credits; the submit path allows for 4.0 (the last job of 88 circuits took 4 s and 2 credits); ceiling 6.5 of the 13 credits that expire on 2027-01-01.
- The dry run of the submit path passes (98 circuits, its own ceiling 4.0 credits). It does not test whether the service accepts the untested steps.
- **The builder refuses a calibration set in which the heralded readout has a contrast below 0.92 for QB8 or 0.88 for a leaf, or a leakage above 0.05**, or that lacks one of the gates. The set of 2026-12-27 fails.
- Garnet has renewed its set about 02:40Z each day.
- The mock calibrates no pulse to level 2, so the case has no mock run.
- One submission. No repeat without a new approval.
