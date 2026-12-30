# Case: does a rest behind a cz turn the qubit itself, or change the gate

**Not approved. No job is sent.** Follows the [job of 2026-12-30](../2026-12-30T021736.623400Z/RESULT.md).

## Question

On ibm_kingston a wait of 310 dt (1.24 us) behind each of seven cz adds 0.58 and 0.29 rad to the turn of qubit 151, with its neighbor 138 in 0 and in 1, and
0.39 and 0.23 rad to that of 109 with 118. Is that turn made during the wait, or by gates that turn another angle once they are rested?

The answer decides the repair. A turn of the wait is taken off by an echo inside the wait. A turn of the gate is not: it needs an rz whose size depends on
whether the gate before it followed at once.

## Design

[`kernel_cz_rest.py`](../../../gororoba_quantum/kernel_cz_rest.py): 84 circuits of 4,096 shots on the four stars of the earlier job at once. The subjects are 151 with
138 and 109 with 118; 53 with 52 and 67 with 66 stand beside them.

Two pulses, x and its inverse, at the ends of a wait reverse every turn about z that the wait makes, whatever its course in time, and leave that of the gates.
With T the turn against the same waits and pulses without the cz, and B the turn of seven cz in a row:

- part of the gates = (T without the pair + T with it)/2 - B
- part of the waits = (T without the pair - T with it)/2

The earlier report proposed one x in the middle of each wait. That would have failed: one pulse turns the sign of every second gate and so cancels the gates too,
and a shift that fades early in the wait is not balanced by its second half.

| Kind | Circuits | What it settles |
|---|---:|---|
| row: 0 and 7 cz | 8 | the start and B |
| plain and flip: a wait of 70, 310 or 800 dt behind each of 7 cz | 24 | the two parts and their growth with the rest |
| early and late: 310 dt with both pulses at the start or at the end | 8 | whether the pulses act by themselves, on the gate beside them for instance |
| each of these without the cz | 32 | the turn of waits and pulses at rest, taken off pair by pair |
| filled and filler: the gates of the other couplers in place of the wait | 8 | whether time that other gates fill counts as a rest, as in a kernel circuit |
| planted: rz(1) | 2 | sign and size of the reading |
| all wires in 0 or in 1 | 2 | readout |

## Reading, fixed before the run

[`kernel_cz_rest_rule.py`](../../../scripts/kernel_cz_rest_rule.py), for each subject, on the mean of the two states of the neighbor at 310 dt; the first that applies.

| Verdict | Condition | What it changes |
|---|---|---|
| void | planted angle more than 0.1 rad off; a bit read right in less than 0.90; under 0.8 of the shots kept; a mean shorter than 0.1 | nothing |
| nothing added | the rest adds less than 0.15 rad | the effect of the earlier job is gone |
| pulses disturb | the pair at the start or at the end changes the turn by more than 0.12 rad | the parts are not read |
| states differ | the waits make at most 0.3 of the turn in one state of the neighbor and at least 0.7 in the other | one repair does not serve both |
| waits | the waits make at least 0.7 | an echo in each wait takes it off |
| gates, fast | the waits make at most 0.3, and 70 dt bring at least 0.8 of what 310 dt bring | two gate angles, told apart by a rest of 0.28 us |
| gates, slow | the same, with at most 0.7 | the angle depends on the length of the rest |
| gates | the same, between the two | the gate, with its rate open |
| both | else | the parts are reported |

Reported beside it: every part at every rest and state, and the turn that filled time adds.

## Prediction

1. The earlier turns come back: 310 dt add 0.44 ± 0.10 rad at 151 and 0.31 ± 0.10 at 109, each a mean of the two states.
2. 109 reads "gates, fast" (0.7). One wait behind seven cz added nothing there, and 70 dt gave 0.9 of what 310 dt gave.
3. 151 reads "both" (0.4), "gates, slow" (0.3) or "waits" (0.2). One wait of 310 dt behind seven cz added 0.08 and 0.03 rad. Seven such waits would make 0.56
   and 0.21 of the 0.58 and 0.29 seen, but after one cz the qubit stood still, so the earlier waits should make less.
4. The pulses add less than 0.12 rad. 53 and 67 read "nothing added".

"waits" at 109 would refute the reading of the earlier report.

## Power

[simulation.json](../../../docs/evidence/kingston-cz-rest/simulation.json), 200 drawn jobs for each of 17 planted faults, with readout and shot noise: the planted cause is
named in at least 0.985 of them. The faults include the sizes seen at both couplers, unequal states of the neighbor, an offset of 20 kHz, a pulse that acts on
the next gate and a shift that fades inside the pulses. The [tests](../../../tests/test_kernel_cz_rest.py) take the parts back from Qiskit's state vector, with an x that
turns 0.02 rad too far.

## Limits

- One job, one calibration, two couplers.
- A shift that fades within the 8 dt of a pulse cannot be told from one of the gate. It reads "pulses disturb" or "gates, fast".
- The rule names where the turn is made and no mechanism: overlap of pulses and a coupler that settles both read "gates".
- A pulse on the center also changes what 138 sees. The arms "early" and "late" bound the effect on the center's own turn only.
- The bounds of the rule were set with the earlier job in view. They are not fitted to this one.
- The errors are those of the shots. Scatter between equal circuits was 0.90 of them on this machine on 2026-12-26.

## Price

**15.8 s** by the constants that met the charges of earlier jobs on this machine; the ceiling is 20 s. The account has 253 of 600 s left in the rolling period (read
2026-12-30T21:06Z). The Open Plan is free of charge.

## Seeds

Entries of the ANU draw `draw-2026-12-25T163723Z.json`: 974 for the order, 975 for the simulation, 976 for the tests, 977 and 978 for the transpiler and the simulator of
the plan.

## Commands

After approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty and `PYTHON` exported:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py --family kernel_cz_rest' -- \
  --out ../results/live --groups kernel_cz_rest --backends ibm_kingston --shots 4096 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 4 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,34,35,36,37,38,40,41,42,43,44,45,46,48,49,50,51,56,58,59,60,61,62,63,64,65,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,112,113,114,115,116,117,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,139,140,141,142,143,144,145,146,147,148,154,155 \
  --max-execution-seconds 20 --max-total-execution-seconds 20 --reserve-seconds 60 \
  --model-shots 4096 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#977 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#978
```

```sh
"$PYTHON" scripts/kernel_cz_rest_rule.py results/live/RUN --out results/live/RUN/cz_rest.json
```
