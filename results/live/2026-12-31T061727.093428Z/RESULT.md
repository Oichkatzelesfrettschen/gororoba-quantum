# A rest behind a cz: at 109 it changes the gate, at 151 the pulses that should tell act themselves

**Verdicts by the rule fixed before the run: 109 with 118 "gates, fast"; 151 with 138 "pulses disturb".** The [case](../2026-12-31T012729.745837Z/CASE.md) asked whether the
turn that a rest behind each of seven cz adds is made during the rest or by gates that turn another angle once they are rested. One job, 296 circuits of 1,024 shots, 14 s
charged, sent once on the owner's approval of 2026-12-31.

- **109: the gate.** Rested gates turn the qubit further by 0.37 and 0.18 rad in all, with 118 in 0 and in 1. The waits give -0.01 and -0.04. A rest of 70 dt, 0.28 us, brings 0.94 of the part of the gates at 310 dt, both states summed.
- **151: open.** The rest adds 0.54 and 0.32 rad, as in the earlier job. But a pair of pulses right behind each cz, which should change nothing, adds another 0.32 and 0.29 rad. The rule then reads no parts.

## The readings

Turns about z in rad by seven cz, less those of the same waits and pulses without them; errors of the shots; 1 dt is 4 ns. T is the turn with a wait behind each cz, B that of seven cz in a row. "Rest adds" is T - B
without pulses. "flip" has x at the start and its inverse at the end of each wait: gates = (T + T of flip)/2 - B, waits = (T - T of flip)/2. "Pair at the start" and "at the end" have both pulses at once, 8 dt each with no
gap between, right behind the cz or right before the next one.

| Center, neighbor in | seven in a row | 310 dt add | gates | waits | pair at the start adds | pair at the end adds | 70 dt add | 310 dt added on 2026-12-30 | 70 dt added on 2026-12-30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 109-118, 0 | -0.23 | 0.36 ± 0.03 | **0.37** ± 0.03 | -0.01 ± 0.02 | 0.08 ± 0.03 | -0.07 ± 0.03 | 0.30 ± 0.03 | 0.39 ± 0.03 | 0.35 ± 0.03 |
| 109-118, 1 | -0.12 | 0.14 ± 0.03 | **0.18** ± 0.03 | -0.04 ± 0.02 | 0.03 ± 0.03 | 0.06 ± 0.03 | 0.13 ± 0.03 | 0.23 ± 0.03 | 0.22 ± 0.03 |
| 151-138, 0 | 0.94 | 0.54 ± 0.03 | not read | not read | **0.32** ± 0.03 | 0.00 ± 0.03 | 0.38 ± 0.03 | 0.58 ± 0.03 | 0.37 ± 0.02 |
| 151-138, 1 | 0.76 | 0.32 ± 0.03 | not read | not read | **0.29** ± 0.03 | -0.01 ± 0.03 | 0.16 ± 0.03 | 0.29 ± 0.03 | 0.14 ± 0.02 |
| 53-52, 0 | -0.04 | 0.00 ± 0.04 | -0.01 ± 0.03 | 0.01 ± 0.02 | -0.03 ± 0.04 | 0.01 ± 0.03 | -0.06 ± 0.03 | -0.03 ± 0.03 | -0.04 ± 0.03 |
| 53-52, 1 | -0.05 | -0.09 ± 0.04 | -0.05 ± 0.03 | -0.05 ± 0.02 | 0.01 ± 0.04 | 0.04 ± 0.04 | -0.07 ± 0.03 | -0.05 ± 0.03 | 0.00 ± 0.03 |
| 67-66, 0 | -0.05 | 0.02 ± 0.03 | 0.04 ± 0.03 | -0.02 ± 0.02 | -0.04 ± 0.04 | -0.05 ± 0.03 | -0.06 ± 0.03 | void | void |
| 67-66, 1 | -0.06 | -0.04 ± 0.03 | -0.01 ± 0.03 | -0.03 ± 0.02 | 0.02 ± 0.04 | -0.01 ± 0.04 | -0.06 ± 0.03 | void | void |

53 and 67 read "nothing added". 66 keeps its 1 in 0.83 of the shots, where it kept 0.54 on 2026-12-30.

**The rests add as before under another calibration.** The one in force is that of 2026-12-30T22:09:54-08:00. Of the published errors and lengths, 344 of 352 entries of the cz and 151 of 156 of the sx differ from those of the earlier job;
what was tuned is not published.

## How firm 109 is

