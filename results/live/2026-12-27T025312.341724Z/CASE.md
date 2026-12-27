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

The missing piece is a random frame that is repeated. The calibrated noise model of the dry run, without any coherent error, has a small shift fixed to the label, from readout and relaxation, of variance 0.002 to 0.008. In the first job the part fixed to the label was at most 0.005 in the cells with an echo, and the whole shift 0.006 to 0.057.

## Design

`gororoba_quantum/kernel_label_shifts.py`, 78 circuits of 4,096 shots: 2 signs of the complex e1pie26 circuit × 12 frames × 3 copies, and 6 circuits that read all wires in 0 or 1.

- Frame 0 is the identity, frames 1 to 11 are random and new.
- All circuits play the same sx, x and cz at the same times, with an echo in every wait of at least 40 dt.
- Each of three blocks holds every frame once in its own random order.
- The real twin is left out. This job reads signs and no kernel value.

The five centers of the first job are excluded. The dry run places four copies, on the centers 109, 67, 83 and 53. Four of the 24 qubits (107, 109, 118, 69) and one coupler (109 to 118) stood in the first job.

## Rule, fixed before the run

`scripts/kernel_label_shifts_rule.py` divides the contrast of each circuit by the mean of its cell and removes the mean of the circuit. A crossed analysis of variance then splits what is left beyond the shots into V_label, V_frame and V_time; the last joins what moves between the three blocks and what differs between single circuits. The identity frame is left out of the split and reported beside it. Each part is the mean over the placements, a negative one counts as 0, and the shares are the parts over their sum.

| Reading | Condition, in this order |
|---|---|
| too little to divide | sum of the parts below 0.005 |
| each frame redraws the shift | share of the frame at least 0.6, and of time at most 0.15 |
| the shift moves in time | share of the frame at most 0.4, and time holds more than the label |
| frames leave the shift | share of the frame at most 0.4 and of time at most 0.15, and V_label at least 0.008, twice that of the noise model |
| open | else |

Rates of the readings **redraws / leaves / moves in time** over 1,000 simulated jobs on the contrasts of the dry run (`simulation.json`); what is missing to one reads open. The sizes of the shift are those of the first job. The floor is the label variance of the noise model, added on each placement. "Small" sets every shift to 0.007, and "weak" lowers the contrast of the weakest placement to 0.18, both with the floor.

| True shares (label, frame, time) | no floor | floor | small | weak |
|---|---|---|---|---|
| 0, 1, 0 | 0.98 / 0.00 / 0.00 | 0.98 / 0.00 / 0.00 | 0.59 / 0.00 / 0.00 | 0.86 / 0.00 / 0.00 |
| 0.15, 0.85, 0 | 0.98 / 0.00 / 0.00 | 0.87 / 0.00 / 0.00 | 0.12 / 0.00 / 0.00 | 0.63 / 0.01 / 0.00 |
| 0.3, 0.7, 0 | 0.94 / 0.00 / 0.00 | 0.38 / 0.00 / 0.00 | 0.00 / 0.01 / 0.00 | 0.12 / 0.10 / 0.00 |
| 0.45, 0.55, 0 | 0.12 / 0.00 / 0.00 | 0.00 / 0.14 / 0.00 | 0.00 / 0.16 / 0.00 | 0.00 / 0.38 / 0.00 |
| 0.7, 0.3, 0 | 0.00 / 0.88 / 0.00 | 0.00 / 0.99 / 0.00 | 0.00 / 0.75 / 0.00 | 0.00 / 0.97 / 0.00 |
| 1, 0, 0 | 0.00 / 0.95 / 0.00 | 0.00 / 0.99 / 0.00 | 0.00 / 0.94 / 0.00 | 0.00 / 0.97 / 0.00 |
| 0, 0.7, 0.3 | 0.01 / 0.00 / 0.00 | 0.03 / 0.00 / 0.01 | 0.04 / 0.00 / 0.07 | 0.08 / 0.00 / 0.03 |
| 0, 0, 1 between circuits | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 0.97 | 0.00 / 0.00 / 0.97 |
| 0, 0, 1 between blocks | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 0.96 | 0.00 / 0.00 / 0.96 |

Shifts with heavy tails, shifts that follow one pattern over the labels, and three placements in place of four are in `simulation.json`. The pattern costs most: a true share of the frame of 0.55 then passes as redrawn in 0.17 of the jobs, and one of 0.3 in 0.01. A single step after the first block puts equal variance into label and time and reads open in 0.97.

A share of the frame of 1 therefore reads as redrawn in 0.94 to 0.98 of the jobs of the sizes seen before, in 0.59 if all shifts are small, in 0.86 with a weak placement, and as left by the frames in 0.00. Shares between 0.4 and 0.7 mostly read open, and the measured share is the result there. Applied to the noise model itself, the rule finds too little to divide.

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

- `scripts/kernel_echo_frames_check.py --family kernel_label_shifts` refuses a plan whose family, circuits, device, delay, ceilings or reserve differ from the case, fewer than four placements, an excluded qubit, a gate of another duration, or a qubit that reads either prepared bit wrong in more than 0.08 of the shots. Qubit 65 stands at 0.073, and the runner looks at the mean of both bits, so a small drift can make the check refuse the plan. A refusal sends nothing and costs nothing.
- The analysis refuses incomplete custody, a second job, a change of calibration within the job, and other circuits or shots.
- It leaves out and names a placement with a wire that reads a prepared bit right in less than 0.90 of the shots, or with a mean contrast below 0.15. Fewer than three placements left void the job.
- One job, one attempt. A refusal or an uncertain send stops the case.

## Residual risk

- The split does not name the source of the shift. Phases and wrong angles of the gates, a ZZ phase that the echo leaves, and offsets in the short waits all give a shift that a frame redraws.
- A coherent error that every frame leaves alone counts as label, beside readout and relaxation. The readout is not twirled, and it treats the four labels of one selector value unlike the other 28. The bound of 0.008 on V_label is twice what the noise model gives; a readout that treats the labels more unequally than the calibration says would pass it.
- One map, one device, one calibration, eleven frames.

## Review

Two rounds, `agy` (Gemini 4 Neon) in both and a free OpenCode reader in the first. The first design repeated the circuits of the first job; it compared the identity frame with random frames and so mixed two effects, left half of its circuits unread, reused seeds, and checked neither custody nor the excluded centers. The second round found that the rule let a drift between blocks read as a label part, let a negative variance raise the other shares, took a collapsed placement at full weight, lacked rates for small shifts, and could read a step between blocks as a label part; and that the check let the plan choose its own family. All are changed above. Two free OpenCode readers read the rewritten rule. One derived the mean squares, confirmed the split by its own simulation and checked the price and the submit command; it asked for one corrected comparison in this text, which is made. The other named no finding.

Both readers judged a repeat of the first statistic a poor use of the quota. This design measures the piece that job lacked and costs 5 s less.

## Seeds and record

All seeds are entries of the ANU draw `draw-2026-12-25T163723Z.json`: 900 for the frames and the order, 901 for the simulation, 903 and 904 for the transpiler and the simulator of the plan. `record.json` is the dry run of 2026-12-27T02:53Z.

## Commands

Submit, after approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty and `PYTHON` exported as the interpreter that holds Qiskit:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py --family kernel_label_shifts' -- \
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
