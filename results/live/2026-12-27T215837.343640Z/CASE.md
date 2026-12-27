# Does one virtual Z at each cz of the coupler 53-39 remove the frame shifts, and at which size?

Sent on 2026-12-27 on the owner's approval ("Send it (Recommended)"). [Result](../2026-12-27T224405.674268Z/RESULT.md): corrects, the control holds, the phase is found.

## Question

The [job of 2026-12-27](../2026-12-27T044443.777443Z/RESULT.md) found that a random Pauli frame redraws the sign contrast
of each label. A later [search of its shots](../../../docs/evidence/kingston-frame-angle/README.md) reads half of that
variance on the placement [53, 39, 54, 52, 33, 55] as one phase: rz(-0.14) on qubit 53 at each cz with qubit 39 (-0.20
with a free damping). The reading is exploratory, on shots read before. It predicts that rz(+phi), which takes no time,
removes that part, and that the right phi lowers the variance of the shifts most.

A noise model cannot answer it: the phase is a property of the device that the calibrated model does not hold.

The same job asks a second question that needs no kernel: **what is the angle of this cz today?** Repeating the gate reads it
to about 0.001 rad, with its sign, so that a failed correction can be told from a phase that is gone.

## What the free check found

No other retained kernel job of ibm_kingston plays a cz between qubits 53 and 39. The same search on the job of
2026-12-26 finds no placement of five that carries one angle ([README](../../../docs/evidence/kingston-frame-angle/README.md),
prediction committed first).

Three jobs of October repeat this cz (`coherence_probes`, 4, 16 and 64 times), but with qubit 39 in the superposition and qubit
53 in 0 or 1. A Z phase on qubit 53 cannot show there.

## Design

`gororoba_quantum/kernel_phase_correction.py`, 78 circuits of 4,096 shots: 2 signs of the complex e1pie26 circuit x
8 forms x 4 phases, 12 short circuits that read the phase itself, and 2 circuits that read all wires in 0 or 1.

- **Direct reading of the phase:** wire 0 in a superposition, wire 1 in 0 or 1, the cz 0, 4 or 16 times in a row, wire 0 read
  along x or y. An even number of ideal cz is the identity, so the angle of the mean, divided by the number of gates, is the
  phase of one. The mean over wire 1 in 0 and 1 is the Z phase of wire 0, half the difference the ZZ phase. They run on all three
  placements, right after the first readout circuit, in random order.
- The forms are the identity frame and seven random Pauli frames, the same ones in every arm.
- The phases are rz(+phi) on wire 0 after each cz between wires 0 and 1, phi = 0, 0.08, 0.16, 0.24 rad. All arms play the
  same sx, x and cz at the same times, with an echo in every wait of at least 40 dt.
- A block holds one form, its eight circuits in random order, and the blocks run in random order, so time cannot
  imitate the correction. All placements run in every circuit and share the time.
- Placements: [53, 39, 54, 52, 33, 55], the subject; the quiet placements centered on 67 and 109 as controls, on which
  the same rz is an error. Frame variance on 2026-12-27 was 0.004 and 0.013 there, 0.079 at 53 (at 67 with qubit 68 on wire 1, now 66). All other qubits are
  excluded, and the check refuses a plan that places the circuits elsewhere or turns the wires of the first placement.

## Readings, fixed before the run

`scripts/kernel_phase_correction_rule.py`. V is the variance of the shifts beyond the shots over the random frames. **The
verdict rests on V alone.** Fall is the lesser V of the arms 0.08 and 0.16 over V without correction.

| Reading at 53, in this order | Condition |
|---|---|
| no test | V without correction below 0.03 |
| corrects | fall at most 0.7, and V at 0.24 rad at most half of the lesser V at 0.24 rad of the two controls |
| refuted | V at 0.16 rad no lower than without correction |
| open | else |

The second condition of "corrects" guards against noise that differs from arm to arm: without a phase the arm of 0.24 rad has
the large V of the controls (about 1.3), with a phase of 0.14 it has 0.05.