Two outside readers drew the shots again, 5,000 and 3,000 times: 0.984 of the draws read "gates, fast" both times, none "waits".

[causes.py](../../../docs/evidence/kingston-cz-rest/causes.py), written after the verdict, fits laws to eight readings for each state of the neighbor: the six turns with rests, the reading along z, and what the earlier job saw 310 dt behind the
last of seven cz add. Can gates that never change, with waits that turn the qubit and a faulty pulse behind the cz, feign the result?

| Law, chi squared (degrees of freedom) | 118 in 0 | 118 in 1 | the gates then add |
|---|---:|---:|---:|
| gates never change, waits turn, the pulse is off its axis by up to 0.3 rad | 35 to 61 (5) | 9.9 (5) | 0 |
| the same, with any axis | 22 (5) | 9.9 (5) | 0 |
| gates change, waits turn, the pulse is off its axis | 9.3 (3) | 3.7 to 3.8 (3) | 0.53 to 0.61 and 0.22 rad |
| gates change, waits turn, the frequency is off for a few dt | 3.7 to 4.4 (2) | 3.8 (2) | 0.43 to 0.54 and 0.19 rad |

So the change of the gate is needed with 118 in 0, and its size there depends on the law, 0.43 to 0.61 rad beside the 0.37 of the rule. With 118 in 1 alone a rival without it is not excluded. A shift that fades within about 1 dt cannot be told from a change of
the gate, as the case states.

In the row of seven cz the pulse that reads the qubit also starts as the last cz ends. A fault of that one pulse would feign the whole effect. This job cannot exclude it; the earlier one does: there 310 dt behind the last of seven cz added
-0.04 ± 0.03 and -0.01 ± 0.03 rad.

The waits as computed are negative in all four cells of 109, 70 and 310 dt in both states, -0.034 ± 0.008 rad together. So they are at 67, where no pulse disturbs, -0.038 ± 0.009. The method thus has an offset of that size that nothing here explains. It is a
tenth of the effect at 109 with 118 in 0 and a fifth with 118 in 1.

## What the pulses do at 151

Read after the verdict, by [pulses.py](../../../docs/evidence/kingston-cz-rest/pulses.py) and `causes.py`, and so exploratory.

- **It is no chance.** The pair at the start adds 0.23 to 0.42 rad in each of the four passes with 138 in 0, and 0.22 to 0.37 with it in 1.
- **It needs the cz.** Without the cz the same pulses and waits turn the qubit as the plain waits do, within 0.01 rad in both states.
- **It needs the place right behind the cz.** The same pair 294 dt later, next to the following cz, adds 0.00 and -0.01 rad.
- **At 109 there is little of it,** 0.08 and 0.03 rad, and none at 53 and 67.
- **It may shrink during the 12 s of the job.** The last two passes show 0.15 ± 0.06 and 0.13 ± 0.06 rad less than the first two, 3.2 errors together, picked after a look at the passes. The rule watches the parts for drift and not this change.

**What makes it is open, with a lead.** The same fits at 151:

| Law, chi squared (degrees of freedom) | 138 in 0 | 138 in 1 | gates add | waits add |
|---|---:|---:|---:|---:|
| the axis of a pulse that starts as a cz ends is off by 0.03 to 0.04 rad in the plane | 0.9 to 1.7 (3) | 2.8 to 2.9 (3) | 0.08 to 0.15, 0.00 | 0.39 to 0.45, 0.31 |
| the same, and the sx that reads a row is off too | 6.9 to 8.1 (3) | 2.8 to 2.9 (3) | 0.06 to 0.19, 0.03 | 0.39 to 0.53, 0.31 |
| the frequency is off for some dt behind the cz | 9.9 to 14.7 (2) | 6.5 to 7.2 (2) | no sense | no sense |

The third law gets that near only with a fast and a slow turn of 1 to 9 rad a gate that cancel each other. It has many minima, and these are the best of 33 starts. So the axis is the likelier cause at 151. Three things keep it a lead: it was picked after a look at the data; it rests on z and on a reading of another day; and at 109
with 118 in 0 the same law fits poorly, 9.3 for 3 degrees, where a small fading shift fits. If the axis is off for an x it should be off for the sx too, and that fits worse. A pulse that merely turns too far is out: it acts on the turn about z in second order only.

**The parts at 151 are unknown, not just uncertain.** The rule's formulas give 0.48 and 0.22 rad for the gates, 0.06 and 0.10 for the waits. The law with the axis nearly swaps them.

