# Reviews of the echo and frame crossing on ibm_kingston

Subject: `gororoba_quantum/kernel_echo_frames.py`, `scripts/kernel_echo_frames_rule.py`, `scripts/kernel_echo_frames_check.py` and the case
`results/live/2026-12-26T012736.461313Z/`, gororoba-quantum pull request 1489, tier T3. Each reader worked in a separate worktree of the named commit.

## Gemini 4 Neon (high), head 5cd17f712: stopped by its time limit

The session ended after 30 minutes without a report. Its computations were kept and repeated; the design of that head had three operands and 244 circuits.

| Finding | Disposition |
|---|---|
| The estimate lacks the measured time per shot: 31 s would have been 40 s | Fixed: 9.2 microseconds per shot, fitted to retained jobs |
| The check admits plans beside the case | Fixed: the check compares circuits, device, delay, placements and price |
| An x pulse 0.05 rad too long turns a wait error into the reading "frames" in 256 of 256 trials | Fixed: the two pulses turn in opposite senses; the cause is in the power table |
| Scatter between frames gives a false gain in up to 8 percent of the trials | Fixed in part at 93942f110, and in full below |
| The sign of a contrast is ignored | Fixed: signed contrasts |
| Simultaneous echoes leave the ZZ phase of neighbors | Fixed: neighbors play them at different times |
| The two four-qubit operands cost more than half of the job and decide nothing | Adopted: one operand, 104 circuits |

## Gemini 4 Neon (high), head 93942f110: fix first

| Finding | Disposition |
|---|---|
| The fixed form is one draw from the frames, so three standard errors of the frames' gain are one standard deviation: up to 0.16 false readings | Fixed: that comparison decides nothing now. The scatter of the frames against that of equal circuits reads the gates |
| Eight frames need Student's law | Fixed |
| The frames with an echo against the fixed form with an echo would separate waits from waits with gates | Adopted as the scatter of the frames with an echo, which gives four readings |
| Echo and both lead to one next step | Fixed: four readings, four steps |
| No two waits of neighbors start and end together; 35.5 percent of the shared ZZ stays, and 42 waits take no echo | Confirmed by a second count (35.9 and 42 of 94) and stated in the case. The power table holds this ZZ |
| `T1` is named and never applied | Fixed: the constant is gone, and the script and the case say dephasing |
| The simulation draws shot noise without excess | Fixed: the second setting draws 1.54 times the shot noise |
| The second verdict omits the scatter of the frames | Removed with the verdict |
| Two x pulses raise a selector error by 0.13 points on this device | Adopted: planted at that size, it changes no reading |
| A wrong angle of sx and a phase of the x pulses are not planted | Adopted: both are in the table |
| The price constants miss 10 of 40 retained runs | The case names the filter and the misses |
| A job can be charged above 30 s | Stated: the ceiling bounds the execution, at most 32 s are charged |
| The check ignores ceilings, reserve, names of circuits, qubits of the circuits, the coupler flag, unequal lengths, dt and the error of a single bit | Fixed: each is refused and has a test |
| `exposure_holds` ignores shots per circuit | Fixed: refused. The other named settings are held by the check, which reads the plan |
| The analysis ignores custody and calibration, and names no excluded placement | Fixed, with a test |
| Tests compare sums of time, not start times | Fixed: the start of every sx and cz is compared |
| Five placements at one calibration do not decide how all later jobs are built | Adopted: the case limits the reading to these qubits at that time, and the next job repeats the plain cell |
| Drift within the job | Adopted: the analysis reports the contrast by copy |
| The factor 1.54 comes from Garnet | The rule now takes the noise from the job's own copies; 1.54 stays as a planted size |
| Detuning acts after an instant gate, and 24 devices serve all trials | Kept as a limit of the simulation: a gate acts at its start, and the phase of its own 8 or 17 dt follows it. The trials draw five or four of 24 devices, so their shares hold the scatter of that pool. The case calls the planted sizes assumptions |

## Iceman, head a8d42174b: proceed

