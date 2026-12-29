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

## Open: why the first gates turn more

A line through the two points gives 0.04 rad for a late gate and 0.4 to 0.6 rad that the first gates add once. Two points cannot
test it. Hypotheses, none tested:

- the pulse of the coupler settles over the first gates of a row;
- an error that does not commute with the cz, whose turn swings with the number of gates;
- a shift of the frequency that starts with the gates and fades.

The job of 2026-12-27 shows equal angles at 53-39 (within one error), so the method does not make the effect. **Next check:** the same
coupler with 2, 4, 6, 8, 12, 16 and 24 cz, and 4 cz apart by a wait. It needs a case and an approval of its own.

## Limits

One job and one calibration (2026-12-29T12:38:42-08:00). The gates stand in a row with idle neighbors. A phase of qubit 138 is not read.

`"$PYTHON" scripts/kernel_cz_phase_rule.py RUN --check RUN/cz_phase.json` and
`"$PYTHON" docs/evidence/kingston-cz-phase/linearity.py --check` recompute the readings.