## Time that other gates fill

In "filled" the 34 dt between two cz with 138 hold two cz of the center itself with its other neighbors, both in 0, and gates of those neighbors' outer partners. Seven cz with the target then turn the center by this much more than a row does, with the turn of the
filling gates alone taken off, each ± 0.03:

| Neighbor in | 109 | 151 | 53 | 67 |
|---|---:|---:|---:|---:|
| 0 | 0.08 | -0.15 | -0.19 | -0.07 |
| 1 | -0.10 | -0.20 | -0.18 | -0.08 |

That is no rest of the kind that adds 0.38 and 0.16 rad at 151 in 70 idle dt. It does not show that the 34 dt fail to rest the gate: the filling gates of the center also stand apart once the target gate comes between them, and they
have phases of their own that change with that. The number holds both, and the design cannot part them.

## The predictions

| Prediction | Outcome |
|---|---|
| 1. 109 reads "gates, fast" (0.7) | holds |
| 2. 151 reads "both" (0.35), a form of "gates" (0.3), "waits" (0.2), or no parts (0.15) | the least likely of the four |
| 3. The pulses add less than 0.12 rad at both (0.8); neither tips (0.9) | the first **fails** at 151 and holds at 109; neither tips |
| 4. 310 dt add 0.44 ± 0.10 at 151 and 0.31 ± 0.10 at 109, means of the states (0.7) | holds: 0.43 and 0.25 |
| 5. 53 "nothing added" (0.8), 67 "void" (0.9) | the first holds; the second **fails**: 66 held its 1 this time |

## What it changes

- **109-118:** the turn of a cz depends on whether the gate before it followed at once. A compiler that corrects it needs to know the rest before the gate, and at least two values. An rz takes off only the mean of the two states of 118; the
  other half, about ± 0.09 rad over seven gates, is a phase between the two qubits. Turning the waits round with pulses leaves this change of the gate as it is.
- **151-138:** no repair yet. Pulses that turn the waits round should not start in the instant a cz ends; right before the next cz they do no harm.
- On this machine a pulse that follows a cz at once needs a control of its own where a phase matters. One coupler of four shows the effect clearly.

**Next check, for a case of its own.** At 151: the first pulse 0 to 120 dt behind the cz, the second at the end of the wait. At 109: rests of 8, 17, 34 and 70 dt. The [case](../../../docs/evidence/kingston-cz-settling/case.md) holds both.

**Corrected on 2026-12-31.** This place said that the gap between two pulses tells an axis that is off from a frequency that is off. It does not. Both enter by the phase of the qubit against its drive at the time of each pulse, so pairs of short pulses cannot part them. Plain rests see what the frequency adds plus what the gate changes,
and no axis of a pulse. The laws fitted above differ in how that phase runs with time, and "axis" there means a step that is over when the second pulse starts.

## Checks

- Every circuit lasted its planned length plus one number, 2245 dt. In all 112 circuits with rests and cz the machine played the seven cz, the waits and the pulses of the four centers where the design has them.
- `pulses.py` shares no code with the rule and reads the single shots: its parts agree with the rule to 0.0001 rad.
- The planted angle came back within 0.002 rad at 151 and 0.0043 at 109; the readout moved by at most 0.013 between passes, the parts by at most 0.12 rad between pairs of passes, against a bound of 0.3.
- No bit depends on the same bit in the shot before: eight comparisons, the greatest at 1.5 errors.
- A first plan at 06:10Z found only three of the four stars and was refused by the check. Nothing was sent, and the plan is not kept. The plan that was sent holds all four.

## Limits

One job, two couplers with an effect. "gates" says where the turn is made and names no mechanism: overlap of pulses and a coupler that settles both read so. With 118 in 1 the sum of both parts, 0.14, is under the bound of 0.15, and the state counts by
its gates alone. The rests at 109 with 118 in 1 add 0.09 rad less than on 2026-12-30, 2.2 errors. Only 70 and 310 dt were tried, so whether the gate at 109 comes back in a step or by degrees within 70 dt is open. Seven pairs of pulses do not tell an effect of each from one of
the first or last. The other limits stand in the case.

`"$PYTHON" scripts/kernel_cz_rest_rule.py RUN --check RUN/cz_rest.json` and `pulses.py --check` recompute the readings; `causes.py` takes four minutes on six processes and has no gate. The [record of the readers](../../../docs/archive/reviews/kingston-cz-rest-case/README.md) lists what they changed.
