# Case: does a rest behind a cz turn the qubit itself, or change the gate

**Not approved. No job is sent.** Follows the [job of 2026-12-30](../2026-12-30T021736.623400Z/RESULT.md).

## Question

On ibm_kingston a wait of 310 dt (1.24 us) behind each of seven cz adds 0.58 and 0.29 rad to the turn of qubit 151, with its neighbor 138 in 0 and in 1, and
0.39 and 0.23 rad to that of 109 with 118. Is that turn made during the wait, or by gates that turn another angle once they are rested?

The answer decides the repair. Turns of the waits cancel in pairs when every second wait is turned round by two pulses. A turn of the gates does not: it needs an rz
whose size depends on whether the gate before it followed at once.

The [other Kingston case](../../../docs/evidence/kingston-matched-epochs/focus.md) asks something else: whether an unbroken train of cz bends the phase more than a wait does. It has no
rests between gates and none of these two couplers.

## Design

[`kernel_cz_rest.py`](../../../gororoba_quantum/kernel_cz_rest.py): 72 circuits on the four stars of the earlier job
at once. The subjects are 151 with 138 and 109 with 118; 53 with 52 and 67 with 66 stand beside them. Every circuit is sent four times with 1,024 shots, 296 circuits in all with the
readout: in one order, twice in the reversed order, and in the first order again. A drift that is linear in time then moves all sums alike, a quadratic one by a
sixteenth of what two mirrored passes would leave, and the passes against each other show both.

Two pulses, x and its inverse, at the ends of a wait reverse every turn about z that the wait makes, whatever its course in time, and leave that of the gates.
With T the turn against the same waits and pulses without the cz, and B the turn of seven cz in a row:

- part of the gates = (T without the pair + T with it)/2 - B
- part of the waits = (T without the pair - T with it)/2

The first counts the six gates that follow a wait, the second all seven waits. What the waits do while a pulse plays, 16 of 310 dt, is not reversed: half of it goes to
the part of the gates.

The earlier report proposed one x in the middle of each wait. That would have failed: one pulse turns the sign of every second gate and so cancels the gates too,
and a shift that fades early in the wait is not balanced by its second half.

| Kind | Circuits | What it settles |
|---|---:|---|
| row: 0 and 7 cz | 10 | the start and B |
| plain and flip: a wait of 70 or 310 dt behind each of 7 cz | 20 | the two parts and how fast they come |
| early and late: 310 dt with both pulses at the start or at the end | 8 | whether the pulses act by themselves, on the gate beside them for instance |
| each of these without the cz | 24 | the turn of waits and pulses at rest, taken off pair by pair |
| filled and filler: the gates of the other couplers in place of the wait | 8 | whether 34 dt that other gates fill count as a rest, as in a kernel circuit |
| planted: rz(1) | 2 | sign and size of the reading |

The rows of seven cz and the waits of 310 dt with cz are read along z too: 6 of these circuits. A gate about a tilted axis lifts the center out of the plane there.

## Reading, fixed before the run

[`kernel_cz_rest_rule.py`](../../../scripts/kernel_cz_rest_rule.py), for each subject at 310 dt; the first that applies. A state of the neighbor counts when a part, or the sum of
both, is at least 0.15 rad in it. The share is |waits| of |waits| + |gates|, summed over the states that count.

| Verdict | Condition | What it changes |
|---|---|---|
| void | planted angle more than 0.1 rad off; a bit read right in less than 0.90; under 0.8 of the shots kept; a mean shorter than 0.1 | nothing |
| drifts | a part differs by more than 0.3 rad between two passes and the other two, in any pairing | nothing |
| tips | the center leaves the plane by more than 0.2 | turns about z do not add; the parts are not read |
| pulses disturb | in one state the pair changes the turn by more than 0.2 rad at the start of the waits or 0.15 at their end | the parts are not read |
| nothing added | no state counts | the effect of the earlier job is gone |
| states differ | a share of at most 0.3 in one state and at least 0.7 in the other | one repair does not serve both |
| both | in a state that counts, parts of at least 0.15 rad have opposite signs | the parts are reported |
| waits | the share is at least 0.7 | two pulses in every second wait |
| gates, fast | at most 0.3, and 70 dt bring at least 0.8 of what 310 dt bring | two gate angles, told apart by a rest of 0.28 us |
| gates, slow | the same, with at most 0.5 | the angle depends on the length of the rest |
| gates | the same, between the two | the gate, with its rate open |
| both | else | the parts are reported |

Errors from 300 drawn jobs, at the readout of the subjects: 0.03 rad for a part of the gates in one state, 0.019 for a part of the waits, 0.035 for their sum and for the
change by the pulses, 0.016 along z, 0.06 for a part of the gates in two passes less that in the other two, and 0.06 for the ratio of 70 to 310 dt at 0.31 rad over both states.
The bound of 0.15 rad is 4 errors, that of the drift 5. At the least readout and kept shots that the rule admits, all errors are 1.4 times as large. A ratio within 0.12 of 0.5 or 0.8 can
read either side.

Reported beside it: every part at every rest and state, and the turn that filled time adds. The gates of the other couplers stand apart while the cz plays, so a rest that
changes them too would enter that number.

## Prediction

New here:

