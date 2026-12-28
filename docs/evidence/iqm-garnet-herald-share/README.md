# The share of shots that the herald keeps, and the scatter between circuits on Garnet

**Both predictions failed.** On the coupler check of 2026-12-25 the share of shots that the herald kept flags no wrong readings. The scatter between the coupler circuits, which [the center dropout record](../iqm-garnet-center-dropout/README.md) leaves open between circuit and time, stays open: equal circuits repeat closely, but they are other circuits and less sensitive ones.

The herald stands before the circuit, so a circuit cannot set the share that it keeps. A share that goes with wrong readings would therefore show a cause in time. `herald_share.py` gives `result.json`.

## First test

[PREDICTION.md](PREDICTION.md) was committed before the two runs of the coupler check were read for this question.

| Both runs pooled | Predicted | Measured |
|---|---|---|
| Correlation of the kept share with the wrong readings of QB3 and QB9 | at most −0.4 in each run | 0.18 and 0.14; pooled 0.16 |
| Correlation with the wrong readings of QB8 | below 0 | 0.05 |
| Share of the excess variance of QB8 that a line takes away | at least 0.25 | none |

The limit written before the test, a pooled correlation above −0.2, refutes the claim for that check. The test had little power: pairs of coupler circuits scatter by 0.044, against 0.013 to 0.018 between copies on 2026-12-27, so an effect as large as on that day would give a correlation near −0.2.

## Second test: equal circuits

64 circuits, the kernel and the readout circuits, stand byte for byte in both checks, which ran minutes apart in different orders. [PREDICTION-equal-circuits.md](PREDICTION-equal-circuits.md) was committed before their differences were computed. It expected them to move with the kept share.

| | QB13 | QB3 | QB8 | QB9 |
|---|---:|---:|---:|---:|
| Correlation of the difference in ones with the difference in kept share | 0.00 | −0.01 | 0.00 | 0.26 |
| Mean square difference over that of the shots | 1.08 | 1.83 | 1.10 | 1.35 |
| Scatter of one circuit beyond the shots | 0.000 | 0.004 | 0.002 | 0.003 |

The p-value is 0.21 for QB3 and QB9 together, where the prediction needed less than 0.05, and 1.0 for QB8. The s808 circuits do not read QB9, so QB9 has 36 circuits; this was seen before the first number appeared.

**The test was partly blind, which an outside reader found.** In the kernel circuits the noiseless share of ones is 0.5 on QB3 and QB9. An error that acts alike on 0 and 1 moves no such share, and on QB8 it moves the circuits in opposite directions, which cancels in the correlation. Only an error that prefers one value could have shown.

Whole bit strings do not have that blind spot (computed after the test). Between the two jobs the chi-square per degree is 1.00 for the s124 circuits, 1.29 for s808 and 1.66 for the readout circuits. The first, the deepest of the three, repeat at the noise of the shots; the others moved a little.

## What this says on the scatter between the coupler circuits

Within their 16 pairs the coupler circuits scatter by 0.044 on QB8 in each job. A part has a plain source: the two circuits of a pair read opposite values, and an ideal 0 reads wrong more often than an ideal 1 by 0.037. Without that mean 0.036 is left.

The kernel circuits ran between the coupler circuits in the same two jobs and repeat, so a drift that acts on all circuits alike would have shown in their strings. This speaks for the circuit, or its Pauli frame, as the source. It does not settle it: a coupler circuit has a definite outcome and feels an error several times as strongly, and none of the coupler circuits ran twice. Two copies of each at separate places in one job would settle it.

## Where the question came from (exploratory)

The run of 2026-12-27 played 22 circuits in four copies each. Copies of one circuit should read alike.

- Their kept share runs from 0.465 to 0.777, and copies of one star circuit kept 1,890 to 2,910 of 4,000 shots.
- Copies scatter beyond their shots on every qubit: by 0.013 to 0.018 where the shots give 0.004 to 0.007.
- Copies with a low kept share read worse on all four qubits. The correlation within circuits is −0.45 on QB13, −0.57 on QB3, −0.27 on QB8 and −0.55 on QB9. A line in the kept share takes 0.24, 0.33, 0.07 and 0.31 of the excess variance.

On that day a part of the scatter between equal circuits moves with time, and the herald flags a part of that. Two days, two calibration sets: a job on this device needs copies, or a check that they agree.
