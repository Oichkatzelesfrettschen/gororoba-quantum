# Case: what turns 151 back after a short rest behind a cz

**Not approved. No job is sent.** Follows the [job of 2027-01-01](../../../results/live/2027-01-01T015934.681689Z/RESULT.md).

## Question

On ibm_kingston a rest of 8 dt (32 ns) between seven cz with 138 turns qubit 151 back by 0.71 and 0.53 rad, with 138 in 0 and in 1. A rest of 310 dt turns it forward by 0.47 and 0.24. Nothing foresaw it, and only one rest under 17 dt was played.

1. **What shape has the swing** between 0 and 17 dt: one smooth dip, or several turns?
2. **Where does it sit:** in the qubit, which gathers a phase while it rests, or in the next cz with 138, which plays otherwise after a short rest?
3. **How far back does it reach:** does a gate know only the rest just before it?

A noise model holds none of these effects, so no simulation answers. A compiler needs the second answer: a phase of the qubit can be taken off by one rz for each rest, whatever follows; a change of the gate belongs to that gate.

## What the last job already excludes

- **Loss of signal as the cause.** The mean of 151 in the plane of x and y keeps a length of 0.88 or more in every circuit of the sweep, so the change of its angle is a turn and no artifact of a short mean.
- **Shot noise and drift between passes.** It stands in all four passes and both states.
- **The usual leak of a cz as the main cause,** from both qubits in 1 to a higher level of one. It needs 138 in 1; the swing is larger with 138 in 0. Less of it may add to the state 1.
- **Most of a steady or slow shift of the frequency.** What pulses saw gives 0.1 rad of it. They did not see the first 4 dt.

## Design

[`kernel_cz_short_rests.py`](../../../gororoba_quantum/kernel_cz_short_rests.py): 194 circuits, four passes of 1,024 shots in mirrored order with a readout in each, 784 in all. Four stars of four qubits play them at once: 151 with 138, the subject, 53 with 52, 109 with 118 and 67 with 66. Each wire is pinned to its qubit; the second neighbor is 152, 39, 108 and 57.

| Kind | Rests in dt | What it gives |
|---|---|---|
| plain: 7 cz, six rests between them | 0, 2 to 12 in steps of 1, 14, 17, 24, 34, 310 | the shape; 0, 8, 17, 34 and 310 repeat the last job |
| pairs: every second rest is 310 dt | 0, 4, 8, 17 | half the swing, if a gate knows only its last rest |
| other: cz with 138, a rest, cz with a second neighbor, 310 dt, six times | 0, 4, 8, 17, 310 | the swing, if it is a phase of the qubit; nothing, if it is the next cz with 138 |
| early: two pulses at once behind each cz | 310 | the lift along z that decided the last verdict |
| each without the cz with 138 | as above; plain at 0, 8, 17, 34, 310 | the turn of waits, pulses and the second coupler, taken off |

The machine takes delays in steps of 1 dt and none under 2, so a rest of 1 dt is left out. The check before the send compares every wait of every compiled circuit with the case.

**The outer qubits of the last jobs are left out.** They served the placement alone. One of them, 153, reads a prepared bit wrong in 0.12 of the shots today, and the planner dropped the star of 151 for it. So the repeat is exact in gates and waits, and differs in that two far qubits of each star are not read.

**Why "other" parts the two readings.** Let a phase of the qubit grow with the rest and stop when any next gate starts. Then it does not matter which gate that is, and "other" shows the swing in full. If the cz with 138 plays otherwise because its coupler has not settled, a gate of another coupler does not show it. Two outcomes stay open: a value between, and a second coupler that is itself disturbed by the cz with 138, which would count as "qubit". A phase that runs on through the next gate shows in no kind, since every circuit ends with the same long wait; it cannot make the swing.

**The check on z is changed, before the run.** The last one was decided by circuits with both pulses at once, which lifted z by 0.15 at all four centers. No number here uses pulses, so the check now reads plain and other alone. The pulsed circuits are read along z with and without the cz, and that is reported: if the lift stays without the cz, the pulses make it.

## Reading, fixed before the run

[`kernel_cz_short_rests_rule.py`](../../../scripts/kernel_cz_short_rests_rule.py). First **void**, **drifts** and **tips** as in the last case. Then **not reproduced**: in a state, 8 dt turn back by less than 0.3 rad, or lie less than 0.5 rad under 310 dt. Then the verdict stops there. The record still holds the turn at every rest, and a dip that moved to another rest is reported as exploratory. Else the verdict has four parts:

| Part | Condition |
|---|---|
| ripples, or smooth | no quartic meets the 13 rests from 2 to 17 dt: chi squared of both states above 39 with 16 degrees of freedom |
| front by R | the first rest with 0.8 of the deepest turn, for each state |
| qubit, gate or between | the swing from 310 to 8 dt in "other" over that in "plain": above 0.75, under 0.25, or between |
| last rest, or longer memory | twice the swing of "pairs" over that of "plain" within 0.2 of 1, or not |

## Prediction

Written before the simulation of the rule; four drawn jobs of four faults had been read to see that the code runs.

