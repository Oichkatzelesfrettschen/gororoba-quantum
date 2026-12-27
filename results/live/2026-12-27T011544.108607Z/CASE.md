# Do Pauli frames redraw the error of each label? A repeat on four other placements of ibm_kingston

Awaiting approval. Nothing is submitted.

## Question

A six-qubit circuit reads the kernel dimension of e1pie26, a map of A_5, through one selector qubit. Without noise the selector has a definite sign for each of 32 labels in both arms, 64 signs, and the dimension follows from the signs alone. Noise that acts alike on every label shrinks the contrasts and leaves the signs. So why did some signs turn on earlier jobs, by more than their shots allow?

The [job of 2026-12-26](../2026-12-26T055754.280399Z/RESULT.md) suggests an answer, found after it was read (`labels.json`):

| Variance of the contrast between labels, beyond the shots | Ratio | A shift that the circuit fixes | A shift that varies in time |
|---|---:|---:|---:|
| four copies of one circuit over one copy | 1.01 | 1 | 0.25 |
| four Pauli frames over one frame | 0.28 | 0.25 if a frame redraws it | 0.25 |
| four copies over four frames (R) | 5.98 | 4 | 1 |

All ten ratios behind R lie above 1. Twelve of 640 signs turned with the fixed form, all without an echo, and none with frames. The shift of a label thus belongs to the circuit and not to the moment, which is what coherent gate errors do. **More shots of one circuit leave it; more frames remove it.** The statistic was chosen on that job, so the job tests nothing. This case repeats it on other placements with the rule fixed.

A noise simulation cannot answer it: the calibrated model holds no coherent gate error. Whether Kingston has one of this kind on other qubits is the question.

## Design

The circuits are those of the [earlier case](../2026-12-26T012736.461313Z/CASE.md), unchanged: e1pie26 in four copies of one form and in eight Pauli frames, with and without echo pulses in the waits, and 8 readout circuits; 104 circuits of 4,096 shots. The centers of the first five placements are excluded. The dry run then places four copies:

| Center | Other qubits | Shared with the first job |
|---|---|---|
| 109 | 107, 108, 110, 111, 118 | 107, 109, 118 and the coupler 109 to 118 |
| 67 | 57, 65, 66, 68, 69 | 69 |
| 83 | 81, 82, 84, 96, 103 | |
| 53 | 33, 39, 52, 54, 55 | |

Excluding all thirty qubits of the first job leaves three weak placements, one fewer than the check admits.

## Rule, fixed before the run

`scripts/kernel_echo_frames_labels.py`. For one placement and echo setting, E is the variance of the 64 contrasts less that of the shots, over the squared mean. R is the geometric mean of E(four copies) / E(four frames) over the eight cells; the frames enter with the mean over the 70 choices of four out of eight, so both sides hold equal shots.

| Reading | Condition |
|---|---|
| frames average the shifts | R at least 2.5, and at most one of the eight ratios at or below 1 |
| frames do not average the shifts | R at most 1.6 |
| open | else |

Rates over 500 simulated jobs, by the share of the shift that a frame redraws (`simulation.json`):

| Redrawn share | average | open | do not average | R, 5 to 95 percent |
|---:|---:|---:|---:|---|
| 1 | 0.988 | 0.012 | 0 | 2.8 to 5.3 |
| 0.75 | 0.268 | 0.714 | 0.018 | 1.7 to 2.9 |
| 0.5 | 0 | 0.454 | 0.546 | 1.3 to 2.0 |
| 0.25 | 0 | 0.014 | 0.986 | 1.0 to 1.5 |
| 0 | 0 | 0 | 1 | 0.8 to 1.2 |

## Prediction

1. The reading is **frames average the shifts**.
2. Four copies over one lie between 0.85 and 1.15, and four frames over one between 0.2 and 0.45.
3. With all eight frames every one of the 64 signs is right on each placement and echo setting, so the vote reads 12 in all eight cells.

Each one can fail alone and is reported so. The count of turned signs in the fixed form is reported without a prediction: the first job had them on two of ten cells, too few to predict for eight.

## What the reading decides

If frames average the shifts, later kernel jobs on this device spend their shots on frames and none on copies, and the vote per label is used with frames alone. If they do not, the vote has no protection against turned signs on this device, and the coherent error has to be modeled before another kernel job is priced.

## Price

**21.8 s** estimated by the constants that met the charges of 30 earlier jobs; the first job of these circuits was estimated at 21.8 s and charged 22 s. The execution ceiling is 30 s. On 2026-12-27 at 01:05Z the account had 123 of its 600 s left in the rolling period.

## Void and stop

- `scripts/kernel_echo_frames_check.py` refuses a plan whose circuits, device, delay, ceilings or reserve differ from the case, fewer than four placements, an excluded qubit, or a gate of another duration.
- A placement with a wire that reads its prepared bit right in less than 0.90 of the shots voids the job, since fewer than four then remain. Incomplete custody or a change of calibration within the job voids it too.
- One job, one attempt. A refusal or an uncertain send stops the case.

## Residual risk

- The frames are those of the first job. A repeat with the same frames on other qubits tests the placements and not the draw of the frames.
- One map, one device, one calibration. Four of the 24 qubits stood in the first job.
- A coherent error that commutes with every frame stays in all of them and is invisible in R.
- The simulation draws the shifts as normal numbers of the size that single frames had in the first job.

## Seeds and record

The circuits take their routing and frames from entries 57 and 58 of the ANU draw `draw-2026-12-23T170048Z.json`, as before, and the plan its transpiler and simulator seeds from 61 and 62. The simulated rates use entry 3 of `draw-2026-12-25T163723Z.json`. `record.json` is the dry run of 2026-12-27T01:15Z.

## Commands

Submit, after approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty:

```sh
sh scripts/approved_run.sh --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py' -- \
  --out ../results/live --groups kernel_echo_frames --backends ibm_kingston --shots 4096 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 8 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,7,16,30,34,71,93,105,129,138,143 \
  --max-execution-seconds 30 --max-total-execution-seconds 30 --reserve-seconds 60 \
  --model-shots 4096 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#61 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#62
```

Analyze the collected run:

```sh
"$PYTHON" scripts/kernel_echo_frames_labels.py results/live/RUN --out results/live/RUN/labels.json
```
