# Case: how the turn of qubit 151 grows with the number of cz

**Approved by the owner on 2026-12-30 for one run, once a last outside reading and the Advisor have reported and their findings are
resolved.** Outside readers reviewed it or the plans before it ([record](../../../docs/archive/reviews/kingston-cz-growth-case/README.md)). Follows the [job of 2026-12-29](../2026-12-29T205902.175833Z/RESULT.md), in which 4 cz of qubits 151
and 138 turned qubit 151 by 0.76 and 0.57 rad (138 in 0 and in 1) and 16 by 1.27 and 1.14.

## Question

Why do the first gates of a row turn the qubit more? The shots at hand exclude a miscount of whole turns and any error that is the same at
every gate of an isolated qubit. They cannot say whether the effect returns after a rest, which decides between a pulse that settles
and something that stays.

## Design

`gororoba_quantum/kernel_cz_growth.py`, 138 circuits of 4,096 shots, on four stars of six qubits at once: 151 with 138, the
subject; 53 with 52, whose turn grew nearly evenly; 67 with 66, which turned by -0.036 rad on 2026-12-27; 109 with 118, which
showed no turn. A star more takes no more of the machine, and all qubits are read at the same instant.

| Kind | Circuits | What it settles |
|---|---:|---|
| row: 0, 1, 2, 3, 4, 5, 7, 10, 16 cz, the center read along x, y **and z** | 54 | the shape of the growth; whether the qubit tips out of the plane; odd counts |
| gap: 7 cz, each followed by a wait of 70 or 310 dt | 8 | whether the first gates' effect returns after a rest |
| after: 1 cz, then a wait of 33, 100, 310, 800 or 2170 dt | 20 | whether the turn goes on after the gate, as a shift that fades, or swings back, as an exchange with a defect |
| after: 7 cz, then a wait of 310 dt | 4 | whether the reading pulse adds a turn where it follows the last gate at once |
| lead: a wait of 310 or 2170 dt, then 7 cz | 8 | whether the effect belongs to the pulse before the first gate. In the job of 2026-12-29 the first cz began in the instant that pulse ended, and the reading pulse in the instant the last cz ended, at all nine couplers |
| wait of 320 and 2310 dt | 8 | the turn at rest, taken off |
| partner: 138 in the superposition, 0, 4 and 16 cz, and a wait of 320 dt | 16 | the phase of the other qubit; its ZZ part has to agree with that of 151 |
| busy: 4 and 16 cz beside cz of both other neighbors | 8 | the phase as a kernel circuit meets it |
| outer: the cz of the neighbors alone | 4 | what they do to 151 without its gate |
| one, two: 16 cz with 150 and with 152 | 4 | the two other couplers on the same day |
| planted: rz(1) without a cz | 2 | sign and size of the reading, untouched by any fault of the gate |
| all wires in 0 or 1 | 2 | readout |

4 and 16 differ by 12, so the earlier job is blind to a pattern that repeats every 2, 3, 4, 6 or 12 gates. The counts here have
every difference from 1 to 6.

## Reading, fixed before the run

`scripts/kernel_cz_growth_rule.py`, on the subject, the first that applies. T(n) is the turn after n cz, less the turn at rest.

