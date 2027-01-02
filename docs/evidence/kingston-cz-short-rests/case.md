# Case: what turns 151 back after a short rest behind a cz

**Sent once on 2027-01-01T21:49Z; the [result](../../../results/live/2027-01-01T214928.506292Z/RESULT.md).** Follows the [job of 2027-01-01](../../../results/live/2027-01-01T015934.681689Z/RESULT.md). Read by outside reviewers, whose findings and the answers stand in the [review record](../../archive/reviews/kingston-cz-short-rests-case/README.md).

## Question

On ibm_kingston a rest of 8 dt (32 ns) between seven cz with 138 turns qubit 151 back by 0.71 and 0.53 rad, with 138 in 0 and in 1. A rest of 310 dt turns it forward by 0.47 and 0.24. Nothing foresaw it, and only one rest under 17 dt was played.

1. **What shape has the swing** between 0 and 17 dt: one smooth dip, or several turns?
2. **Where does it sit:** in the qubit, which gathers a phase while it rests, or in the next cz with 138, which plays otherwise after a short rest?
3. **How far back does it reach:** does a gate know only the rest just before it?

A noise model holds none of these effects, so no simulation answers. A compiler needs the second answer: a phase of the qubit goes with the rest, whatever follows; a change of the gate belongs to that gate. Either part can depend on the state of 138, as -0.71 against -0.53 suggests. One rz takes off only the part that is common to both states, so every number is also reported for each.

## What the last job already excludes

- **Loss of signal as the cause.** The mean of 151 in the plane of x and y keeps a length of 0.88 or more in every circuit of the sweep, so the change of its angle is a turn and no artifact of a short mean.
- **Shot noise and drift between passes.** It stands in all four passes and both states.
- **The usual leak of a cz as the main cause,** from both qubits in 1 to a higher level of one. It needs 138 in 1; the swing is larger with 138 in 0. Less of it may add to the state 1.
- **Most of a steady or slow shift of the frequency.** What pulses saw gives 0.1 rad of it. They did not see the first 4 dt.

## Design

[`kernel_cz_short_rests.py`](../../../gororoba_quantum/kernel_cz_short_rests.py): 150 circuits, four passes of 1,024 shots in mirrored order with a readout in each, 608 in all. The circuits that one turn is read from, x and y with and without the cz, stand in a row. The rests of plain that are played with the cz alone take their waits from others elsewhere in the order, so there the mirrored passes alone balance a drift. Four stars of four qubits play them at once: 151 with 138, the subject, 53 with 52, 109 with 118 and 67 with 66. Each wire is pinned to its qubit; the second neighbor is 152, 39, 108 and 57.

| Kind | Rests in dt | What it gives |
|---|---|---|
| plain: 7 cz, six rests between them | 0, 2 to 12 in steps of 1, 14, 17, 24, 34, 310 | the shape; 0, 8, 17, 34 and 310 repeat the last job |
| pairs: every second rest is 310 dt | 8 | half the swing, if a gate knows only its last rest |
| other: cz with 138, a rest R, cz with a second neighbor, 620 - R dt, six times | 0, 8, 310 | the swing, if it is a phase of the qubit; nothing, if it is the next cz with 138 |
| early: two pulses at once behind each cz | 310 | the lift along z that decided the last verdict, and what pulses see of the dip |
| each without the cz with 138 | as above; plain at 0, 8, 17, 34, 310 | the turn of waits, pulses and the second coupler, taken off |

The machine takes delays in steps of 1 dt and none under 2, so a rest of 1 dt is left out. The check before the send compares every wait of every compiled circuit with the case.

**Why "other" parts the two readings.** Let a phase of the qubit grow with the rest and stop when any next gate starts. Then it does not matter which gate that is, and "other" shows the change in full. The cz with 138 follow each other there after 657 dt whatever R is, start to start. So a change of that cz by the time since the last one, however slow, is the same at every R and drops out.

**The swing has two parts, and each is placed alone:** the dip from 0 to 8 dt, and the return from 8 to 310 dt. They may have two causes.

**What "other" cannot tell.** Both words have a double.

- "Qubit": a cz with 138 that disturbs the second coupler, and so the gate behind the rest.
- "Gate": a shift of 151 behind a cz with 138 that runs on through the cz with 152 and is cut off only by the next cz with 138. Then "other" gathers all of it at every rest. Pulses in the last job saw little of such a shift. Seven pairs of pulses show a phase twice each and six waits add it once each, so the waits hold 6/14 of the change of D in [cz_settling.json](../../../results/live/2027-01-01T015934.681689Z/cz_settling.json). D(d) reads at d + 4 dt, the middle of its pulse, and is 0 at 302 dt by its definition. So from 4 to 8 dt the waits hold 0.09 and 0.11 rad of the dip of 0.71 and 0.53, and from 8 dt on 0.14 and 0.15 of the return of 1.18 and 0.77, for 138 in 0 and 1. What falls before 4 dt is not seen. Such a shift can make the return only in small part, and the dip only if nearly all of it falls within the first 4 dt, 16 ns. "Early" reads on the day of the job what falls between 4 and 12 dt, as `pulses_see`; the last job gives -0.14 and -0.11 rad, with what two pulses at once do beside it.

