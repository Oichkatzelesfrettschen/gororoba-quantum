# Review record: the gate-loss case for QB8 on Garnet

Case: `results/iqm/proposals/qb8-gate-loss-garnet/CASE.md`. The design changed four times under review. Heads are commits of the branch before its merge.

| Round | Reader | Head | Verdict |
|---|---|---|---|
| 1 | agy (Neon high) | 64f65bbc1 | fix first |
| 2 | OpenCode (iceman-free) | a8a138ff2 | fix first |
| 3 | Advisor | 5b987fca3 | fix first |
| 4 | agy (Neon high) | beb9a8283 | fix first |
| 5 | OpenCode (iceman-free) | 8e8013b23 | ready |
| 6 | Advisor | 0fe1cb894 | fit to put to the owner, with corrections |

## Round 1

| Finding | Check | Disposition |
|---|---|---|
| The estimator takes level 2 to read as level 1; a leak then reads as a fall or is misstated | derivation repeated: the bias is p2 (r1 − r2) / contrast | fixed: both readings are solved for three levels |
| A start in level 2 with one reading passes a dead prx_12 | confirmed by the formula | fixed: two readings give the share moved; round 4 found that the test planted a weak pulse and not a dead one |
| The error omits scatter of the starts and offsets fixed by circuit | confirmed | fixed: every circuit enters the error; an offset of 0.01 is granted (round 3) |
| Leaves pooled though they differ threefold | recomputed from raw counts: 0.0226, 0.0073, 0.0174 | fixed: one rate per leaf |
| Equal gates add up or cancel | confirmed | fixed in two steps, rounds 2 and 3 |
| No idle control | confirmed | fixed: idle trains |
| Start circuits late in both blocks; drift enters | confirmed | fixed: the second block mirrors the first |
| Ten circuits billed and not read | confirmed | fixed: every circuit is read |
| Ceiling overrides the sized one; runtime misquoted | confirmed | fixed: the sized ceiling is used, the bill is quoted at 7 s |
| Default implementation, gate order and heralded contrast unchecked | confirmed | fixed in the builder |
| Scatter between copies labeled as between circuits | confirmed | fixed in the text |
| The retained fit does not separate gates from time and pulses | confirmed: they grow together in those circuits | stated in the case; the idle trains separate them |
| Heating and a leaf that decays can hide a loss | heating is planted at 0.001, relaxation at T1 | planted; the larger values of the reader are not |
| Repeat coupler circuits of 2026-12-25 in the job | the case does not | open: a question for the owner |

## Round 2

| Finding | Check | Disposition |
|---|---|---|
| Random half turns do not scramble the phase between levels 1 and 2 | refuted: two half turns of phases p and q multiply level 1 by −exp(i (q − p)) and leave level 2; a simulation of three levels agrees | no change for this reason |
| A leak that keeps its phase is not simulated | confirmed; with random phases a planted leak of 0.020 was found in 0.08 of the jobs (a run that is not retained) | fixed: complementary sign sequences |
| The rate by leaf hides the state of the leaf | recomputed: 0.031 and 0.019 for QB13 | stated in the case; the job measures both states |
| Offsets fixed by circuit | confirmed | fixed in round 3 |
| The half turn lasts 20 ns, not 16 | the calibration set gives 16 ns | refuted |
| Exchange with the leaf counts as a fall | confirmed | fixed in round 3: the leaf is solved for three levels too |

## Round 3

| Finding | Check | Disposition |
|---|---|---|
| The signs protect the leak of QB8 alone; a loss to the leaf keeps its phase | confirmed: half turns of QB8 that differ by 0 or π give levels 0 and 1 the same sign | fixed: the leaf takes half turns too; a test runs the job's pulses through two qutrits for four ways and four phases |
| Offsets fixed by circuit are unplanted | planted at 0.01 and 0.02 | fixed: granted in the error; the size was raised in round 4 |
| The submit path is untested | dry run passes; the wait of 40 ns stays untested on Garnet | stated as a limit |
| The case replaces what the owner approved | confirmed | open: a question for the owner |

## Round 4

| Finding | Check | Disposition |
|---|---|---|
| Prediction 3 counts QB13 in level 0 only and misses its rise to level 2 | confirmed in the code | fixed: it counts what QB13 keeps in 1 |
| Prediction 3 is read when QB13 is unread | confirmed | fixed, with a test |
| A dead prx_12 divides by zero | confirmed | fixed: a floor on the share moved; the test plants 0 |
| No idle control for leaves in 0; the control with QB8 in 0 has one sequence and wrong signs | confirmed | fixed: idle trains for both states, both sequences and quarter steps on QB8; the control runs for QB13 alone |
| "Absent" can hardly refute prediction 1; the plan does not hold the predictions | confirmed by the size of the error; the rates of 0.003 to 0.005 are the reader's | fixed: the plan simulates the predictions on a device as on 2026-12-25 and on one without losses, and the text states what "undecided" means |
| An offset of 0.03 gives false verdicts in one to two jobs of five | confirmed | granted offset raised to 0.02 and the threshold set to 3 errors; the rate at 0.03 (0.21 of jobs) stands in the case |
| At 0.02 to 0.03 a gate the pair of sequences reads low, more with two ways at once | recomputed with two qutrits: 0.75 to 0.90 of the rate for one way of 0.02, 0.57 to 0.81 for the sum of two | stated as a limit: the rates are lower bounds |
| Leaking pulses and crosstalk of the readout between four and two qubits | sizes are the reader's | stated as limits |
| Split by the state of the leaf, "0.08 of the jobs" and the scatter of 2026-12-27 lack a record | confirmed | the split is in `seen()`; the figure is dropped; the scatter is no longer quoted |
| prx_12 on the leaves and four at once are untested | confirmed | stated as a limit |
| The reader of the shots has no test | confirmed | fixed |

## Round 5

| Finding | Check | Disposition |
|---|---|---|
| All dispositions of round 4, the circuits of each arm and the numbers of the case hold | run by the reader | none needed |
| "3.5 credits" stands in no stored field, while the submit path computes 4.0 | confirmed: 3.5 is the expected runtime rounded up to 7 s at 0.5 a second; 4.0 adds a fixed time | the case names both |
| The power rests on a model of three states for each way and not on two qutrits | confirmed | the sizes for two qutrits stand among the limits; accepted |

## Round 6

| Finding | Check | Disposition |
|---|---|---|
| The dry run was made on an earlier build of 94 circuits | confirmed | repeated on the build of 98 circuits (cases.json 6d6f1611): passes, ceiling 4.0 |
| The gate command and its time are unchecked | run as in ci/gates.json: passes in 12 s on 12 threads | none needed |
| The withdrawn first reading stands in a commit body alone | confirmed | recorded below |
| The thresholds changed after simulated rates were seen | confirmed: 4 errors and an offset of 0.01 became 3 and 0.02 | stated here; no data of the job existed |
| The share kept of circuits in level 2 is assumed | read in the run of 2026-12-27: 0.67 of the shots, 0.66 in the others | 0.6 stands |
| The rate without losses holds at the granted offset only | confirmed: 0.007 to 0.021 at 0.03 | stated in the case |
| Crosstalk of the readout can be measured from the starts | confirmed | the analysis reports it |

## Withdrawn

A first case tested whether QB8 reads wrong more often when QB13 ends in 1: 0.054 ± 0.010 in 12 pairs of circuits of 2026-12-25. With the time that QB8 spends in 1 in the fit the effect falls to 0.020 ± 0.011. The case was replaced before a review.
