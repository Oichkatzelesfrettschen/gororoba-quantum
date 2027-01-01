# Case: how the phase settles behind a cz at 151, and how long a rest brings the gate back at 109

**Not approved. No job is sent.** Follows the [job of 2026-12-31](../../../results/live/2026-12-31T061727.093428Z/RESULT.md).

## Question

On ibm_kingston, two things about seven cz with waits between them are open (1 dt is 4 ns):

1. **151 with 138.** A pair of pulses right behind each cz, which should change nothing, adds 0.32 and 0.29 rad, with the neighbor in 0 and in 1. How long does a pulse have to wait behind a cz until its place no longer matters?
2. **109 with 118.** A rest of 70 dt behind each cz already brings 0.94 of the change of the gate that 310 dt bring. How short a rest does it?

A compiler that places echo pulses, or corrects the phase of a cz, needs both numbers. Neither names a mechanism.

## What pulses can tell, and what they cannot

Three things may change behind a cz: the frequency of the qubit, which turns it by S(t); the axis of its pulses, off by α(t); and the next gate, which turns by g(R) more after a rest R. This job measures two combinations of them.

- **Pulses see ψ = S - α,** the phase of the qubit against its own drive. A short x turns ψ into -ψ. So x at t1 and its inverse at t2 add 2(ψ(t1) - ψ(t2)) to the turn of a wait, whichever of the two moves.
- **Plain rests see g(R) + S(R)** and no pulse.

**So pairs of short pulses cannot tell an axis from a frequency,** however they are placed. A single pulse in the middle of a wait could, if the frequency were steady: it cancels a steady turn and leaves the axis. Behind a cz the frequency may change with time, and then a single pulse at t reads S(310) - 2ψ(t), again with S(310) known from plain rests only. Plain rests could, if the gate did not change with the rest. It does at 109, and at 151 nobody knows. The report of the last job proposed to part axis and frequency by the gap between two pulses; that was wrong and is corrected there. Pulses of 8 dt show a little more, a lift along z that is second to the effect. It is read here and decides nothing.

So the case measures the curve ψ(t) and does not choose between names for it.

## Design

[`kernel_cz_settling.py`](../../../gororoba_quantum/kernel_cz_settling.py): 130 circuits on the four stars of the last two jobs at once. All four stars play every circuit; 151 is read for the phase and 109 for the gate. 53 with 52 and 67 with 66 stand beside them.

| Kind | Circuits | What it gives |
|---|---:|---|
| plain: 7 cz, the first six followed by 0, 8, 17, 34, 70 or 310 dt | 28 | G(R), what a rest R between the gates adds |
| flip: 7 cz, each followed by 310 dt with x starting 0, 2, 4, 8, 16, 40 or 120 dt behind the cz and its inverse at the end | 32 | D(d) = 2 Σ(ψ(d) - ψ(end)), summed over the seven waits |
| early: the same with both pulses at once behind the cz | 6 | a test of the picture |
| each of these without the cz | 56 | the turn by waits and pulses at rest, taken off pair by pair |
| start and planted rz(1) | 6 | the zero, sign and size of the reading |
| legs: the other four couplers of each star, seven times | 2 | nothing for a verdict; the planner places a star only by couplers that some circuit plays |

**The reading pulse is always rested.** Behind the last cz of any kind every circuit waits 310 dt. In the last job the row of seven cz was read by a pulse that started as the last cz ended, the very place under test.

**The picture can fail.** If pulses only read ψ where they stand, "early" adds D(0) - D(8). The misfit is the difference. In the model it is under 0.01 rad for every fitted law, with pulses of 8 dt and relaxation.

Every circuit runs four times with 1,024 shots, in one order, twice in the reversed order, and in the first order again; each pass has its own readout in its middle. Circuits that are taken off each other last equally long. The check before the send holds the plan to the
written order, delays and lengths. The machine takes delays in steps of 1 dt and nothing shorter than 2.

## Reading, fixed before the run

[`kernel_cz_settling_rule.py`](../../../scripts/kernel_cz_settling_rule.py). First, for both questions: **void**, **drifts** and **tips** as in the last case, with 0.4 rad for the drift between passes, of D(0), D(8), the pair and G(310).

