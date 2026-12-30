# Review of the case of the turn of qubit 151 by the number of cz

Record of the readers of the [case](../../../../results/live/2026-12-30T014527.335868Z/CASE.md), its code, and the result it follows, before any shot. The
[brief](brief.md) names the claims.

## agy, Gemini Helium medium, on a plan of 102 circuits that this one replaces

It confirmed two statements of the [result](../../../../results/live/2026-12-29T205902.175833Z/RESULT.md) with its own code: no count of whole turns brings
the part that comes once to zero, and no repeated rotation fits 151-138. It widened that fit: with loss and start length freer,
with a loss of its own along each axis, and with a free start angle the chi squared stays at 80 or more. It asked for changes in the case.

| Finding | Disposition |
|---|---|
| A full recovery of 0.65 rad read "lasts", since a whole turn was lost | fixed: a share counts only if it is the one fair one; a row and a test hold it |
| A shift that fades with time read "equal", or close to "recovers" | fixed: 8 circuits "after" and the verdict "fades"; two rows and a test |
| A start that lies off the plane by 0.06 rad read "one gate" | fixed: z at the start is a number of the fit, read by the circuit without a cz |
| The fit missed one gate of 2.0 rad | fixed: starts over the whole turn and larger tilts |
| The admission check passed a delay in ns, removed barriers, and gates of the neighbors after each other | fixed: unit, partners and barriers are compared |
| A plan without replicas passed the check | fixed |
| The partner has no wait | fixed: 4 circuits |
| z behind the gaps, the two other couplers with their neighbor in 1, a planted angle with a cz | stated as limits |
| The step "7 T(1)" carries seven times the error of one reading | stands: 0.16 rad against ways of 0.3 or more; the simulation holds it |

## opencode, Iceman contributor (free), on 7b3632056

It confirmed the same two statements of the result and the half turn at odd counts, and asked for changes in the case.

| Finding | Disposition |
|---|---|
| A shift spent within 10 to 20 dt evades "fades" and reads "lasts" | the verdict stands: such a turn does not come back after a rest, which is what "lasts" says. The text claimed more, that the effect outlives 1.2 us, and is corrected; the limit is stated |
| "equal" hides two angles, one for each state of 138 | the text is corrected: one rz takes off the mean, and the record gives both |
| The admission check does not compare the seeds, the model shots and the largest number of replicas | stands: it compares every compiled gate and placement, and the planner refuses another exposure |
| Only the longer gap enters the verdict | stands: the shorter one is reported |
| The fit has no proof of its minimum | stands: a missed one gives "open", and the planted cases find theirs |
| No tail after several gates, no drift control beyond the random order | stated or accepted; one job cannot hold them all |

## vibe, Mistral 5 Flash at the highest effort, on df0a2a34d

Asked which dimensions, code and hardware features the case leaves out. That plan had three stars, 114 circuits and no wait before the first gate.

| Finding | Disposition |
|---|---|
| **The first gate of a row is also the first gate after the preparing pulse; the case cannot tell them apart** | fixed: 4 circuits "lead", the verdict "start", a planted row. The schedule of the job of 2026-12-29 shows that the two were one and the same at all nine couplers |
| "fades" ignores the sign: an exchange of 0.3 rad with a period of 2400 dt read "fades" in 8 of 8 | fixed: four waits after one gate and the verdict "swings"; two rows and tests |
| An exchange with a period of 60 dt read "lasts" in 8 of 8 | fixed: the same, and "uneven" for a curve that no smooth law fits; waits of 70 and 310 dt in place of 60 and 300 |
| The rule looks at the fit of the last model only | fixed with the new order of the verdicts |
| The fit builds a rotation object at every step | fixed: vectors in one array, about 5 times faster, equal verdicts |
| No gate replays simulation.json | stands: 15 CPU minutes. The tests draw ten of its rows, and one holds its list of cases to the code |
| Fewer stars would save shots, or many more should play | refuted for the price: all stars share the circuits. A fourth was added |
| No calibration of the day; shots lie 20 us apart without a reset; the order of the shots is not kept | refuted: `docs/evidence/calibration/history/ibm_kingston/`; the schedule shows two rounds of reset before each shot; the raw shots are in order |
| Echo pulses or random frames | not used: they would average away the angle in question |
| rzz gates of a chosen angle | left for a case of its own: another pulse, never played here |

## opencode, Iceman contributor (free), second reading, on df0a2a34d

