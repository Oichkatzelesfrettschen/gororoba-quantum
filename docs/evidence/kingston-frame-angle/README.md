# One phase error makes half of the frame shifts on one placement of ibm_kingston

The [job of 2026-12-27](../../../results/live/2026-12-27T044443.777443Z/RESULT.md) found that a random Pauli frame redraws the error of a label, and it named no source. The frames of the job are known. A fixed angle error of one gate therefore predicts the shift of all 32 labels in each frame. [`frame_angle.py`](frame_angle.py) simulates every circuit with one extra angle at a time, chooses the angle and its size on nine frames, and scores them on the three frames left out. No new shots were taken.

## Finding

| Placement, by center | Variance of the shifts | R2 on frames left out | Control, frames exchanged |
|---|---:|---:|---:|
| 53 | 0.079 | **0.55** | −0.01 |
| 109 | 0.013 | −0.02 | 0.01 |
| 83 | 0.008 | 0.01 | −0.03 |
| 67 | 0.004 | −0.02 | −0.03 |

- **On the placement at 53 one angle does it:** a Z phase of −0.14 rad on qubit 53 after each CZ with qubit 39. All four folds choose it from 27 angles, with one size. The next angle explains 0.01.
- That placement holds three quarters of the frame variance of the job, so this one phase makes about 0.4 of the whole.
- On the other three placements no single angle predicts a frame left out. Their shifts are 6 to 20 times smaller.

## How it was found

Exploratory, on shots that had been read before. The first fit had 33 angles at once. Its prediction was written down before the fit: R2 of at least 0.5 on frames left out at 53 if fixed angles make the shifts, and at most 0.05 for the control. It gave 0.51 and −0.11 there, and −0.11 to −0.41 on the other placements, where it fits noise. The single angle was read from that fit, so its choice on nine frames is a check within the same job and no independent one. That script is not retained.

## What it means

- The frame part is no unavoidable scatter. On the worst placement it is mostly a calibration error of one gate that a virtual Z of the opposite sign, at no duration, would remove.
- A kernel job can name its worst coupler from its own shots, if it keeps which frame each circuit had.

That the choice of the frame, kept as a label, returns the coherent error is known: K. Vyas, [arXiv:2607.26756](https://arxiv.org/abs/2607.26756), for repeated single gates. Here it is used on an algorithm's circuit, with the shifts of its output labels as the signal.

## Limits

- The phase stands at the place of the CZ in the circuit. A frequency shift of qubit 53 during that gate, or a phase from a neighbor at the same time, reads the same.
- One job and one calibration. The rest at 53, 0.45 of the variance, has no name.
- The model holds no loss and no readout error.

## Next check

A job on the coupler 53–39 with the correction on and off, with a prediction: the variance of the shifts at 53 falls by about half with it. Without shots: the same search on retained kernel jobs that used this coupler.

## Replay

```sh
"$PYTHON" docs/evidence/kingston-frame-angle/frame_angle.py --check
```