| Verdict | Condition, in both states of 138 | What it changes |
|---|---|---|
| void | planted angle more than 0.1 rad off, a prepared bit read right in less than 0.90, or fewer than 0.8 of the shots kept for 138 | nothing |
| end | a wait behind the last cz changes the turn by one amount of at least 0.15 rad, after one cz at every wait and after seven | the effect belongs to the reading pulse, or to a ringing of each gate that ends within 33 dt; no first gate is special |
| swings | after one cz the center turns on by at least 0.15 rad while it waits, and comes back by as much | an exchange with something outside the qubit; no rz takes it off |
| fades | it turns on by as much and does not come back in the waits read | the turn is a shift of the frequency that outlasts the gate; an rz after the gate cannot take it off |
| equal | one turn about z, repeated, fits x, y, z of the row (chi squared at most 60 for 26 readings) | the effect of 2026-12-29 is gone; one rz takes off the mean of the two angles, with 138 in 0 and in 1, and their difference is a ZZ phase that it leaves |
| one gate | one rotation about any axis, repeated, fits | a steady error that tips the qubit, which no single rz takes off; the earlier exclusion was wrong or the error is new |
| void | a mean along x and y shorter than 0.1 | nothing |
| uneven | in either state T(n) follows no law b n + a (1 - k^n), by a chi squared above 30 for 5 degrees of freedom | more than one gate angle and one effect that dies away at one rate; two rates also read so; the curve is the result |
| start | a wait of 310 or of 2170 dt before the first of 7 cz takes at least 0.15 rad off the turn that comes once | the effect belongs to what ends at the first gate, not to the row: the pulse before it, or the reset 8 dt earlier, which these circuits do not tell apart |
| recovers | after a rest of 310 dt behind each gate, T is at least half of the way from T(7) to 7 T(1) | every rested gate turns like a first one: in a kernel circuit the size to take off is T(1) |
| lasts | at most a fifth of the way | a rest of 1.2 us does not bring back the turn of the first gates; the size depends on how many gates came before |
| open | else, or where the states differ, T(7) and 7 T(1) lie within 0.3 rad, or whole turns leave two answers | the curve is reported |

**Two conditions on the verdict, both checked after the run and before it is used.** The played starts of the cz and the waits of 151 and 138 are read from the
machine's schedule, as `docs/evidence/kingston-cz-phase/shots.py` does, and an arm played otherwise is void. A verdict that rests only on waits of 800 dt
or more is reported as such and changes nothing until a second job: 2.7 kHz between two circuits' moments already give 0.15 rad there, and no drawn job
holds such a change.

A sign that an earlier verdict hides is listed under "signs". **Reported beside it:** the curve by count, z, the part that comes once, the partner, the busy arm, the other two stars.

## Prediction

1. **recovers**, if the phase is still there. The machine was calibrated again at 2026-12-29T17:18:43-08:00, after the job that this one
   follows, and the phase of 53-39 went in two days. So "equal" is as likely: held at even odds, and either answer counts, since
   the job reads the same coupler under a second calibration.
2. No turn goes on after the gate: at most 0.1 rad in any wait, and a wait before the first or behind the last gate changes nothing by more. z stays within 0.15 at every count.
3. 53 with 52 reads "equal", at 0.05 to 0.12 rad each. A value near 0 counts against it and says that the calibration took the phase.
4. The ZZ part read from 138 agrees with that read from 151 within 0.01 rad a gate, each as ((T(16) - T(4) with the other qubit in 1) - (the same with it in 0))/24.
5. The planted angle returns within 0.05 rad at 151.
6. 67 with 66 reads "equal", between -0.06 and 0.02 rad each.

## Power

[simulation.json](../../../docs/evidence/kingston-cz-growth/simulation.json), 40 draws for each row, the same fault with 138 in 0 and in 1, 0.05 of the length lost at
once, readout and shot noise. The [tests](../../../tests/test_kernel_cz_growth.py) plant errors in the gates and take the laws from Qiskit's state
vector; that route found that an ideal cz with the neighbor in 1 turns the center by half a turn, which the first rule had missed at
odd counts. The simulation found a second fault: the start angle was taken as exact, which put its error into every reading.
It is now a number of the fit.

| Planted | Verdict |
|---|---|
| equal angles of 0.077, of 0.12 with 20 kHz, of 2.0, or of 0.08 with the start tipped by 0.1 | equal, in all |
| one tilted gate, (0.10, 0.07, 0.08) or (0.25, 0, 0.10) rad | one gate, in all |
| a swing of 0.3 rad with a period of 2400, 60 or 20 dt | swings, in all |
| a shift of 0.6 rad in all that the first gate starts, faded in 60 or in 1000 dt | fades, in all |
| the same, faded in 10 dt | lasts in 0.975, else open |
| the pulse before the first gate adds 0.5 rad, faded in 100 or in 1000 dt | start, in all |
| the pulse behind the last gate adds 0.5 rad | end, in all |
| first gate 0.35 more, halved at each next, rested in 100 dt; also with 20 kHz; also 0.65 more | recovers, in all |
| the same with 0.35, rested in 5000 dt | lasts, in all |
| first gate 0.38 to 0.7 more and no later one: rested in 100 dt, in 5000 dt (12 draws each, not in the file) | recovers, in all; lasts, in all |
| first gate 0.2 more, 0.7 kept: rested in 100 dt, in 5000 dt | recovers in 0.75; lasts in 0.9; else open |
| first gate 0.5 more, 0.7 kept, rested in 5000 dt, with 0.3 of it missing from the shot before | open in 0.675, lasts in 0.325 |
| first gate 0.35 more, rested in 600 dt, between the reach of the two gaps | recovers in 0.5, open in 0.5 |
| planted angle played at 0.8 of its size | void, in all |

