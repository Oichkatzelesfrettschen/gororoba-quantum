# Echo pulses and Pauli frames on a kernel circuit, crossed, on ibm_kingston

Awaiting approval. Nothing is submitted.

## Question

Do the phase errors that lower the contrast of an A_5 kernel circuit on Kingston arise in the waits between the gates or in the gates? The
[run of 2026-11-30](../2026-11-30T074018.802086Z/CASE.md) read the six-qubit map e1pie26 at 10.37 without and 11.63 with decoupling where 12 is exact, and the
scatter between placements left the difference undecided. An echo pulse undoes a steady phase of a wait and leaves an error of a gate.
Random Pauli frames average the phases of both. One job that crosses the two factors on circuits of equal gates and equal times tells them apart.

The answer sets how later kernel circuits are built:

| Gain | Reading | Next kernel job |
|---|---|---|
| none | no phase error of a size that the job sees; the earlier low value was scatter or a property of its compile | plain circuits |
| frames | the errors sit in the gates | random frames, no echo |
| echo or both | errors of the waits are present; errors of the gates may be beside them | echo and random frames |

## Design

`gororoba_quantum/kernel_echo_frames.py`, 104 circuits: 96 of the design and 8 that prepare all wires in 0 or in 1.

| Factor | Settings |
|---|---|
| Echo | off: each wait is a plain delay; on: the same wait holds two X pulses |
| Form | fixed: one form in four copies; random: eight Pauli frames |
| Selector circuit | complex and real, each with both signs |

- All circuits of one source hold the same sx and cz gates at the same times. The X pulses take their time from the wait.
- The two X pulses turn in opposite senses, so a wrong angle cancels. Neighbors play them at different parts of a wait, so a ZZ phase of a shared
  wait cancels as well, up to the length of the pulses.
- The dry run places five disjoint copies of the spider. The longest circuit plays 146 CZ gates. Every placement holds every cell, so each comparison is
  paired, and a weak placement costs contrast and adds no bias; the placement floor is therefore 0.4 of the best score.
- The qubits 7, 30, 34 and 138 are excluded beside 0 to 4 and 16: each ends a coupler whose CZ takes 20 or 27 dt instead of 17, and
  the difference would be a wait that no echo setting holds.

## Exposure and price

104 circuits x 4,096 shots at a repetition delay of 20 microseconds, without suppression or twirling by the runner. The estimate is **21.8 s**: 2.1 s
plus, per shot, the delay, the gates and 9.2 microseconds. These two constants meet the charges of 30 retained static jobs on this device
within 0.52 s; without the 9.2 microseconds the estimate would read 17.9 s. The ceiling is 30 s and the reserve 60 s, so the job needs 90 s free. The account read 108 s free
on 2026-12-26 at 01:27Z. The runner refuses a send below that.

## Decision rule

`scripts/kernel_echo_frames_rule.py`, fixed before the run.

- **Gain** decides. The echo gains if it raises the contrast in the fixed or in the random form; the frames gain if they raise it without an echo. A gain
  counts from three standard errors and 0.02. The error is the counting noise, times 1.54 in variance as measured between equal circuits on Garnet, or the scatter between the eight frames
  where that is larger.
- **Verdict** is a second reading: which factor removes at least half of the mean square of the imbalance e = (1 - t) c_C - (1 + t) c_R, t = 1/2, over
  the placements, by three standard errors.

## Power

Simulated on a density matrix of the six wires, 256 trials per cause, `simulation.json`. Share of trials by gain with five placements, as in the dry
run; the last column holds the share of the expected reading with four.

| Planted cause (standard deviation) | none | echo | frames | both | Expected | With four |
|---|---:|---:|---:|---:|---|---:|
| gate and relaxation errors alone | 1.00 | 0.00 | 0.00 | 0.00 | none | 1.00 |
| waits: offsets of 20 kHz | 0.00 | 0.16 | 0.00 | 0.84 | echo or both | 1.00 |
| waits: ZZ of 40 kHz | 0.10 | 0.01 | 0.13 | 0.76 | echo or both | 0.73 |
| gates: phases of 0.04 rad | 0.06 | 0.00 | 0.94 | 0.00 | frames | 0.92 |
| waits and gates | 0.00 | 0.11 | 0.00 | 0.89 | echo or both | 1.00 |
| waits of 20 kHz, x pulses 0.05 rad too long | 0.00 | 0.03 | 0.00 | 0.97 | echo or both | 1.00 |
| x pulses 0.05 rad too long | 1.00 | 0.00 | 0.00 | 0.00 | none | 1.00 |
| waits: offsets of 10 kHz | 0.12 | 0.50 | 0.00 | 0.38 | echo or both | 0.84 |
| waits: ZZ of 20 kHz | 0.95 | 0.01 | 0.02 | 0.02 | echo or both | 0.04 |
| gates: phases of 0.02 rad | 0.52 | 0.00 | 0.48 | 0.00 | frames | 0.51 |

With gate and relaxation errors alone the contrast reads 0.42 in every cell. Offsets of 20 kHz lower the plain cell to 0.19 and leave 0.38 with an echo; the causes that
the rule misses in half of the trials or more cost 0.04 of the contrast or less. ZZ of 40 kHz reads frames in 0.13 of the trials, a wrong reading.

- A gain of both does not tell errors of the waits alone from waits and gates together.
- An echo undoes phases that stay steady over a wait. Noise that changes within a wait is not seen, and leakage gives no gain.
- The planted sizes are assumptions.

## Prediction

The calibrated model of the dry run holds loss, relaxation and readout and no phase error. It reads e1pie26 at 11.66 to 11.91 and its contrast at
0.407 to 0.423 in the four cells, which the rule calls none and quiet. The earlier run suggests otherwise: the prediction of this case is an echo
gain (**both** or echo). None or frames counts against it.

## Void and stop

- `scripts/kernel_echo_frames_check.py` refuses a plan with other circuits, another device or delay, pulses added by the runner, fewer than four
  placements, a shared or excluded qubit, an sx, x or cz of another time than the circuits assume, or an estimate above 30 s.
- A placement with a wire that reads its prepared bit below 0.90 is excluded and named. The job is void with fewer than four placements left, on
  incomplete custody, or on a change of calibration within it.
- One job, one attempt. A refusal or an uncertain send stops the case, and a new send needs a new approval.

## Seeds and record

The transpiler and simulator seeds are entries 61 and 62 of the ANU draw `draw-2026-12-23T170048Z.json`; the circuits take their routing and
frames from entries 57 and 58. `record.json` is the dry run of 2026-12-26T01:27Z from commit bec6b81df, `simulation.json` the power table.

## Commands

Submit, after approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty:

```sh
sh scripts/approved_run.sh --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py' -- \
  --out ../results/live --groups kernel_echo_frames --backends ibm_kingston --shots 4096 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 8 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,7,16,30,34,138 \
  --max-execution-seconds 30 --max-total-execution-seconds 30 --reserve-seconds 60 \
  --model-shots 4096 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#61 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#62
```

Analyze the collected run:

```sh
"$PYTHON" scripts/kernel_echo_frames_rule.py --run results/live/RUN --out results/live/RUN/analysis.json
```

The submit plans afresh on the live calibration. A layout or calibration that differs from the approved plan sends nothing.
