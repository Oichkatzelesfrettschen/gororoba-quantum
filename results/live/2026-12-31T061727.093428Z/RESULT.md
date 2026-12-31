# A rest behind a cz: at 109 it changes the gate, at 151 the pulses that should tell act themselves

**Verdicts by the rule fixed before the run: 109 with 118 "gates, fast"; 151 with 138 "pulses disturb".** The [case](../2026-12-31T012729.745837Z/CASE.md) asked whether the
turn that a rest behind each of seven cz adds is made during the rest or by gates that turn another angle once they are rested. One job, 296 circuits of 1,024 shots, 14 s
charged, sent once on the owner's approval of 2026-12-31.

- **109: the gate.** Rested gates turn the qubit further by 0.37 and 0.18 rad in all, with 118 in 0 and in 1. The waits give -0.01 and -0.04. A rest of 70 dt, 0.28 us, brings 0.94 of what 310 dt bring.
- **151: open.** The rest adds 0.54 and 0.32 rad, as in the earlier job. But a pair of pulses right behind each cz, which should change nothing, adds another 0.32 and 0.29 rad. The rule then reads no parts.

## The readings

Turns in rad by seven cz, less those of the same waits and pulses without them; errors of the shots. All but the last three columns enter the rule.

| Center, neighbor in | seven in a row | 310 dt add | gates | waits | pair at the start adds | pair at the end adds | 70 dt add | 310 dt added on 2026-12-30 | 70 dt added on 2026-12-30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 109-118, 0 | -0.23 | 0.36 ± 0.03 | **0.37** ± 0.03 | -0.01 ± 0.02 | 0.08 ± 0.03 | -0.07 ± 0.03 | 0.30 ± 0.03 | 0.39 ± 0.03 | 0.35 ± 0.03 |
| 109-118, 1 | -0.12 | 0.14 ± 0.03 | **0.18** ± 0.03 | -0.04 ± 0.02 | 0.03 ± 0.03 | 0.06 ± 0.03 | 0.13 ± 0.03 | 0.23 ± 0.03 | 0.22 ± 0.03 |
| 151-138, 0 | 0.94 | 0.54 ± 0.03 | not read | not read | **0.32** ± 0.03 | 0.00 ± 0.03 | 0.38 ± 0.03 | 0.58 ± 0.03 | 0.37 ± 0.02 |
| 151-138, 1 | 0.76 | 0.32 ± 0.03 | not read | not read | **0.29** ± 0.03 | -0.01 ± 0.03 | 0.16 ± 0.03 | 0.29 ± 0.03 | 0.14 ± 0.02 |
| 53-52, 0 | -0.04 | 0.00 ± 0.04 | -0.01 ± 0.03 | 0.01 ± 0.02 | -0.03 ± 0.04 | 0.01 ± 0.04 | -0.07 ± 0.04 | -0.03 ± 0.03 | -0.04 ± 0.03 |
| 53-52, 1 | -0.05 | -0.09 ± 0.04 | -0.05 ± 0.03 | -0.05 ± 0.02 | 0.01 ± 0.04 | 0.04 ± 0.04 | -0.07 ± 0.03 | -0.05 ± 0.03 | 0.00 ± 0.03 |
| 67-66, 0 | -0.05 | 0.02 ± 0.03 | 0.04 ± 0.03 | -0.02 ± 0.02 | -0.04 ± 0.04 | -0.05 ± 0.04 | -0.06 ± 0.03 | void | void |
| 67-66, 1 | -0.06 | -0.04 ± 0.03 | -0.01 ± 0.03 | -0.03 ± 0.02 | 0.02 ± 0.04 | -0.01 ± 0.04 | -0.06 ± 0.03 | void | void |

53 and 67 read "nothing added". 66 keeps its 1 in 0.83 of the shots, where it kept 0.54 on 2026-12-30.

## What the pulses do at 151

Read after the verdict, by [pulses.py](../../../docs/evidence/kingston-cz-rest/pulses.py), and so exploratory.

- **It is no chance and no drift.** The pair at the start adds 0.23 to 0.42 rad in each of the four passes with 138 in 0, and 0.22 to 0.37 with it in 1.
- **It needs the cz.** Without the cz the same pulses and waits turn the qubit as the plain waits do, within 0.01 rad in both states.
- **It needs the place right behind the cz.** The same pair 294 dt later, next to the following cz, adds 0.00 and -0.01 rad.
- **At 109 there is little of it:** 0.08 and 0.03 rad.