So "gate" means: the turn belongs to two cz with 138 that follow each other closely, and no gate of another coupler brings it out. It does not say that the second of them turns by another angle. For a compiler the two are one only where 151 gets no pulse between those two gates.

**A phase that outlasts the next gate** makes no swing if it has settled within 310 dt, since every cz has at least that time before the readout. At 151 the pulses of the last job read under 0.04 rad in all between 120 and 302 dt. A phase that grows on for longer would turn the qubit steadily with R, not back and forth.

**The outer qubits of the last jobs are left out.** They served the placement alone. One of them, 153, reads a prepared bit wrong in 0.12 of the shots on 2027-01-01, and the planner dropped the star of 151 for it. So the repeat is exact in gates and waits, and differs in that two far qubits of each star are not read.

**The check on z is changed, before the run.** The last one was decided by circuits with both pulses at once, which lifted z by 0.15 at all four centers. No number here uses pulses, so the check now reads plain at four rests and other at one, with the cz. The pulsed circuits are read along z with and without the cz, and that is reported: if the lift stays without the cz, the pulses make it. A tilt at a rest that is not read along z stays unseen.

## Reading, fixed before the run

[`kernel_cz_short_rests_rule.py`](../../../scripts/kernel_cz_short_rests_rule.py). First **void**, **drifts** and **tips** as in the last case, with one change: a mean shorter than 0.5 is void. Drift is judged by each of the three ways to part the four passes in two. Next the swing itself: 8 dt turn back by 0.3 rad or more and lie 0.5 rad or more under 310 dt, in both states. If not, the verdict is **moved to R**, when the deepest rest R up to 34 dt meets both bounds, or **not reproduced**, and it stops there. The record holds the turn at every rest in any case. Else the verdict has these parts:

| Part | Condition |
|---|---|
| slow curve, or fast parts | a quartic meets the 13 rests from 2 to 17 dt, or not: chi squared of both states above 39 with 16 degrees of freedom. A ripple, a dip of 3 dt and a corner all read "fast parts" |
| front by R | the first rest with 0.8 of the deepest turn, for each state |
| dip, and return: in the qubit, in the gate or between | the change in "other" over that in "plain": above 0.75, under 0.25, or between. Each word has the double named above |
| last rest, or longer memory | twice the swing of "pairs" over that of "plain" within 0.2 of 1, or not |

## Prediction

The first set was committed at 6dfa90fbe, before the simulation. Reviews then split the place into dip and return and renamed the shapes; no data existed.

1. The swing is there again at 8 dt in both states (0.75); moved to another rest (0.05); not reproduced (0.1); withheld (0.1). Given that it is there:
2. A slow curve (0.7).
3. The front is over by 2 to 5 dt in a state (0.55), by 6 to 8 (0.35), later (0.1).
4. The dip in the gate (0.55), in the qubit (0.2), between (0.25).
5. The return in the gate (0.5), in the qubit (0.25), between (0.25).
6. Last rest (0.65).

Two more concern no verdict. The lift of the pulsed circuits stays without the cz, above 0.08 with 138 in 0 (0.5). 53 and 67 stay under 0.2 rad at every rest (0.7).

"Not reproduced" refutes the last report's claim of a stable swing. "In the gate" refutes a phase that any next gate ends as the main cause of that part. "In the qubit" refutes a change of the cz with 138, and leaves the second coupler open.

## Power

[simulation.json](simulation.json), 200 drawn jobs for each of 25 planted faults. The qubits live there as short as the check before the send admits, and no longer.

- Dip and return are each placed right in all drawn jobs: both in the gate, both in the qubit, half in each, and one in each. Scatter 0.04 to 0.06 for the dip, 0.03 to 0.04 for the return.
- A front at 2 or 4 dt is named in 1.00 and 0.985, a rest that counts half behind a long one in 1.00. That bound was 0.3 first, which found it in 0.675.
- A swing that is gone, or has a third of its size, reads "not reproduced"; a dip of 2 dt about 5 dt reads "moved to 5".
- **Ripples are seen in part.** With 0.02 rad for each rest they read "fast parts" at periods of 2.5, 4.2 and 6 dt, with 0.01 rad at 4.2 dt. With 0.01 rad they are missed in 0.57 of the jobs at 6 dt and always at 9 dt. A period of 12 dt reads as part of the slow curve. So "slow curve" excludes no ripple of 0.01 rad.
- 15 kHz of drift over the job changes no verdict, be it linear or the same at both ends. A change of the effect itself in the two middle passes is always withheld as "drifts".
- A swing of 0.7 of its size is withheld in 0.13 of the jobs, by the bound of 0.5 rad with 138 in 1.
- A curve without a corner gives a chi squared of 5 to 7 where 16 would be expected, because the rests share the error of the waits; one with a corner at 4 or 8 dt gives 16 to 18 (medians of 60 jobs). So 39 is a cautious bound.