1. The swing is there again: 8 dt turn back by 0.3 rad or more in both states (0.8). Given that:
2. Smooth (0.75).
3. The front is over by 2 to 5 dt in a state (0.55), by 6 to 8 (0.35), later (0.1).
4. In the gate (0.55), in the qubit (0.2), between (0.25).
5. Last rest (0.65).
6. The lift of the pulsed circuits stays without the cz, above 0.08 with 138 in 0 (0.5).
7. 53 and 67 stay under 0.2 rad at every rest (0.7).

"Not reproduced" refutes the last report's claim of a stable swing. "Gate" refutes a phase of the qubit as its main part and "qubit" a memory of the coupler; each picture can lose.

## Power

[simulation.json](simulation.json), 200 drawn jobs for each of 15 planted faults. The bound on the memory was set at 0.2 after a first simulation found a half memory in 0.675 of the jobs with 0.3; no data existed then.

- The parts planted are named in 0.99 to 1.00 of the jobs for the swing as read, placed in the gate, the qubit or half in each; for a front at 2 or 4 dt; for a rest that counts half behind a long one; and for ripples of 0.01 rad for each rest with periods of 2.5 to 9 dt.
- A swing that is gone, or has a third of its size, reads "not reproduced".
- 10 kHz of linear drift over the job is withheld as "drifts" in about a fifth of the jobs and misread in none. No job so far drifted by that much.
- Scatter: 0.036 rad for G(8), 0.03 for the share of the qubit, 0.045 for that of the pairs. Both shares are ratios and mean nothing without a swing; the verdict stops before them.
- A smooth curve gives a chi squared of 5 to 7 where 16 would be expected, because the rests share the error of the waits. A curve with a sharp corner at 8 dt gives 16. So 39 is a cautious bound.

The [tests](../../../tests/test_kernel_cz_short_rests.py) take the place and the size of a planted swing back from Qiskit's state vector.

## Published precedents

Flux pulses on a tunable coupler leave tails, and the phase error of a cz then changes with the number of cz before it ([Li et al. 2024](https://arxiv.org/abs/2410.15041)). That a flux pulse acts by the history of those before it is known for tunable qubits since [Rol et al. 2019](https://arxiv.org/abs/1907.04818). Both devices differ from this one, whose qubits have fixed frequencies and whose pulses are not open to users. They make "gate" plausible and prove nothing here. Both cures shape the pulse, which this service does not offer.

A preprint of 2026-12-30 reads field patterns on 49 qubits of a Google processor by reversing the dynamics ([Li, Rosenberg et al.](https://arxiv.org/abs/2612.48410)). Its field is written into the angles of the gates, and its sensitivity stays under that of uncoupled qubits. So it gives this job no better probe. It interleaves the settings of one fit in time, as the mirrored order here does.

## Limits

- One job, one calibration, one coupler with the effect.
- "Gate" and "qubit" name where the turn enters, not its cause. Pulse control, which the service does not give, would be needed for that.
- A phase that stops with any next gate and a second coupler that is disturbed by the cz with 138 look alike. The other three stars have no such swing to compare.
- The turn of the waits is drawn as a line between five rests. That is exact for a steady frequency.
- A ripple with a period of 1 dt, or a whole fraction of it, is invisible in steps of 1 dt; any other one faster than 2 dt shows with a false period. So "ripples" gives no frequency by itself.
- A quartic follows a wave as long as the sweep. A ripple of 0.02 rad for each rest with a period of 12 or 16 dt reads "smooth", and so it is meant: "smooth" says one slow swing, not that no wave is there.
- The sums run over six rests and do not part one from another.
- "Other" lasts up to 17 us against 9 for plain. Relaxation shortens the mean there and widens the error; it does not turn it. Both circuits that are taken off each other last equally long.

## Price

784 circuits of 1,024 shots: **31.7 s** for the compiled plan by the constants of the check, so about 33 s are likely; the last job was charged 24 s where they gave 22.6. The ceiling is 40 s, so that an error of the estimate does not cut the job off; the constants met 30 earlier jobs within 0.6 s, and the last one by 1.4. The account had 215 of 600 s left on 2027-01-01T17:41Z. The Open Plan is free of charge. A plan made on 2027-01-01T17:56Z, not sent, was admitted by the check with all four stars.

## Seeds

Entries of the ANU draw `draw-2026-12-25T163723Z.json`: 984 for the order, 985 for the simulation, 986 and 987 for the transpiler and the simulator of the plan.

## Commands

After approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty and `PYTHON` exported:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py --family kernel_cz_short_rests' -- \
  --out ../results/live --groups kernel_cz_short_rests --backends ibm_kingston \
  --shots 1024 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 4 --no-isolated-reference \
  --pin-layout ibm_kingston:151,152,150,138/53,39,54,52/109,108,110,118/67,57,68,66 \
  --exclude-qubits ibm_kingston:0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,40,41,42,43,44,45,46,47,48,49,50,51,55,56,58,59,60,61,62,63,64,65,69,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,111,112,113,114,115,116,117,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,139,140,141,142,143,144,145,146,147,148,149,153,154,155 \
  --max-execution-seconds 40 --max-total-execution-seconds 40 --reserve-seconds 60 \
  --model-shots 1024 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#986 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#987
```

```sh
"$PYTHON" scripts/kernel_cz_short_rests_rule.py results/live/RUN --out results/live/RUN/cz_short_rests.json
```
