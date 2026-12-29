# Does the cz of qubits 151 and 138 turn qubit 151 by 0.12 rad?

Written on 2026-12-29. Sent on that day on the owner's approval ("Send it (Recommended)"). [Result](../2026-12-29T205902.175833Z/RESULT.md):
found, and the angle is not the same at every cz. Two outside readers reviewed it before any shot
([record](../../../docs/archive/reviews/kingston-cz-phase-case/README.md)).

## Question

A [search](../../../docs/evidence/kingston-frame-angle/README.md) of the kernel jobs of 2026-11-30 chose one Z phase of
+0.12 rad on qubit 151 at each cz with qubit 138. It predicted operands left out (R2 0.50) and missed the last condition
of its rule (0.297 on a job of an earlier calibration, where 0.3 was asked). At qubits 53 and 39 such a lead held: the
[job of 2026-12-27](../2026-12-27T224405.674268Z/RESULT.md) read -0.1405 rad by repeating the gate, where the search
had given -0.14. This job repeats the gate at 151.

## What the free check found

- No retained job after 2026-11-30 plays this cz more than once in a circuit, so no retained shots can answer.
- The stated error of the gate today (calibration of 2026-12-29T12:19:09-08:00) is 0.0015. A phase of 0.12 rad alone
  costs 0.0029 in average infidelity (its square over 5). The two disagree. That is a hint and no proof: at 53 the stated
  error was 0.0019 when a phase of 0.14 rad, which costs 0.0039, was there.
- A noise model cannot answer: it holds no phase of a gate.

## Design

`gororoba_quantum/kernel_cz_phase.py`, 44 circuits of 4,096 shots on four-qubit stars at the centers 151, 53 and 109.
The center is in a superposition and one neighbor in 0 or 1. An even number of ideal cz is the identity, so the angle of
the mean along x and y after 16 cz, over 16, is the phase of one gate; 4 cz name the whole turns.

| Kind | Circuits | What it settles |
|---|---:|---|
| zero | 8 | the start of the angle, for each neighbor in 1 and for none |
| gate, 4 and 16 cz | 24 | all three couplers of each center, the neighbor in 0 and in 1 |
| wait of 320 dt | 8 | the turn by the frequency of the center and by a neighbor at rest, taken off the gate |
| planted, rz(0.1) after each cz | 2 | a known angle: the sign, the size and the whole turns of the reading |
| all wires in 0 or 1 | 2 | the readout |

The job of 2026-12-27 had no wait and no planted angle. All probes run in one random order between the two readout
circuits. The planner may give the neighbors any wires; the analysis goes by the qubits.

## Reading, fixed before the run

`scripts/kernel_cz_phase_rule.py`. z_gate is the Z phase of qubit 151 at one cz with 138, less the turn of the wait for
the same time, and zz_gate the ZZ phase. The readout of the center is taken off by the two readout circuits. The first that applies:

| Verdict | Condition | What it changes |
|---|---|---|
| void | at 151 the planted angle comes back more than 0.01 rad off, a mean is shorter than 0.1, 4 cz turn by more than 2.6 rad, or a qubit of the star reads a prepared bit right in less than 0.90 of the shots | nothing |
| mixed | z_gate or zz_gate at least 0.06 rad in size, and zz_gate more than half of z_gate | the cz errs by more than a Z phase, for example by turning too far; an rz takes off a part, and no correction by rz is proposed |
| found | z_gate at least 0.06 rad | the search finds real phases on operands too; a correction by rz(-z_gate) is worth a kernel job |
| other sign | z_gate at most -0.06 rad | a phase is there and not the one of the lead |
| absent | z_gate within 0.03 rad of zero | the lead is closed for the present calibration |
| small | else | a phase too small to matter for the kernel; the number is the result |

**Reported and deciding nothing:** the phases of the eight other couplers, each ZZ phase, and the repeat at 53-39.

## Prediction

1. The lead predicts **found**, at 0.12 rad.
2. **The prediction of the case is that the lead does not hold: z_gate is at most 0.087 rad in size.** That is the largest Z phase
   that the stated error of 0.0015 leaves room for, and the gate has been calibrated again since 2026-11-30. The
   prediction fails at 0.09 or more. It is weak: at 53 the stated error was too small by half, and a phase of 0.06 to
   0.087 rad would read "found" and still keep it.
