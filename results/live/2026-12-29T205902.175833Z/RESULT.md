# A phase is there at qubits 151 and 138, and it is not the same at every cz

**Verdict by the rule fixed before the run: found.** The [case](../2026-12-29T203030.559833Z/CASE.md) asked whether the cz of
qubits 151 and 138 of ibm_kingston turns qubit 151 by the 0.12 rad that a search of the jobs of 2026-11-30 had chosen. Sixteen cz
turn it by +0.0770 ± 0.0011 rad each in the mean, with the sign of the search. One job, 44 circuits of 4,096 shots,
8 s charged, sent on the owner's approval of 2026-12-29.

**The rule took for granted that every cz adds the same angle, and here that fails.** After 4 cz the qubit has turned by
0.76 and 0.57 rad (neighbor in 0 and in 1), after 16 by 1.27 and 1.14. Equal angles would give 3.0 and 2.3. The
difference is 20 and 13 standard errors. So 0.077 rad is a mean over 16 gates in a row and not the phase of one gate.
This was read after the verdict ([linearity.py](../../../docs/evidence/kingston-cz-phase/linearity.py)); neither the case nor its three
reviews asked for it.

## All nine couplers

| Center | Neighbor | Z phase, mean of 16 cz, rad | ZZ phase | Equal angles at 4 and 16? | Stated error of the cz |
|---:|---:|---:|---:|---|---:|
| **151** | **138** | **+0.077** | +0.003 | **no, 20 and 13 errors off** | 0.0015 |
| 151 | 150 | -0.010 | -0.010 | yes | 0.0042 |
| 151 | 152 | +0.028 | -0.006 | yes | 0.0014 |
| 53 | 39 | -0.014 | -0.006 | yes | 0.0012 |
| **53** | **52** | **+0.085** | 0.000 | nearly, 3 errors off | 0.0013 |
| 53 | 54 | -0.006 | -0.005 | yes | 0.0013 |
| 109 | 108 | -0.008 | -0.003 | yes | 0.0015 |
| 109 | 110 | +0.003 | +0.002 | yes, one reading 2.5 errors off | 0.0021 |
| 109 | 118 | -0.030 | -0.013 | yes | 0.0022 |

Errors are 0.001 rad, from shots alone. The planted angle returns within 0.0013 rad at all three centers.

## The predictions

| Prediction | Outcome |
|---|---|
| The lead: found, at 0.12 rad | found, at 0.077 in the mean of 16 gates; the size of one gate is open |
| The case: at most 0.087 rad in size | holds in the letter. What it stood for, that the lead does not hold, is wrong |
| The planted angle within 0.003 rad at all centers | holds |
| 109-108 within 0.02 rad of zero | holds |
| 53-39 at most 0.08 rad | holds: the -0.14 rad of 2026-12-27 is gone |

## What it means

- **The search of November pointed at a coupler that errs a month later.** It named the qubit, the coupler and the sign. Whether the
  size agrees depends on where in a row of gates a kernel circuit stands.
- **The phase of a coupler does not last.** 53-39 went from -0.14 to -0.01 rad in two days and some calibrations, and its
  neighbor 53-52 now has +0.09. A correction has to be measured in the calibration that it serves.
- **The stated error does not show such a phase.** At 53-52 the phase alone costs 0.0015 at 0.085 rad, above the whole stated error
  of 0.0013.
- **No correction by rz(-z_gate) at 151-138 follows yet**, against the table of the case, since the angle for a single gate
  lies anywhere from 0.04 to 0.19 rad.

## What the readings that the rule did not use say

All read after the verdict, and the first two after the phases and lengths had been seen
([unused.py](../../../docs/evidence/kingston-cz-phase/unused.py), [split.py](../../../docs/evidence/kingston-cz-phase/split.py),
[predictions](../../../docs/evidence/kingston-cz-phase/PREDICTION_unused.md)). Three of the numbers were computed a second time by separate code.

- **No miscount of whole turns explains 151-138.** Split into a part of every gate and a part that comes once, the turn has
  0.59 ± 0.03 and 0.38 ± 0.03 rad that come once. A wrong turn at 4 or at 16 moves that part by 2 pi/3 or a multiple, so
  no count brings it to zero. At 53-52 it is 0.09 at 3 errors in both states of 52; elsewhere within 2.5 errors of zero.
- **No single gate, repeated, makes it, whatever its error.** The best rotation about any axis, applied 4 and 16 times to a
  qubit apart from all else, misses x and y at 151-138 by a chi squared of 97 and 104, with five free numbers for four readings. At
  53-39 it is 0, at 53-52 about 6. This refutes the hypothesis of an error that does not commute with the cz, as long as
  every gate is the same and the qubit is isolated.
- **The signal is not lost there.** The length after 16 cz over that after 4 is 1.01 and 1.02, in the range of the others (0.95 to
  1.05). All couplers lose 0.02 to 0.08 of it once, a wait of 1.28 us without a gate as much. That loss has no name.
- **Shots dropped for the neighbor.** Prediction refuted: with the neighbor in 1 their share rises by more than 0.01 at five couplers. The
  wait does the same at four of them, as a decay of the neighbor would. **109-110 stands out:** 0.017 more after 16 cz than after the
  longer wait, 6 errors. Nothing of the kind at 151-138. The phase of the dropped shots differs nowhere, with few shots to tell.
- **Neighbors beside the gate** stay in 0 (largest change 0.009, 3 errors, one of 72). They were never in a
  superposition, so a phase on them would not show.
- **No drift:** the circuits of 151-138 lie at places 3 to 36 of 44, and nothing follows the order.
- **The shot before leaves no trace.** The raw shots are kept in order, and the machine resets the qubits before each. Split by what
  151 read in the shot before, its phase after 4 or 16 cz differs by at most 1.3 errors; over the 18 splits by five qubits that read
  both values often enough, by at most 1.8. The two halves of the shots agree within 0.8 in angle and 0.9 in length
  ([shots.py](../../../docs/evidence/kingston-cz-phase/shots.py)).
- **What the machine played.** Its schedule shows the cz of a row back to back at all nine couplers. The first cz begins in the instant
  the preparing pulse ends, and the reading pulse in the instant the last cz ends. "First gate of a row" and "gate right after a
  pulse" are therefore one and the same in these circuits, at every coupler.
- **At rest** 53 is 19.5 ± 3 kHz off, 151 and 109 within 5 kHz. The job of 2026-12-27 played no wait, so whether 53 moved when
  the phase of 53-39 went cannot be told.

## Open: why the first gates turn more

A line through the two points gives 0.04 rad for a late gate. What stays, untested:

- the pulse of the coupler settles over the first gates of a row;
- a shift of the frequency that starts with the gates and fades;
- the pulse just before the first gate, or the one just after the last, adds a turn when it touches a cz;
- an exchange with something outside the qubit, such as a defect or a third level.

**Next check:** the counts 1, 2, 3, 4, 5, 7, 10 and 16 with the third axis, seven gates apart by a wait, a wait before the first gate, qubit 138 in the superposition, and
gates of the neighbors at the same time. 4 and 16 alone are blind to a pattern that repeats every 2, 3, 4, 6 or 12 gates. It
needs a case and an approval of its own.

## Limits

One job and one calibration (2026-12-29T12:38:42-08:00). The gates stand in a row with idle neighbors. A phase of qubit 138 is not read.

`"$PYTHON" scripts/kernel_cz_phase_rule.py RUN --check RUN/cz_phase.json` and
`"$PYTHON" docs/evidence/kingston-cz-phase/linearity.py --check` recompute the readings.
