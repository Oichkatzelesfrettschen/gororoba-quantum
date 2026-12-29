# Does a pulse on a neighbor during a gate send QB8 to level 2?

Status: proposal. No job is approved. Each job waits for the owner's approval of the digest of `cases.json`.

## Where the question comes from

After gates of QB8 with QB13, QB8 and the untouched leaf QB9 read wrong together in 0.0044 of the shots when QB8 should end in 0 and hardly when it should end in 1 ([record](../../../../docs/evidence/iqm-garnet-idle-leaf/README.md)). The chip plays each pulse as early as it can, so in those circuits the half turn that brings QB9 back to 0 ran **during the first gate**. QB9 did not wait through the gates.

Open are the timing (does the pulse during the gate do it, or is a leaf that waits in 1 enough?) and the mechanism (is QB8 in level 2, or did its last pulse fail?). The first tells a compiler what to avoid.

## Design

Two jobs of the same 96 circuits in two orders, 5,000 shots each, in four blocks, each second one reversed (`scripts/iqm_idle_neighbor_case.py`). **They are read together, once.** Two stars play at the same time: QB13, QB3, QB8, QB9 around QB8, and QB11, QB17, QB16, QB20 around QB16, as on 2026-12-28. All four qubits go to 1, the center plays one CZ with one leaf, the leaves return to 0 and the center is read.

| Timing | The untouched leaf turns back | The center is read | Circuits a job |
|---|---|---|---:|
| early | during the gate | at once, as in the retained circuits | 12 |
| overlap | during the gate | after all leaves have turned | 48 |
| held | after the gate | after all leaves have turned | 16 |
| wait | as held, with a pause in place of the gate | after all leaves have turned | 20 |

| Reading | Pulses on the center | Center in 2 | Center in 0 | Its first turn 01 fails |
|---|---|---|---|---|
| stay | none | right | wrong | right |
| flip | half turn 01 | wrong | wrong | wrong |
| twice | two half turns 01 | right | wrong | wrong |
| second | half turn 12, then 01 | wrong | right | right |

The table holds for perfect pulses and a level 2 that reads as 1. The wait circuits, with one more reading after the turn 12 alone, give the share m that this turn moves and the share of ones of level 2, and the rule uses both.

## Rule, for each star

C is the covariance of the errors of the center and of the untouched leaf in a circuit. Every contrast is taken less its value after a wait. Its error comes from the shots, scaled by the scatter of the circuits where that is larger; in the retained job the two agree (0.00104 and 0.00097).

- **Pattern** = C(flip) − C(stay). It recurs above 3 errors.
- **Level 2** = C(second) + w C(stay). The weight w comes from the wait circuits and is set so that a center in 0 adds nothing. A center in 2 gives a known multiple of the pattern, about 2 m − 1.
- **First pulse** = C(twice) − C(stay), zero for a center in 2.

| Verdict on the timing | Condition |
|---|---|
| the pulse on the leaf during the gate | recurs in overlap, and held lies below half of overlap by 3 errors |
| a waiting leaf | recurs in overlap and held, and held is not below half; "and more with the pulse" if overlap is above held by 3 errors |
| the reading right after the gate | recurs in early, and overlap lies below half of early by 3 errors |
| the pattern does not recur | early and overlap both lie below 0.002 by 3 errors |

| Verdict on the mechanism | Condition in overlap |
|---|---|
| level 2 | level 2 above 0 by 3 errors, first pulse below 2 of its errors and below the pattern by 3, and level 2 not above the larger of the pattern and its expected value by 3 |
| level 2 or a detuned center | above 0, but one of the others fails |
| not level 2 | below its expected value by 3 errors and not above 0 |

Anything else is undecided. Void if the turn 12 moves less than 0.65.

## Prediction

**On QB8: the pulse on the leaf during the gate, and level 2.** One gate gave as much as sixteen, which a leaf that turns back in the first gate explains and a leaf that waits does not.

**What counts against it.** "A waiting leaf" refutes the timing. "Not level 2" refutes the mechanism. QB16 carries no prediction.

## Power

Share of 400 simulated runs with the whole verdict as planted, at the retained size (0.0045 of the shots), m = 0.78 and a level 2 that reads 1 in 0.93:

| Planted | One job | Both jobs | Both jobs, scatter at its 95% limit |
|---|---:|---:|---:|
| level 2 by the pulse | 0.46 | 0.89 | 0.58 |
| level 2 by the wait | 0.56 | 0.92 | 0.73 |
| level 2 by the pulse, half of it by the wait | 0.04 | 0.58 | 0.13 |
| level 2 by the pulse, beside a center in 0 | 0.28 | 0.83 | 0.52 |
| the first turn fails by the pulse | 0.36 | 0.89 | 0.51 |
| both turns fail by the pulse | 0.35 | 0.90 | 0.50 |
| the first turn fails right after the gate | 0.56 | 0.95 | 0.62 |
| nothing | 0.34 | 0.82 | 0.34 |

A wrong name comes in at most 0.015 of the runs of these rows and of those with m = 0.9 and a level 2 that reads 1 in 0.75. There the full answer is rarer (0.52 for level 2 by the pulse), because such a level 2 gives a smaller pattern.

## Limits

- **A detuned center.** If QB8 is shifted by 20 MHz while the leaf is fallen, plain level 2 is named in 0.04 to 0.09 of the runs with both jobs. At 10 and 30 MHz a wrong name comes in at most 0.035. The simulation uses square pulses.
- **Errors that center and leaf share only when the gate runs, and that differ between the readings,** look like one of the causes. The wait circuits do not see them. The other untouched leaf is reported beside the verdict and shows how special QB9 is.
- **If both turns 01 fail**, level 2 cannot be seen. "Not level 2" then means not shown.
- One evening, one calibration set, one gate leaf for each star.
- The start times come from the measured rule that this chip plays pulses as early as it can, and from the errors of QB9. The service does not report them.

## Cost and guards

- For each job: 7.2 s expected, at most 4.5 credits billed at that runtime, ceiling 5. The paid jobs since 2026-12-25 took 0.65 to 0.84 of the expected runtime, which would give about 3 to 3.5 credits. Both ceilings together are the 10 credits that expire on 2027-01-01T00:00Z.
- The builder refuses a set without the two stars, with a contrast below 0.80 at a center or 0.85 at a leaf, or without a turn 12 on a center.
- The free mock has no turn 12 and refuses these circuits. That pulse ran on this chip on 2026-12-27, and barriers on 2026-11-21.
- The second job is sent whatever the first shows. If one of them does not complete, the other is read alone by the same rule. No repeat without a new approval.
