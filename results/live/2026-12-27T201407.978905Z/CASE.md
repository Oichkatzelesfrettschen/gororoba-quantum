# Does one virtual Z at each cz of the coupler 53-39 remove the frame shifts, and at which size?

Awaiting approval. Nothing is submitted.

## Question

The [job of 2026-12-27](../2026-12-27T044443.777443Z/RESULT.md) found that a random Pauli frame redraws the sign contrast
of each label. A later [search of its shots](../../../docs/evidence/kingston-frame-angle/README.md) reads half of that
variance on the placement [53, 39, 54, 52, 33, 55] as one phase: rz(-0.14) on qubit 53 at each cz with qubit 39 (-0.20
with a free damping). The reading is exploratory, on shots read before. It predicts that rz(+phi), which takes no time,
removes that part, and that the right phi lowers the variance of the shifts most.

A noise model cannot answer it: the phase is a property of the device that the calibrated model does not hold.

## What the free check found

No other retained kernel job of ibm_kingston plays a cz between qubits 53 and 39. The same search on the job of
2026-12-26 finds no placement of five that carries one angle ([README](../../../docs/evidence/kingston-frame-angle/README.md),
prediction committed first).

## Design

`gororoba_quantum/kernel_phase_correction.py`, 66 circuits of 4,096 shots: 2 signs of the complex e1pie26 circuit x
8 forms x 4 phases, and 2 circuits that read all wires in 0 or 1.

- The forms are the identity frame and seven random Pauli frames, the same ones in every arm.
- The phases are rz(+phi) on wire 0 after each cz between wires 0 and 1, phi = 0, 0.08, 0.16, 0.24 rad. All arms play the
  same sx, x and cz at the same times, with an echo in every wait of at least 40 dt.
- A block holds one form, its eight circuits in random order, and the blocks run in random order, so time cannot
  imitate the correction. All placements run in every circuit and share the time.
- Placements: [53, 39, 54, 52, 33, 55], the subject; the quiet placements centered on 67 and 109 as controls, on which
  the same rz is an error. Frame variance on 2026-12-27 was 0.004 and 0.013 there, 0.079 at 53. All other qubits are
  excluded, and the check refuses a plan that places the circuits elsewhere or turns the wires of the first placement.

## Readings, fixed before the run

`scripts/kernel_phase_correction_rule.py`. V is the variance of the shifts beyond the shots over the random frames. Two
sizes of the phase are read: the least value of a parabola in phi through V of the four arms, and theta of a fit of the
noiseless model (one Z phase with a free damping) to the shifts of every form and arm.

| Reading at 53, in this order | Condition |
|---|---|
| no test | V without correction below 0.03 |
| corrects | the parabola's least value lies at 0.07 to 0.27 rad with V at most 0.7 of V without correction, and theta lies in 0.09 to 0.25 |
| refuted | theta below 0.06 |
| open | else |

**Control:** on both other placements theta stays below 0.06 in size and V of the arm 0.24 exceeds V of the arm 0 by
0.01. A reading at 53 counts only if the control holds.

Reported beside them without a threshold: V of the identity frame by arm and the mean contrast by arm.

## Prediction

1. The reading at 53 is **corrects**.
2. theta lies in 0.09 to 0.25 rad.
3. The control holds.

Each can fail alone and is reported so. A theta below 0.06 refutes the phase. A control with a theta near that of 53
means that the model reads a property of the circuit and not of the coupler.

## What the noise model reads

The same two readings on the noisy laws of the dry run, which hold loss, relaxation and readout and no coherent phase:
theta is -0.01, 0.00 and 0.01 on the three placements (53, 67, 109 in this order), V of the arm 0 is 0.003 at most, V rises
with phi on all of them, and the reading at 53 is **no test**, with the control holding.

## What the reading decides

With **corrects**, later kernel jobs on this coupler carry the rz, at the size read here, and a kernel job can name its
worst coupler from its own shots and cancel it at no time cost. With **refuted** or **no test** no correction is carried,
and the earlier reading stays a property of one calibration. With **open** the arms give no size to use.

## A change of calibration

