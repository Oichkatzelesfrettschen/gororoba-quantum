# Repeated 1 outcomes across consecutive circuits on ibm_kingston

Verdict: **not identifiable from the retained shots under the recorded rule.** The
prediction (`prediction.md`, committed before the outcomes, except that an earlier analysis had
joined two circuits of one of the 56 jobs, see below) requires the pairs from the last
circuit of a shot to the first circuit of the next (wrap) to agree with their class within 3
shot-noise standard errors. They do not, in either class, so no mechanism is rejected.

## Records

`inventory.json` (`inventory.py`) holds 56 jobs outside the twelve state-preparation runs
of the exploratory read (eleven prefixes in `inventory.json`, one of which names two runs): 44 distinct slots, rounded to 1 us, from 0.1 to 32 ms. One job (6 qubits, 97.87 us)
has a slot below 250 us, with arms prep0 and remeasure; no job holds the x_history arm.
The usable spacing is between circuits i and i+1 of one shot.

The adjacency of those circuits is an assumption. IBM documents column-wise execution
within a batch and gives no guarantee that the circuits of separate PUBs run in submission
order or that one job runs as one batch (`docs/notes/ibm_quantum/repetition-rate-execution.md`).
`inventory.py` takes submission order. Another order makes the gaps and the G and P
contrast wrong. A pair counts only when the later circuit is not layered: 398 of the 2,351
circuits are, and pairs that lead into them are left out.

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
of 0.241 (0.001). At 31 us the same-circuit, other-qubit and shuffled-order controls pass; at 261 us the slopes
are near 0 and the other-qubit rule fails in both classes. The wrap
control fails as recorded. The 1 ms floor that `prediction.md` sets for the same-circuit
control entered `analyze.py` after the outcomes: over all slots it reads 0.0005, over slots of
at least 1 ms 0.0005, and it passes either way.

Exploratory, read after the outcomes and resting on no recorded rule:

- The wrap control compares pooled slopes, and two sets of adjacent pairs also differ by more
  than 3 standard errors (G below 34 us, 0.253 on all jobs and 0.320 on the fresh ones, which
  overlap), so its failure does not show that the order is wrong.
- Class P mixes three populations. `classify` calls a read driven when any gate that can move
  the qubit came before it, so an x followed by an x counts as driven although it returns the
  qubit to ground. By the share of ones of the predecessor, the slope is 0.555 (0.003) below
  0.2 (48 pairs, 71 percent of the numerator of P), 0.0041 (0.0001) between 0.2 and 0.8, and
  -0.0064 (0.0006) above 0.8. The slope of P, its fit and the G minus P difference therefore
  measure this mixture.
- Class G rests on few qubits: five qubit-runs hold 41 percent of its denominator, and
  without them its slope is 0.139 (0.001).
- One run, 2026-10-27T204605, was read before: `../ibm/a4_lag1_memory.json` joins its last circuit
  to its first one shot later, against the statement in `prediction.md` that no analysis did.
  It holds 72 percent of the denominator of wrap G. On the jobs from 2026-11-28, without it,
  wrap G still differs from G (0.448 against 0.320), so the control fails there too; wrap P has no pair there.
- The shift of at least 2 ms removes slow drift. On jobs with slots of milliseconds it leaves, and
  can enlarge, lines near 30 and 60 Hz, which `../ibm/REPORT.md` found on this device. In the job
  that weighs most in class G (slot 9.03 ms) neither line alone carries the excess: qubit 58 reads
  0.593 (0.002) between circuits, for which a 60 Hz line would give -0.59 in the same circuit
  one shot later and a 29.7 Hz line 0.13, against a measured 0.0006 (0.0013). The other five
  heaviest qubits read within 2 standard errors of 0 there. A mixture of both lines tuned to cancel stays possible.
- Wrap G is positive (0.160, standard error 0.006) and the same-circuit next shot reads 0.0005,
  as column-wise order predicts. A directional order rule needs fresh records.