| Finding | Disposition |
|---|---|
| The drawn jobs have no fault at the partner, the outer pairs and the two other couplers | stands and is now written at the function: the planted fault belongs to one coupler |
| The partner's turn at rest is not taken off | fixed |
| The simulation takes 20 dt for a cz that lasts 184 | refuted: the target and the machine's schedule give 20 dt at 151-138 and 17 at the others |
| The turn at rest is not measured beyond 2240 dt | fixed: 2310 dt, the length of the longest row with waits |
| The first cz may meet what the shot before left behind, 20 us earlier and without a reset | refuted by the kept shots: the qubits are reset, and the phase does not depend on the shot before ([shots.py](../../../evidence/kingston-cz-phase/shots.py)) |
| Drop the outer, busy and single-coupler circuits for more waits | the waits were added, 1.7 s more; the circuits stay, since they show what a kernel circuit meets |
| z behind the gaps, a second calibration, a third level | stated as limits |
| Seeds and replica limit in the admission check; only the longer gap decides | stand, as above |

## Codex, on df0a2a34d

Four findings, all fixed: a site whose neighbor never reads as prepared gave "equal" and now gives "void"; the turn at rest of the
outer arm took the length of the wrong gate; the admission check compared the registers of the first placement only; the fits
of `unused.py` ran one after another.

## opencode, Hy4 flash (free), on the plan of 126 circuits (84bbacaca)

| Finding | Disposition |
|---|---|
| A pulse effect that lives longer than 310 dt reads "lasts" (0.5 rad faded in 1000 dt) | fixed: a second wait of 2170 dt before the first gate; a planted row and a test. The neighbors' circuits stay, so four circuits come on top |
| An exchange of 0.3 rad with a period of 10 or 20 dt reads "equal" at every phase, since all waits were multiples of 10 dt | fixed: a wait of 33 dt after one gate; a planted row and a test |
| Slow shifts and swings read "equal" | stated as a limit |
| "swings" or "fades" hides an effect of the pulse or a recovery that also holds | fixed: the record lists every sign that holds in both states |
| A settling law with two rates reads "uneven" | the text is narrowed to one rate; chi squared above 30 has 5 degrees of freedom, as the reader confirms |
| The turn at rest is a line between two waits: wrong for a drift of 60 kHz or an offset of 400 kHz | stated as a limit; the centers were within 20 kHz |
| A fourth star adds readout channels, and readout elsewhere was seen to pull an idle qubit by 2.7 kHz | refuted here: the schedule reads all qubits at one instant, so none idles while another is read |
| The splits left out for few shots are not counted in shots.json | stands: the prediction file states the rule and that five of ten qubits remain |

## agy, Gemini Neon high, on the same plan, while it read the guide of lessons

| Finding | Disposition |
|---|---|
| **The reading pulse touches the last cz in the rows but not behind a wait; 0.5 rad from that contact reads "fades" in 10 of 10** | fixed: 7 cz followed by a wait, the verdict "end", a planted row and a test |
| Opposite signs in the two states of 138 read as one effect | fixed: "start", "end" and "fades" ask for one sign; a test |
| No excess scatter in the drawn jobs; 1.54 times the shot noise turns "equal" into another verdict in 6 of 20 | stated as a limit: that factor is from another machine; equal copies on this one scattered by 0.90 |
| Readout errors are drawn even, and no pulse error is drawn | the errors now differ, 0.01 and 0.02; a pulse of the wrong length acts as the tipped start, which is drawn |
| The error of a turn takes a fixed number of kept shots | fixed: it takes the shots kept |
| The plan was made with uncommitted sources | fixed: the plan of this case comes from a clean commit |
| Busy neighbors stand in 0 | stated as a limit |
| 40 draws cannot bound a false rate below 0.07 | stands |

## agy, Gemini Neon high, last reading of the case of 138 circuits (bf806c4a1)

It confirms the circuits against the case, the analysis of a collected run of this size, and the command: 22 changed plans, all that matter
refused. True "recovers" and "lasts" faults that differ between the states of 138 gave no wrong verdict in 19 settings. It asked for repairs of the rule and the text;
no circuit changes.

| Finding | Disposition |
|---|---|
| **A coupler that rests slowly remembers the shot before; the long wait before the first gate then adds 0.15 to 0.18 rad, and "lasts" reads "start" in 14 of 20** | fixed: "start" asks that the wait takes away from the turn that comes once; a planted row and a test |
| A transient of the reset, 8 dt before the pulse, reads "start" too | stated: the verdict names both |
| Swings of 2 to 15 dt read "end" at some sizes; an effect of 0.20 rad of the reading pulse reads "fades" in 8 of 20 | stated as a limit; from 0.25 rad on it reads "end" in all |
| The case leaves out the kept shots in "void" and what "one gate" changes; predictions 3 to 5 are not sharp | fixed |
| A barrier of six qubits split into six passes the check | stands: the send plans afresh under the same seeds and the same check, and the compiler splits no barrier under the contract of these circuits |

## Advisor, Fable 5.2, last, on a186940bc

Ruling: proceed after fixes. It confirms every finding above and asks for no change of a circuit or of the verdicts.

