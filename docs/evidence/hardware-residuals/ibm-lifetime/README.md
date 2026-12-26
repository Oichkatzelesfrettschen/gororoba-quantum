# Repeated 1 outcomes across consecutive circuits on ibm_kingston

Verdict: **not identifiable from the retained shots under the recorded rule.** The
prediction (`prediction.md`, committed before the outcomes) requires the pairs from the last
circuit of a shot to the first circuit of the next to agree with their class within 3
standard errors. They do not, in either class, so no mechanism is rejected.

## Records

`inventory.json` (`inventory.py`) holds 56 jobs outside the twelve state-preparation runs
of the exploratory read: 44 distinct slots from 0.1 to 32 ms. One job (6 qubits, 97.87 us)
has a slot below 250 us, with arms prep0 and remeasure; no job holds the x_history arm.
The usable spacing is between circuits i and i+1 of one shot.

## Measured slopes (`result.json`, jackknife standard errors, shot noise only)

Class G has a ground-read predecessor, class P a driven one; z is the next ground read.

| Kind, gap | All jobs | Jobs from 2026-11-28 |
| --- | --- | --- |
| G, below 34 us | 0.2533 (0.0011) | 0.3202 (0.0016) |
| G, 34 to 60 us | 0.105 (0.003) | none |
| G, 261 us | 0.012 (0.005) | none |
| P, below 34 us | 0.0129 (0.0001) | 0.0139 (0.0002) |
| P, 261 us | 0.0006 (0.0006) | none |
| Wrap G, below 34 us | 0.160 (0.006) | 0.448 (0.012) |
| Wrap P, below 34 us | -0.011 (0.006) | none |
| Same circuit, next shot | 0.0005 (0.0003) | 0.0012 (0.0006) |

On 357 qubit and run pairs that hold both classes, G is 0.257 and P is 0.016, a difference
of 0.241 (0.001). The same-circuit, other-qubit and shuffled-order controls pass. The wrap
control fails. Exploratory, added after the outcomes: matched on qubit and run, wrap minus
adjacent is 0.10 (0.012) in G on 4 qubit-runs, so composition alone does not explain the G
failure, and -0.016 (0.006) in P on 131, inside 3 standard errors. The cause is open.

## Lifetimes, retest and T1

The fit of one s and one T ends at the 5 us edge of its grid with chi squared 1667 on 4
degrees of freedom (class P), so it gives no T and no comparison with T1 (median
calibration T1 238 to 273 us). Per-qubit slopes show no rank relation with T1 (P: rho
0.06, p 0.51, 112 qubits; G: rho 0.04, p 0.74, 77 qubits). Retest rank correlations of
class P slopes between runs lie from 0.04 to 0.51. Per-qubit lifetimes are not identified.

## What the data leave

All four stay open: level-1 excitation with an imperfect reset, leakage to level 2,
readout excitation, and drift faster than 2 ms. The G to P contrast is the lead a new
acquisition can test: under column-wise order, a ground read of 1 predicts the next far
more strongly than a driven read of 1. That reading is a hypothesis.

## A case that decides it

One circuit per job, so the slot is the gap and each shot holds one measurement. Arms:
ground read; x then read (prepared 1); read then x (x_history). Repetition delays set
gaps of 32, 64, 128 and 256 us. At 32,768 shots per arm and gap the slope of one qubit has
a standard error near 0.006 (at 262,144 shots, 0.002), and 12 jobs hold about 46 s of shot
time. The deciding quantities are:

- the sign of x_history at 32 us: negative for level 1 surviving the reset, positive for a
  level 2 population under a reset that clears level 1 (`synthetic.json`, `arm_covariance`);
- ground against prepared 1 on one qubit: the observed contrast, 0.25 against 0.013, is
  40 standard errors of one qubit at 32,768 shots;
- the decay from 32 to 128 us: from 0.25, a lifetime of 95 us gives 0.091 and one of
  250 us gives 0.170.

The slope of qubit 147 in the one short-slot job is 0.008 (0.006) at 98 us, so a per-qubit
answer there needs the 262,144 shots. No job is planned or approved.

## Replay

Run from the repository root; `inventory.py` loads circuits with Qiskit.

```sh
"$PYTHON" docs/evidence/hardware-residuals/ibm-lifetime/inventory.py --check docs/evidence/hardware-residuals/ibm-lifetime/inventory.json
"$PYTHON" docs/evidence/hardware-residuals/ibm-lifetime/analyze.py --synthetic --check docs/evidence/hardware-residuals/ibm-lifetime/synthetic.json
"$PYTHON" docs/evidence/hardware-residuals/ibm-lifetime/analyze.py --check docs/evidence/hardware-residuals/ibm-lifetime/result.json
```
