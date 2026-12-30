# Review of the case of the turn of qubit 151 by the number of cz

Record of the readers of the [case](../../../../results/live/2026-12-30T005432.931813Z/CASE.md), its code, and the result it follows, before any shot. The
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
