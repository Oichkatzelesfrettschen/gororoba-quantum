# Review: plan of the Pauli-frame experiments

Order set by the owner on 2026-12-24: `vibe` with GLM 5.3, then Mistral 5 Flash, each at the `max` level with the findings resolved in between, then the Advisor. `agy` was named first and had no allowance left.
An earlier design, Grover alone, was read by `opencode-go/beam-contributor#high`; verdict: drop it for the kernel circuits, which the present plan puts first.

## First read: GLM 5.3 through vibe, head 50b03c77b

Verdict: change first. The reader confirmed the frame construction, the error formula and the wire order, and changed no file.

| Finding | Disposition |
|---|---|
| Leakage without any coherent error gives the verdict "coherent" | Accepted. The verdict names a class, "frame-dependent" or "shared", and no mechanism. A first repair, a fit with a leakage term, failed: its channel moved no population (second read, finding 6) |
| On IBM two quarter turns of one phase merge into a half turn | Accepted: barrier inside the slot, no optimization, and a refusal unless the submitted instruction sequences agree |
| "Not coherent" is wrong in 5.2 percent of coherent Kingston devices | Accepted: rates restated for the new rule; "shared" under coherent errors is 0.05 on a Garnet star and 0.00 on a Kingston star |
| The rule sees a displacement above 4 only | Fixed: both sides |
| The quiet spread is not relaxation; drift lands in sigma | Fixed: the text names the source, and the copies of the compiled circuits estimate the drift |
| 96 circuits buy one star, not three | Refuted: a Kingston circuit runs on all three stars at once, as the earlier case did; the table now says so |
| The identity frame separates the pulse pattern from the frame | Accepted at first, then dropped: with one copy a job its difference from O has an error near 0.17, and no rule used it |
| The plan code has no test | Fixed for the verdict, the planted errors, the star circuits and the placements |
| The price is an extrapolation | Stated as a limit, with the ceiling |
| Probe the errors of the first star directly | Not taken: no gate-error model fits the retained counts of any star, so fitted probe phases could not be carried to the reading |

## Second read: Mistral 5 Flash through vibe, head 5330d976f

Verdict: change first. That head fitted 15 gate errors to the frames and predicted the compiled circuit. The reader changed no tracked file.

| Finding | Disposition |
|---|---|
| 1. A ZZ phase between leaves, outside the model, returns "explained" with a wrong cause | Confirmed. The fit and its verdict are removed; that error is now planted in the simulation of a rule that uses no model |
| 2. A poor fit widens the agreement test | Confirmed; removed with the fit |
| 3. The simulation plants errors of the model only | Confirmed; leakage that moves population and crosstalk are planted |
| 4. The table lacks a cell for a quiet reading with a displaced prediction | Accepted for the new rule as well: the cell "hidden" |
| 5. An error in the readout calibration enters the T2 factor | Moot for the verdict: a readout error of the selector alone cancels in r. |
| 6. The leakage channel is pure dephasing | Confirmed; replaced by one that moves population, with a test |
| 7. One minimum from two starts; the stated errors contain the prior | Moot |
| 8. "11 of 11" bounds a failure rate at 27 percent only | Accepted; the new rates come from 48 devices with 200 runs each |
| 9. The herald could select by outcome | Answered by an argument, without a check: it is measured before the circuit. Stated as a limit |
| 10. The Grover table does not support "below 0.003" | Accepted; a null bounds the spread at about 0.013 |
| 11. Frame s808 as well | Accepted, and found necessary: s808 itself reads 4.2 and 3.7 standard errors off its value in two of three runs |
| 12. Is the displacement in the gates at all? | Left open by the plan: the verdict names a class |

## Checks that decided the change (exploratory)

- Copies of one circuit agree within 1.14 to 1.42 per degree of freedom in the three Garnet runs. The error is stable.
- Eleven additions to the 15-parameter model (readout, readout crosstalk, leakage in two directions, spectator phases, axis tilt, detuning, idle ZZ, losses per gate and per coupler) leave 8 or more on
  the first star. The largest models predict the other run worse.
- Control, asked for by the Advisor: the same model on the second star, whose reading passed. It leaves 24, and 13 with free readout. The model is inadequate on every star, so its fit names no cause.

This read covered the superseded design. The owner then asked for further reads of the present one.

## Advisor, head f0f1807aa

