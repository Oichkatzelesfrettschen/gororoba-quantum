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
