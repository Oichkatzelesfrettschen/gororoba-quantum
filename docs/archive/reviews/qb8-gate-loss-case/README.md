# Review record: the gate-loss case for QB8 on Garnet

Case: `results/iqm/proposals/qb8-gate-loss-garnet/CASE.md`. The design changed twice under review. Heads are commits of the branch before its merge.

| Round | Reader | Head | Verdict |
|---|---|---|---|
| 1 | agy (Neon high) | 64f65bbc1 | fix first |
| 2 | OpenCode (iceman-free) | a8a138ff2 | fix first |
| 3 | Advisor | 5b987fca3 | fix first |

## Round 1

| Finding | Check | Disposition |
|---|---|---|
| The estimator takes level 2 to read as level 1; a leak then reads as a fall or is misstated | derivation repeated: the bias is p2 (r1 − r2) / contrast | fixed: both readings are solved for three levels |
| A start in level 2 with one reading passes a dead prx_12 | confirmed by the formula | fixed: two readings give the share moved; a test plants the dead pulse |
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
| A leak that keeps its phase is not simulated | confirmed; with random phases a planted leak of 0.020 was found in 0.08 of the jobs | fixed: complementary sign sequences, 1.00 |
| The rate by leaf hides the state of the leaf | recomputed: 0.031 and 0.019 for QB13 | stated in the case; the job measures both states |
| Offsets fixed by circuit | confirmed | fixed in round 3 |
| The half turn lasts 20 ns, not 16 | the calibration set gives 16 ns | refuted |
| Exchange with the leaf counts as a fall | confirmed | fixed in round 3: the leaf is solved for three levels too |

## Round 3

| Finding | Check | Disposition |
|---|---|---|
| The signs protect the leak of QB8 alone; a loss to the leaf keeps its phase | confirmed: half turns of QB8 that differ by 0 or π give levels 0 and 1 the same sign | fixed: the leaf takes half turns too; a test runs the job's pulses through two qutrits for four ways and four phases |
| Offsets fixed by circuit are unplanted | planted at 0.01 and 0.02 | fixed: granted in the error; wrong verdicts at most 0.001 and 0.008 at the plan's reading of level 2 |
| The submit path is untested | dry run passes; the wait of 40 ns stays untested on Garnet | stated as a limit |
| The case replaces what the owner approved | confirmed | open: a question for the owner |
