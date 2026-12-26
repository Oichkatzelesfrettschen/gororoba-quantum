# Echo pulses and Pauli frames on a kernel circuit, crossed, on ibm_kingston

Approved and run on 2026-12-26 as one job. [Result](../2026-12-26T055754.280399Z/RESULT.md): both. The text below stands as written before the run.

## Question

Do the phase errors that lower the contrast of an A_5 kernel circuit on Kingston arise in the waits between the gates or in the gates? The
[run of 2026-11-30](../2026-11-30T074018.802086Z/CASE.md) read the six-qubit map e1pie26 at 10.37 without and 11.63 with decoupling where 12 is exact, and the
scatter between placements left the difference undecided. An echo pulse undoes a steady phase of a wait and leaves an error of a gate.
Random Pauli frames average the phases of both. One job that crosses the two factors on circuits of equal gates and equal times tells them apart.

The reading sets the next kernel job on this device:

| Reading | Meaning | Next kernel job |
|---|---|---|
| none | no phase error of a size that the job sees; the earlier low value was scatter or a property of its compile | plain circuits |
| waits | an echo raises the contrast, and the frames with an echo scatter no more than equal circuits | echo, one form |
| gates | an echo adds nothing, and the frames scatter | random frames, no echo |
| both | an echo raises the contrast and leaves phases that scatter the frames: of the gates, or of strong offsets | echo and random frames |

One job holds one calibration and five placements, so the reading speaks for these qubits at that time. The next job repeats the plain cell as its control.

## Design

`gororoba_quantum/kernel_echo_frames.py`, 104 circuits: 96 of the design and 8 that prepare all wires in 0 or in 1.

| Factor | Settings |
|---|---|
| Echo | off: each wait is a plain delay; on: the same wait holds two X pulses |
| Form | fixed: one form in four copies; random: eight Pauli frames |
| Selector circuit | complex and real, each with both signs |

- All circuits of one source hold the same sx and cz gates at the same times. The X pulses take their time from the wait.
- The two X pulses turn in opposite senses, so a wrong angle of theirs cancels. A phase that each pulse adds does not cancel; it acts alike in the forms.
- A wait below 40 dt takes no echo: 42 of the 94 waits, with 12 percent of the waiting time.
- Neighbors play their pulses at different parts of a wait. Their waits overlap in part and never start and end together, so the echo removes 64 percent
  of the ZZ phase of the shared time and leaves 36 percent.
- The dry run places five disjoint copies of the spider. The longest circuit plays 146 CZ gates. Every placement holds every cell, so each comparison is
  paired, and a weak placement costs contrast and adds no bias; the placement floor is therefore 0.4 of the best score.
- The qubits 7, 30, 34 and 138 are excluded beside 0 to 4 and 16: each ends a coupler whose CZ takes 20 or 27 dt instead of 17, and
  the difference would be a wait that no echo setting holds.

## Exposure and price

