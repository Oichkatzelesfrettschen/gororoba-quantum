# IQM Garnet: the couplers of the first star beside the A_5 kernel circuits

Status: run on 2026-12-25 as approved. Outcome: **not explained** ([Result](#result)). Read by two reviewers and the Advisor before the run ([record](../../../../docs/archive/reviews/iqm-link-check/README.md)).

- Case directory: [a5-kernel-link-check-garnet](../../cases/a5-kernel-link-check-garnet/cases.json), built by `scripts/iqm_link_check.py`.
- `cases.json` sha256 `a2903d6c9fea31b7db1e879bcead20504c05b36690585d6ae1d6e1b25debe2fe`; `prediction.json` sha256 `a99310d18ab112947dd0b9e7a70ebd29760546412f2bb67f9fcf612d48c1dcbb`.
- Calibration set `7e0a2ceb-14e5-4a6f-aa82-072e9751a054`, read live on 2026-12-25 (UTC): the set of the runs that lost contrast. It is replaced at the daily pause that starts at 2026-12-26T01:15Z.
- Backend `iqm:garnet`, 0.50 credits per second. Balance 21.00 credits, expiring 2027-01-01T00:00Z, read 2026-12-25T15:31Z.

## Question

On 2026-12-25 the Pauli frames of the kernel circuits kept 0.38 (s124) and 0.61 (s808) of their contrast on the first star, where the published calibration predicts 0.65 and 0.87. The compiled circuits lost as much
([contrast.json](../a5-kernel-frames-garnet/contrast.json)). Which measured error accounts for that, and do the differences between Pauli frames, found after the fact in that run, repeat?

Two kinds of error fit the two numbers. The log loss of the frames beyond the calibration is 0.52 for s124, which plays 29 CZ gates, and 0.35 for s808, which plays 9.

- An error that grows with the circuit: the couplers, or the qubits that wait.
- A loss of about 0.27 that does not grow, with about 0.01 more per CZ gate, such as a wrong start state or readout. The herald also kept fewer shots than in November (0.78 against 0.89), and the second star read low on 2026-12-24.

## Jobs

Two jobs, `check-a` and `check-b`, each 96 circuits x 4,800 shots on QB13, QB3, QB8 (center) and QB9, in one shuffled order. Heralding and one active reset cycle, as before.

| Part | Circuits a job | Content |
|---|---:|---|
| Kernel | 56 | two copies of the eight compiled circuits; frames `f00` to `f04` of the earlier job `first-a`, byte for byte, the same in both jobs |
| Links | 24 | per coupler a train of 2 or 16 CZ gates, from inputs on the equator and in the Z basis, two Pauli frames each with complementary outcomes. In the Z basis the two frames hold complementary states throughout, so a waiting qubit is as often in 1 as in 0. Two CZ gates on each other coupler before and after the train hold the other two leaves in wait during it, since the chip plays every gate as early as it can |
| Star | 8 | the three couplers in turn, 2 or 6 gates each, same inputs and frames |
| Readout | 8 | the patterns 0000, 1111, 0101 and 1010, twice |

The seeds of the two jobs are indices 0 and 1 of `docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json`. The builder refuses a link or star circuit whose noiseless outcome is not the planned bit string.

## Analysis, fixed before the run

1. The readout circuits give the readout errors of each qubit, and every correlator of the link circuits is corrected with them.
2. The log ratio of a correlator between 2 and 16 gates, over 14, is its loss per gate; preparation and readout scale out. Its excess over the same number in the model is the factor that the model lacks.
   The fit takes this step twice, the second time for what relaxation in the guard gates adds. In the Z basis the excess gives a loss common to all operators. On the equator it gives, besides, the dephasing of the leaf, of the center and of their parity. The waiting leaves give T1 and T2.
3. The noise model with these numbers and no other change predicts the contrast of the kernel frames. No kernel or star circuit enters a fit.
4. Log losses of the kernel frames, per operand: A against the published figures, B against the model with every measured error, S against the model that puts the excess of ones read from an empty register into the start state instead of the readout.

| Condition, in this order | Outcome |
|---|---|
| a kernel contrast below five standard errors at 1.54 times shot noise (each job and the pool), a link correlator at or below 0.04, or more than 0.9 of the shots starting in 1 on some qubit | unread |
| A differs by more than 0.2 between the jobs | unstable |
| A below 0.15 on both operands | recovered: the contrast is back or above the published figure, and the run does not say what took it |
| B below -0.15 on an operand | overpredicted: the probe circuits lose more than the kernel circuits do |
| B below 0.15 on both | measured errors explain; the rows "couplers", "waiting", "growing" (both) and "readout" say which |
| the star circuits lose at least 0.0052 per CZ gate more than the model with every measured error, at three standard errors (0.15 over the 29 gates of s124) | couplers in turn lose more: an error that needs two active couplers acts, and the reading on the fixed loss is void |
| S within 0.15 on both | start state explains |
| else | not explained |

The bound 0.15 is about twice the largest log loss of the November runs (0.08).

5. Frames: the product of the deviations of a frame in the two jobs, less what the model with the measured errors gives that frame, summed over the circuits of both operands. Three null laws: one permutes the frames of the second job within each circuit, and two flip the signs of either job's deviations from the median, which allows frames of unequal scatter. The largest level counts. Level 0.005.
6. Reported without a verdict: the offset of the compiled circuits from 4 and 8, and each number by itself. The frame mean of this run rests on five frames, so it gets no displacement verdict.

## Prediction

- On calibration set `7e0a2ceb`: the errors that grow with the circuit ("growing") leave a log loss of at least 0.15 on both operands. Growing errors that leave less than 0.15 on both count against it, and then the fixed loss is refuted. At least 0.15 on one operand alone leaves it undecided. The outcomes "couplers in turn lose more", "unread" and "unstable" decide nothing about it.
- Earlier probes do not decide this: the CZ trains of 2026-12-24 ran on the second star and read phases (up to 0.04 rad per gate on a leaf), not losses.
- The outcome among "measured errors explain" through the readout, "start state explains" and "not explained" is open.
- On a later set: the contrast is predicted to stay low (A at least 0.15 on an operand). "Recovered" there means that the loss belonged to the earlier calibration, and it leaves the errors of that day unread.
- Frames: the difference repeats at level 0.005. A level above it counts against the finding of 2026-12-25.

## Simulated rates

`scripts/iqm_link_check.py simulate`, 16 devices a row, exploratory. "Repeats" counts the frame test. A and B are means, s124 and s808.

| Planted | Outcome | Repeats | A | Growing | B |
|---|---|---:|---|---|---|
| published figures | recovered 16 | 0 | 0.00, 0.00 | 0.00, 0.00 | 0.00, 0.00 |
| couplers of the day before | measured errors explain 16 | 0 | 1.62, 0.38 | 0.00, 0.01 | 0.00, 0.01 |
| couplers at 3 times the loss | measured errors explain 16 | 0 | 0.33, 0.12 | 0.00, 0.00 | 0.00, 0.00 |
| dephasing of 0.03 a gate | measured errors explain 16 | 0 | 0.63, 0.24 | -0.01, 0.00 | -0.01, 0.00 |
| parity dephasing of 0.05 a gate | measured errors explain 16 | 0 | 0.78, 0.31 | 0.01, 0.00 | 0.01, 0.00 |
| T1 and T2 at a third | measured errors explain 16 | 0 | 0.32, 0.05 | -0.01, 0.00 | -0.01, 0.00 |
| T1 and T2 at a tenth | measured errors explain 16 | 0 | 1.45, 0.21 | 0.03, 0.00 | 0.03, 0.00 |
| readout errors of 0.02 and 0.20 | measured errors explain 16 | 0 | 0.22, 0.22 | 0.23, 0.22 | 0.01, 0.00 |
| readout errors of 0.12 and 0.15 | measured errors explain 16 | 0 | 0.29, 0.29 | 0.28, 0.29 | -0.01, 0.00 |
| center starts in 1 at 0.15 | measured errors explain 16 | 1 | 0.36, 0.35 | 0.36, 0.35 | 0.01, 0.00 |
| every qubit starts in 1 at 0.10 | start state explains 16 | 1 | 0.51, 0.51 | 0.51, 0.51 | 0.29, 0.29 |
| fixed loss of 0.35 | not explained 16 | 0 | 0.35, 0.35 | 0.35, 0.35 | 0.35, 0.35 |
| fixed loss of 0.27, couplers at 2 times | not explained 16 | 0 | 0.44, 0.33 | 0.27, 0.27 | 0.27, 0.27 |
| leakage of 0.04 a gate | measured errors explain 16 | 6 | 0.23, 0.10 | -0.05, 0.01 | -0.05, 0.01 |
| phase of 0.15 between the leaves | unread 16 | 0 | not read | not read | not read |
| coherent coupler phases of 0.1 | recovered 11, measured errors explain 4, unread 1 | 15 | 0.14, 0.07 | -0.02, 0.02 | -0.02, 0.02 |
| couplers at 5 times in the second job | unstable 16 | 0 | 0.28, 0.12 | 0.00, 0.02 | 0.00, 0.02 |
| loss of 0.02 when the coupler changes | couplers in turn lose more 16 | 0 | 0.34, 0.09 | 0.34, 0.09 | 0.34, 0.09 |
| the device as measured | measured errors explain 16 | 0 | 0.98, 0.30 | 0.00, 0.02 | -0.02, 0.00 |
| the device as measured, fixed loss of 0.17 | not explained 9, start state explains 7 | 0 | 1.16, 0.47 | 0.19, 0.19 | 0.17, 0.18 |

The last two rows were added after the run. They plant the errors that the run measured, and the analysis returns the planted remainder. At a fixed loss of 0.17, near the bound, the outcome falls on either side of it.
Leakage and coherent phases, a ZZ phase between the leaves among them, differ between frames by themselves, so "repeats" is right for them. Over the other 15 devices the frame test fires in 2 of 240 trials. In runs without a frame effect it fires in 4 of 400 when one frame scatters six times more than the others, in 4 of 400 when the scatter doubles from frame to frame, and in 1 of 400 at a tenth of T1 and T2. A repeating spread of 0.010 is found in about 0.8 of runs, and one of 0.014 in 0.99.
The scatter of B over the trials is at most 0.05 (s124) and 0.01 (s808) without coherent errors, which bounds the statistical error of the prediction on "growing".

## Result

The owner approved this digest on 2026-12-25: one `garnet:mock` job, then `check-a` and `check-b`. Both Garnet jobs billed 6 s, 6.00 credits together, and compiled against set `7e0a2ceb`. They kept 0.74 and 0.73 of the shots.
Records: [analysis.json](../../runs/2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b/analysis.json) (registered) and [spread.json](spread.json) (exploratory, chosen after the result).

| | s124 | s808 |
|---|---:|---:|
| Contrast of the frames | 0.21 | 0.49 |
| Published figures predict | 0.65 | 0.87 |
| Same frames 14 hours earlier (`first-a`) | 0.39 | 0.62 |
| A, log loss against the published figures | 1.12 | 0.56 |
| Growing, with the measured couplers and waiting qubits | 0.17 | 0.30 |
| B, with every measured error | 0.15 | 0.28 |
| S, start state in place of the readout excess | 0.13 | 0.25 |
| Deviation of growing, B and S over redrawn counts | 0.04 | 0.02 |

| Coupler | Loss per CZ gate, measured | Published | Job `check-a` alone | Job `check-b` alone |
|---|---:|---:|---:|---:|
| QB8-QB13 | 0.034 | 0.006 | 0.033 | 0.034 |
| QB8-QB3 | 0.018 | 0.008 | 0.023 | 0.014 |
| QB8-QB9 | 0.029 | 0.006 | 0.028 | 0.030 |

- **Registered outcome: not explained.** B is 0.28 on s808, above the bound of 0.15 in each job alone and in all 16 redrawn runs.
- **The couplers lose two to six times the published figure** on the calibration set that publishes it. The figure is the loss common to all operators in the fit of the link circuits; the raw slopes of single operators run from 0.011 to 0.056 per gate, each above the model's. Two of nine dephasing factors come out at 1.003 and 1.005, above the possible 1, so the fit holds to about 0.005 per gate. With them and the waiting qubits the model accounts for 0.95 of the 1.12 on s124 and 0.27 of the 0.56 on s808.
- **Prediction on "growing": met by the registered rule, with s124 at the bound.** On s124 the value 0.167 lies above 0.15 by less than its deviation of 0.04, and the two jobs alone give 0.13 and 0.20.
- **One fixed loss stays possible.** The remainder is 0.15 on s124 and 0.28 on s808. The fit holds to about 0.005 per gate, which is 0.15 over the 29 gates of s124 and 0.05 over the 9 of s808, so the two numbers do not exclude one loss near 0.27.
- **Prediction on the frames: failed.** The difference between frames repeats at level 0.011, not below 0.005 (s808 alone 0.0036, s124 alone 0.64; the rule reads both together, so a frame effect on s808 alone stays a hypothesis). This counts against the finding of the earlier run.
- The star circuits lose 0.0024 +- 0.0023 per gate more than the model, so no error of two active couplers is seen.
- The compiled circuits read +0.47 +- 0.46 (s124) and -0.17 +- 0.18 (s808) off the exact values.
- Exploratory: within one calibration set the contrast of the same frames fell by a log of 0.60 (s124) and 0.23 (s808) in 14 hours. The ratio 2.6 is near the ratio 29 / 9 of the CZ gates, as for an error that grows with the circuit.

### A loss that does not grow with the train (exploratory)

The slopes of the link circuits cancel any loss that is the same for 2 and 16 gates, and the comparison of the levels with the model shows one (`loss_that_does_not_grow` in [spread.json](spread.json)). Log deficits, mean over the eight cells of an input:

| | QB8 (center) | QB13 | QB3 | QB9 | sum of the three leaves | product of the three leaves |
|---|---:|---:|---:|---:|---:|---:|
| Inputs on the equator | 0.25 | 0.12 | 0.20 | 0.17 | 0.50 | 0.07 |
| Inputs in the Z basis | 0.21 | -0.09 | 0.05 | -0.06 | -0.09 | -0.24 |

- The center loses about 0.2 in both bases. The leaves lose 0.12 to 0.20 on the equator alone.
- On the equator the losses strike the qubits in the same shots: every product with the center loses 0.23 to 0.26, no more than the center alone. In the Z basis the losses of the center and the leaves add up.
- Wrong bits of neighboring shots do not correlate (0.004 or less, error 0.003), so the cause changes from shot to shot.
- The readout circuits do not show it: they read a 1 on the center wrong in 0.034 of the shots.

Hypothesis: in about a fifth of the shots an event on the center QB8 spoils the phases of all four qubits. It has the size of the remainder on the kernel circuits. This run does not show that it causes the remainder, since the kernel circuits have no such probe, and the model misses products of leaves in the Z basis by up to 0.24.
A test that could refute it: the same probes with the center idle, and on a star with another center. Leakage and coherent errors stay candidates as well (see "Residual risk"). The run covers one star at one time.

## Why a simulation cannot answer it

The simulation returns the error that is planted in it. Which error the chip has is the question.

## Cost

- Two jobs of 100 circuits x 4,800 shots billed 6 s each on 2026-12-25. Expected here: **6 to 8 credits together**. The runtime model gives 7.53 s a job.
- Ceiling 6.5 credits a job, 13 together; a cancelled job can bill up to 7.0. `garnet:mock` costs 0.

## Steps before a submission

1. Owner approval of the digest.
2. `garnet:mock`, one job: acceptance and the compile estimate. The case stops if the mock drops circuits or estimates more than 12 s.
3. `garnet`, `check-a`, collected, then `check-b`. A cancelled or failed job, a billing above 8 s or a changed calibration set stops the sequence.
4. A new calibration set means `build --live`, a new digest and a new mock run.

## Residual risk

- Coherent errors are outside the model. Phases of 0.1 rad on the couplers scatter B by 0.12 (s124), which can cross the bound of 0.15. A steady ZZ phase of 0.15 rad between two leaves reads "unread", since the waiting leaf turns through it 16 times; the correlators of the waiting leaves then show it.
- Relaxation in the center while it waits keeps its published figure; the center plays in every CZ gate and waits little.
- The loss per gate holds the CZ gate, the quarter turns beside it and the idle time of the pair.
- The vendor returns no compiled form, so the count of the played CZ gates rests on the decay itself.
- A wrong start state of the center and a readout error of the center look alike in every circuit here; "readout" and "start" name the pair.