| Finding | Disposition |
|---|---|
| 1. No cell for a quiet compiled circuit with displaced frames; leakage falls there in 81 percent of the runs | Fixed: F is judged on its own, the cell is "hidden", and leakage reads "hidden" in 0.95 of the runs. Averaging over frames is recommended only where F is not displaced |
| 2. The retained readings carry smaller errors than the merged case | Fixed: one variance, shot noise times decision.PHI, in the table and the rule; a test compares it with the merged numbers |
| 3. The identity frame has no rule | Dropped, with the readout circuits |
| 4. s124 reads high on both stars; ask the owner about two jobs on each | Adopted as the recommendation: the rates of two jobs a star are close to those of four. The owner decides with the price |
| 5. The answer about the herald is an argument | Labeled so |
| 6. Garnet's submitted form must keep both quarter turns | A check of the mock run |

## Free OpenCode pair, head 7b6e0efd7

`opencode-go/iceman-contributor-free` and `opencode-go/beam-contributor#high`. Both: fix first. Both recomputed the retained table and confirmed the selector bit, the ceilings and the frame construction.

| Finding | Disposition |
|---|---|
| Mixed causes make "shared" and "hidden" false as worded (both) | Confirmed by a simulation of five mixtures. The meanings now speak of the mean over frames, the two answers are reported beside the verdict, and two mixtures join the simulated table |
| A stopped sequence raises an error, though the case promises a report (Iceman) | Fixed, with a test |
| O is a ratio of means and F a mean of ratios; a vanishing contrast falls into a quiet cell (both) | Fixed: one estimator, and "unread" below 5 standard errors of the contrast |
| No check of the submitted form on Garnet (Iceman) | The builder refuses frames of one circuit with different pulse patterns. The compiler's rule, one SX pulse for a quarter turn of any phase, is read from the vendor's source; its output is not visible |
| No statement for four verdicts together; the void test has 12 degrees of freedom, not 4 (both) | Stated. The number 4 stood in the brief and not in the plan |
| "s124 reads high on both stars" at 1.9 standard errors (both) | Accepted: the text calls the value on the second star not resolved |
| That offset is an artifact of the reference (Beam) | Not adopted: it presumes that the subtraction is right, and the offset of s808 is itself unexplained |
| The herald could depend on the frame (Beam) | The analysis reports the scatter of the kept share |
| The kept shots enter as one harmonic mean (Beam) | Kept: they vary little between circuits, and the kept share is reported |
| Do repeats of one frame scatter like different frames? (Iceman) | Taken: one frame of s124 is sent twice in every job, in the four free places. The shots went from 5,000 to 4,800 to hold the executions |
| Frame s808 alone on the second star (Beam) | Contained in the present jobs |

## GLM 5.3 through vibe, head 56d8f0bc6

The sign-in limit ended the read after 13 minutes, before a verdict. The findings below come from its session log, whose last note ranks them.

| Finding | Disposition |
|---|---|
| The compiled circuit plays 142 SX pulses and its frame 124 (61 and 42 for s808); the simulation timed every PRX as one pulse, so it had the order of the lengths reversed | Fixed: the simulation counts the pulses, with a test. The reading of the compiled circuits moves by 0.015. The plan states the difference |
| "Differ by chance at level 0.005" overstates the rate; it computed 0.001 to 0.0015 | Fixed in the text |
| The 0.18 "that relaxation gives s124" has no source; the calibrated model gives 0.08 to 0.09 | Fixed: the number is the simulated frame mean with relaxation and small errors |
| The simulated s808 rows use the circuits of the case of 2026-11-28; the frame case sends those of 2026-11-30, whose s808 circuits differ (s124 is the same) | Fixed: the simulation takes the circuits and the calibration of the case that is sent. The rule and the jobs are untouched |
| The second reading of the repeated frame is not reported | Fixed: both readings stand in the report |
| The kept share of 0.72 is that of the second star; the first kept 0.89 | Kept: the simulated errors of the first star are about 6 percent too large |
| The overrun of 1.5 clears the cancel threshold by 0.06 s | Known: the shots were set to 4,800 for this check. A job that is cancelled stops the sequence |

It confirmed the retained table with its own code, the digests, the build, the selector bit, the seeds, the star of the second case and the cost range.

## Mistral 5 Flash through vibe, head f92c6b7b9: fix first

| Finding | Disposition |
|---|---|
| The error of O holds shot noise alone, so a drift that does not void (up to 4.2 per degree of freedom) understates it by up to 1.65 | Fixed: the scatter of equal circuits beyond 1.54 widens the noise of both readings, with a test |
| "Shared or hidden" names a cause every pulse carries, though 0.05 of the simulated coherent devices land there | Fixed in the text |
| "Hidden" also arises when two errors cancel in the compiled circuit | Fixed: the row speaks of the reading |
| A large negative contrast reads "unread" | Kept: the rule refuses a reading there, and no retained contrast is negative |
| One pulse sequence is checked in the submitted form only | Stated in the plan. The vendor does not return its compiled form |
| The control on kept shots has no level | Fixed, see the next section |
| "Unread" is missing in the tables; a star without a job is missing in the report | Fixed |