Two readings fit. A pulse that starts in the instant a cz ends may turn by another angle or about another axis, by about 0.04 rad a gate. Or the frequency of the qubit is still off for the first few dt behind the cz:
the pair then reverses the shift between its two pulses. That takes a turn of -0.02 rad within 8 dt, about 110 kHz, against the direction of the later turn. The job does not tell them apart.

**So the parts at 151 are uncertain by the size of this effect, not by the errors of the shots.** "flip" has one pulse at each of the two places. If all that the pairs add came from
the places where "flip" has a pulse too, the parts would move:

| Neighbor 138 in | gates, as computed | waits, as computed | gates, pairs taken off | waits, pairs taken off |
|---|---:|---:|---:|---:|
| 0 | 0.48 ± 0.03 | 0.06 ± 0.02 | 0.32 ± 0.04 | 0.22 ± 0.02 |
| 1 | 0.22 ± 0.03 | 0.10 ± 0.02 | 0.08 ± 0.04 | 0.24 ± 0.02 |

With 138 in 1 that turns "mostly the gates" into "mostly the waits". Neither pair of columns is a result. At 109 the same step leaves the waits at 0.00 in both states, and the verdict stands.

## Time that other gates fill

Time filled by the gates of the other couplers does not act as a rest. At 151 it changes the turn of seven cz by -0.15 and -0.20 rad, against +0.38 and +0.16 for an idle 70 dt. At 53 it
changes it by -0.20 and -0.18, where idle rests add nothing, at 109 by +0.08 and -0.10, each ± 0.03. The other gates play while the
cz stands apart, so the number holds what they do to the gate as well as the 34 dt between.

## The predictions

| Prediction | Outcome |
|---|---|
| 1. 109 reads "gates, fast" (0.7) | holds |
| 2. 151 reads "both" (0.35), a form of "gates" (0.3), "waits" (0.2), or no parts (0.15) | the least likely of the four |
| 3. The pulses add less than 0.12 rad at both (0.8); neither tips (0.9) | the first **fails** at 151 and holds at 109; neither tips |
| 4. 310 dt add 0.44 ± 0.10 at 151 and 0.31 ± 0.10 at 109, means of the states (0.7) | holds: 0.43 and 0.25 |
| 5. 53 "nothing added" (0.8), 67 "void" (0.9) | the first holds; the second **fails**: 66 held its 1 this time |

## What it changes

- **109-118:** the phase of a cz depends on whether the gate before it followed at once. An rz can take it off only with two angles, told apart by a rest of 0.28 us or less. Echo pulses in the waits do not help there.
- **151-138:** no repair yet. A pulse in the instant after a cz is itself off by about 0.04 rad, so a pair of pulses in every second wait would bring its own error.
- For other cases on this machine: a pulse that follows a cz at once needs a control of its own at each coupler.

**Next check.** The pair at 0, 16, 32 and 70 dt behind each cz, in one wait of 310 dt, with a single pulse at the same places. A shift that fades leaves with the delay by its own law; a fault of the pulse goes by its nearness to the
cz alone. That is about 40 circuits and needs a case and an approval of its own.

## Checks

- Every circuit lasted its planned length plus one number, 2245 dt. In all 112 circuits with rests and cz the machine played the seven cz, the waits and the pulses of the four centers where the design has them.
- `pulses.py` shares no code with the rule and reads the single shots: its parts agree with the rule to 0.0001 rad.
- The planted angle came back within 0.002 rad at 151 and 0.004 at 109; the readout moved by at most 0.013 between passes; the parts moved by at most 0.12 rad between pairs of passes, against a bound of 0.3.
- No reading depends on the shot before it: 16 comparisons over all circuits, the greatest at 2.9 errors.
- The first plan of 2026-12-31T06:10Z was refused by the check, since it had three stars and not four. The plan that was sent held all four.

## Limits

One job, one calibration, two couplers with an effect. "gates" says where the turn is made and names no mechanism: overlap of pulses and a coupler that settles both read so. The verdict at 109 rests on 310 dt; with 118 in 1 the sum of both parts, 0.14, is under the
bound of 0.15, and the state counts by its gates alone. The two rests at 109 with 118 in 1 add 0.09 rad less than on 2026-12-30, 2.2 errors. The other limits stand in the case.

`"$PYTHON" scripts/kernel_cz_rest_rule.py RUN --check RUN/cz_rest.json` and `pulses.py --check` recompute the readings.
