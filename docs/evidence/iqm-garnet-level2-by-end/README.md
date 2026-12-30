# On Garnet the center of a star goes to level 2 at its CZ gates

**Three jobs on two calibration sets agree.** In trains of CZ gates the center QB8 and one of its leaves read wrong together when the center should end in 0, and much less when it should end in 1. A center in level 2 with its leaf in 0 does this. The prediction, written before the joint counts of the first job were read, holds; an outside reader then found the same in two older jobs.

The shots are those of the [job of 2026-12-28](../../../results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings) and of the two [coupler checks of 2026-12-25](../iqm-garnet-shared-errors/README.md). `level2_by_end.py` gives `result.json`.

| [Prediction](PREDICTION.md) for QB8, 2026-12-28 | bare-3-8 | bare-3-16 |
|---|---:|---:|
| C at end 0 above C at end 1 by more than 5 errors | 0.077 against 0.011, 10.5 errors | 0.104 against 0.026, 10.1 errors |
| C at end 1 below half of C at end 0 | 0.14 | 0.25 |
| Trains without gates: the ends differ by less than 3 errors | idle −0.8 and −1.1, rest 1.0 and 0.0 | |

C is the covariance of the errors of the center and of a leaf, summed over the three leaves. The names give pulses, couplers and gates. The error is the largest of the shot error, the spread between the two copies of the cell and that spread over all cells. With two copies it is rough, so the errors count as an order and not as a probability.

| Coupler checks of 2026-12-25, 8 pairs of circuits each | C at end 0 | C at end 1 | Gap | Pairs with a gap above 0 |
|---|---:|---:|---:|---:|
| check a | 0.037 | 0.010 | 0.027 ± 0.006 | 7 of 8 |
| check b | 0.041 | 0.011 | 0.030 ± 0.008 | 8 of 8 |
| circuits without gates | 0.000, 0.001 | 0.000, 0.000 | | |

## Why the ends tell

A CZ takes 11 through a state with one qubit in level 2 and the other in 0. What stays there leaves the center in 2 and the leaf in 0. The last pulse swaps 0 and 1 and leaves 2 alone, and level 2 is taken to read as 1. At end 0 the center then reads wrong, at end 1 right; the leaf reads wrong at both.

- **Decay** of the center to 0 reads wrong at both ends. So does the leaf in 2 with the center in 0.
- **An exchange of 01 and 10 at the gate, a wrong angle of the last pulse, a readout that depends on the leaves:** simulated by the reader, none gives the gap in the trains with gates and none without.
- **A last pulse that fails when a gate came before and a leaf stands in 0** fits the job of 2026-12-28, where end 0 has a last pulse on the center and end 1 has none. On 2026-12-25 the center gets two quarter turns after its last gate in all 32 circuits, at both ends alike. A pulse that fails as often at one end as at the other then gives no gap, and the gap is there. This holds against a failure that does not depend on the end; it is no control without pulses, and a failure that depends on the state of the center is not excluded.

## Size

The wrong share of QB8 at end 0 less that at end 1, less the same without gates, is 0.12 after 16 gates over three couplers. This is a lower bound of the share in level 2: it counts level 2 as always read as 1. If it reads as 1 in 0.95 of the shots, the share is 0.13. The gap of C, 0.078, is not a share, since it takes off the wrong leaves of the other shots.

The gap does not grow in proportion to the gates, and pulses on all four qubits before each gate lower it, from 0.078 to 0.028 after 16. Amplitudes that add, cancel and are echoed would do that. No test of it was made.

## A leaf that no gate touches

After **one** CZ of QB8 with QB13, QB8 and QB9 read wrong together, with QB13 and QB3 right, in 0.0072 of the shots at end 0 and 0.0013 at end 1 (0.0005 and 0.0003 without a gate). QB9 has no gate in that circuit. Found by the reader and recomputed here; exploratory. An earlier version said that QB9 waits in 1. It does not: its half turn back to 0 runs during the gate ([idle leaf](../iqm-garnet-idle-leaf/README.md)), so the pulse may be the cause.

## The second star

QB16 carried no prediction. Its gap is large in bare-3-8 (11 errors) and bare-3-16 (6.5). In idle-1-16, without gates, it is 2.5 errors, and its readings drift within the job, so it is weaker evidence.

## What it answers

The [level check of 2026-12-27](../../../results/iqm/proposals/qb8-level-check-garnet/RESULT.md) asked whether QB8 leaves its two levels and stayed undecided. After CZ gates it does, by these shots. That CZ gates of this kind can leak to level 2 is known; its size on this chip, and that the two ends of a train show it without a pulse to level 2, is what the shots add.

## Limits

- The gap between the ends of the wrong shares led to the idea, so it is no separate evidence, and the mean of C over both ends had been seen before the prediction.
- The reader chose the older jobs after seeing the result of the new one. Their test uses the same C and no free choice beyond the pairs of the design.
- Level 2 was not read. That it reads as 1 is an assumption.
- The two copies of a circuit do not give two moments: the reader finds that the readings of all circuits drift together, as if the shots were interleaved.
