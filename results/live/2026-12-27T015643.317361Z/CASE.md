# What does a Pauli frame redraw? The error of each label on four other placements of ibm_kingston

Awaiting approval. Nothing is submitted.

## Question

A six-qubit circuit reads the kernel dimension of e1pie26, a map of A_5, through one selector qubit. Without noise the selector has a definite sign for each of 32 labels and both signs of the source, 64 signs, and the dimension follows from them. Noise that acts alike on every label shrinks the contrasts and leaves the signs. Some signs turned on earlier jobs by more than their shots allow, so something shifts single labels. Does the shift belong to the label, to the Pauli frame in which the circuit is written, or to the moment?

- If to the frame, k random frames leave 1/k of its variance, and repeating one circuit leaves all of it.
- If to the label, no frame removes it, and the vote over signs can fail at any number of shots.
- If to the moment, more shots of one circuit remove it.

Theory expects the first for coherent errors ([arXiv:1512.01098](https://arxiv.org/abs/1512.01098)), and experiments on other processors agree ([arXiv:1803.01818](https://arxiv.org/abs/1803.01818), [arXiv:2010.00215](https://arxiv.org/abs/2010.00215)). Open is how much of the shift of these circuits on this device is of that kind. That share tells how many frames the vote needs.

## What the first job says

The [job of 2026-12-26](../2026-12-26T055754.280399Z/RESULT.md) ran the identity frame in four copies and eight random frames once each. The split below was written after it was read (`label_shifts.json`), so that job sets the prediction and tests nothing.

- Random frames: 0.971 of the variance beyond the shots belongs to the frame and 0.029 to the label. Time stays inside the share of the frame, since no random frame was repeated.
- Identity frame: the variance in time is zero within its error, from −0.025 to 0.003 in single cells against 0.011 to 0.72 for the shift itself. The identity frame shifts labels more than a random frame does.
- Wrong signs: 12 of 640 in the identity frame, all without an echo; none in the eight frames taken together.

The missing piece is a random frame that is repeated. The calibrated noise model of the dry run, without any coherent error, has a small shift fixed to the label, from readout and relaxation, of variance 0.002 to 0.007. The first job had 0.007 to 0.057 in the cells with an echo.

## Design

`gororoba_quantum/kernel_label_shifts.py`, 78 circuits of 4,096 shots: 2 signs of the complex e1pie26 circuit × 12 frames × 3 copies, and 6 circuits that read all wires in 0 or 1.

- Frame 0 is the identity, frames 1 to 11 are random and new.
- All circuits play the same sx, x and cz at the same times, with an echo in every wait of at least 40 dt.
- Each of three blocks holds every frame once in its own random order.
- The real twin is left out. This job reads signs and no kernel value.

The five centers of the first job are excluded. The dry run places four copies, on the centers 109, 67, 83 and 53. Four of the 24 qubits (107, 109, 118, 69) and one coupler (109 to 118) stood in the first job.

## Rule, fixed before the run

`scripts/kernel_label_shifts_rule.py` divides the contrast of each circuit by the mean of its cell, removes the mean of the circuit, and splits what is left into V_label + V_frame + V_time beyond the shots. The identity frame is left out of the split and reported beside it. Each share is a ratio of variances summed over the four placements, so a placement counts by the size of its shift.

| Reading | Condition |
|---|---|
| too little to divide | mean variance beyond the shots below 0.005 |
| each frame redraws the shift | share of the frame at least 0.6, and of time at most 0.15 |
| frames leave the shift | share of the frame at most 0.4, and the label holds at least as much as time |
| the shift moves in time | share of the frame at most 0.4, and time holds more |
| open | else |

Rates over 1,000 simulated jobs with the sizes of the first job (`simulation.json`), normal shifts and, in brackets, shifts with heavy tails. The floor is the label variance of the noise model, added on each placement.

| True shares (label, frame, time) | redraws | leaves | redraws, with the floor | leaves, with the floor |
|---|---:|---:|---:|---:|
| 0, 1, 0 | 1.00 (0.99) | 0.00 (0.00) | 0.98 (0.97) | 0.00 (0.00) |
| 0.15, 0.85, 0 | 0.99 (0.97) | 0.00 (0.00) | 0.90 (0.85) | 0.00 (0.01) |
| 0.3, 0.7, 0 | 0.94 (0.88) | 0.00 (0.01) | 0.43 (0.48) | 0.01 (0.04) |
| 0.45, 0.55, 0 | 0.22 (0.38) | 0.01 (0.07) | 0.01 (0.08) | 0.18 (0.23) |
| 0.7, 0.3, 0 | 0.00 (0.00) | 0.94 (0.82) | 0.00 (0.00) | 1.00 (0.96) |
| 1, 0, 0 | 0.00 (0.00) | 1.00 (0.99) | 0.00 (0.00) | 1.00 (1.00) |
| 0, 0.7, 0.3 | 0.01 (0.02) | 0.00 (0.00) | 0.02 (0.03) | 0.01 (0.02) |
| 0, 0, 1 | 0.00 (0.00) | 0.00 (0.00) | 0.00 (0.00) | 0.00 (0.01) |

What is missing to one reads open, or for the last row that the shift moves in time (0.99 to 1.00). A true share of 0.55 passes as redrawn in 0.22 (0.38) of the jobs without the floor, so the reading says that a frame redraws most of the shift, and the measured share says how much. Applied to the noise model itself, the rule finds too little to divide.

## Prediction

1. The reading is **each frame redraws the shift**.
2. The share of time is at most 0.15.
3. With the eleven random frames taken together, all 64 signs are right on each placement.

Each one can fail alone and is reported so.

## What the reading decides

The share of the label L and the size of the shift set how many frames a vote needs. If each frame redraws the shift, later kernel jobs on this device spend no shots on copies, and their number of frames follows from the measured variances. If frames leave it, the vote per label is not protected on this device, and the fixed part has to be modeled, readout first.

## Price

**16.9 s** estimated, by the constants that met the charges of 30 earlier jobs; the first job of this kind was estimated at 21.8 s and charged 22 s. The execution ceiling is 30 s. On 2026-12-27 at 01:57Z the account had 123 of its 600 s left in the rolling period.

## Void and stop

- `scripts/kernel_echo_frames_check.py` refuses a plan whose circuits, device, delay, ceilings or reserve differ from the case, fewer than four placements, an excluded qubit, or a gate of another duration.
- The analysis refuses incomplete custody, a second job, a change of calibration within the job, other circuits or shots, and fewer than four placements whose wires all read a prepared bit right in 0.90 of the shots.
- One job, one attempt. A refusal or an uncertain send stops the case.

## Residual risk

- The split does not name the source of the shift. Phases and wrong angles of the gates, a ZZ phase that the echo leaves, and offsets in the short waits all give a shift that a frame redraws.
- A coherent error that every frame leaves alone counts as label, beside readout. The readout is not twirled; on the placement at 83 its share may be large.
- One map, one device, one calibration, eleven frames.
- The simulation draws the shifts of the labels independently.

## Review

`agy` (Gemini 4 Neon) and a free OpenCode reader read an earlier design that repeated the circuits of the first job. They found that it compared the identity frame with random frames and so mixed two effects, left half of its circuits unread, reused seeds, and checked neither custody nor the excluded centers. The present design answers each. Both judged a repeat of the first statistic a poor use of the quota; this design measures the piece that job lacked and costs 5 s less.

## Seeds and record

All seeds are entries of the ANU draw `draw-2026-12-25T163723Z.json`: 900 for the frames and the order, 901 for the simulation, 903 and 904 for the transpiler and the simulator of the plan. `record.json` is the dry run of 2026-12-27T01:56Z.

## Commands

Submit, after approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py' -- \
  --out ../results/live --groups kernel_label_shifts --backends ibm_kingston --shots 4096 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 8 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,7,16,30,34,71,93,105,129,138,143 \
  --max-execution-seconds 30 --max-total-execution-seconds 30 --reserve-seconds 60 \
  --model-shots 4096 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#903 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#904
```

Analyze the collected run:

```sh
"$PYTHON" scripts/kernel_label_shifts_rule.py results/live/RUN --out results/live/RUN/label_shifts.json
```