It recomputed the retained table from the raw shots with its own parser and confirmed the degrees of freedom, the seeds and the selector bit.

## Five Claude readers with one task each, head f92c6b7b9

| Reader and finding | Disposition |
|---|---|
| Physics and statistics (fix first): a change of the chip between the two jobs of a star makes equal frames "differ", in 0.91 of the runs at a jump of 0.5 on s808; the reading of s808 on the first star moved by 0.51 between two retained runs | Fixed: frames are compared within a job, the frame mean of each job is reported, and a test plants the jump |
| The same: "mean biased: no" can hide a resolved bias below 0.3, and "quiet" is read as no bias | Fixed: both texts name the 0.3 |
| Error rates: at a drift of 0.01 the frames "differ" in 0.16 to 0.24 of the runs with exact circuits, and the error of O covers 0.88 | Fixed by the widened noise; the new rate is not computed |
| Error rates: on the second star frames of s124 that spread by 0.45 read "differ" in 0.19 of the runs, against 0.89 on the first | Stated in the plan as a limit |
| Kept shots (fix first): equal copies scatter by 12 to 25 times shot noise; the share follows the circuit before (R squared 0.70 to 0.85), not the one after (0.13 to 0.32) | Fixed: the control compares frames with equal copies. The residual excitation as its cause is a hypothesis |
| Submission path: collect returns 0 for a cancelled job, no command compares the calibration set or the balance, and a cancel can bill 14 s | The session reads all three before each job; the bill is stated under residual risk |
| Circuits: a separate simulator reads all 400 circuits from the case files; every selector difference agrees within 5.5e-11 and every digest matches | No finding |

Two smaller results of these readers: within equal copies of 2026-12-24 the kept share and the selector share correlate (r = 0.31, p = 0.0016; the other runs 0.17 and -0.10, p = 0.13 and 0.37), unresolved; and a collect command
can end on a network error while the job runs, so it is repeated at once and never replaced by a submission.

Rates after the repairs (500 planted stars a row, retained contrasts): equal frames "differ" in at most 0.004 with a jump of 0.5 or 0.8 between the jobs, and in 0.03 to 0.07 at a drift of 0.01; the interval of O covers 0.93 to 0.98
(1.96 errors); frames of s124 with a spread of 0.45 "differ" in 0.82 on the first star, 0.81 with a jump of 0.5 as well, and 0.26 on the second.

## Advisor, head d48c4ac88

| Finding | Disposition |
|---|---|
| The simulated tables predate the comparison within a job | Regenerated |
| The repairs are shown by single planted tables; compute the rates | Done, see above |
| A cancelled job can bill 7.0 credits, above the 6.5 the owner saw; the case asks for a new approval after a new calibration set | Both go to the owner before a paid job |
| The GLM session was read in part | Read to its ranked list; two findings added |
| Read the mock run for the pulse rule and a compiled form | The vendor returns counts, shots and estimates, and no compiled form; stated in the case |

## Mock run of first-a, one reader of the records

Proceed: the submitted body holds the 100 circuits of the case. It expects 6 s billed for a chip job, with 6 to 9 s possible by the scatter of the earlier runs, so the stop above 8 s can trigger without a fault.

## Grok 4.7 high, head c60c5f0ae: science worth it after a change, advantage no, fix first

| Finding | Disposition |
|---|---|
| F is the ratio of the pooled frames and not the mean of their readings: frames with contrasts 0.8 and -0.4 pool to +8 while their readings average to -1 | Fixed: frames of mixed or weak contrast are unread, with this input as a test. In simulated devices the two differ by 0.07 at most, so the pooled ratio stays |
| A negative contrast of any size is unread, though the ratio is defined | Fixed: the contrast may lie on either side |
| The compiled s124 circuit has 123 SX pulses, not 142 | Refuted: the count takes the 19 angles other than a quarter or half turn as one pulse; the compiler's rule gives them two (30 + 2 x 56 = 142) |
| 0.67 of the simulated s124 verdicts change nothing | Kept for a random device. Given the displacement that the first star showed twice, 0.64 (s124) and 0.91 (s808) are frame-dependent |
| Run the first star alone, about 8 credits; leave the second unsent | Adopted: the second star follows only on a resolved verdict |
| No quantum advantage; the method is randomized compiling (two papers from memory) | Adopted. Both papers were looked up and exist as cited |

