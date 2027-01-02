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

- **The shared errors come with the CZ gates.** Readout and pulses alone give none. Four CZ gates on two qubits in 0 leave a small one on that pair, 0.0017 ± 0.0005.
- Leaves that share no coupler fail together (covariances of 0.005 to 0.010 on 2026-12-25). With one coupler at work the covariance stays on its pair, 0.013 ± 0.001. The field `pair_correlation` of `result.json` holds covariances.
- From 6–10 to 18–24 gates they grow, and less than the gates (2.5 times): five of the six pairs by 1.3 to 1.75 times, QB13 with QB3 not at all, and the shots with all four wrong beyond chance from 50 to 119.
- **The models of the [dropout record](../iqm-garnet-center-dropout/README.md) do not give this.** By a reader's run of its stored models, the dropout alone leaves the leaves uncorrelated on basis states, and with the scrambled shots it expects 158 shots with all four wrong at 6 to 10 gates, where 57 are seen.

## The second star

**The three predictions for QB16 hold, and the control fails where it must.** [PREDICTION-second-star.md](PREDICTION-second-star.md) was committed before [`second_star.py`](second_star.py) read a shot of the [job of 2026-12-28](../../../results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings), which ran both stars in the same circuits.

| Star and trains | Covariance of two leaves | All four wrong | If independent | G2 per degree |
|---|---:|---:|---:|---:|
| QB16, three couplers | **0.0033 ± 0.0006** | **23** | 4.7 | 6.8 |
| QB16, one coupler | 0.0004 ± 0.0001 | 9 | 1.6 | 1.9 |
| QB16, without gates | 0.0000 ± 0.0001 | 1 | 1.9 | 0.9 |
| QB16, three couplers, each qubit shifted (control) | −0.0002 ± 0.0002 | 3 | 4.7 | 0.9 |
| QB8, three couplers | 0.0064 ± 0.0008 | 92 | 17.0 | 15.9 |
| QB8, without gates | 0.0007 ± 0.0002 | 15 | 4.2 | 1.6 |

- **A center that stays in level 2 is not excluded.** The prediction held that it gives two leaves no common error. That is true of one gate. Through a train it is a hidden state that every leaf meets, and it gives the leaves a common error.
- Read after the verdicts (`after_the_verdicts`): on QB16 21 of the 23 shots with all four wrong have the center prepared in 0, where level 2 mostly reads as a wrong 1. With the center in 1 they are 2 against 2.1. The covariance of the leaves is alike for both, 0.0036 ± 0.0006 and 0.0030 ± 0.0010.
- With the center in 0 and read right, 0.0023 ± 0.0003 of it stays. If level 2 read as 1 in 0.75 of the shots, as on QB8, about 0.0011 would. The reading of level 2 on QB16 is not measured, so this does not decide.
- **The cause stays inside a star.** In the same shots the leaves of different stars have a covariance of −0.00003 ± 0.00017 in the trains over three couplers. A disturbance of the whole chip would show there. Of the other four kinds of train the largest is 0.00017 ± 0.00009, in `idle`.
- **It happens within one shot.** A leaf and another leaf in the next shot have a covariance of 0.0004 ± 0.0002 on QB8 and 0.0001 ± 0.0002 on QB16 over three couplers, against 0.0064 and 0.0033 in the same shot. A wrong share that changes slowly during the job would give both alike.
- All three pairs of leaves of QB16 show it (0.0020 to 0.0049), so no single leaf carries it.
- On QB8 the trains without gates show a small one too, 3.5 errors, and QB8 carried no prediction here. It sits in the `idle` trains with their many pulses (0.0017 ± 0.0005 and 0.0021 ± 0.0006), not in the `rest` trains that wait as long with few pulses, nor in `zero`. So on QB8 pulses without CZ gates are enough for a part.
- What the leaves share is open: a center in level 2, the pulses, or a disturbance of the star while the train runs.

## A share lost whatever the gates

The wrong share of QB8 in the 32 circuits on basis states, followed through the flips so that it saturates:

| Model | QB13 | QB3 | QB9 | Fixed share | rms on cells left out |
|---|---:|---:|---:|---:|---:|
| loss at each gate that finds QB8 in 1 | 0.054 | 0.021 | 0.047 | – | 0.055 |
| the same with a fixed share lost | 0.048 | 0.012 | 0.036 | 0.136 | 0.024 |

- A fixed share is favored. The shots count to 0.008, so neither model is complete.
- **Its time is open.** A loss before the first gate and an offset of the reading after the last one give the same formula. The readout circuits have no such offset, so it needs the gates or pulses of a longer circuit. By a reader's run, a leak to a third level without a fixed share comes to 0.033.
- The rates are about twice those of the straight line in the gate-loss case (0.023, 0.007, 0.017), which has no saturation.
- It is extrapolated: the shortest of these circuits has 6 CZ gates and 14 pulses on QB8.

## Bare gates cost less

The level check of 2026-12-27 holds a shorter circuit: four CZ in a row with QB13, both qubits in 1, no pulse between them and no other coupler. With the reading of QB8 on that day:

| QB8 reads 1 for 0 | Share |
|---|---:|
| no gate | 0.060 |
| two half turns alone | 0.088 |
| four CZ in 1 | 0.141 |
| expected from the losses above, without and with the fixed share | 0.23, 0.27 |

- Neither fit holds there. The four gates give 0.019 a gate, where the circuits of 2026-12-25 give 0.05.
- **The number of gates is therefore not all that counts.** Every circuit of 2026-12-25 has pulses between its gates and uses all three couplers. The shared errors divide alike: with one coupler they stay on its pair.
- Two other causes are open: another calibration set, and four equal gates that cancel a loss which keeps its phase.

## Share in the kernel circuits

Log loss of contrast that the fitted loss at the gates gives by itself, beside the measured one and the 0.44 and 0.14 of the published errors:

| Complex circuits | Measured | Loss at the gates, without the fixed share |
|---|---:|---:|
| e_1 + i e_18, compiled | 1.87 | 0.47 |
| e_1 + i e_18, framed | 1.70 | 0.60 |
| e_1 + i e_10, compiled | 0.85 | 0.13 |
| e_1 + i e_10, framed | 0.74 | 0.13 |

This is 0.2 to 0.5 of what the published errors leave. The real circuits, e_1 + e_18 and e_1 + e_10, differ from these by at most 0.10 measured and 0.07 fitted; `result.json` lists them apart. The contrast here is the overlap with the noiseless law, not the selector of the coupler check, whose own excess is 1.12 and 0.56.

## Limits

- One star; the two days have different calibrations. The level check read QB8 poorly.
- The model takes the loss as a fall to 0 without phase. The reading of 0.75 for a lost shot comes from the dropout record.

## Next check

One job that crosses 0, 1, 2, 4, 8 and 16 gates with three settings: one coupler bare, one coupler with pulses between the gates, and three couplers with pulses. QB8 ends in 0 and in 1, all four qubits are read, and each circuit runs twice in reversed order: 72 circuits, about 4.7 s. A fixed share shows as a step at the first gate, a loss from the setting as a slope that differs between the three.

## Replay

```sh
"$PYTHON" docs/evidence/iqm-garnet-shared-errors/shared_errors.py --check
"$PYTHON" docs/evidence/iqm-garnet-shared-errors/second_star.py --check
```