"uneven" has no row: the swings are caught by the waits after one gate.

## Limits

- One job reads one calibration. The phase of 53-39 went from -0.14 to -0.01 rad in two days, so a second date needs a second job.
- "recovers" and "lasts" name a behavior, not a device mechanism. A shift that starts once and is spent inside the first gate
  reads "lasts".
- Leakage is seen only as lost length or a wrong reading of 138.
- The model of one gate holds the qubit apart from all else. An exchange with a defect can imitate a settling pulse.
- A shift that fades and adds less than 0.15 rad after one gate can still lift the reading of the gaps, seven times over.
- A slow effect is seen in part only: a shift of 0.3 to 0.6 rad that fades in 10,000 dt reads "equal", and an effect of the preparing pulse of 0.3 rad that fades in
  4000 dt reads "lasts". A swing whose period falls on the waits, as 330 dt, or is longer than all of them, reads "fades".
  One of 2 to 15 dt can read "end" at some sizes, and an effect of the reading pulse reads "end" for sure from 0.25 rad on; from 0.15 to 0.25 rad it can read "fades",
  and the sign "a wait behind the last gate counts" marks it.
- A coupler that rests in 5000 dt or more is not rested by the 5,600 dt between shots. A wait before the first gate then adds to the turn; the record shows it under
  "signs", and the verdict is that of the row.
- The turn at rest is read at two waits and taken as a line between them. An offset above 390 kHz would lose a whole turn; the centers were
  within 20 kHz on 2026-12-29.
- Errors are those of the shots. Equal copies scattered by 0.90 of them on this machine on 2026-12-26; a scatter of 1.5 times would make
  "one gate" or "uneven" out of "equal" in about a third of the draws.
- The neighbors of the busy and outer circuits stand in 0, so a phase on them does not show.
- z is not read behind the gaps, and the two other couplers are read at 16 cz with their neighbor in 0 only.
- Where one state of 138 has too short a mean and the other turns on after a gate, the rule says "open" and not "void".
- The record gives the turn of the long wait less the line through the short one, "long_rest_less_line", with an error of about 0.16 rad.
- The planted angle tests the frame and the reading, not a gate.
- The qubits that take no part are prepared in 0.

## Price

**20.9 s** by the constants that met the charges of 30 earlier jobs, 25 s at most by the execution ceiling. The account has 275
of its 600 s left in the rolling period (read 2026-12-30T01:45Z). IBM's plan is free of charge. Without the partner, the busy arm, the
neighbors alone and the two other couplers it would be 106 circuits and 16.7 s; the rest answers what a kernel circuit meets.

## Seeds

Entries of the ANU draw `draw-2026-12-25T163723Z.json`: 968 for the order, 969 for the simulation, 970 for a test, 971 and 972 for the
transpiler and the simulator of the plan. 966 serves the shuffles and starts of `kingston-cz-phase/unused.py`.

## Commands

Submit, after approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty and `PYTHON` exported as the
interpreter that holds Qiskit:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py --family kernel_cz_growth' -- \
  --out ../results/live --groups kernel_cz_growth --backends ibm_kingston --shots 4096 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 4 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,34,35,36,37,38,40,41,42,43,44,45,46,48,49,50,51,56,58,59,60,61,62,63,64,65,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,112,113,114,115,116,117,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,139,140,141,142,143,144,145,146,147,148,154,155 \
  --max-execution-seconds 25 --max-total-execution-seconds 25 --reserve-seconds 60 \
  --model-shots 4096 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#971 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#972
```

Analyze the collected run:

```sh
"$PYTHON" scripts/kernel_cz_growth_rule.py results/live/RUN --out results/live/RUN/cz_growth.json
```