104 circuits x 4,096 shots at a repetition delay of 20 microseconds, without suppression or twirling by the runner. The estimate is **21.8 s**: 2.1 s
plus, per shot, the delay, the gates and 9.2 microseconds. These two constants meet the charges of the 30 retained static runs on this device that
hold one job, a delay above zero and no twirling by the runner, within 0.52 s. They read 1.2 s too much for the one run without a delay and 1.5 s too
little for three twirled runs. The ceiling of 30 s bounds the execution; the service
[adds up to 1.7 s and rounds up](../../../docs/notes/ibm_quantum/hardware-controls.md#6-billing-and-quota), so at most 32 s are charged. The
reserve is 60 s, so the job needs 90 s free. The account read 108 s free on 2026-12-26 at 01:27Z. The runner refuses a send below that.

## Decision rule

`scripts/kernel_echo_frames_rule.py`, fixed before the run. Two tests give the four readings. A comparison alone has a chance of 0.00135 of a false reading;
the first test makes two of them, so its chance is at most 0.0027.

- **Waits** are at fault if the echo raises the contrast in the fixed form or in the random frames by at least 0.02 and beyond chance. Each circuit with
  an echo is compared with the same circuit without. The chance follows the counting noise, scaled by the scatter that the job itself shows between
  equal circuits, and for the frames also Student's law of their eight differences.
- **Gates** are at fault if the frames with an echo scatter more than the copies of one circuit. A phase error of a gate acts differently in each frame,
  and the copies hold all noise that does not come from the frames. The ratio of the two scatters is held against the F distribution.

The contrast of the frames against that of the fixed form decides nothing: the fixed form is one draw from the frames, so their difference carries the
scatter of a single frame. The analysis also reports the contrast of every copy, which shows a drift within the job, and of every frame: a frame that
reads low on all placements points to an error common to them.

## Power

Simulated on a density matrix of the six wires with loss, dephasing and readout errors, and relaxation where named, 400 trials per cause, `simulation.json`. Share of trials by
reading with five placements, as in the dry run. The last column holds the share of the expected reading with four placements and with 1.54 times the
shot noise, as measured between equal circuits on Garnet.

| Planted cause (standard deviation) | none | waits | gates | both | Expected | Four, noisy |
|---|---:|---:|---:|---:|---|---:|
| none | 0.99 | 0.00 | 0.01 | 0.00 | none | 1.00 |
| waits: offsets of 20 kHz | 0.00 | 0.94 | 0.00 | 0.06 | waits | 0.99 |
| waits: offsets of 10 kHz | 0.01 | 0.99 | 0.00 | 0.00 | waits | 0.98 |
| waits: ZZ of 40 kHz | 0.14 | 0.86 | 0.00 | 0.01 | waits | 0.82 |
| waits: ZZ of 20 kHz | 1.00 | 0.00 | 0.00 | 0.00 | waits | 0.01 |
| gates: phases of 0.04 rad per cz | 0.00 | 0.00 | 1.00 | 0.00 | gates | 0.91 |
| gates: phases of 0.02 rad per cz | 0.89 | 0.00 | 0.11 | 0.00 | gates | 0.02 |
| gates: each sx 0.02 rad too long | 0.40 | 0.00 | 0.60 | 0.00 | gates | 0.14 |
| offsets of 15 kHz and phases of 0.03 rad | 0.00 | 0.12 | 0.00 | 0.88 | both | 0.47 |
| offsets of 10 kHz and phases of 0.02 rad | 0.06 | 0.80 | 0.01 | 0.14 | both | 0.03 |
| x pulses 0.05 rad too long | 1.00 | 0.00 | 0.00 | 0.00 | none | 1.00 |
| x pulses with a phase of 0.03 rad | 1.00 | 0.00 | 0.00 | 0.00 | none | 1.00 |
| x pulses that lose 0.00065 | 1.00 | 0.00 | 0.00 | 0.00 | none | 1.00 |
| relaxation in 80 microseconds | 1.00 | 0.00 | 0.00 | 0.00 | none | 1.00 |
| waits: offsets of 40 kHz | 0.00 | 0.20 | 0.00 | 0.80 | waits | 0.51 |
| gates: phases of 0.04 rad, x pulses with one of 0.03 rad | 0.01 | 0.00 | 0.99 | 0.00 | gates | 0.91 |
| offsets of 20 kHz, x pulses 0.05 rad too long | 0.00 | 0.88 | 0.00 | 0.12 | waits | 0.97 |
| offsets of 20 kHz, x pulses that lose 0.00065 | 0.00 | 0.96 | 0.00 | 0.04 | waits | 0.97 |

Without phase errors the contrast reads 0.42 without and 0.415 with an echo. Offsets of 20 kHz lower the plain fixed cell to 0.21 and leave 0.39 with an echo.

- The job misses ZZ of 20 kHz (0.016 of the contrast) and in most trials gate phases of 0.02 rad (0.04). A small gate error beside offsets reads as
  waits: 0.80 of the trials at 10 kHz with 0.02 rad. The reading "waits" therefore bounds the gate errors and does not exclude them.
- Offsets of 40 kHz alone read as both in 0.80 of the trials. An echo leaves their phase in the short waits and in the gates, and the frames scatter by it.
  The reading "both" therefore does not prove an error of the gates. Its next step holds either way: with an echo the frames read 0.38 there and the fixed form 0.31.
- Relaxation differs between frames and not between copies. At 80 microseconds, below the 111 of the worst qubit of the plan, it raises the scatter of
  the frames by 0.01 of the shot noise and changes no reading.
- An sx of a wrong angle is an error of a gate and reads as one.
- A frame changes the sign of a ZZ phase, so the part that the echo leaves scatters the frames too. ZZ of 40 kHz reads as both in 0.01 of the trials and as
  gates in none. Leakage in a gate may scatter the frames as well; the job does not tell it from a phase error of a gate.
- [Two X gates on Kingston](../2026-12-15T074739.344655Z/ECHO.md) raised the error of a selector by 0.13 percentage points over a matched wait. The
  loss of 0.00065 in the table plants that size. It lowers the contrast with an echo by 0.03 and changes no reading.
- An echo undoes phases that stay steady over a wait. Noise that changes within a wait is not seen, and the simulation holds no leakage.
- The planted sizes are assumptions.

## Prediction

The calibrated model of the dry run holds loss, relaxation and readout and no phase error. It reads e1pie26 at 11.66 to 11.91 and its contrast at
0.407 to 0.423 in the four cells, which the rule reads as none. The earlier run suggests otherwise: the prediction of this case is that the echo raises the
contrast (**waits** or **both**). None or gates counts against it.

## Void and stop

- `scripts/kernel_echo_frames_check.py` refuses a plan whose circuits, device, delay, ceilings or reserve differ from the case, pulses added by the
  runner, fewer than four placements, a shared or excluded qubit, a circuit on other qubits than the placements, circuits of unequal length, a qubit
  whose calibration reads either bit wrong in more than 0.08 of the shots, an sx, x or cz of another time, or an estimate above 30 s.
- The analysis excludes a placement with a wire that reads its prepared bit right in less than 0.90 of the shots, and names it. It refuses a job with
  fewer than four placements left, incomplete custody, more than one job, a change of calibration within it, or a selector circuit with
  one outcome in every shot.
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