The backend was recalibrated after the job that found the phase: calibration 2026-12-27T11:50:36-08:00 against
2026-12-26T20:15:12-08:00, and the stated error of cz(39, 53) went from 0.0019 to 0.0046. The job then measures the phase
of the new calibration. A phase that is gone reads **no test** or **refuted** and says that it did not outlast a
calibration, not that the reading of the earlier job was wrong. The analysis refuses a change of calibration within the job.

## Power

`simulation.json`, 1,000 draws for each row. A draw takes the model's shifts, adds a further variance that is new for each
form, sign and label (the same in all arms, or new in each circuit) and samples 128 shots per label.

| At 53 | corrects / refuted | theta, 5 to 95 % |
|---|---|---|
| phase 0.14, rest 0.036 shared by the arms | 1.00 / 0.00 | 0.14 |
| phase 0.14, rest 0.036 new in each circuit | 1.00 / 0.00 | 0.14 |
| phase 0.20 damped by 0.75, rest 0.036 | 1.00 / 0.00 | 0.19 to 0.21 |
| phase 0.10, rest 0.036 | 0.95 / 0.00 | 0.10 |
| no phase, variance 0.079 | 0.00 / 1.00 | 0.00 |

The control holds in all draws of each row. The draws come from the model that the analysis fits, so these rates hold
shot noise and a random rest and no second coherent error; a second angle on the same wires would bias theta and is not
in the figures. The narrow range of theta is that of the model and no error bar for the device.

## Price

**14.8 s** estimated by the constants that met the charges of 30 earlier jobs, under the aim of 15 s; the execution ceiling
is 30 s. The account had 198 of its 600 s left in the rolling period at the dry run.

## Void and stop

- `scripts/kernel_echo_frames_check.py --family kernel_phase_correction` refuses a plan whose family, circuits, device,
  delay, ceilings, reserve or placements differ from the case, a qubit that reads either prepared bit wrong in more than
  0.08 of the shots, or a gate of another duration. A refusal sends nothing and costs nothing.
- The analysis refuses incomplete custody, a second job and other circuits or placements. It leaves out a control whose
  wire reads a prepared bit right in less than 0.90 of the shots or whose arm without correction has a contrast below
  0.15, and voids the job if the first placement or both controls fall.
- Only the 18 qubits of the three placements are admitted, so one of them failing the quality policy at send time
  refuses the plan. The first choice of the second control, the placement centered on 83, fell that way: qubit 103 read
  out wrong in 0.104 of the shots on the present calibration, and the placement on 109 replaced it.
- One job, one attempt. A refusal or an uncertain send stops the case.

## Residual risk

- The model tests one angle. A ZZ phase at the same cz, or a phase that a neighbor adds, reads in part as this one.
- Seven random frames and one circuit of each. A rest of 0.45 of the variance has no name.
- A larger correction lowers the contrast on the controls toward the 0.15 bound; the rule judges them on the arm without
  correction.

## Seeds and record

All seeds are entries of the ANU draw `draw-2026-12-27T195713Z.json`: 0 for the frames and the order, 1 and 2 for the
transpiler and the simulator of the plan, 3 for the power simulation, 4 and 5 for the tests. `record.json` is the dry run
of 2026-12-27T20:14Z, planned at commit 428f82d52; a later change computes the exact laws of the arms together and alters
no circuit. No review round has run on this case.

## Commands

Submit, after approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty and `PYTHON` exported as the
interpreter that holds Qiskit:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py --family kernel_phase_correction' -- \
  --out ../results/live --groups kernel_phase_correction --backends ibm_kingston --shots 4096 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 3 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,34,35,36,37,38,40,41,42,43,44,45,46,47,48,49,50,51,56,58,59,60,61,62,63,64,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,112,113,114,115,116,117,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,138,139,140,141,142,143,144,145,146,147,148,149,150,151,152,153,154,155 \
  --max-execution-seconds 30 --max-total-execution-seconds 30 --reserve-seconds 60 \
  --model-shots 4096 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#1 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#2
```

Analyze the collected run:

```sh
"$PYTHON" scripts/kernel_phase_correction_rule.py results/live/RUN --out results/live/RUN/phase_correction.json
```
