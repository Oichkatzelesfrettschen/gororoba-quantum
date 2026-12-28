# On Garnet the center of a star goes to level 2 at its CZ gates

**The prediction holds on QB8.** In trains of CZ gates without pulses between them, the center QB8 and one of its leaves read wrong together when the center should end in 0, and much less when it should end in 1. A center in level 2 with its leaf in 0 does this; decay, readout and a fixed crosstalk do not. The second star, around QB16, which carried no prediction, shows the same.

The shots are those of the [job of 2026-12-28](../../../results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings). [PREDICTION.md](PREDICTION.md) was committed after the wrong shares were read and before any joint count by end; `level2_by_end.py` gives `result.json`.

| Prediction for QB8 | bare-3-8 | bare-3-16 |
|---|---:|---:|
| C at end 0 above C at end 1 by more than 5 errors | 0.077 against 0.011, 12.9 errors | 0.104 against 0.026, 13.7 errors |
| C at end 1 below half of C at end 0 | 0.14 | 0.25 |
| Trains without gates: the ends differ by less than 3 errors | idle −0.9 and −1.1, rest 1.0 and 0.0 | |

C is the covariance of the errors of the center and of a leaf, summed over the three leaves. The names give pulses, couplers and gates.

## Why the ends tell

A CZ takes 11 through a state with one qubit in level 2 and the other in 0. What stays there leaves the center in 2 and the leaf in 0. The last pulse swaps 0 and 1 and leaves 2 alone, and level 2 is taken to read as 1. At end 0 the center then reads wrong, at end 1 right; the leaf reads wrong at both.

- **Decay** of the center to 0 reads wrong at both ends.
- **A leaf that decays and shifts the frequency of the center** would spoil the last pulse. It would do so in the trains without gates too, where up to 0.15 of the leaves read wrong, and there the ends agree.
- **The leaf in 2 and the center in 0** reads wrong at both ends. It can be a part of C at end 1.

## Size

| Cell | Gap of C, QB8 | Gap of C, QB16 |
|---|---:|---:|
| bare, one coupler, 1 gate | 0.017 ± 0.004 | 0.005 ± 0.003 |
| bare, three couplers, 8 gates | 0.066 ± 0.005 | 0.044 ± 0.004 |
| bare, three couplers, 16 gates | 0.078 ± 0.006 | 0.030 ± 0.005 |

The gap estimates the share in level 2 that still has its leaf in 0. For QB8 after 16 gates over three couplers the wrong shares of the center alone, less those without gates, give 0.12. So the share is about 0.08 to 0.12 there. It does not grow with the number of gates in proportion, and trains on one coupler do not collect it (0.009 after 16 gates). Amplitudes that add and cancel would do that; the job has no test of it.

## What it answers

The [level check of 2026-12-27](../../../results/iqm/proposals/qb8-level-check-garnet/RESULT.md) asked whether QB8 leaves its two levels and stayed undecided. In this job, after CZ gates over three couplers, the shots say that it does. The registry files this as exploratory, since the idea came from the same job: a new job with the same two predictions, or one with a pulse from 1 to 2, would confirm it. That CZ gates of this kind can leak to level 2 is known; the size on this chip, and that the two ends of a train show it without a pulse to level 2, is what the shots add.

## Limits

- One job, one calibration set, two stars.
- The gap between the ends of the wrong shares led to the idea, so it is no separate evidence. The joint counts were not read by end before the prediction, but the mean of C over both ends had been.
- Level 2 was not read. That it reads as 1 is the usual case for this readout and an assumption here.
- The error of C takes the spread between two copies, averaged over the cells.
