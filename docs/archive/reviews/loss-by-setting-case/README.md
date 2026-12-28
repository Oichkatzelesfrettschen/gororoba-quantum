# Review of the Garnet case that crosses gates, pulses, couplers and stars

Subject: [the proposal](../../../../results/iqm/proposals/loss-by-setting-garnet/CASE.md), 2026-12-27. The free mock ran before each round, and its bits are random. Every point was checked against the code or by a run.

## First form: OpenCode (beam-contributor) and a run through the published errors

| Finding | Verdict | Change |
|---|---|---|
| The published errors of QB8 alone make "pulses" present (own run: 0.094) | confirmed; the prediction could not fail | gates and pulses form a square, every contrast is read beyond the published value, and the prediction names pulses beside a gate |
| A coherent loss in bare trains fakes a step at the first gate | confirmed | the step uses the trains with pulses alone |
| A saturating loss does the same | confirmed | stated: the design does not separate them |
| Time enters the pulse contrast | confirmed | waits of the same length taken off |
| Three couplers differ from one by their leaves | confirmed | stated with the losses by leaf |
| The offset is optimistic; the mock scatters by 0.022 | the offset raised from 0.015 to 0.02; the scatter of the mock is the shot noise of its 500 shots | changed |
| Leakage is not read | a limit | stated |

## Second form: agy (Neon, T2) and OpenCode (iceman-contributor-free)

| Finding | Verdict | Change |
|---|---|---|
| The waits last twice as long as the pulses: a half turn takes 16 ns (agy) | confirmed | 32 ns a cycle |
| The two sign sequences are the same up to 8 gates (agy) | confirmed | one complementary pair for each length, with a test |
| A loss that keeps its phase gives the predicted verdict (both) | confirmed | the two sequences are compared; the outcome table reads both cases |
| A turn too long by 5 % makes "pulses" present (agy) | confirmed: 0.16 | stated |
| The contrast of pulses beside a gate reads low at large losses (agy) | confirmed | stated |
| The error of the reading without gates lacks a term (agy) | confirmed | corrected |
| The scatter of 0.012 is too low (agy) | confirmed for long circuits | range stated |
| Offsets of 0.03 are scored with an error for 0.02 (OpenCode) | so meant: the job does not know its offset | none |
| QB11 does not leak (both) | refuted: the readout of three levels in the same set gives 0.25 | source named |

## Final form: OpenCode (beam-contributor)

| Finding | Verdict | Change |
|---|---|---|
| The prediction alone does not name the mechanism | confirmed | the text says that the sequences decide it |
| Errors that both stars share can pass for a property of the chip | confirmed | the outcome table asks for the circuits with one star at rest |
| The pulse contrast is moved by a turn too long; a saturating loss reads as a first gate | known | stated since the second form |
| The job never measures its own offset | refuted: it reports the scatter between copies and between circuits of a cell | none |
| Repeats at 1 and 2 gates for the second star | already there: every circuit plays both stars | none |

## The result: Gemini Neon (high), on commit 69d5a4e91

It counted from the raw shots with its own code. Every number taken over was counted again here.

| Finding | Verdict | Change |
|---|---|---|
| The verdict "absent" for pulses beside a gate recomputes | confirmed | none |
| "The large loss belongs to the calibration" is wrong: the set of 2026-12-25 has the better published figures, and the drop named in the text lies between two other days | confirmed | withdrawn; the difference of the circuits is named, the cause is open |
| The error of the covariance pools quiet cells and drops the spread of the cell itself | confirmed | the largest of the three errors counts; 12.9 and 13.7 errors become 10.5 and 10.1 |
| In this job a last pulse that fails after a gate beside a leaf in 0 fits as well | confirmed | stated |
| The coupler checks of 2026-12-25 show the same gap and speak against that rival | confirmed | added to the script and the text |
| The share of 0.08 to 0.12 in level 2 rests on a gap that is no share; 0.12 is a lower bound | confirmed | corrected |
| QB16 has a gap in one train without gates and drifts | confirmed; 2.5 errors by the corrected error | stated |
| The two copies share their moments, so their reversed order removes no drift | likely, from its time profiles; not counted again | stated as its finding |
| After one CZ with QB13 the waiting QB9 goes wrong together with QB8 | confirmed | added as exploratory |
| `as_priced` holds a branch that no circuit reaches | true, without effect | left, since the approved case is bound to this builder |

## The result: hosted Codex round, on commit 07ec717a5

| Finding | Verdict | Change |
|---|---|---|
| The offset of a circuit is averaged over repeats of that same circuit | confirmed: each cell holds one circuit, up to six entries | second reading with one offset a circuit; the predicted contrast becomes undecided, title and claim follow |
| "Below 0.0003" is a signed mean over 16 pairs and shows no independence | confirmed | sentence corrected, the question is open |
| The older circuits without a flip still play pulses after the last gate | confirmed: two quarter turns in all 32 circuits | the control is withdrawn. The equal number at both ends carries the argument instead, and the record counts it |
| The analysis read a prediction that the run does not bind | confirmed | it reads the prediction of the run, whose digest is checked; `--case-dir` is gone |
| Loops over circuits run serially (0.84 s in all) | confirmed | `parallel.ordered_map`; equal output |
