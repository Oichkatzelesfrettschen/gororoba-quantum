# The four qubits of the first Garnet star fail together once CZ gates run

Read from the coupler checks of 2026-12-25 and the level check of 2026-12-27 with [`shared_errors.py`](shared_errors.py). No new shots were taken. The analysis is exploratory: these shots had been read several times.

## Errors in one shot

Circuits whose noiseless outcome is one bit string. G2 per degree of freedom is about 1 if the four qubits fail independently.

| Circuits | G2 per degree | All four wrong | If independent |
|---|---:|---:|---:|
| 2026-12-25, readout alone | 0.87 | 0 | 0.0 |
| 2026-12-25, 6 to 10 CZ | 14.0 | 57 | 7.5 |
| 2026-12-25, 18 to 24 CZ | 12.1 | 170 | 51.5 |
| 2026-12-27, no gate | 0.71 | 0 | 0.0 |
| 2026-12-27, two half turns on QB8 | 0.53 | 0 | 0.0 |
| 2026-12-27, 4 CZ QB8–QB13, both in 0 | 0.95 | 0 | 0.0 |
| 2026-12-27, 4 CZ QB8–QB13, both in 1 | 3.4 | 0 | 0.0 |
| 2026-12-27, framed star with 18 CZ | 30.8 | 158 | 46.9 |

- **The shared errors need CZ gates.** Readout, waiting for it, and pulses alone give none.
- Leaves that share no coupler fail together (correlations of 0.005 to 0.010 on 2026-12-25). With one coupler at work the correlation stays on its pair, 0.013 ± 0.001.
- They hardly grow from 6 to 24 gates: QB13 with QB3 has 0.0065 ± 0.0019 and 0.0068 ± 0.0011. A cause that acts once early in the circuit fits this better than one that adds up at every gate.

This agrees with the [dropout](../iqm-garnet-center-dropout/README.md) of QB8, which strikes several qubits at once. The place of the event stays open there; here the readout and the pulses alone are cleared of the shared part.

## A loss at the start

The wrong share of QB8 in the 32 circuits on basis states, followed through the flips so that it saturates:

| Model | QB13 | QB3 | QB9 | At the start | rms on cells left out |
|---|---:|---:|---:|---:|---:|
| loss at each gate that finds QB8 in 1 | 0.054 | 0.021 | 0.047 | – | 0.055 |
| the same with a loss at the start | 0.048 | 0.012 | 0.036 | 0.136 | 0.024 |

- A loss at the start is favored. The shots count to 0.008, so neither model is complete.
- The rates are about twice those of the straight line in the gate-loss case (0.023, 0.007, 0.017), which has no saturation.
- The start is extrapolated: the shortest of these circuits has 6 CZ gates and 14 pulses on QB8.

## Share in the kernel circuits

Log loss of contrast that the fitted loss at the gates gives by itself, beside the measured one and the 0.44 and 0.14 of the published errors:

| Circuits | Measured | Loss at the gates, with a start |
|---|---:|---:|
| e_1 + i e_18, compiled | 1.82 | 0.45 |
| e_1 + i e_18, framed | 1.65 | 0.57 |
| e_1 + i e_10, compiled | 0.84 | 0.14 |
| e_1 + i e_10, framed | 0.77 | 0.14 |

This is 0.2 to 0.5 of what the published errors leave. The contrast here is the overlap with the noiseless law, not the selector of the coupler check, whose own excess is 1.12 and 0.56.

## Limits

- One star; the two days have different calibrations. The level check read QB8 poorly.
- The model takes the loss as a fall to 0 without phase. The reading of 0.75 for a lost shot comes from the dropout record.

## Next check

Circuits with 0, 1, 2, 4, 8 and 16 CZ gates in one job, all four qubits read. A start that comes with the first gate shows as a step between 0 and 1.

## Replay

```sh
"$PYTHON" docs/evidence/iqm-garnet-shared-errors/shared_errors.py --check
```