The [tests](../../../tests/test_kernel_cz_short_rests.py) take the place and the size of a planted swing back from Qiskit's state vector, and hold the time between the cz with 138 in "other" to one value.

## Published precedents

Flux pulses on a tunable coupler leave tails, and the phase error of a cz then changes with the number of cz before it ([Li et al. 2024](https://arxiv.org/abs/2410.15041)). That a flux pulse acts by the history of those before it is known for tunable qubits since [Rol et al. 2019](https://arxiv.org/abs/1907.04818). Both devices differ from this one, whose qubits have fixed frequencies and whose pulses are not open to users. They make "gate" plausible and prove nothing here. Both cures shape the pulse, which this service does not offer.

A preprint of 2026-12-30 reads field patterns on 49 qubits of a Google processor by reversing the dynamics ([Li, Rosenberg et al.](https://arxiv.org/abs/2612.48410)). Its field is written into the angles of the gates, and its sensitivity stays under that of uncoupled qubits. So it gives this job no better probe. It interleaves the settings of one fit in time, as the mirrored order here does.

## Limits

- One job, one calibration, one coupler with the effect. The other three stars have no such swing to compare.
- In "other" the second cz stands 612 dt before the next cz with 138 at a rest of 8 dt, 620 at none and 310 at 310. So the dip is placed more cleanly than the return, where a memory of the second cz could enter, or a phase of 151 that still grows between 310 and 612 dt.
- "Gate" and "qubit" name where the turn enters, not its cause. Pulse control, which the service does not give, would be needed for that.
- A second coupler that the cz with 138 disturbs reads as "qubit", as said above.
- Only 151 is read. Whether 138 turns as well is not asked. No higher level is read: the readout has two outcomes.
- The turn of the waits under plain is drawn as a line between five rests. That is exact for a steady frequency.
- At the three other stars, whose cz last 17 dt, a circuit without cz waits 21 dt longer than its match, before the superposition starts. At 151 the two last equally long.
- A ripple with a period of 1 dt, or a whole fraction of it, is invisible in steps of 1 dt; any other one faster than 2 dt shows with a false period. So "fast parts" gives no frequency.
- 152 stands in 0 in every circuit. A coupling of 151 with 152 that the cz leaves behind looks like a phase of 151 alone.
- The sums run over six rests and do not part one from another.
- "Other" lasts 17 us at every rest, against 9 at most for plain. The median T1 and T2 of the device are 274 and 166 us. Relaxation shortens the mean there and widens the error; it does not turn it.
- A strong ripple without a slow swing can pass the two bounds. Then the verdict begins with "fast parts", and its places speak of the ripple at 8 dt alone.

## Price

608 circuits of 1,024 shots: **25.3 s** for the compiled plan by the constants of the check, so about 27 s are likely; the last job was charged 24 s where they gave 22.6. The ceiling is 35 s, so that an error of the estimate does not cut the job off. The account had 215 of 600 s left on 2027-01-01T21:44Z. The Open Plan is free of charge. A plan made on 2027-01-01T21:34Z with the command below, and not sent, was admitted by the check with all four stars. The check also refuses a T1 of 151 under 160 us, a T1 of 138 under 180 us or a T2 of 151 under 90 us, with which the longest circuits could cost the verdict; they stood at 279, 378 and 224. T2 is measured with an echo and "other" has none, so its bound is no guarantee. The last job gives one without an echo: its lengths at 151 over up to 9.2 us, carried on to the 17 us of "other", come to 0.85 to 0.90 by an exponential decay and 0.80 to 0.85 by a Gaussian one, and to 0.70 at the least for two passes alone. The bound is 0.5. At 53 a Gaussian decay gives 0.49 to 0.61, so that star may come back void.

## Approval

The owner, 2027-01-01T19:57Z, asked whether to send this job to ibm_kingston once, with 624 circuits, about 27 s expected and a hard limit of 35 s:

> have `agy` neon high and one of the opencode zen always free do a red team critical adversiarail review of the plan, resolve the findings, you send it once, you read and implement your findings; have the other reviewers run again, resolve, Advisor do one final gigareview: then you submit the job.

The reviews took place as asked; the [record](../../archive/reviews/kingston-cz-short-rests-case/README.md) names each finding. They took off 16 circuits and changed the order: 608 circuits, 25.3 s by the constants where the question had 25.9, and the same limit. The approval covers one send.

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
  --max-execution-seconds 35 --max-total-execution-seconds 35 --reserve-seconds 60 \
  --model-shots 1024 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#986 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#987
```

```sh
"$PYTHON" scripts/kernel_cz_short_rests_rule.py results/live/RUN --out results/live/RUN/cz_short_rests.json
```