1. 109 reads "gates, fast" (0.7).
2. 151 reads "both" (0.35), "gates, slow" or "gates" (0.25), "gates, fast" (0.05), "waits" (0.2), or a verdict that reads no parts (0.15). One wait of 310 dt behind
   seven cz added 0.08 and 0.03 rad. Seven such waits would make 0.56 and 0.21 of the 0.58 and 0.29 seen, but after one cz the qubit stood still, so the earlier waits
   should make less. This is the least certain of all, and the reason for the job.
3. The pulses add less than 0.12 rad at both subjects (0.8), and neither tips (0.9).

Repeats of the earlier job:

4. 310 dt add 0.44 ± 0.10 rad at 151 and 0.31 ± 0.10 at 109, each a mean of the two states (0.7). 53-52 changed by 1.8 rad between two jobs five hours apart, so this can fail; the
   rule needs no earlier value.
5. 53 reads "nothing added" (0.8), 67 "void" (0.9): its neighbor kept 0.54 of the shots over 9.2 us, while the calibration of 95 us gives 0.90.

"waits" at 109 would refute the reading of the earlier report.

## Power

[simulation.json](../../../docs/evidence/kingston-cz-rest/simulation.json), 200 drawn jobs for each of 31 planted faults. The planted cause is named in at least 0.995 of the jobs, but
for one: a tilt of 0.24 rad at 5 kHz without any effect of a rest is right in 0.97 and reads "waits" in 0.025. For five faults (three drifts, that tilt, and a shift
faded in 5 dt) a verdict that reads no parts counts as right too. The center is
followed as a vector, with pulses of 8 dt, relaxation, readout and shot noise. The faults include the sizes and tilts seen at both couplers, an effect in one state alone or with
opposite signs, parts that oppose each other, a linear and a quadratic drift of the frequency, a neighbor that leaves 1 in 15 us, a pulse that turns too far or acts on the next gate, and a shift that fades inside the pulses. The
[tests](../../../tests/test_kernel_cz_rest.py) take the parts back from Qiskit's state vector.

## Limits

- One job, one calibration, two couplers.
- A shift of the waits that fades within about 25 dt reads "pulses disturb" or "tips", and one within the 8 dt of a pulse cannot be told from one of the gate.
- The rule names where the turn is made and no mechanism. Overlap of pulses and a coupler that settles both read "gates"; an exchange with a defect during the
  wait reads "waits".
- A pulse on the center could stir the coupler. "early" and "late" undo such a kick at once, "flip" leaves it standing through the wait, so they do not bound it. A part of
  the gates in "flip" that disagrees between 70 and 310 dt would be its sign.
- A turn that the cz sets off in the waits is followed rightly up to 74 kHz, one at rest up to 255 kHz. The earlier job saw at most 30 kHz.
- Half of the waits' turn during the pulses goes to the gates only if the turn is even over the pulse.
- The parts add exactly for turns about z. A tilted gate leaks between them; the reading along z bounds that, and a tilt just under the bound can feign waits of 0.15 rad. The
  earlier job read tilts of 0.02 to 0.13 at the subjects.
- A turn about x or y during a wait reads "tips", or stays unseen where it lies along the state.
- Relaxation alone lifts the center by 0.03 along z at the lifetimes of the subjects, 190 and 258 us. Below about 40 us it would read "tips".
- A drift with a cubic part is neither balanced nor surely seen. An effect that shows at 70 dt and not at 310 dt reads "nothing added"; the parts are in the record.
- A neighbor that leaves 1 during a circuit is dropped with its shot, up to the 0.02 of wrong readings: 0.002 of the kept shots, or 0.003 rad.
- The simulation takes the 20 dt of 151's cz and median lifetimes for every site. 109 has 17 dt.
- B holds the free turn of seven gate times. It cancels in the parts and stays in the reported turn of seven cz.
- Seven gates do not tell an overlap of two neighbors from an effect that builds up over more; the counts 0 to 16 of the earlier job bear on that.
- Only the turn of the center is read: not that of the neighbor, nor the angle between the two.
- The bounds of the rule were set with the earlier job in view. They are not fitted to this one.
- The errors are those of the shots. Scatter between equal circuits was 0.90 of them on this machine on 2026-12-26.

## Price

**13.2 s** by the constants that met the charges of earlier jobs on this machine (a job of 288 circuits was estimated at 151.1 s and charged 151); the ceiling is 20 s. The account has 253 of 600 s left in the rolling period (read
2026-12-30T22:04Z). The Open Plan is free of charge.

## Seeds

Entries of the ANU draw `draw-2026-12-25T163723Z.json`: 974 for the order, 975 for the simulation, 976 for the tests, 977 and 978 for the transpiler and the simulator of
the plan.

## Commands

After approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty and `PYTHON` exported:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py --family kernel_cz_rest' -- \
  --out ../results/live --groups kernel_cz_rest --backends ibm_kingston --shots 1024 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 4 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,34,35,36,37,38,40,41,42,43,44,45,46,48,49,50,51,56,58,59,60,61,62,63,64,65,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,112,113,114,115,116,117,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,139,140,141,142,143,144,145,146,147,148,154,155 \
  --max-execution-seconds 20 --max-total-execution-seconds 20 --reserve-seconds 60 \
  --model-shots 1024 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#977 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#978
```

```sh
"$PYTHON" scripts/kernel_cz_rest_rule.py results/live/RUN --out results/live/RUN/cz_rest.json
```