| Phase, at 151 | Condition |
|---|---|
| not additive | the misfit exceeds 0.25 rad in a state: pulses do more than read a phase, and D is no curve of it |
| flat | no D reaches 0.2 rad |
| front by a | in a state, D grows by 0.2 rad or more away from its value at 0; a is the first start with 0.8 of that. Each state is read alone, so the verdict can name two starts, or "in one state". Else "no front" |
| settled by b | the first start from which no D reaches 0.2 rad in either state, which is 0.014 rad for each cz. Else "not settled". If 0.2 less or more one error of 0.04 names another start, both stand: "settled by 40 or 120" |

**"Gate" means all that a rest adds and no pulse sees.** That includes a phase that the qubit picks up in the first 4 dt behind a cz. To a compiler the two are one: a cz that is followed at once, and one that is not. So "back by 8" says that the change is there after 8 dt, not that the gate made it.

| Gate, at 109 | Condition |
|---|---|
| phase moves | some D reaches 0.2 rad: G may then hold much of the turns of the waits |
| nothing added | 310 dt add less than 0.15 rad in both states |
| uneven | neither b + g(1 - exp(-R/t)) nor one step at a rest of the sweep meets the twelve turns: chi squared above 26 for 7 degrees of freedom |
| back by R | the first rest of the sweep that is no shorter than t80, where a law reaches 0.8 of its value at 310 dt. Every law within 1 of the least chi squared, step or exponential, names its rest, and all of them stand: "back by 8 or 17" |

**What the waits add to G.** If the frequency makes D, six waits of R add (6/14)(D(R) - D(0)) to G(R). With D just under its bound at both ends that is 0.17 rad, as much as the whole of G with 118 in 1. If the axis makes D, they add nothing. Neither can be excluded, so the fit is made with and without that share, and the verdict names the rests of both.

Scatter in 200 drawn jobs, from the simulation record: 0.036 rad for D, 0.035 for G, 0.05 for the misfit and for a difference of D summed over both states, 0.075 for a reading of two passes less the other two, 0.017 along z. t80 scatters by 2 dt where it is 13, and by 9 where it is 52.

## Prediction

At 151:

1. A repeat: the pair adds 0.32 and 0.29 rad again, each within 0.10 (0.65).
2. **The test of the picture:** the misfit stays under 0.15 rad in both states (0.85).
3. **D(8) is larger than D(0)**: -0.44 and -0.49 against -0.12 and -0.20, each within 0.12 (0.6). D(0) is a repeat; D(8) is new and follows from the last job by the picture alone, without a fit. A first pulse that waits 8 dt makes the change larger, not smaller.
4. The front is over by 2 dt (0.45), by 4 (0.2), by 8 (0.15); no front (0.1); a verdict that reads no curve (0.1). Where a verdict names two starts, the later counts here and below.
5. It settles by 120 dt (0.55), by 40 (0.25), by less (0.05), or not (0.1); no curve read (0.05).

At 109:

6. The phase is flat (0.8).
7. What a rest adds is there by 8 dt (0.2), 17 (0.35), 34 (0.25), 70 (0.1), 310 (0.02); no rest is named (0.08).

Beside them: 53 reads "flat" and "nothing added" (0.75). 67 has no forecast: its neighbor lost its 1 in the job of 2026-12-30 and held it in that of 2026-12-31.

Only 2 can refute the picture of pulses that read a phase, and only 6 the last report's reading of 109. 4, 5 and 7 measure; any outcome fits the picture. 1 and 3 can also fail because the machine changed; the misfit tells the two cases apart.

## Power

[simulation.json](simulation.json), 200 drawn jobs for each of 30 planted faults, with the readings expected of each.

