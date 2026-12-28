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

## Review of the plan

On 2026-12-27 agy (Neon high) and OpenCode were asked whether the job asks the right question. Both say fix first. The checks below are exploratory, on the 32 circuits on basis states of 2026-12-25; their scripts are not retained.

| Finding | Check | Disposition |
|---|---|---|
| The job measures a side effect of the kernel loss | a loss of QB8 at the fitted rates gives a log loss of 0.22 to 0.27 against an excess of 1.2 to 1.4 over the published errors on e_1 + i e_18, and 0.07 against 0.63 to 0.70 on e_1 + i e_10; at twice the rates 0.44 to 0.55, and 0.14 | confirmed at the fitted rates |
| One depth cannot tell a loss at the start from a loss a gate (revised below) | the retained circuits hold 6 to 24 CZ gates; the constant of 0.13 is an extrapolation. A simulated loss at the start of 0.11 with twice the planted rates gives a constant of 0.17 and a mean of 0.23; three times the rates without a start give 0.14 and 0.25; the shots give 0.14 and 0.25 | confirmed: open, and the job as built leaves it open |
| The planted device "2026-12-25" matches the shots | it gives slopes of 0.016, 0.005 and 0.012 and a mean of 0.13 against 0.023, 0.008, 0.018 and 0.25 | refuted: the losses are planted too small, so the stated power is no forecast for that day |
| The shots refute the exchange by 7 to 12 errors | joint errors a gate with both in 1: 0.003 ± 0.001 (QB13), 0.0014 ± 0.0011 (QB9); the planted device with other errors beside it gives 0.009 ± 0.005 and 0.006 | overstated: too large for QB9 by about four errors, open for QB13 |
| The loss of a leaf beside QB8 in 1 omits its own time in 1 | with that time in the fit the variance explained rises from 0.72, 0.70, 0.57 to 0.92, 0.95, 0.87 and the loss falls from 0.023, 0.021, 0.027 to 0.011, 0.016, 0.013 | confirmed |
| Copies of the coupler circuits come first (OpenCode) | they repeat 10 and 24 gates and add no shorter circuit | declined as the first job |
| A ladder of gate counts comes first (agy) | 48 circuits with 0, 1, 2, 4, 8 and 16 gates take 3.3 s, about 2 credits, ceiling 4.0 | proposed to the owner in place of this job |

### Revision after a wider review

On 2026-12-27 grok, vibe (GLM 5.3), agy and OpenCode read results, value, analyzers and raw shots. Two rows above change; the numbers are now retained in [iqm-garnet-shared-errors](../../../evidence/iqm-garnet-shared-errors/README.md).

| Finding | Check | Disposition |
|---|---|---|
| Three times the rates without a start do not meet the circuits one by one (grok) | confirmed: left-out cells miss by 0.055 without a start and 0.024 with one | the two do not fit alike; a fixed share is favored, and whether it comes at the start stays open |
| The share of the kernel loss has no retained script (grok) | confirmed | retained; with saturation the share is 0.2 to 0.5 and not 0.1 to 0.23 |
| No tool reads joint errors by shot (agy) | confirmed and run | retained |
| The time share of 0 on Kingston is a negative value set to 0 (grok, agy) | confirmed: mean −0.0005 | "no time part seen", not "none" |
| No drift within a circuit is tested by spectrum (agy) | run on 469 bit streams: none beyond chance | not retained |
| Shots of consecutive number are independent (OpenCode) | same direction as the spectra | none needed |
| Failing labels form a coset (OpenCode) | 10 of 23 sets, all of size 1, 2 or 4 | no law |
| The built case has no consequence outside this star (vibe) | agreed | the ladder is proposed in its place |

### Review of the two evidence records

agy (Neon high) and OpenCode (iceman-free) on 63e3303dd, both fix first.

| Finding | Check | Disposition |
|---|---|---|
| Shared errors do grow, in five of six pairs (both) | confirmed | text corrected |
| The dropout models do not give the shared errors (agy) | by the reader's run | the sentence that claimed agreement is replaced |
| A loss at the start equals an offset at the end (agy) | confirmed by the formula | renamed to a fixed share |
| The kernel table leaves the fixed share out (agy) | confirmed | column renamed |
| Six of 27 angles cancel in echo pairs (agy) | confirmed | removed; 21 are left |
| The identity frame trains and is not scored (both) | confirmed | out of the choice, scored by itself: 0.60 |
| Before and after the CZ are one phase (both) | confirmed | text says "at" |
| The map of wires to qubits is not in the record (both) | confirmed | read from the job and stored |
| Without damping the angle is too small (agy) | run: −0.20 rad, R2 0.59 | stated as a limit |
| Four bare CZ of 2026-12-27 test both fits (Advisor) | run: 0.23 and 0.27 expected, 0.141 seen | both fits fail there; retained, and the next job crosses gates with setting |
| The map and the gate count rest on a reader's run (Advisor) | counted: 41 CZ on 53–39 in the sent circuits and in the simulated ones, for all 72 | none needed |
| The kernel table pools real and complex circuits (Codex) | confirmed | split by kind; the share stays 0.2 to 0.5 |
| The fits for the cells left out run one after the other, once a row (Codex) | confirmed | one fit a cell, through the pool; the same numbers |
| Two tests read stored numbers (Codex) | confirmed | replaced by tests that run the simulation and the fit; the replay gate keeps the stored numbers |