It confirmed the identity 8 + 8r = 16 D_c / (D_c + D_r) and the values 4 and 8 from the ranks and from the submitted circuits.

## Results of the two Garnet jobs, head 0e7d635f4

Three readers recomputed the verdict table from the raw shots and agree with it; two of them used their own arithmetic. The rule scripts did not change after the commit before the first job.

| Reader and finding | Disposition |
|---|---|
| Iceman (fix first): "3.3 standard errors away" reads as the distance from zero | Fixed: combined errors above this reading |
| Iceman, GLM 5.3: the mock run of the rebuilt case is missing in the record | Fixed |
| Iceman: the listed CZ fidelities fell and may explain the lost contrast; Beam: the only numbered candidate | Refuted by computation: a model with the published figures falls from 0.66 to 0.63, the measurement to 0.35 |
| GLM 5.3 (record stands): p at shot noise is 0.000007, not 0.00001 | Fixed |
| GLM 5.3: this reading lies 2.4 and 3.7 standard errors from the November readings | Kept at 1.8 and 3.3, which combine the errors of both runs |
| Beam (record stands): O lies 1.6 standard errors below the lower end of the prediction | Adopted: the record now calls the test weak |
| Iceman, GLM 5.3: the one follow-up with value is a repeat on the first star with a level registered for its own noise | Noted. The lost contrast comes first, since it halves the power of any repeat |
| Iceman: "pooled copies" are means of frequencies | Kept: 0.003 apart |

Advisor, last, head b1b35d893: the result stands; two exploratory sentences needed a check.

| Finding | Disposition |
|---|---|
| "24 percent at zero depth" assumes an equal loss in every coupler; run the model with the calibration of the day before | Withdrawn. That set gives 0.12 and 0.58, and the runs read 0.35 and 0.59: drifting couplers are now the candidate |
| Relaxation makes frames differ too; compute the spread under the published errors | Computed: 0.004 and 0.001 against 0.010 and 0.014 measured. The sentence stays, with the numbers |

Mistral 5 Flash, on the resolved head 238e3cc4f: record stands.

| Finding | Disposition |
|---|---|
| The selector counts of the frames differ on both operands, p = 1.5e-12 (s124) and 8.9e-32 (s808), while equal circuits agree | Confirmed by a second computation, tracked in `scripts/iqm_kernel_contrast.py`, and stated first among the exploratory readings |
| Its explanation for s808, that the movement cancels in the ratio | Not adopted: the ratio test has 18 degrees of freedom against 72, and a spread of 0.014 in each probability predicts about 0.37 in the reading against 0.23 observed, within the scatter of 18 degrees of freedom |
| The s808 circuits of 2026-11-28 are another compiled form | Fixed: stated in the case and the script |
| The p of 0.0053 moves between 0.0029 and 0.043 when one frame is left out | Added |

Hosted Codex review of pull request 1453, head 81847e7a5: five findings, all confirmed.

| Finding | Disposition |
|---|---|
| The error of F describes the plain mean of the readings, and F is the ratio of the pooled counts | The rule was registered before the jobs and stays. The error of the ratio is computed beside it (0.147 against 0.153, 0.067 against 0.067): no verdict changes. A test compares it with resampled frames |
| A circuit that reads one value in every shot makes the control statistic undefined and hides disagreeing copies | Fixed with two tests; such a circuit adds no degree of freedom, and a control without any is refused. The runs hold no such circuit, and the analysis replays byte for byte |
| The Kingston simulation assumes one single-qubit error of 2.5e-4 | Fixed: the listed error of each qubit, up to 9.1e-4; the Kingston rates are computed again |
| The replay of the retained records runs in a workflow | Moved to three gates of `ci/gates.json` |
| The four jobs of the case are built one after another | Built through `parallel.ordered_map`; the case is unchanged byte for byte |

Advisor, after the hosted round, head 2daeacb1b:

| Finding | Disposition |
|---|---|
| The registered error belongs to the plain mean, which was not computed | Computed: 2.8 and 1.1 errors from the exact value, so this pairing changes no verdict either |
| The suite ran before the merge with main | Merged, and the contract and case tests ran on the merged tree |
| One more test replays retained runs | Moved into the record and gate of `scripts/iqm_kernel_contrast.py` |
| Solve for the QB8-QB9 fidelity that gives the measured contrast | None does with the other two couplers at the values of the day before. QB8-QB9 alone is excluded by s808 |
