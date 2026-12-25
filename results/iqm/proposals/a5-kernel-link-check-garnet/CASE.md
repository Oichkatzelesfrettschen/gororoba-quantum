# IQM Garnet: the couplers of the first star beside the A_5 kernel circuits

Status: built and simulated. No job is sent. The mock run and the two paid jobs each wait for the owner's approval.

- Case directory: [a5-kernel-link-check-garnet](../../cases/a5-kernel-link-check-garnet/cases.json), built by `scripts/iqm_link_check.py`.
- `cases.json` sha256 `fe941133466166d4902f727f0d1a33b354027315a7b382d1d58e5ea6cdbb0215`; `prediction.json` sha256 `bacf6371d5391bace761090981034d1e05b7853a750080801ddccb4a81617747`.
- Calibration set `7e0a2ceb-14e5-4a6f-aa82-072e9751a054`, read live on 2026-12-25 (UTC): the set of the runs that lost contrast. It is replaced at the daily pause that starts at 2026-12-26T01:15Z.
- Backend `iqm:garnet`, 0.50 credits per second. Balance 21.00 credits, expiring 2027-01-01T00:00Z, read 2026-12-25T15:31Z.

## Question

The kernel circuits of the first star kept 0.35 (s124) and 0.59 (s808) of their contrast on 2026-12-25, where the published calibration predicts 0.63 and 0.85
([contrast.json](../a5-kernel-frames-garnet/contrast.json)). Which measured error accounts for that, and do the differences between Pauli frames, found after the fact in that run, repeat?

Two explanations fit the two numbers. The log loss beyond the calibration is 0.60 for s124, which plays 29 CZ gates, and 0.38 for s808, which plays 9.

- Couplers that lose more than their published figures.
- A loss of about 0.28 that does not depend on the number of gates, with about 0.01 more per CZ gate. The herald also kept fewer shots than in November (0.78 against 0.89), and the second star read low on 2026-12-24.

## Jobs

Two jobs, `check-a` and `check-b`, each 100 circuits x 4,800 shots on QB13, QB3, QB8 (center) and QB9, in one shuffled order. Heralding and one active reset cycle, as before.

| Part | Circuits a job | Content |
|---|---:|---|
| Kernel | 56 | two copies of the eight compiled circuits; frames `f00` to `f04` of the earlier job `first-a`, byte for byte, the same in both jobs |
| Links | 36 | per coupler 6 and 14 CZ gates, from inputs on the equator and in the Z basis, three random Pauli frames each |
| Depth 0 | 4 | the same inputs without a CZ gate, two frames each |
| Readout | 4 | all qubits in 0 and all in 1, twice |

The seeds of the two jobs are indices 0 and 1 of `docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json`. The builder refuses a link circuit whose noiseless outcome is not one bit string.

## Analysis, fixed before the run

1. The loss per gate of a coupler is the log ratio of its mean signed correlator at 6 and 14 gates, over 8. Preparation and readout errors cancel in it.
2. One loss per coupler is fitted to the link circuits, and the readout errors come from the readout circuits. The noise model with those numbers and no other change predicts the contrast of the kernel frames. No kernel circuit enters a fit.
3. The log loss of the frames against the published figures is A, and against the measured links and readout is B, per operand.

| Condition, in this order | Outcome | Meaning |
|---|---|---|
| B below -0.15 on an operand | links overpredict | the link circuits lose more than the kernel circuits do, so the model does not carry over |
| A below 0.15 on both | recovered | the contrast is back; the run does not say what took it |
| B below 0.15 on both | links explain | the loss per gate cycle on these couplers, with the readout, accounts for the lost contrast |
| else | links do not explain | another loss acts; the depth-0 rows and the size of B on both operands describe it |

The bound 0.15 is twice the largest log loss of the November runs (0.08).

4. Frames: the mean square between the five frames of a circuit over the mean square of what does not repeat between the two jobs, both operands together, 32 and 32 degrees of freedom, level 0.005. No assumed noise level enters.
5. Reported without a verdict: the offset of the compiled circuits from 4 and 8, the readout errors, the loss at depth 0, and the contrast of the compiled circuits. The frame mean of this run rests on five frames, so it gets no displacement verdict.

## Prediction

- On calibration set `7e0a2ceb`: **links do not explain**, with B between 0.15 and 0.45 on both operands, and a loss per gate at most 0.02 on every coupler (published 0.008 to 0.010 in the same measure). Counting against it: "links explain", or a coupler above 0.03.
- On a later set: the contrast is predicted to stay low (A at least 0.15 on an operand). "Recovered" there means that the loss belonged to the earlier calibration, and it leaves the couplers of that day unread.
- Frames: the difference repeats at level 0.005. A level above it counts against the finding of 2026-12-25.

## Simulated rates

`scripts/iqm_link_check.py simulate`, 16 devices a row, exploratory. "Repeats" counts the frame test.

| Planted | Outcome | Repeats | Mean B, s124 and s808 |
|---|---|---:|---|
| published figures | recovered 16 | 1 | 0.00, 0.00 |
| couplers of the day before | links explain 16 | 0 | -0.02, 0.00 |
| all couplers at 3 times the loss | links explain 16 | 0 | 0.00, 0.00 |
| fixed loss of 0.35 | links do not explain 16 | 1 | 0.35, 0.35 |
| fixed loss of 0.27, couplers at 2 times | links do not explain 16 | 0 | 0.26, 0.27 |
| coherent coupler phases of 0.1 rad | recovered 13, explain 2, do not explain 1 | 16 | 0.04, 0.04 |

The error of a loss per gate is 0.0013 to 0.0024.

## Why a simulation cannot answer it

The simulation returns the loss that is planted in it. Which loss the chip has is the question.

## Cost

- Two jobs of 100 circuits x 4,800 shots of the same size billed 6 s each on 2026-12-25. Expected: **6 to 8 credits together**. The runtime model gives 7.73 s a job.
- Ceiling 6.5 credits a job, 13 together; a cancelled job can bill up to 7.0. `garnet:mock` costs 0.

## Steps before a submission

1. Owner approval of the digest.
2. `garnet:mock`, one job: acceptance, and whether the compile estimate keeps the CZ trains. The case stops if the mock drops circuits or estimates more than 12 s.
3. `garnet`, `check-a`, collected, then `check-b`. A cancelled or failed job, a billing above 8 s or a changed calibration set stops the sequence.
4. A new calibration set means `build --live`, a new digest and a new mock run.

## Residual risk

- A loss per gate holds everything that grows with the train: the CZ gate, the quarter turns beside it and the idle time of the pair. "Links explain" names that cycle and not the CZ gate alone.
- The link circuits repeat one coupler, and the kernel circuits alternate couplers. An error that needs two active couplers reads "links do not explain".
- Coherent errors of the kernel circuits spread the contrast of single circuits by about 0.2 in log loss (s124) at phases of 0.1 rad, which can cross the bound of 0.15.
- The vendor returns no compiled form, so the count of the played CZ gates rests on the decay itself: a cancelled train would show no loss per gate.
