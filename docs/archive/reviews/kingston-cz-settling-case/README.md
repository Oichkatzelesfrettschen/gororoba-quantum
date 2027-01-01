# Readers of the case on the phase and the gate behind a cz

The [case](../../../evidence/kingston-cz-settling/case.md), its circuits and its rule. No job is sent.

## Advisor, on the design, before any code

| Finding | Disposition |
|---|---|
| The reading pulse would follow the last cz at the rest under test, which is the fault in question | every circuit with a cz waits 310 dt behind the last one |
| A change to the old family would break the replay of its result | a new module and rule |
| Whether 2 and 4 dt can be played is not shown | granularity 1, shortest pulse 2 dt, from the retained plan; the check before the send compares each delay |
| Compute the power before the predictions, for the fitted laws too | done; two planted laws that contradicted the last job were set to it again |

## Advisor, on 8e88ef5a1

| Finding | Disposition |
|---|---|
| With every D under its bound, waits can still add 0.17 rad to G, all of it with 118 in 1 | confirmed; the fit runs with and without that share, and the verdict names both rests where they differ |
| The gate is tested only on the law that the rule fits | a step, two times and an overshoot planted. The step was read as "uneven"; a step now competes. Two times are misread, and the case says so |
| "No arrangement of short pulses" claims too much: plain rests see the frequency | reworded here and in the report of the last job; there the change of the gate stands in the way |
| The errors behind the bounds came from a script that is not kept | the record holds the scatter of the drawn jobs |
| The admitted plan had another ceiling | planned and checked again |
| Seeds 979 to 983 may be taken on another branch | none of the remote branches holds them |

## opencode, DeepSeek v4.1 flash, on 8dd76d6a4: fix first

It derived the reading of pulses for one to five pulses, rebuilt four circuits, and recomputed the inputs of prediction 3, the price and the exposure. All agree.

| Finding | Disposition |
|---|---|
| A phase within the first 4 dt behind the cz reads "back by 8" although no gate changes | confirmed; no pulse of 8 dt can see it, nor an echo at each rest. The verdict now says what it means, all that a rest adds, and the fault is planted |
| Opposite fronts in the two states cancel in the sum | confirmed; each state is read alone |
| One point near 0.2 rad moves "settled by" | confirmed; the verdict names both starts where the bound lies within an error |
| The range of t80 mixes steps and exponentials, and the verdict names the best law alone | confirmed; every law within 1 of the least chi squared names its rest |
| These faults are missing in the simulation | planted, with a front in one state, a bent and a cubic drift |
| The pulse that reads "legs" follows a cz at once | 310 dt added, and the test holds every circuit to it |
| The change by the pair is not watched for drift | added |
| The longer job weakens the limits on a drift that is not linear | confirmed; stated, with the two drifts planted |
| A star with cz of 17 dt is matched within 21 dt only | confirmed; stated, 0.01 rad at 20 kHz. The check before the send holds the length of every cz |
| Some predictions repeat the last job or cannot refute the picture; the chances of 5 and 7 do not add up to 1 | relabeled and completed |
| One axis of "legs" would do | kept: an even number of circuits keeps the passes exact mirrors, for 0.17 s |
| Split the two questions, or an echo at each rest | not taken: all stars play every circuit, so a split saves nothing; an echo needs rests of 16 dt or more, and the curve of the phase gives the same share at every rest |
| Whether each cz does the same, whether a repair helps a circuit | open, and named in the limits |
| The corrected sentence on plain rests contradicts itself | reworded |

Andorra Code (Qwen 4 35B) ran on the same head for its limit of 30 minutes and wrote no report.

## opencode, Iceman, on 3634bc34b: fix first

It found each repair in the code and none that broke something, rebuilt three circuits, and recomputed the inputs of prediction 3.

| Finding | Disposition |
|---|---|
| "Front by" has no error band, so one noisy start can make a front | no band added. A steady error of 0.04 rad makes a front in 0.0013 of 20,000 curves, since 0.2 rad is 5 errors; a cubic drift of 15 kHz does in 0.025 of the jobs. A real change of 0.2 rad is missed in 0.28. The simulation holds the counts and the case states them |
| The gate with two times is named wrong in most jobs | known, the blind spot; the case now limits "back by R" to one time of recovery. A lower bound on chi squared would call good jobs uneven |
| Prediction 3 follows from the last job and the picture | as the case says; it can fail, and the misfit tells whether the picture or the machine did |
| What the waits add is taken off by an approximation | confirmed; stated |
| More circuits raise the risk of a drift that is not linear | known, with the numbers in the case |
| The price was not computed again | the plan gives 22.58 s, and the check before the send reads it again |

