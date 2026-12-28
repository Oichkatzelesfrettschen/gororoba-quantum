# Review of the Kingston phase correction case

Subject: [the case](../../../../results/live/2026-12-27T215837.343640Z/CASE.md), 2026-12-27. Readers: agy (Helium medium) and OpenCode (free seat). Both rebuilt circuits and confirm that the correction cancels the assumed phase and changes nothing else.

| Finding | Verdict | Change |
|---|---|---|
| A second coherent error moves theta and turns a true correction into "open" (agy) | confirmed: theta 0.30 for a phase of 0.14 | the verdict rests on the variance alone; theta is weighted by contrast and only reported |
| The rise that the control asks for is met ninety times over (agy) | confirmed | the control asks that the correction at 0.16 rad raises V, which it does not where the phase is present |
| "Refuted" can hide another coherent error (OpenCode) | confirmed | stated |
| A second error does not imitate the correction (both) | confirmed: at most 0.004 of the draws | in the power table |
| The check before sending does not look at the rz (OpenCode) | confirmed for the check; the runner fixes the transpiler to level 0 | the compiled circuits of the dry run were read: 41 of 41 in every arm and placement |
| The result is carried too far (both) | confirmed | limited to this coupler and calibration |
| One control may be left out (OpenCode) | so meant: with both out the job is void | none |

## Second round: Mistral 5 Flash through vibe

Two passes on commit 4dda04d90, 2026-12-27: one recomputed the statistics (reasoning high), one compared each sentence with its evidence (reasoning max). Both ended with "send". Each finding was checked against the code or the shots.

| Finding | Verdict | Change |
|---|---|---|
| Noise that differs from arm to arm reads "corrects" without a phase, 300 of 300 draws, and the control does not see it | confirmed | "corrects" also asks that V at 0.24 rad stays at most half of the controls'. The same noise now reads "corrects" in 0 of 1,000 draws, and a phase of 0.14 still in all |
| A phase that differs between cz(53, 39) and cz(39, 53) reads "refuted" | the mechanism is right, the phase is not there: chosen freely on the retained shots, the two agree within 0.04 rad and predict no better (R2 0.533 against 0.550) | [test](../../../evidence/kingston-frame-angle/README.md), prediction committed first |
| "Refuted" is worded as "no phase", and a phase of the other sign reads refuted | confirmed | worded for the sign and size found; theta is fitted from -0.20 |
| The code gives a reading although the control failed | confirmed | the verdict is then "control failed" |
| A parabola outside its predicted range has no stated meaning | confirmed | stated |
| The rule compares rounded values | confirmed, 0.0005 on the fall | six digits |
| The test counts the rz in one circuit of 64 | confirmed | it reads all 64, wire and place |
| The check before sending does not see a missing rz | confirmed | it reads the compiled circuits and refuses a cz without its rz |
| The choice of the lesser of two arms favors "corrects" | small: 0.034 of draws at V 0.079 with no effect of the rz | the new condition covers it |
| A phase that grows during the job reads as a fixed one | true, and stated by the reader as no false verdict | none |
| The phase may be gone after the calibration | so stated in the case | none |
| Is the result for other frames the same? | yes: fall 0.32, 0.39 and 0.35 for three sets of frames | none |

## Third round: GLM 5.3 through vibe, and two free OpenCode seats

On commit eac8fad8c. Votes: send, proceed, and fix first for the extra rz. GLM recomputed the guard with four noise patterns (0 of 200 draws each read "corrects") and planted a difference of 0.2 rad between the two orders of the cz, which the test found in all four folds; the second OpenCode seat did the same.

| Finding | Verdict | Change |
|---|---|---|
| An extra rz before a cz passes the check (both OpenCode seats) | confirmed | the check compares the four arms gate by gate |
| Spoiled compilations were not tried (GLM) | tried: wrong size, wrong qubit, rz before the cz, another arm | tests |
| A true correction is lost if the controls answer the rz at a quarter of the model (all) | confirmed; at a half none is lost, and the loss reads open or "control failed" | none |
| A phase shared by both qubits (GLM) | 0.07 on each reads refuted in 0.78 to 0.80 of the draws, now in simulation.json | stated |
| Older jobs with this pair may hold the phase (GLM) | they keep qubit 53 in 0 or 1, where it cannot show | stated |
| The variance of the control at 67 was measured with qubit 68 on wire 1 (OpenCode) | confirmed | stated |

The older jobs led to the question that no reader asked: why not read the angle itself? Twelve short circuits now repeat the cz with qubit 53 in a superposition. In the first dry run the compiler removed those gates, whose pairs are the identity, and the new check refused the plan; the circuits now carry the contract that keeps them.

## Fourth round, on the direct reading: agy (Neon low) and Mistral 5 Flash through vibe (max)

On commit c0d4f9188. Each wrote its own simulation of the two qubits. Both recover planted Z and ZZ phases with their sign, up to 0.30 rad; the worst error they planted, an offset of 20 kHz, moves the reading by 0.011 rad at most. Votes: proceed, and fix first for the table. The circuits did not change after this round.

| Finding | Verdict | Change |
|---|---|---|
| A phase of the other sign counts as "not present" (both) | confirmed | four states: found, other sign, absent, not read |
| "Corrects" without a direct phase is called a contradiction, though a phase may need the neighbors at work (both) | confirmed | reworded |
| The table lacks "control failed" and a reading without an angle (both) | confirmed | added |
| A phase on qubit 39 does not show in the direct circuits (Mistral) | confirmed | stated |
| Theta has the sign opposite to the direct reading (Mistral) | confirmed | stated |
| The check does not read the x on qubit 39 (agy) | confirmed | it does, with a test |
| No shots left after the selection on qubit 39 would divide by zero (agy) | confirmed | reads "not read" |
| Drift during the job is not read by circuits at its start (Mistral) | true | stated |

The contract file of the case still held the first rule, on theta. It now states the rule of the script.

## Last read: the Advisor

It asked for two checks before a request. The check before sending finds the compiled circuits in the run directory of a submission, since the runner writes the archive before it calls the check. A dry run from the clean commit gives the same digest. The other points are in the case text and the simulation. No outside reader has read the text after the fourth round.

## The result: one hosted Codex round

On commit c32706dba, after the job. Four findings, all confirmed.

| Finding | Change |
|---|---|
| The job stood in no register | acquisition, claim, replay gate, inventory, audit and the two replay chains |
| The check before sending compared the names of the gates in the direct circuits and not their angles, so a turn of the other sign passed | angles compared, with a test; the circuits that were sent pass |
| A label without shots gives V no value, and the verdict could still read "corrects" | the placement is left out, and V without a value raises; no label of the job is empty |
| The noiseless models ran one after another | mapped over the pool; the retained reading keeps its bytes |

The briefs of rounds two and four: [statistics](brief-statistics.md), [claims](brief-claims.md), [direct reading](brief-direct-reading.md). They are written for Mistral 5 Flash: plain sentences, a table of files, a fixed order of steps, a decision table for verdicts, one worked example, and a report due after 8 minutes, because the sign-in of the client ends a run near 12.
