# Does a pulse on a neighbor during a gate send QB8 to level 2?

Status: proposal. No job is approved. The job waits for the owner's approval of the digest of `cases.json`.

## Where the question comes from

After gates of QB8 with QB13, QB8 and the untouched leaf QB9 read wrong together in 0.0044 of the shots when QB8 should end in 0 and hardly when it should end in 1 ([record](../../../../docs/evidence/iqm-garnet-idle-leaf/README.md)). The chip plays each pulse as early as it can, so in those circuits the half turn that brings QB9 back to 0 ran **during the first gate**. QB9 did not wait through the gates.

Open are the timing (does the pulse during the gate do it, or is a leaf that waits in 1 enough?) and the mechanism (is QB8 in level 2, or did its last pulse fail?). The first tells a compiler what to avoid.

## Design

One job of 96 circuits, 5,500 shots each, in four blocks, each second one reversed (`scripts/iqm_idle_neighbor_case.py`). Two stars play at the same time: QB13, QB3, QB8, QB9 around QB8, and QB11, QB17, QB16, QB20 around QB16, as on 2026-12-28. All four qubits go to 1, the center plays one CZ with one leaf, the leaves return to 0 and the center is read.

| Timing | The untouched leaf turns back | The center is read |
|---|---|---|
| early | during the gate | at once, as in the retained circuits |
| overlap | during the gate | after all leaves have turned |
| held | after the gate | after all leaves have turned |
| wait | as held, with a pause in place of the gate | after all leaves have turned |

| Reading | Pulses on the center | Center in 2 | Center in 0 | Its first turn 01 fails |
|---|---|---|---|---|
| stay | none | right | wrong | right |
| flip | half turn 01 | wrong | wrong | wrong |
| twice | two half turns 01 | right | wrong | wrong |
| second | half turn 12, then 01 | wrong | right | right |

## Rule, for each star

C is the covariance of the errors of the center and of the untouched leaf in a circuit. Its error is the largest of the shot error, the spread within the cell and the mean spread of all cells. m is the share that the turn 12 moves, read in the job from a turn 12 alone and one followed by a turn 01, so that what level 2 reads drops out.

- **Pattern** = C(flip) − C(stay). It recurs above 3 errors. In overlap and held it is absent if it does not recur and lies below that of early by 3 errors.
- **Level 2** = C(second) + (1 − m) C(stay). A center in 0 adds nothing to it, level 2 adds 2 m − 1 times the pattern.
- **First pulse** = C(twice) − C(stay), zero for a center in 2.

| Verdict on the timing | Condition |
|---|---|
| a waiting leaf is enough | recurs in held |
| the pulse on the leaf during the gate | recurs in overlap, absent in held |
| the pulses on the leaves during the reading of the center | absent in both |

| Verdict on the mechanism | Condition in early |
|---|---|
| level 2 | level 2 above 0 by 3 errors, first pulse below the pattern by 3 of its errors, and level 2 not above the pattern |
| level 2 or a detuned center | above 0, but one of the other two fails |
| not level 2 | below its expected value by 3 errors and not above 0 |

Void if the turn 12 moves less than 0.65 or any of the three contrasts stands 3 errors from 0 after a wait.

## Prediction

**On QB8: the pulse on the leaf during the gate, and level 2.** One gate gave as much as sixteen, which a leaf that turns back in the first gate explains and a leaf that waits does not.

**What counts against it.** A pattern in held refutes the timing. "Not level 2" refutes the mechanism. QB16 carries no prediction.

## Power

Share of 400 simulated jobs with the whole verdict as planted, at the retained size (0.0045 of the shots) and m = 0.78:

| Planted | Quiet | Shared errors that vary by 0.0015 between circuits | 0.6 of the size, quiet |
|---|---:|---:|---:|
| level 2 by the pulse | 0.98 | 0.75 | 0.44 |
| level 2 by the wait | 0.99 | 0.93 | 0.61 |
| a failing pulse of the center | 0.99 | 0.68 | 0.72 |
| level 2 by the pulse, beside a center in 0 | 0.89 | 0.72 | 0.23 |

Most of the rest leaves one part undecided. With level 2 by the pulse planted, a waiting leaf is named in 0.00 and "not level 2" in 0.01 of the jobs. At 0.6 of the size, near what QB16 showed, the job is likely to leave something open.

## Limits

- A center that is detuned while the leaf is fallen can feign level 2. An outside reader computed it for shifts of 10 to 25 MHz. It then shows in twice, which the rule reads; a shift for which it does not show there is not excluded.
- If both turns 01 fail, twice reads right. Second stays right as well, so the verdict is "not level 2" and not a wrong name.
- One day, one calibration set, one gate leaf for each star.
- The start times come from the measured rule that this chip plays pulses as early as it can, and from the errors of QB9, which do not grow with the number of gates. The service does not report them.

## Cost and guards

- Expected 7.8 s of runtime or 4.5 credits, ceiling 8 of the 10 credits that expire on 2027-01-01T00:00Z. An overrun up to 1.9 times fits.
- The builder refuses a set without the two stars, with a contrast below 0.80 at a center or 0.85 at a leaf, or without a turn 12 on a center.
- The free mock has no turn 12 and refuses these circuits. That pulse ran on this chip on 2026-12-27, and barriers on 2026-11-21.
- One submission. No repeat without a new approval.