| Finding | Disposition |
|---|---|
| The test of the waits makes two comparisons, so its chance of a false reading is up to 0.0027 | Fixed in the case |
| A ZZ phase that the echo leaves changes sign with the frame and scatters the frames without an error of a gate; leakage may do the same | Adopted: the case names both. In the power table ZZ of 40 kHz reads as both in 0.02 of the trials and as gates in none |
| Report the contrast of every frame: a frame that reads low on all placements points to a common error | Adopted: the analysis writes the contrast of every copy and frame |
| Void a job that keeps four placements, since the power for "both" falls from 0.88 to 0.47 | Refused: the seconds are spent by then, the false readings do not rise, and the table states the power of that case. The fall comes from the excess noise as well |
| The 1.7 s of the service have no check | The case links the fit over 23 pinned jobs that gives them |
| The check does not compare the greatest number of replicas, the isolated reference or the shots per circuit | Kept: `exposure_holds` refuses them before the plan is written, and the check reads the resulting circuits, shots and qubits |
| The circuits that read 0 and 1 lack the structure contract | Kept: they hold X, a barrier and measurements, without a wait or a frame |

## Advisor, head 4edf28ce9: not ready

| Finding | Disposition |
|---|---|
| Relaxation differs between frames and not between copies, and no test holds the gates reading against it | Tested: at 100 and 80 microseconds the frames with an echo scatter 0.004 and 0.006 more than shot noise, where 0.7 is needed. The cause is in the power table and reads as none in 400 of 400 trials. The rule reads the calibrated model of the dry run as none, with a scatter of 1.26 against 1.71 |
| Offsets of 40 kHz may read as both | Confirmed: 0.80 of the trials. The case states that "both" does not prove an error of the gates, and why its next step holds |
| Phases of the gates and of the x pulses together may raise the contrast of the fixed form | Tested: gates in 397 of 400 trials |
| `approved_run.sh` tries three times, the case allows one attempt | Read: it tries again only while nothing was sent. After a send, complete or not, it ends |
| The law is tested on 3 of 12 forms | Fixed: on all 12 |
| The cancellation of a wrong x angle degrades with an offset | In the table: 20 kHz with pulses 0.05 rad too long reads waits in 0.88 and both in 0.12 of the trials |
| The dry run is older than the check | The check admits the retained plan, and the submit plans and checks again before it sends |

The report of the second Neon session was complete. Its launcher exited with 5, since another session had added a branch to the shared configuration.

## Codex, hosted round, head de3f1c7fe

| Finding | Disposition |
|---|---|
| P2: the contrast by copy and frame writes the values with an echo under both settings | Fixed: a second loop had taken the index. The test compares every value with the counts |
| P2: a calibration that changes during the shots of one circuit passes | Fixed: the analysis reads the execution of every circuit and voids the job on a change, on two calibrations and on an unknown one; tested |
| P1: the four circuit sets are built one after the other | Fixed: `parallel.ordered_map` builds them, and the 104 circuits and their order are unchanged |
| P1: a selector circuit with one outcome in every shot makes the scatter undefined, and the reading falls to none | Fixed: the rule refuses such a job; tested |

## Result of the job: Iceman, head ce8c9c0ab: proceed

The reader recomputed the gains and contrasts from `collect.json` with its own code and found the values of the analysis.

| Finding | Disposition |
|---|---|
| "0.03 to 0.04 of the contrast is missing" names no cell | Fixed: 0.365 against 0.398 of the model, both with echo and frames |
| No check guards the figures of the result | Fixed: two gates replay the analysis and the values of the placements |
| The errors per placement hold eight frames and the scatter holds four | Kept: the document gives the values without their errors, and scatter and error at equal shots |
| Offsets are excluded within the model of the simulation alone | Stated as a suggestion, with the simulated shares |
| A repeat on other placements is the cheapest test of the frames | Adopted as the falsifier in the result |

## Result of the job: Codex, hosted round, head c6a486e0a

| Finding | Disposition |
|---|---|
| P1: the claims land in the change that retains the run | Fixed: this change holds the run, its registers and its result; the two claims follow in a later one |
| P1: the submitted case is edited after the run | Fixed: `CASE.md` and `case_meta.json` have the bytes of commit 2cd3c5650, from which the job was sent. `ci/seed_provenance.py --runtime` had refused the case for naming the seeds of its circuits, which the register gives to the code; it admits such a seed in a `case_meta.json` now, with two mutations in its self-test |
| P1: the loop over the choices of four frames is serial without a recorded time | Fixed: 9 ms, recorded in the script |
| P1: the share of "both" at 10 and 20 kHz does not bound the sizes between them | Fixed: the result gives the two simulated sizes and calls the inference a suggestion |

