# Echo pulses and Pauli frames on ibm_kingston: both help

IBM job dcnlit9kg2os73eqv7ig ran the [written case](../2026-12-26T012736.461313Z/CASE.md) on 2026-12-26 at 06:07Z: 104 circuits, 4,096 shots each, five
placements of the six-qubit kernel circuit e1pie26. It was charged 22 s against 21.8 s estimated. All circuits ran under one calibration, every wire read its
prepared bit right in at least 0.938 of the shots, and no placement is excluded.

## Reading

The rule fixed before the run reads **both** (`analysis.json`). The prediction, waits or both, holds.

| Test | Measured | Needed |
|---|---:|---:|
| Contrast gained by the echo, fixed form | 0.037 | 0.020 |
| Contrast gained by the echo, random frames | 0.037 | 0.022 |
| Scatter of the frames with an echo, over that of equal circuits | 1.95 | 1.71 |
| The same without an echo (decides nothing) | 2.48 | |

| Contrast | Fixed form | Random frames |
|---|---:|---:|
| Without an echo | 0.309 | 0.328 |
| With an echo | 0.346 | 0.365 |

- Steady phases in the waits lower the contrast, and an echo restores a part of it.
- Errors remain with the echo that act differently in each frame. The case names two sources: phase errors of the gates, and strong frequency offsets. In its
  simulation offsets of 40 kHz read as both and lower the plain contrast to 0.04. The job reads 0.31, between the simulated 0.35 at 10 kHz and 0.21 at 20 kHz.
  At those two sizes offsets alone read as both in 1 and 22 of 400 trials; sizes between them were not simulated. This suggests, and does not show, that offsets
  alone are not the cause. A ZZ phase that the echo leaves, or leakage, may contribute.
- The calibrated model of the submitted plan holds loss, relaxation and readout and gives 0.40 to 0.42. With both remedies it gives 0.398 where the job reads
  0.365. This job does not say why.

By the case, the next kernel job on this device uses echo and random frames, with the plain circuit as its control.

The echo gains differ by placement. In the fixed form they are 0.005, 0.045, 0.100, 0.047 and -0.015, a mean of 0.037 with a standard error between placements
of 0.020; over random frames they are 0.018, 0.023, 0.077, 0.030 and 0.035, a mean of 0.037 with an error of 0.011. The rule uses the smaller noise within the
job, so its reading holds for these five placements. For other placements the gain over random frames is the firmer one.

The copies of each fixed circuit stand in four shuffled blocks across the whole job and scatter by 0.90 of the shot noise, so the fixed form shows no drift. Each
pair of random frames stands in one block alone, so a drift that acts on framed circuits and spares the fixed form is not excluded.

## The value on each placement (exploratory)

No prediction covers this section; `scripts/kernel_echo_frames_placements.py` was written after the job was read (`placements.json`). The circuits measure the
number 12.

| Cell | Value on the five placements | Scatter | Error from the shots |
|---|---|---:|---:|
| plain | 12.23, 11.59, 8.99, 10.71, 11.05 | 1.22 | 0.24 |
| random frames | 11.85, 11.95, 11.68, 11.74, 11.64 | 0.25 | 0.23 |
| echo | 12.57, 12.77, 12.38, 11.76, 10.22 | 1.03 | 0.21 |
| echo and random frames | 12.09, 11.95, 11.95, 11.82, 11.36 | 0.33 | 0.20 |

Scatter and error are given at equal shots: four frames against four copies.

- In the fixed form the value moves between placements by about five times the error of the shots, with an echo or without. With random frames the scatter is
  near that error. The frames, not the echo, lower the scatter between placements.
- They do not remove it. With all eight frames and an echo the scatter is 0.28 at a shot error of 0.14, which chance gives in 0.004 of cases (chi-square, four
  degrees of freedom, one mean error for the five; with the error of each placement 0.001). Placement 5 reads lowest, 11.36; one of its qubits, 143, has the
  shortest T2 of the thirty used, 31 microseconds. Whether that is the cause is untested.
- A likely reason: a fixed circuit turns coherent errors into a shift of the value that differs by placement. Averaged over frames they act mostly as a loss
  that is common to both contrasts and cancels in their ratio.
- The [run of 2026-11-30](../2026-11-30T074018.802086Z/CASE.md) read 10.37 without and 11.63 with decoupling in the fixed form. A scatter of 1 per placement
  makes such a difference possible without any effect of the decoupling.
- Falsifier: a job of the same design on five other placements in which the variance between placements in the fixed form is less than four times that of
  four random frames, each summed over the two echo settings. This job gives a factor of 15. As an illustration and no calibrated error rate: with normal scatter a true factor of 15 falls below four in 0.11 of
  jobs and a true factor of one passes it in 0.10 if the two echo settings move together (four degrees of freedom), and in 0.04 and 0.03 if they are independent
  (eight). The four-frame choices overlap, which neither figure holds. A new case calibrates this statistic by simulation before its run.
- The falsifier written with this result asked for a scatter under random frames above twice the error of the shots, or one of the fixed form below it. It is
  withdrawn: it named neither the frames nor the echo setting, and this job reaches 1.96 with eight frames and an echo.

The rule reads both with any one placement left out. Without the third the gain of the fixed form is 0.0206, just above the needed 0.020; that placement has the
largest gain.

## Limits

One job, one calibration, five placements, one circuit. The errors of the rule hold the noise within the job and not the scatter between placements.

## Replay

```sh
"$PYTHON" scripts/kernel_echo_frames_rule.py --run results/live/2026-12-26T055754.280399Z
"$PYTHON" scripts/kernel_echo_frames_placements.py results/live/2026-12-26T055754.280399Z \
  --check results/live/2026-12-26T055754.280399Z/placements.json
```