**Control:** on both other placements V at 0.16 rad is above V without correction. If not, the verdict is "control failed",
whatever the reading at 53.

Reported beside them and deciding nothing: the least value of a parabola in phi through V, theta of a fit of the
noiseless model (one Z phase of -theta with a free damping, so theta has the sign opposite to the direct reading), V of the identity frame by arm and the mean contrast by arm. The
parabola gives the size to use. Theta does not serve for that if a second coherent error is there.

## Prediction

1. The reading at 53 is **corrects**.
2. The least value of the parabola lies at 0.07 to 0.27 rad.
3. The control holds.
4. The direct reading at 53 lies between -0.27 and -0.07 rad per cz.

Each can fail alone and is reported so. A control that fails means that the correction lowers V for a reason that is not
the coupler. A least value outside that range, or none, beside "corrects" means that a further error moves the size, and the
arm with the lesser V is the size to use, not the parabola.

## Verdict and direct reading together

The direct reading at 53, in rad per cz, has one of four states: **found** at -0.07 or less, **other sign** at 0.07 or more,
**absent** between them, **not read** if the mean along x and y is shorter than 0.1.

| Verdict | Found | Absent | Other sign |
|---|---|---|---|
| corrects | the phase of the cz makes the shifts, and the rz removes them | the phase needs the neighbors at work, or the rz lowers V for another reason; no claim on the gate alone | contradiction, no claim |
| refuted or no test | the phase is there and does not make the shifts | the phase of qubit 53 did not outlast the calibration, and the earlier reading stays open; a phase on qubit 39 is not excluded, since the direct circuits do not see it | the calibration turned the phase, and the correction has the wrong sign |
| open | the direct reading is the size to use | a small phase or another error; no claim | as refuted |

With **control failed** nothing is claimed on the kernel, and the direct reading stands alone. With **not read** the verdict stands
alone, with the limits that V has.

The gates of the direct circuits stand in a row with idle neighbors, those of the kernel beside other gates. A phase that needs
the neighbors would show in V alone, and the job cannot tell it from another cause of the fall. An offset of 10 kHz in the frequency of qubit 53 adds 0.004 rad per cz. The direct
circuits run in the first two seconds of the job, so a drift during it is not read. The angle is unique up to 0.78 rad per cz.

## What the noise model reads

The same two readings on the noisy laws of the dry run, which hold loss, relaxation and readout and no coherent phase:
theta is -0.01, 0.00 and -0.02 on the three placements (53, 67, 109 in this order), V of the arm 0 is 0.006 at most, V
rises with phi on all of them, and the reading at 53 is **no test**, with the control holding. The direct reading is
0.001 ± 0.001 rad at 53 and 0.0002 ± 0.001 rad on the controls.

## What the reading decides

With **corrects**, one gate's phase causes part of the shifts on this coupler in this calibration, and a virtual gate at
no time cost takes it off. Whether the size outlasts a calibration, and whether other couplers have such a phase, stays
open: on 2026-12-26 none of five placements had one. With **refuted**, a Z phase of the sign and size found
on 2026-12-27 is not the cause now. A phase of the other sign, one of 0.05 rad or less, a ZZ phase or one on qubit 39 also
reads refuted; theta, fitted from -0.20 to 0.34, tells the other sign apart. With **open** the arms
give no size to use.

## A change of calibration

The backend was recalibrated after the job that found the phase: calibration 2026-12-27T13:34:04-08:00 against
2026-12-26T20:15:12-08:00, and the stated error of cz(39, 53) went from 0.0019 to 0.0046. The job then measures the phase
of the new calibration. A phase that is gone reads **no test** or **refuted** and says that it did not outlast a
calibration, not that the reading of the earlier job was wrong. The analysis refuses a change of calibration within the job.

## Power

`simulation.json`, 1,000 draws for each row. A draw takes the model's shifts, with a second coherent error where named,
adds a further variance of 0.036 that is new for each form, sign and label, and samples 128 shots per label.