- **Phase:** the right starts are named in 0.995 to 1.00 of the jobs, and in 0.965 under the cubic drift below. A front that ends at once reads "by 2"; one that fades in 2 dt reads "by 2" or "by 4", one that fades in 5 dt "by 4" or "by 8". A front in one state is found beside an opposite change in the other.
- **Gate:** the right rest is among those named in 0.99 to 1.00 of the jobs for one time of recovery, a step, and an overshoot of 0.3 that fades in 40 dt. It stands alone in 0.53 to 1.00; else a neighbor in the sweep stands beside it.
- **A steady error rarely makes a front, and can hide a small one.** With errors of 0.04 rad, drawn for each start alone, a front appears in 0.0013 of 20,000 curves without one. A real change of 0.2 rad reads "no front" in 0.28, one of 0.25 in 0.06, one of 0.3 in 0.005. So "no front" excludes a change of 0.3 rad, not one of 0.2. A drift is no steady error: the cubic one below makes a front in 0.025 of the jobs at a site without one, and "drifts" stays silent there.
- **Blind spot:** a gate that comes back by half in 4 dt and by half in 100 dt needs more than 70 dt for 0.8. The rule names 310 or "uneven" in 0.22 of the jobs, and mostly 17 to 70. The errors do not tell two times from one, so "back by R" holds only for a gate that comes back with one time. The result says so, and reports the turn at each rest beside the verdict.
- **Waits near the bound,** 0.08 rad in all: "phase moves" in a fifth of the jobs. That counts as right in the record, but it is safety and not power.
- **Drift that is not linear.** 25 kHz more at both ends of the job reads "drifts" always. 15 kHz of cubic drift at the ends reads "drifts" in 0.64, is withheld otherwise in 0.23, and names a wrong rest alone in 0.005. The job lasts 1.7 times as long as the last one. If the machine drifts by the same law in time, a quadratic part is 2.9 times as large at the ends and a cubic one 5 times.
- The planted laws for 151 meet both values of prediction 3. A law with two opposed shifts, which the last report also fitted, reads "tips" here.

The [tests](../../../tests/test_kernel_cz_settling.py) take D, G and the misfit back from Qiskit's state vector, and hold each pulse to its place.

## Limits

- One job, one calibration, two couplers.
- An axis and a frequency are not told apart, as shown above. Neither is a cause within the 8 dt that a pulse lasts: a start at d reads ψ near d + 4 dt, weighted by the pulse.
- D is a sum over seven waits. It does not show whether each cz does the same.
- 0 dt between the gates is a row with no rest; 8 dt are too short for a pair, so G below 16 dt has no split into gates and waits. "phase moves" guards that at 109. At 151 no part of the gate is named.
- "back by" assumes one time for both states and a law that saturates or steps. "uneven" catches a gross misfit only; see the blind spot above.
- D(120) against 0.2 rad is not zero. A slow rest of the phase up to that size passes as settled.
- The reading of G at 109 with 118 in 1 is small, 0.14 to 0.23 rad in the last two jobs; the fit leans on the other state.
- The waits at 109 read -0.034 ± 0.008 rad in the last job, which nothing explains. In the model it changes the rest that is named in 0.03 of the jobs. What six waits add in the first 4 dt is read by no pulse and stays in G. The share that is taken off is exact for a steady frequency; for one that changes within the wait it rests on the curve between the starts that are played.
- The simulation takes one gate length and median lifetimes for every site.
- The service gives no time for a circuit; the order of play is an assumption. Other limits of the readout, the neighbor and the drift stand in the [last case](../../../results/live/2026-12-31T012729.745837Z/CASE.md).
- The bounds were set with the last job in view.
- A star whose cz last 17 dt idles 21 dt more in a circuit without cz than in its match, since both are as long as the star of 151 needs. That is 0.01 rad at 20 kHz, the same at every rest.

## Price

528 circuits of 1,024 shots: **22.6 s** for the compiled plan by the constants of the check. They gave 13.2 s for a job that was charged 14, so 24 s are likely; the ceiling is 30 s. The account has 239 of 600 s left (read 2026-12-31T23:27Z). The Open Plan is free of charge.

## Seeds

Entries of the ANU draw `draw-2026-12-25T163723Z.json`: 979 for the order, 980 for the simulation, 981 for the tests, 982 and 983 for the transpiler and the simulator of the plan.

## Commands

After approval, from the repository root with `GOROROBA_IBM_ACCOUNT` empty and `PYTHON` exported:

```sh
sh scripts/approved_run.sh --attempts 1 --check '"$PYTHON" ../scripts/kernel_echo_frames_check.py --family kernel_cz_settling' -- \
  --out ../results/live --groups kernel_cz_settling --backends ibm_kingston \
  --shots 1024 --seeds 1 \
  --rep-delay 0.00002 --max-replicas 4 --no-isolated-reference \
  --exclude-qubits ibm_kingston:0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,34,35,36,37,38,40,41,42,43,44,45,46,48,49,50,51,56,58,59,60,61,62,63,64,65,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,112,113,114,115,116,117,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,139,140,141,142,143,144,145,146,147,148,154,155 \
  --max-execution-seconds 30 --max-total-execution-seconds 30 --reserve-seconds 60 \
  --model-shots 1024 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#982 \
  --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#983
```

```sh
"$PYTHON" scripts/kernel_cz_settling_rule.py results/live/RUN --out results/live/RUN/cz_settling.json
```