## Claims: Helium medium, head 14b951099: fix first

| Finding | Disposition |
|---|---|
| The gain that random frames need is 0.0215 and reads 0.021 | Fixed: 0.02153 rounds to 0.022 in the result and the claim |
| 0.398 and 0.0206 stand in a claim whose evidence omits their files | Fixed: `record.json`, `placements.json` and the second gate are named |
| The boundary names neither the cell that the simulated offsets enclose nor the sizes left out | Fixed: both named |
| "Steady phases lower the contrast" lacks its scope | Fixed: in this job |
| The condition that refutes the second claim names no frames, no echo setting and no error, and one job hardly decides it | Fixed: a ratio of variances over both echo settings with the limit four, and its error rates of 0.10 and 0.11 at four degrees of freedom |
| All eight frames with an echo scatter by 1.96 times their shot error | Added: 0.28 against 0.14, chance 0.004. The frames lower the scatter and do not remove it |
| Placement 5 has a qubit with a T2 of 31 microseconds | Added as an untested candidate |
| The second claim does not rest on the first | Fixed: the link is removed |
| The 70 choices of four frames share eight frames | Added to the boundary |
| `placements.json` holds no job id and no digest of its input | Kept: the claim pins both files by digest, and the gate recomputes one from the other |
| No check compares the figures of the prose with the files | Kept: the two gates guard the files, and the readers compare the prose |

The launcher exited with 5, since this session had deleted a merged branch from the shared configuration; the report was complete.

## Claims: free pair (Iceman; Nemotron Lightning), head 410433ce1: proceed, proceed

Iceman recomputed the figures of both claims, the variance ratio (15.1) and its error rates (0.104, 0.114) from `collect.json`.

| Finding | Disposition |
|---|---|
| 0.02153 is written where the analysis stores 0.0215 | Kept: 0.02153 is the value before the analysis rounds it |
| The chance of 0.004 takes one error for five placements; weighted by placement it is 0.001 | Fixed: the result states both |
| The factor of 15 follows from the four-frame scatter, not from the listed eight-frame values | Kept: the claim says four frames |
| 0.398 is the model of the run's record and not of the simulation | Kept: the claim names the calibrated model and cites `record.json` |
| Drift within the job may mimic the scatter of the frames | Boundary: the copies of the fixed form stand in four blocks across the job and scatter by 0.90 of the shot noise; a pair of frames stands in one block, so a drift that spares the fixed form stays open |
| Errors of assignment, leakage and ZZ may contribute | Boundary: the claim leaves the cause open |
| No gate compares the prose with the files | Kept, as above |

Two findings of Helium medium lacked a disposition above:

| Finding | Disposition |
|---|---|
| The echo gain differs by placement, from -0.015 to 0.100 in the fixed form | Added to the result and the boundary, with the standard errors between placements: 0.020 fixed, 0.011 random |
| `kernel_echo_frames_placements.py` runs neither the custody check nor the exclusion of placements | Kept: the analysis of the same `collect.json` runs both and excludes none, and the claim pins that file |

## Claims: Advisor, head 09fa8219a: fix before the hosted round

| Finding | Disposition |
|---|---|
| A register may pin the bytes of `RESULT.md` | Checked: no tracked file holds its digest |
| Two findings lack a disposition | Fixed, above |
| The falsifier was replaced on data that nearly met the old one | Fixed: the old one stands as withdrawn, with that reason |
| "Four shuffled blocks" was read from ranges of positions | Checked: copies 0, 1, 2 and 3 stand in four consecutive blocks of the submitted order |

## Claims: Codex, hosted round, head 39c2ad48c

| Finding | Disposition |
|---|---|
| P2: the error rates of 0.10 and 0.11 belong to a ratio at four degrees of freedom and not to the pooled statistic | Fixed: called an illustration, with the values at four and eight degrees of freedom; a new case calibrates the statistic by simulation |
| P2: the scatter of the copies does not exclude a drift that acts on the frames alone | Fixed: the result states what the copies show and names the case left open |
