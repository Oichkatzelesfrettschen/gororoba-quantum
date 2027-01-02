# Reviews of the case on short rests behind a cz

The [case](../../../evidence/kingston-cz-short-rests/case.md) was read before any job was sent. Readers ran in a worktree of the reviewed commit, with one brief of eleven claims to falsify.

| Reader | Commit | Outcome |
|---|---|---|
| Andorra Code, Qwen 4 35B | cec7461aa | fix first |
| OpenCode, Nemotron 3.5 Lightning | cec7461aa | proceed, all claims confirmed. Given no weight: it derives the factor of "pairs" from wrong counts |
| OpenCode, Iceman | cec7461aa | no report; stopped after 15 minutes without output |
| OpenCode, DeepSeek v4.1 Flash, high | 451b7e34d | fix first |
| Andorra Code, Qwen 4 35B, on the timing of "other", the two ratios and the early verdicts alone | 92814112b | proceed, no finding. It rebuilt the circuits and found the cz with 138 660 dt apart at every rest, and the ratios 0 and 1 for the two pictures |
| agy, Gemini 4 Neon, high | d45b027c9 | fix first |
| OpenCode, Iceman | d45b027c9 | proceed. It recomputed G(8) and the factor of "pairs" from drawn counts and ran `analyze` on made files |
| OpenCode, Flint v1.1 | d45b027c9 | no report within 25 minutes |
| OpenCode, Iceman | fa391b209 | fix first |
| OpenCode, Iceman | cd83d7c8d | proceed |
| agy, Gemini 4 Neon, high | fa391b209 | no report: its turn ended while a check ran |
| agy, Gemini 4 Neon, high | cd83d7c8d | fix first |
| Advisor, last | 567543844 | send after two closures: the length of "other" and the sentence on the order |

## Findings and what was done