| At 53 | corrects | refuted | open | no test |
|---|---:|---:|---:|---:|
| phase 0.14 | 1.00 | 0 | 0 | 0 |
| phase 0.20 damped by 0.75 | 1.00 | 0 | 0 | 0 |
| phase 0.20 or 0.30 | 1.00 | 0 | 0 | 0 |
| phase 0.10 | 0.58 | 0.05 | 0.37 | 0 |
| phase 0.05 | 0.04 | 0.77 | 0 | 0.19 |
| phase -0.14, the other sign | 0 | 1.00 | 0 | 0 |
| phase 0.14, variance 0.03 and 0.10 in turn by arm | 1.00 | 0 | 0 | 0 |
| no phase, variance 0.10 and 0.03 in turn by arm | 0 | 1.00 | 0 | 0 |
| phase 0.14 with a second error: Z of 0.10 at the cz with 54 or 52, Z of 0.10 on qubit 39, ZZ of 0.10, or sx too long by 0.05 | 1.00 each | 0 | 0 | 0 |
| the same second errors alone | 0 | 0.88 to 1.00 | 0 | up to 0.13 |
| no phase, variance 0.079 | 0 | 1.00 | 0 | 0 |

The control holds in all draws. **V does not reliably see a phase of 0.10 rad or less; the direct reading does.** A phase shared by both qubits, 0.07 on
each, reads refuted in 0.78 to 0.80 of the draws, and one of 0.10 on each corrects in 0.86. The second errors come one at a time
and of one size.

## Price

**16.4 s** estimated by the constants that met the charges of 30 earlier jobs, 1.5 s of it for the direct reading; the
execution ceiling is 30 s. The account had 198 of its 600 s left in the rolling period at the dry run.

## Void and stop

- `scripts/kernel_echo_frames_check.py --family kernel_phase_correction` refuses a plan whose family, circuits, device,
  delay, ceilings, reserve or placements differ from the case, a qubit that reads either prepared bit wrong in more than
  0.08 of the shots, a gate of another duration, or compiled circuits in which a cz of the coupler lacks the rz of its arm, the arms differ
  otherwise, or a direct circuit lost a cz. A refusal sends nothing and costs nothing.
- The analysis refuses incomplete custody, a second job and other circuits or placements. It leaves out a control whose
  wire reads a prepared bit right in less than 0.90 of the shots or whose arm without correction has a contrast below
  0.15, and voids the job if the first placement or both controls fall.
- Only the 18 qubits of the three placements are admitted, so one of them failing the quality policy at send time
  refuses the plan. The first choice of the second control, the placement centered on 83, fell that way: qubit 103 read
  out wrong in 0.104 of the shots on the present calibration, and the placement on 109 replaced it.
- One job, one attempt. A refusal or an uncertain send stops the case.

## Residual risk

- The correction tests one angle. Other coherent errors neither imitate nor hide it in the simulation, at the sizes tried.
- Seven random frames and one circuit of each. A rest of 0.45 of the variance has no name.
- A larger correction lowers the contrast on the controls toward the 0.15 bound; the rule judges them on the arm without
  correction.

## Seeds and record

All seeds are entries of the ANU draw `draw-2026-12-27T195713Z.json`: 0 for the frames and the order, 1 and 2 for the
transpiler and the simulator of the plan, 3 for the power simulation, 4 to 6 for the tests. `record.json` is the dry run
of 2026-12-27T21:58Z, planned on a tree with the changes that became commit 62ae1a02d. A dry run from that commit at 22:22Z,
under a later calibration (13:43 Pacific), gave the same compiled circuits (digest e2c6d0e1…) and was admitted. In the compiled circuits every cz between the two qubits, on every placement and in every arm, is
followed by the rz of that arm, and the direct circuits hold their 0, 4 or 16 cz; the check before sending reads both again.
Five readers reviewed the case in four rounds, and the verdict was rebuilt twice, before any shot
([record](../../../docs/archive/reviews/kingston-phase-correction-case/README.md)).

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
