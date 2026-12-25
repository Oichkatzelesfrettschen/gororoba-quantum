# Echo pulses and Pauli frames on kernel circuits, crossed, on ibm_kingston

Awaiting approval. Nothing is submitted.

## Question

Do the phase errors that lower the contrast of A_5 kernel circuits on Kingston arise in the gates or in the waits between
them? An earlier six-qubit run read 10.37 without and 11.63 with decoupling at an exact value of 12, and the scatter between
placements left it undecided. An echo pulse undoes a steady phase of a wait and leaves an error of a gate. Random Pauli
frames average the phases of both. One job that crosses the two factors on equal pulses tells them apart.

## Design

`gororoba_quantum/kernel_echo_frames.py`, 244 circuits: 240 of the design below, and two in each half that prepare all wires in 0 and in 1:

| Factor | Settings |
|---|---|
| Operand | s124 (exact 4) and s808 (8), four qubits; e1pie26 (12), six qubits |
| Echo | off: each wait is a plain delay; on: the same wait holds two X pulses |
| Form | fixed: one form, two copies; random: eight Pauli frames |
| Selector circuit | complex and real, each with both signs |

All circuits of one source hold the same gates at the same times; the X pulses take their time from the wait. The dry run
places six disjoint copies of the spider and plays 146 CZ gates in the longest circuit. Every placement holds every cell, so each
comparison is paired. The rule uses no comparison between placements, which is why the placement floor is 0.8 of the best score.

The qubits 7, 30, 34 and 138 are excluded beside 0 to 4 and 16: each ends a coupler whose CZ takes 20 or 27 dt instead of 17, and
the difference would be a wait that no echo setting holds.

## Exposure and price

244 circuits x 4,096 shots, a repetition delay of 20 microseconds, no suppression or twirling by the runner. The estimate is 2.1 s
plus shots times delay and gate time, 31.3 s; the measurement of 2.2 microseconds per shot, if it is billed, adds 2.2 s. The ceiling is 45 s
and the reserve 60 s, so the job needs 105 s free. The account read 108 s free on 2026-12-25. The runner refuses the send below the reserve.

## Decision rule

`scripts/kernel_echo_frames_rule.py`, fixed before the run. Two readings per operand:

- **gain**: which factor alone raises the contrast of the plain cell (echo off, fixed form), by three standard errors and at least 0.02:
  none, echo, frames or both.
- **verdict**: which factor removes at least half of the mean square of the imbalance e = (1 - t) c_C - (1 + t) c_R, t = (x - 8) / 8, over
  the placements, by three standard errors: quiet, echo, frames, either, both together, neither; unread below a contrast of 0.1.

The gain on e1pie26 carries the decision:

| Gain | Reading |
|---|---|
| none | no phase error of the planted size; the earlier low value was scatter or a property of its compile |
| frames | the errors sit in the gates |
| both | errors of the waits are present; errors of the gates may be beside them |
| echo | an error of the waits that frames do not average; no planted cause gives this often |

## Power

Simulated on a density matrix of the six wires, 256 trials with six placements each, `simulation.json`. Share of trials by gain on
e1pie26:

| Planted cause (standard deviation) | none | echo | frames | both |
|---|---:|---:|---:|---:|
| gate loss and relaxation alone | 1.00 | 0 | 0 | 0 |
| waits: offsets of 20 kHz | 0 | 0.06 | 0 | 0.94 |
| waits: ZZ of 40 kHz | 0.01 | 0 | 0.06 | 0.93 |
| gates: phases of 0.04 rad | 0 | 0 | 1.00 | 0 |
| waits of 15 kHz and gates of 0.03 rad | 0.01 | 0.13 | 0.02 | 0.84 |

- The gain does not tell errors of the waits alone from waits and gates together.
- The four-qubit operands are weak controls: s808 reads none or quiet in most trials of every cause, and s124 in about half of them. A quiet s808
  says nothing against an error seen on e1pie26.
- The planted sizes are assumptions. Smaller errors lower these shares.

## Prediction

The calibrated model of the dry run holds loss, relaxation and readout and no phase error. It reads e1pie26 at 11.78 to 11.90 and
its contrast at 0.395 to 0.402 in all four cells, which the rule calls none and quiet. The earlier run suggests otherwise: the prediction
of this case is gain **both** on e1pie26, from the rise of its reading with decoupling. Gain none or frames counts against it.

## Void and stop

- `scripts/kernel_echo_frames_check.py` refuses the plan of the day at fewer than five placements, an excluded qubit, an sx, x or cz on
  a placement with another time than the circuits assume, or an estimate above 45 s.
- The job is void on incomplete custody, a change of calibration within it, or fewer than five placements left. A placement
  with a wire that reads its prepared bit below 0.90 is excluded and named.
- One job, one attempt. A refusal or an uncertain send stops the case, and a new send needs a new approval.

## Seeds and record

The transpiler and simulator seeds are entries 61 and 62 of the ANU draw `draw-2026-12-23T170048Z.json`; the circuits take their routing and
frames from entries 57 and 58. `record.json` is the dry run of 2026-12-25T23:26Z from commit ad1883267, `simulation.json` the power table.

## Commands

Submit, after approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty:

```sh
sh scripts/approved_run.sh --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py' -- \
  --out ../results/live --groups kernel_echo_frames --backends ibm_kingston --shots 4096 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 8 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,7,16,30,34,138 \
  --max-execution-seconds 45 --max-total-execution-seconds 45 --reserve-seconds 60 \
  --model-shots 4096 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#61 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#62
```

Analyze the collected run:

```sh
"$PYTHON" scripts/kernel_echo_frames_rule.py --run results/live/RUN --out results/live/RUN/analysis.json
```

The submit plans afresh on the live calibration. A layout or calibration that differs from the approved plan sends nothing.