| Finding | Disposition |
|---|---|
| The dry run stands two commits behind the head | checked before the send: a clean tree, and no change of `gororoba_quantum/` or the check since the commit of the plan |
| 2.7 kHz between the moments of two circuits give 0.15 rad at the long waits, which alone can make "fades" or "start" | stated as a condition: a verdict that rests on waits of 800 dt or more alone changes nothing until a second job. The limit of 0.1 rad that the Advisor proposes for the long wait against the short one is not used, since that quantity has an error of 0.16 rad; it is reported with its error |
| The analysis does not check the played schedule | stated as a condition: it is read before the verdict is used |
| An effect of the reading pulse of 0.15 to 0.25 rad can read "fades"; "open" in place of "void" in one corner | stated |
| No planted fault puts all of the effect on the first gate | run: 0.38 to 0.7 rad, rested in 100 and in 5000 dt, 96 draws, all as planted |
| The reason given for the barrier finding is wrong | corrected |

## agy, Gemini Neon high, on the result (18d9c5a06)

It recomputed every number from the counts, drew 4,000 bootstrap jobs and asked for repairs. The verdict, the effect of the rests at 151 and the failure of the one-rate law hold.

| Finding | Disposition |
|---|---|
| **The turns of 2026-12-29 still held the turn at rest, those of 2026-12-30 did not** | fixed: both come less the turn at rest, and "all three couplers of 53 move alike" is withdrawn |
| **109-118 reads "equal" by 59.8 against 60, and rests move it by 0.39 and 0.23 rad**; the text said that one coupler of four shows the effect | fixed: the result now opens with all couplers |
| Errors of 15 of 28 numbers are 20 to 40 percent too large, from a bound in the rule | fixed in the follow-up script with binomial errors, which meet the bootstrap; the rule stays as fixed. Too large an error favors "equal", so the narrow pass of 109-118 is weak |
| A steady shift in the waits is excluded by their two lengths | stated |
| Overlap of gates, two rates and an exchange are rivals that the text did not name | overlap and exchange named; a law with two rates has five numbers for ten readings and is left to a run made for it |
| The law gives the start the wrong weight | fixed: full covariance; it misses by more than before |
| The title and one table read like verdicts | reworded and labeled |
| The played schedule was not read for 138 | read; nothing differs |
| Rounding, and the T1 of 66 | fixed |
| 28 circuits, an echo in the waits and short gaps, would separate the rivals | taken as the next check |

## opencode, DeepSeek V4.1 Flash high, on the head of the pull request (126a49aa6)

It recomputes the numbers, changes one retained number under each new gate and finds that all gates fail, as they should.

| Finding | Disposition |
|---|---|
| **The result excludes a coupler that recovers; the second gate exceeds the first by only 0.7 and 2.6 errors, and the claim leaves it possible** | fixed: it stays possible, but not with one rate; the difference and its error are in the record |
| Two lines of the lessons guide cite a record that does not hold 33 dt, 1106 dt or the feed-forward streams | the raw schedules are cited |
| A question of the checklist leaves out nulls and code, and some ask for a list and not for a number | fixed |
| The share of the long wait is not bounded above 2310 dt | bounded; no number changes |
| Error range and "three minutes" | fixed |

## Advisor, Fable 5.2, last, on cb821f647

Ruling: proceed after fixes. It confirms the repairs above and finds that the rests at 109-118 are described soundly, with an open cause.

| Finding | Disposition |
|---|---|
| **"Outlasts a calibration" is not checked for the gate** | right, and more: none of the 352 cz entries and 156 sx entries differs between the two calibrations. The claim is renamed, the result, the guide and the checklist say so |
| "Unequal" and the rule's verdict "uneven" are mixed | "unequal angles" throughout |
| The shares carry no errors; "it does" goes beyond "open" | errors added, 0.14 and 0.21; reworded |
| The binomial errors leave out the readout scale and are 3 to 6 percent low | fixed |
| 67 with 66 in 0: a tilted rotation, repeated, fits | reworded |
| 109-118: the rests leave a small turn of the other sign | both numbers given |
| The preparing pulse is excluded only for effects that fade within 2170 dt | stated |
| **The other stars end with 151 and so start later, 3 dt a gate** | confirmed in the raw schedule; stated as a limit, with a lesson and a question |
| "Is known" without a source; the chi squared at 138 in 1 is no clear miss at a scatter of 1.5 | withdrawn; stated |
| One line of the guide still cites the wrong record | fixed |

## Codex, hosted round, on 360d8a3e7

| Finding | Disposition |
|---|---|
| The rule reads a phase from the arms with a wait behind or before seven gates also where they have no length, and could say "end" | fixed after the run, with a test: such a job is void. In this job no such mean is short, and `cz_growth.json` keeps its bytes |
| Twelve descents for each state run one after the other, above the limit of 100 ms for a serial loop (measured: 108 ms) | replaced by one grid over the whole range and one descent, 12 ms, with the same bytes |
