# One phase error makes half of the frame shifts on one placement of ibm_kingston

The [job of 2026-12-27](../../../results/live/2026-12-27T044443.777443Z/RESULT.md) found that a random Pauli frame redraws the error of a label, and it named no source. The frames of the job are known. A fixed angle error of one gate therefore predicts the shift of all 32 labels in each frame. [`frame_angle.py`](frame_angle.py) simulates every circuit with one extra angle at a time, chooses the angle and its size on three quarters of the eleven random frames, and scores them on the rest. No new shots were taken.

## Finding

| Placement, by center | Variance of the shifts | R2 on frames left out | Control, frames exchanged |
|---|---:|---:|---:|
| 53 | 0.079 | **0.55** | −0.01 |
| 109 | 0.013 | −0.07 | 0.01 |
| 83 | 0.008 | 0.02 | −0.05 |
| 67 | 0.004 | 0.02 | −0.06 |

- **On the placement at 53 one angle does it:** a Z phase of −0.14 rad on qubit 53 at each CZ with qubit 39. All four folds choose it from 21 angles, with one size. The next angle explains 0.01.
- **It also predicts the identity frame,** which took no part in the choice and has the greatest shifts of all (variance 0.28): R2 is 0.60.
- That placement holds three quarters of the frame variance of the job, so this one phase makes about 0.4 of the whole.
- On the other three placements no single angle predicts a frame left out. Their shifts are 6 to 20 times smaller.

## How it was found

Exploratory, on shots that had been read before. The first fit had 33 angles at once. Its prediction was written before the fit and is not in the history of the repository: R2 of at least 0.5 on frames left out at 53 if fixed angles make the shifts, and at most 0.05 for the control. It gave 0.51 and −0.11 there, and −0.11 to −0.41 on the other placements, where it fits noise. The single angle was read from that fit, so its choice on nine frames is a check within the same job and no independent one. That script is not retained.

## What it means

- The frame part is no unavoidable scatter. On the worst placement more than half of it reads as one phase of one gate. The model predicts that a virtual Z of the opposite sign, which takes no time, removes that half; no job has tried it.
- A kernel job can name its worst coupler from its own shots, if it keeps which frame each circuit had.
- Frames can be chosen. Of the 110 pairs of random frames at 53, the quarter whose computed shifts cancel best has half the measured variance of the worst quarter (0.029 and 0.059; not retained). The phase was fitted on the same frames, so this shows the use and is no second test.

That the choice of the frame, kept as a label, returns the coherent error is known: K. Vyas, [arXiv:2607.26756](https://arxiv.org/abs/2607.26756), for repeated single gates. Here it is used on an algorithm's circuit, with the shifts of its output labels as the signal.

## Limits

- A Z phase before, during and after a CZ is one and the same. A frequency shift of qubit 53 during that gate, or a phase from a neighbor at the same time, reads the same.
- One job and one calibration. The rest at 53, 0.45 of the variance, repeats from copy to copy and has no name. None of the single angles tried explains it.
- The model holds no loss, so the size is a lower bound: with a free damping of the shifts the fit gives −0.20 rad and an R2 of 0.59 (not retained).
- Rivals tried by a reader on the same folds: a Z phase at every pulse of the wire, in its waits, at every CZ of the wire, and a readout error of the wire give at most 0.09.

## Next check

A job on the coupler 53–39 with the correction on and off, with a prediction: the variance of the shifts at 53 falls by about half with it. The [case](../../../results/live/2026-12-27T215837.343640Z/CASE.md) is written and awaits approval. Without shots: the same search on retained kernel jobs that used this coupler.

## The same search on the job of 2026-12-26

[`frame_angle_echo.py`](frame_angle_echo.py) applies the search to the other retained job with random frames, on five
placements that hold none of the coupler 53-39. No other retained kernel job of this machine plays a cz between those
two qubits (the isa.qpy of the collected kernel jobs were read). Probe and tomography jobs that did play it carry no
random frames, so the search has nothing to vary on them. The [prediction](PREDICTION_echo.md) was committed
before the script read the shots; the job had been read before, so the search is exploratory.

No placement carries one angle. With an echo the variance of the shifts is 0.004 to 0.050 and R2 on the frames left out
is -0.22 to -0.01; without it, -0.11 to 0.13. The prediction, at most one of five, holds. A planted phase of -0.14 rad
is found in every draw of the simulation (`power_echo.json`); a phase much smaller than that was not drawn, and each
random frame of that job ran once.

## Replay

```sh
"$PYTHON" docs/evidence/kingston-frame-angle/frame_angle.py --check
"$PYTHON" docs/evidence/kingston-frame-angle/frame_angle_echo.py --check
"$PYTHON" docs/evidence/kingston-frame-angle/frame_angle_echo.py --simulate --check
```

## Does the order of the two qubits matter?

A reader of the [correction case](../../../results/live/2026-12-27T215837.343640Z/CASE.md) asked whether the phase could differ between cz(53, 39) and cz(39, 53) as a circuit writes them. One rz could not cancel both, and the case would then read "refuted" with a phase present.

**Prediction, committed before the run of [`frame_direction.py`](frame_direction.py):** the gate is one pulse, so the order is a matter of notation. The two phases, chosen freely, differ by at most 0.06 rad in every fold, and the second phase adds less than 0.03 to R2 on frames left out. **Falsifier:** a difference above 0.06 in at least three of the four folds together with a gain in R2 of 0.03 or more.

**Result: the prediction holds.** The two phases differ by 0, 0.02, 0.04 and 0.04 rad in the four folds, and the second one lowers R2 on frames left out from 0.550 to 0.533. The circuits write the gate 408 times as cz(0, 1) and 576 times as cz(1, 0) ([`result_direction.json`](result_direction.json)).

## Tested in a job

The [job of 2026-12-27T22:44Z](../../../results/live/2026-12-27T224405.674268Z/RESULT.md) played rz(+phi) after each of these gates and also read the angle directly by repeating the gate: -0.1405 ± 0.001 rad, after a new calibration of the gate. The correction lowers the variance of the shifts to 0.23 of its value.