| Finding | By | Disposition |
|---|---|---|
| In "other" the time between two cz with 138 grew with the rest, so a slow memory of their coupler read as a phase of the qubit | DeepSeek | Accepted. The wait behind the second cz is now 620 dt less the rest, and a test holds the time to one value |
| "A phase that runs on shows in no kind" is false for one that never settles | DeepSeek | Accepted. The sentence now names its condition, and the bound that the last job gives |
| A second coupler that is disturbed reads as "qubit" | both | Stated in the case as the limit of "qubit"; no gate-level circuit found that removes it |
| A narrow smooth dip reads "ripples", and ripples of 0.01 rad are missed at some periods and phases; the text claimed more than the record | both | Accepted. The parts are called "slow curve" and "fast parts", and seven faults show what is missed |
| A dip at another rest reads "not reproduced" | both | Accepted. New verdict "moved to R" |
| The least length of 0.1 lets a large loss pass | DeepSeek | Accepted: 0.5 |
| Rests 0, 4 and 17 of "pairs" and "other" serve no number | DeepSeek | Accepted for all but 0 of "other", which now places the dip. The job fell from 31.7 to 25.9 s |
| The dependence on the state of 138 is not asked, and one rz cannot cure it | DeepSeek | Accepted in the text; every number is kept for each state. The phase of 138 is listed as not read |
| "No leak", "no loss of signal" say too much | both | Accepted. Both are now limited to the main cause, and the length is said to be that of the mean |
| Circuits without cz last 21 dt longer at the three other stars | DeepSeek | Stated in the limits. The subject is exact, and the wait stands before the superposition |
| The check on z reads few rests | DeepSeek | Stated in the case. More circuits along z would cost more than the check is worth |
| "Pairs" should show 3/7 | Andorra | Refuted: plain has six rests and pairs three; the last wait is long in both |
| A circuit with the predicted rz would prove the cure | DeepSeek | Refuted: an rz commutes with the cz, so it adds a known angle and tests nothing |
| "Legs" serves no number | both | Kept: eight circuits without which the planner refuses the star |
| Seeds and model shots are not held by exposure_holds | DeepSeek | Kept as in the earlier jobs: they do not change what is played or charged, and the command of the case fixes them |
| A few bounds and lifetimes unstated | Andorra | The margin of the ceiling and the lengths of the circuits are stated |
| A ripple of 0.15 rad for each rest without a swing got a full verdict in 5 of 20 drawn jobs | DeepSeek | Stated in the limits: "fast parts" comes first, and the places then speak of the ripple |
| Early and legs circuits can void a site through the share of kept shots | DeepSeek | Kept on purpose: a neighbor that loses its state in any circuit puts the site in doubt |
| The new paths of the rule are not tested | DeepSeek | Accepted: tests for void, moved, not reproduced and the placement. `analyze` is now tested on files in the form of the last job |
| No map row and no rows in the seed ledger | DeepSeek | The case is linked from this record and enters the research state with its run. The ledger holds no row of this draw past 970; that gap is older than this change |
| The drift in the simulation goes by the place in the order, not by time | DeepSeek | Kept: circuits last 29 to 46 us with their delay, so the two differ little, and the four passes compare like with like |
| T1 is not stated | Andorra | Accepted: in the limits |
| The check on z picks circuits by the start of their name | Andorra | Kept: the names come from one table, and a test holds that pulsed circuits stay out and a tilt is seen |
| "Gate" has a double too: a shift of 151 that outlasts the cz with 152 and is cut off by the next cz with 138 | agy | Accepted. The case says what "gate" means, and how little of such a shift the pulses of the last job allow after 4 dt. An echo in the long wait would miss the first 4 dt as well, so no circuit was added |
| The drift check between passes 0, 3 and 1, 2 withholds good jobs under a linear drift, which the sum of all passes cancels | agy | Accepted; repeated here with 0.26 at 10 kHz and 0.96 at 15. First that difference was no longer judged; the order of the circuits then removed the cause, see below |
| A short T1 of 138 or T2 of 151 is admitted and comes back void | agy | Accepted: floors in the check before the send, raised later |
| A start of no length with 138 in 1 is not void | agy | Accepted, with a test |
| The bound of chi squared is looser than its comment says | agy | The comment is corrected and the bound kept: with the errors of the rests alone, a corner at 8 dt would read "fast parts" too often |
| Plain without cz along z serves no number | agy | Accepted: 16 circuits dropped |
| Early along x and y serves no number | agy | Kept: it reads on the same day how much of a shift the pulses see, which bounds the double of "gate" |
| 660 dt between two cz with 138 should be 657 | agy | Accepted, in the case and the test |
| A calibration published during the job voids it | agy | Kept as in the earlier jobs: the job lasts half a minute, and the counts are kept either way |
| Another length of the readout on a far star refuses the plan | agy | Kept: a refused plan costs nothing |
| A swing of 0.7 of its size is withheld in a part of the jobs | agy | Stated in the case: 0.19 |
| The exposure of this family has no test | Iceman | Accepted |
| "Qubit" should name its double where the verdict is defined | Iceman | Accepted, for both words |
| The wait of 620 dt less the rest behind the cz with 152 may add a phase of its own | Iceman | Refuted for a phase of that cz alone: the circuit without the cz with 138 holds the same one and is taken off. A memory of both is in the limits |
| The numbers that bound the double of "gate" do not match cz_settling.json | Iceman | Refuted in the factor: it took one half of the change of D, and six waits against seven pulses that count twice give 6/14. Accepted in the text: the factor, the source and the unseen first 4 dt now stand there, and the return is 0.16 over the whole way |
| Early along x and y enters no reported number | Iceman | Accepted: `pulses_see` reports the phase that pulses see of the dip |
| The rule names no double | Iceman | Accepted, in its text |
| The test of the exposure leaves out flags | Iceman | Accepted: thirteen changes are refused |
| The swing bound withholds a smaller swing | Iceman | Kept; the case gives the rate |
| Without the pairing of passes 0, 3 against 1, 2 a change that is even in time goes unseen | agy, Iceman | Accepted; the earlier repair was wrong. The circuits of one turn now stand in a row, so that 15 kHz of drift moves a pairing by 0.01 rad and not 0.28, and all three pairings are judged again. A test holds both |
| T1 of 151 has no floor, and the floor of 138 is too low beside its readout error | agy | Accepted: 160 and 180 us, and 90 us for T2. The simulation now lets the qubits decay at these floors |
| T2 with an echo says little of "other", which has none | agy | Accepted as a limit |
| D(8) reads at 12 dt, not 8 | agy | Accepted: 0.09 and 0.11 rad of the dip, 0.14 and 0.15 of the return. `pulses_see` is named by its window |
| D is not known at 310 dt | Iceman | Refuted: it is 0 at 302 dt by its definition, which the case now says |
| "For a compiler the two are one" | agy | Accepted: only without a pulse on 151 between the gates |
| A phase that grows between 310 and 612 dt enters the return | Iceman | Accepted as a limit |
| 152 in 1, and one more pulse place, would part more | agy | Not added: the verdict asks where the turn enters, and both are named as limits |
| The length of "other" over 17 us without an echo rests on a model | Advisor, agy | Accepted: carried on from the lengths of the last job, 0.80 to 0.90 at 151 and 0.70 at the least for two passes, over the bound of 0.5. Star 53 may come back void |
| Not all circuits of plain stand beside their match | Advisor | Accepted in the case and the module: twelve rests take their waits from others |
| 25 kHz of drift voids the job through passes 0 and 3 | agy | Kept: passes that lose their length read nothing, and the floor on the length is there to say so |
| The figures of chi squared predate the decay in the simulation | Advisor | Drawn again: medians of 6 for a smooth curve, 16 to 18 with a corner |