## Andorra Code, Qwen 4 35B, on 3634bc34b: proceed

It simulated the pulses in its own code, rebuilt the design and its lengths, derived the share of the waits and the chi squared, and ran the tests of the case. It found no repair that broke something.

| Finding | Disposition |
|---|---|
| A single pulse in the middle of a wait parts axis and frequency | true for a steady frequency, which it cancels; behind a cz the frequency may change, and S(310) stays unknown without plain rests. Stated in the case, whose claim is on pairs |
| "Front by" has no error band; a point 6 errors off can move it | as above |
| Prediction 3 follows from prediction 1 and the picture | as above |
| The price cannot be computed again from nominal lengths, 21.4 s | the case names the compiled plan as its source: 22.58 s |
| Wide lists of rests weaken "back by" | the share of jobs in which the rest stands alone is in the case |
| Whether the seven cz do the same | open, and named in the limits |

## Advisor, on 0a9802287: two statements to repair

| Finding | Disposition |
|---|---|
| "0.99 to 1.00" for the phase contradicts the record, which has 0.965 under cubic drift | corrected |
| "Rarely false" holds for steady, independent errors only | narrowed, with the 0.025 under cubic drift |
| The counts of false and missed fronts come from a script outside the repository | now a part of the simulation, with the drawn seed of the record |
| The plan, the tests and the text of the pull request cite different heads | all are made again on the last head, which the pull request names |
| The hosted checks did not start | the account was locked for billing; the same commands ran on a cloud VM |

It upheld the dispositions on the single pulse and the blind spot. The first two readers said "fix first"; the second of them was answered by statements and counts, without a change of the rule. Andorra Code said "proceed".

# The result

Two readers on 4a8084f86, each with code of its own on the counts: opencode with Hy4 flash, and Andorra Code with Qwen 4 35B. Both say "fix first". Both reproduce the tables and find the swing at 151 after 8 dt real: no wrong branch of 2 pi, gaps as designed, no loss of length, no error of the readout.

| Finding | Disposition |
|---|---|
| Both: the advice on where a pulse may stand at 151 comes from a withheld curve | confirmed; removed |
| opencode: "the turn of a cz depends on the rest" picks one of two causes | confirmed; the text now names what a rest adds and that the job cannot part the two |
| Both: the passes scatter more than the errors, so "uneven" may not stand | refuted by a count over all turns: chi squared 335 for 336 degrees of freedom, 76 for 84 at 109. The spread of single passes was held against the error of four, and the variance between replicas is that of four different places |
| Andorra: the margin of 30 against 26 is thin, and the dip at 70 dt is not named | confirmed; stated, with the 11 that this point carries |
| opencode: -0.10 should be -0.09, and 0.11 should be 0.12 | confirmed; corrected |
| opencode: -0.47 should be -0.48 | refuted; the least swing is -0.473, in the third pass |
| Andorra: 6/14 has no derivation | given in a clause |
| Andorra: the lift along z cannot be traced, since circuits without cz have no z | confirmed; stated |
| Both: play rests under 8 dt, and read z without cz | for a next case; listed as open |
| A residual phase of the cz that depends on 138 makes the swing | a hypothesis; the job holds no test of it |

Advisor, on 8b0283a68:

| Finding | Disposition |
|---|---|
| The lift along z of one kind of circuit decided the check at every center; 109 passed by 0.004 | confirmed; a table in the result |
| The numbers of the repairs are not recomputable | now in `passes.py`: margins along z, the share of the waits, the chi squared without the dip |
| The dip at 109 repeats in each pass | stated |
| A steady error of one circuit would not show between passes | stated |
| The run is missing in the registers of retained jobs | entered by `scripts/retain_run.sh` |

Codex, hosted, on d8609826a:

| Finding | Disposition |
|---|---|
| A center whose mean has no length is void, but writing the record fails on it and loses the other centers | confirmed; came in with the rounding after the run. The record keeps such a state as null, and a test writes one |
| The six batches of curves for the count of fronts run one after another | confirmed; drawn in order, then counted over the process pool, with the same numbers |