- Matched on qubit and run, wrap minus adjacent is 0.10 (0.012) in G on 4 qubit-runs and
  -0.016 (0.006) in P on 131.
- In the one job with two reads per circuit, a first ground read of 1 is followed by a second
  with a conditional slope of 0.47 to 0.77 (`result.json`, `remeasure_within_shot`, 6 qubits).
  That needs no shot-order assumption and speaks against white readout errors as the source of
  most such ones; resonator ring-down between back-to-back reads is a competing explanation.

Intervals are delete-one jackknives over 32 shot blocks, in place of a block bootstrap, so no
random seed enters. The synthetic study plants equal readout errors, one rate for all qubits
and a drift of three cycles per job; unequal errors, unequal qubits and drift faster than
2 ms are untested. The retained bytes come from the pinned interpreter `ci-py3.14.7`.

## Lifetimes, retest and T1

The fit of one s and one T ends at the 5 us edge of its grid with chi squared 1674 on 4
degrees of freedom (class P), so it gives no T and no comparison with T1 (median
calibration T1 238 to 273 us). Per-qubit slopes show no rank relation with T1 (P: rho
0.06, p 0.51, 112 qubits; G: rho 0.04, p 0.74, 77 qubits). Retest rank correlations of
class P slopes between runs lie from 0.04 to 0.51; no run pair reaches the 30 shared qubits the
list needs in class G. Per-qubit lifetimes are not identified.

## What the data leave

Every hypothesis of `prediction.md` stays open: level-1 excitation with an imperfect reset,
leakage to level 2, readout errors alone and drift, slow or fast. The difference between
class G and class P is no lead, since ground-returning reads inside class P give the larger slope.
What remains is that reads near ground on a few qubits, qubit 58 first, are followed by an
excess of ones 31 us later.

## A case that decides it

One circuit per job, so the slot is the gap and each shot holds one measurement. Arms:
ground read; x then read (prepared 1); read then x (x_history). Repetition delays set
gaps of 32, 64, 128 and 256 us, and 12 jobs at 32,768 shots hold about 47 s of slots, repetition delay and circuit together, before the overhead of each job.

The error of one qubit's ground slope is set by its count of ground ones. Near a slope of
0.25, and at the denominator of 777 per 32,768 shots (its ones times the fraction of zeros) that qubit 147 gave in the short-slot job, it is
about 0.016 (0.006 at 262,144 shots); a qubit with fewer ones has a larger error. The
deciding quantities are:

- the sign of x_history at 32 us: negative for level 1 surviving the reset, positive for a
  level 2 population under a reset that clears level 1 (`synthetic.json`, `arm_covariance`);
- ground against prepared 1 on one qubit, each from its own circuit, so no class is mixed;
- the decay from 32 to 128 us, on a qubit whose slope is that large: from 0.25, a lifetime of 95 us gives 0.091 and one of
  250 us gives 0.170, about 5 standard errors apart at 32,768 shots with the 32 us slope
  taken as known, and 3.4 to 4.4 with its own error included.

The sizes above hold for a slope of 0.25. The median qubit-run of class G reads 0.03, so the case
belongs on qubits that carry the excess, such as qubit 58. The pooled slope is no forecast for qubit 147: its consecutive-shot slope at 98 us is
0.008 (0.006). No job is planned or approved.

## Replay

Run from the repository root; `inventory.py` loads circuits with Qiskit.

```sh
"$PYTHON" docs/evidence/hardware-residuals/ibm-lifetime/inventory.py --check docs/evidence/hardware-residuals/ibm-lifetime/inventory.json
"$PYTHON" docs/evidence/hardware-residuals/ibm-lifetime/analyze.py --synthetic --check docs/evidence/hardware-residuals/ibm-lifetime/synthetic.json
"$PYTHON" docs/evidence/hardware-residuals/ibm-lifetime/analyze.py --check docs/evidence/hardware-residuals/ibm-lifetime/result.json
```
