# Each random Pauli frame redraws the error of a label on ibm_kingston

IBM job `dco9i8cs3rfc73bhk120` ran the [written case](../2026-12-27T025312.341724Z/CASE.md) on 2026-12-27: 78 circuits, 4,096 shots each, on four placements of the six-qubit kernel circuit e1pie26. It was charged 17 s against 16.9 s estimated. All circuits ran under one calibration, every wire read its prepared bit right in at least 0.949 of the shots, and no placement is left out.

## Reading

The rule fixed before the run reads **each frame redraws the shift** (`label_shifts.json`). All three predictions hold; the second follows from the first, so they are two independent tests and not three.

| Prediction | Measured |
|---|---|
| The reading is each frame redraws the shift: share of the frame at least 0.6 | 0.975 |
| The share of time is at most 0.15 | 0.00 |
| All 64 signs are right on each placement with the eleven random frames taken together | 256 of 256 |

| Placement, by center | V_label | V_frame | V_time | Contrast |
|---|---:|---:|---:|---:|
| 109 | 0.0010 | 0.0139 | −0.0021 | 0.400 |
| 67 | 0.0004 | 0.0039 | 0.0015 | 0.361 |
| 83 | 0.0005 | 0.0080 | −0.0009 | 0.377 |
| 53 | 0.0007 | 0.0759 | −0.0004 | 0.393 |

- **The error of a label sits in the frame.** In a fixed frame it repeats from copy to copy. A new frame draws a new one. What stays with the label over all frames is 0.025 of it: V_label is 0.0007 on average, where the noise model of the dry run gives 0.004 from readout and relaxation. Why the device stays below its model is open.
- **More shots of one circuit do not remove it, and more frames do.** With k random frames the variance falls to V_frame / k.
- The calibrated noise model has no coherent error and gives a frame part between −0.001 and 0.001. The device has 0.004 to 0.076.

## What it means for later kernel jobs

By the case, later kernel jobs on this device spend their shots on frames and not on copies. A copy still pays as a watch for drift in a longer job, and where one more circuit costs more than its shots.

The number of frames follows from the size of the shift. These are root mean squares of the frame part, in units of the contrast: 0.16 with one frame and 0.05 with eleven for the mean of the placements, 0.28 and 0.08 for the placement at 53. They hold neither the label part nor the shots, and the worst of 32 labels lies higher: at 53 the greatest shift of any label is 1.1 in one frame, which reverses a sign, and 0.2 with eleven frames together.

## Exploratory, after the run was read

- The placement at 53 holds three quarters of the variance. Without it the shares are 0.93 for the frame, 0.07 for the label and 0 for time, and the rule reads the same with any one placement left out. By itself the placement at 67, which has the smallest shift, gives 0.67, 0.08 and 0.25.
- The identity frame got 4 of 64 signs wrong on the placement at 53, with an echo in every wait. On the four placements the variance of its shifts is 0.90, 1.13, 1.98 and 3.75 times that of one random frame, label part included. Each circuit is measured there in units of its own contrast, and the plain form has less of it at 53; in plain contrast the four ratios are 0.90, 1.06, 1.94 and 2.16. The plain form is thus the greatest risk on a bad placement and no worse than a random frame on a good one: in the earlier job one placement without an echo has 0.7.
- The two jobs agree in kind. With an echo, as here, the job of 2026-12-26 gives the frame 0.914 and the label 0.086, and time could not be told from the frame there.

## Limits

- One circuit, one device, one calibration, four placements, eleven random frames. Four of the 24 qubits stood in the first job.
- The split does not name the source. Phases and wrong angles of the gates, a ZZ phase that the echo leaves and offsets in the short waits all give a shift that a frame redraws.
- That random frames turn coherent errors into an average is known ([arXiv:1512.01098](https://arxiv.org/abs/1512.01098), [arXiv:2010.00215](https://arxiv.org/abs/2010.00215)). New here is the size of each part for this circuit on this device.

## Replay

```sh
"$PYTHON" scripts/kernel_label_shifts_rule.py results/live/2026-12-27T044443.777443Z \
  --check results/live/2026-12-27T044443.777443Z/label_shifts.json
```
