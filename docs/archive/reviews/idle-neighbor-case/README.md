# Review of the Garnet case on a leaf that no gate touches

Subject: [the proposal](../../../../results/iqm/proposals/idle-neighbor-level2-garnet/CASE.md), 2026-12-28. Every point was checked against the code, the retained shots or a simulation.

## First form: agy (Neon high)

| Finding | Verdict | Change |
|---|---|---|
| Without barriers the untouched leaf turns back during the first gate, also in the retained job, where its errors do not grow with the gates | confirmed on the retained circuits and shots | three timings of the pulse; the two evidence texts corrected |
| A detuned center feigns level 2 | confirmed | an own verdict; rate stated |
| A center in 0 biases the test, second against twice | confirmed | second is weighed against stay |
| If both turns 01 fail, twice reads right | confirmed | planted, and a limit |
| The wait circuits are checked and not taken off | confirmed | taken off every contrast |
| Three copies leave a drift and one coherence | confirmed | four copies, tested |
| The share of the turn 12 depends on what level 2 reads; no check of the coupler; another gate leaf for QB16 | confirmed | read from the turn 12 alone; coupler checked; the star of 2026-12-28 pinned |
| The turn 12 is priced as 16 ns | confirmed | priced as 40 ns |

## Second form: agy (Neon high) and OpenCode (DeepSeek v4.1 Flash high)

| Finding | Verdict | Change |
|---|---|---|
| Plain level 2 is named for a center detuned by about 20 MHz (agy) | confirmed | first pulse below 2 errors; 0.04 to 0.09 is left and stated |
| "Not level 2" uses too small an error and appears above 0 (both) | confirmed | errors of the whole contrasts; the condition added in the final form |
| Errors shared by center and leaf add to the level contrast (agy) | confirmed | the values after a wait are taken off |
| Such errors that come only with the gate and differ by reading fake a cause (both) | confirmed; no circuit of this job removes them | a limit |
| The weights assume that level 2 reads like level 1 (both) | confirmed | weights from the wait circuits, tested for four readings of level 2 |
| A cause of half strength in one timing is called absent (both) | confirmed | absent means below half by 3 errors; a mixed verdict added |
| The mechanism is read in early, where the pulse of the gate leaf overlaps it; circuits of held are unused (agy) | confirmed | read in overlap; circuits moved |
| "Not level 2" with both turns failing means not shown (OpenCode) | confirmed | stated |
| Level 2 decays during a pulse and shifts m by 0.002; a center in 0 before the reading raises m (agy) | confirmed, small beside the limit of 0.65 | none |
| The files changed while it read (OpenCode) | confirmed: the repair was under way | the final form is committed as one |

The repairs lowered the chance of a full answer from one job to about a half, so the case became two jobs that are read together. Scatter between circuits was then measured in the retained job: 0.00104 against 0.00097 from the shots.

## Final form: agy (Neon high)

| Finding | Verdict | Change |
|---|---|---|
| "Not level 2" still appears for values a little above 0; a half and half mix gets it in 0.4 of the runs | confirmed: the condition stood in the text and not in the code | added, with a test |
| A level 2 that reads as 1 less often than level 1 can exceed the pattern and is then downgraded | confirmed | compared with the larger of the pattern and its expected value |
| Schedules, bits, weights, the reading of two run directories and the submit checks | held | none |

## Result and code: hosted Codex round on b02d2c8d7

| Finding | Verdict | Change |
|---|---|---|
| The claim gives a covariance contrast as a share of the shots | confirmed: the plain share of both wrong, flip less stay with the leaf held, is 0.0117 before the wait is taken off and 0.0106 after | the claim and the result name the statistic; plain shares added; the verdict is unchanged |
| The simulation tests seed from a literal 11 | confirmed | a new QRNG value for all tests of the file, allocated |
| The reusable analysis stands in the case script | confirmed | moved to `gororoba_quantum/iqm_idle_neighbor.py`; the analysis file and the case rebuild byte for byte |
| Independent simulated trials run one after another | confirmed | run through `parallel.py`, with the planted causes passed to the worker |

The case still calls the retained 0.0044 a share. It keeps its text as sent, and the result carries the correction.