## Ideas from a reading of published work

Rests of 64, 128 and 200 dt would fill the way to 310 dt; the question here ends at 34. One, three, five or seven cz would show a build-up; "pairs" asks that with fewer circuits. Both stay open for a later job.

## The result

| Reader | Commit | Outcome |
|---|---|---|
| OpenCode, Iceman | 5f65b867c | fix first; every number recomputed from the counts |
| agy, Gemini 4 Neon, high | 5f65b867c | fix first; every number recomputed from the counts. The run ended with status 5: another session changed branch entries of the shared git configuration meanwhile, and the tree it read stayed the same |
| Advisor | c0b5a78a1 | not yet; four points to check and wording |

| Finding | By | Disposition |
|---|---|---|
| "The reading that withheld the verdict is what relaxation gives" rests on a control with pulses, which lift z themselves | agy | Accepted; the sentence is withdrawn. The line now runs through circuits without pulses, and a tilt stays possible |
| At "other" the two states of 138 differ by 0.065 +- 0.023 along z | agy, Iceman | Accepted, in the text |
| Pairs of pulses lift z without any cz, which answers a question of the last job | agy | Accepted, with the numbers of all four centers |
| One remainder with one life would give 0.49 for "pairs" | agy | Tested: fitted to plain alone it says 0.46, and it gives the dip the wrong sign |
| "Other" allows more readings: a build-up in close rows, or a cz with 152 that wipes out a remainder | agy | Accepted: four readings are listed |
| 118 has no single life | agy | Accepted: the shares stand there, and no life |
| Title, "refutes" and the advice for a compiler go too far after a withheld verdict | agy, Iceman | Accepted |
| Lengths of 9.4 and 17.7 us | agy | Accepted: 9.2 and 17.1 |
| The longer "pairs" could lower the ratio by loss of coherence | Iceman | Refuted: it shortens the mean and turns nothing, and the match waits equally long |
| 138 loses its 1 in 7 to 15 percent of the shots, and a little less with cz than without, 0.89 against 0.87 | agy, Advisor | Accepted: the readings with 138 in 1 mix in the other state, and the text says so. The small gap has no explanation |
| Shares of errors between rests make some errors smaller than stated | agy | Kept: the larger ones stand |
| The cited paper on coupler pulses was not opened for the text | Advisor | Opened: it measures the distortion of coupler pulses and no memory of a gate; reworded |
| Title and claim said "goes with", which reads as "comes with" | Advisor | Now "is gone with" |
| Gates that name a changed file had not run | Advisor | Run by name; the pull request lists them |

Work left: the next case needs z without cz and without pulses, rows of 2 to 4 cz, and the long gap without the cz with 152.
