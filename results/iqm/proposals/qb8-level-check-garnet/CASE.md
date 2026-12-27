# IQM Garnet: does QB8 leave its two qubit levels?

Status: proposal. Nothing is sent. The mock run and the Garnet job each wait for the owner's approval of the digest below.

- Case directory: [qb8-level-check-garnet](../../cases/qb8-level-check-garnet/cases.json), built by `scripts/iqm_level2_case.py`.
- `cases.json` sha256 `d5643e90fb0f4f2bea701ab35c19c7bdfcec08e2a64ca623fa5b137e3e844e84` on calibration set `3fe71d48-a65b-4d98-90ec-da301d4955e5`. The set changes about daily; a rebuild on the day of the job gives a new digest, and the approval names that one.
- Backend `iqm:garnet`, 0.50 credits per second. 15.00 credits expire on 2027-01-01T00:00Z.

## Question

The coupler check of 2026-12-25 lost more contrast than its model of couplers, waiting and readout holds. A [reanalysis](../../../../docs/evidence/iqm-garnet-center-dropout/README.md) describes the rest with a share of 0.09 to 0.11 of the shots in which
QB8, the center of the star, ignores its pulses from early in the circuit. The jobs return 0 or 1 alone, so nobody has seen a third level. After which operation, if any, does QB8 hold population in level 2, and does the share reach 0.1?

A simulation cannot answer this: the calibration set publishes no leakage per pulse or per CZ gate for QB8. It publishes a leakage of the readout, 0.018 on this set and 0.013 on the set of 2026-12-25.

## Mechanism of the reading

The set calibrates `prx_12` on QB8, a pulse that swaps levels 1 and 2. `measure_012` returns no outcome through the circuit interface, so the ordinary readout has to do. Each preparation is read four times:

| Reading | Level 0 is read as | Level 1 as | Level 2 as | A share that no pulse moves |
|---|---|---|---|---|
| as it stands | 0 | 1 | 2 | itself |
| after a swap of 0 and 1 | 1 | 0 | 2 | itself |
| after a swap of 1 and 2 | 0 | 2 | 1 | itself |
| after both, 1 and 2 first | 1 | 2 | 0 | itself |

The empty preparation gives the share of ones for levels 0 and 1; a preparation of level 2 gives it for level 2. The four readings then fix three unknowns, the shares in level 1, in level 2 and in a state that no pulse moves, with one degree of freedom left as a check. The
statistic of the reanalysis, the sum of the first two readings less 1, cannot see a level 2 that reads 1 in half of the shots. These four readings can.

## Circuits

One job, `levels`: 12 preparations with 4 readings in 2 copies, 96 circuits of 4,000 shots, heralded in 0 with one active reset cycle as in the earlier jobs. The copies differ by a quarter turn in the phase of every pulse. The order puts neighbors of the table 37 places apart.

| Preparation | Tests |
|---|---|
| `none`, `level-2` | the readout of the three levels and the swap itself |
| `pulses-2`, `pulses-16` | quarter turns on QB8 that cancel in pairs: a pulse as the cause |
| `cz-1-zeros`, `cz-4-zeros`, `cz-16-zeros` | CZ gates with QB13 on qubits in 0: the flux pulse as the cause |
| `ones`, `cz-2-ones`, `cz-16-ones` | CZ gates on two qubits in 1: the exchange of the state 11 with level 2 |
| `star-6cz`, `star-18cz` | the circuits from the equator in which the reanalysis found the share |

## Rule, fixed before the run

The verdict reads `star-18cz`. Errors are shot noise times 1.54, the scatter of repeated circuits on this chip.

| Condition, in this order | Outcome |
|---|---|
| levels 0 and 1 read less than 0.6 apart, or the swap of 1 and 2 moves less than 0.7 or more than 1.3 of the population | unread |
| level 2 at least 0.05, and above 0.03 by three errors | level 2 |
| the unmoved share at least 0.05, and above 0.03 by three errors | outside, not level 2 |
| both below 0.05 by three errors | absent: a dropout of the fitted size is refused on this day |
| else | undecided |

The preparations whose level-2 share exceeds 0.03 by three errors name the cause: the pulses, the first CZ gate, or CZ gates on two ones. This list is a description; no verdict hangs on it.

## Prediction and power

`prediction.json` holds the expected outcome of six causes on four devices, computed from exact shares; no random numbers enter. The error of the level-2 share is 0.005 to 0.009.

- A share of 0.11 in level 2 reads as level 2 on every device, also when level 2 reads 1 in half of the shots or the swap moves 0.9.
- A share of 0.055 reads as level 2 on three devices and as undecided on one.
- A share that no pulse moves reads as outside, not level 2.
- Without a share outside, the outcome is absent.
- The leaking model of the reanalysis, 0.024 per CZ gate from level 1 without an early event, puts 0.03 on `star-18cz`. Its outcome is undecided or absent there; `cz-16-ones` shows it.

Expectation: level 2, with the share present after the first pulse or the first CZ gate. The reanalysis fits the share before the first CZ gate and does not place it in time.

## Cost

Expected runtime 5.93 s, so about 3 credits. The builder prices each `prx_12` as two `prx`, since its length is not published. The ceiling is 6.0 credits; an overrun of 1.5 times stays below the point at which `collect` cancels.

## Steps before a submission

1. Two readers and the Advisor review this case; their findings are resolved.
2. The owner approves the mock run. It costs nothing, its bits are random, and it shows whether the interface accepts `prx_12`. If it refuses, the case falls back to the first two readings, with the blind spot named above, as a new case.
3. The case is rebuilt with `--live` on the day of the job, and the owner approves that digest for Garnet.

## Falsifiers

- The outcome absent refuses the dropout as a standing property of this star. The calibration has changed since 2026-12-25, so it does not refuse that the share stood on that day.
- A `chi_square_1_degree` above 9 on `star-18cz` says that the three shares do not describe the readings.
- Level 2 in the empty preparation would shift the reference for level 0. The heralded readout of the vendor gives an error of 0.005 for a 0, which bounds it.

## Residual risk

- A coherent error of a CZ gate can leave levels 1 and 2 with a fixed phase, and the swap pulse then turns part of it into population. The two copies change the phase by a quarter turn; their difference is a check, and no term of the rule uses it.
- The model of the plan holds populations only.
- One qubit, one star, one day.