3. The planted angle returns within 0.003 rad at all three centers.
4. 109-108 reads within 0.02 rad of zero, as on 2026-12-27.

At 53-39 the stated error fell from 0.0046 to 0.0012 since the phase was read. If that error counts the phase, it is
gone: at most 0.08 rad. The same weakness applies. No verdict rests on it.

## What the verdict cannot say

- **Absent does not refute the search of November.** That phase may have gone with a calibration. It closes the lead for
  use now.
- **Found does not show that the phase made the shifts of November.** Only a kernel job with the correction would.
- The gates stand in a row with idle neighbors, those of a kernel beside other gates. A phase that needs working
  neighbors reads absent.
- A phase of qubit 138 is not read: the center alone is in a superposition. The search chose 151 over 138.
- The wait is a rest of all four qubits. A frequency that shifts only during the gate is part of z_gate, as it should be:
  an rz removes both.
- **The planted angle is a turn of the frame, not a pulse.** It tests the sign, the size and the whole turns of the reading,
  not the gate. It stands on one neighbor in 0 with 16 cz.
- An even number of cz that did nothing would read absent. The compiled circuits are checked for every cz, and no reading
  of the shots shows that they acted.
- An error that changes its sign from one cz to the next cancels in 4 and in 16 and reads absent.
- Leakage and an influence of the three stars on each other are not modeled. The centers lie far apart, and leakage
  shortens the mean, which is reported.
- One job and one calibration.

## Power

[simulation.json](../../../docs/evidence/kingston-cz-phase/simulation.json), 400 draws for each row, with loss, readout
and shot noise. The scatter of z_gate is 0.001 rad, and the stated error agrees with it.

| Planted | Verdict, in all draws unless a share is given |
|---|---|
| +0.12, also with 20 kHz and a ZZ of 0.02, or three times the loss | found |
| +0.12 with the center read wrong in 0.09 and 0.01 of the shots | found in 0.993, else void |
| none; 50 kHz; 30 kHz by a neighbor in 1; the phase at the two other couplers alone | absent |
| ZZ of 0.12 alone; a cz that turns too far by 0.24 | mixed |
| a cz that turns too far by 0.12, at the edge of the rule | mixed in 0.77, small in 0.23 |
| +0.045 | small |
| -0.12 | other sign |
| +0.8, beyond the count of whole turns; the planted angle played at 0.8 of its size | void |

The tests plant the phase in the gates and take the laws from Qiskit's state vector, a route apart from this simulation.

## Price

**7.9 s** by the constants that met the charges of 30 earlier jobs, and 15 s at most by the execution ceiling. The account
has 283 of its 600 s left in the rolling period (read 2026-12-29T20:09Z). IBM's plan is free of charge.

A job for the verdict alone needs 20 circuits and about 4.5 s. The other 24 circuits read eight more couplers, 53-39 among
them, which says whether a phase of this kind is rare on this machine and whether that of 53 outlasted two calibrations.

## Void and stop

- `scripts/kernel_echo_frames_check.py --family kernel_cz_phase` refuses another family, set of circuits, device, delay,
  ceiling or center, a qubit that reads a prepared bit wrong in more than 0.08 of the shots, a gate of another
  duration, replicas elsewhere than the template, a compiled qubit that plays other gates than its wire in the case, a
  gate outside the placements, and a qubit read into another bit. A refusal sends nothing.
- The analysis refuses incomplete custody, a second job and other placements.
- One job, one attempt. A refusal or an uncertain send stops the case.

## Seeds

Entries of the ANU draw `draw-2026-12-25T163723Z.json`: 961 for the order, 962 for the simulation, 963 for a test, 964
and 965 for the transpiler and the simulator of the plan.

## Commands

Submit, after approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty and `PYTHON` exported as the
interpreter that holds Qiskit:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py --family kernel_cz_phase' -- \
  --out ../results/live --groups kernel_cz_phase --backends ibm_kingston --shots 4096 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 3 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,40,41,42,43,44,45,46,47,48,49,50,51,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,111,112,113,114,115,116,117,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,139,140,141,142,143,144,145,146,147,148,149,153,154,155 \
  --max-execution-seconds 15 --max-total-execution-seconds 15 --reserve-seconds 60 \
  --model-shots 4096 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#964 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#965
```

Analyze the collected run:

```sh
"$PYTHON" scripts/kernel_cz_phase_rule.py results/live/RUN --out results/live/RUN/cz_phase.json
```
